"""
Generate a wide electronics dataset (1000+ columns, 100+ rows)
from Online Sales Data.csv by expanding with realistic spec columns.

Output: electronics_wide_data.csv
"""

import csv
import random
import string

random.seed(42)

# ── Source data ──────────────────────────────────────────────────────────────
SOURCE_FILE = "Online Sales Data.csv"
OUTPUT_FILE = "electronics_wide_data.csv"

# ── Electronics products from source file ────────────────────────────────────
ELECTRONICS_PRODUCTS = [
    {"name": "iPhone 14 Pro",        "brand": "Apple",     "sub_category": "Smartphone"},
    {"name": "Samsung Galaxy S23",   "brand": "Samsung",   "sub_category": "Smartphone"},
    {"name": "Sony WH-1000XM5",      "brand": "Sony",      "sub_category": "Headphones"},
    {"name": "Dell XPS 15",          "brand": "Dell",      "sub_category": "Laptop"},
    {"name": "iPad Air 5",           "brand": "Apple",     "sub_category": "Tablet"},
    {"name": "LG OLED C2 55\"",      "brand": "LG",        "sub_category": "Television"},
    {"name": "GoPro Hero 11",        "brand": "GoPro",     "sub_category": "Camera"},
    {"name": "Amazon Echo Dot",      "brand": "Amazon",    "sub_category": "Smart Speaker"},
    {"name": "Canon EOS R6",         "brand": "Canon",     "sub_category": "Camera"},
    {"name": "MacBook Pro 14",       "brand": "Apple",     "sub_category": "Laptop"},
    {"name": "Bose QuietComfort 45", "brand": "Bose",      "sub_category": "Headphones"},
    {"name": "Microsoft Surface Pro","brand": "Microsoft", "sub_category": "Tablet"},
    {"name": "Samsung 65\" QLED",    "brand": "Samsung",   "sub_category": "Television"},
    {"name": "Google Pixel 7",       "brand": "Google",    "sub_category": "Smartphone"},
    {"name": "Asus ROG Zephyrus",    "brand": "Asus",      "sub_category": "Laptop"},
    {"name": "JBL Charge 5",         "brand": "JBL",       "sub_category": "Speaker"},
    {"name": "Fitbit Sense 2",       "brand": "Fitbit",    "sub_category": "Smartwatch"},
    {"name": "Apple Watch Series 8", "brand": "Apple",     "sub_category": "Smartwatch"},
    {"name": "Kindle Paperwhite",    "brand": "Amazon",    "sub_category": "E-Reader"},
    {"name": "PlayStation 5",        "brand": "Sony",      "sub_category": "Gaming Console"},
]

# ── Spec value pools ──────────────────────────────────────────────────────────
RAM_OPTIONS        = ["4GB", "6GB", "8GB", "12GB", "16GB", "32GB", "64GB"]
STORAGE_OPTIONS    = ["32GB", "64GB", "128GB", "256GB", "512GB", "1TB", "2TB"]
PROCESSOR_OPTIONS  = ["Apple A16 Bionic", "Snapdragon 8 Gen 2", "Intel Core i7",
                       "Intel Core i9", "AMD Ryzen 9", "Apple M2", "Apple M2 Pro",
                       "MediaTek Dimensity 9200", "Exynos 2200"]
OS_OPTIONS         = ["iOS 16", "Android 13", "Windows 11", "macOS Ventura",
                       "iPadOS 16", "Tizen", "Wear OS", "RTOS", "N/A"]
COLOR_OPTIONS      = ["Black", "White", "Silver", "Gold", "Space Gray",
                       "Midnight", "Starlight", "Blue", "Green", "Red", "Purple"]
DISPLAY_TYPES      = ["OLED", "AMOLED", "IPS LCD", "QLED", "Mini-LED", "E-Ink", "Retina"]
REFRESH_RATES      = ["60Hz", "90Hz", "120Hz", "144Hz", "165Hz", "240Hz"]
BATTERY_OPTIONS    = ["3000mAh", "4000mAh", "4500mAh", "5000mAh", "6000mAh", "N/A"]
CHARGING_OPTIONS   = ["18W", "25W", "45W", "65W", "96W", "140W", "MagSafe", "N/A"]
CONNECTIVITY       = ["Wi-Fi 6", "Wi-Fi 6E", "Bluetooth 5.2", "Bluetooth 5.3",
                       "5G", "4G LTE", "USB-C", "Thunderbolt 4", "NFC", "HDMI 2.1"]
