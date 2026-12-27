# Mechanical Engineering Calculators (Browser Engines + Tests)

Four standalone, zero-dependency JavaScript calculation engines with bilingual (EN / TR) static HTML page builders and automated `pytest` + Node.js verification suites. All calculations run locally in the browser with no external CDN calls and no server upload.

Live demos on [serefkaya.info/tools/](https://serefkaya.info/tools/) ([Türkçe](https://serefkaya.info/tr/tools/)):

| # | Tool | Engine & Builder | Live (EN / TR) | Standards & Scope |
|---|---|---|---|---|
| 1 | **ISO 286-2 Fit & Thread Studio** | [`src/dis_tolerans.js`](src/dis_tolerans.js), [`dis_tolerans.py`](dis_tolerans.py) | [EN](https://serefkaya.info/tools/thread-tolerance/) · [TR](https://serefkaya.info/tr/tools/dis-ve-tolerans/) | ISO 286-2 (`1–500 mm`, H6–H9, F8, G7, JS7, K7, N7, P7 / f6–p6), ISO 261/262 metric coarse & fine, cutting/forming tap drills, ISO 273 clearance holes, DIN 974-1 counterbores, NPT / BSPP (G) reference tables, live SVG tolerance-band diagram, CSV/JSON export. |
| 2 | **Press Brake, V-Die & Multi-Bend DXF Studio** | [`src/abkant.js`](src/abkant.js), [`abkant.py`](abkant.py) | [EN](https://serefkaya.info/tools/press-brake/) · [TR](https://serefkaya.info/tr/tools/abkant-bukum/) | Air-bending tonnage (`F = 1.33 · L · t² · Rm / (1000 · V)`), V-die opening (`6t / 8t / 10t / 12t`), natural inside radius (`~0.16·V`), minimum flange & bend-radius warnings, multi-bend (`L / U / Z / Hat`) BA / OSSB / BD flat-pattern development, SVG profile & flat view, downloadable ASCII R12 DXF (`OUTER`, `BEND_UP`, `BEND_DOWN` layers validated with `ezdxf`). |
| 3 | **CNC Milling DFM & Cutting Parameters** | [`src/cnc_dfm.js`](src/cnc_dfm.js), [`cnc_dfm.py`](cnc_dfm.py) | [EN](https://serefkaya.info/tools/cnc-dfm/) · [TR](https://serefkaya.info/tr/tools/cnc-dfm/) | Spindle RPM, feed rate, MRR, spindle power estimate (specific cutting force `kc` & machine efficiency), roughing + finishing cutting-time estimate, and DFM checks (internal corner radius vs. end-mill radius, pocket depth-to-diameter L/D reach, minimum wall thickness, hole L/D, thread depth). Live pocket/corner SVG + JSON/CSV export. |
| 4 | **Bolted Joint Preload & Tightening Torque** | [`src/civata.js`](src/civata.js), [`civata.py`](civata.py) | [EN](https://serefkaya.info/tools/bolted-joint/) · [TR](https://serefkaya.info/tr/tools/civata-hesabi/) | ISO 898-1 property classes (`4.6` to `12.9`), ISO 261 coarse `M3–M30` stress areas, VDI 2230 pre-sizing preload (`FM`), Kellermann–Klein tightening torque (`MA = FM · (0.16·P + 0.58·d2·μG + 0.5·Dkm·μK)`), residual clamp force under axial load, friction slip safety under transverse shear, under-head bearing pressure, free-body SVG + JSON/CSV export. |

## Running the Test Suite

Requires **Python 3.10+** and **Node.js 18+**.

```bash
pip install -r requirements-dev.txt
pytest -q
```

Every `test_*.py` file executes the exact browser JavaScript module under Node.js and cross-checks outputs against independent textbook formulas, ISO/DIN reference tables, edge-case validation (`RangeError`), and `ezdxf` DXF parsing.

## Engineering Notice

All four calculators are engineering pre-sizing tools intended for rapid design checks and quoting preparation. Always verify final production parameters against governing standards, material certificates, tooling catalogs, and full structural/process calculations where required.

## License

MIT — see [`LICENSE`](LICENSE).
