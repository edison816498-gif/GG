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
    power_output: float = 0.0
    powered: bool = True
    recipe_progress: float = 0.0
    direction: int = 0
    def __post_init__(self):
        self.power_demand = {"miner":1.0,"smelter":3.0,"turret":1.0,"refinery":5.0,"chemical_plant":5.0,"ammo_factory":4.0,"cannon_turret":4.0,"heavy_machine_gun":2.0,"mortar":3.0,"research_lab":2.0,"water_pump":2.0,"fluid_pump":1.0,"inserter":1.5}.get(self.kind,0.0)
        self.power_output = {"solar_panel":16.0}.get(self.kind,0.0)
    @property
    def radius(self):
        return {"miner":27,"smelter":31,"turret":29,"refinery":36,"chemical_plant":34,"ammo_factory":34,"cannon_turret":34,"heavy_machine_gun":30,"mortar":35,"research_lab":30,"burner_generator":38,"solar_panel":28,"power_pole":12,"water_pump":30,"pipe":10,"fluid_tank":25,"fluid_pump":18,"storage_chest":20,"inserter":12}.get(self.kind,24)

@dataclass
class Conveyor:
    x: float
    y: float
    direction: int = 0
    kind: str = "conveyor"
    output_cursor: int = 0
    pair_index: object = None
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
