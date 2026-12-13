from dataclasses import dataclass
from collections import defaultdict
from itertools import product

from aoc_2026.problem import Problem


class FoggyForest(Problem):
    def _parse_grid(self, input: str) -> list[int]:
        grid = input.splitlines()
        n = len(grid)

        return [
            sum(1 << j for j in range(n) if grid[i][j] == '#')
            for i in range(n)
        ]

    def _part1(self, input: str) -> int:
        grid = self._parse_grid(input)
        n = len(grid)
        
        count = 0

        for up in range(n):
            for side in range(1, n-up):
                common = grid[up] & grid[up + side]
                count += (common & (common >> side)).bit_count()

        return count

    def _part2(self, input: str) -> int:
        grid = self._parse_grid(input)
        n = len(grid)
        
        count = 0

        for u in range(1, n):
            for v in range(n-u):
                for row in range(v, n-u):
                    count += (
                        grid[row + u - v]
                        & (grid[row - v] >> v)
                        & (grid[row + u] >> u)
                        & (grid[row] >> (u + v))
                    ).bit_count()

        return count
