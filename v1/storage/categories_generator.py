
GROUPS = [
    # 1. Food & Drink
    ("Food", "Dining", "amenity",
     "bar cafe fast_food ice_cream restaurant"),
    ("Food", "Food Retail", "shop",
     "alcohol bakery beverages brewing_supplies butcher cheese chocolate coffee confectionery convenience dairy deli farm food frozen_food greengrocer health_food nuts pasta pastry seafood spices tea tortilla water wine"),
    ("Food", "Food Production", "craft",
     "bakery beekeeper brewery caterer confectionery distillery grinding_mill oil_mill pasta winery"),
    ("Food", "Food Buildings", "building", "bakehouse"),

    # 2. General Retail
    ("Retail", "General Stores", "shop",
     "department_store general kiosk mall supermarket wholesale"),
    ("Retail", "Secondhand & Charity", "shop",
     "charity second_hand variety_store"),
    ("Retail", "Fashion & Accessories", "shop",
     "baby_goods bag clothes fabric fashion_accesories jewelry leather sewing shoes shoe_repair tailor watches wool"),
    ("Retail", "Books & Stationery", "shop",
     "anime books gift lottery newsagent stationery ticket"),

    # 3. Health & Personal Care
    ("Health", "Medical Facilities", "amenity",
     "clinic dentist hospital nursing_home pharmacy social_facility veterinary"),
    ("Health", "Healthcare Services", "healthcare",
     "audiologist birthing_centre blood_bank blood_donation counselling dialysis hospice laboratory midwife nurse occupational_therapist optometrist physiotherapist podiatrist psychotherapist rehabilitation speech_therapist vaccination_centre"),
    ("Health", "Health Retail", "shop",
     "beauty chemist cosmetics hairdresser hairdresser_supply hearing_aids herbalist massage medical_supply nutrition_supplements optician perfumery piercing tattoo"),
    ("Health", "Medical Crafts", "craft", "dental_technician optician"),

    # 4. Education & Research
    ("Education", "Educational Institutions", "amenity",
     "college kindergarten library school university"),
    ("Education", "Specialist Training", "amenity",
     "dancing_school driving_school first_aid_school language_school music_school surf_school training"),
    ("Education", "Research & Learning", "amenity", "research_institute"),
    ("Education", "Educational Services", "office",
     "educational_institution school tutoring university"),
    ("Education", "Research Services", "office", "research"),

    # 5. Culture & Entertainment
    ("Culture", "Cultural Centres", "amenity",
     "arts_centre community_centre exhibition_centre planetarium social_centre studio"),
    ("Culture", "Performing Arts", "amenity",
     "cinema events_venue music_venue stage theatre"),
    ("Culture", "Entertainment", "amenity", "casino"),
    ("Culture", "Entertainment", "leisure",
     "adult_gaming_centre amusement_arcade dance escape_game hackerspace"),
    ("Culture", "Museums & Galleries", "tourism", "gallery museum"),
    ("Culture", "Arts & Hobbies Retail", "shop",
     "art camera collector craft frame games graffiti model music musical_instrument photo trophy video video_games"),
    ("Culture", "Artisan Crafts", "craft",
     "ateller bookbinder candlemaker clockmaker engraver glassblower goldsmith handicraft jeweller lapidary luthier musical_instrument organ_builder pottery printmaker restoration sculptor signmaker taxidermy"),

    # 6. Sports & Recreation
    ("Sport", "Sports Facilities", "building", "sports_centre stadium"),
    ("Sport", "Sports Activities", "leisure",
     "disc_golf_course fitness_centre horse_riding ice_rink miniature_golf summer_camp water_park"),
    ("Sport", "Sports Retail", "shop",
     "beach bicycle fishing golf hunting outdoor scuba_diving ski snowmobile sports surf swimming_pool"),

    # 7. Tourism & Accommodation
    ("Tourism", "Accommodation", "tourism",
     "alpine_hut apartment chalet guest_house hostel hotel motel wilderness_hut"),
    ("Tourism", "Accommodation", "building", "hotel"),
    ("Tourism", "Attractions", "tourism",
     "aquarium attraction theme_park zoo"),
    ("Tourism", "Visitor Information", "tourism", "information"),
    ("Tourism", "Tourist Services", "office", "guide"),

    # 8. Business & Finance
    ("Business", "Finance & Insurance", "amenity", "bank"),
    ("Business", "Finance & Insurance", "office",
     "accountant financial financial_advisor insurance tax_advisor"),
    ("Business", "Legal Services", "office", "lawyer notary visa"),
    ("Business", "Professional Services", "office",
     "advertising agency architect chamber company construction_company consulting engineer event_management graphic_design it coworking"),
    ("Business", "Property & Employment", "office",
     "employment_agency estate_agent property_management"),
    ("Business", "Organizations", "office",
     "association charity foundation gongo ngo quango union"),
    ("Business", "Corporate Services", "office", "moving_company"),

    # 9. Public Services & Security
    ("Public", "Government", "amenity", "townhall"),
    ("Public", "Government", "office",
     "government diplomatic politician political_party"),
    ("Public", "Justice & Security", "amenity",
     "courthouse police prison ranger_station"),
    ("Public", "Security Services", "office", "security"),
    ("Public", "Postal Services", "amenity", "post_office"),
    ("Public", "Emergency Services", "emergency", "lifeguard"),

    # 10. Construction & Trades
    ("Trades", "Construction", "craft",
     "builder door_construction fence_maker floorer interior_decorator interior_work parquet_layer paver plasterer roofer scaffolder stonemason tiler window_construction stand_buider"),
    ("Trades", "Building Maintenance", "craft",
     "chimney_sweeper cleaning electrician elevator gardener glaziery hvac insulation painter paperhanger pest_control photovoltaic plumber rigger stove_fitter sun_protection water_well_drilling"),
    ("Trades", "Woodworking & Marine", "craft",
     "boatbuilder cabinet_maker carpenter cooper joiner sawmill"),
    ("Trades", "Metalworking", "craft",
     "agricultural_engines blacksmith car_painter gunsmith metal_construction mint tinsmith toolmaker turner welder"),
    ("Trades", "Textile & Leather", "craft",
     "bag_repair basket_maker carpet_cleaner clothes_mending dressmaker embroiderer leather saddler sailmaker shoemaker tailor tatami upholsterer weaver"),
    ("Trades", "Technical Repair", "craft",
     "electronics_repair key_cutter locksmith laboratory photographic_laboratory printer watchmaker photographer piano_tuner"),
    ("Trades", "Building Supplies", "shop",
     "agrarian appliance bathroom_furnishing country_store doityourself electrical fireplace garden_centre garden_furniture groundskeeping hardware locksmith paint pottery security tool_hire trade"),
    ("Trades", "Home Furnishings", "shop",
     "antiques bed candles carpet curtain doors flooring furniture household_linen interior_decoration kitchen lighting tiles window_blind"),

    # 11. Transport & Mobility
    ("Transport", "Vehicle Inspection", "amenity", "vehicle_inspection"),
    ("Transport", "Vehicle Trade & Repair", "shop",
     "aviation boat car car_parts car_repair caravan fuel motorcycle motorcycle_repair scooter trailer truck tyres"),
    ("Transport", "Transport Services", "office",
     "airline courier harbour_master logistics transport travel_agent"),
    ("Transport", "Infrastructure", "man_made",
     "communications_tower lighthouse observatory offshore_platform wastewater_plant"),

    # 12. Technology & Utilities
    ("Technology", "Electronics Retail", "shop",
     "computer electronics hifi mobile_phone printer_ink radiotechnics telecommunication vacuum_cleaner"),
    ("Technology", "Utility Providers", "office",
     "energy_supplier telecommunication water_utility"),
    ("Technology", "Energy Retail", "shop", "energy gas"),
    ("Technology", "Digital Services", "amenity", "internet_cafe"),

    # 13. Personal & Domestic Services
    ("Services", "Cleaning & Laundry", "shop",
     "dry_cleaning laundry"),
    ("Services", "Rental & Storage", "shop",
     "rental storage_rental"),
    ("Services", "Printing & Copying", "shop", "copyshop"),
    ("Services", "Financial & Betting", "shop",
     "bookmaker money_lender pawnbroker lottery"),
    ("Services", "Events & Parties", "shop", "party"),
    ("Services", "Specialist Services", "shop",
     "outpost pyrotechnics"),

    # 14. Animals & Funeral Services
    ("Social", "Animal Welfare", "amenity", "animal_shelter"),
    ("Social", "Animal Services", "shop", "pet pet_grooming"),
    ("Social", "Funeral Services", "amenity", "crematorium mortuary"),
    ("Social", "Funeral Services", "shop", "funeral_directors"),
    ("Social", "Social Care", "amenity", "social_facility"),

    # 15. Religion
    ("Religion", "Places of Worship", "building",
     "cathedral chapel church monastery mosque shrine synagogue temple"),
    ("Religion", "Religious Retail", "shop", "religion"),

    # 16. Other Retail
    ("Retail", "Toys & Games", "shop", "toys"),
    ("Retail", "Restricted Products", "shop",
     "cannabis e-cigarrette tobacco"),
    ("Retail", "Travel Retail", "shop", "travel_agency"),

    # 17. Other Buildings
    ("Buildings", "Commercial Buildings", "building",
     "commercial office supermarket"),
    ("Buildings", "Industrial Buildings", "building", "warehouse"),
    ("Buildings", "Special Buildings", "building",
     "conservatory"),

    # 18. Generic Tags
    ("Other", "Generic", "office", "yes"),
    ("Other", "Generic", "tourism", "yes"),
]

