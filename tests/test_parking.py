"""Expected numbers come straight from the section slides.

Run with `python -m unittest` from the repository root, or directly as
`python tests/test_parking.py` (the path line below makes both work).
"""
import json
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from parking.abstraction import DecisionProblem
from parking.adversarial import TreeGame, ParkingDuel, search_game, play, rival_start
from parking.agents import compare
from parking.garage import Garage, ParkingProblem, DRIVERS, SPOTS
from parking.genetic import roulette, one_point, bit_flip, Assignment, evolve, evolve_best
from parking.problem import SLIDE_MAP
from parking.traffic import ExitProblem, simulate
from parking.lab import alphabeta_trace, genetic_example, heuristic_experiment, inflated_map, trace_best_first
from parking.search import ALGORITHMS, bfs, ucs, greedy, astar


def lane_network(garage, start):
    """Cells a car can drive to from `start` without crossing a spot, a wall or a lift."""
    seen, queue = {start}, [start]
    for s in queue:
        for _, n in garage.neighbours(s):
            if n not in seen and garage.cell(n) not in SPOTS + "#L":
                seen.add(n)
                queue.append(n)
    return seen


class Slides(unittest.TestCase):
    def test_s5_map(self):
        for run, cost, taken in ((ucs, 5, 7), (greedy, 10, 3), (astar, 5, 4)):
            r = run(SLIDE_MAP)
            self.assertEqual((r.cost, len(r.explored)), (cost, taken), run.__name__)

    def test_s6_minimax(self):
        self.assertEqual(search_game(TreeGame([[3, 12, 8], [2, 4, 6], [14, 5, 2]]))["value"], 3)

    def test_s6_alpha_beta(self):
        for tree, leaves, total in (([[[3, 5], [6, 9]], [[1, 2], [0, -1]]], 5, 8),
                                    ([[5, 6, 7], [3, 9, 1], [8, 4, 6]], 6, 9)):
            a = search_game(TreeGame(tree))
            m = search_game(TreeGame(tree), prune=False)
            self.assertEqual((a["value"], a["leaves"], m["value"], m["leaves"]), (5, leaves, 5, total))

    def test_s7_operators(self):
        pop, fit = ["0110", "1001", "0011", "1100"], [84, 99, 51, 96]
        self.assertEqual([roulette(pop, fit, r) for r in (.31, .83, .12, .47)],
                         ["1001", "1100", "0110", "1001"])
        self.assertEqual(one_point("1001", "1100", 2), ("1000", "1101"))
        self.assertEqual(bit_flip("1000", 2), "1010")


