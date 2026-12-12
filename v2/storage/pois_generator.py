import json
import sqlite3
from pathlib import Path

LANGS = ("en", "es", "fr", "it", "de")

FIELDS = {
    "public_transport": ("Public transport", "Transporte público", "Transports en commun", "Trasporto pubblico", "Öffentlicher Verkehr"),
}

ACTIVITIES = {
    "rail": ("Rail", "Ferrocarril", "Train", "Ferrovia", "Bahn"),
    "bus": ("Bus", "Autobús", "Bus", "Autobus", "Bus"),
}

POIS = [
    (
        "train_station",
        "public_transport",
        "rail",
        1.415,
        ['["railway"="station"]', '["railway"="halt"]'],
        ("Train station", "Estación de tren", "Gare", "Stazione ferroviaria", "Bahnhof"),
    ),
    (
        "bus_stop",
        "public_transport",
        "bus",
        0.78,
        ['["highway"="bus_stop"]', '["public_transport"="platform"]["bus"="yes"]'],
        ("Bus stop", "Parada de autobús", "Arrêt de bus", "Fermata dell'autobus", "Bushaltestelle"),
    ),
]

db_path = Path(__file__).resolve().parent / "pois.db"
i18n_columns = [f"{kind}_{lang}" for lang in LANGS for kind in ("name", "field", "activity")]

rows = []
for poi_key, ui_field, ui_activity, decay_km, filters, names in POIS:
    fields = dict(zip(LANGS, FIELDS[ui_field]))
    activities = dict(zip(LANGS, ACTIVITIES[ui_activity]))
    localized = dict(zip(LANGS, names))
    rows.append([poi_key, json.dumps(filters), decay_km, ui_field, ui_activity] + [
        value for lang in LANGS for value in (localized[lang], fields[lang], activities[lang])
    ])

if db_path.exists():
    db_path.unlink()

with sqlite3.connect(db_path) as conn:
    conn.execute(f"""
        CREATE TABLE pois (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            poi_key TEXT NOT NULL UNIQUE,
            overpass_filters TEXT NOT NULL,
            decay_km REAL NOT NULL,
            ui_field TEXT NOT NULL,
            ui_activity TEXT NOT NULL,
            {", ".join(f"{c} TEXT NOT NULL" for c in i18n_columns)}
        )
    """)
    columns = ["poi_key", "overpass_filters", "decay_km", "ui_field", "ui_activity"] + i18n_columns
    conn.executemany(
        f"INSERT INTO pois ({', '.join(columns)}) VALUES ({', '.join('?' for _ in columns)})",
        rows,
    )

print(f"POIs: {len(rows)}")
print(f"Database successfully generated: {db_path}")