RESOLUTION_OPTIONS = ["1920x1080", "2560x1440", "3840x2160", "2532x1170",
                       "2778x1284", "1366x768", "2304x1440"]
WEIGHT_OPTIONS     = ["150g", "175g", "200g", "1.2kg", "1.5kg", "1.8kg", "2.1kg"]
WARRANTY_OPTIONS   = ["1 Year", "2 Years", "3 Years", "Limited Lifetime"]
RATINGS            = [str(round(random.uniform(3.5, 5.0), 1)) for _ in range(20)]
COUNTRIES          = ["USA", "India", "UK", "Germany", "Japan", "Canada",
                       "Australia", "France", "Brazil", "South Korea"]
CERTIFICATIONS     = ["CE", "FCC", "RoHS", "MFi Certified", "Dolby Atmos",
                       "THX Certified", "ENERGY STAR", "IP68", "IP67", "MIL-SPEC"]
YES_NO             = ["Yes", "No"]


def rand(pool):
    return random.choice(pool)


def build_spec_columns():
    """Return ordered list of (column_name, value_pool) tuples — 1000+ columns."""
    cols = []

    # ── Core specs (fixed set) ────────────────────────────────────────────────
    core = [
        ("brand",              None),   # filled from product dict
        ("sub_category",       None),
        ("sku",                None),   # generated
        ("model_number",       None),
        ("color",              COLOR_OPTIONS),
        ("ram",                RAM_OPTIONS),
        ("storage",            STORAGE_OPTIONS),
        ("processor",          PROCESSOR_OPTIONS),
        ("operating_system",   OS_OPTIONS),
        ("display_type",       DISPLAY_TYPES),
        ("display_size_inch",  [str(round(x * 0.1, 1)) for x in range(40, 160)]),
        ("resolution",         RESOLUTION_OPTIONS),
        ("refresh_rate",       REFRESH_RATES),
        ("battery_capacity",   BATTERY_OPTIONS),
        ("fast_charging",      CHARGING_OPTIONS),
        ("weight",             WEIGHT_OPTIONS),
        ("warranty",           WARRANTY_OPTIONS),
        ("customer_rating",    RATINGS),
        ("country_of_origin",  COUNTRIES),
        ("5g_support",         YES_NO),
        ("nfc_support",        YES_NO),
        ("bluetooth_version",  ["4.2", "5.0", "5.1", "5.2", "5.3"]),
        ("wifi_standard",      ["Wi-Fi 5", "Wi-Fi 6", "Wi-Fi 6E"]),
        ("usb_type",           ["USB-A", "USB-C", "Micro-USB", "Lightning", "Thunderbolt 4"]),
        ("water_resistance",   ["IP68", "IP67", "IP65", "None"]),
        ("front_camera_mp",    ["8MP", "12MP", "16MP", "32MP", "50MP"]),
        ("rear_camera_mp",     ["12MP", "48MP", "50MP", "64MP", "108MP", "200MP"]),
        ("video_resolution",   ["1080p", "4K", "8K"]),
        ("fingerprint_sensor", YES_NO),
        ("face_recognition",   YES_NO),
        ("stereo_speakers",    YES_NO),
        ("headphone_jack",     YES_NO),
        ("expandable_storage", YES_NO),
        ("stylus_support",     YES_NO),
        ("foldable",           YES_NO),
        ("touchscreen",        YES_NO),
        ("keyboard_included",  YES_NO),
        ("backlit_keyboard",   YES_NO),
        ("numeric_keypad",     YES_NO),
        ("gpu",                ["Intel Iris Xe", "NVIDIA RTX 3060", "NVIDIA RTX 4090",
                                 "AMD Radeon RX 7900", "Apple M2 GPU", "ARM Mali-G710"]),
        ("vram",               ["2GB", "4GB", "6GB", "8GB", "12GB", "16GB", "N/A"]),
        ("hdmi_ports",         ["0", "1", "2", "3"]),
        ("usb_ports",          ["1", "2", "3", "4"]),
        ("sd_card_slot",       YES_NO),
        ("sim_slots",          ["0", "1", "2", "eSIM"]),
        ("screen_to_body_ratio", [f"{x}%" for x in range(75, 96)]),
        ("pixel_density_ppi",  [str(x) for x in range(200, 600, 10)]),
        ("brightness_nits",    [str(x) for x in range(400, 2001, 100)]),
        ("hdr_support",        ["HDR10", "HDR10+", "Dolby Vision", "None"]),
        ("always_on_display",  YES_NO),
        ("certification",      CERTIFICATIONS),
    ]
    cols.extend(core)

    # ── Performance benchmarks ────────────────────────────────────────────────
    for i in range(1, 51):
        cols.append((f"benchmark_score_{i}", [str(random.randint(1000, 99999)) for _ in range(20)]))

    # ── Feature flags (boolean-like) ─────────────────────────────────────────
    features = [
        "has_wireless_charging", "has_reverse_charging", "has_infrared",
        "has_gyroscope", "has_accelerometer", "has_barometer", "has_compass",
        "has_proximity_sensor", "has_ambient_light_sensor", "has_depth_sensor",
        "has_lidar", "has_ultrawide_camera", "has_telephoto_lens",
        "has_optical_zoom", "has_digital_zoom", "has_night_mode",
        "has_portrait_mode", "has_slow_motion", "has_timelapse",
        "has_live_photo", "has_smart_hdr", "has_dolby_atmos_audio",
        "has_spatial_audio", "has_active_noise_cancellation",
        "has_transparency_mode", "has_voice_assistant", "has_smart_home_hub",
        "has_matter_support", "has_thread_support", "has_zigbee",
        "has_z_wave", "has_lte_modem", "has_mmwave_5g", "has_sub6_5g",
        "has_satellite_connectivity", "has_uwb", "has_aod",
        "has_gaming_mode", "has_cooling_system", "has_vapor_chamber",
        "has_carbon_fiber_body", "has_aluminum_body", "has_glass_back",
        "has_ceramic_back", "has_titanium_frame", "has_gorilla_glass",
        "has_sapphire_display", "has_anti_glare_coating",
        "has_privacy_screen", "has_blue_light_filter",
    ]
    for f in features:
        cols.append((f, YES_NO))

    # ── Connectivity details ──────────────────────────────────────────────────
    for i in range(1, 101):
        cols.append((f"connectivity_feature_{i}", CONNECTIVITY))

    # ── Software features ─────────────────────────────────────────────────────
    software = [
        "preinstalled_apps", "app_store", "cloud_service",
        "security_chip", "encryption_type", "biometric_auth",
        "parental_controls", "enterprise_management", "mdm_support",
    ]
    for s in software:
        cols.append((s, ["Yes", "No", "Optional", "Built-in"]))

    # ── Regional variants ────────────────────────────────────────────────────
    for country in ["us", "eu", "uk", "jp", "in", "au", "ca", "kr", "cn", "br"]:
        cols.append((f"available_in_{country}", YES_NO))
        cols.append((f"price_{country}_usd",
                     [str(round(random.uniform(50, 3000), 2)) for _ in range(30)]))
        cols.append((f"release_date_{country}",
                     [f"202{y}-{m:02d}-01" for y in range(1, 6) for m in range(1, 13)]))

    # ── Accessory compatibility ───────────────────────────────────────────────
    accessories = [
        "compatible_case", "compatible_charger", "compatible_earbuds",
        "compatible_watch", "compatible_keyboard", "compatible_stylus",
        "compatible_dock", "compatible_hub", "compatible_stand",
        "compatible_car_mount",
    ]
    for a in accessories:
        cols.append((a, YES_NO))

    # ── Sensor specs ─────────────────────────────────────────────────────────
    for i in range(1, 51):
        cols.append((f"sensor_{i}_name",
                     ["Accelerometer", "Gyroscope", "Magnetometer", "Barometer",
                      "LiDAR", "ToF Sensor", "UV Sensor", "Heart Rate", "SpO2",
                      "ECG", "Temperature", "Humidity", f"Sensor_{i}"]))
        cols.append((f"sensor_{i}_accuracy",
                     [f"{round(random.uniform(0.1, 99.9), 1)}%" for _ in range(20)]))

    # ── Port details ─────────────────────────────────────────────────────────
    for i in range(1, 31):
        cols.append((f"port_{i}_type",
                     ["USB-C 3.2", "USB-A 3.0", "HDMI 2.1", "DisplayPort 1.4",
                      "SD Card", "microSD", "3.5mm", "RJ45", "Thunderbolt 4",
                      "Lightning", f"Port_{i}"]))

    # ── Battery & power ───────────────────────────────────────────────────────
    for i in range(1, 51):
        cols.append((f"power_consumption_mode_{i}",
                     [f"{round(random.uniform(0.5, 150.0), 1)}W" for _ in range(20)]))

    # ── Display extras ────────────────────────────────────────────────────────
    for i in range(1, 51):
        cols.append((f"display_spec_{i}",
                     [f"Spec_{i}_value_{v}" for v in range(1, 11)]))

    # ── Camera specs ─────────────────────────────────────────────────────────
    for i in range(1, 51):
        cols.append((f"camera_spec_{i}",
                     [f"CamSpec_{i}_{v}" for v in range(1, 11)]))

    # ── Audio specs ───────────────────────────────────────────────────────────
    for i in range(1, 51):
        cols.append((f"audio_spec_{i}",
                     [f"AudioSpec_{i}_{v}" for v in range(1, 11)]))

    # ── Network specs ─────────────────────────────────────────────────────────
    for i in range(1, 51):
        cols.append((f"network_spec_{i}",
                     [f"NetSpec_{i}_{v}" for v in range(1, 11)]))

    # ── Thermal specs ─────────────────────────────────────────────────────────
    for i in range(1, 51):
        cols.append((f"thermal_spec_{i}",
                     [f"ThermalSpec_{i}_{v}" for v in range(1, 11)]))

    # ── Pad to ensure 1000+ ───────────────────────────────────────────────────
    existing = len(cols)
    needed = max(0, 1000 - existing)
    for i in range(1, needed + 50):
        cols.append((f"extra_spec_{i}",
                     [f"Value_{chr(65 + (i % 26))}_{j}" for j in range(1, 6)]))

    return cols