class Parking(unittest.TestCase):
    def test_all_algorithms_park_legally(self):
        for driver, kinds in DRIVERS.items():
            g = Garage()
            p = ParkingProblem(g, driver)
            for name, run in ALGORITHMS.items():
                r = run(p)
                self.assertTrue(r.found, name)
                self.assertIn(g.cell(r.path[-1]), kinds)
                for a, b in zip(r.path, r.path[1:]):
                    self.assertIn(b, [p.result(a, x) for x in p.actions(a)])

    def test_optimality_and_abstraction(self):
        for spot in Garage().find("PHE"):
            p = ParkingProblem(Garage(), "regular", goal=spot) if Garage().cell(spot) == "P" else None
            if p:
                best = ucs(p).cost
                self.assertEqual(astar(p).cost, best)
                self.assertEqual(ucs(DecisionProblem(p)).cost, best)
                for start in p.starts():            # one per entrance: h is admissible at each
                    self.assertLessEqual(p.h(start), ucs(ParkingProblem(Garage(), "regular",
                                                                       start=start, goal=spot)).cost)

    def test_full_garage(self):
        g = Garage()
        g.occupied = set(g.find("PHE"))
        for run in (bfs, ucs, astar, greedy):
            self.assertFalse(run(ParkingProblem(g)).found)

    def test_duel(self):
        g = Garage()
        spots = [(0, 4, 3), (0, 5, 3)]
        out = play(ParkingDuel(g, g.entrance, rival_start(g, g.entrance, spots), spots), depth=4)
        self.assertLessEqual(out["alphabeta_leaves"], out["minimax_leaves"])

    def test_the_duel_starts_at_two_different_entrances(self):
        """Both cars drive in through a gate, and not the same one: the rival used to
        appear in the middle of the floor."""
        g = Garage()
        spots = [(0, 4, 3), (0, 5, 3)]
        me, rival = g.entrance, rival_start(g, g.entrance, spots)
        self.assertIn(me, g.entrances)
        self.assertIn(rival, g.entrances)
        self.assertNotEqual(me, rival)
        duel = ParkingDuel(g, me, rival, spots)
        self.assertIn(duel.start[0], g.entrances)                  # ours is a gate
        self.assertIn(duel.start[1], g.entrances)                  # so is the rival's
        self.assertNotEqual(duel.start[0], duel.start[1])
        self.assertNotIn(rival, duel.actions(duel.start))          # never on our cell

    def test_lab_matches_slides(self):
        t = trace_best_first(SLIDE_MAP, "A*")
        self.assertEqual((t["path"], t["cost"], len(t["rows"])), (["S", "B", "D", "G"], 5, 4))
        self.assertEqual(trace_best_first(SLIDE_MAP, "Greedy")["cost"], 10)
        bad = trace_best_first(inflated_map(D=9), "A*")
        self.assertEqual((bad["path"], bad["cost"]), (["S", "A", "E", "G"], 9))
        ab = alphabeta_trace([[[3, 5], [6, 9]], [[1, 2], [0, -1]]])
        self.assertEqual((ab["value"], ab["leaves"], ab["cuts"]), (5, 5, ["E", "C"]))
        ex = genetic_example()
        self.assertEqual((ex["avg_after"], ex["best_after"]), (93.5, 100))
        rows = heuristic_experiment()["rows"]
        self.assertTrue(rows[0]["optimal"] and rows[1]["optimal"])
        self.assertLessEqual(rows[1]["taken"], rows[0]["taken"])

    def test_traffic(self):
        g = Garage()
        frames = simulate(g, ticks=120)
        self.assertGreater(frames[-1]["parked"], 0)
        self.assertTrue(all(0 <= f["rate"] <= 100 for f in frames))

    def test_genetic(self):
        problem = Assignment(Garage(), ["regular"] * 6 + ["accessible", "electric"])
        out = evolve(problem, generations=80)
        self.assertEqual(len(set(out["best"])), 8)
        self.assertEqual(out["history"], sorted(out["history"], reverse=True))

    def test_genetic_beats_first_come_on_a_full_garage(self):
        """S7 is only worth showing when spots are scarce: there the GA has to beat the greedy baseline."""
        from server import busy_garage
        cars = ["regular"] * 8 + ["accessible"] * 2 + ["electric"] * 2
        random.Random(3).shuffle(cars)
        problem = Assignment(busy_garage(Garage(), cars), cars)
        best = evolve_best(problem, runs=8)
        self.assertEqual(len(set(best["best"])), 12)
        self.assertLess(best["cost"], problem.cost(problem.first_come()))

    def test_agents(self):
        rows = compare(100)
        self.assertEqual(len(rows), 5)
        self.assertLess(rows[3]["score"], rows[0]["score"])

    def test_committed_agents_json_matches_a_fresh_run(self):
        """results/agents.json is what the Agents tab shows, so it has to match the code."""
        from make_results import agent_rows
        path = Path(__file__).resolve().parent.parent / "results" / "agents.json"
        data = json.loads(path.read_text())
        self.assertEqual(data["episodes"], 500)
        self.assertEqual(data["agents"]["regular"], agent_rows())


class Gates(unittest.TestCase):
    """Several entrances and several exits, on both floors, and a real way out."""

    def test_more_than_one_entrance_and_exit(self):
        g = Garage()
        self.assertGreaterEqual(len(g.entrances), 2)
        self.assertGreaterEqual(len(g.exits), 2)
        self.assertEqual(len({e[0] for e in g.entrances}), 2)      # both floors
        self.assertEqual(len({e[0] for e in g.exits}), 2)
        self.assertEqual(set(g.entrances) & set(g.exits), set())   # a gate is in or out

    def test_every_spot_is_reachable_from_some_entrance(self):
        for driver, kinds in DRIVERS.items():
            g = Garage()
            for spot in g.find(kinds):
                self.assertTrue(ucs(ParkingProblem(g, driver, goal=spot)).found, (driver, spot))

    def test_multi_start_is_the_best_entrance(self):
        g = Garage()
        for driver in DRIVERS:
            goal = (0, 2, 2)
            multi = ucs(ParkingProblem(g, driver, goal=goal)).cost
            single = [ucs(ParkingProblem(g, driver, start=e, goal=goal)).cost for e in g.entrances]
            self.assertEqual(multi, min(single))
            self.assertEqual(astar(ParkingProblem(g, driver, goal=goal)).cost, multi)

    def test_every_gate_has_a_lane_path_into_the_garage(self):
        """A gate is only a gate if a car can drive from it into the garage without
        crossing a spot, a wall or the people lift."""
        g = Garage()
        for gate in g.entrances + g.exits:
            reach = lane_network(g, gate)
            self.assertEqual(len({s[0] for s in reach}), 2, gate)      # it reaches both floors
            serves = {n for s in reach for _, n in g.neighbours(s) if g.cell(n) in SPOTS}
            self.assertTrue(serves, gate)                              # and it leads to spots

    def test_a_car_drives_out_through_an_exit(self):
        g = Garage()
        for spot in g.find("PHE")[::25]:
            r = ucs(ExitProblem(g, spot))
            self.assertTrue(r.found, spot)
            self.assertIn(r.path[-1], set(g.exits))


