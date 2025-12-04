from dataclasses import dataclass, field
from typing import Tuple, List
GridPos = Tuple[int, int]

@dataclass
class Package:
    id: int
    pos: GridPos
    picked: bool = False
    delivered: bool = False
    dest: GridPos = (0, 0)

@dataclass
class Robot:
    id: int
    pos: GridPos
    capacity: int = 2
    carrying: List[int] = field(default_factory=list)
    state: str = "idle"  # idle, to_pick, to_drop
    target: GridPos | None = None
    target_package: int | None = None
    messages_sent: list = field(default_factory=list)
    total_distance: int = 0

    def can_send(self, now_ts: float, max_per_sec: int) -> bool:
        while self.messages_sent and now_ts - self.messages_sent[0] > 1.0:
            self.messages_sent.pop(0)
        return len(self.messages_sent) < max_per_sec

    def stamp(self, now_ts: float):
        self.messages_sent.append(now_ts)

    def estimate_cost(self, package_pos: GridPos) -> float:
        return abs(self.pos[0]-package_pos[0]) + abs(self.pos[1]-package_pos[1]) + 10 * len(self.carrying)

    def step_towards(self, dest: GridPos):
        if self.pos == dest:
            return
        x, y = self.pos
        tx, ty = dest
        if x < tx:
            x += 1
        elif x > tx:
            x -= 1
        elif y < ty:
            y += 1
        elif y > ty:
            y -= 1
        self.pos = (x, y)
        self.total_distance += 1
