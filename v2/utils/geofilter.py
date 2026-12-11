from proxdecay import geo_features

poi_decay_km = {"train": 1.415, "bus": 0.78}
bin_width_km = 0.25

phases = {
    "generalized_concentration": (True, True),
    "local_dispersion_in_concentrated_area": (True, False),
    "local_concentration_in_dispersed_area": (False, True),
    "generalized_dispersion": (False, False),
}


def parse_coords(place):
    try:
        return float(place.get("lat")), float(place.get("lon"))
    except (ValueError, TypeError):
        return None, None


def _percentile_ranks(values):
    n = len(values)
    if n == 1:
        return [0.5]
    order = sorted(range(n), key=lambda i: values[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg = (i + j) / 2 / (n - 1)
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def _classify(g_rank, l_rank):
    high_g, high_l = g_rank >= 0.5, l_rank >= 0.5
    return next(name for name, flags in phases.items() if flags == (high_g, high_l))


def _phase_fit(phase, g_rank, l_rank):
    want_g, want_l = phases[phase]
    return (g_rank if want_g else 1 - g_rank) + (l_rank if want_l else 1 - l_rank)


def compute_geo_features(reference_places, pois, weights=None):
    weights = weights or {}
    ids, items = [], []
    for place in reference_places:
        lat, lon = parse_coords(place)
        pid = place.get("id")
        if lat is None or lon is None or not pid:
            continue
        ids.append(pid)
        items.append((int(weights.get(pid, 0)), (lat, lon)))

    distinct = {coords for _, coords in items}
    if len(items) < 2 or len(distinct) < 2:
        print("Not enough places with distinct coordinates to classify.")
        return {}

    results = geo_features(
        places=items,
        pois={k: pois.get(k, []) for k in poi_decay_km},
        pois_decay=poi_decay_km,
        bin_width=bin_width_km,
        unit="km",
    )

    g_ranks = _percentile_ranks([r["s_global"] for r in results])
    l_ranks = _percentile_ranks([r["s_local"] for r in results])

    features = {}
    for pid, res, g, l in zip(ids, results, g_ranks, l_ranks):
        poi = res["poi_scores"]
        features[pid] = {
            "s_global": round(res["s_global"], 4),
            "s_local": round(res["s_local"], 4),
            "phase": _classify(g, l),
            "train_score": round(poi.get("train", 0.0), 4),
            "bus_score": round(poi.get("bus", 0.0), 4),
            "weight": round(res["weight"], 4),
            "_g_rank": g,
            "_l_rank": l,
        }
    return features


def apply_phase_order(places, features, phase):
    ordered, no_coords = [], []
    for place in places:
        item = dict(place)
        feat = features.get(item.get("id"))
        if not feat:
            for key in ("s_global", "s_local", "phase", "train_score", "bus_score"):
                item[key] = ""
            no_coords.append(item)
            continue

        for key, value in feat.items():
            if not key.startswith("_") and key != "weight":
                item[key] = value
        item["_fit"] = _phase_fit(phase, feat["_g_rank"], feat["_l_rank"]) * feat["weight"]
        item["_poi"] = feat["train_score"] + feat["bus_score"]
        ordered.append(item)

    ordered.sort(key=lambda x: (x["_fit"], x["_poi"]), reverse=True)
    for item in ordered:
        item.pop("_fit", None)
        item.pop("_poi", None)
    return ordered + no_coords
