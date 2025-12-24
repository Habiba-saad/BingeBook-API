from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple

import numpy as np

Pos = Tuple[int, int]


@dataclass
class StaticMaze:
    grid: np.ndarray
    start: Pos
    goal: Pos


def parse_ascii(ascii_map: str) -> StaticMaze:
    lines = [ln.strip() for ln in ascii_map.strip().splitlines() if ln.strip()]
    rows = len(lines)
    cols = len(lines[0].split())
    grid = np.zeros((rows, cols), dtype=np.int8)
    start = (-1, -1)
    goal = (-1, -1)
    symbol_to_val = {".": 0, "#": 1, "S": 2, "F": 3, "A": 0, "G": 0}
    for r, line in enumerate(lines):
        tokens = line.split()
        for c, tok in enumerate(tokens):
            grid[r, c] = symbol_to_val.get(tok, 0)
            if tok == "A":
                start = (r, c)
            if tok == "G":
                goal = (r, c)
    return StaticMaze(grid=grid, start=start, goal=goal)


def _neighbors(grid: np.ndarray, pos: Pos) -> List[Pos]:
    r, c = pos
    n = grid.shape[0]
    out = []
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < n and 0 <= nc < n and grid[nr, nc] != 1:
            out.append((nr, nc))
    return out


def _has_path(grid: np.ndarray, start: Pos, goal: Pos) -> bool:
    from collections import deque
    q = deque([start])
    seen = {start}
    while q:
        cur = q.popleft()
        if cur == goal:
            return True
        for nxt in _neighbors(grid, cur):
            if nxt in seen:
                continue
            seen.add(nxt)
            q.append(nxt)
    return False


def _carve_path(start: Pos, goal: Pos, size: int, rng: np.random.Generator) -> List[Pos]:
    path = [start]
    r, c = start
    while (r, c) != goal:
        moves = []
        if r < goal[0]:
            moves.append((r + 1, c))
        elif r > goal[0]:
            moves.append((r - 1, c))
        if c < goal[1]:
            moves.append((r, c + 1))
        elif c > goal[1]:
            moves.append((r, c - 1))
        if rng.random() < 0.3:
            alt = []
            if r + 1 < size:
                alt.append((r + 1, c))
            if r - 1 >= 0:
                alt.append((r - 1, c))
            if c + 1 < size:
                alt.append((r, c + 1))
            if c - 1 >= 0:
                alt.append((r, c - 1))
            if alt:
                moves.append(alt[rng.integers(0, len(alt))])
        nxt = moves[rng.integers(0, len(moves))]
        r, c = nxt
        if (r, c) not in path:
            path.append((r, c))
    return path


def _targets(size: int) -> Tuple[int, int, int]:
    if size == 8:
        walls = 14
        sand = 6
        fire = 4
    elif size == 12:
        walls = 36
        sand = 14
        fire = 10
    else:
        walls = 90
        sand = 34
        fire = 24
    return walls, sand, fire


def _apply_cells(grid: np.ndarray, cells: List[Pos], count: int, value: int, rng: np.random.Generator) -> None:
    if not cells or count <= 0:
        return
    idx = rng.permutation(len(cells))[: min(count, len(cells))]
    for i in idx:
        r, c = cells[i]
        grid[r, c] = value


def _generate(size: int) -> StaticMaze:
    rng = np.random.default_rng()
    corners = [(0, 0), (0, size - 1), (size - 1, 0), (size - 1, size - 1)]
    start = corners[rng.integers(0, len(corners))]
    far = [c for c in corners if c != start]
    far_sorted = sorted(far, key=lambda p: abs(p[0] - start[0]) + abs(p[1] - start[1]), reverse=True)
    goal = far_sorted[0]
    while True:
        grid = np.zeros((size, size), dtype=np.int8)
        path = _carve_path(start, goal, size, rng)
        wall_target, sand_target, fire_target = _targets(size)
        open_cells = [(r, c) for r in range(size) for c in range(size) if (r, c) not in path and (r, c) != start and (r, c) != goal]
        _apply_cells(grid, open_cells, wall_target, 1, rng)
        if not _has_path(grid, start, goal):
            continue
        walkable = [(r, c) for r in range(size) for c in range(size) if grid[r, c] == 0 and (r, c) not in (start, goal)]
        _apply_cells(grid, walkable, sand_target, 2, rng)
        walkable = [(r, c) for r, c in walkable if grid[r, c] == 0]
        _apply_cells(grid, walkable, fire_target, 3, rng)
        grid[start] = 0
        grid[goal] = 0
        if _has_path(grid, start, goal):
            return StaticMaze(grid=grid, start=start, goal=goal)


def random_maze() -> StaticMaze:
    size = int(np.random.choice([8, 12, 18]))
    return _generate(size)
