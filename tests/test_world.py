from endless_front.world import World
from endless_front.simulation import Simulation
from endless_front.entities import Building,Conveyor,Enemy
from endless_front.research import RESEARCH

def test_six_resource_types_and_counts():
    w=World(41);counts={k:sum(d.kind==k for d in w.deposits) for k in ("iron","copper","saltpeter","oil","coal","sulfur")}
    assert counts=={"iron":110,"copper":54,"saltpeter":32,"oil":24,"coal":28,"sulfur":24}

def test_original_iron_clusters_preserved():
    w=World(41);centers=[(520,520),(2550,570),(650,1830),(2500,1840),(1600,420)]
    iron=[d for d in w.deposits if d.kind=="iron"]
    for x,y in centers:assert sum((d.x-x)**2+(d.y-y)**2<230**2 for d in iron)>=15

def test_saltpeter_miner_output_is_recipe_compatible():
    w=World(41);s=Simulation(w);d=next(d for d in w.deposits if d.kind=="saltpeter");m=s.buildings[0];m.x,m.y=d.x,d.y;s.conveyors=[Conveyor(m.x+48,m.y,0)]
    for _ in range(20):s._update_logistics(.1)
    assert all(i.kind=="saltpeter" for i in s.items)

def test_refinery_outputs_multiple_fractions():
    s=Simulation(World(41));b=Building("refinery",1000,1000);b.input_fluids["crude_oil"]=10;s.buildings.append(b);s._update_logistics(1)
    assert all(b.output_fluids[k]>0 for k in ("heavy_fuel","diesel","gasoline","petroleum_gas"))

def test_chemical_plant_produces_local_intermediates_and_propellant():
    s=Simulation(World(41))
    feed=Building("chemical_plant",1000,1000)
    powder=Building("chemical_plant",1200,1000)
    feed.input_items.update(saltpeter=20,coal_ore=20,sulfur_ore=20)
    feed.input_fluids["water"]=20
    s.buildings.extend([feed,powder])
    for _ in range(60):s._update_logistics(.5)
    assert feed.output_fluids.get("nitric_acid",0)>0
    assert feed.output_items.get("charcoal",0)>0
    assert feed.output_items.get("sulfur",0)>0
    powder.input_fluids["nitric_acid"]=2
    powder.input_items.update(charcoal=2,sulfur=2)
    for _ in range(12):s._update_logistics(.5)
    assert powder.output_items.get("gunpowder",0)>0
    assert s.inventory["gunpowder"]>0

def test_ballistics_unlocks_factory_and_cannon():
    s=Simulation(World(41));s.inventory.update(research_data=20,iron_plate=15);s.iron_plate=15
    assert s.research("ballistics")
    assert {"cannon_turret","ammo_factory"}.issubset(s.unlocked)

def test_cannon_consumes_one_round_per_shot():
    s=Simulation(World(41));t=Building("cannon_turret",100,100);s.buildings.append(t);e=Enemy(200,100);s.enemies.append(e)
    s.update(.01);assert not s.bullets
    t.input_items["cannon_round"]=1;t.cooldown=0;s.update(.01)
    assert t.input_items["cannon_round"]==0 and len(s.bullets)==1

def test_research_lab_converts_metal_to_research_data():
    s=Simulation(World(41));lab=Building("research_lab",1000,1000);s.buildings.append(lab)
    lab.input_items.update(iron_plate=5,copper_plate=5);s._update_logistics(4)
    assert s.inventory["research_data"]==1
    assert lab.input_items["iron_plate"]==4 and lab.input_items["copper_plate"]==4

def test_ballistics_unlocks_chemical_chain_without_circular_dependency():
    s=Simulation(World(41));s.inventory.update(research_data=20,iron_plate=15);s.iron_plate=15
    assert s.research("ballistics")
    assert "chemical_plant" in s.unlocked
    assert "chemical_plant" not in RESEARCH["chemical_warfare"].unlocks

