import argparse
from typing import List, Tuple

import matplotlib.pyplot as plt
import matplotlib.animation as animation
import numpy as np

Cell = int
Grid = List[List[Cell]]


def make_empty_grid(rows: int, cols: int) -> Grid:
    return [[0 for _ in range(cols)] for _ in range(rows)]


def reflect_index(i: int, n: int) -> int:
    if 0 <= i < n:
        return i

    if n <= 1:
        return 0

    if i < 0:
        i = -i - 1
    elif i >= n:
        i = 2 * (n - 1) - i

    period = 2 * (n - 1)
    if period > 0:
        i = i % period
        if i >= n:
            i = period - i

    return max(0, min(i, n - 1))


class Boundary:
    PERIODIC = "Periodyczny"
    REFLECTING = "Odbijający"


class Rule:
    CLASSIC = "Classic"
    CUSTOM = "Custom"


def count_neighbors(grid: Grid, r: int, c: int, mode: str) -> int:
    rows, cols = len(grid), len(grid[0])
    s = 0

    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue

            rr, cc = r + dr, c + dc

            if mode == Boundary.PERIODIC:
                rr %= rows
                cc %= cols
            elif mode == Boundary.REFLECTING:
                rr = reflect_index(rr, rows)
                cc = reflect_index(cc, cols)
            else:
                rr %= rows
                cc %= cols

            s += grid[rr][cc]
    return s


def step(grid: Grid, mode: str, rule: str) -> Grid:
    rows, cols = len(grid), len(grid[0])
    newg = make_empty_grid(rows, cols)

    for r in range(rows):
        for c in range(cols):
            n = count_neighbors(grid, r, c, mode)
            alive = grid[r][c] == 1

            if rule == Rule.CLASSIC:
                if alive:
                    newg[r][c] = 1 if n in (2, 3) else 0
                else:
                    newg[r][c] = 1 if n == 3 else 0

            elif rule == Rule.CUSTOM:
                if alive:
                    newg[r][c] = 1 if n in (2, 3, 4) else 0 # przeżywa przy 2-4 sąsiadach
                else:
                    newg[r][c] = 1 if n in (3, 4) else 0 # ożywa przy 3-4 sąsiadach

            else:
                if alive:
                    newg[r][c] = 1 if n in (2, 3) else 0
                else:
                    newg[r][c] = 1 if n == 3 else 0

    return newg


GLIDER = [(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)]

BLOCK = [(0, 0), (0, 1), (1, 0), (1, 1)]

PULSAR = [
    (0, 2), (0, 3), (0, 4), (0, 8), (0, 9), (0, 10),
    (2, 0), (2, 5), (2, 7), (2, 12),
    (3, 0), (3, 5), (3, 7), (3, 12),
    (4, 0), (4, 5), (4, 7), (4, 12),
    (5, 2), (5, 3), (5, 4), (5, 8), (5, 9), (5, 10),
    (7, 2), (7, 3), (7, 4), (7, 8), (7, 9), (7, 10),
    (8, 0), (8, 5), (8, 7), (8, 12),
    (9, 0), (9, 5), (9, 7), (9, 12),
    (10, 0), (10, 5), (10, 7), (10, 12),
    (12, 2), (12, 3), (12, 4), (12, 8), (12, 9), (12, 10),
]

TOAD = [
    (1, 2), (1, 3), (1, 4),
    (2, 1), (2, 2), (2, 3)
]

PATTERN_MAP = {
    "glider": GLIDER,
    "block": BLOCK,
    "toad": TOAD,
    "pulsar": PULSAR,
}

RULE_MAP = {
    "classic": Rule.CLASSIC,
    "custom": Rule.CUSTOM,
}

BOUNDARY_MAP = {
    "periodic": Boundary.PERIODIC,
    "reflect": Boundary.REFLECTING,
}


def place_pattern(grid: Grid, pattern, top: int, left: int):
    rows, cols = len(grid), len(grid[0])
    for dr, dc in pattern:
        r, c = top + dr, left + dc
        if 0 <= r < rows and 0 <= c < cols:
            grid[r][c] = 1


