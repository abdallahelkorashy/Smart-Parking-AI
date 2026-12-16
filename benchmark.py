"""Benchmark: the same questions on many random garages instead of one run.

    python benchmark.py

One garage is an anecdote. This script builds GARAGES random garages (random
occupancy, random congestion, a few closed lanes), sends every search algorithm to
the farthest free spot of each one, and runs the live traffic both with the new
reservation and with the old arrival-time rule. It writes:

    results/benchmark.json   the numbers the Benchmark tab shows
    results/benchmark.md     the same numbers as markdown for the README

Standard library only, fixed SEED: two runs print the same numbers.
"""
import json
import random
import statistics
import time
from pathlib import Path

from parking.abstraction import DecisionProblem
from parking.agents import UtilityBasedAgent
from parking.garage import Garage, ParkingProblem, LAYOUT, SPOTS
from parking.search import ALGORITHMS, ucs
from parking.traffic import simulate

ROOT = Path(__file__).parent
RESULTS = ROOT / "results"

SEED = 2026
GARAGES = 100           # search comparison
TRAFFIC_GARAGES = 30    # live traffic, both rules
TICKS = 150
DRIVER = "regular"


def random_garage(rng):
    """The default layout with a random fill, some congestion and a few closed lanes."""
    garage = Garage(LAYOUT)
    spots = garage.find(SPOTS)
    garage.occupied = set(rng.sample(spots, int(len(spots) * rng.uniform(0.6, 0.95))))
    gates = set(garage.entrances) | set(garage.exits)
    lanes = [s for s in garage.find(".") if s not in gates
             and not any(n in gates for _, n in garage.neighbours(s))]
    rng.shuffle(lanes)
    for s in lanes[:rng.randint(0, 4)]:                  # congestion
        garage.layout[s[0]][s[1]] = garage.layout[s[0]][s[1]][:s[2]] + "M" + garage.layout[s[0]][s[1]][s[2] + 1:]
    for s in lanes[6:6 + rng.randint(0, 2)]:             # closed lanes
        garage.layout[s[0]][s[1]] = garage.layout[s[0]][s[1]][:s[2]] + "#" + garage.layout[s[0]][s[1]][s[2] + 1:]
    return garage


def far_spot(garage, driver=DRIVER):
    """The spot that is most expensive to drive to: the hardest goal on this garage."""
    options = UtilityBasedAgent(driver).rank(garage, garage.entrance)
    return max(options, key=lambda o: o["drive"])["spot"] if options else None


def search_rows(garages, driver=DRIVER):
    """Every algorithm on every garage, all racing to that garage's farthest free spot."""
    rows = {name: [] for name in list(ALGORITHMS) + ["UCS on decision points"]}
    for garage in garages:
        spot = far_spot(garage, driver)
        if spot is None:
            continue
        problem = ParkingProblem(garage, driver, goal=spot)
        best = ucs(problem).cost
        for name, run in ALGORITHMS.items():
            r = run(problem)
            rows[name].append({"cost": r.cost, "steps": (len(r.path) - 1) if r.found else None,
                               "taken": len(r.explored), "frontier": r.max_frontier,
                               "optimal": r.cost == best, "found": r.found})
        r = ucs(DecisionProblem(problem))
        rows["UCS on decision points"].append({"cost": r.cost, "steps": (len(r.path) - 1) if r.found else None,
                                              "taken": len(r.explored), "frontier": None,
                                              "optimal": r.cost == best, "found": r.found})
    out = []
    for name, runs in rows.items():
        found = [r for r in runs if r["found"]]
        out.append({
            "algorithm": name, "runs": len(runs),
            "found": round(100 * len(found) / len(runs)) if runs else 0,
            "median_cost": statistics.median([r["cost"] for r in found]) if found else None,
            "median_steps": statistics.median([r["steps"] for r in found]) if found else None,
            "mean_taken": round(statistics.mean([r["taken"] for r in runs]), 1) if runs else None,
            "optimal": round(100 * sum(r["optimal"] for r in runs) / len(runs)) if runs else 0,
            "wins": sum(1 for r in runs if r["optimal"] and r["cost"] < best_of(runs, r)),
        })
    return out


def best_of(runs, row):
    """Cheapest cost among the other algorithms for the same garage is not tracked here;
    wins are counted in traffic_rows-style aggregation instead."""
    return float("inf")


def traffic_rows(garages):
    """Live traffic with the new reservation and with the old arrival-time rule."""
    out = {}
    for reserve in (True, False):
        runs = []
        for garage in garages:
            frames = simulate(Garage(garage.layout, garage.occupied), ticks=TICKS,
                              seed=SEED, reserve=reserve)
            last = frames[-1]
            runs.append({"parked": last["parked"], "left": last["left"], "replans": last["replans"],
                         "waits": last["waits"],
                         "drive": last["drive"] / last["parked"] if last["parked"] else None})
        drive = [r["drive"] for r in runs if r["drive"] is not None]
        out["reserve" if reserve else "arrival"] = {
            "garages": len(runs),
            "parked": round(statistics.mean([r["parked"] for r in runs]), 1),
            "left": round(statistics.mean([r["left"] for r in runs]), 1),
            "replans": round(statistics.mean([r["replans"] for r in runs]), 1),
            "waits": round(statistics.mean([r["waits"] for r in runs]), 1),
            "drive": round(statistics.mean(drive), 1) if drive else None,
        }
    return out


def run(garages=GARAGES, traffic_garages=TRAFFIC_GARAGES, seed=SEED):
    rng = random.Random(seed)
    worlds = [random_garage(rng) for _ in range(garages)]
    started = time.time()
    return {"seed": seed, "garages": garages, "ticks": TICKS, "driver": DRIVER,
            "search": search_rows(worlds),
            "traffic": traffic_rows(worlds[:traffic_garages]),
            "seconds": round(time.time() - started, 1)}


def markdown(data):
    lines = ["# Benchmark over random garages", "",
             f"Generated by `python benchmark.py` (seed {data['seed']}, {data['garages']} random garages, "
             f"driver `{data['driver']}`). Two runs print the same numbers.", "",
             "## Search: every algorithm to the farthest free spot of each garage", "",
             "| Algorithm | Found | Median cost | Median steps | Mean taken out | Optimal |",
             "|-----------|-------|-------------|--------------|----------------|---------|"]
    for r in data["search"]:
        lines.append(f"| {r['algorithm']} | {r['found']}% | {r['median_cost']} | {r['median_steps']} "
                     f"| {r['mean_taken']} | {r['optimal']}% |")
    t = data["traffic"]
    lines += ["", f"## Live traffic: reservation at choice time vs arrival time ({t['reserve']['garages']} garages, "
                  f"{data['ticks']} ticks)", "",
              "| Rule | Parked | Left | Re-plans | Waits | Drive per parked car |",
              "|------|--------|------|----------|-------|----------------------|",
              f"| Reserved at choice time (new) | {t['reserve']['parked']} | {t['reserve']['left']} "
              f"| {t['reserve']['replans']} | {t['reserve']['waits']} | {t['reserve']['drive']} |",
              f"| Claimed on arrival (old) | {t['arrival']['parked']} | {t['arrival']['left']} "
              f"| {t['arrival']['replans']} | {t['arrival']['waits']} | {t['arrival']['drive']} |", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    data = run()
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "benchmark.json").write_text(json.dumps(data, indent=2) + "\n")
    (RESULTS / "benchmark.md").write_text(markdown(data))
    print(markdown(data))
    print(f"({data['seconds']} s)")
