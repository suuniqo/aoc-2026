from dataclasses import dataclass, field


@dataclass
class Solution:
    day: int
    part1: str | None = None
    part2: str | None = None
    time1: float | None = None
    time2: float | None = None

    def add_part1(self, solution: str, time: float | None = None) -> None:
        self.part1 = solution
        self.time1 = time

    def add_part2(self, solution: str, time: float | None = None) -> None:
        self.part2 = solution
        self.time2 = time

    def _format_part(self, part: object) -> str:
        return str(part)

    def _format_time(self, time: float | None) -> str:
        if time is None:
            return ""

        return f"{time * 1000:.4f}"

    def entries(self):
        if self.part1 is not None:
            yield "part 1:", self._format_part(self.part1), self._format_time(self.time1)

        if self.part2 is not None:
            yield "part 2:", self._format_part(self.part2), self._format_time(self.time2)

@dataclass
class Solutions:
    days: list[Solution] = field(default_factory=list)

    def add(self, solution: Solution) -> None:
        self.days.append(solution)

    def __str__(self) -> str:
        entries = [
            (day.day, *entry)
            for day in self.days
            for entry in day.entries()
        ]

        if not entries:
            raise ValueError("no solutions were provided")

        max_part_width = max(len(part) for _, _, part, _ in entries)
        max_time_width = max(len(time) for _, _, _, time in entries)

        return "\n\n".join(
            "\n".join(
                f"day {day:02d}: {label} {part:<{max_part_width}}"
                + (f"\t{time:>{max_time_width}} ms" if time else "")
                for day, label, part, time in entries
                if day == current_day
            )
            for current_day in dict.fromkeys(day for day, *_ in entries)
        ) + "\n"
