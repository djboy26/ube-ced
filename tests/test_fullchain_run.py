"""Whole-chain model (model/fullchain), run from start to finish on the stored Danish block (worldtable/dk_stored), without the EXIOBASE download.
Step before these: run.sh rebuilds dk_stored from the raw files, and tools/check_release.py compares. Reviewer point R3-M4, 22 Dec 2026."""
import json, os, shutil, subprocess, sys
from pathlib import Path
import numpy as np
import pytest

ROOT = Path(__file__).parent.parent
F = ROOT / "model" / "fullchain"
OUT = F / "out_1222"
pytestmark = pytest.mark.skipif(not F.exists(), reason="model/fullchain not present")
DRAWS = 2000


@pytest.fixture(scope="module")
def run(tmp_path_factory):
    """A copy of the scripts and their inputs in an empty folder, every script run in it; returns that folder's model/fullchain."""
    top = tmp_path_factory.mktemp("chain"); f = top / "model/fullchain"; w = f / "worldtable"; v5 = top / "model/wave4/ube_model_v5"
    for d in (w / "data", f / "matrix_dk/stage3", v5): d.mkdir(parents=True)
    for s in (F / "worldtable").glob("*.py"): shutil.copy(s, w)
    for s in (F / "worldtable/data").glob("*.json"): shutil.copy(s, w / "data")
    for s in (F / "matrix_dk/stage3").glob("*.csv"): shutil.copy(s, f / "matrix_dk/stage3")
    for n in ("parameters_denmark_v5.json", "basket_denmark_v5.csv"): shutil.copy(ROOT / "model/wave4/ube_model_v5" / n, v5)
    shutil.copytree(F / "worldtable/dk_stored", w / "dk")
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    jobs = {n: [f"{n}.py", str(f / "out")] for n in ("basket_full_chain", "basket_sensitivity", "basket_scenarios")}
    jobs["draws"] = ["basket_intervals.py", str(f / "draws"), str(DRAWS)]
    jobs["draws_no_method_error"] = ["basket_intervals.py", str(f / "draws0"), str(DRAWS), "method=0"]
    logs = {k: open(top / f"{k}.log", "w+") for k in jobs}
    ps = {k: subprocess.Popen([sys.executable, "-I"] + a, cwd=w, env=env, stdout=logs[k], stderr=subprocess.STDOUT) for k, a in jobs.items()}
    for k, p in ps.items():
        code = p.wait(timeout=900); logs[k].seek(0); assert code == 0, f"{k}: " + logs[k].read()[-3000:]; logs[k].close()
    return f


@pytest.fixture(scope="module")
def model():
    """The model's modules, reading the stored block."""
    sys.path.insert(0, str(F / "worldtable"))
    try:
        import dk_block as db, basket_full_chain as bf, comparator as cmp, transport_trace as tt
    finally:
        sys.path.pop(0)
    old = db.D, bf.D; db.D = bf.D = str(F / "worldtable/dk_stored") + "/"
    fd, meta = cmp.load(db.D); data = db.load(); B = db.build(None, data)
    yield dict(db=db, bf=bf, cmp=cmp, tt=tt, fd=fd, meta=meta, data=data, B=B)
    db.D, bf.D = old


def same(a, b, path=""):
    if isinstance(a, dict):
        assert set(a) == set(b), path
        for k in a: same(a[k], b[k], f"{path}/{k}")
    elif isinstance(a, list):
        assert len(a) == len(b), path
        for i, (x, y) in enumerate(zip(a, b)): same(x, y, f"{path}[{i}]")
    elif isinstance(a, (int, float)) and not isinstance(a, bool): assert abs(a - b) <= 1e-9 * max(abs(a), 1.0), f"{path}: {a} {b}"
    else: assert a == b, path


# ---- the whole chain, start to finish
@pytest.mark.parametrize("name", ["basket_full_chain", "basket_sensitivity", "basket_scenarios"])
def test_run_gives_the_stored_result(run, name):
    same(json.load(open(OUT / f"basket/{name}.json")), json.load(open(run / f"out/{name}.json")))