def test_heavy_machine_gun_consumes_ammo_at_high_rate():
    s=Simulation(World(41));t=Building("heavy_machine_gun",100,100);s.buildings.append(t)
    s.enemies.append(Enemy(200,100));t.input_items["heavy_mg_round"]=2
    s.update(.01)
    assert t.input_items["heavy_mg_round"]==1
    assert s.bullets and s.bullets[0].damage==9

def test_mortar_uses_shell_and_has_splash_damage():
    s=Simulation(World(41));t=Building("mortar",100,100);s.buildings.append(t)
    target=Enemy(200,100);near=Enemy(220,110);s.enemies.extend([target,near])
    t.input_items["mortar_shell"]=1;s.update(.01)
    assert t.input_items["mortar_shell"]==0
    shot=s.bullets[0]
    assert shot.splash>0 and shot.damage==120
    shot.x,shot.y=target.x,target.y;s.update(.001)
    assert near.hp<65

def test_research_spending_updates_building_iron_balance():
    s=Simulation(World(41));s.inventory.update(research_data=20,iron_plate=15);s.iron_plate=15
    assert s.research("ballistics")
    assert s.inventory["iron_plate"]==0
    assert s.iron_plate==0

def test_no_enemy_raid_before_pollution_threshold():
    s=Simulation(World(41));s.update(120)
    assert s.pollution<s.pollution_threshold and not s.enemies and s.spawn_timer is None

def test_industrial_pollution_triggers_first_raid_after_threshold():
    s=Simulation(World(41));s.pollution=s.pollution_threshold-.1;s.spawn_timer=None
    s.update(2.1)
    assert s.pollution>=s.pollution_threshold and s.spawn_timer is not None and not s.enemies
    s.update(8.1)
    assert len(s.enemies)==1

def test_idle_time_without_industry_does_not_create_pollution():
    s=Simulation(World(41));s.buildings=[];s.update(600)
    assert s.pollution==0

def test_first_pollution_raid_is_a_single_enemy():
    s=Simulation(World(41));s.pollution=s.pollution_threshold;s.spawn_timer=0
    s.update(.01)
    assert len(s.enemies)==1
    assert s.raid_remaining==0

def test_raid_size_scales_with_pollution():
    s=Simulation(World(41));s.pollution=s.pollution_threshold+50;s.spawn_timer=0
    s.update(.01)
    assert len(s.enemies)==1 and s.raid_remaining==2
    s.update(.86)
    assert len(s.enemies)==2 and s.raid_remaining==1
    s.update(.86)
    assert len(s.enemies)==3 and s.raid_remaining==0


def test_stalled_full_miner_does_not_generate_pollution():
    s=Simulation(World(41));m=s.buildings[0];m.stored=20
    s.conveyors=[]
    assert s._pollution_rate()==0

def test_ammo_factory_pollution_requires_an_unlocked_working_recipe():
    s=Simulation(World(41));s.buildings=[];factory=Building("ammo_factory",1000,1000);s.buildings.append(factory)
    factory.input_items.update(gunpowder=5,copper_plate=5,iron_plate=0)
    assert s._pollution_rate()==0
    s.unlocked.add("heavy_mg_round")
    factory.input_items["iron_plate"]=5
    assert s._pollution_rate()>0

def test_chemical_plant_pollutes_while_processing_intermediates():
    s=Simulation(World(41));plant=Building("chemical_plant",1000,1000);s.buildings.append(plant)
    plant.input_fluids["nitric_acid"]=2
    plant.input_items.update(charcoal=2,sulfur=2)
    assert s._pollution_rate()>0


def test_pollution_cloud_accumulates_at_active_industry():
    s=Simulation(World(41));m=s.buildings[0]
    s.update(10)
    assert getattr(m,"pollution_mass",0)>0
    assert s.pollution_concentration_at(m.x,m.y)>s.pollution_concentration_at(m.x+500,m.y)

def test_pollution_cloud_decays_when_industry_stops():
    s=Simulation(World(41));m=s.buildings[0]
    s.update(10)
    before=getattr(m,"pollution_mass",0)
    m.stored=20
    s._update_pollution_clouds(10)
    assert m.pollution_mass<before

