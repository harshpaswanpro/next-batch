import json
import subprocess
from pathlib import Path

import pytest
import yaml

from bake.model import RULES, change, compare, cost, gap, improve, night, plan, times

ROOT = Path(__file__).resolve().parents[1]
C = yaml.safe_load((ROOT / "config.yml").read_text())


def test_every_product_is_baked_once():
    for r in RULES:
        assert sorted(x["n"] for x in plan(C, 3, r)) == list(range(C["runs"]))


def test_egg_and_nuts_always_force_a_wash():
    egg = {"oven": 180, "egg": True, "nuts": False, "cocoa": False}
    nuts, plain = {**egg, "egg": False, "nuts": True}, {**egg, "egg": False}
    assert change(C, egg, plain)[2] == change(C, nuts, plain)[2] == change(C, nuts, egg)[2] == C["wash"]
    assert change(C, plain, egg)[2] == 0


def test_line_never_does_two_things_at_once():
    o = plan(C, 5, "plan")
    s = times(C, o)
    for a, b, x, y in zip(s, s[1:], o, o[1:]):
        assert b["begin"] == pytest.approx(a["end"] + gap(C, x, y))


def test_search_never_makes_an_order_worse():
    for d in range(1, 15):
        o = night(C, d)
        assert improve(C, o)[1] <= cost(C, o)


def test_planned_order_loses_the_least_time_and_misses_the_fewest_trucks():
    r = compare(C, 25)
    assert all(r["plan"]["lost_hours"] < 0.65 * r[k]["lost_hours"] and r["plan"]["on_time"] >= r[k]["on_time"] for k in RULES[:3])


def test_web_page_gives_the_same_orders():
    js = "import{plan,score,RULES}from'./web/model.js';const c=JSON.parse(process.argv[1]);console.log(JSON.stringify(RULES.map(r=>[score(c,r),[1,2,3,4,5,6,7,8].map(d=>plan(c,d,r).map(x=>x.n))])))"
    c = {**C, "days": 20}
    got = json.loads(subprocess.run(["node", "--input-type=module", "-e", js, json.dumps(c)], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    want = compare(c)
    for r, (s, orders) in zip(RULES, got):
        assert s == pytest.approx(want[r])
        assert orders == [[x["n"] for x in plan(C, d, r)] for d in range(1, 9)]
