from typing import Dict, Any
from models import Robot, Package
from coordinator import AuctionCoordinator

MAX_MESSAGES_PER_SEC = 10

class RobotAgent:
    def __init__(self, robot: Robot, packages: Dict[int, Package], bus, auction_helper: AuctionCoordinator | None = None):
        self.r = robot
        self.packages = packages
        self.bus = bus
        self.auction_helper = auction_helper

    def process_messages(self, msgs, now_ts: float):
        for m in msgs:
            if m["type"] == "assign":
                if m["robot"] != self.r.id:
                    continue
                pkgs = m.get("packages", [])
                if not pkgs:
                    continue
                for pid in pkgs:
                    p = self.packages.get(pid)
                    if p and not p.picked and len(self.r.carrying) < self.r.capacity:
                        self.r.target_package = pid
                        self.r.target = p.pos
                        self.r.state = "to_pick"
                        break
            elif m["type"] == "auction":
                pkg_id = m["pkg_id"]
                pos = tuple(m["pos"])
                owner = m["owner"]
                if len(self.r.carrying) >= self.r.capacity:
                    continue
                dist = abs(self.r.pos[0]-pos[0]) + abs(self.r.pos[1]-pos[1])
                if dist > 50:
                    continue
                bid_val = self.r.estimate_cost(pos)
                if self.r.can_send(now_ts, MAX_MESSAGES_PER_SEC):
                    self.r.stamp(now_ts)
                    if self.auction_helper:
                        self.auction_helper.collect_bid(pkg_id, self.r.id, bid_val)
            elif m["type"] == "award":
                if m.get("winner") == self.r.id:
                    pid = m.get("pkg_id")
                    p = self.packages.get(pid)
                    if p and not p.picked and len(self.r.carrying) < self.r.capacity:
                        self.r.target_package = pid
                        self.r.target = p.pos
                        self.r.state = "to_pick"

    def step(self):
        if self.r.target and self.r.pos != self.r.target:
            self.r.step_towards(self.r.target)
        if self.r.state == "to_pick" and self.r.target_package is not None:
            p = self.packages.get(self.r.target_package)
            if p and not p.picked and self.r.pos == p.pos:
                p.picked = True
                self.r.carrying.append(p.id)
                self.r.state = "to_drop"
                self.r.target = p.dest
        if self.r.state == "to_drop" and self.r.carrying:
            pid = self.r.carrying[0]
            p = self.packages.get(pid)
            if p and self.r.pos == p.dest:
                p.delivered = True
                self.r.carrying.remove(pid)
                self.r.state = "idle"
                self.r.target = None
                self.r.target_package = None
