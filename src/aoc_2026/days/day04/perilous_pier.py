from aoc_2026.problem import Problem


class PerilousPier(Problem):
    def _min_instr(self, barcode: str) -> int:
        # wildcards at the end carry no meaning
        barcode = barcode.rstrip('?')

        if not barcode:
            return 1

        n = len(barcode)

        for p in range(1, n):
            learned = {}

            for i in range(p, n):
                curr = barcode[i]

                # wildcards always match, so we continue
                if curr == '?':
                    continue

                j = i % p

                # otherwise we compute the character we need
                want = barcode[j] if barcode[j] != '?' else learned.setdefault(j, curr)

                # and if it doesn't match we start again
                if curr != want:
                    break
            else:
                return p

        return n

    def _part1(self, input: str) -> int:
        barcodes = input.splitlines()
        instr_size = map(self._min_instr, barcodes)

        return sum(instr_size)

    def _part2(self, input: str) -> int:
        barcode = input.replace('\n', '')
        return self._min_instr(barcode)
