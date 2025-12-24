from __future__ import annotations

import math
from typing import Dict, List, Optional, Tuple

import numpy as np

from agent_base import AgentResult, BaseAgent, Pos, COSTS


class AStarAgent(BaseAgent):
    name = "A* Search"

    def plan(self, grid: np.ndarray, start: Pos, goal: Pos) -> AgentResult:
        def h(p: Pos) -> float:
            return abs(p[0] - goal[0]) + abs(p[1] - goal[1])

        open_set: List[Tuple[float, float, Pos]] = [(h(start), 0.0, start)]
        came: Dict[Pos, Optional[Pos]] = {start: None}
        g: Dict[Pos, float] = {start: 0.0}

        while open_set:
            _, cost, current = open_set.pop(0)
            if current == goal:
                path: List[Pos] = []
                while current is not None:
                    path.append(current)
                    current = came[current]
                path.reverse()
                reward, path_cost = self.reward_and_cost(grid, path, True)
                return AgentResult(path, True, reward, path_cost)

            for nbr in self.neighbors(grid, current):
                terrain = int(grid[nbr[0], nbr[1]])
                step_cost = COSTS.get(terrain, 1.0)
                tentative = cost + step_cost
                if tentative < g.get(nbr, math.inf):
                    came[nbr] = current
                    g[nbr] = tentative
                    f = tentative + h(nbr)
                    open_set.append((f, tentative, nbr))
                    open_set.sort(key=lambda x: x[0])

        reward, path_cost = self.reward_and_cost(grid, [start], False)
        return AgentResult([start], False, reward, path_cost)

