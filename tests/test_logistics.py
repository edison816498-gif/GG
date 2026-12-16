from endless_front.world import World
from endless_front.simulation import Simulation
from endless_front.entities import Building, Conveyor, ConveyorItem, Enemy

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

def test_smelted_materials_move_to_ammo_factory_and_rounds_to_cannon():
    sim=Simulation(World(seed=41))
    smelter=Building("smelter",664,520)
    factory=Building("ammo_factory",808,520)
    cannon=Building("cannon_turret",952,520)
    factory.input_items["gunpowder"]=12
    sim.buildings=[smelter,factory,cannon]
    sim.conveyors=[
        Conveyor(712,520,0),Conveyor(760,520,0),
        Conveyor(856,520,0),Conveyor(904,520,0),
    ]
    smelter.output_items.update(iron_plate=12,copper_plate=12)
    sim.inventory["iron_plate"]=12
    sim.inventory["copper_plate"]=12
    for _ in range(400):
        sim._update_logistics(.1)
    assert factory.input_items.get("iron_plate",0)<12
    assert factory.input_items.get("copper_plate",0)<12
    assert cannon.input_items.get("cannon_round",0)>0

def test_cannon_turret_only_fires_with_locally_delivered_ammo():
    sim=Simulation(World(seed=41))
    cannon=Building("cannon_turret",900,900)
    sim.buildings=[cannon]
    enemy=Enemy(920,900,hp=1000)
    sim.enemies=[enemy]
    sim.inventory["cannon_round"]=10
    sim.update(.1)
    assert enemy.hp==1000
    cannon.input_items["cannon_round"]=1
    sim.update(.1)
    assert enemy.hp<1000
    assert cannon.input_items["cannon_round"]==0

def test_chemical_gunpowder_moves_by_belt_into_ammo_factory():
    sim=Simulation(World(seed=41))
    plant=Building("chemical_plant",664,520)
    factory=Building("ammo_factory",808,520)
    factory.input_items.update(iron_plate=10,copper_plate=10)
    plant.output_items["gunpowder"]=12
    sim.buildings=[plant,factory]
    sim.conveyors=[Conveyor(712,520,0),Conveyor(760,520,0)]
    for _ in range(600):
        sim._update_logistics(.1)
    assert factory.input_items.get("gunpowder",0)<12
    assert sim.inventory["cannon_round"]>0

def test_full_smelter_output_buffer_stops_recipe_without_deleting_ore():
    sim=Simulation(World(seed=41))
    smelter=Building("smelter",900,900)
    smelter.input_items["iron_ore"]=10
    smelter.output_items["iron_plate"]=60
    sim.buildings=[smelter]
    sim._update_logistics(2.0)
    assert smelter.input_items["iron_ore"]==10
    assert smelter.output_items["iron_plate"]==60

def test_storage_chest_feeds_items_back_onto_a_conveyor():
    sim=Simulation(World(seed=41))
    chest=Building("storage_chest",664,520)
    smelter=Building("smelter",808,520)
    chest.input_items["iron_ore"]=3
    sim.buildings=[chest,smelter]
    sim.conveyors=[Conveyor(712,520,0),Conveyor(760,520,0)]
    for _ in range(4):sim._update_logistics(.8)
    assert chest.input_items.get("iron_ore",0)<3
    assert smelter.output_items.get("iron_plate",0)>0

def test_storage_chest_accepts_belt_deliveries():
    sim=Simulation(World(seed=41))
    chest=Building("storage_chest",808,520)
    sim.buildings=[chest]
    sim.conveyors=[Conveyor(712,520,0),Conveyor(760,520,0)]
    from endless_front.entities import ConveyorItem
    sim.items=[ConveyorItem(0,0,"copper_plate")]
    for _ in range(3):sim._update_logistics(.8)
    assert chest.input_items.get("copper_plate",0)==1

def test_splitter_alternates_items_between_two_output_belts():
    sim=Simulation(World(seed=41))
    from endless_front.entities import ConveyorItem
    sim.conveyors=[
        Conveyor(712,520,0),
        Conveyor(760,520,0,"splitter"),
        Conveyor(808,520,0),
        Conveyor(808,568,0),
    ]
    sim.items=[ConveyorItem(1,48,"iron_ore"),ConveyorItem(1,48,"copper_ore")]
    sim._update_logistics(.01)
    assert {item.conveyor_index for item in sim.items}=={2,3}

def test_underground_belt_pair_connects_across_intervening_space():
    sim=Simulation(World(seed=41))
    sim.inventory["iron_plate"]=30;sim.iron_plate=30
    assert sim.place("underground_belt",760,520,0)
    assert sim.conveyors[-1].kind=="underground_in"
    assert sim.place("underground_belt",952,520,0)
    assert sim.conveyors[-1].kind=="underground_out"
    assert sim.conveyors[-2].kind=="underground_in"
    assert sim.conveyors[-2].pair_index==len(sim.conveyors)-1
    assert sim._belt_next(len(sim.conveyors)-2)==len(sim.conveyors)-1

def test_item_teleports_from_underground_entrance_to_exit():
    sim=Simulation(World(seed=41))
    from endless_front.entities import ConveyorItem
    sim.conveyors=[
        Conveyor(712,520,0),
        Conveyor(760,520,0,"underground_in",0,2),
        Conveyor(952,520,0,"underground_out",0,1),
        Conveyor(1000,520,0),
    ]
    sim.items=[ConveyorItem(0,0,"iron_ore")]
    sim._update_logistics(.8)
    assert sim.items[0].conveyor_index==1
    sim._update_logistics(.8)
    assert sim.items[0].conveyor_index==2
    sim._update_logistics(.8)
    assert sim.items[0].conveyor_index==3

def test_inserter_transfers_belt_items_into_adjacent_machine():
    sim=Simulation(World(seed=41))
    inserter=Building("inserter",760,520,direction=0)
    smelter=Building("smelter",808,520)
    sim.buildings=[inserter,smelter]
    sim.conveyors=[Conveyor(712,520,0)]
    from endless_front.entities import ConveyorItem
    sim.items=[ConveyorItem(0,0,"iron_ore")]
    sim._update_logistics(.8)
    assert smelter.output_items.get("iron_plate",0)>0

def test_misoriented_inserter_blocks_machine_delivery():
    sim=Simulation(World(seed=41))
    inserter=Building("inserter",760,520,direction=2)
    smelter=Building("smelter",808,520)
    sim.buildings=[inserter,smelter]
    sim.conveyors=[Conveyor(712,520,0)]
    from endless_front.entities import ConveyorItem
    sim.items=[ConveyorItem(0,0,"iron_ore")]
    sim._update_logistics(.8)
    assert sim.items and sim.items[0].progress<48
    assert smelter.input_items.get("iron_ore",0)==0

def test_inserter_placement_requires_aligned_belt_and_machine():
    sim=Simulation(World(seed=41))
    sim.inventory["iron_plate"]=20;sim.iron_plate=20
    sim.conveyors=[Conveyor(712,520,0)]
    sim.buildings=[Building("smelter",808,520)]
    assert sim.preview_place("inserter",760,520,0)[2]
    assert not sim.preview_place("inserter",760,520,1)[2]

def test_advanced_belt_tools_are_available_from_start():
    sim=Simulation(World(seed=41))
    assert {"conveyor","splitter","underground_belt","inserter","storage_chest"}.issubset(sim.unlocked)
