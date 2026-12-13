import math

from collections import defaultdict
from collections import deque
from itertools import islice

from aoc_2026.problem import Problem


class ObscuredAirfield(Problem):
    def _parse_graph(self, input: str) -> dict[int, list[int]]:
        graph = defaultdict(list)

        for line in input.splitlines():
            before, _, after = line.partition('-')

            src = int(before)
            dst = map(int, after.split(','))

            graph[src].extend(dst)
            for u in graph[src]:
                graph[u].append(src)

        return graph

    def _bfs(self, neighbors: dict[int, list[int]], seed: int) -> dict[int, int]:
        dist = {seed: 0}
        queue = deque([seed])

        while queue:
            u = queue.popleft()

            for v in neighbors[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    queue.append(v)

        return dist

    def _min_dist(self, neighbors: dict[int, list[int]], src: int, dst: int) -> int:
        dist = {src: 0}
        queue = deque([src])

        while queue:
            u = queue.popleft()

            for v in neighbors[u]:
                if v not in dist:
                    if dst == v:
                        return dist[u] + 1

                    dist[v] = dist[u] + 1
                    queue.append(v)

        raise ValueError("couldn't find target point")

    def _triangulate(self, data: list[tuple[int, int, int]]) -> set[tuple[int, int]]:
        u_lo = max(a + b - d for a, b, d in data)
        u_hi = min(a + b + d for a, b, d in data)
        v_lo = max(a - b - d for a, b, d in data)
        v_hi = min(a - b + d for a, b, d in data)

        if u_lo > u_hi or v_lo > v_hi:
            return set()

        candidates = set()

        for u in range(u_lo, u_hi + 1):
            candidates.add((u, v_lo))
            candidates.add((u, v_hi))
        for v in range(v_lo, v_hi + 1):
            candidates.add((u_lo, v))
            candidates.add((u_hi, v))

        sols = set()
        for u, v in candidates:
            if (u + v) % 2:
                continue

            x, y = (u + v) // 2, (u - v) // 2
            if all(abs(x - a) + abs(y - b) == d for a, b, d in data):
                sols.add((x, y))

        return sols

    def _part1(self, input: str) -> int:
        graph = self._parse_graph(input)
        side = math.isqrt(len(graph))

        corners = [u for u, neigs in graph.items() if len(neigs) == 2]

        a = corners[0]
        dist_a = self._bfs(graph, a)

        b = next(u for u in corners if dist_a[u] == side-1)
        dist_b = self._bfs(graph, b)

        for u in graph:
            if dist_a[u] == dist_b[u] == side-1:
                return u

        raise ValueError("the provided graph has no center")

    def _part2(self, input: str) -> str:
        graph = self._parse_graph(input)
        target = 2026

        anchors = [(47, 30), (29, 59), (56, 35)]
        dists = [self._bfs(graph, i) for i in (1, 2, 3)]
        used = {1, 2, 3}

        d = [
            self._bfs(graph, 1),
            self._bfs(graph, 2),
            self._bfs(graph, 3),
        ]

        data = [
            (47, 30, d[0][2026]),
            (29, 59, d[1][2026]),
            (56, 35, d[2][2026]),
        ]

        idx = 4
        while len(self._triangulate(data)) != 1:
            for u in islice(graph, idx, None):
                data_u = list(map(
                    lambda x: (x[1][0], x[1][1], d[x[0]][u]),
                    enumerate(data),
                ))

                coords_u = self._triangulate(data_u)

                if len(coords_u) == 1:
                    du = self._bfs(graph, u)
                    coord_u = coords_u.pop()

                    data.append((coord_u[0], coord_u[1], du[2026]))
                    d.append(du)
                    idx = u + 1
                    break

        return ','.join(map(str, self._triangulate(data).pop()))