def test_pollution_concentration_is_local_and_continuous():
    s=Simulation(World(41));m=s.buildings[0];m.pollution_mass=10
    near=s.pollution_concentration_at(m.x+30,m.y)
    far=s.pollution_concentration_at(m.x+200,m.y)
    assert near>far>0


def test_raid_targets_polluting_industry_instead_of_base():
    s=Simulation(World(41))
    factory=Building("chemical_plant",900,900);factory.pollution_mass=35
    s.buildings.append(factory)
    assert s._select_raid_target() is factory

def test_enemy_attacks_polluting_building_then_returns_to_base():
    s=Simulation(World(41));factory=Building("chemical_plant",900,900);factory.pollution_mass=35;factory.hp=12
    s.buildings=[factory]
    e=Enemy(factory.x,factory.y,target_building=factory,strategic_target=factory);s.enemies.append(e)
    s.update(.01)
    assert factory not in s.buildings
    assert e.target_building is None
    hp=s.base_hp
    s.update(.01)
    assert s.base_hp==hp

def test_raids_without_pollution_hotspot_still_target_base():
    s=Simulation(World(41))
    assert s._select_raid_target() is None


def test_every_raid_wave_enemy_receives_industry_target():
    s=Simulation(World(41));factory=Building("chemical_plant",900,900);factory.pollution_mass=35;s.buildings=[factory]
    s.pollution=s.pollution_threshold+50;s.spawn_timer=0
    s.update(.01)
    assert s.enemies[0].strategic_target is factory
    s.update(.86)
    assert len(s.enemies)==2
    assert all(e.strategic_target is factory for e in s.enemies)

def test_raider_destroys_nearby_turret_then_resumes_factory_attack():
    s=Simulation(World(41));factory=Building("chemical_plant",900,900);factory.pollution_mass=35
    turret=Building("turret",920,900);turret.hp=12
    s.buildings=[factory,turret]
    e=Enemy(920,900,target_building=turret,strategic_target=factory);s.enemies=[e]
    s.update(.01)
    assert turret not in s.buildings
    assert factory in s.buildings
    assert e.strategic_target is factory
    s.update(.01)
    assert e.target_building is factory

def test_raider_ignores_distant_defenses_and_keeps_industry_target():
    s=Simulation(World(41));factory=Building("chemical_plant",900,900);factory.pollution_mass=35
    turret=Building("turret",1400,900);s.buildings=[factory,turret]
    e=Enemy(900,900,strategic_target=factory);s.enemies=[e]
    s.update(.01)
    assert e.target_building is factory


def test_raid_enemy_composition_escalates_with_pollution():
    s=Simulation(World(41))
    s.pollution=60
    assert s._raid_enemy_kind(0)=="infantry"
    s.pollution=120
    assert s._raid_enemy_kind(0)=="infantry"
    assert s._raid_enemy_kind(1)=="heavy"
    s.pollution=180
    assert s._raid_enemy_kind(2)=="raider"

def test_heavy_raider_has_high_health_and_prioritizes_defenses():
    s=Simulation(World(41));factory=Building("chemical_plant",900,900);factory.pollution_mass=35
    turret=Building("turret",1050,900);s.buildings=[factory,turret]
    e=Enemy(900,900,kind="heavy",strategic_target=factory,detection_range=270)
    assert s._nearest_defensive_threat(e) is turret
    assert e.hp==65  # defaults remain backward compatible for manually created enemies
    s.pollution=120
    s._spawn_raid_enemy(0,1)
    heavy=s.enemies[-1]
    assert heavy.kind=="heavy" and heavy.hp==190 and heavy.speed==22

def test_fast_raider_bypasses_turrets_and_targets_industry():
    s=Simulation(World(41));factory=Building("chemical_plant",900,900);factory.pollution_mass=35
    turret=Building("turret",920,900);s.buildings=[factory,turret]
    e=Enemy(900,900,kind="raider",speed=78,detection_range=55,strategic_target=factory)
    s.enemies=[e]
    assert s._nearest_defensive_threat(e) is None
    s.update(.01)
    assert e.target_building is factory
