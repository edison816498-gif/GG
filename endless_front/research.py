"""Production recipes and weapon research progression for ENDLESS FRONT."""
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
    # Basic metals
    "iron_plate": Recipe("iron_plate", "철판 제련", {"iron_ore": 2}, {"iron_plate": 1}, 1.25, "smelter"),
    "copper_plate": Recipe("copper_plate", "구리 제련", {"copper_ore": 2}, {"copper_plate": 1}, 1.25, "smelter"),
    # Chemical and propellant chain
    "nitric_acid": Recipe("nitric_acid", "질산 제조", {"saltpeter": 2, "water": 1}, {"nitric_acid": 1}, 3.0, "chemical_plant"),
    "gunpowder": Recipe("gunpowder", "화약 제조", {"nitric_acid": 1, "charcoal": 1, "sulfur": 1}, {"gunpowder": 2}, 3.0, "chemical_plant"),
    # Crude oil is fractionated into multiple strategic products.
    "oil_refining": Recipe("oil_refining", "원유 정제", {"crude_oil": 5}, {"heavy_fuel": 2, "diesel": 2, "gasoline": 1, "petroleum_gas": 1}, 5.0, "refinery"),
    "flamethrower_fuel": Recipe("flamethrower_fuel", "화염방사 연료 배합", {"heavy_fuel": 2}, {"flamethrower_fuel": 3}, 2.0, "refinery"),
    "vehicle_fuel": Recipe("vehicle_fuel", "차량용 연료 배합", {"diesel": 2}, {"vehicle_fuel": 2}, 2.0, "refinery"),
    "generator_fuel": Recipe("generator_fuel", "발전용 연료 배합", {"heavy_fuel": 1}, {"generator_fuel": 2}, 1.5, "refinery"),
    "polymer": Recipe("polymer", "석유화학 소재", {"petroleum_gas": 2}, {"polymer": 1}, 3.0, "chemical_plant"),
    # Ammunition
    "cannon_round": Recipe("cannon_round", "기관포탄 조립", {"copper_plate": 1, "iron_plate": 1, "gunpowder": 1}, {"cannon_round": 4}, 2.0, "ammo_factory"),
    "mortar_shell": Recipe("mortar_shell", "박격포탄 조립", {"iron_plate": 3, "gunpowder": 3}, {"mortar_shell": 2}, 4.0, "ammo_factory"),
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
    "ballistics": Research("ballistics", "탄도학", {"research_data": 20, "iron_plate": 15}, (), ("cannon_turret", "cannon_round", "ammo_factory", "chemical_plant"), "기본 기관포와 기관포탄 생산을 해금합니다."),
    "heavy_weapons": Research("heavy_weapons", "중화기 설계", {"research_data": 45, "iron_plate": 35, "copper_plate": 20}, ("ballistics",), ("heavy_machine_gun", "heavy_mg_round"), "중기관총과 고속 탄약 생산을 해금합니다."),
    "indirect_fire": Research("indirect_fire", "곡사 탄도 계산", {"research_data": 65, "iron_plate": 50, "gunpowder": 20}, ("ballistics",), ("mortar", "mortar_shell"), "박격포와 곡사 포격을 해금합니다."),
    "chemical_warfare": Research("chemical_warfare", "화학 추진제", {"research_data": 80, "copper_plate": 35, "gunpowder": 30}, ("ballistics",), ("flamethrower",), "화학 공장과 화염방사기를 해금합니다."),
    "oil_processing": Research("oil_processing", "석유 정제 기술", {"research_data": 35, "iron_plate": 25}, ("ballistics",), ("oil_well", "refinery", "oil_refining"), "유정과 정유소, 연료 분별 생산을 해금합니다."),
    "motorization": Research("motorization", "기계화 군수", {"research_data": 70, "iron_plate": 55, "copper_plate": 25}, ("oil_processing",), ("vehicle_fuel", "armored_factory"), "차량용 연료와 장갑차량 생산을 해금합니다."),
    "industrial_mobilization": Research("industrial_mobilization", "산업 동원", {"research_data": 120, "iron_plate": 100, "copper_plate": 75}, ("heavy_weapons", "indirect_fire", "motorization"), ("field_fortifications",), "대규모 전선 요새화와 군수 확장을 해금합니다."),
    "solar_power": Research("solar_power", "태양광 발전", {"research_data": 70, "iron_plate": 50, "copper_plate": 35}, ("oil_processing",), ("solar_panel",), "연료 없이 전력을 생산하는 태양광 패널을 해금합니다."),
}

STARTING_UNLOCKS = frozenset({"miner", "conveyor", "smelter", "basic_turret", "research_lab"})
STARTING_RESOURCES = {
    "iron_ore": 0, "copper_ore": 0, "saltpeter": 0, "crude_oil": 0,
    "water": 0, "charcoal": 0, "sulfur": 0, "iron_plate": 0, "copper_plate": 0,
    "nitric_acid": 0, "gunpowder": 0, "heavy_fuel": 0, "diesel": 0,
    "gasoline": 0, "petroleum_gas": 0, "flamethrower_fuel": 0,
    "vehicle_fuel": 0, "generator_fuel": 0, "polymer": 0,
    "cannon_round": 0, "mortar_shell": 0, "research_data": 0,
}

def can_research(key, completed):
    research = RESEARCH.get(key)
    return bool(research) and key not in completed and all(p in completed for p in research.prerequisites)

def affordable(key, inventory):
    research = RESEARCH[key]
    return all(inventory.get(item, 0) >= amount for item, amount in research.cost.items())
