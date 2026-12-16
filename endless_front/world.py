import math
import random
from dataclasses import dataclass
from .config import WORLD_W, WORLD_H, TILE

@dataclass
class Deposit:
    x: float
    y: float
    radius: float
    amount: int
    kind: str = "iron"

class World:
    def __init__(self, seed=41):
        self.rng = random.Random(seed)
        self.deposits = []
        # 자원이 지도 전체에 흩어지지 않고, 5개의 큰 철광석 지대에 집중됨.
        centers = [(520, 520), (2550, 570), (650, 1830), (2500, 1840), (1600, 420)]
        for cx, cy in centers:
            cluster_r = self.rng.randint(145, 205)
            for _ in range(22):
                a = self.rng.random() * math.tau
                d = self.rng.random() ** 0.65 * cluster_r
                x = max(90, min(WORLD_W-90, cx + math.cos(a)*d))
                y = max(90, min(WORLD_H-90, cy + math.sin(a)*d))
                self.deposits.append(Deposit(x, y, self.rng.randint(25, 48), self.rng.randint(500, 1100)))
        self.decor = []
        for _ in range(360):
            self.decor.append((self.rng.randint(30, WORLD_W-30),
                               self.rng.randint(30, WORLD_H-30),
                               self.rng.choice(["grass", "rock", "scrub"])))
