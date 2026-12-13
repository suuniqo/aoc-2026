import heapq

from math import prod
from typing import Counter

from aoc_2026.problem import Problem


class DustyShed(Problem):
    def _parse_ids(self, input: str) -> list[int]:
        return list(map(int, input.splitlines()))

    def _part1(self, input: str) -> int:
        ids = self._parse_ids(input)

        most_common = Counter(ids).most_common(3)
        result = prod(map(lambda x: x[0], most_common))

        return result

    def _part2(self, input: str) -> int:
        ids = self._parse_ids(input)

        count = Counter(ids).items()
        least_common = heapq.nsmallest(3, count, key=lambda x: x[1])
        result = prod(map(lambda x: x[0], least_common))

        return result
