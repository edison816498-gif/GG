from dataclasses import dataclass, field
import math

@dataclass
class Building:
    kind: str
    x: float
    y: float
    progress: float = 0.0
    hp: float = 250.0
    cooldown: float = 0.0
    stored: float = 0.0

    @property
    def radius(self):
        return {"miner": 27, "smelter": 31, "turret": 29}.get(self.kind, 24)

@dataclass
class Enemy:
    x: float
    y: float
    hp: float = 65.0
    speed: float = 34.0
    attack_cd: float = 0.0

@dataclass
class Bullet:
    x: float
    y: float
    target: Enemy
    speed: float = 430.0
    damage: float = 22.0
