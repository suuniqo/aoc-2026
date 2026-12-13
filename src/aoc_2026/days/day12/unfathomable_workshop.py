from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from enum import Enum
import enum
import heapq

from aoc_2026.problem import Problem


class Dir(Enum):
    UP = (-1, 0)
    LT = (0, -1)
    DN = (1, 0)
    RT = (0, 1)

    def __init__(self, di: int, dj: int):
        self.dj = dj
        self.di = di

DIRS = tuple(Dir)

class Room:
    def __init__(self, id: str, recursive: list[list[str]], mundane: list[list[bool]]) -> None:
        self.id = id
        self.recursive = recursive
        self.mundane = mundane
        self.n = len(mundane)

    def exits(self, level: int) -> Iterable[tuple[int, int]]:
        n = self.n ** (level+1)

        return (
            (n // 2,      0),
            (n // 2,  n - 1),
            (     0, n // 2),
            ( n - 1, n // 2),
        )

    def is_exit(self, pos: tuple[int, int], level: int) -> bool:
        i, j = pos
        n = self.n ** (level+1)

        return (i == 0
            or  j == 0
            or  i == n - 1
            or  j == n - 1)
            
    def move(self, pos: tuple[int, int], dir: Dir) -> tuple[int, int]:
        i, j = pos
        ni, nj = (i + dir.di, j + dir.dj)

        if 0 <= ni < self.n and 0 <= nj < self.n and self.mundane[ni][nj]:
            return (ni, nj)
            
        return pos

class Rooms:
    def __init__(self, rooms: dict[str, Room]) -> None:
        self.lookup: dict[str, Room] = rooms
        self.scheme: defaultdict[int, dict[str, dict[tuple[int, int], list[tuple[int, tuple[int, int]]]]]] = defaultdict(dict)
        self.n = next(iter(rooms.values())).n

        for room in rooms.values():
            self.scheme[0][room.id] = self._mun_bfs(room.id)

    def _mun_bfs(self, id: str) -> dict[tuple[int, int], list[tuple[int, tuple[int, int]]]]:
        room = self.lookup[id]
        exits = {}

        for start in room.exits(0):
            local_exits = []
            dist = 0

            visited = {start}
            frontier = [start]

            while frontier:
                dist += 1
                next_frontier = []

                for next in frontier:
                    for neig in [room.move(next, dir) for dir in DIRS]:
                        if neig in visited:
                            continue
                        if room.is_exit(neig, 0):
                            local_exits.append((dist, neig))

                        visited.add(neig)
                        next_frontier.append(neig)

                frontier = next_frontier

            exits[start] = local_exits

        return exits

    def _rec_dijkstra(self, level: int, id: str) -> dict[tuple[int, int], list[tuple[int, tuple[int, int]]]]:
        if id in self.scheme[level]:
            return self.scheme[level][id]

        room = self.lookup[id]

        count = room.n
        size = room.n ** level

        graph: dict[tuple[int, int], list[tuple[int, tuple[int, int]]]] = defaultdict(list)
        for i, row in enumerate(room.recursive):
            for j, c in enumerate(row):
                local_map = self._rec_dijkstra(level-1, c)

                for (a, b), neighbors in local_map.items():
                    u = (a + i*size, b + j*size)

                    for dist, (c, d) in neighbors:
                        graph[(a + i*size, b + j*size)].append((dist, (c + i*size, d + j*size)))

                        if i != 0 and a == 0:
                            graph[u].append((1, (u[0] - 1, u[1])))
                        elif j != 0 and b == 0:
                            graph[u].append((1, (u[0], u[1] - 1)))
                        elif i != count-1 and a == size-1:
                            graph[u].append((1, (u[0] + 1, u[1])))
                        elif j != count-1 and b == size-1:
                            graph[u].append((1, (u[0], u[1] + 1)))

        exits = {}

        for start in room.exits(level):
            heap = [(0, start)]
            dist_min = {start : 0}

            local_exits = []

            while heap:
                dist, u = heapq.heappop(heap)

                if dist > dist_min[u]:
                    continue

                for w, v in graph[u]:
                    if v in dist_min and dist + w >= dist_min[v]:
                        continue
                    if room.is_exit(v, level):
                        local_exits.append((dist + w, v))

                    dist_min[v] = dist + w
                    heapq.heappush(heap, (dist + w, v))

            exits[start] = local_exits

        self.scheme[level][id] = exits

        return exits

    def min_steps(self, expansions: int, id: str) -> int:
        level = expansions + 1
        n = self.n ** (level+1)

        src = (n // 2,     0)
        dst = (n // 2, n - 1)

        exits = self._rec_dijkstra(level, id)
        return exits[src][0][0]


    
class UnfathomableWorkshop(Problem):
    def _parse_room(self, room: str) -> Room:
        id_data, rec_data, mun_data = room.split("\n\n")

        id = id_data[-3]
        rec = [list(row) for row in rec_data.splitlines()]
        mun = [list(map(lambda x: x == '.', row)) for row in mun_data.splitlines()]

        return Room(id, rec, mun)

    def _parse_rooms(self, input: str) -> Rooms:
        rooms = [self._parse_room(room) for room in input.split("\n\n\n")]
        return Rooms({room.id: room for room in rooms})

    def _part1(self, input: str) -> int:
        rooms = self._parse_rooms(input)
        return rooms.min_steps(8, "T")

    def _part2(self, input: str) -> str:
        ...
