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
