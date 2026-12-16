"""S4 uninformed search and S5 informed search. They only talk to Problem."""
import heapq
from collections import deque
from dataclasses import dataclass, field


@dataclass
class Result:
    path: list = None                 # None means no solution
    cost: float = None
    start: tuple = None               # the entrance the path begins at
    explored: list = field(default_factory=list)   # states taken out, in order
    max_frontier: int = 0

    @property
    def found(self):
        return self.path is not None


def bfs(problem):
    """S4: first in, first out. Goal test when a node is taken out, as in the slides."""
    starts = problem.starts()                    # one per entrance
    frontier = deque((s, [s], 0) for s in starts)
    reached, out = set(starts), Result()
    while frontier:
        out.max_frontier = max(out.max_frontier, len(frontier))
        state, path, cost = frontier.popleft()
        out.explored.append(state)
        if problem.is_goal(state):
            out.path, out.cost, out.start = path, cost, path[0]
            break
        for a in problem.actions(state):
            child = problem.result(state, a)
            if child not in reached:
                reached.add(child)
                frontier.append((child, path + [child], cost + problem.action_cost(state, a, child)))
    return out


def _best_first(problem, priority, cheaper):
    """One loop, three orders (S5): UCS = g, Greedy = h, A* = g + h."""
    starts = problem.starts()                    # one per entrance
    frontier = [(priority(0, s), s, 0, [s]) for s in starts]
    heapq.heapify(frontier)
    reached, out = {s: 0 for s in starts}, Result()
    while frontier:
        out.max_frontier = max(out.max_frontier, len(frontier))
        _, state, g, path = heapq.heappop(frontier)
        if cheaper and g > reached[state]:
            continue                          # an outdated, more expensive copy
        out.explored.append(state)
        if problem.is_goal(state):
            out.path, out.cost, out.start = path, g, path[0]
            break
        for a in problem.actions(state):
            child = problem.result(state, a)
            new_g = g + problem.action_cost(state, a, child)
            if child not in reached or (cheaper and new_g < reached[child]):
                reached[child] = new_g
                heapq.heappush(frontier, (priority(new_g, child), child, new_g, path + [child]))
    return out


def ucs(problem):
    return _best_first(problem, lambda g, s: g, True)


def greedy(problem):
    return _best_first(problem, lambda g, s: problem.h(s), False)


def astar(problem):
    return _best_first(problem, lambda g, s: g + problem.h(s), True)


def dfs(problem, max_nodes=100_000):
    """S4: LIFO stack, only a current-path check. max_nodes is a safety stop."""
    starts = problem.starts()
    stack, out = [(s, [s], 0) for s in reversed(starts)], Result()
    while stack and len(out.explored) < max_nodes:
        out.max_frontier = max(out.max_frontier, len(stack))
        state, path, cost = stack.pop()
        out.explored.append(state)
        if problem.is_goal(state):
            out.path, out.cost, out.start = path, cost, path[0]
            break
        for a in reversed(problem.actions(state)):
            child = problem.result(state, a)
            if child not in path:
                stack.append((child, path + [child], cost + problem.action_cost(state, a, child)))
    return out


def dls(problem, limit, out=None):
    """S4: depth-limited search. Extra over the slides: we skip a state already seen
    at the same or a smaller depth, otherwise a large garage grows exponentially."""
    out, best = out or Result(), {}

    def go(state, path, cost):
        depth = len(path) - 1
        if best.get(state, limit + 1) <= depth:
            return False
        best[state] = depth
        out.explored.append(state)
        out.max_frontier = max(out.max_frontier, len(path))
        if problem.is_goal(state):
            out.path, out.cost, out.start = path, cost, path[0]
            return True
        if depth == limit:
            return False
        for a in problem.actions(state):
            child = problem.result(state, a)
            if go(child, path + [child], cost + problem.action_cost(state, a, child)):
                return True
        return False

    for start in problem.starts():
        if go(start, [start], 0):
            break
    return out


def ids(problem, max_limit=200):
    """S4: DLS with limit 0, 1, 2, ..."""
    out = Result()
    for limit in range(max_limit + 1):
        dls(problem, limit, out)
        if out.found:
            break
    return out


ALGORITHMS = {"BFS": bfs, "DFS": dfs, "IDS": ids, "UCS": ucs, "Greedy": greedy, "A*": astar}
