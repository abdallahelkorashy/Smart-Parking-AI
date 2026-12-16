"""S2 multi-agent, dynamic environment: many cars arrive, plan, park and leave.

Two things changed after the discussion (see docs/CHANGES.md):

1. Real gates. Cars enter at any entrance (X) and leave through an exit (O); before
   this, every car entered and left through the single X and the R ramp only moved a
   car between floors. Exiting frees nothing: the spot was already released when the
   car drove off it, so occupancy counts parked cars only, and `left` counts cars
   that actually reached a gate.
2. Reservation at choice time (`reserve=True`, the default). A car claims its spot
   when it picks it, not when it reaches it, so two cars can never aim at the same
   spot and no one drives a long way for nothing. `reserve=False` reproduces the old
   arrival-time claim, which is kept so the two can be compared.
"""
import random

from .agents import UtilityBasedAgent
from .garage import ParkingProblem, SPOTS
from .search import astar


class ExitProblem(ParkingProblem):
    """Same garage, new goal: drive out through the nearest exit gate.

    `h` is inherited: the goal is a cell like any other, so the estimate of
    ParkingProblem, which charges the ramp and the floor change, keeps the exit path
    shortest."""

    def __init__(self, garage, start):
        super().__init__(garage, start=start)
        self.goals = set(garage.exits or [garage.entrance])

    def is_goal(self, state):
        return state in self.goals


def simulate(garage, ticks=240, arrive_every=4, seed=7, reserve=True, max_cars=6):
    """Returns one frame per tick.

    With reserve=True a car claims its spot the moment it chooses it, so the spot is
    never taken by another car. With reserve=False a spot belongs to whoever reaches
    it first, so a car whose spot is taken on the way must re-plan (the old rule).
    A car waits behind another car, but after 2 ticks it squeezes past (a
    simplification that prevents deadlock)."""
    rng = random.Random(seed)
    kinds = ["regular"] * 7 + ["accessible", "electric"]
    spots = garage.find(SPOTS)
    entrances = garage.entrances or [garage.entrance]
    exits = set(garage.exits)
    cars, frames, next_id = [], [], 0
    stats = {"parked": 0, "left": 0, "replans": 0, "drive": 0, "reservations": 0, "waits": 0}
    reserved = {}                     # spot -> car id that claimed it (reserve=True only)
    # cars that were already parked leave at random times
    for spot in sorted(garage.occupied):
        cars.append({"id": next_id, "kind": "regular", "pos": spot, "mode": "parked",
                     "target": spot, "waited": 0, "drive": 0, "timer": rng.randint(5, 300)})
        next_id += 1
    for t in range(ticks):
        if t % arrive_every == 0 and sum(c["mode"] == "in" for c in cars) < max_cars:
            # a gate is free when no moving car is sitting on it and it is not a spot
            gates = [e for e in entrances
                     if e not in garage.occupied
                     and all(c["pos"] != e for c in cars if c["mode"] != "parked")]
            if gates:
                cars.append({"id": next_id, "kind": rng.choice(kinds), "pos": rng.choice(gates),
                             "mode": "in", "target": None, "waited": 0, "drive": 0, "timer": 0})
                next_id += 1
        for car in list(cars):
            if car["mode"] == "parked":
                car["timer"] -= 1
                if car["timer"] <= 0:
                    car["mode"] = "out"
                    garage.occupied.discard(car["pos"])      # the spot is free from now on
                continue
            if car["mode"] == "in":
                target = car["target"]
                lost = target is not None and (target in garage.occupied or (
                    reserve and reserved.get(target, car["id"]) != car["id"]))
                if target is None or lost:
                    if target is not None:
                        stats["replans"] += 1
                        if reserved.get(target) == car["id"]:
                            reserved.pop(target, None)
                    options = UtilityBasedAgent(car["kind"]).rank(garage, car["pos"])
                    pick = None
                    for o in options:                       # first spot nobody else claimed
                        if reserve and reserved.get(o["spot"], car["id"]) != car["id"]:
                            continue
                        pick = o["spot"]
                        break
                    car["target"] = pick
                    if pick is not None and reserve:
                        reserved[pick] = car["id"]
                        stats["reservations"] += 1
                if car["target"] is None:                   # nowhere to park: drive out
                    car["mode"] = "out"
                    continue
                problem = ParkingProblem(garage, car["kind"], start=car["pos"], goal=car["target"])
            else:
                if car["pos"] in exits:
                    cars.remove(car)
                    stats["left"] += 1
                    continue
                problem = ExitProblem(garage, car["pos"])
            plan = astar(problem)
            if not plan.found or len(plan.path) < 2:
                continue
            nxt = plan.path[1]
            blocked = any(o is not car and o["mode"] != "parked" and o["pos"] == nxt for o in cars)
            if blocked and car["waited"] < 2:
                car["waited"] += 1
                stats["waits"] += 1
                continue
            car["waited"] = 0
            car["drive"] += garage.step_cost(car["pos"], nxt)
            car["pos"] = nxt
            if car["mode"] == "in" and nxt == car["target"]:
                car["mode"], car["timer"] = "parked", rng.randint(30, 90)
                garage.occupied.add(nxt)
                if reserved.get(nxt) == car["id"]:
                    reserved.pop(nxt, None)
                stats["parked"] += 1
                stats["drive"] += car["drive"]
        frames.append({
            "cars": [[c["id"], c["pos"]] for c in cars if c["mode"] != "parked"],
            "occupied": sorted(garage.occupied),
            "rate": round(100 * len(garage.occupied) / len(spots)),
            "parked_now": sum(1 for c in cars if c["mode"] == "parked"),
            "reserved": len(reserved),
            **stats})
    return frames