def test_draws_agree_with_the_stored_range(run):
    new = json.load(open(run / "draws/basket_intervals.json")); ref = json.load(open(OUT / "intervals/basket_intervals.json"))
    assert new["draws"] == DRAWS and ref["draws"] == 20000
    a, b = new["totals"]["recipes_and_chain"], ref["totals"]["recipes_and_chain"]
    # four standard errors of a percentile (normal curve, SD 663) and of a mean, for 2,000 draws
    for i, se in ((0, 663 * 2.11), (1, 663 * 1.25), (2, 663 * 2.11), (3, 663.0)): assert abs(a[i] - b[i]) < 4 * se / DRAWS ** 0.5, (i, a[i], b[i])


def test_method_error_only_widens_the_chain(run):
    a = json.load(open(run / "draws/basket_intervals.json"))["totals"]; b = json.load(open(run / "draws0/basket_intervals.json"))["totals"]
    assert a["recipes_only"] == b["recipes_only"]                                  # same random numbers: the recipes do not notice
    width = lambda t: t["recipes_and_chain"][2] - t["recipes_and_chain"][0]
    assert width(b) < 0.85 * width(a) and abs(a["recipes_and_chain"][1] / b["recipes_and_chain"][1] - 1) < 0.01


# ---- the equations
def test_multipliers_solve_their_equation(model):
    """m = d + A'm + Am'mi (paper eq. A.3), checked by putting m back in and by summing the chain step by step instead of solving."""
    for name, V in model["B"]["var"].items():
        right = V["dd"] + V["A1"].T @ V["m"] + V["A2"].T @ V["mi"]
        assert np.abs(right - V["m"]).max() < 1e-9 * V["m"].max(), name
        step = V["dd"] + V["A2"].T @ V["mi"]; s = step.copy()
        for _ in range(400): step = V["A1"].T @ step; s += step
        assert np.abs(s - V["m"]).max() < 1e-9 * V["m"].max(), name


def test_industries_do_not_buy_energy_in_money(model):
    B = model["B"]
    for V in B["var"].values():
        for c in ("19000", "35000"):
            cap = V is B["var"]["K"]
            assert np.abs(V["A1"][B["ci"][c]] - (B["Kdd"][B["ci"][c]] if cap else 0)).max() < 1e-15 and np.abs(V["A2"][B["ci"][c]] - (B["Kmd"][B["ci"][c]] if cap else 0)).max() < 1e-15


# ---- what Danes use now (the comparator)
def test_comparator_counts_household_energy_once(model):
    """Changing what households pay for heat, power and fuel must not change the total: that energy is counted from the energy accounts."""
    cmp, B, fd, meta = (model[k] for k in ("cmp", "B", "fd", "meta")); base = cmp.danish_actual(B, fd, meta)["all_consumption"]
    other = {k: v.copy() for k, v in fd.items()}
    for side in ("dom", "imp"):
        for c in cmp.CARRIERS: other[f"ACPT__{side}"][B["ci"][c]] *= 3.0
        for c in cmp.SOLID_FUELS + cmp.WASTE_HEAT: more = 2.0 * other[f"ACP0450__{side}"][B["ci"][c]]; other[f"ACP0450__{side}"][B["ci"][c]] += more; other[f"ACPT__{side}"][B["ci"][c]] += more
    assert abs(cmp.danish_actual(B, other, meta)["all_consumption"] - base) < 1e-6
    assert cmp.money_route(B, other, meta) > base + 1000                          # and the total before the correction would have moved


def test_supply_of_household_energy_two_ways(model):
    """The supply chain of household energy from the primary factors (1,041 kWh) and from the money paid for that energy (1,197 kWh): same size, 13 % apart."""
    c, B, fd, meta = (model[k] for k in ("cmp", "B", "fd", "meta")); factors = c.supply_by_factors(B, meta); money = sum(c.counted_twice(B, fd).values())
    assert abs(factors / money - 1) < 0.2
    assert abs(c.danish_actual(B, fd, meta)["all_consumption"] - factors + money - c.money_route(B, fd, meta)) < 1e-6


