import json
import subprocess
from pathlib import Path

import pytest

WEB = Path(__file__).resolve().parent


def js(expr):
    source = "const api=require('./src/dis_tolerans.js'); console.log(JSON.stringify(" + expr + "))"
    return json.loads(subprocess.check_output(["node", "-e", source], cwd=WEB))


@pytest.mark.parametrize("lang,path,other", [
    ("en", "/tools/thread-tolerance/", "/tr/tools/dis-ve-tolerans/"),
    ("tr", "/tr/tools/dis-ve-tolerans/", "/tools/thread-tolerance/"),
])
def test_page(lang, path, other):
    import dis_tolerans as page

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


@pytest.mark.parametrize("d,ES,es,ei", [
    (1,10,-2,-8),(3,10,-2,-8),(3.001,12,-4,-12),(6,12,-4,-12),
    (10,15,-5,-14),(16,18,-6,-17),(18,18,-6,-17),(18.01,21,-7,-20),
    (20,21,-7,-20),(30,21,-7,-20),(30.001,25,-9,-25),(50,25,-9,-25),
    (80,30,-10,-29),(120,35,-12,-34),(180,40,-14,-39),(250,46,-15,-44),
    (315,52,-17,-49),(400,57,-18,-54),(500,63,-20,-60),
])
def test_h7_g6(d, ES, es, ei):
    f = js(f"api.fit({d})")
    assert [f[k] for k in ("ES","EI","es","ei")] == [ES,0,es,ei]
    assert [f["min"],f["max"]] == [-es,ES-ei]
    assert [f["Dmax"],f["Dmin"],f["dmax"],f["dmin"]] == pytest.approx(
        [d+ES/1000,d,d+es/1000,d+ei/1000])


@pytest.mark.parametrize("d,shaft,ei,kind", [
    (16,"e7",-50,"Clearance"),(16,"f7",-34,"Clearance"),
    (16,"h6",-11,"Clearance"),(16,"h7",-18,"Clearance"),
    (16,"js6",-5.5,"Transition"),(16,"k6",1,"Transition"),
    (16,"m6",7,"Transition"),(16,"n6",12,"Transition"),
    (16,"p6",18,"Interference"),(65,"r6",41,"Interference"),
    (65.01,"r6",43,"Interference"),(160,"s6",100,"Interference"),
    (160.001,"s6",108,"Interference"),(500,"s6",252,"Interference")
])
def test_shafts(d, shaft, ei, kind):
    f = js(f"api.fit({d},'H7','{shaft}')")
    assert f["type"] == kind and f["ei"] == ei


def test_holes():
    assert js("['H6','H7','H8','H9','H11'].map(h=>api.fit(20,h).ES)") == [13,21,33,52,130]


@pytest.mark.parametrize("d,p,cut", [
    (2,.4,1.6),(8,1.25,6.8),(12,1.75,10.2),(36,4,32),
    (8,1,7),(10,1.25,8.8),(10,1,9),(12,1.5,10.5),(12,1.25,10.8),
    (14,1.5,12.5),(16,1.5,14.5),(20,1.5,18.5),(24,2,22)
])
def test_metric(d, p, cut):
    a = js(f"api.metric({d},{p})")
    assert a["drill"] == cut
    assert a["D1"] == pytest.approx(d-1.082532*p)
    assert a["form"] == pytest.approx(d-.442*p)
    assert d < min(a["clearance"]) < max(a["clearance"]) < a["bore"]


def test_counterbore():
    a = js("api.metric(8)")
    assert a["clearance"] == [8.4,9,10]
    assert [a["bore"],a["depth"]] == [15,8.6]


@pytest.mark.parametrize("family,size,tpi,od,cut", [
    ("NPT","1/8",27,10.287,8.4328),("NPT","1/4",18,13.716,11.1125),
    ("NPT","1/2",14,21.336,17.859375),("NPT","2",11.5,60.325,55.5625),
    ("G","1/8",28,9.728,8.8),("G","1/4",19,13.157,11.8),
    ("G","1/2",14,20.955,19),("G","2",11,59.614,57)
])
def test_pipe(family, size, tpi, od, cut):
    a = js(f"api.pipe('{family}','{size}')")
    assert [a["d"],a["drill"],a["p"]] == pytest.approx([od,cut,25.4/tpi])
    assert a["taper"] == ("1:16" if family == "NPT" else "0")


def test_quarter_npt():
    a = js("api.pipe('NPT','1/4')")
    assert a["tool"] == '7/16"' and round(a["L1"],2) == 5.79


@pytest.mark.parametrize("fmt", ["csv","json"])
def test_export(fmt):
    s = js(f"api.summary(api.fit(16),api.pipe('NPT','1/4'),'{fmt}')")
    if fmt == "csv":
        import csv
        assert ['thread_mm','tool','7/16"'] in list(csv.reader(s.splitlines()))
    else:
        assert json.loads(s)["fit_mm_deviations_um"]["min"] == 6


@pytest.mark.parametrize("expr", ["fit(.99)","fit(501)","fit(NaN)","fit(10,'H5')",
                                  "metric(8,2)","pipe('R','1/4')"])
def test_invalid(expr):
    assert js("(()=>{try{api."+expr+"}catch(e){return e.name}})()") == "RangeError"
