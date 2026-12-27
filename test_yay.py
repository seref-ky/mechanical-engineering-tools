import json
import math
from pathlib import Path
import subprocess

import pytest

import yay as page

ENGINE = Path(__file__).parent / "src" / "yay.js"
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
    assert 'id="yay"' in html and 'aria-live="polite"' in html
    assert page.JS in html and f'lang="{lang}"' in html
    assert "JSON" in html and "CSV" in html
    assert page.yol(lang).endswith("/tools/" + page.SLUG[lang] + "/")
    assert ("Varsayımlar".lower() if lang == "tr" else "assumptions") in html.lower()


def test_reference():
    r = calc()
    assert r["status"] == "PASS"
    assert r["C"] == 8
    assert r["Kw"] == pytest.approx(31/28 + .615/8)
    assert r["k"] == 4.974365234375
    assert r["s"] == pytest.approx(50/r["k"])
    assert r["L1"] == pytest.approx(29.94846626)
    assert r["tau_0"] == pytest.approx(800/math.pi)
    assert r["tau_k"] == pytest.approx(301.5076715)
    assert r["SF_static"] == pytest.approx(891/301.5076715)
    assert r["Fc"] == pytest.approx(99.4873046875)
    assert r["tau_c"] == pytest.approx(599.9237116)
    assert r["margin"] == pytest.approx(.49742331)
    assert r["Lw"] == pytest.approx(160*math.pi)
    assert r["m"] == pytest.approx(160*math.pi**2*.00785)


@pytest.mark.parametrize("material,G,rho,Rm", [
    ("EN 10270-1 SH",81500,7850,1980), ("EN 10270-1 DH",81500,7850,1980),
    ("EN 10270-3 1.4310",73000,7900,1700), ("EN 10270-2 54SiCr6",79500,7850,2000)])
def test_wire(material,G,rho,Rm):
    r = calc(material=material)
    assert (r["G"],r["rho"],r["Rm"]) == (G,rho,Rm)
    assert r["fn"] == pytest.approx(.002/(2*math.pi*8*.016**2)*math.sqrt(G*1e6/(2*rho)))
    assert r["tau_adm_solid"] == pytest.approx(.56*Rm)


@pytest.mark.parametrize("end,nt,Ls", [
    ("closed_ground",10,20),("closed_unground",10,22),("open",8,18)])
def test_ends(end,nt,Ls):
    r = calc(end=end)
    assert (r["nt"],r["Ls"],r["s_max"]) == (nt,Ls,40-Ls)


@pytest.mark.parametrize("C,status", [(3.9,"WARN"),(4,"PASS"),(12,"PASS"),(20,"PASS"),(21,"WARN")])
def test_index(C,status):
    assert calc(D=2*C)["indexCheck"] == status


@pytest.mark.parametrize("ratio,status", [(0,"PASS"),(.9,"PASS"),(.901,"WARN"),(1,"FAIL"),(1.1,"FAIL")])
def test_travel(ratio,status):
    r = calc(F=ratio*99.4873046875)
    assert r["clash"] == r["status"] == status
    assert r["Sa"] == pytest.approx(20*(1-ratio))
    if not ratio:
        assert r["SF_static"] is None


@pytest.mark.parametrize("nu", [.5,.7,1,2])
def test_buckling(nu):
    r = calc(nu_b=nu,L0=160)
    g = 81500/206000
    sk = 80/(1-g)*(1-math.sqrt(1-(1-g)/(.5+g)*(math.pi/(10*nu))**2))
    assert r["s_buckling"] == pytest.approx(sk)
    assert r["buckling"] == ("FAIL" if 50/r["k"] >= sk else "PASS")
    assert r["solid"] == "FAIL"


def test_short_and_unloaded():
    assert calc(F=0)["s_buckling"] is None
    assert calc(F=200)["working"] == "FAIL"


def test_report():
    r = calc(d=2.01,na=7.5)
    assert r["Rm"] == 1840 and r["nt"] == 9.5
    assert r["csv"].startswith("group,key,value\r\ninput,d,2.01")
    assert "result,k," in r["csv"] and "result,fn," in r["csv"]


@pytest.mark.parametrize("bad", [dict(d=0),dict(d=.59),dict(d=7.1),dict(D=2),dict(D=1),
    dict(na=0),dict(na=-1),dict(F=-1),dict(F=None),dict(L0=20),dict(L0=19),
    dict(material="constructor"),dict(end="flat"),dict(nu_b=.6),dict(d="2"),dict(D=1e200)])
def test_invalid(bad):
    assert calc(**bad) is None
