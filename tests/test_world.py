from endless_front.world import World
from endless_front.simulation import Simulation
from endless_front.entities import Building, ConveyorItem

def test_resource_clusters_exist_and_are_separated_by_type():
    world = World(seed=41)
    counts = {kind: sum(1 for d in world.deposits if d.kind == kind)
              for kind in ("iron", "copper", "saltpeter", "oil")}
    assert counts == {"iron": 110, "copper": 54, "saltpeter": 32, "oil": 24}
    assert len(world.deposits) == 220

def test_iron_stays_in_five_large_clusters():
    world = World(seed=41)
    centers = [(520,520),(2550,570),(650,1830),(2500,1840),(1600,420)]
    iron = [d for d in world.deposits if d.kind == "iron"]
    for cx,cy in centers:
        assert sum(1 for d in iron if (d.x-cx)**2+(d.y-cy)**2 < 230**2) >= 15

def test_miner_emits_resource_specific_belt_items():
    world = World(seed=41)
    sim = Simulation(world)
    sim.conveyors = []
    miner = sim.buildings[0]
    miner.x, miner.y = world.deposits[0].x, world.deposits[0].y
    sim.conveyors.append(__import__("endless_front.entities", fromlist=["Conveyor"]).Conveyor(miner.x+48, miner.y, 0))
    for _ in range(20):
        sim._update_logistics(0.1)
    assert all(item.kind == "iron_ore" for item in sim.items)

def test_refinery_converts_delivered_crude_into_multiple_fractions():
    world = World(seed=41)
    sim = Simulation(world)
    refinery = Building("refinery", 1000, 1000)
    refinery.input_items["crude_oil"] = 10
    sim.buildings.append(refinery)
    sim._update_logistics(1.0)
    assert refinery.input_items["crude_oil"] < 10
    assert sim.inventory["heavy_fuel"] > 0
    assert sim.inventory["diesel"] > 0
    assert sim.inventory["gasoline"] > 0
    assert sim.inventory["petroleum_gas"] > 0
