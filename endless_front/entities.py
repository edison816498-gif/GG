from dataclasses import dataclass, field

@dataclass
class Building:
    kind: str
    x: float
    y: float
    progress: float = 0.0
    hp: float = 250.0
    cooldown: float = 0.0
    stored: float = 0.0
    input_ore: float = 0.0
    input_items: dict = field(default_factory=dict)
    output_items: dict = field(default_factory=dict)
    input_fluids: dict = field(default_factory=dict)
    output_fluids: dict = field(default_factory=dict)
    output_kind: str = "iron_ore"
    ammo: float = 0.0
    power_demand: float = 0.0
    powered: bool = True
    recipe_progress: float = 0.0
    @property
    def radius(self):
        return {"miner":27,"smelter":31,"turret":29,"refinery":36,"chemical_plant":34,"ammo_factory":34,"cannon_turret":34,"heavy_machine_gun":30,"mortar":35,"research_lab":30}.get(self.kind,24)

@dataclass
class Conveyor:
    x: float
    y: float
    direction: int = 0
    @property
    def vector(self):
        return ((1,0),(0,1),(-1,0),(0,-1))[self.direction%4]

@dataclass
class ConveyorItem:
    conveyor_index: int
    progress: float = 0.0
    kind: str = "iron_ore"

@dataclass
class Enemy:
    x: float
    y: float
    hp: float = 65.0
    speed: float = 34.0
    attack_cd: float = 0.0
    target_building: object = None
    strategic_target: object = None
    kind: str = "infantry"
    attack_damage: float = 12.0
    attack_interval: float = 1.0
    detection_range: float = 190.0

@dataclass
class Bullet:
    x: float
    y: float
    target: Enemy
    speed: float = 430.0
    damage: float = 22.0
    splash: float = 0.0
