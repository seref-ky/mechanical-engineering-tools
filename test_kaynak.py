import json
import math
from pathlib import Path
import subprocess

import pytest

import kaynak as page

ENGINE = Path(__file__).parent / "src" / "kaynak.js"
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


@pytest.mark.parametrize("grade,fu,beta", [
    ("S235",360,.8),("S275",430,.85),("S355",490,.9),("S420",520,1),("S460",540,1)])
@pytest.mark.parametrize("joint,length,ix,iy,c,radius", [
    ("double_fillet",240,1920000,1440000,40,math.sqrt(5200)),
    ("perimeter_rect",360,6080000/3,8500000/3,40,math.sqrt(4100)),
    ("circular",90*math.pi,455625*math.pi,455625*math.pi,45,45)])
def test_combined(joint,length,ix,iy,c,radius,grade,fu,beta):
    r = calc(joint=joint,grade=grade,a=5,L=120,b=100,h=80,D=90,N=60,V=40,M=3,T=1)
    area = 5*length
    normal = 60000/area + 3e6*c/ix
    shear = 40000/area + 1e6*radius/(ix+iy)
    equivalent = math.sqrt(2*normal**2 + 3*shear**2)
    u1 = equivalent*beta*1.25/fu
    u2 = normal/math.sqrt(2)*1.25/(.9*fu)
    expected = dict(fu=fu,beta_w=beta,Aw=area,Ww=ix/c,Iw=ix+iy,Wt=(ix+iy)/radius,
                    sigma_n=normal,sigma_perp=normal/math.sqrt(2),tau_perp=normal/math.sqrt(2),
                    tau_par=shear,sigma_v=equivalent,U1=u1,U2=u2,U=max(u1,u2),
                    a_req=5*max(u1,u2),volume_cm3=.02875*length,mass_g=.02875*length*7.85)
    for key,value in expected.items():
        assert r[key] == pytest.approx(value), key


@pytest.mark.parametrize("gamma", [1,1.25,2])
@pytest.mark.parametrize("ratio", [.999,1.001])
def test_normal_cap(gamma,ratio):
    force = ratio*.9*490/gamma*math.sqrt(2)*1.2
    r = calc(gamma_M2=gamma,N=force,V=0,M=0,T=0)
    assert r["U2"] == pytest.approx(ratio)
    assert r["limit2"] == pytest.approx(.9*490/gamma)
    assert r["status"] == "FAIL"  # Combined criterion governs even in pure tension.


@pytest.mark.parametrize("a,status", [(2.99,"FAIL"),(3,"PASS"),(7,"PASS"),(7.01,"WARN")])
def test_detail(a,status):
    r = calc(a=a,t_min=10,N=0,V=0,M=0,T=0)
    assert r["status"] == status
    assert r["a_req"] == 0 and r["a_min"] == 3
    assert r["z"] == pytest.approx(math.sqrt(2)*a)


def test_export():
    r = calc(grade="S355")
    assert "input,grade,S355" in r["csv"] and "result,mass_g," in r["csv"]
    assert r["mass_g"] == pytest.approx(54.165)
    assert r["sigma_v"] == pytest.approx(185.256468)


def test_shear():
    r = calc(N=0,V=400,M=0,T=0)
    assert r["U2"] == 0 and r["status"] == "FAIL"
    assert r["sigma_v"] == pytest.approx(400/1.2*math.sqrt(3))
    assert calc(N=0,V=400,M=0,T=0,a=r["a_req"])["U"] == pytest.approx(1)


@pytest.mark.parametrize("bad", [
    dict(grade="S500"),dict(grade=["S235"]),dict(joint="other"),dict(a=0),dict(t_min=-1),
    dict(gamma_M2=.999),dict(gamma_M2=2.001),dict(gamma_M2=None),dict(L=0),dict(h=-2),
    dict(joint="perimeter_rect",b=0),dict(joint="circular",D=0),dict(N=-1),dict(V=None),
    dict(M="1"),dict(T=-1),dict(D=1e200,joint="circular")])
def test_invalid(bad):
    assert calc(**bad) is None
