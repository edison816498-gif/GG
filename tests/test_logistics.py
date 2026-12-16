from endless_front.world import World
from endless_front.simulation import Simulation
from endless_front.entities import Conveyor, ConveyorItem

def test_starting_line_is_connected():
    sim=Simulation(World(seed=41))
    assert len(sim.conveyors)==2
    assert sim._miner_belt(sim.buildings[0])==0
    assert sim._belt_next(0)==1
    assert sim._belt_output_smelter(1) is sim.buildings[1]

def test_ore_moves_through_belts_to_smelter():
    sim=Simulation(World(seed=41))
    sim.buildings=[b for b in sim.buildings if b.kind!="miner"]
    sim.items.append(ConveyorItem(0,0.0))
    sim._update_logistics(.8)
    sim._update_logistics(.8)
    assert len(sim.items)==0
    assert sim.iron_plate>0

def test_disconnected_belt_stalls_item():
    sim=Simulation(World(seed=41))
    sim.conveyors=[Conveyor(900,900,0)]
    sim.items=[ConveyorItem(0,0.0)]
    sim._update_logistics(1.0)
    assert len(sim.items)==1
    assert sim.items[0].progress<48.0

def test_miner_without_belt_keeps_local_buffer():
    sim=Simulation(World(seed=41))
    sim.conveyors=[]
    sim._update_logistics(5.0)
    assert sim.ore==0
    assert sim.buildings[0].stored>0
