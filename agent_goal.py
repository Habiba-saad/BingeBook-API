from __future__ import annotations

import numpy as np

from agent_base import AgentResult, BaseAgent, Pos


class GoalAgent(BaseAgent):
    name = "Goal-Based"

    def plan(self, grid: np.ndarray, start: Pos, goal: Pos) -> AgentResult:
        pos = start
        path = [pos]
        visited = set([pos])
        for _ in range(grid.size):
            nbrs = self.neighbors(grid, pos)
            if not nbrs:
                break
            nbrs.sort(key=lambda p: abs(p[0] - goal[0]) + abs(p[1] - goal[1]))
            next_pos = None
            for cand in nbrs:
                if cand not in visited:
                    next_pos = cand
                    break
            if next_pos is None:
                next_pos = nbrs[0]
            pos = next_pos
            path.append(pos)
            if pos == goal:
                reward, path_cost = self.reward_and_cost(grid, path, True)
                return AgentResult(path, True, reward, path_cost)
            if pos in visited:
                break
            visited.add(pos)
        reward, path_cost = self.reward_and_cost(grid, path, False)
        return AgentResult(path, False, reward, path_cost)

