import argparse


class Parser:
    def __init__(self, parser: argparse.ArgumentParser) -> None:
        self.parser = parser

    @staticmethod
    def _positive_int(arg: str) -> int:
        n = int(arg)

        if n <= 0:
            raise argparse.ArgumentTypeError("must be a natural number")

        return n

    @classmethod
    def build(cls) -> Parser:
        parser = argparse.ArgumentParser(
            description="Solutions of Advent of Code 2026"
        )

        parser.add_argument(
            "day",
            type=int,
            choices=range(1, 13),
            nargs="?",
        )
        parser.add_argument(
            "part",
            type=int,
            choices=range(1, 3),
            nargs="?"
        )
        parser.add_argument(
            "-t", "--timed",
            nargs="?",
            type=Parser._positive_int,
            const=True,
            default=False,
        )
        parser.add_argument("-d", "--debug", action="store_true")

        return cls(parser)

    def _validate_args(self, args: argparse.Namespace) -> argparse.Namespace:
        if args.day == 12 and args.part == 2:
            self.parser.error("day 12 does not have part 2")

        return args

    def parse_args(self) -> argparse.Namespace:
        args = self.parser.parse_args()

        return self._validate_args(args)