def generate_sku(product_name, idx):
    prefix = "".join(c for c in product_name.upper() if c.isalpha())[:4]
    return f"{prefix}-{idx:05d}-{''.join(random.choices(string.digits, k=4))}"


def main():
    # Read source electronics rows
    source_rows = []
    with open(SOURCE_FILE, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get("Product Category", "").strip() == "Electronics":
                source_rows.append(row)

    print(f"Electronics rows from source: {len(source_rows)}")

    # Duplicate rows to reach at least 100 rows
    while len(source_rows) < 100:
        source_rows.extend(source_rows[:max(1, 100 - len(source_rows))])
    source_rows = source_rows[:200]  # cap at 200

    # Mix in our product definitions for variety
    spec_cols = build_spec_columns()
    print(f"Spec columns generated: {len(spec_cols)}")

    # Build final fieldnames
    base_fields = ["transaction_id", "date", "product_name", "product_category",
                   "units_sold", "unit_price", "total_revenue", "region", "payment_method"]
    spec_field_names = [c[0] for c in spec_cols]
    all_fields = base_fields + spec_field_names

    print(f"Total columns: {len(all_fields)}")

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=all_fields)
        writer.writeheader()

        for idx, row in enumerate(source_rows):
            product_def = ELECTRONICS_PRODUCTS[idx % len(ELECTRONICS_PRODUCTS)]

            record = {
                "transaction_id":   row.get("Transaction ID", f"TXN{idx:05d}"),
                "date":             row.get("Date", "2024-01-01"),
                "product_name":     product_def["name"],
                "product_category": "Electronics",
                "units_sold":       row.get("Units Sold", "1"),
                "unit_price":       row.get("Unit Price", "0"),
                "total_revenue":    row.get("Total Revenue", "0"),
                "region":           row.get("Region", "North America"),
                "payment_method":   row.get("Payment Method", "Credit Card"),
            }

            for col_name, pool in spec_cols:
                if col_name == "brand":
                    record[col_name] = product_def["brand"]
                elif col_name == "sub_category":
                    record[col_name] = product_def["sub_category"]
                elif col_name == "sku":
                    record[col_name] = generate_sku(product_def["name"], idx)
                elif col_name == "model_number":
                    record[col_name] = f"MDL-{idx:04d}-{random.randint(100,999)}"
                else:
                    record[col_name] = rand(pool)

            writer.writerow(record)

    print(f"\nDone! Output: {OUTPUT_FILE}")
    print(f"  Rows : {len(source_rows)}")
    print(f"  Cols : {len(all_fields)}")


if __name__ == "__main__":
    main()
