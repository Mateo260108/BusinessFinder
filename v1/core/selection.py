import sqlite3

from api import search_areas, get_country_area

categories_db = "storage/categories.db"
max_area_results = 50


def _ask_index(prompt, n_options):
    while True:
        raw = input(prompt).strip()
        if raw.isdigit() and 1 <= int(raw) <= n_options:
            return int(raw) - 1
        print(f"Please enter a number between 1 and {n_options}.")


def _ask_many(prompt, n_options):
    while True:
        raw = input(prompt).strip().lower()
        if raw in ("a", "all"):
            return list(range(n_options))

        chosen = []
        valid = bool(raw)
        for part in [p.strip() for p in raw.split(",") if p.strip()]:
            if "-" in part:
                lo, _, hi = part.partition("-")
                if lo.isdigit() and hi.isdigit() and 1 <= int(lo) <= int(hi) <= n_options:
                    chosen.extend(range(int(lo) - 1, int(hi)))
                    continue
            elif part.isdigit() and 1 <= int(part) <= n_options:
                chosen.append(int(part) - 1)
                continue
            valid = False
            break

        if valid and chosen:
            return list(dict.fromkeys(chosen))
        print(f"Use numbers between 1 and {n_options}, separated by commas (e.g. 1,3 or 2-4), or 'a' for all.")


def _print_options(title, options):
    print(f"\n{title}\n---")
    for i, label in enumerate(options, 1):
        print(f"{i}. {label}")
    print("---")


def select_country(countries):
    names = list(countries.keys())
    _print_options("Select the country:", names)
    idx = _ask_index("Country number: ", len(names))
    return names[idx]


def select_area(country_name, country_info, language):
    iso = country_info["iso"]
    admin_levels = country_info.get("admin_levels", {"4": "Level 4", "6": "Level 6", "8": "Level 8"})

    while True:
        raw = input(
            f"\nArea to search in {country_name} (province, municipality...). "
            "Leave empty for the whole country: "
        ).strip()

        if not raw:
            area = get_country_area(iso)
            if area:
                return area
            print("Could not resolve the country area. Try again.")
            continue

        print("Searching areas...")
        results = search_areas(iso, language, raw, admin_levels)
        if not results:
            print("No areas with that name were found.")
            continue

        shown = results[:max_area_results]
        print(f"\n{'#':>3}  {'Name':<45} Type\n" + "-" * 70)
        for i, r in enumerate(shown, 1):
            print(f"{i:>3}  {r['display_name'][:45]:<45} {r['type']}")
        if len(results) > len(shown):
            print(f"... {len(results) - len(shown)} more results. Refine the name to see them.")
        print("  0  Search again")

        while True:
            choice = input("Area number: ").strip()
            if choice == "0":
                break
            if choice.isdigit() and 1 <= int(choice) <= len(shown):
                return shown[int(choice) - 1]
            print(f"Please enter a number between 0 and {len(shown)}.")


def _load_categories(db_path=categories_db):
    with sqlite3.connect(db_path) as conn:
        return conn.execute(
            "SELECT ql_category, ql_name, name, ui_field, ui_activity FROM categories ORDER BY id"
        ).fetchall()


def select_sector(db_path=categories_db):
    rows = _load_categories(db_path)

    fields = list(dict.fromkeys(r[3] for r in rows))
    _print_options("Select the field:", fields)
    field = fields[_ask_index("Field number: ", len(fields))]

    activities = list(dict.fromkeys(r[4] for r in rows if r[3] == field))
    _print_options(f"Select the activity ({field}):", activities)
    activity = activities[_ask_index("Activity number: ", len(activities))]

    options = [r for r in rows if r[3] == field and r[4] == activity]
    _print_options(
        f"Select the categories ({field} > {activity}):",
        [f"{r[2]}  [{r[0]}={r[1]}]" for r in options],
    )
    picked = _ask_many("Category numbers (e.g. 1,3 or 2-4, 'a' for all): ", len(options))

    sector_tags = [(options[i][0], options[i][1]) for i in picked]
    labels = [options[i][2] for i in picked]
    return sector_tags, labels
