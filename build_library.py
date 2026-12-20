import csv
import glob
import json
import os
import subprocess

# Konfiguration deiner Profile: Dateiname -> (Anzeigename, Norm, Kategorie-ID, Kategorie-Name)
PROFILE_META = {
    "winkelstahl": ("Winkelstahl EN 10056-1", "EN 10056-1", "winkelstahl", "Stahlprofile/Winkelstahl"),
    "flachstahl":  ("Flachstahl EN 10058",   "EN 10058",   "flachstahl",  "Stahlprofile/Flachstahl"),
    "rundrohr": ("Rundrohr Stahl EN 10255 / EN 10219", "EN 10255", "rundrohr", "Stahlprofile/Rundrohre"),
    "vierkantrohr": ("Quadrat- und Rechteckrohr EN 10219-2", "EN 10219-2", "vierkantrohr", "Stahlprofile/Vierkantrohre"),
}

categories = {}
components = []

for csv_path in sorted(glob.glob("*.csv")):
    base = os.path.splitext(csv_path)[0]
    mitcad_path = f"{base}.mitcad"
    if not os.path.exists(mitcad_path):
        continue

    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter=";")
        param_cols = [c for c in reader.fieldnames if c != "Size"]
        rows = list(reader)

    if not rows:
        continue

    with open(mitcad_path, "r", encoding="utf-8") as f:
        doc = json.load(f)

    # 1. Alle genutzten Parameter + Length zu freien Benutzerparametern machen
    for p in doc["parameters"]:
        if p["name"] in param_cols or p["name"] == "Length":
            p.pop("owner", None)

    # 2. Text-Parameter 'Size' anlegen, falls nicht vorhanden
    default_size = rows[0]["Size"].replace("L ", "").strip()
    if not any(p["name"] == "Size" for p in doc["parameters"]):
        doc["parameters"].append({
            "name": "Size",
            "expression": f"'{default_size}'",
            "unit": "Text",
            "value": 0.0,
            "comment": ""
        })

    # 3. Konfigurationstabelle in die .mitcad-Datei schreiben
    config_rows = []
    lib_rows = {}
    name, std, cat_id, cat_name = PROFILE_META.get(
        base, (base.capitalize(), "DIN/EN", base, f"Stahlprofile/{base.capitalize()}")
    )

    for r in rows:
        size_clean = r["Size"].replace("L ", "").strip()
        vals = {"Size": f"'{size_clean}'"}
        for col in param_cols:
            vals[col] = f"{r[col].strip()} mm"
        config_rows.append({"name": size_clean, "values": vals})
        lib_rows[size_clean] = {"standards": [std]}

    doc["configurations"] = {
        "options": ["Size", "Length"],
        "closed": True,
        "open": ["Length"],
        "parameters": param_cols,
        "default": default_size,
        "rows": config_rows
    }

    with open(mitcad_path, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2)

    categories[cat_id] = {"id": cat_id, "name": cat_name}
    components.append({
        "id": f"{base}-custom",
        "path": mitcad_path,
        "category": cat_id,
        "name": name,
        "standard": std,
        "designation": "{Size} L={Length}",
        "license": "MIT",
        "supplier": "stahl-shop24",
        "supplier_url": "https://www.stahl-shop24.de",
        "rows": lib_rows
    })
    print(f"OK: {mitcad_path} mit {len(config_rows)} Varianten aktualisiert.")

# 4. mitcad-library.json neu schreiben
library = {
    "format": "mitcad-library",
    "version": 1,
    "id": "eigene-stahlprofile",
    "name": "Eigene Stahlprofile",
    "description": "Eigene parametrische Stahlprofile",
    "library_version": "1.0.0",
    "license": "MIT",
    "authors": ["Matthias"],
    "units": "mm",
    "categories": list(categories.values()),
    "components": components
}

with open("mitcad-library.json", "w", encoding="utf-8") as f:
    json.dump(library, f, indent=2)

subprocess.run(["git", "add", "*.mitcad", "*.csv", "mitcad-library.json", "build_library.py"], check=False)
subprocess.run(["git", "commit", "-m", "Bibliothek automatisch aktualisiert"], check=False)
