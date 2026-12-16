"""Production recipes and research progression for ENDLESS FRONT."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Recipe:
    key: str
    name: str
    inputs: dict
    outputs: dict
    seconds: float
    building: str

RECIPES = {
    "iron_plate": Recipe("iron_plate", "철판 제련", {"iron_ore": 2}, {"iron_plate": 1}, 1.25, "smelter"),
    "copper_plate": Recipe("copper_plate", "구리 제련", {"copper_ore": 2}, {"copper_plate": 1}, 1.25, "smelter"),
    "nitric_acid": Recipe("nitric_acid", "질산 제조", {"saltpeter": 2, "water": 1}, {"nitric_acid": 1}, 3.0, "chemical_plant"),
    "gunpowder": Recipe("gunpowder", "화약 제조", {"nitric_acid": 1, "charcoal": 1, "sulfur": 1}, {"gunpowder": 2}, 3.0, "chemical_plant"),
    "cannon_round": Recipe("cannon_round", "기관포탄 조립", {"copper_plate": 1, "iron_plate": 1, "gunpowder": 1}, {"cannon_round": 4}, 2.0, "ammo_factory"),
    "mortar_shell": Recipe("mortar_shell", "박격포탄 조립", {"iron_plate": 3, "gunpowder": 3}, {"mortar_shell": 2}, 4.0, "ammo_factory"),
    "flamethrower_fuel": Recipe("flamethrower_fuel", "화염방사 연료", {"crude_oil": 2, "sulfur": 1}, {"flamethrower_fuel": 3}, 3.5, "refinery"),
}

@dataclass(frozen=True)
class Research:
    key: str
    name: str
    cost: dict
    prerequisites: tuple
    unlocks: tuple
    description: str

RESEARCH = {
    "ballistics": Research("ballistics", "탄도학", {"research_data": 20, "iron_plate": 15}, (), ("cannon_turret", "cannon_round"), "기본 기관포와 기관포탄 생산을 해금합니다."),
    "heavy_weapons": Research("heavy_weapons", "중화기 설계", {"research_data": 45, "iron_plate": 35, "copper_plate": 20}, ("ballistics",), ("heavy_machine_gun",), "중기관총과 고속 탄약 생산을 해금합니다."),
    "indirect_fire": Research("indirect_fire", "곡사 탄도 계산", {"research_data": 65, "iron_plate": 50, "gunpowder": 20}, ("ballistics",), ("mortar", "mortar_shell"), "박격포와 곡사 포격을 해금합니다."),
    "chemical_warfare": Research("chemical_warfare", "화학 추진제", {"research_data": 80, "copper_plate": 35, "gunpowder": 30}, ("ballistics",), ("chemical_plant", "flamethrower"), "화학 공정과 화염방사기를 해금합니다."),
    "industrial_mobilization": Research("industrial_mobilization", "산업 동원", {"research_data": 120, "iron_plate": 100, "copper_plate": 75}, ("heavy_weapons", "indirect_fire"), ("armored_factory", "field_fortifications"), "장갑차량 생산과 전선 요새화를 해금합니다."),
}

STARTING_UNLOCKS = frozenset({"miner", "conveyor", "smelter", "basic_turret", "research_lab"})
STARTING_RESOURCES = {
    "iron_ore": 0, "copper_ore": 0, "saltpeter": 0, "iron_plate": 0,
    "copper_plate": 0, "water": 0, "charcoal": 0, "sulfur": 0,
    "nitric_acid": 0, "gunpowder": 0, "cannon_round": 0,
    "mortar_shell": 0, "flamethrower_fuel": 0, "research_data": 0,
}

def can_research(key, completed):
    research = RESEARCH.get(key)
    return bool(research) and key not in completed and all(p in completed for p in research.prerequisites)

def affordable(key, inventory):
    research = RESEARCH[key]
    return all(inventory.get(item, 0) >= amount for item, amount in research.cost.items())
