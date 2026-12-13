import heapq

from collections import deque
from dataclasses import dataclass
from enum import Enum
from math import prod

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

class Region:
    def __init__(
        self,
        map: list[list[bool]],
        robots: list[tuple[int, int]],
        shelters: list[tuple[int, int]]
    ) -> None:
        self.map: list[list[bool]] = map
        self.robots: list[tuple[int, int]] = robots
        self.shelters: set[tuple[int, int]] = set(shelters)
        self.n = len(map)
        self.m = len(map[0])

    def move(self, pos: tuple[int, int], dir: Dir) -> tuple[int, int]:
        i, j = pos
        ni, nj = i + dir.di, j + dir.dj

        if 0 <= ni < self.n and 0 <= nj < self.m and self.map[ni][nj]:
            return (ni, nj)
            
        return pos
    
class IcyExpanses(Problem):
    def _parse_regions(self, input: str) -> list[Region]:
        regions = []

        for block in input.split("\n\n"):
            grid = []
            robots = []
            shelters = []

            for i, line in enumerate(block.splitlines()):
                row = []

                for j, c in enumerate(line):
                    match c:
                        case '#':
                            row.append(False)
                        case '.':
                            row.append(True)
                        case '@':
                            row.append(True)
                            robots.append((i, j))
                        case 'S':
                            shelters.append((i, j))
                            row.append(True)
                        case _:
                            raise ValueError(f"invalid grid character: {c}")

                grid.append(row)

            regions.append(Region(grid, robots, shelters))

        return regions


    def _dist_to_shelter(self, region: Region, start: tuple[int, int]) -> int:
        if start in region.shelters:
            return 0

        dist = 0
        seen = {start}
        frontier = [start]

        while frontier:
            dist += 1
            next_frontier = []

            for next in frontier:
                for neig in [region.move(next, dir) for dir in DIRS]:
                    if neig in seen:
                        continue
                    if neig in region.shelters:
                        return dist
                    
                    seen.add(neig)
                    next_frontier.append(neig)

            frontier = next_frontier

        raise ValueError(f"start {start} can't reach any shelter")

    def _bfs(self, region: Region, start: tuple[int, int]) -> dict[tuple[int, int], int]:
        dist_map = {start: 0}
        queue = deque([start])

        while queue:
            curr = queue.popleft()

            for neig in [region.move(curr, dir) for dir in DIRS]:
                if neig in dist_map:
                    continue
                
                dist_map[neig] = dist_map[curr] + 1
                queue.append(neig)

        return dist_map

    def _robots_score(self, shelter_dist: dict[tuple[int, int], int], robots: tuple[tuple[int, int], ...]) -> int:
        return max(shelter_dist[robot] for robot in robots)

    def _broadcast_dist_to_shelter(self, region: Region) -> int:
        shelter_dist = {
            pos: dist
            for shelter in region.shelters
            for pos, dist in self._bfs(region, shelter).items()
        }

        cells = list(shelter_dist)
        ids = {pos: k for k, pos in enumerate(cells)}

        steps = [[ids[region.move(p, d)] for p in cells].__getitem__ for d in DIRS]
        h = [shelter_dist[p] for p in cells].__getitem__

        start = tuple([ids[r] for r in region.robots])
        start_h = max(map(h, start))

        best_dist = {start: 0}
        heap = [(start_h, start_h, start)]

        while heap:
            cost, heur, curr = heapq.heappop(heap)
            dist = cost - heur

            if dist > best_dist[curr]:
                continue

            next_dist = dist + 1

            for step in steps:
                next = tuple(map(step, curr))
                
                if next in best_dist and next_dist >= best_dist[next]:
                    continue
                
                next_h = max(map(h, next))
                if next_h == 0:
                    return next_dist
                
                best_dist[next] = next_dist
                heapq.heappush(heap, (next_dist + next_h, next_h, next))

        raise ValueError("start can't reach any shelter")

    def _part1(self, input: str) -> int:
        regions = self._parse_regions(input)

        score = 1
        for region in regions:
            score *= sum(self._dist_to_shelter(region, robot) for robot in region.robots)

        return score

    def _part2(self, input: str) -> int:
        regions = self._parse_regions(input)

        return prod(self._broadcast_dist_to_shelter(region) for region in regions)