import sqlite3

DATA = {}

for ui_field, ui_activity, ql_category, values in GROUPS:
    for ql_name in values.split():
        query = f"{ql_category}={ql_name}"

        DATA[query] = {
            "ql_category": ql_category,
            "ql_name": ql_name,
            "name": ql_name.replace("_", " ").title(),
            "ui_field": ui_field,
            "ui_activity": ui_activity
        }

with sqlite3.connect("storage/categories.db") as conn:

    conn.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ql_category TEXT NOT NULL,
            ql_name TEXT NOT NULL,
            name TEXT NOT NULL,
            ui_field TEXT NOT NULL,
            ui_activity TEXT NOT NULL,
            UNIQUE (ql_category, ql_name)
        )
    """)

    conn.executemany("""
        INSERT INTO categories (
            ql_category,
            ql_name,
            name,
            ui_field,
            ui_activity
        )
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT (ql_category, ql_name)
        DO UPDATE SET
            name = excluded.name,
            ui_field = excluded.ui_field,
            ui_activity = excluded.ui_activity
    """, [
        (
            item["ql_category"],
            item["ql_name"],
            item["name"],
            item["ui_field"],
            item["ui_activity"]
        )
        for item in DATA.values()
    ])

print(f"Dictionary entries: {len(DATA)}")
print("Database successfully generated: categories.db")