import re

from collections import deque
from dataclasses import dataclass
from typing import Protocol, Callable

from aoc_2026.problem import Problem


class Oper(Protocol):
    def apply(self, target: int) -> int:
        ...

@dataclass
class Cat:
    num: int

    def apply(self, target: int) -> int:
        return target * 10 + self.num

@dataclass
class Mul:
    num: int

    def apply(self, target: int) -> int:
        return target * self.num

@dataclass
class Div:
    num: int

    def apply(self, target: int) -> int:
        return target // self.num

@dataclass
class Rep:
    def __init__(self, src: int, dst: int) -> None:
        self.src: str = str(src)
        self.dst: str = str(dst)

    def apply(self, target: int) -> int:
        return int(str(target).replace(self.src, self.dst))

@dataclass
class Oct:
    def apply(self, target: int) -> int:
        return int(format(target, "o"))

@dataclass
class Bksp:
    def apply(self, target: int) -> int:
        return target // 10

class RhythmicFactory(Problem):
    PARSERS: list[tuple[
        re.Pattern[str],
        Callable[[re.Match[str]], Oper]
    ]] = [
        (
            re.compile(r"\[(\d)\]"),
            lambda m: Cat(int(m[1]))
        ),
        (
            re.compile(r"\[\*(\d)\]"),
            lambda m: Mul(int(m[1]))
        ),
        (
            re.compile(r"\[/(\d)\]"),
            lambda m: Div(int(m[1]))
        ),
        (
            re.compile(r"\[(\d)->(\d)\]"),
            lambda m: Rep(int(m[1]), int(m[2]))
        ),
        (
            re.compile(r"\[oct\]"),
            lambda m: Oct()
        ),
        (
            re.compile(r"\[bksp\]"),
            lambda m: Bksp()
        ),
    ]

    def _parse_oper(self, oper: str) -> Oper:
        for pattern, builder in RhythmicFactory.PARSERS:
            if match := pattern.fullmatch(oper):
                return builder(match)

        raise ValueError(f"invalid operation: {oper}")

    def _parse_opers(self, input: str) -> list[Oper]:
        return [self._parse_oper(oper) for oper in input.split()]

    def _part1(self, input: str) -> int:
        seen = set()
        opers = self._parse_opers(input)

        seen = {0}
        frontier = {0}

        for _ in range(3):
            frontier = {
                oper.apply(v)
                for oper in opers
                for v in frontier
            }
            seen |= frontier

        return sum(seen)

    def _part2(self, input: str) -> int:
        seen = set()
        opers = self._parse_opers(input)

        queue = deque([0])
        seen.add(0)

        while queue:
            curr = queue.popleft()

            for oper in opers:
                next = oper.apply(curr)

                if next > 9999:
                    continue

                if next in seen:
                    continue

                seen.add(next)
                queue.append(next)

        return sum(seen)
