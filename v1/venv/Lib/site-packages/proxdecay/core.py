import math
from statistics import median
from collections import Counter

Coordinate = tuple[float, float]



def haversine(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
    unit: str = "km",
) -> float:

    scale = 1.0 if unit == "km" else 1000.0
    earth_radius = 6371.0 * scale

    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )
    return 2.0 * earth_radius * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))


def gaussian(distance: float, decay: float) -> float:
    if decay <= 0:
        raise ValueError("decay must be positive.")

    return math.exp(-(distance ** 2) / (2 * decay ** 2))


def weight(number: int) -> float:
    if number < 0:
        raise ValueError("number must be greater than or equal to 0.")
    return 1 + math.log(1 + number)



def score(
    origin: Coordinate,
    neighbors: list[Coordinate],
    decay: float = 1.0,
    unit: str = "km",
) -> float:
    
    if decay <= 0:
        raise ValueError("decay must be greater than 0.")

    if unit not in ("km", "m"):
        raise ValueError("unit must be either 'km' or 'm'.")

    lat, lon = origin
    score = 0.0

    for rlat, rlon in neighbors:
        distance = haversine(lat, lon, rlat, rlon, unit=unit)
        if distance > 0:
            score += gaussian(distance, decay)

    return score


def batch_score(
    places: list[Coordinate],
    decay: float = 1.0,
    unit: str = "km",
) -> list[float]:
    
    if decay <= 0:
        raise ValueError("decay must be greater than 0.")

    if unit not in ("km", "m"):
        raise ValueError("unit must be either 'km' or 'm'.")

    scores = []
    for place in places:
        scores.append(
            score(
                origin=place,
                neighbors=places,
                decay=decay,
                unit=unit,
            )
        )
    return scores


def radius(
    origin: Coordinate,
    candidates: list[Coordinate],
    radius: float,
    unit: str = "km",
    include_origin: bool = False,
) -> list[Coordinate]:
    
    if radius < 0:
        raise ValueError("radius must be greater than or equal to 0.")

    if unit not in ("km", "m"):
        raise ValueError("unit must be either 'km' or 'm'.")

    lat, lon = origin
    filtered: list[Coordinate] = []

    for clat, clon in candidates:
        distance = haversine(lat, lon, clat, clon, unit=unit)
        if not include_origin and distance == 0:
            continue
        if distance <= radius:
            filtered.append((clat, clon))

    return filtered


def poi_score(
    distance: float,
    decay: float = 1.0,
    unit: str = "km",
) -> float:

    if distance < 0:
        raise ValueError("distance must be greater than or equal to 0.")

    if unit not in ("km", "m"):
        raise ValueError("unit must be either 'km' or 'm'.")

    if distance > 0:
        return gaussian(distance, decay)
    else:
        return 0.0



def geo_features(
    places: list[tuple[int, Coordinate]],
    pois: dict[str, list[Coordinate]],
    pois_decay: dict[str, float],
    bin_width: float = 0.25,
    unit: str = "km",
):
    places_results = []

    if not pois_decay:
        raise ValueError("pois_decay must be a non-empty dictionary.")

    if unit not in ("km", "m"):
        raise ValueError("unit must be either 'km' or 'm'.")

    if len(places) < 2:
        raise ValueError("At least two places are required.")

    scale = 1.0 if unit == "km" else 1000.0
    bin_width *= scale

    individual_modes = []
    local_lambdas = []
    places_distances = []

    for place in places:

        distances = []

        for place_x in places:
            distance = haversine(
                place[1][0], place[1][1],
                place_x[1][0], place_x[1][1],
                unit=unit
            )

            if distance > 0:
                distances.append(distance)

        if not distances:
            raise ValueError("A place must have at least one distinct neighbor.")

        local_lambda = min(distances)
        local_lambdas.append(local_lambda)

        places_distances.append(distances)

        bins = [int(distance // bin_width) for distance in distances]

        counts = Counter(bins)
        max_count = max(counts.values())

        modal_bins = [
            index for index, count in counts.items()
            if count == max_count
        ]

        modal_centers = [
            (index + 0.5) * bin_width
            for index in modal_bins
        ]

        individual_modes.append(median(modal_centers))

    global_lambda = median(individual_modes)

    for i, place in enumerate(places):

        poi_values = {}

        for poi_type, poi_list in pois.items():

            if not poi_list:
                poi_values[poi_type] = 0.0
                continue

            shortest_distance = min(
                haversine(
                    place[1][0], place[1][1],
                    coords[0], coords[1],
                    unit=unit
                )
                for coords in poi_list
            )

            decay = pois_decay.get(poi_type, 1.0)

            poi_values[poi_type] = poi_score(
                distance=shortest_distance,
                decay=decay,
                unit=unit
            )

        number = place[0]
        weight_value = weight(number)

        neighbors = [
            p[1] for j, p in enumerate(places) if j != i
        ]

        s_global = score(
            origin=place[1],
            neighbors=neighbors,
            decay=global_lambda,
            unit=unit,
        )

        s_local = score(
            origin=place[1],
            neighbors=neighbors,
            decay=local_lambdas[i],
            unit=unit,
        )

        places_results.append({
            "weight": weight_value,
            "poi_scores": poi_values,
            "s_global": s_global,
            "s_local": s_local,
        })

    return places_results


def normalize(values: list[float]) -> list[float]:
    if not values:
        raise ValueError("values must be a non-empty list.")

    min_value = min(values)
    max_value = max(values)

    if min_value == max_value:
        return [0.0 for _ in values]

    return [(value - min_value) / (max_value - min_value) for value in values]

