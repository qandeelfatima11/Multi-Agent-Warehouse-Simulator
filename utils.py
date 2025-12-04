import random
from typing import Tuple
from models import Robot, Package

GridPos = Tuple[int, int]

def generate_scenario(num_robots: int =5, num_packages: int =50, grid_w: int =100, grid_h: int =100, seed: int | None = None):
    if seed is not None:
        random.seed(seed)
    robots = {}
    for i in range(num_robots):
        robots[i+1] = Robot(id=i+1, pos=(random.randint(0, grid_w-1), random.randint(0, grid_h-1)))
    packages = {}
    for j in range(num_packages):
        packages[j+1] = Package(id=j+1, pos=(random.randint(0, grid_w-1), random.randint(0, grid_h-1)))
    return robots, packages
