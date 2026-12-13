import math

from dataclasses import dataclass

from aoc_2026.problem import Problem


@dataclass
class PassParam:
    start: int
    length: int

class WordPass(Problem):
    def _parse_seed(self, input: str) -> tuple[list[str], PassParam]:
        lines = input.splitlines()

        seed = list(lines[0].rsplit(None, 1)[-1])
        param = PassParam(
            int(lines[1].rsplit(None, 1)[-1])-1,
            int(lines[2].rsplit(None, 1)[-1]),
        )

        return seed, param

    def _find_pass(self, param: PassParam, seed: list[str]) -> list[str]:
        len_min = param.start + param.length

        i = 1
        while len(seed) < len_min:
            seed.extend(seed[2*i-2:i-2 if i > 1 else None:-1])
            i += 1

        return seed[param.start:param.start+param.length]


    def _part1(self, input: str) -> str:
        seed, param = self._parse_seed(input)

        new_param, rev = self._reduce_param(param, len(seed))
        passwd = self._find_pass(new_param, seed)

        if rev:
            passwd.reverse()

        return ''.join(passwd)

    def _min_rounds(self, param: PassParam, seed_len: int) -> int:
        c = 2 * (param.start + param.length - seed_len)
        delta = 1 + 4 * c
        return math.ceil((1 + math.sqrt(delta)) / 2)

    def _reduce_param(self, param: PassParam, seed_len: int, rev: bool = False) -> tuple[PassParam, bool]:
        i = self._min_rounds(param, seed_len)

        prev_len = seed_len + int(((i - 1) * (i - 2)) / 2)
        next_len = seed_len + int((i * (i - 1)) / 2)

        if param.start < prev_len:
            return param, rev

        rel_start = next_len - (param.start + param.length)
        new_param = PassParam((i - 2) + rel_start, param.length)

        return self._reduce_param(new_param, seed_len, not rev)

    def _part2(self, input: str) -> str:
        seed, param = self._parse_seed(input)
        param.start += 10**14

        new_param, rev = self._reduce_param(param, len(seed))
        passwd = self._find_pass(new_param, seed)

        if rev:
            passwd.reverse()

        return ''.join(passwd)
