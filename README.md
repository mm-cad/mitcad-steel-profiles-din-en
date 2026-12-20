# MitCad Steel Profiles (DIN / EN)

A free parametric component library for **MitCad** featuring common European structural and merchant steel profiles according to **DIN / EN** standards (including standard fillets and customizable cut length `Length`).

## Included Profiles

* **Steel Angles (EN 10056-1 / DIN 1028 / DIN 1029)**
  * 55 sizes: `10x10x2 mm` up to `150x75x9 mm` (equal & unequal leg)
* **Flat Steel Bars (EN 10058)**
  * 104 sizes: `12x5 mm` up to `200x12 mm`
* **Round Steel Tubes (EN 10255 / EN 10219)**
  * 44 sizes: `10x2 mm` up to `139.7x3.6 mm` (including threaded pipe sizes)
* **Square & Rectangular Hollow Sections (EN 10219-2 / EN 10305-5)**
  * 43 sizes: `15x15x1.5 mm` up to `120x60x3 mm` (including outer and inner corner radii)

## Installation in MitCad

1. Open **MitCad** and go to **Manage › Libraries**.
2. Click **Add Library** and paste the URL of this repository:
   ```text
   https://github.com/mm-cad/mitcad-steel-profiles-din-en
   ```
3. Click **Fetch**.
4. When inserting a part into your design (**Insert Component from Library**), select the standard size under `Size` and enter the required cut length in `mm` under `Length`.

## Customizing & Adding Sizes (`build_library.py`)

All profile configurations are automatically generated from the `.csv` tables (semicolon-separated) and the master `.mitcad` models.

1. Add new dimensions to the corresponding `.csv` file (or create a new `.mitcad` + `.csv` pair and register it in `PROFILE_STEEL`).
2. Run the generator script:
   ```bash
   python3 build_library.py
   ```
3. Click **Fetch** in MitCad to update the library.

## License

MIT License – free to use for personal and commercial projects.


