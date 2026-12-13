from .parser import Parser
from .runner import Runner


def main() -> None:
    parser = Parser.build()
    args = parser.parse_args()

    solutions = Runner.solve(
        args.day,
        args.part,
        args.debug,
        args.timed
    )

    print(solutions)