def test_comparator_by_hand(model):
    """One person, two product classes with known multipliers: 1,000 kWh of power at 1.5 + 0.1, 100 kWh of heat at 0.8 + 0.1, 100 kWh of fuel at 1.1 + 0.05,
    a chair that took 200 kWh, a power bill whose chain is 70 kWh, pellets whose chain is 30 kWh, and heat from a waste plant whose chain is 20 kWh. Right answer 1,600 + 90 + 115 + 200 = 2,005."""
    cmp = model["cmp"]; codes = ["02000", "16000", "01000", "19000", "35000", "21000", "31000", "37390"]; ci = {c: i for i, c in enumerate(codes)}; z = np.zeros(len(codes)); G = cmp.GJ
    B = dict(ci=ci, pop=1.0, P=dict(pharma_world_share=1.0, fF=1.1, tail_fuel=0.05, fE=1.5, fH=0.8), var=dict(K=dict(m=np.ones(len(codes)) * G, mi=2 * np.ones(len(codes)) * G, tau=0.1)))
    fd = {f"{g}__{s}": z.copy() for g in cmp.MONEY + (cmp.HOME_ENERGY,) for s in ("dom", "imp")}
    fd["ACPT__imp"][ci["31000"]] = 100; fd["ACPT__dom"][ci["35000"]] = 70; fd["ACPT__imp"][ci["16000"]] = fd["ACP0450__imp"][ci["16000"]] = 15; fd["ACPT__dom"][ci["37390"]] = fd["ACP0450__dom"][ci["37390"]] = 20
    meta = dict(hh_direct=dict(delivered_electricity_EEL=1000 * G, delivered_district_heat_EFJV=100 * G, fuel_excl_ambient_plus_gasworks=100 * G))
    a = cmp.danish_actual(B, fd, meta)
    assert abs(a["all_consumption"] - 2005.0) < 1e-9 and abs(a["household_purchases"] - 200.0) < 1e-9
    assert {k: round(v, 9) for k, v in cmp.counted_twice(B, fd).items()} == dict(energy_carriers=70.0, firewood_pellets_straw=30.0, heat_from_waste_plants=20.0)


def test_share_of_danish_consumption():
    s = json.load(open(OUT / "basket/basket_sensitivity.json")); i = json.load(open(OUT / "intervals/basket_intervals.json"))["share_of_danish_consumption_pct"]["decent_living"]
    assert round(s["danish_actual"]["all_consumption"]) == 40534 and round(sum(s["energy_purchases_left_out"].values()), 1) == 1197.3
    assert round(100 * s["central"] / s["danish_actual"]["all_consumption"], 1) == round(i["central"], 1) == 29.3
    assert [round(i["both_drawn"][k], 1) for k in (0, 2)] == [27.5, 32.7] and [round(i["consumption_held"][k], 1) for k in (0, 2)] == [27.8, 33.1]


# ---- the travel lines
def test_travel_lines_rebuilt(model):
    t = model["tt"].travel(); q = model["tt"].intensities()
    assert round(t["TR_01L"], 1) == 1163.8 and round(t["TR_01E"], 1) == 136.7
    assert 33 < q["bus_fuel"] / 9.97 * 100 < 45                                    # litres of diesel per 100 km, the blind check's range
    d = model["tt"].travel(model["tt"].DANES); assert all(abs(x - y) < 1e-6 for x, y in zip((d["TR_01L"], d["TR_01E"]), model["tt"].traced()["danes"]))


def test_interval_variants_stored():
    v = json.load(open(OUT / "intervals/interval_variants.json")); r = {(x["method_half_width"], x["recipe_errors"].split()[0]): x["decent_living"] for x in v["rows"]}
    i = json.load(open(OUT / "intervals/basket_intervals.json"))["totals"]["recipes_and_chain"]
    assert [x for x in v["rows"] if x["headline"]] == [x for x in v["rows"] if x["method_half_width"] == 0.25 and x["recipe_errors"] == "independent"]
    assert [r[0.25, "independent"][k] for k in ("p05", "median", "p95", "mean")] == i
    width = lambda k: r[k]["p95"] - r[k]["p05"]
    assert width((0.0, "independent")) < width((0.25, "independent")) < width((0.25, "linked")) < width((0.5, "linked")) and width((0.25, "linked")) < width((0.25, "all"))
