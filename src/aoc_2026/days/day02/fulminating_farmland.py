from collections import Counter
from collections.abc import Iterable
from itertools import chain

from aoc_2026.problem import Problem


class Robot():
    COLOR_LEN: int = 6

    COLOR_MAP: dict[str, int] = {
        'r' : 0,
        'o' : 1,
        'y' : 2,
        'g' : 3,
        'b' : 4,
        'v' : 5,
    }

    POS_MAP: dict[int, str] = {
        0 : 'r',
        1 : 'o',
        2 : 'y',
        3 : 'g',
        4 : 'b',
        5 : 'v',
    }

    @staticmethod
    def code_to_pos(code: str) -> int:
        return Robot.COLOR_MAP[code]

    @staticmethod
    def dist_from(pos: int, next_pos: int) -> int:
        return (next_pos - pos) % Robot.COLOR_LEN or Robot.COLOR_LEN

    @staticmethod
    def worst_order() -> Iterable[int]:
        return chain([0], range(Robot.COLOR_LEN-1, 0, -1))


class FulminatingFarmland(Problem):
    def _parse_program(self, input: str) -> list[str]:
        return list(input.strip())

    def _part1(self, input: str) -> int:
        program = self._parse_program(input)

        robot = Robot()
        pos, dist = 0, 0

        for next_pos in map(robot.code_to_pos, program):
            dist += robot.dist_from(pos, next_pos)
            pos = next_pos

        return dist

    def _part2(self, input: str) -> int:
        program = self._parse_program(input)

        robot = Robot()
        pos, dist = 0, 0

        counter = Counter(program)

        for next_pos in robot.worst_order():
            count = counter[robot.POS_MAP[next_pos]]

            if not count:
                continue

            dist += robot.dist_from(pos, next_pos)
            dist += (count - 1) * robot.COLOR_LEN

            pos = next_pos

        return dist