class Ramp(unittest.TestCase):
    """The ramp joins the R cell of one floor to the R cell of the floor above."""

    def test_ramp_arrives_on_the_same_cell_one_floor_up(self):
        g = Garage()
        links = g.ramp_links()
        self.assertTrue(links)
        for start, arrival in links:
            self.assertNotEqual(start[0], arrival[0])                  # it changes floor
            self.assertEqual(start[1:], arrival[1:])                   # same row and column
            self.assertEqual(g.cell(arrival), "R")                     # the ramp cell above
            self.assertEqual(g.step_cost(start, arrival), 5)           # and it costs 5
        # every ramp has a way back down, so the two floors are connected both ways
        self.assertEqual({(a, s) for s, a in links}, set(links))

    def test_ramp_cannot_drop_a_car_somewhere_it_could_not_reach(self):
        """The car lands on the other floor's ramp cell, which sits on that floor's own
        lane network: the ramp is a cost, not a way through a wall into a sealed pocket."""
        g = Garage()
        links = g.ramp_links()
        self.assertTrue(links)
        for _, arrival in links:
            self.assertIn(arrival, lane_network(g, arrival))
            gate = next(e for e in g.exits if e[0] == arrival[0])
            self.assertIn(arrival, lane_network(g, gate))              # reachable from a gate
            self.assertFalse(g.cell(arrival) in SPOTS + "#L")

    def test_a_round_trip_returns_to_the_start(self):
        """Up and back down lands on the cell the car left, for 10 in total."""
        g = Garage()
        p = ParkingProblem(g, "regular")
        for start, arrival in g.ramp_links():
            up, back = ("RampUp", "RampDown") if arrival[0] > start[0] else ("RampDown", "RampUp")
            self.assertIn(up, p.actions(start))
            self.assertIn(back, p.actions(arrival))
            self.assertEqual(p.result(arrival, back), start)
            self.assertEqual(p.action_cost(start, up, arrival)
                             + p.action_cost(arrival, back, start), 10)

    def test_the_lift_is_not_a_car_path(self):
        g = Garage()
        p = ParkingProblem(g, "regular")
        for lift in g.lifts:
            self.assertFalse(p.can_enter(lift))
        for driver in DRIVERS:
            for name, run in ALGORITHMS.items():
                path = run(ParkingProblem(g, driver)).path
                self.assertFalse([s for s in path if g.cell(s) == "L"], (driver, name))


class Traffic(unittest.TestCase):
    """The race for one spot, and occupancy accounting when cars drive out."""

    def test_reservation_removes_the_race(self):
        new, old = [], []
        for seed in (1, 7, 11, 23):
            new.append(simulate(Garage(), ticks=150, seed=seed, reserve=True)[-1])
            old.append(simulate(Garage(), ticks=150, seed=seed, reserve=False)[-1])
        self.assertEqual(sum(r["replans"] for r in new), 0)        # nobody loses a claimed spot
        self.assertGreater(sum(r["replans"] for r in old), 0)      # the old rule did lose spots
        # throughput is unchanged: the point is the wasted trip, not more cars parked
        self.assertLessEqual(abs(sum(r["parked"] for r in new) - sum(r["parked"] for r in old)), 2)

    def test_one_car_per_spot_and_occupancy_matches(self):
        for seed in range(3):
            for frame in simulate(Garage(), ticks=120, seed=seed):
                self.assertEqual(len(frame["occupied"]), frame["parked_now"])
                self.assertLessEqual(frame["rate"], 100)

    def test_cars_do_leave_the_garage(self):
        last = simulate(Garage(), ticks=150, seed=3)[-1]
        self.assertGreater(last["left"], 0)
        self.assertGreater(last["parked"], 0)


class Benchmark(unittest.TestCase):
    """The benchmark has to be repeatable and its committed copy has to be current."""

    def test_benchmark_is_reproducible(self):
        import benchmark
        a, b = benchmark.run(garages=3, traffic_garages=1), benchmark.run(garages=3, traffic_garages=1)
        self.assertEqual(a["search"], b["search"])
        self.assertEqual(a["traffic"], b["traffic"])

    def test_committed_benchmark_is_consistent(self):
        import benchmark
        data = json.loads((Path(__file__).resolve().parent.parent / "results" / "benchmark.json").read_text())
        self.assertEqual((data["seed"], data["garages"]), (benchmark.SEED, benchmark.GARAGES))
        names = [r["algorithm"] for r in data["search"]]
        self.assertEqual(len(names), 7)
        best = {r["algorithm"]: r["optimal"] for r in data["search"]}
        self.assertEqual((best["UCS"], best["A*"], best["UCS on decision points"]), (100, 100, 100))
        self.assertEqual(data["traffic"]["reserve"]["replans"], 0)


if __name__ == "__main__":
    unittest.main()
