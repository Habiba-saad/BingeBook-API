
from __future__ import annotations

import sys
from typing import Dict

from PySide6 import QtCore, QtGui, QtWidgets

from static_mazes import random_maze, StaticMaze
from agent_base import AgentResult, BaseAgent
from agent_astar import AStarAgent
from agent_goal import GoalAgent
from agent_utility import UtilityAgent

AGENTS: Dict[str, BaseAgent] = {
    "A* Search": AStarAgent(),
    "Goal-Based": GoalAgent(),
    "Utility-Based": UtilityAgent(),
}


class MazeView(QtWidgets.QGraphicsView):
    def __init__(self, maze: StaticMaze) -> None:
        super().__init__()
        self.maze = maze
        self.scene = QtWidgets.QGraphicsScene(self)
        self.setScene(self.scene)
        self.cell = 26
        self.setRenderHint(QtGui.QPainter.Antialiasing)
        self.setBackgroundBrush(QtGui.QColor("#0b1221"))
        self.setAlignment(QtCore.Qt.AlignCenter)
        self.setMinimumSize(520, 520)
        self.agent_item = None
        self.path_items = []
        self.draw_maze()

    def resizeEvent(self, event: QtGui.QResizeEvent) -> None:
        super().resizeEvent(event)
        self.fitInView(self.scene.sceneRect(), QtCore.Qt.KeepAspectRatio)

    def draw_maze(self) -> None:
        self.scene.clear()
        n = self.maze.grid.shape[0]
        for r in range(n):
            for c in range(n):
                rect = QtCore.QRectF(c * self.cell, r * self.cell, self.cell, self.cell)
                val = int(self.maze.grid[r, c])
                color = QtGui.QColor("#0f172a")
                if val == 1:
                    color = QtGui.QColor("#475569")
                elif val == 2:
                    color = QtGui.QColor("#fbbf24")
                elif val == 3:
                    color = QtGui.QColor("#ef4444")
                self.scene.addRect(rect, QtGui.QPen(QtGui.QColor("#111827")), QtGui.QBrush(color))
        sr, sc = self.maze.start
        gr, gc = self.maze.goal
        self.scene.addRect(sc * self.cell, sr * self.cell, self.cell, self.cell, QtGui.QPen(QtGui.QColor("#f97316")), QtGui.QBrush(QtGui.QColor("#fb923c")))
        self.scene.addRect(gc * self.cell, gr * self.cell, self.cell, self.cell, QtGui.QPen(QtGui.QColor("#22c55e")), QtGui.QBrush(QtGui.QColor("#22c55e")))
        self.agent_item = self.scene.addRect(sc * self.cell + 4, sr * self.cell + 4, self.cell - 8, self.cell - 8, QtGui.QPen(QtGui.QColor("#60a5fa")), QtGui.QBrush(QtGui.QColor("#60a5fa")))
        self.scene.setSceneRect(0, 0, n * self.cell, n * self.cell)

    def draw_path(self, path, color: QtGui.QColor):
        if self.path_items:
            self.path_items = []
        for r, c in path:
            rect = self.scene.addRect(
                c * self.cell + 6,
                r * self.cell + 6,
                self.cell - 12,
                self.cell - 12,
                QtGui.QPen(color, 2),
                QtGui.QBrush(color),
            )
            self.path_items.append(rect)

    def move_agent(self, pos):
        if not self.agent_item:
            return
        r, c = pos
        self.agent_item.setRect(c * self.cell + 4, r * self.cell + 4, self.cell - 8, self.cell - 8)


