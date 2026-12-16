"""S3 'same maze, two formulations': keep only the decision points of the garage."""
from .problem import Problem


class DecisionProblem(Problem):
    """Wraps a ParkingProblem. A whole corridor becomes one action whose cost is its sum."""

    def __init__(self, base):
        self.base, self.initial_state = base, base.initial_state
        # every entrance is a decision point too: the search starts at all of them
        self.initial_states = base.starts()
        # so is every cell a ramp comes out at: the car lands somewhere it has never
        # been, so which way it goes next is a decision, not a corridor to follow
        self.arrivals = {a for _, a in getattr(base, "ramps", [])}
        self._cache = {}

    def _neighbours(self, s):
        return [(a, self.base.result(s, a)) for a in self.base.actions(s)]

    def is_node(self, s):
        return (s in self.initial_states or s in self.arrivals or self.base.is_goal(s)
                or len(self._neighbours(s)) != 2)

    def actions(self, state):
        edges = {}
        for a, nxt in self._neighbours(state):
            prev, cur, seen = state, nxt, {state}
            cost = self.base.action_cost(state, a, nxt)
            while not self.is_node(cur) and cur not in seen:
                seen.add(cur)
                b, after = next((b, t) for b, t in self._neighbours(cur) if t != prev)
                cost += self.base.action_cost(cur, b, after)
                prev, cur = cur, after
            if cur != state and (cur not in edges or cost < edges[cur]):
                edges[cur] = cost
        self._cache[state] = edges
        return sorted(edges)

    def result(self, state, action):
        return action

    def action_cost(self, state, action, next_state):
        return self._cache[state][next_state]

    def is_goal(self, state):
        return self.base.is_goal(state)

    def h(self, state):
        return self.base.h(state)
