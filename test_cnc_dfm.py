import json
import math
from pathlib import Path
import subprocess

import pytest

import cnc_dfm as page

ENGINE = Path(__file__).parent / "src" / "cnc_dfm.js"
NODE = """
const api = require(process.argv[1]);
const input = JSON.parse(process.argv[2]);
try {
  const result = api.calculate(input);
  console.log(JSON.stringify({...result, csv:api.csv({input,result})}));
} catch (e) {
  if (!(e instanceof RangeError)) throw e;
  console.log("null");
}
"""


def calc(**values):
    return json.loads(subprocess.check_output(
        ["node", "-e", NODE, str(ENGINE.resolve()), json.dumps(values)], timeout=10))


@pytest.mark.parametrize("lang", ["en", "tr"])
def test_page(lang):
    def empty(*args, **kwargs):
        return ""

    html = page.sayfa(lang, empty, empty, empty, "")
    assert page.JS in html and f'lang="{lang}"' in html
    assert "JSON" in html and "CSV" in html
    assert page.yol(lang).endswith("/tools/" + page.SLUG[lang] + "/")
    assert ("Varsayımlar".lower() if lang == "tr" else "assumptions") in html.lower()


def test_aluminium():
    r = calc()
    assert r["rpm"] == pytest.approx(30000/math.pi)
    assert r["feed_mm_min"] == pytest.approx(1432.39449)
    assert r["mrr_cm3_min"] == pytest.approx(28.64789)
    assert r["net_kW"] == pytest.approx(.33422538)
    assert r["machine_kW"] == pytest.approx(.41778173)
    assert r["total_min"] == pytest.approx(7.238229)
    assert "result,net_kW," in r["csv"]


@pytest.mark.parametrize("material,rho,vc", [
    ("Al 6061-T6", 2.7, 300), ("Al 7075-T6", 2.81, 250), ("S235JR", 7.85, 160),
    ("C45", 7.85, 130), ("4140 QT", 7.85, 95), ("AISI 304", 7.93, 85),
    ("POM (Delrin)", 1.41, 300), ("ABS", 1.05, 200)])
def test_stock(material, rho, vc):
    r = calc(material=material, L=100, W=100, H=100, fill=25)
    assert r["actual_m_min"] == pytest.approx(vc)
    assert r["stock_kg"] == pytest.approx(rho)
    assert r["chips_kg"] == pytest.approx(.75*rho)
    assert r["part_kg"] == pytest.approx(.25*rho)


@pytest.mark.parametrize("field,key,values", [
    ("pocket", "pocketCheck", [(30,"PASS"),(31,"WARN"),(50,"WARN"),(51,"FAIL")]),
    ("depth", "holeCheck", [(24,"PASS"),(25,"WARN"),(48,"WARN"),(49,"FAIL")]),
    ("radius", "cornerCheck", [(0,"FAIL"),(4.99,"WARN"),(5,"PASS")]),
    ("wall", "wallCheck", [(.79,"FAIL"),(.8,"WARN"),(1.5,"WARN"),(1.51,"PASS")])])
def test_limits(field, key, values):
    for value, expected in values:
        assert calc(**{field:value})[key] == expected


@pytest.mark.parametrize("wall,status", [(1.49,"FAIL"),(1.5,"WARN"),(2.5,"WARN"),(2.51,"PASS")])
def test_polymer(wall, status):
    assert calc(material="ABS", wall=wall)["wallCheck"] == status


def test_corner_depth():
    assert calc(radius=5, pocket=30)["cornerCheck"] == "PASS"
    assert calc(radius=5, pocket=30.01)["cornerCheck"] == "WARN"


def test_rpm_cap():
    r = calc(D=5)
    assert r["rpm"] == 12000 and r["speedCheck"] == "WARN"
    assert r["feed_mm_min"] == 1800
    assert calc(D=5, limit=0)["rpm"] == pytest.approx(60000/math.pi)


def test_no_chips():
    assert calc(fill=100)["total_min"] == 0


@pytest.mark.parametrize("bad", [dict(D=0),dict(ae=11),dict(ap=-1),dict(fill=101),
    dict(vc=0),dict(hole=0),dict(radius=-1),dict(z=2.5),dict(material="other"),dict(fz=0)])
def test_invalid(bad):
    assert calc(**bad) is None
