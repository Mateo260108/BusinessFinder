import csv
import json
import re
import sqlite3
from pathlib import Path

import api.overpass_pull as overpass
from api import get_country_area, pull_pois
from core import data, scrape_and_merge, order_by_relevance_and_proximity, filtering_output
from utils import (
    email_terms_translated, expand_keywords, separate_unique_and_chains,
    compute_geo_features, apply_proximity, proximity_value, phases,
)

base_dir = Path(__file__).resolve().parent
output_dir = base_dir / "output"

column_fields = {
    "name": ["name"],
    "category": ["category"],
    "web": ["web"],
    "email": ["email"],
    "phone": ["phone"],
    "instagram": ["instagram"],
    "facebook": ["facebook"],
    "linkedin": ["linkedin"],
    "coords": ["lat", "lon"],
}
phase_fields = ["phase", "s_global", "s_local"]
relevance_filters = {
    "everything": lambda r: True,
    "no_excluded": lambda r: r != "irrelevant",
    "relevant": lambda r: r == "relevant",
}


class SearchError(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "_", str(text).lower()).strip("_") or "area"


def build_columns(column_keys, phase, has_keywords, poi_keys=()):
    columns = []
    for key in column_keys:
        for field in column_fields.get(key, []):
            if field not in columns:
                columns.append(field)
    if phase:
        columns += [f for f in phase_fields if f not in columns]
    if poi_keys:
        columns += [f"near_{key}" for key in poi_keys] + ["proximity"]
    if has_keywords and "relevance" not in columns:
        columns.append("relevance")
    if not columns:
        columns = ["name"]
    return columns


def category_labels(sector_tags, lang):
    lang = lang if lang in ("en", "es", "fr", "it", "de") else "en"
    labels = {}
    with sqlite3.connect(base_dir / "storage" / "categories.db") as conn:
        for key, value in sector_tags:
            row = conn.execute(
                f"SELECT name_{lang} FROM categories WHERE ql_category = ? AND ql_name = ?", (key, value)
            ).fetchone()
            if row:
                labels[(key, value)] = row[0]
    return labels


def load_pois(poi_keys):
    specs = {}
    with sqlite3.connect(base_dir / "storage" / "pois.db") as conn:
        for key in poi_keys:
            row = conn.execute("SELECT overpass_filters, decay_km FROM pois WHERE poi_key = ?", (key,)).fetchone()
            if row:
                specs[key] = {"filters": json.loads(row[0]), "decay_km": float(row[1])}
    return specs


def csv_key(mode, empty, near, order):
    return f"{mode}_{empty}_{near}_{order}"


def write_csv(rows, columns, path):
    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=columns, delimiter="\t", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    return {"rows": len(rows), "bytes": path.stat().st_size}


def run_search(job_id, params, report):
    lang = params.get("lang", "en")
    country_name = params["country"]
    country_info = data["countries"].get(country_name)
    if not country_info:
        raise SearchError("unknown_country")

    iso = country_info["iso"]
    local_langs = [str(l).strip().lower() for l in country_info.get("lang", ["en"]) if str(l).strip()]
    phone_prefix = str(country_info.get("prefix") or "").strip()
    sector_tags = [tuple(t.split("=", 1)) for t in params.get("sectors", []) if "=" in t]
    if not sector_tags:
        raise SearchError("no_sector")

    phase = params.get("phase") if params.get("phase") in phases else None
    poi_specs = load_pois(params.get("pois") or [])
    include_words = [w for w in params.get("include", []) if str(w).strip()]
    exclude_words = [w for w in params.get("exclude", []) if str(w).strip()]

    overpass.status_hook = lambda event, **info: report(event, **info)
    try:
        report("prepare")
        email_terms_translated(langs=local_langs)

        keyword_groups, negative_keywords = [], []
        if include_words or exclude_words:
            report("translate")
            keyword_groups = [expand_keywords([w], input_lang=lang, local_langs=local_langs) for w in include_words]
            negative_keywords = expand_keywords(exclude_words, input_lang=lang, local_langs=local_langs)
        user_keywords = list(dict.fromkeys(term for group in keyword_groups for term in group))

        area = params.get("area")
        if not area:
            report("country_area")
            area = get_country_area(iso)
            if not area:
                raise SearchError("overpass_unavailable")

        report("places")
        final_places, all_places = scrape_and_merge(
            area_id=area["area_id"],
            sector_tags=sector_tags,
            relevant_keywords=user_keywords,
            irrelevant_keywords=negative_keywords,
            local_langs=local_langs,
            phone_prefix=phone_prefix,
            max_workers=64,
            progress=lambda event, **info: report(event, **info),
            keyword_groups=keyword_groups,
        )
        if not final_places:
            raise SearchError("no_places")

        if poi_specs:
            report("pois")
            pois = pull_pois(area["area_id"], {key: spec["filters"] for key, spec in poi_specs.items()})
            apply_proximity(final_places, pois, {key: spec["decay_km"] for key, spec in poi_specs.items()})

        features = {}
        if phase:
            report("geo", total=len(all_places))
            weights = {p["id"]: p.get("keyword_hits", 0) for p in final_places if p.get("id")}
            features = compute_geo_features(all_places, weights=weights)

        report("order")
        final_places = order_by_relevance_and_proximity(final_places, features=features, phase=phase)
        labels = category_labels(sector_tags, lang)
        for place in final_places:
            place["category"] = labels.get((place.get("category_key"), place.get("category")), place.get("category", ""))

        columns = build_columns(params.get("columns", []), phase, bool(user_keywords or negative_keywords), list(poi_specs))
        unique_places, chains_payload = separate_unique_and_chains(
            final_places, selected_columns=columns, local_langs=local_langs
        )

        report("files")
        job_dir = output_dir / job_id
        job_dir.mkdir(parents=True, exist_ok=True)
        base_name = f"{iso}_{slugify(area['name'])}"

        csv_files = {}
        near_options = ("any", "near") if poi_specs else ("any",)
        order_options = ("relevance", "proximity") if poi_specs else ("relevance",)
        for mode, keep in relevance_filters.items():
            kept = [p for p in unique_places if keep(p.get("relevance") or "regular")]
            for near in near_options:
                nearby = [p for p in kept if p.get("near_ok")] if near == "near" else kept
                for order in order_options:
                    ordered = sorted(nearby, key=proximity_value, reverse=True) if order == "proximity" else nearby
                    for empty, allow in (("all", True), ("filled", False)):
                        key = csv_key(mode, empty, near, order)
                        csv_files[key] = write_csv(
                            filtering_output(ordered, columns, allow_empty=allow), columns, job_dir / f"results_{key}.csv"
                        )

        chains_path = job_dir / "chains.json"
        with open(chains_path, "w", encoding="utf-8") as f:
            json.dump(chains_payload, f, ensure_ascii=False, indent=2)
        chains_text = chains_path.read_text(encoding="utf-8")

        return {
            "base_name": base_name,
            "area": area.get("display_name") or area["name"],
            "places": len(final_places),
            "csv": csv_files,
            "filters": {"relevant": bool(user_keywords), "no_excluded": bool(negative_keywords), "near": bool(poi_specs)},
            "json": {
                "chains": len(chains_payload),
                "rows": chains_text.count("\n") + 1,
                "bytes": chains_path.stat().st_size,
            },
        }
    finally:
        overpass.status_hook = None
