# Mechanical Engineering Calculators (Browser Engines + Tests)

Eight standalone, zero-dependency JavaScript calculation engines with bilingual (EN / TR) static HTML page builders and automated `pytest` + Node.js verification suites (**403 passing tests**). All calculations run locally in the browser with no external CDN calls and no server upload.

Live demos on [serefkaya.info/tools/](https://serefkaya.info/tools/) ([Türkçe](https://serefkaya.info/tr/tools/)):

| # | Tool | Engine & Builder | Live (EN / TR) | Standards & Scope |
|---|---|---|---|---|
| 1 | **ISO 286-2 Fit & Thread Studio** | [`src/dis_tolerans.js`](src/dis_tolerans.js), [`dis_tolerans.py`](dis_tolerans.py) | [EN](https://serefkaya.info/tools/thread-tolerance/) · [TR](https://serefkaya.info/tr/tools/dis-ve-tolerans/) | ISO 286-2 (`1–500 mm`, H6–H9, F8, G7, JS7, K7, N7, P7 / f6–p6), ISO 261/262 metric coarse & fine, cutting/forming tap drills, ISO 273 clearance holes, DIN 974-1 counterbores, NPT / BSPP (G) reference tables, SVG tolerance-band diagram, CSV/JSON export. |
| 2 | **Press Brake, V-Die & Multi-Bend DXF Studio** | [`src/abkant.js`](src/abkant.js), [`abkant.py`](abkant.py) | [EN](https://serefkaya.info/tools/press-brake/) · [TR](https://serefkaya.info/tr/tools/abkant-bukum/) | Air-bending tonnage (`F = 1.33 · L · t² · Rm / (1000 · V)`), V-die opening (`6t–12t`), natural inside radius (`~0.16·V`), minimum flange & bend-radius checks, multi-bend (`L / U / Z / Hat`) BA / OSSB / BD flat-pattern development, SVG profile & flat view, downloadable ASCII R12 DXF (`OUTER`, `BEND_UP`, `BEND_DOWN` validated with `ezdxf`). |
| 3 | **CNC Milling DFM & Cutting Parameters** | [`src/cnc_dfm.js`](src/cnc_dfm.js), [`cnc_dfm.py`](cnc_dfm.py) | [EN](https://serefkaya.info/tools/cnc-dfm/) · [TR](https://serefkaya.info/tr/tools/cnc-dfm/) | Spindle RPM, feed rate, MRR, spindle power estimate (`kc` & machine efficiency), roughing + finishing cutting-time estimate, and DFM checks (internal corner radius vs. end-mill radius, pocket L/D reach, min. wall thickness, hole L/D, thread depth). Live pocket/corner SVG + JSON/CSV export. |
| 4 | **Bolted Joint Preload & Tightening Torque** | [`src/civata.js`](src/civata.js), [`civata.py`](civata.py) | [EN](https://serefkaya.info/tools/bolted-joint/) · [TR](https://serefkaya.info/tr/tools/civata-hesabi/) | ISO 898-1 property classes (`4.6` to `12.9`), ISO 261 coarse `M3–M30`, VDI 2230 pre-sizing preload (`FM`), Kellermann–Klein torque (`MA`), residual clamp force under axial load, friction slip safety under transverse shear, under-head bearing pressure, free-body SVG + JSON/CSV export. |
| 5 | **Helical Compression Spring Designer** | [`src/yay.js`](src/yay.js), [`yay.py`](yay.py) | [EN](https://serefkaya.info/tools/spring-designer/) · [TR](https://serefkaya.info/tr/tools/yay-hesabi/) | EN 13906-1 / DIN 2089 spring rate `k`, Wahl correction `Kw`, static & solid shear stress, clash allowance, slenderness & buckling stability check, first surge natural frequency `fn`, EN 10270-1/2/3 spring wires, parametric spring SVG + JSON/CSV export. |
| 6 | **Shaft, DIN 6885-A Keyway & ISO 281 Bearing Life** | [`src/mil_rulman.js`](src/mil_rulman.js), [`mil_rulman.py`](mil_rulman.py) | [EN](https://serefkaya.info/tools/shaft-bearing/) · [TR](https://serefkaya.info/tr/tools/mil-ve-rulman/) | Torque & combined bending/torsion von Mises check with notch factor `Kt`, automatic DIN 6885-A parallel key sizing (`d = 6–110 mm`) with key shear & hub bearing checks, ISO 281 deep-groove ball bearing `L10` / `L10h` / `Lna,h` reliability life (`60xx / 62xx / 63xx` table), cross-section SVG + JSON/CSV export. |
| 7 | **Fillet Weld Sizing (Eurocode 3)** | [`src/kaynak.js`](src/kaynak.js), [`kaynak.py`](kaynak.py) | [EN](https://serefkaya.info/tools/weld-sizing/) · [TR](https://serefkaya.info/tr/tools/kaynak-hesabi/) | EN 1993-1-8 §4.5.3.2 directional method (`σ⊥, τ⊥, τ∥, σv`) for S235–S460 across double-fillet, perimeter rectangle, and circular weld groups under combined `N + V + M + T`, detailing throat rules (`a ≥ 3 mm`, `a ≤ 0.7·tmin`), weld metal mass estimate, cross-section SVG + JSON/CSV export. |
| 8 | **Tolerance Stack-Up Analyzer (WC / RSS / Cp-Cpk)** | [`src/tolerans_zinciri.js`](src/tolerans_zinciri.js), [`tolerans_zinciri.py`](tolerans_zinciri.py) | [EN](https://serefkaya.info/tools/tolerance-stackup/) · [TR](https://serefkaya.info/tr/tools/tolerans-zinciri/) | Dynamic up-to-12-link bilateral/unilateral signed loop analysis: Worst-Case, 3σ RSS, Bender Modified RSS, `Cp` / `Cpk`, Gaussian yield & DPMO (`erf`), Pareto variance-contribution sensitivity ranking, interactive bell-curve & Pareto SVG + JSON/CSV export. |

## Running the Test Suite

Requires **Python 3.10+** and **Node.js 18+**.

```bash
pip install -r requirements-dev.txt
pytest -q
```

Every `test_*.py` file runs the exact browser JavaScript module under Node.js and cross-checks outputs against independent textbook formulas, ISO/DIN/EN reference tables, edge-case validation (`RangeError`), and `ezdxf` DXF parsing (**403/403 passing tests**).

## Engineering Notice

All eight calculators are engineering pre-sizing tools intended for rapid design checks and quoting preparation. Always verify final production parameters against governing standards, material certificates, tooling catalogs, and full structural/process calculations where required.

## License

MIT — see [`LICENSE`](LICENSE).
