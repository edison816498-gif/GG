import math
import random
from dataclasses import dataclass
from .config import WORLD_W, WORLD_H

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
        self._clusters("iron", [(520,520),(2550,570),(650,1830),(2500,1840),(1600,420)], 22, 145, 205, 500, 1100)
        self._clusters("copper", [(350,1120),(2860,1190),(1550,2150)], 18, 130, 185, 420, 900)
        self._clusters("saltpeter", [(1050,350),(2150,2050)], 16, 110, 155, 300, 650)
        self._clusters("oil", [(850,1250),(2350,900)], 12, 95, 135, 600, 1200)
        self.decor = []
        for _ in range(360):
            self.decor.append((self.rng.randint(30, WORLD_W-30),
                               self.rng.randint(30, WORLD_H-30),
                               self.rng.choice(["grass", "rock", "scrub"])))

    def _clusters(self, kind, centers, count, min_radius, max_radius, min_amount, max_amount):
        for cx, cy in centers:
            cluster_r = self.rng.randint(min_radius, max_radius)
            for _ in range(count):
                a = self.rng.random() * math.tau
                d = self.rng.random() ** 0.65 * cluster_r
                x = max(90, min(WORLD_W-90, cx + math.cos(a)*d))
                y = max(90, min(WORLD_H-90, cy + math.sin(a)*d))
                self.deposits.append(Deposit(x, y, self.rng.randint(25, 48),
                                             self.rng.randint(min_amount, max_amount), kind))
