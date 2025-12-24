from __future__ import annotations

from typing import List, Tuple

import numpy as np

Pos = Tuple[int, int]

COSTS = {
    0: 1.0,
    2: 3.0,
    3: 6.0,
}


class AgentResult:
    def __init__(self, path: List[Pos], success: bool, reward: float, cost: float) -> None:
        self.path = path
        self.success = success
        self.reward = reward
        self.cost = cost

    @property
    def steps(self) -> int:
        return len(self.path)

    @property
    def efficiency(self) -> float:
        return self.reward / max(1, self.steps)


class BaseAgent:
    name = "Base"

    def plan(self, grid: np.ndarray, start: Pos, goal: Pos) -> AgentResult:
        raise NotImplementedError

    def neighbors(self, grid: np.ndarray, pos: Pos) -> List[Pos]:
        n = grid.shape[0]
        x, y = pos[1], pos[0]
        res = []
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < n and 0 <= ny < n and grid[ny, nx] != 1:
                res.append((ny, nx))
        return res

    def reward_and_cost(self, grid: np.ndarray, path: List[Pos], success: bool) -> Tuple[float, float]:
        cost = 0.0
        for r, c in path[1:]:
            terrain = int(grid[r, c])
            step_cost = COSTS.get(terrain, 1.0)
            cost += step_cost
        reward = -cost
        if success:
            reward += 100.0
        return reward, cost

