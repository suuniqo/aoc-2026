from copy import copy
from enum import Enum
from itertools import product

from aoc_2026.problem import Problem


UP, DN, LT, RT = 1, 2, 4, 8

# (direction, di, dj, opposite)
NEIGHBORS = (
    (UP, -1, 0, DN),
    (DN, 1, 0, UP),
    (LT, 0, -1, RT),
    (RT, 0, 1, LT),
)

class Trace(Enum):
    OBSTRUCT = (0, 0, '#')
    DAMAGED  = (UP | DN | LT | RT, 0, '.')
    DN_UP = (DN | UP, 2, '|')
    RT_LT = (RT | LT, 3, '-')
    DN_RT = (DN | RT, 5, 'F')
    DN_LT = (DN | LT, 7, '7')
    UP_RT = (UP | RT, 11, 'L')
    UP_LT = (UP | LT, 13, 'J')

    def __init__(self, mask: int, cost: int, sym: str) -> None:
        self.mask = mask
        self.cost = cost
        self.sym = sym

BY_MASK = {t.mask: t for t in Trace}
BY_SYM = {t.sym: t for t in Trace}


class TraceGrid:
    def __init__(self, elems: list[list[Trace]]) -> None:
        self.elems: list[list[Trace]] = elems
        self.n = len(elems)

    def is_valid(self, i: int, j: int):
        return (0 <= i < self.n
            and 0 <= j < self.n)

    def candidate(self, i: int, j: int) -> Trace | None:
        if self.elems[i][j] is not Trace.DAMAGED:
            return None

        sure = maybe = 0

        for dir, di, dj, opposite in NEIGHBORS:
            ni, nj = i + di, j + dj

            if not self.is_valid(ni, nj):
                continue

            neighbor = self.elems[ni][nj]

            if neighbor is Trace.DAMAGED:
                maybe |= dir
            elif neighbor.mask & opposite:
                sure |= dir

        mask = sure if sure.bit_count() == 2 else sure | maybe
        return BY_MASK[mask] if mask.bit_count() == 2 else None

    def cost(self) -> int:
        cost = 0

        for i, row in enumerate(self.elems):
            for j, trace in enumerate(row):
                cost += trace.cost * (1 + i + 1000 * j)

        return cost

    def graph(self) -> dict[int, set[int]]:
        elems, n = self.elems, self.n
        graph = {}

        count = 0
        for i, row in enumerate(elems):
            for j, trace in enumerate(row):
                if trace is Trace.OBSTRUCT:
                    continue

                graph[n * i + j] = {
                    n * ni + nj
                    for d, di, dj, opposite in NEIGHBORS
                    if trace.mask & d
                    and self.is_valid(ni := i + di, nj := j + dj)
                    and elems[ni][nj].mask & opposite
                }

        return graph

    def propagate(self) -> None:
        n = self.n
        todo = list(product(range(n), repeat=2))

        while todo:
            i, j = todo.pop()
            candidate = self.candidate(i, j)

            if candidate:
                self.elems[i][j] = candidate

                for _, di, dj, _ in NEIGHBORS:
                    if self.is_valid(i + di, j + dj):
                        todo.append((i + di, j + dj))

    def repair_with(self, fixer: TraceFixer):
        n = self.n

        for u, neighbors in fixer.on.items():
            i, j = u // n, u % n

            if self.elems[i][j] is not Trace.DAMAGED:
                continue

            neighbor_coords = [(v // n, v % n) for v in neighbors]

            mask = 0
            for dir, di, dj, _ in NEIGHBORS:
                for ki, kj in neighbor_coords:
                    if i + di == ki and j + dj == kj:
                        mask |= dir

            self.elems[i][j] = BY_MASK[mask]

    def print(self):
        for row in self.elems:
            for trace in row:
                print(trace.sym, end='')
            print()
        print()


class TraceFixer:
    def __init__(self, graph: dict[int, set[int]]) -> None:
        self.opts: dict[int, set[int]] = graph
        self.on: dict[int, set[int]] = {u: set() for u in graph}
        self.end: dict[int, int] = {u: u for u in graph}
        self.count: int = 0
        self.todo: list[int] = list(graph)

    def clone(self, todo: list[int]) -> TraceFixer:
        new = copy(self)
        new.opts = {u: opts.copy() for u, opts in self.opts.items()}
        new.on = {u: on.copy() for u, on in self.on.items()}
        new.end = self.end.copy()
        new.todo = todo
        return new
    
    def try_add(self, u: int, v: int) -> bool:
        if u in self.on[v]:
            return True

        if v not in self.opts[u] or len(self.on[u]) == 2 or len(self.on[v]) == 2:
            return False

        eu = self.end[u]
        ev = self.end[v]

        if eu == v and self.count + 1 < len(self.opts):
            return False

        self.on[u].add(v)
        self.on[v].add(u)

        self.end[eu] = ev
        self.end[ev] = eu

        self.count += 1
        self.todo += (u, v)

        if (self.count + 1 < len(self.opts)
                and ev in self.opts[eu] and ev not in self.on[eu]):
            self.remove(eu, ev)

        return True

    def remove(self, u: int, v: int) -> None:
        self.opts[u].remove(v)
        self.opts[v].remove(u)
        self.todo += (u, v)

    def propagate(self) -> bool:
        while self.todo:
            u = self.todo.pop()

            opts = self.opts[u]
            on = self.on[u]

            if len(opts) < 2:
                return False

            if len(opts) == 2:
                for v in opts - on:
                    if not self.try_add(u, v):
                        return False
            elif len(on) == 2:
                for v in opts - on:
                    self.remove(u, v)
        return True

    def find_loop(self) -> TraceFixer | None:
        while self.propagate():
            u = next((u for u, on in self.on.items() if len(on) < 2), None)

            if u is None:
                return self
            
            v = next(iter(self.opts[u] - self.on[u]))
            guess = self.clone([u, v])

            if guess.try_add(u, v) and (result := guess.find_loop()):
                return result

            self.remove(u, v)
            self.todo = [u, v]

        return None


class PeacefulParlor(Problem):
    def _parse_trace(self, c: str) -> Trace:
        for trace in Trace:
            if trace.sym == c:
                return trace

        raise ValueError(f"unrecognized trace: {c}")

    def _parse_traces(self, input: str) -> TraceGrid:
        traces = []

        for line in input.splitlines():
            traces.append([self._parse_trace(c) for c in line])

        return TraceGrid(traces)

    def _part1(self, input: str) -> int:
        traces = self._parse_traces(input)

        traces.propagate()

        return traces.cost()

    def _part2(self, input: str) -> int:
        traces = self._parse_traces(input)

        fixer = TraceFixer(traces.graph())

        if not (result := fixer.find_loop()):
            raise ValueError("couldn't find loop")

        traces.repair_with(result)

        return traces.cost()
