from endless_front.research import RECIPES, RESEARCH, can_research, affordable

def test_cannon_ammunition_has_three_supply_chains():
    recipe = RECIPES["cannon_round"]
    assert recipe.inputs == {"copper_plate": 1, "iron_plate": 1, "gunpowder": 1}
    assert RECIPES["gunpowder"].inputs["nitric_acid"] == 1
    assert RECIPES["nitric_acid"].inputs["saltpeter"] == 2

def test_oil_refining_produces_multiple_fractions():
    recipe = RECIPES["oil_refining"]
    assert recipe.inputs == {"crude_oil": 5}
    assert {"heavy_fuel", "diesel", "gasoline", "petroleum_gas"} == set(recipe.outputs)
    assert RECIPES["flamethrower_fuel"].inputs == {"heavy_fuel": 2}
    assert RECIPES["vehicle_fuel"].inputs == {"diesel": 2}

def test_weapon_research_requires_ballistics():
    assert can_research("ballistics", set())
    assert not can_research("heavy_weapons", set())
    assert can_research("heavy_weapons", {"ballistics"})

def test_research_costs_are_resource_gated():
    inventory = {"research_data": 20, "iron_plate": 15}
    assert affordable("ballistics", inventory)
    assert not affordable("heavy_weapons", inventory)

def test_research_tree_has_expected_unlocks():
    assert "mortar" in RESEARCH["indirect_fire"].unlocks
    assert "heavy_machine_gun" in RESEARCH["heavy_weapons"].unlocks
    assert "flamethrower" in RESEARCH["chemical_warfare"].unlocks
    assert "refinery" in RESEARCH["oil_processing"].unlocks
