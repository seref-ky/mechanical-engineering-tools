import json
import math
from pathlib import Path
import subprocess

import pytest

import mil_rulman as page

ENGINE = Path(__file__).parent / "src" / "mil_rulman.js"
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
    assert 'id="mil_rulman"' in html and 'aria-live="polite"' in html
    assert page.JS in html and f'lang="{lang}"' in html
    assert "JSON" in html and "CSV" in html
    assert page.yol(lang).endswith("/tools/" + page.SLUG[lang] + "/")
    assert ("Varsayımlar".lower() if lang == "tr" else "assumptions") in html.lower()


def test_reference():
    r = calc()
    assert r["status"] == "PASS"
    assert r["T"] == pytest.approx(150/math.pi)
    assert r["sigma_b"] == pytest.approx(52.15189175)
    assert r["tau_t"] == pytest.approx(15.56293381)
    assert r["sigma_vm"] == pytest.approx(58.70634156)
    assert r["sigma_vm_k"] == pytest.approx(93.9301465)
    assert r["SF_shaft"] == pytest.approx(3.93909744)
    assert calc(d=r["d_min"])["SF_shaft"] == pytest.approx(2)
    assert r["Ft"] == pytest.approx(12000/math.pi)
    assert r["tau_key"] == pytest.approx(12000/(math.pi*8*32))
    assert r["p_key"] == pytest.approx(12000/(math.pi*3*32))


@pytest.mark.parametrize("d,b,h,t1,t2", [
    (6,2,2,1.2,1),(8,2,2,1.2,1),(8.01,3,3,1.8,1.4),(12,4,4,2.5,1.8),
    (17,5,5,3,2.3),(22,6,6,3.5,2.8),(30,8,7,4,3.3),(30.01,10,8,5,3.3),
    (44,12,8,5,3.3),(50,14,9,5.5,3.8),(58,16,10,6,4.3),(65,18,11,7,4.4),
    (75,20,12,7.5,4.9),(85,22,14,9,5.4),(95,25,14,9,5.4),(110,28,16,10,6.4)])
def test_key(d,b,h,t1,t2):
    r = calc(d=d)
    assert [r[k] for k in ("b","h","t1","t2")] == [b,h,t1,t2]


@pytest.mark.parametrize("material,sy", [
    ("C45",370),("42CrMo4",650),("S355J2",355),("AISI 304",215),("Al 7075-T6",503)])
def test_yield(material,sy):
    assert calc(material=material)["sy"] == sy


@pytest.mark.parametrize("bearing,bore,D,B,C,C0", [
    ("6000",10,26,8,4.75,1.96),("6002",15,32,9,5.85,2.85),("6004",20,42,12,9.95,5),
    ("6005",25,47,12,11.9,6.55),("6006",30,55,13,13.8,8.3),("6008",40,68,15,17.8,11),
    ("6010",50,80,16,22.9,16),("6200",10,30,9,5.4,2.36),("6202",15,35,11,8.06,3.75),
    ("6204",20,47,14,13.5,6.55),("6205",25,52,15,14.8,7.8),("6206",30,62,16,20.3,11.2),
    ("6207",35,72,17,27,15.3),("6208",40,80,18,32.5,19),("6210",50,90,20,37.1,23.2),
    ("6212",60,110,22,55.3,36),("6304",20,52,15,16.8,7.8),("6305",25,62,17,23.4,11.6),
    ("6306",30,72,19,29.6,16),("6308",40,90,23,42.3,24),("6310",50,110,27,65,38)])
def test_catalogue(bearing,bore,D,B,C,C0):
    r = calc(bearing=bearing)
    assert [r[k] for k in ("bore","D","B","C","C0")] == [bore,D,B,C,C0]


@pytest.mark.parametrize("rel,a1", [(90,1),(95,.64),(98,.37),(99,.25)])
def test_life(rel,a1):
    r = calc(reliability=rel,Fa=0)
    assert r["P_eq"] == r["P0"] == 2
    assert r["s0"] == 3.9
    assert r["L10"] == pytest.approx(405.224)
    assert r["L10h"] == pytest.approx(4502.488889)
    assert r["Lna_h"] == pytest.approx(a1*4502.488889)


def test_combined():
    r = calc(Fr=1,Fa=.517,C0=10,f0=10,C=12)
    assert r["e"] == pytest.approx(.24)
    assert r["Y"] == pytest.approx(1.85)
    assert r["P_eq"] == pytest.approx(.56+1.85*.517)
    assert r["L10"] == pytest.approx((12/r["P_eq"])**3)


def test_axial():
    r = calc(Fr=0,Fa=10)
    assert r["P0"] == 5 and r["P_eq"] == 10
    assert r["rangeCheck"] == "WARN"


def test_limits():
    assert calc(hub="iron")["p_zul"] == 60
    assert calc(hub="aluminium")["pressure"] == "WARN"
    assert calc(L_key=2)["keyShear"] == "FAIL"
    assert calc(Fr=10)["staticCheck"] == "FAIL"
    assert calc(P=0,Mb=0)["SF_shaft"] is None
    assert calc(Mb=500)["shaft"] == "FAIL"


def test_report():
    r = calc(C=20)
    assert r["L10"] == 1000
    assert r["csv"].startswith("group,key,value\r\ninput,C,20")
    assert "result,L10,1000" in r["csv"]


@pytest.mark.parametrize("bad", [dict(n=0),dict(d=5.99),dict(d=111),dict(P=-1),dict(Mb=-2),
    dict(material="other"),dict(bearing="6201"),dict(hub="other"),dict(reliability=96),
    dict(Kt=.9),dict(L_key=0),dict(p_zul=0),dict(tau_zul=-1),dict(Fr=0,Fa=0),
    dict(Fr=-1),dict(Fa=-1),dict(f0=0),dict(C=0),dict(C0=-1),dict(C=None),dict(n="1500")])
def test_invalid(bad):
    assert calc(**bad) is None
