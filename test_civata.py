import json
import math
from pathlib import Path
import subprocess

import pytest

import civata as page

ENGINE = Path(__file__).parent / "src" / "civata.js"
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


@pytest.mark.parametrize("size,area", [
    ("M3",5.03),("M4",8.78),("M5",14.2),("M6",20.1),("M8",36.6),
    ("M10",58),("M12",84.3),("M14",115),("M16",157),("M18",192),
    ("M20",245),("M22",303),("M24",353),("M27",459),("M30",561)])
def test_stress_area(size, area):
    assert calc(size=size)["As"] == pytest.approx(area, rel=.004)


@pytest.mark.parametrize("grade,rp", [
    ("4.8",320),("5.8",400),("8.8",640),("10.9",900),
    ("12.9",1080),("A2-70",450),("A4-80",600)])
def test_von_mises(grade, rp):
    r = calc(grade=grade)
    assert math.sqrt(r["sigmaZ"]**2 + 3*r["tauT"]**2) == pytest.approx(.75*rp)
    assert r["SF"] == pytest.approx(rp/r["sigmaMax"])


def test_m10():
    r = calc()
    assert r["FM"] == pytest.approx(21.94622)
    assert r["MA"] == pytest.approx(41.97430)
    assert r["Dkm"] == 13.5
    assert "result,MA," in r["csv"]
    assert 46 < calc(nu=.85)["MA"] < 50


def test_m12():
    r = calc(size="M12", grade="10.9")
    assert r["FM"] == pytest.approx(45.00081)
    assert r["MA"] == pytest.approx(101.6249)


def test_head():
    assert calc(size="M30",head="4762")["Dkm"] == 39
    assert calc(size="M30",head="4014")["Dkm"] == 39.5


@pytest.mark.parametrize("preset,mu", [("oil",.12),("dry",.15),("zinc",.14),("stainless",.22)])
def test_friction(preset, mu):
    r = calc(preset=preset)
    assert r["MA"] == pytest.approx(r["FM"]*(.159*1.5+.577*9.02572*mu+6.75*mu))
    assert (r["galling"] == "WARN") == (preset == "stainless")


def test_bearing_friction():
    r = calc(preset="custom", muK=.25)
    assert r["FM"] == calc()["FM"]
    assert r["MA"] > calc()["MA"]


def test_loading():
    r = calc(n=5, FA=50, FQ=10)
    assert r["FSmax"] == pytest.approx(r["FM"]+2)
    assert r["FKmin"] == pytest.approx(r["FM"]-8)
    assert r["SG"] == pytest.approx(5*r["FKmin"]*.15/10)
    assert r["shearMPa"] == pytest.approx(2000/(25*math.pi))


def test_unloaded():
    r = calc(FA=0,FQ=0)
    assert r["SG"] is None and r["shearFactor"] is None
    assert r["FSmax"] == r["FKmin"] == r["FM"]


def test_open():
    r = calc(FA=120)
    assert r["separation"] == r["status"] == "FAIL" and r["SG"] == 0


def test_overload():
    r = calc(FQ=500, FA=100, phi=1)
    assert r["yieldCheck"] == r["shear"] == r["slip"] == "FAIL"


@pytest.mark.parametrize("bad", [dict(n=0),dict(n=1.5),dict(phi=1.1),dict(muT=-1),
    dict(FA=-1),dict(FQ=-1),dict(nu=0),dict(size="M9"),dict(grade="0"),dict(head="X")])
def test_invalid(bad):
    assert calc(**bad) is None
