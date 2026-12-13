from collections.abc import Iterable
import time

from .problem import Problem
from .solution import Solution, Solutions

from .days.day01.dusty_shed import DustyShed
from .days.day02.fulminating_farmland import FulminatingFarmland
from .days.day03.foggy_forest import FoggyForest
from .days.day04.perilous_pier import PerilousPier
from .days.day05.rhythmic_factory import RhythmicFactory
from .days.day06.obscured_airfiled import ObscuredAirfield
from .days.day07.lava_flows import LavaFlows
from .days.day08.word_pass import WordPass
from .days.day09.peaceful_parlor import PeacefulParlor
from .days.day10.icy_expanses import IcyExpanses
from .days.day11.sprawling_warehouse import SprawlingWarehouse
from .days.day12.unfathomable_workshop import UnfathomableWorkshop


class Runner:
    TOTAL_DAYS: int = 12

    DAYS: list[Problem] = [
        DustyShed(),
        FulminatingFarmland(),
        FoggyForest(),
        PerilousPier(),
        RhythmicFactory(),
        ObscuredAirfield(),
        LavaFlows(),
        WordPass(),
        PeacefulParlor(),
        IcyExpanses(),
        SprawlingWarehouse(),
        UnfathomableWorkshop(),
    ]

    @staticmethod
    def _select_problem(day: int) -> Problem:
        if day < 1 or day > Runner.TOTAL_DAYS:
            raise ValueError("invalid day number, must lie between 1 and 12")

        if day > len(Runner.DAYS):
            raise NotImplementedError(f"day {day} hasn't yet been implemented")
        
        return Runner.DAYS[day - 1]

    @staticmethod
    def solve_day(
        day: int,
        part: int | None = None,
        debug: bool = False,
        timed: bool | int = False
    ) -> Solution:
        problem = Runner._select_problem(day)

        filename = "debug" if debug else "input"
        directory = f"day{str(day).zfill(2)}"

        with open(f"assets/{directory}/{filename}.txt", "r") as f:
            input = f.read()
            part1, part2 = None, None

            solution = Solution(day)

            for i, solve_part, add_part in [
                (1, problem.solve_part1, solution.add_part1),
                (2, problem.solve_part2, solution.add_part2),
            ]:
                if day == 12 and i == 2:
                    continue

                if part is None or part == i:
                    if timed is False:
                        result = solve_part(input)
                        elapsed = None
                    else:
                        repetitions = timed if isinstance(timed, int) else 1

                        start = time.perf_counter()
                        result = solve_part(input)

                        for _ in range(repetitions - 1):
                            result = solve_part(input)

                        elapsed = (time.perf_counter() - start) / repetitions

                    add_part(result, elapsed)

            return solution

    @staticmethod
    def solve(
        day: int | None = None,
        part: int | None = None,
        debug: bool = False,
        timed: bool | int = False
    ) -> Solutions:
        solutions = Solutions()

        if day:
            solutions.add(Runner.solve_day(day, part, debug, timed))
            return solutions

        for day in range(1, Runner.TOTAL_DAYS+1):
            solutions.add(Runner.solve_day(day, part, debug, timed))

        return solutions