class MainWindow(QtWidgets.QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Maze Agent Comparator")
        self.resize(1180, 760)

        self.maze: StaticMaze = random_maze()
        self.current_agent_name = "A* Search"
        self.current_result: AgentResult | None = None
        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.animate_step)
        self.anim_path = []
        self.anim_idx = 0
        self.last_elapsed_ms = 0.0
        self.runs = 0
        self.successes = 0
        self.total_steps = 0
        self.total_reward = 0.0

        self.build_ui()

    def build_ui(self) -> None:
        root = QtWidgets.QHBoxLayout(self)
        root.setContentsMargins(18, 18, 18, 18)
        root.setSpacing(18)

        control = QtWidgets.QVBoxLayout()
        control.setSpacing(12)

        title = QtWidgets.QLabel("Maze Agent Comparator")
        title.setStyleSheet("font-size:22px;font-weight:700;color:white;")
        control.addWidget(title)

        self.map_label = QtWidgets.QLabel("")
        self.map_label.setStyleSheet("font-weight:600;color:white;")
        control.addWidget(self.map_label)

        agent_label = QtWidgets.QLabel("Agent")
        agent_label.setStyleSheet("font-weight:600;color:white;")
        control.addWidget(agent_label)
        self.agent_combo = QtWidgets.QComboBox()
        self.agent_combo.addItems(AGENTS.keys())
        self.agent_combo.setCurrentText(self.current_agent_name)
        self.agent_combo.setStyleSheet(
            """
            QComboBox { padding:8px 10px; background:#0f172a; color:white; border-radius:6px; border:1px solid #1f2937; }
            QComboBox QAbstractItemView { background:#0f172a; color:white; selection-background-color:#2563eb; }
            """
        )
        control.addWidget(self.agent_combo)

        btn_layout = QtWidgets.QHBoxLayout()
        btn_layout.setSpacing(10)
        self.start_btn = QtWidgets.QPushButton("Start")
        self.reset_btn = QtWidgets.QPushButton("Reset")
        self.random_btn = QtWidgets.QPushButton("Random Maze")
        for btn in (self.start_btn, self.reset_btn, self.random_btn):
            btn.setCursor(QtCore.Qt.PointingHandCursor)
            btn.setStyleSheet(
                """
                QPushButton { background:#2563eb; color:white; padding:10px 16px; border-radius:8px; font-weight:700; }
                QPushButton:hover { background:#1d4ed8; }
                QPushButton:pressed { background:#1e40af; }
                """
            )
        btn_layout.addWidget(self.start_btn)
        btn_layout.addWidget(self.reset_btn)
        btn_layout.addWidget(self.random_btn)
        control.addLayout(btn_layout)

        self.metrics_label = QtWidgets.QLabel("Metrics will appear here.")
        self.metrics_label.setWordWrap(True)
        self.metrics_label.setStyleSheet(
            "padding:14px; background:#0f172a; color:white; border:1px solid #1f2937; border-radius:10px; font-size:14px;"
        )
        control.addWidget(self.metrics_label)
        control.addStretch()

        self.view = MazeView(self.maze)
        right = QtWidgets.QVBoxLayout()
        right.addWidget(self.view, 1)

        root.addLayout(control, 1)
        root.addLayout(right, 3)

        self.start_btn.clicked.connect(self.start_run)
        self.reset_btn.clicked.connect(self.reset_maze)
        self.random_btn.clicked.connect(self.load_random_maze)
        self._set_maze(self.maze, announce=False)

    def _set_maze(self, maze: StaticMaze, announce: bool = True) -> None:
        self.maze = maze
        self.view.maze = self.maze
        self.view.draw_maze()
        self.anim_path = []
        self.timer.stop()
        self.runs = 0
        self.successes = 0
        self.total_steps = 0
        self.total_reward = 0.0
        self.last_elapsed_ms = 0.0
        self._update_map_label()
        if announce:
            self.metrics_label.setText("New maze loaded. Click Start to run.")

    def reset_maze(self) -> None:
        self._set_maze(self.maze)

    def load_random_maze(self) -> None:
        self._set_maze(random_maze())

    def start_run(self) -> None:
        self.timer.stop()
        self.metrics_label.setText("Running...")
        result = None
        elapsed_ms = 0.0
        self.view.draw_maze()
        self.current_agent_name = self.agent_combo.currentText()
        agent = AGENTS[self.current_agent_name]
        import time
        t0 = time.perf_counter()
        result = agent.plan(self.maze.grid, self.maze.start, self.maze.goal)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        self.last_elapsed_ms = elapsed_ms

        self.current_result = result
        self.anim_path = result.path
        self.anim_idx = 0
        path_color = QtGui.QColor("#0ea5e9")
        if self.current_agent_name == "Goal-Based":
            path_color = QtGui.QColor("#fbbf24")
        elif self.current_agent_name == "Utility-Based":
            path_color = QtGui.QColor("#22c55e")
        self.view.draw_path(result.path, path_color)
        self.runs += 1
        if result.success:
            self.successes += 1
        self.total_steps += result.steps
        self.total_reward += result.reward
        self.metrics_label.setText(self._format_metrics(result, elapsed_ms))
        self.timer.start(60)

    def animate_step(self) -> None:
        if not self.anim_path or self.anim_idx >= len(self.anim_path):
            self.timer.stop()
            return
        self.view.move_agent(self.anim_path[self.anim_idx])
        self.anim_idx += 1
        if self.anim_idx >= len(self.anim_path):
            self.timer.stop()
            if self.current_result:
                self.metrics_label.setText(self._format_metrics(self.current_result, self.last_elapsed_ms))

    def _format_metrics(self, res: AgentResult, elapsed_ms: float) -> str:
        return (
            f"Maze {self.maze.grid.shape[0]}x{self.maze.grid.shape[1]} | Agent: {self.current_agent_name}\n"
            f"Success: {'Yes' if res.success else 'No'} | Steps: {res.steps} | Cost: {res.cost:.1f}\n"
            f"Reward: {res.reward:.1f} | Score (reward/step): {res.efficiency:.3f} | Time: {elapsed_ms:.1f} ms"
        )

    def _update_map_label(self) -> None:
        s = self.maze.start
        g = self.maze.goal
        self.map_label.setText(
            f"Maze size: {self.maze.grid.shape[0]}x{self.maze.grid.shape[1]} | Start: ({s[0]}, {s[1]}) | Goal: ({g[0]}, {g[1]})"
        )


def main() -> None:
    app = QtWidgets.QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

