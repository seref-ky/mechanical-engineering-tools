import json
import math
from pathlib import Path
import subprocess

import pytest

import tolerans_zinciri as page

ENGINE = Path(__file__).parent / "src" / "tolerans_zinciri.js"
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


def link(n=0,lo=-.03,hi=.03,sign=1,label="A"):
    return dict(label=label,nominal=n,lower=lo,upper=hi,sign=sign)


@pytest.mark.parametrize("cp", [1,1.33,1.67])
@pytest.mark.parametrize("k", [1,1.2,1.5,1.7])
def test_symmetric(cp,k):
    r = calc(rows=[link(20),link(19,-.04,.04,-1,"B")],cp_assumed=cp,k_mod=k,LSL=.93,USL=1.1)
    expected = dict(mean=1,T_wc=.07,WC_min=.93,WC_max=1.07,T_rss=.05,RSS_min=.95,RSS_max=1.05,
                    T_mod=.05*k,Mod_min=1-.05*k,Mod_max=1+.05*k,sigma=.05/(3*cp),
                    Cp=1.7*cp,Cpk=1.4*cp)
    for key,value in expected.items():
        assert r[key] == pytest.approx(value)
    assert r["wcStatus"] == r["rssStatus"] == "PASS"
    assert r["bottleneck"] == "B"
    assert [item["pct"] for item in r["pareto"]] == pytest.approx([64,36])
    assert r["pareto"][0]["wc_pct"] == pytest.approx(400/7)
    assert r["pareto"][0]["sigma"] == pytest.approx(.04/(3*cp))


def test_unilateral():
    r = calc(rows=[link(20,.01,.05),link(19.9,-.02,.05,-1,"B")])
    assert r["mean"] == pytest.approx(.115)
    assert r["WC_min"] == pytest.approx(.06)
    assert r["WC_max"] == pytest.approx(.17)
    assert r["T_rss"] == pytest.approx(math.sqrt(.001625))
    for key in ["pct","wc_pct"]:
        assert sum(item[key] for item in r["pareto"]) == pytest.approx(100)


@pytest.mark.parametrize("lo,hi", [(-6,6),(-4,4),(-3,3),(-2,2),(-1,1),(-.3,.2),
                                    (0,1),(1,2),(-5,-3),(-7,.1),(2.9,7)])
def test_probability(lo,hi):
    r = calc(rows=[link()],LSL=.01*lo,USL=.01*hi)
    probability = (math.erf(hi/math.sqrt(2))-math.erf(lo/math.sqrt(2)))/2
    assert r["P_in"] == pytest.approx(probability,abs=1.5e-7)
    assert r["DPMO"] == pytest.approx(1e6*(1-probability),abs=.15)


@pytest.mark.parametrize("ratio,status", [(.99,"FAIL"),(1,"WARN"),(1.329,"WARN"),(1.33,"PASS")])
def test_capability(ratio,status):
    r = calc(rows=[link()],LSL=-.03*ratio,USL=.03*ratio)
    assert r["rssStatus"] == status
    assert r["wcStatus"] == ("FAIL" if ratio<1 else "PASS")


@pytest.mark.parametrize("n,yield_fraction", [(0,0),(.1,1),(.2,1),(.3,0)])
def test_fixed(n,yield_fraction):
    r = calc(rows=[link(n,0,0)],LSL=.1,USL=.2)
    assert r["P_in"] == yield_fraction
    assert r["Cp"] is r["Cpk"] is r["bottleneck"] is None


def test_export():
    import csv
    import io

    label = 'Mil, "Ø"'
    r = calc(rows=[link(label=label),link(label="=5+4")])
    rows = list(csv.reader(io.StringIO(r["csv"])))
    assert ["input.rows.1","label",label] in rows
    assert ["input.rows.2","label","'=5+4"] in rows
    assert r["pareto"][1]["label"] == "=5+4"
    assert "result,DPMO," in r["csv"]


def test_example():
    r = calc()
    assert r["nominalGap"] == pytest.approx(.2)
    assert r["mean"] == pytest.approx(.28)
    assert r["WC_max"] == pytest.approx(.42)
    assert r["Cpk"] == pytest.approx(.97072534)


@pytest.mark.parametrize("bad", [
    dict(rows=[]),dict(rows=None),dict(rows=[None]),dict(rows=[link()]*13),
    dict(rows=[link(1,.05,.01)]),dict(rows=[link(sign=0)]),dict(rows=[link(label=" ")]),
    dict(rows=[link(n=-1)]),dict(rows=[link(hi=None)]),dict(rows=[link(lo="1")]),
    dict(LSL=1,USL=1),dict(LSL=2,USL=1),dict(USL=None),dict(cp_assumed=0),
    dict(cp_assumed=1.2),dict(k_mod=.99),dict(k_mod=1.71),dict(rows=[link(hi=1e200)])])
def test_invalid(bad):
    assert calc(**bad) is None
