from abc import ABC, abstractmethod


class Problem(ABC):
    @abstractmethod
    def _part1(self, input: str) -> object:
        ...

    @abstractmethod
    def _part2(self, input: str) -> object:
        ...

    def solve_part1(self, input: str) -> str:
        solution = self._part1(input)

        return str(solution)

    def solve_part2(self, input: str) -> str:
        try:
            solution = self._part2(input)
        except Exception as e:
            return f"{type(e).__name__}: {e}"

        return str(solution)