def center_place(grid: Grid, pattern):
    if not pattern:
        return

    rows, cols = len(grid), len(grid[0])

    h = max(r for r, _ in pattern) + 1
    w = max(c for _, c in pattern) + 1

    top = (rows - h) // 2
    left = (cols - w) // 2

    place_pattern(grid, pattern, top, left)


def count_alive(grid: Grid) -> int:
    return sum(sum(row) for row in grid)


class LifeRunner:
    def __init__(self, rows, cols, pattern_key, boundary_key, rule_key, interval_ms):

        self.rows = max(200, rows)
        self.cols = max(200, cols)

        self.grid = make_empty_grid(self.rows, self.cols)
        self.step_count = 0
        self.running = True

        self.pattern_key = pattern_key
        self.boundary = BOUNDARY_MAP[boundary_key]
        self.rule = RULE_MAP[rule_key]
        self.interval_ms = max(1, interval_ms)

        center_place(self.grid, PATTERN_MAP[self.pattern_key])

        self.fig, self.ax = plt.subplots(figsize=(10, 10))
        self.ax.set_title(self._title())
        self.ax.set_xticks([])
        self.ax.set_yticks([])

        self.im = self.ax.imshow(np.array(self.grid, dtype=np.uint8), cmap="binary", interpolation="nearest")

        self.cid = self.fig.canvas.mpl_connect('key_press_event', self.on_key)
        self.ani = None

    def _title(self):
        status = "▶ PLAY" if self.running else "⏸ PAUZA"
        alive = count_alive(self.grid)
        return f"{status} | {self.rule} | {self.boundary} | {self.pattern_key} | Krok: {self.step_count} | Żywe: {alive}"

    def on_key(self, event):
        if event.key == ' ':
            self.running = not self.running
            self.ax.set_title(self._title())
            self.fig.canvas.draw_idle()
        elif event.key == 'right':
            self.single_step()
        elif event.key == 'r':
            self.reset()

    def reset(self):
        self.grid = make_empty_grid(self.rows, self.cols)
        center_place(self.grid, PATTERN_MAP[self.pattern_key])
        self.step_count = 0
        self.ax.set_title(self._title())
        self.im.set_data(np.array(self.grid, dtype=np.uint8))
        self.fig.canvas.draw_idle()

    def single_step(self):
        self.grid = step(self.grid, self.boundary, self.rule)
        self.step_count += 1
        self.ax.set_title(self._title())
        self.im.set_data(np.array(self.grid, dtype=np.uint8))
        self.fig.canvas.draw_idle()

    def _update_frame(self, _):
        if self.running:
            self.grid = step(self.grid, self.boundary, self.rule)
            self.step_count += 1
            self.im.set_data(np.array(self.grid, dtype=np.uint8))
            self.ax.set_title(self._title())
        return [self.im]

    def start_animation(self):
        self.ani = animation.FuncAnimation(
            self.fig,
            self._update_frame,
            interval=self.interval_ms,
            blit=False,
            cache_frame_data=False,
        )


def parse_args():
    parser = argparse.ArgumentParser(description="2D Gra w życie")
    parser.add_argument('--rows', type=int, default=200)
    parser.add_argument('--cols', type=int, default=200)
    parser.add_argument('--pattern', choices=list(PATTERN_MAP.keys()), default='glider')
    parser.add_argument('--boundary', choices=list(BOUNDARY_MAP.keys()), default='periodic')
    parser.add_argument('--rule', choices=list(RULE_MAP.keys()), default='classic')
    parser.add_argument('--interval', type=int, default=60)
    return parser.parse_args()


def main():
    args = parse_args()

    runner = LifeRunner(
        rows=args.rows,
        cols=args.cols,
        pattern_key=args.pattern,
        boundary_key=args.boundary,
        rule_key=args.rule,
        interval_ms=args.interval,
    )
    runner.start_animation()
    plt.show()


if __name__ == "__main__":
    main()