from typing import Dict, List
from models import Robot, Package
from collections import defaultdict

class CentralizedCoordinator:
    def __init__(self, robots: Dict[int, Robot], packages: Dict[int, Package]):
        self.robots = robots
        self.packages = packages
        self.assigned = set()

    def compute_and_send(self, now_ts: float, bus, max_msg_per_sec: int):
        free_packages = [p for p in self.packages.values() if (not p.picked and p.id not in self.assigned)]
        for rid, r in sorted(self.robots.items(), key=lambda x: (len(x[1].carrying), x[0])):
            slots = r.capacity - len(r.carrying)
            if slots <= 0:
                continue
            if not free_packages:
                break
            free_packages.sort(key=lambda p: abs(p.pos[0]-r.pos[0]) + abs(p.pos[1]-r.pos[1]))
            pick = []
            for _ in range(slots):
                if not free_packages:
                    break
                p = free_packages.pop(0)
                pick.append(p.id)
                self.assigned.add(p.id)
            payload = {"type": "assign", "robot": rid, "packages": pick, "t": now_ts}
            bus.broadcast(payload)

class AuctionCoordinator:
    def __init__(self):
        self.active = {}
        self.bids = defaultdict(list)

    def announce(self, owner_id: int, pkg_id: int, pos, bus, t):
        msg = {"type": "auction", "owner": owner_id, "pkg_id": pkg_id, "pos": pos, "t": t}
        self.active[pkg_id] = owner_id
        bus.broadcast(msg)

    def collect_bid(self, pkg_id: int, bidder: int, bid_value: float):
        self.bids[pkg_id].append((bid_value, bidder))

    def resolve(self, pkg_id: int, bus, t):
        bids = self.bids.get(pkg_id, [])
        if not bids:
            return None
        bids.sort()
        winner = bids[0][1]
        owner = self.active.get(pkg_id)
        award = {"type": "award", "pkg_id": pkg_id, "winner": winner, "owner": owner, "t": t}
        bus.broadcast(award)
        self.bids[pkg_id] = []
        if pkg_id in self.active:
            del self.active[pkg_id]
        return award
