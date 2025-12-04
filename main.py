# main.py
import argparse, json, time
from models import Robot, Package
from utils import generate_scenario
from message_bus import MessageBus
from coordinator import CentralizedCoordinator, AuctionCoordinator
from agent import RobotAgent

MAX_MESSAGES_PER_SEC = 10
SIM_TICK_SECONDS = 0.1
MAX_STEPS = 500000

def run_sim(mode: str = "centralized", num_robots=5, num_packages=50, seed=None, verbose=False, record_ts=False):
    robots, packages = generate_scenario(num_robots, num_packages, seed=seed)
    bus = MessageBus()
    t = 0.0
    step = 0
    auction_helper = AuctionCoordinator() if mode == "auction" else None
    if mode == "centralized":
        coord = CentralizedCoordinator(robots, packages)
    else:
        coord = auction_helper
    agents = {rid: RobotAgent(r, packages, bus, auction_helper) for rid, r in robots.items()}

    delivered_ts = []
    start_wall = time.time()
    while step < MAX_STEPS:
        t += SIM_TICK_SECONDS
        if mode == "centralized":
            coord.compute_and_send(t, bus, MAX_MESSAGES_PER_SEC)
        else:
            for rid, r in robots.items():
                if r.state == "idle" and len(r.carrying) < r.capacity:
                    candidates = [p for p in packages.values() if not p.picked]
                    if not candidates:
                        continue
                    candidates.sort(key=lambda p: abs(p.pos[0]-r.pos[0]) + abs(p.pos[1]-r.pos[1]))
                    nearest = candidates[0]
                    auction_helper.announce(r.id, nearest.id, nearest.pos, bus, t)
        msgs = bus.collect()
        for rid, agent in agents.items():
            agent.process_messages(msgs, t)
        if mode == "auction":
            for pid in list(auction_helper.bids.keys()):
                if auction_helper.bids[pid]:
                    auction_helper.resolve(pid, bus, t)
            msgs2 = bus.collect()
            for rid, agent in agents.items():
                agent.process_messages(msgs2, t)
        for agent in agents.values():
            agent.step()
        delivered = sum(1 for p in packages.values() if p.delivered)
        if record_ts and (step % 10 == 0):
            delivered_ts.append((step, delivered))
        if verbose and step % 100 == 0:
            print(f"step {step} t={t:.2f} delivered {delivered}/{len(packages)}")
        if delivered >= len(packages):
            break
        step += 1
    wall = time.time() - start_wall
    summary = {
        "steps": step,
        "sim_time": t,
        "wall_time_s": wall,
        "delivered": delivered,
        "total_packages": len(packages)
    }
    return summary, delivered_ts

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["centralized", "auction"], default="centralized")
    parser.add_argument("--robots", type=int, default=5)
    parser.add_argument("--packages", type=int, default=50)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--record", action="store_true", help="record delivered counts over time")
    args = parser.parse_args()
    summary, ts = run_sim(mode=args.mode, num_robots=args.robots, num_packages=args.packages, seed=args.seed, verbose=args.verbose, record_ts=args.record)
    print(json.dumps(summary, indent=2))
    if args.record:
        print(ts)
