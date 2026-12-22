"""Whole-chain model (model/fullchain): checks that need no EXIOBASE download.
The full rebuild from the raw inputs is model/fullchain/run.sh (see its README)."""
import csv, json, os, shutil, subprocess, sys
from pathlib import Path
import pytest

ROOT = Path(__file__).parent.parent
F = ROOT / "model" / "fullchain"
pytestmark = pytest.mark.skipif(not F.exists(), reason="model/fullchain not present")
ADDS = {"Transport", "Communication"}


def lines():
    return [r for r in csv.DictReader(open(F / "out_1210/basket/basket_full_chain_lines.csv")) if r["line"] != "TOTAL"]


def test_headline_stored():
    b = json.load(open(F / "out_1210/basket/basket_full_chain.json"))
    assert round(b["total_full"]) == 12151 and round(b["total_recipe"]) == 7738
    i = json.load(open(F / "out_1210/intervals/basket_intervals.json"))
    p5, p50, p95, mean = i["totals"]["recipes_and_chain"]
    assert (round(p5), round(p95), round(mean)) == (11449, 13688, 12526) and i["draws"] == 20000
    held = i["conventions"]["held"]                                           # DJ ruling 2, 10 Dec 2026
    assert held == {"pharma_world_share": 0.0, "sea_share": 0.0, "food_loss_regime": "cascade_central"}
    lo, hi = i["lines"]["H_02"]["band"][:2]                                     # ruling 3: PERT bounds giving x/÷ 1.27 at 5 and 95 %
    assert abs(lo - 0.67053771) < 1e-8 and abs(hi - 1.45192614) < 1e-8


def test_line_table_adds_up():
    b = json.load(open(F / "out_1210/basket/basket_full_chain.json"))
    rows = lines()
    assert len(rows) == 59
    assert abs(sum(float(r["full_chain_kWh"]) for r in rows) - b["total_full"]) < 0.5      # lines printed to 0.01
    for need, (rec, full) in b["needs"].items():
        assert abs(sum(float(r["full_chain_kWh"]) for r in rows if r["need"] == need) - full) < 0.1, need


def test_survival_floor_split():
    rows = lines()
    floor = sum(float(r["full_chain_kWh"]) for r in rows if r["need"] not in ADDS)
    assert sum(r["need"] not in ADDS for r in rows) == 49
    assert round(floor) == 8902


def test_stage5_overlay_reproduces_stored_tables(tmp_path):
    m = tmp_path / "matrix_dk"
    shutil.copytree(F / "matrix_dk", m)
    env = dict(os.environ, PYTHONPATH=f"{m}{os.pathsep}{ROOT}")
    for script in ("stage5_sources_1208.py", "explain_basket.py"):
        r = subprocess.run([sys.executable, "-B", script, "stage3"], cwd=m, env=env, capture_output=True, text=True, timeout=600)
        assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    for f in sorted((F / "matrix_dk/stage3").iterdir()):
        assert (m / "stage3" / f.name).read_bytes() == f.read_bytes(), f.name


def test_v033_stored():
    """v0.3.3, DJ ruling of 22 Dec 2026: clothing and bedding at 60 kWh/kg (35 to 113.9), imported medicines drawn 0 to 0.45 around 0.15."""
    b = json.load(open(F / "out_1222/basket/basket_full_chain.json"))
    i = json.load(open(F / "out_1222/intervals/basket_intervals.json"))
    p5, p50, p95, mean = i["totals"]["recipes_and_chain"]
    assert (round(b["total_full"]), round(p5), round(p95)) == (11888, 11255, 13426) and i["draws"] == 20000
    assert b["lines"]["T_01"]["recipe_kWh"] == 4.0 * 60.0 and b["lines"]["T_02"]["recipe_kWh"] == 1.5 * 60.0
    top = 6000 * 0.691 / 10.1152 / 3.6 / 60
    for k in ("T_01", "T_02"):
        assert abs(i["lines"][k]["band"][0] - 35 / 60) < 1e-6 and abs(i["lines"][k]["band"][1] - top) < 1e-6
    t = b["lines"]["T_02"]; assert abs(t["const_kWh"] - t["parts"]["trade_kWh"]) < 1e-9      # shops' part of bedding does not follow the recipe's draws
    c = b["lines"]["T_01"]; assert abs(c["full_kWh"] - c["recipe_kWh"] * c["parts"]["U"] - c["const_kWh"]) < 1e-9      # no capital taken off clothing
    m = i["chain_bands"]["pharma_world_share"]
    assert (m["low"], m["central"], m["high"]) == (0.0, 0.15, 0.45)
    assert i["conventions"]["held"] == {"sea_share": 0.0, "food_loss_regime": "cascade_central"}


def test_v033_moves_only_what_was_ruled():
    """Against v0.3.2: only clothing and bedding change recipe; bedding's shop energy stays in kWh; the sum of the line changes is the change of the total."""
    old = json.load(open(F / "out_1219/basket/basket_full_chain.json")); new = json.load(open(F / "out_1222/basket/basket_full_chain.json"))
    A, B = old["lines"], new["lines"]
    assert set(A) == set(B)
    assert {k for k in A if abs(A[k]["recipe_kWh"] - B[k]["recipe_kWh"]) > 1e-9} == {"T_01", "T_02"}
    assert abs(sum(B[k]["full_kWh"] - A[k]["full_kWh"] for k in A) - (new["total_full"] - old["total_full"])) < 1e-6
    trade = lambda r: r["recipe_kWh"] * r["parts"]["U"] * r["parts"]["margin"]
    t = B["T_02"]
    assert abs((t["full_kWh"] - t["recipe_kWh"] * t["parts"]["U"]) / trade(dict(A["T_02"], parts=t["parts"])) - 1) < 1e-9
