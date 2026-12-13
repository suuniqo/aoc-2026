from collections import defaultdict
import re

from dataclasses import dataclass
from enum import Enum
from functools import reduce
from math import inf
from typing import Callable

from aoc_2026.problem import Problem

class CondType(Enum):
    GT = 0
    LT = 1

class OperType(Enum):
    SUM = 0
    SUB = 1

@dataclass
class Cond:
    type: CondType
    num: int

    def check(self, acc: float) -> bool:
        match self.type:
            case CondType.GT:
                return acc > self.num
            case CondType.LT:
                return acc < self.num

@dataclass
class Oper:
    type: OperType
    num: int
    cond: Cond | None

    def apply(self, acc: float) -> float:
        if self.cond and not self.cond.check(acc):
            return acc
        
        match self.type:
            case OperType.SUM:
                return acc + self.num
            case OperType.SUB:
                return self.num - acc

    def reverse(self, res: int) -> int:
        match self.type:
            case OperType.SUM:
                return res - self.num
            case OperType.SUB:
                return self.num - res

    def split(self, lo: float, hi: float) -> list[tuple[float, float]]:
        cond = self.cond

        if cond:
            cut = cond.num if cond.type == CondType.LT else cond.num + 1

            if lo < cut <= hi:
                return [(lo, cut - 1), (cut, hi)]

        return [(lo, hi)]

    def segment_apply(self, segments: list[Segment]) -> list[Segment]:
        delta = defaultdict(int)

        for lo, hi, count in segments:
            for a, b in self.split(lo, hi):
                new_lo, new_hi = sorted((self.apply(a), self.apply(b)))
                delta[new_lo] += count

                if new_hi < inf:
                    delta[new_hi+1] -= count

        result, total, start = [], 0, -inf

        for point in sorted(delta):
            if delta[point] == 0:
                continue

            if -inf < point < inf:
                result.append((start, point - 1, total))
                start = point

            total += delta[point]

        result.append((start, inf, total))
        return result


Segment = tuple[float, float, int]

class SprawlingWarehouse(Problem):
    PARSERS: list[tuple[
        re.Pattern[str],
        Callable[[re.Match[str]], Oper]
    ]] = [
        (
            re.compile(r"acc = acc \+ ([-]?\d+)(?: if acc ([><]) ([-]?\d+))?"),
            lambda m: Oper(
                OperType.SUM,
                int(m[1]),
                None if m[2] is None else Cond(
                    CondType.GT if m[2] == '>' else CondType.LT,
                    int(m[3])
                )
            )
        ),
        (
            re.compile(r"acc = ([-]?\d+) - acc(?: if acc ([><]) ([-]?\d+))?"),
            lambda m: Oper(
                OperType.SUB,
                int(m[1]),
                None if m[2] is None else Cond(
                    CondType.GT if m[2] == '>' else CondType.LT,
                    int(m[3])
                )
            )
        ),
    ]

    def _parse_oper(self, oper: str) -> Oper:
        for pattern, builder in SprawlingWarehouse.PARSERS:
            if match := pattern.fullmatch(oper):
                return builder(match)

        raise ValueError(f"invalid oper: {oper}")

    def _parse_opers(self, input: str) -> list[Oper]:
        return list(map(self._parse_oper, input.splitlines()))

    def _part1(self, input: str) -> int:
        opers = self._parse_opers(input)

        return int(reduce(lambda acc, op: op.apply(acc), opers, 2026))

    def _part2(self, input: str) -> int:
        opers = self._parse_opers(input)
        segments = [(-inf, inf, 1)]

        for op in opers:
            segments = op.segment_apply(segments)

        for a, b, count in segments:
            if a <= 2026 <= b:
                return count

        raise ValueError("failed to retrieve count")
