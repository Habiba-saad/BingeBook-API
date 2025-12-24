from __future__ import annotations

import numpy as np

from agent_base import AgentResult, BaseAgent, Pos, COSTS


class UtilityAgent(BaseAgent):
    name = "Utility-Based"

    def plan(self, grid: np.ndarray, start: Pos, goal: Pos) -> AgentResult:
        pos = start
        path = [pos]
        visited = set([pos])

        def utility(p: Pos) -> float:
            man = abs(p[0] - goal[0]) + abs(p[1] - goal[1])
            open_neighbors = len(self.neighbors(grid, p))
            revisit_penalty = 1.5 if p in visited else 0.0
            terrain = int(grid[p[0], p[1]])
            step_cost = COSTS.get(terrain, 1.0)
            risk = 2.0 if terrain == 3 else 0.0
            return -man - step_cost - risk + 0.35 * open_neighbors - revisit_penalty

        for _ in range(grid.size):
            nbrs = self.neighbors(grid, pos)
            if not nbrs:
                break
            scores = [(utility(p), p) for p in nbrs]
            scores.sort(key=lambda x: x[0], reverse=True)
            best_score = scores[0][0]
            top = [p for s, p in scores if s >= best_score - 0.1]
            pos = top[0]
            path.append(pos)
            if pos == goal:
                reward, path_cost = self.reward_and_cost(grid, path, True)
                return AgentResult(path, True, reward, path_cost)
            if pos in visited:
                break
            visited.add(pos)
        reward, path_cost = self.reward_and_cost(grid, path, False)
        return AgentResult(path, False, reward, path_cost)

