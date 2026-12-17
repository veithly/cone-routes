"""Find four constrained routes from one pixel to all image edges."""

from dataclasses import dataclass
from fractions import Fraction

Cell = tuple[int, int]
Path = tuple[Cell, ...]


@dataclass(frozen=True)
class Routes:
    """Paths include the hub and the terminal cell, in that order."""

    up: Path
    down: Path
    left: Path
    right: Path


class Mask:
    """A rectangular bitmap; '#' is open and '.' is closed."""

    def __init__(self, lines):
        lines = tuple(lines)
        if not lines or not all(isinstance(s, str) and s for s in lines):
            raise ValueError("expected one or more nonempty strings")
        height, width = len(lines), len(lines[0])
        rows, cols = [0] * height, [0] * width
        for i, line in enumerate(lines):
            if len(line) != width or set(line) - {"#", "."}:
                raise ValueError("expected equal widths and only # and .")
            for j, ch in enumerate(line):
                if ch == "#":
                    rows[i] |= 1 << j
                    cols[j] |= 1 << i
        self._rows, self._cols = tuple(rows), tuple(cols)
        self.shape = height, width

    @staticmethod
    def _route(rows, a, b, step, slope, swap):
        prev, layers = 1 << b, []
        for depth, row in enumerate(range(a, len(rows) if step > 0 else -1, step)):
            radius = depth * slope.numerator // slope.denominator
            lo = max(0, b - radius)
            stop = min(rows[row].bit_length(), b + radius + 1)
            if lo >= stop:
                return None
            window = (1 << stop) - (1 << lo)
            prev = rows[row] & window & (prev | prev << 1 | prev >> 1)
            if not prev:
                return None
            layers.append((row, prev))
        bit = prev & -prev
        path = []
        for row, possible in reversed(layers):
            options = possible & (bit | bit << 1 | bit >> 1)
            bit = options & -options
            y = bit.bit_length() - 1
            path.append((y, row) if swap else (row, y))
        return tuple(reversed(path))

    def connect(self, row: int, col: int, slope=Fraction(1, 2)):
        """Return inclusive routes, or None if any of the four arms fails.

        At depth d an arm can move laterally at most floor(d * slope)
        from its starting line. Each individual lateral step is at most one.
        """
        if type(row) is not int or type(col) is not int:
            raise TypeError("expected integer coordinates")
        if not (0 <= row < self.shape[0] and 0 <= col < self.shape[1]):
            raise IndexError("hub outside image")
        if type(slope) not in (int, Fraction) or not 0 <= slope < 1:
            raise ValueError("slope must be an exact fraction in [0, 1)")
        paths = []
        for data, a, b, swap in ((self._rows, row, col, False),
                                (self._cols, col, row, True)):
            for direction in (-1, 1):
                path = self._route(data, a, b, direction, slope, swap)
                if path is None:
                    return None
                paths.append(path)
        return Routes(*paths)
