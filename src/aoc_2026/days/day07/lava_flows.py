import re
import numpy as np

import math

from collections import defaultdict
from dataclasses import dataclass
from typing import Callable

from aoc_2026.problem import Problem


@dataclass
class At:
    coord: tuple[int, int]

@dataclass
class From:
    offset: tuple[int, int]
    ref: str

@dataclass
class Between:
    ref1: str
    ref2: str

Location = At | From | Between

class LavaFlows(Problem):
    PARSERS: list[tuple[
        re.Pattern[str],
        Callable[[re.Match[str]], tuple[str, Location]]
    ]] = [
        (
            re.compile(r"(\w+) is at (\d+),(\d+)"),
            lambda m: (m[1], At((int(m[2]), int(m[3]))))
        ),
        (
            re.compile(r"(\w+) is ([+-]\d+),([+-]\d+) from (\w+)"),
            lambda m: (m[1], From((int(m[2]), int(m[3])), m[4]))
        ),
        (
            re.compile(r"(\w+) is between (\w+) and (\w+)"),
            lambda m: (m[1], Between(m[2], m[3]))
        ),
    ]

    def _parse_location(self, step: str) -> tuple[str, Location]:
        for pattern, builder in LavaFlows.PARSERS:
            if match := pattern.fullmatch(step):
                return builder(match)

        raise ValueError(f"invalid step: {step}")

    def _parse_location_map(self, input: str) -> dict[str, list[Location]]:
        location_map = defaultdict(list)

        for line in input.splitlines():
            name, location = self._parse_location(line)
            location_map[name].append(location)

        return location_map

    def _parse_locations(self, input: str) -> list[tuple[str, Location]]:
        return [self._parse_location(line) for line in input.splitlines()]

    def _find_coords(self, location_map: dict[str, list[Location]], target: str) -> tuple[int, int] | None:
        for location in location_map[target]:
            match location:
                case At(coord):
                    return coord

                case From(offset, ref):
                    res = self._find_coords(location_map, ref)

                    if res is not None:
                        x, y = res
                        coord = (x + offset[0], y + offset[1])
                        location_map[target] = [At(coord)]

                        return coord

                case Between(ref1, ref2):
                    res1 = self._find_coords(location_map, ref1)
                    res2 = self._find_coords(location_map, ref2)

                    if res1 is not None and res2 is not None:
                        x1, y1 = res1
                        x2, y2 = res2

                        coord = ((x1 + x2) // 2, (y1 + y2) // 2)
                        location_map[target] = [At(coord)]

                        return coord

    def _find_vars(self, location_map: list[tuple[str, Location]]) -> dict[str, int]:
        n = 0
        index = {}

        for name, location in location_map:
            if not name in index:
                index[name] = n
                n += 1

            match location:
                case At(coord):
                    pass
                case From(offset, ref):
                    if not ref in index:
                        index[ref] = n
                        n += 1
                case Between(ref1, ref2):
                    if not ref1 in index:
                        index[ref1] = n
                        n += 1
                    if not ref2 in index:
                        index[ref2] = n
                        n += 1

        return index

    def _build_matrix(
        self,
        locations: list[tuple[str, Location]],
        index: dict[str, int]
    ) -> tuple[list[list[float]], list[float], list[float]]:
        n = len(index)

        bx, by = [], []
        rows = []

        for name, location in locations:
            row = [0] * len(index)

            match location:
                case At((x, y)):
                    bx.append(x)
                    by.append(y)
                    row[index[name]] += 1
                case From((x, y), ref):
                    bx.append(x)
                    by.append(y)
                    row[index[name]] += 1
                    row[index[ref]] -= 1
                case Between(ref1, ref2):
                    bx.append(0)
                    by.append(0)
                    row[index[name]] += 2
                    row[index[ref1]] -= 1
                    row[index[ref2]] -= 1

            rows.append(row)

        return rows, bx, by

    def reduce_mat(
        self,
        mat: list[list[float]],
        b: list[list[float]],
    ) -> tuple[np.ndarray, list[int]]:
        M = np.hstack([np.array(mat, dtype=float), np.array(b, dtype=float)])
        n, m = len(mat), len(mat[0])

        pivot_row, pivots = 0, []

        for col in range(m):
            if pivot_row >= n:
                break

            i = pivot_row + np.argmax(np.abs(M[pivot_row:, col]))

            if abs(M[i, col]) < 1e-12:
                continue

            M[[pivot_row, i]] = M[[i, pivot_row]]
            M[pivot_row] /= M[pivot_row, col]

            sub = M[:, col].copy()
            sub[pivot_row] = 0
            M -= np.outer(sub, M[pivot_row])

            pivots.append(col)
            pivot_row += 1

        return M[:, m:], pivots

    def _part1(self, input: str) -> str:
        location_map = self._parse_location_map(input)
        coords = self._find_coords(location_map, "SHOVEL")

        if coords is None:
            raise ValueError("couldn't find coords")

        return ','.join(map(str, coords))

    def _part2(self, input: str) -> str:
        locations = self._parse_locations(input)

        index = self._find_vars(locations)
        rows, bx, by = self._build_matrix(locations, index)
        b = [[x, y] for x, y in zip(bx, by)]

        sol, pivots = self.reduce_mat(rows, b)
        x, y = sol[pivots.index(index["X"])]

        return f"{round(x)},{round(y)}"
