import csv
import glob
import json
import os
import subprocess
import base64

# Profile configuration: filename -> (Display Name, Standard, Category ID, Category Name)
PROFILE_STEEL = {
    "winkelstahl":  ("Steel Angle EN 10056-1",               "EN 10056-1", "steel-angles",      "Steel Profiles/Steel Angles"),
    "flachstahl":   ("Flat Steel Bar EN 10058",              "EN 10058",   "flat-bars",         "Steel Profiles/Flat Bars"),
    "rundrohr":     ("Round Steel Tube EN 10255 / EN 10219", "EN 10255",   "round-tubes",       "Steel Profiles/Round Tubes"),
    "vierkantrohr": ("Square & Rectangular Tube EN 10219-2", "EN 10219-2", "rectangular-tubes", "Steel Profiles/Rectangular Tubes"),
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

    preview_rel = None
    if "preview" in doc and "data" in doc["preview"]:
        os.makedirs("previews", exist_ok=True)
        preview_rel = f"previews/{base}.png"
        with open(preview_rel, "wb") as pf:
            pf.write(base64.b64decode(doc["preview"]["data"]))


    # 1. Convert all used parameters + Length into free user parameters
    for p in doc["parameters"]:
        if p["name"] in param_cols or p["name"] == "Length":
            p.pop("owner", None)

    # 2. Add text parameter 'Size' if not present
    default_size = rows[0]["Size"].replace("L ", "").strip()
    if not any(p["name"] == "Size" for p in doc["parameters"]):
        doc["parameters"].append({
            "name": "Size",
            "expression": f"'{default_size}'",
            "unit": "Text",
            "value": 0.0,
            "comment": ""
        })

    # 3. Write configuration table into the .mitcad file
    config_rows = []
    lib_rows = {}
    name, std, cat_id, cat_name = PROFILE_STEEL.get(
        base, (base.capitalize(), "DIN/EN", base, f"Steel Profiles/{base.capitalize()}")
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
        **({"preview": preview_rel} if preview_rel else {}),
        "rows": lib_rows
    })
    print(f"OK: {mitcad_path} updated with {len(config_rows)} configurations.")

# 4. Regenerate mitcad-library.json
library = {
    "format": "mitcad-library",
    "version": 1,
    "id": "steel-profiles-din-en",
    "name": "Steel Profiles (DIN / EN)",
    "description": "Parametric European steel profiles according to DIN / EN standards",
    "library_version": "1.0.0",
    "license": "MIT",
    "authors": ["mm-cad"],
    "units": "mm",
    "categories": list(categories.values()),
    "components": components
}

with open("mitcad-library.json", "w", encoding="utf-8") as f:
    json.dump(library, f, indent=2)

subprocess.run(["git", "add", "*.mitcad", "*.csv", "mitcad-library.json", "build_library.py", "README.md", "previews/"], check=False)
subprocess.run(["git", "commit", "-m", "Update parametric steel profiles library"], check=False)

