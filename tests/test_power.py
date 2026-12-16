from endless_front.world import World
from endless_front.simulation import Simulation
from endless_front.entities import Building

def test_burner_generator_powers_connected_machines_and_consumes_coal():
    sim=Simulation(World(41))
    generator=Building("burner_generator",500,500)
    smelter=Building("smelter",590,500)
    isolated=Building("smelter",900,500)
    generator.input_items["coal_ore"]=2
    sim.buildings=[generator,smelter,isolated]
    sim._update_power_networks(1.0)
    assert generator.power_output>0
    assert smelter.powered
    assert not isolated.powered
    assert generator.input_items["coal_ore"]<2

def test_power_pole_bridges_a_distant_consumer():
    sim=Simulation(World(41))
    generator=Building("burner_generator",500,500)
    pole=Building("power_pole",650,500)
    smelter=Building("smelter",800,500)
    generator.input_items["coal_ore"]=2
    sim.buildings=[generator,pole,smelter]
    sim._update_power_networks(1.0)
    assert smelter.powered

def test_generator_without_fuel_cannot_power_factory():
    sim=Simulation(World(41))
    generator=Building("burner_generator",500,500)
    factory=Building("ammo_factory",550,500)
    sim.buildings=[generator,factory]
    sim._update_power_networks(1.0)
    assert generator.power_output==0
    assert not factory.powered

def test_legacy_factory_runs_until_power_grid_is_installed():
    sim=Simulation(World(41))
    sim._update_power_networks(1.0)
    assert all(b.powered for b in sim.buildings)

def test_solar_panel_generates_power_without_fuel():
    sim=Simulation(World(41))
    panel=Building("solar_panel",500,500)
    lab=Building("research_lab",560,500)
    sim.buildings=[panel,lab]
    sim._update_power_networks(1.0)
    assert 0<panel.power_output<16
    assert lab.powered

def test_idle_generator_does_not_burn_coal_without_consumers():
    sim=Simulation(World(41))
    generator=Building("burner_generator",500,500)
    generator.input_items["coal_ore"]=5
    sim.buildings=[generator]
    sim._update_power_networks(1.0)
    assert generator.input_items["coal_ore"]==5
