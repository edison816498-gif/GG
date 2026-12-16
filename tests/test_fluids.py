from endless_front.world import World
from endless_front.simulation import Simulation
from endless_front.entities import Building

def test_water_pump_pipe_and_tank_form_a_fluid_network():
    sim=Simulation(World(41))
    pump=Building("water_pump",500,500)
    pipe_a=Building("pipe",548,500)
    pipe_b=Building("pipe",596,500)
    tank=Building("fluid_tank",644,500)
    pump.output_fluids["water"]=10
    sim.inventory["water"]=10
    sim.buildings=[pump,pipe_a,pipe_b,tank]
    for _ in range(10):sim._update_fluid_networks(.5)
    assert tank.input_fluids.get("water",0)>0

def test_water_flows_from_pipe_network_into_chemical_plant():
    sim=Simulation(World(41))
    pump=Building("water_pump",500,500)
    pipe=Building("pipe",548,500)
    plant=Building("chemical_plant",596,500)
    pump.output_fluids["water"]=10
    plant.input_items["saltpeter"]=10
    sim.buildings=[pump,pipe,plant]
    for _ in range(10):sim._update_fluid_networks(.5)
    assert plant.input_fluids.get("water",0)>0
    sim._update_logistics(3.0)
    assert plant.output_fluids.get("nitric_acid",0)>0

def test_fluid_pump_increases_network_transfer_rate():
    sim=Simulation(World(41))
    source=Building("water_pump",500,500)
    pipe=Building("pipe",548,500)
    booster=Building("fluid_pump",596,500)
    tank=Building("fluid_tank",644,500)
    source.output_fluids["water"]=100
    sim.buildings=[source,pipe,booster,tank]
    sim._update_fluid_networks(1.0)
    assert pipe.input_fluids.get("water",0)+tank.input_fluids.get("water",0)>8

def test_water_pump_extracts_only_groundwater():
    sim=Simulation(World(41))
    deposit=next(d for d in sim.world.deposits if d.kind=="water")
    pump=Building("water_pump",deposit.x,deposit.y)
    sim.buildings=[pump]
    sim._update_logistics(5.0)
    assert pump.output_fluids.get("water",0)>0
    assert sim.inventory["water"]>0
