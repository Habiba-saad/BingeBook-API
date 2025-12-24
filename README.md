Maze Agents Simulator
=====================

What this is
- Interactive grid-world simulator with three agents: A* Search, Goal-Based, Utility-Based.
- Random solvable mazes on demand (sizes: 8×8, 12×12, 18×18) with start/goal in opposite corners and a carved path.
- Visualizes terrain, path, and animated agent movement; reports per-run metrics.

Environment
- Cell types and costs: Normal=1, Sand=3, Fire=6, Wall=blocked.
- Colors: Wall (slate), Sand (yellow), Fire (red), Start (orange), Goal (green), Agent (light blue).
- Moves: up, down, left, right.

Generation rules
- Size chosen from {8, 12, 18}.
- Start/goal picked from farthest corners.
- A connecting path is carved first; walls are placed, then sand, then fire; solvability is rechecked.

Agents
- A* Search: weighted shortest path with Manhattan heuristic; uses terrain costs.
- Goal-Based: greedy to the goal, prefers unvisited neighbors; ignores terrain cost/risk.
- Utility-Based: scores moves with distance, terrain cost, risk, and revisit penalty; avoids fire and loops when possible.

UI and controls
- Buttons: Start (run selected agent), Reset (reload current maze), Random Maze (new maze).
- Agent selector: A* Search, Goal-Based, Utility-Based.
- Metrics shown per run: Success, Steps, Cost, Reward, Score (reward/step), Time (ms).
- Map info shows maze size and start/goal coordinates.

How to run
1) Activate venv
   ```powershell
   cd "C:\Users\Habiba saad\Desktop\Ai Agent Proj"
   . .venv\Scripts\Activate.ps1
   ```
2) Launch
   ```powershell
   python main.py
   ```

Repo prep (you push)
```powershell
cd "C:\Users\Habiba saad\Desktop\Ai Agent Proj"
git add .
git commit -m "Add README and maze agents simulator"
# set your remote once:
# git remote add origin https://github.com/<your-username>/<repo>.git
git push -u origin main
```

