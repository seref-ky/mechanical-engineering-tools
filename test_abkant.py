import io
import math

import ezdxf
import json
import subprocess
from pathlib import Path

import pytest

WEB = Path(__file__).resolve().parent


def js(expr):
    source = "const api=require('./src/abkant.js'); console.log(JSON.stringify(" + expr + "))"
    return json.loads(subprocess.check_output(["node", "-e", source], cwd=WEB))


@pytest.mark.parametrize("lang,path,other", [
    ("en", "/tools/press-brake/", "/tr/tools/abkant-bukum/"),
    ("tr", "/tr/tools/abkant-bukum/", "/tools/press-brake/"),
])
def test_page(lang, path, other):
    import abkant as page

    def head(language, title, summary, url, alt):
        assert title and summary and (language, url, alt) == (lang, path, other)
        return "<head>"

    def nav(language, url, alt):
        assert (language, url, alt) == (lang, path, other)
        return "<nav>"

    html = page.sayfa(lang, head, nav, lambda x: "<footer>", "")
    assert html.startswith("<head><nav>") and html.endswith("<footer>")
    assert page.JS in html and html.count("<svg") == 2
    assert 'lang="' + lang + '"' in html and "https://" not in html


def calc(**kwargs):
    return js("api.calculate("+json.dumps(dict({"t":2,"L":1000,"edges":[40,60]},**kwargs))+")")


@pytest.mark.parametrize("material,rm,k,limit", [
    ("S235JR",410,.44,.8),("DC01",340,.42,.8),("S355MC",550,.45,1.2),
    ("AISI 304",620,.46,.8),("Al 5052-H32",230,.38,1),("Al 6061-T6",310,.40,1.5)
])
def test_material(material,rm,k,limit):
    r = calc(material=material,R=2)
    assert (r["Rm"],r["K"],r["limit"]) == (rm,k,limit)
    assert r["crack"] == (limit>1)
    assert r["Rn"] == pytest.approx(2+2*k)
    assert r["kN"] == pytest.approx(1.33*4*rm/16)
    assert 0 < r["spring"][0] < r["spring"][1]


@pytest.mark.parametrize("factor",[6,8,10,12])
def test_die(factor):
    r = calc(factor=factor)
    assert r["V"] == 2*factor
    assert r["R"] == pytest.approx(.32*factor)
    assert r["bMin"] == pytest.approx(1.4*factor)


@pytest.mark.parametrize("angle",[30,45,60,90,105,120,135])
def test_allowance(angle):
    r = calc(angle=angle,R=3,V=20)
    a = math.radians(angle)
    assert r["BA"] == pytest.approx(a*3.88)
    assert r["OSSB"] == pytest.approx(5*math.tan(a/2))
    assert r["BD"] == pytest.approx(10*math.tan(a/2)-a*3.88)
    assert r["flat"] == pytest.approx(100-r["BD"])
    assert r["support"] == pytest.approx(10/math.sin(a/2)+3)


@pytest.mark.parametrize("length,press", [(500,25),(1000,25),(1500,30),(2000,40),(3000,63)])
def test_force(length,press):
    r = calc(L=length)
    assert r["kN"] == pytest.approx(.136325*length)
    assert r["tonsPerM"] == pytest.approx(136.325/9.80665)
    assert r["tons"] == pytest.approx(r["tonsPerM"]*length/1000)
    assert r["required"] == pytest.approx(1.25*r["tons"])
    assert r["press"] == press


@pytest.mark.parametrize("profile,dirs", [
    ("L",[1]),("U",[1,1]),("Z",[1,-1]),("Hat",[-1,1,1,-1])
])
def test_dxf(profile,dirs):
    edges = [37,61,83,52,26][:len(dirs)+1]
    params = dict(t=2,L=1234,profile=profile,edges=edges)
    r = calc(**params)
    bd = 2*4.56-3.44*math.pi/2
    flat = sum(edges)-len(dirs)*bd
    centres = [sum(edges[:i+1])-(i+.5)*bd for i in range(len(dirs))]
    assert [b["dir"] for b in r["bends"]] == dirs
    assert [b["x"] for b in r["bends"]] == pytest.approx(centres)
    assert r["flat"] == pytest.approx(flat)
    raw = js("api.dxf(api.calculate("+json.dumps(params)+"))")
    assert raw.isascii()
    doc = ezdxf.read(io.StringIO(raw, newline=None))
    assert doc.dxfversion == "AC1009" and not doc.audit().errors
    assert doc.layers.get("BEND").dxf.linetype == "DASHED"
    assert "DASHED" in doc.linetypes
    outer = list(doc.modelspace().query('LINE[layer=="OUTER"]'))
    bends = list(doc.modelspace().query('LINE[layer=="BEND"]'))
    assert len(outer) == 4 and len(bends) == len(dirs)
    corners = [(0,0),(flat,0),(flat,1234),(0,1234),(0,0)]
    for i,line in enumerate(outer):
        assert tuple(line.dxf.start)[:2] == pytest.approx(corners[i])
        assert tuple(line.dxf.end)[:2] == pytest.approx(corners[i+1])
    for x,line in zip(centres,bends):
        assert tuple(line.dxf.start) == pytest.approx((x,0,0))
        assert tuple(line.dxf.end) == pytest.approx((x,1234,0))


def test_flange_thresholds():
    a = calc(profile="Hat",edges=[11.2,10,16,14,8])
    assert a["short"] == [2,5] and a["caution"] == [1,2,4,5]
    assert a["valid"]


def test_overlap():
    assert not calc(profile="U",edges=[25,8,25])["valid"]
    assert js("(()=>{try{api.dxf(api.calculate({t:2,L:100,edges:[1,60]}))}catch(e){return e.name}})()") == "RangeError"


def test_radius_sensitivity():
    assert calc(R=2)["spring"][1] < calc(R=4)["spring"][1]
    assert not calc(material="Al 6061-T6", R=3)["crack"]


@pytest.mark.parametrize("param", ["t:0","t:NaN","V:0","R:-1","L:Infinity","angle:0","angle:180",
                                   "factor:7","profile:'U'","edges:[1,-1]","material:'x'"])
def test_invalid(param):
    expr = "api.calculate({t:2,L:100,edges:[40,60],"+param+"})"
    assert js("(()=>{try{"+expr+"}catch(e){return e.name}})()") == "RangeError"

