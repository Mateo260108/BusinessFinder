import csv

from utils import apply_phase_order, proximity_value

def classify_relevance(html_text, positive_keywords, negative_keywords):
    if not html_text:
        return "regular"
    text_lower = html_text.lower()

    has_negative = any(kw in text_lower for kw in (negative_keywords or []))
    if has_negative:
        return "irrelevant"

    has_positive = any(kw in text_lower for kw in (positive_keywords or []))
    if has_positive:
        return "relevant"

    return "regular"

def order_by_relevance_and_proximity(
    places,
    features=None,
    phase=None,
):
    relevant = [dict(p) for p in places if p.get("relevance") == "relevant"]
    regular = [dict(p) for p in places if p.get("relevance", "regular") == "regular"]
    irrelevant = [dict(p) for p in places if p.get("relevance") == "irrelevant"]

    if phase and features:
        relevant = apply_phase_order(relevant, features, phase)
        regular = apply_phase_order(regular, features, phase)
        irrelevant = apply_phase_order(irrelevant, features, phase)
    else:
        relevant.sort(key=lambda p: (p.get("keyword_hits", 0), proximity_value(p)), reverse=True)
        regular.sort(key=proximity_value, reverse=True)
        irrelevant.sort(key=proximity_value, reverse=True)

    return relevant + regular + irrelevant

def filtering_output(rows, columns, allow_empty=True):
    if not rows or not columns:
        return []

    output = []
    for row in rows:
        if not allow_empty:
            has_all = all(str(row.get(col) or "").strip() != "" for col in columns)
            if not has_all:
                continue

        projected = {col: row.get(col, "") for col in columns}
        output.append(projected)

    return output

def save_to_csv(rows, output_path="email_list.csv"):
    print("Saving to CSV format file...")
    if not rows:
        print("No data to save.")
        return

    fieldnames = list(rows[0].keys())
    with open(output_path, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved {len(rows)} rows to {output_path}")