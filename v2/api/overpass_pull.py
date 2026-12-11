import os
import re
import time

import requests

overpass_urls = [
    u for u in dict.fromkeys([
        os.getenv("OVERPASS_URL", "").strip(),
        "https://overpass-api.de/api/interpreter",
        "https://overpass.private.coffee/api/interpreter",
        "https://overpass.kumi.systems/api/interpreter",
    ]) if u
]

relation_area_offset = 3600000000

status_hook = None


def notify(event, **info):
    if status_hook:
        status_hook(event, **info)

poi_filters = {
    "train": [
        '["railway"="station"]',
        '["railway"="halt"]',
    ],
    "bus": [
        '["highway"="bus_stop"]',
        '["public_transport"="platform"]["bus"="yes"]',
    ],
}


def run_query(query, timeout=600):
    contact_email = os.getenv("USER_EMAIL", "").strip() or "generic_user@example.com"
    headers = {"User-Agent": f"BusinessFinder/2.0 ({contact_email})"}

    for tries in range(5):
        for url in overpass_urls:
            try:
                response = requests.post(url, data={"data": query}, headers=headers, timeout=timeout)
                if response.status_code == 200 and "json" not in response.headers.get("content-type", ""):
                    text = re.sub(r"<[^>]+>", " ", response.text)
                    error = re.search(r"Error\s*:\s*(.+)", text)
                    print(f"Overpass server {url} error: {(error.group(1) if error else text).strip()[:200]}")
                    continue

                if response.status_code == 200:
                    payload = response.json()
                    if payload.get("error"):
                        print(f"Overpass server {url} refused the query: {payload['error'][:200]}")
                        continue
                    remark = payload.get("remark")
                    if remark and "error" in remark.lower():
                        print(f"Overpass error: {remark}")
                        continue
                    return payload.get("elements", [])

                if response.status_code == 400:
                    print(f"Bad Overpass query (400): {response.text[:300]}")
                    return None
                print(f"Status {response.status_code} from {url}.")

            except (requests.exceptions.RequestException, ValueError) as e:
                print(f"Request error from {url} ({type(e).__name__}).")

        wait_time = 15 + (tries * 15)
        print(f"All Overpass servers busy. Retrying in {wait_time}s...")
        notify("overpass_busy", wait=wait_time, attempt=tries + 1)
        time.sleep(wait_time)

    print("Server was too busy or failed after retries.")
    return None


def ql_string(value):
    return str(value).replace("\\", "\\\\").replace('"', '\\"')


def ql_regex_literal(text):
    escaped = re.sub(r'([.^$*+?()\[\]{}|\\])', r"\\\1", text.strip())
    return ql_string(escaped)


def coords(el):
    center = el.get("center", {})
    lat = el.get("lat") if el.get("lat") is not None else center.get("lat")
    lon = el.get("lon") if el.get("lon") is not None else center.get("lon")
    return lat, lon


def area_id_from_relation(relation_id):
    return relation_area_offset + int(relation_id)


def get_country_area(iso_code):
    query = f"""
    [out:json][timeout:60];
    rel["boundary"="administrative"]["admin_level"="2"]["ISO3166-1"="{ql_string(iso_code)}"];
    out ids tags;
    """
    elements = run_query(query, timeout=120) or []
    if not elements:
        return None
    el = elements[0]
    tags = el.get("tags", {})
    return {
        "relation_id": el.get("id"),
        "area_id": area_id_from_relation(el.get("id")),
        "name": tags.get("name", iso_code),
        "admin_level": "2",
        "type": "Country",
    }


def search_areas(iso_code, language, user_input, admin_levels):
    levels = sorted(admin_levels, key=int)
    if not levels or not user_input.strip():
        return []

    level_regex = "^(" + "|".join(levels) + ")$"
    word = ql_regex_literal(user_input)
    lang = ql_string(language)
    pattern = f"(^|\\\\b){word}(\\\\b|$)"

    query = f"""
    [out:json][timeout:60];
    rel["boundary"="administrative"]["admin_level"="2"]["ISO3166-1"="{ql_string(iso_code)}"]->.country;
    .country map_to_area->.countryArea;
    (
      relation["boundary"="administrative"]["admin_level"~"{level_regex}"]["name"~"{pattern}",i](area.countryArea);
      relation["boundary"="administrative"]["admin_level"~"{level_regex}"]["name:{lang}"~"{pattern}",i](area.countryArea);
    );
    out center tags;
    """
    elements = run_query(query, timeout=120)
    if elements is None:
        return []

    needle = user_input.strip().lower()
    results = []
    for el in elements:
        tags = el.get("tags", {})
        level = str(tags.get("admin_level", ""))
        local_name = tags.get(f"name:{language}") or ""
        name = tags.get("name") or local_name
        if local_name and local_name != name:
            display = f"{local_name} ({name})"
        else:
            display = name
        lat, lon = coords(el)
        results.append({
            "relation_id": el.get("id"),
            "area_id": area_id_from_relation(el.get("id")),
            "name": name,
            "display_name": display,
            "admin_level": level,
            "type": admin_levels.get(level, f"admin_level {level}"),
            "lat": lat,
            "lon": lon,
            "_exact": needle in (name.lower(), local_name.lower()),
        })

    results.sort(key=lambda r: (not r["_exact"], int(r["admin_level"] or 99), r["display_name"].lower()))
    for r in results:
        r.pop("_exact", None)
    return results


def pull_list_from_api(area_id, sector_tags):
    if not sector_tags:
        print("No sector selected.")
        return []

    selectors = "\n".join(
        f'  nwr["{ql_string(k)}"="{ql_string(v)}"](area.searchArea);'
        for k, v in sector_tags
    )
    query = f"""
    [out:json][timeout:600];
    area({int(area_id)})->.searchArea;
    (
    {selectors}
    );
    out center;
    """

    elements = run_query(query)
    if elements is None:
        return []
    print("Request completed successfully. Pulling data...")

    results = []
    for el in elements:
        tags = el.get("tags", {})
        lat, lon = coords(el)
        category_key, category = next(((k, v) for k, v in sector_tags if tags.get(k) == v), ("", ""))

        results.append({
            "id": f"{el.get('type', '')}/{el.get('id', '')}",
            "name": tags.get("name", ""),
            "lat": "" if lat is None else lat,
            "lon": "" if lon is None else lon,
            "category": category,
            "category_key": category_key,
            "web": tags.get("contact:website") or tags.get("website") or "",
            "email": tags.get("contact:email") or tags.get("email") or "",
            "phone": tags.get("contact:phone") or tags.get("phone") or "",
        })
    return results


def pull_pois(area_id):
    pois = {}
    for poi_type, filters in poi_filters.items():
        notify("pois", poi_type=poi_type)
        selectors = "\n".join(f"  nwr{f}(area.searchArea);" for f in filters)
        query = f"""
        [out:json][timeout:300];
        area({int(area_id)})->.searchArea;
        (
        {selectors}
        );
        out center;
        """
        elements = run_query(query, timeout=300) or []
        points = []
        seen = set()
        for el in elements:
            lat, lon = coords(el)
            if lat is None or lon is None:
                continue
            key = (round(lat, 6), round(lon, 6))
            if key not in seen:
                seen.add(key)
                points.append((float(lat), float(lon)))
        pois[poi_type] = points
        print(f"Loaded {len(points)} {poi_type} POIs.")
    return pois
