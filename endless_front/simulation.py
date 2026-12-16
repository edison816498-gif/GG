import math
from .entities import Building, Conveyor, ConveyorItem, Enemy, Bullet
from .config import BASE_POS
from .research import RESEARCH, can_research, affordable
BELT_LENGTH=48.0
BELT_COST=2
MINED_ITEMS={"iron":"iron_ore","copper":"copper_ore","saltpeter":"saltpeter","oil":"crude_oil","coal":"coal_ore","sulfur":"sulfur_ore","water":"water"}

class Simulation:
    def __init__(self,world):
        self.world=world
        self.buildings=[Building("miner",520,520),Building("smelter",664,520),Building("turret",BASE_POS[0]+95,BASE_POS[1])]
        self.conveyors=[Conveyor(568,520,0),Conveyor(616,520,0)]
        self.items=[];self.enemies=[];self.bullets=[]
        self.inventory={k:0.0 for k in ("iron_plate","copper_plate","crude_oil","heavy_fuel","diesel","gasoline","petroleum_gas","saltpeter","nitric_acid","coal_ore","charcoal","sulfur_ore","sulfur","gunpowder","cannon_round","research_data","heavy_mg_round","mortar_shell","water")}
        self.ore=0.0;self.iron_plate=0.0;self.base_hp=1000.0;self.elapsed=0.0;self.pollution=0.0;self.pollution_threshold=60.0;self.spawn_timer=None;self.pollution_cloud_decay=0.008;self.raid_remaining=0;self.raid_spawn_timer=0.0;self.current_raid_size=1;self.kills=0
        self.completed_research=set();self.unlocked={"miner","conveyor","splitter","underground_belt","smelter","turret","research_lab","power_pole","burner_generator","pipe","fluid_tank","fluid_pump","water_pump","storage_chest","inserter"}
        self.message="채굴기 → 컨베이어 → 제련소 생산라인이 연결되어 있습니다."

    def _spend_stock(self,item,amount):
        """Spend warehouse stock and remove the same quantity from producer output buffers."""
        remaining=float(amount)
        self.inventory[item]=max(0.0,self.inventory.get(item,0.0)-remaining)
        for building in self.buildings:
            available=building.output_items.get(item,0.0)
            used=min(available,remaining)
            if used:
                building.output_items[item]=available-used
                remaining-=used
            if remaining<=1e-9:break
        if item=="iron_plate":self.iron_plate=self.inventory[item]

    def research(self,key):
        if not can_research(key,self.completed_research):self.message="선행 연구가 필요하거나 이미 완료한 연구입니다.";return False
        if not affordable(key,self.inventory):self.message="연구 자원이 부족합니다.";return False
        for item,n in RESEARCH[key].cost.items():self._spend_stock(item,n)
        self.iron_plate=self.inventory["iron_plate"]
        self.completed_research.add(key);self.unlocked.update(RESEARCH[key].unlocks);self.message="연구 완료: "+RESEARCH[key].name;return True

    def preview_place(self,kind,x,y,direction=0):
        """Return snapped placement coordinates, validity and a user-facing reason."""
        if kind in ("conveyor","splitter","underground_belt","pipe"):
            x=40+round((x-40)/BELT_LENGTH)*BELT_LENGTH
            y=40+round((y-40)/BELT_LENGTH)*BELT_LENGTH
            if kind in ("conveyor","splitter","underground_belt"):
                if any(math.hypot(c.x-x,c.y-y)<BELT_LENGTH-4 for c in self.conveyors):
                    return x,y,False,"컨베이어가 너무 가깝습니다."
                if any(math.hypot(b.x-x,b.y-y)<b.radius+10 for b in self.buildings):
                    return x,y,False,"건물과 겹칩니다."
                cost=BELT_COST if kind=="conveyor" else (12 if kind=="splitter" else 10)
            else:
                if any(b.kind=="pipe" and math.hypot(b.x-x,b.y-y)<BELT_LENGTH-4 for b in self.buildings):
                    return x,y,False,"파이프가 너무 가깝습니다."
                cost=1
            if self.iron_plate<cost:
                return x,y,False,f"철판 부족: {cost}개 필요"
            return x,y,True,f"설치 가능 · 철판 {cost}개"
        if kind=="inserter":
            x=40+round((x-40)/BELT_LENGTH)*BELT_LENGTH
            y=40+round((y-40)/BELT_LENGTH)*BELT_LENGTH
            dx,dy=((1,0),(0,1),(-1,0),(0,-1))[direction%4]
            belt_x,belt_y=x-dx*BELT_LENGTH,y-dy*BELT_LENGTH
            target_x,target_y=x+dx*BELT_LENGTH,y+dy*BELT_LENGTH
            if not any(c.direction%4==direction%4 and math.hypot(c.x-belt_x,c.y-belt_y)<=16 for c in self.conveyors):
                return x,y,False,"투입기 뒤쪽에 컨베이어가 필요합니다."
            if not any(math.hypot(b.x-target_x,b.y-target_y)<=b.radius+12 for b in self.buildings if b.kind not in ("inserter","pipe","power_pole")):
                return x,y,False,"투입기 앞쪽에 생산시설이 필요합니다."
            if self.iron_plate<12:return x,y,False,"철판 부족: 12개 필요"
            return x,y,True,"설치 가능 · 철판 12개"
        if kind not in self.unlocked:
            return x,y,False,"연구 잠금 상태입니다."
        if any(math.hypot(b.x-x,b.y-y)<b.radius+30 for b in self.buildings):
            return x,y,False,"다른 건물과 너무 가깝습니다."
        if kind=="miner" and self.nearest_deposit(x,y,65,exclude="water") is None:
            return x,y,False,"광물 매장지 위에 배치해야 합니다."
        if kind=="water_pump" and self.nearest_deposit(x,y,65,kind="water") is None:
            return x,y,False,"지하수 매장지 위에 배치해야 합니다."
        costs={"miner":0,"smelter":45,"turret":65,"refinery":80,"chemical_plant":90,"ammo_factory":110,"cannon_turret":130,"research_lab":25,"heavy_machine_gun":115,"mortar":125,"power_pole":8,"burner_generator":40,"solar_panel":65,"pipe":1,"fluid_tank":20,"fluid_pump":12,"water_pump":30,"storage_chest":20,"inserter":12}
        if kind not in costs:
            return x,y,False,"알 수 없는 건물입니다."
        if self.iron_plate<costs[kind]:
            return x,y,False,f"철판 부족: {costs[kind]}개 필요"
        return x,y,True,"설치 가능" if costs[kind]==0 else f"설치 가능 · 철판 {costs[kind]}개"

    def place(self,kind,x,y,direction=0):
        x,y,valid,reason=self.preview_place(kind,x,y,direction)
        if not valid:
            self.message=reason
            return False
        if kind=="underground_belt":
            direction=direction%4;dx,dy=((1,0),(0,1),(-1,0),(0,-1))[direction]
            entrance=None
            for i,c in enumerate(self.conveyors):
                if c.kind!="underground_in" or c.pair_index is not None or c.direction%4!=direction:continue
                along=(x-c.x)*dx+(y-c.y)*dy
                across=abs((x-c.x)*dy-(y-c.y)*dx)
                if BELT_LENGTH<=along<=BELT_LENGTH*5 and across<12:
                    entrance=i;break
            self._spend_stock("iron_plate",10)
            new_index=len(self.conveyors)
            endpoint=Conveyor(x,y,direction,"underground_out" if entrance is not None else "underground_in")
            if entrance is not None:
                endpoint.pair_index=entrance
                self.conveyors[entrance].pair_index=new_index
                self.message="지하 벨트 출구 연결 완료"
            else:self.message="지하 벨트 입구 설치 · 같은 방향으로 출구를 배치하세요"
            self.conveyors.append(endpoint)
            return True
        if kind in ("conveyor","splitter"):
            cost=BELT_COST if kind=="conveyor" else 12
            self._spend_stock("iron_plate",cost)
            self.conveyors.append(Conveyor(x,y,direction%4,kind))
            self.message="분배기 설치 완료" if kind=="splitter" else "컨베이어 설치 완료"
            return True
        if kind=="pipe":
            self._spend_stock("iron_plate",1)
            self.buildings.append(Building("pipe",x,y))
            self.message="파이프 설치 완료"
            return True
        costs={"miner":0,"smelter":45,"turret":65,"refinery":80,"chemical_plant":90,"ammo_factory":110,"cannon_turret":130,"research_lab":25,"heavy_machine_gun":115,"mortar":125,"power_pole":8,"burner_generator":40,"solar_panel":65,"pipe":1,"fluid_tank":20,"fluid_pump":12,"water_pump":30,"storage_chest":20,"inserter":12}
        self._spend_stock("iron_plate",costs[kind])
        self.buildings.append(Building(kind,x,y,direction=direction%4))
        self.message=kind+" 설치 완료"
        return True
    def preview_demolish(self,x,y):
        """Find the nearest removable structure under the cursor."""
        choices=[]
        for b in self.buildings:
            d=math.hypot(b.x-x,b.y-y)
            if d<=b.radius+14: choices.append((d,b.x,b.y,b))
        for i,c in enumerate(self.conveyors):
            d=math.hypot(c.x-x,c.y-y)
            if d<=BELT_LENGTH*.42+12: choices.append((d,c.x,c.y,("conveyor",i,c)))
        if not choices:return x,y,False,"철거할 건물을 가리키세요.",None
        _,tx,ty,target=min(choices,key=lambda q:q[0])
        return tx,ty,True,"철거 가능 · 클릭하여 철거",target

    def demolish(self,x,y):
        px,py,valid,reason,target=self.preview_demolish(x,y)
        if not valid:
            self.message=reason
            return False
        if isinstance(target,tuple):
            index=target[1]
            removed=self.conveyors[index]
            if removed.pair_index is not None and removed.pair_index<len(self.conveyors):
                partner=self.conveyors[removed.pair_index]
                partner.pair_index=None
                if partner.kind=="underground_out":partner.kind="conveyor"
            self.conveyors.pop(index)
            self.items=[item for item in self.items if item.conveyor_index!=index]
            for item in self.items:
                if item.conveyor_index>index:item.conveyor_index-=1
            for belt in self.conveyors:
                if belt.pair_index is not None and belt.pair_index>index:belt.pair_index-=1
            refund=6 if target[2].kind=="splitter" else (5 if target[2].kind in ("underground_in","underground_out") else 1)
            label="분배기" if target[2].kind=="splitter" else ("지하 벨트" if target[2].kind.startswith("underground") else "컨베이어")
            self.message=f"{label} 철거 완료 · 철판 {refund}개 반환"
        else:
            self.buildings.remove(target)
            costs={"miner":0,"smelter":45,"turret":65,"refinery":80,"chemical_plant":90,"ammo_factory":110,"cannon_turret":130,"research_lab":25,"heavy_machine_gun":115,"mortar":125,"power_pole":8,"burner_generator":40,"solar_panel":65,"pipe":1,"fluid_tank":20,"fluid_pump":12,"water_pump":30,"storage_chest":20,"inserter":12}
            refund=costs.get(target.kind,0)*0.5
            self.message=f"{target.kind} 철거 완료 · 철판 {refund:g}개 반환"
        if refund:
            self.inventory["iron_plate"]+=refund
            self.iron_plate=self.inventory["iron_plate"]
        return True

    def nearest_deposit(self,x,y,max_dist=999999,kind=None,exclude=None):
        choices=[(math.hypot(d.x-x,d.y-y),d) for d in self.world.deposits if d.amount>0 and (kind is None or d.kind==kind) and (exclude is None or d.kind!=exclude)]
        if not choices:return None
        dist,dep=min(choices,key=lambda q:q[0]);return dep if dist<=max_dist+dep.radius else None
    def _miner_belt(self,m):
        choices=[(math.hypot(c.x-m.x,c.y-m.y),i) for i,c in enumerate(self.conveyors)]
        if not choices:return None
        dist,i=min(choices);return i if dist<=70 else None
    def _belt_next(self,i):
        b=self.conveyors[i];dx,dy=b.vector;ex=b.x+dx*BELT_LENGTH;ey=b.y+dy*BELT_LENGTH
        if b.kind=="underground_in":
            return b.pair_index if b.pair_index is not None and b.pair_index<len(self.conveyors) else None
        if b.kind=="splitter":
            px,py=-dy,dx
            candidates=[j for j,c in enumerate(self.conveyors) if j!=i and min(math.hypot(c.x-ex-px*BELT_LENGTH,c.y-ey-py*BELT_LENGTH),math.hypot(c.x-ex+px*BELT_LENGTH,c.y-ey+py*BELT_LENGTH),math.hypot(c.x-ex,c.y-ey))<=15]
            if not candidates:return None
            chosen=candidates[b.output_cursor%len(candidates)]
            b.output_cursor+=1
            return chosen
        return next((j for j,c in enumerate(self.conveyors) if j!=i and math.hypot(c.x-ex,c.y-ey)<=15),None)
    def _belt_output_smelter(self,i):
        b=self.conveyors[i];dx,dy=b.vector;ex=b.x+dx*BELT_LENGTH;ey=b.y+dy*BELT_LENGTH
        return next((v for v in self.buildings if v.kind=="smelter" and math.hypot(v.x-ex,v.y-ey)<=48),None)
    def _belt_receiver(self,i,kind):
        b=self.conveyors[i];dx,dy=b.vector;ex=b.x+dx*BELT_LENGTH;ey=b.y+dy*BELT_LENGTH
        accepts={
            "smelter":{"iron_ore","copper_ore"},
            "refinery":{"crude_oil"},
            "chemical_plant":{"saltpeter","coal_ore","sulfur_ore","charcoal","sulfur"},
            "ammo_factory":{"iron_plate","copper_plate","gunpowder"},
            "research_lab":{"iron_plate","copper_plate"},
            "cannon_turret":{"cannon_round"},
            "heavy_machine_gun":{"heavy_mg_round"},
            "mortar":{"mortar_shell"},
            "burner_generator":{"coal_ore"},
            "storage_chest":{"iron_ore","copper_ore","saltpeter","crude_oil","coal_ore","sulfur_ore","iron_plate","copper_plate","charcoal","sulfur","gunpowder","cannon_round","heavy_mg_round","mortar_shell","research_data"},
        }
        return next((v for v in self.buildings if kind in accepts.get(v.kind,set()) and v.input_items.get(kind,0)<60 and math.hypot(v.x-ex,v.y-ey)<=48),None)

    def _inserter_at_end(self,i):
        belt=self.conveyors[i];dx,dy=belt.vector
        ex,ey=belt.x+dx*BELT_LENGTH,belt.y+dy*BELT_LENGTH
        return next((b for b in self.buildings if b.kind=="inserter" and math.hypot(b.x-ex,b.y-ey)<=16),None)

    def _belt_source(self,i):
        """Return a producer touching the belt's entry end and its transportable outputs."""
        belt=self.conveyors[i];dx,dy=belt.vector
        sx,sy=belt.x-dx*BELT_LENGTH,belt.y-dy*BELT_LENGTH
        outputs={
            "smelter":("iron_plate","copper_plate"),
            "chemical_plant":("charcoal","sulfur","gunpowder"),
            "refinery":(),
            "ammo_factory":("cannon_round","heavy_mg_round","mortar_shell"),
            "research_lab":("research_data",),
        }
        for building in self.buildings:
            if math.hypot(building.x-sx,building.y-sy)<=building.radius+16:
                if building.kind=="storage_chest":
                    for item,amount in building.input_items.items():
                        if amount>=1:return building,item
                for item in outputs.get(building.kind,()):
                    if building.output_items.get(item,0)>=1:
                        return building,item
        return None,None
    def _belt_output(self,i):
        for k in ("iron_ore","copper_ore","crude_oil"):
            v=self._belt_receiver(i,k)
            if v:return v
        return None

    def _update_power_networks(self,dt):
        generators=[b for b in self.buildings if b.kind in ("burner_generator","solar_panel")]
        if not generators:
            for b in self.buildings:b.powered=True
            return
        for b in generators:
            if b.kind=="burner_generator":
                b.power_output=min(60.0,b.input_items.get("coal_ore",0)/dt*300.0) if dt>0 else 0.0
            elif b.kind=="solar_panel":
                b.power_output=16.0
        count=len(self.buildings);adj=[[] for _ in range(count)]
        for i,a in enumerate(self.buildings):
            for j in range(i+1,count):
                b=self.buildings[j]
                pole=a.kind=="power_pole" or b.kind=="power_pole"
                limit=170.0 if pole else 105.0
                if math.hypot(a.x-b.x,a.y-b.y)<=limit:
                    adj[i].append(j);adj[j].append(i)
        seen=set()
        priority={"miner":0,"smelter":1,"refinery":2,"chemical_plant":2,"ammo_factory":3,"turret":4,"cannon_turret":4,"heavy_machine_gun":4,"mortar":4,"research_lab":5}
        for root in range(count):
            if root in seen:continue
            stack=[root];seen.add(root);component=[]
            while stack:
                i=stack.pop();component.append(self.buildings[i])
                for j in adj[i]:
                    if j not in seen:seen.add(j);stack.append(j)
            supply=sum(max(0,b.power_output) for b in component)
            consumers=sorted((b for b in component if b.power_demand>0),key=lambda b:priority.get(b.kind,9))
            for b in consumers:
                if supply+1e-9>=b.power_demand:
                    b.powered=True;supply-=b.power_demand
                else:b.powered=False
            for b in component:
                if b.power_demand==0:b.powered=True
            used_power=sum(b.power_demand for b in consumers if b.powered)
            total_generation=sum(max(0,g.power_output) for g in component if g.kind in ("burner_generator","solar_panel"))
            burner_generation=sum(max(0,g.power_output) for g in component if g.kind=="burner_generator")
            if burner_generation>0:
                coal_needed=(used_power/300.0*dt*(burner_generation/total_generation)) if used_power>0 and total_generation>0 else 0.0
                burners=[g for g in component if g.kind=="burner_generator"]
                available=sum(g.input_items.get("coal_ore",0) for g in burners)
                remaining=min(coal_needed,available)
                for g in burners:
                    share=(g.input_items.get("coal_ore",0)/available) if available>0 else 0
                    g.input_items["coal_ore"]-=remaining*share
            for g in component:
                if g.kind in ("burner_generator","solar_panel"):
                    g.power_output=(used_power*g.power_output/total_generation) if total_generation>0 else 0.0

    def _update_fluid_networks(self,dt):
        fluid_kinds={"pipe","fluid_tank","fluid_pump","water_pump","refinery","chemical_plant"}
        nodes=[b for b in self.buildings if b.kind in fluid_kinds]
        if not nodes:return
        adjacency=[[] for _ in nodes]
        for i,a in enumerate(nodes):
            for j in range(i+1,len(nodes)):
                b=nodes[j]
                infrastructure=a.kind in ("pipe","fluid_tank","fluid_pump") or b.kind in ("pipe","fluid_tank","fluid_pump")
                limit=72.0 if infrastructure else 92.0
                if math.hypot(a.x-b.x,a.y-b.y)<=limit:
                    adjacency[i].append(j);adjacency[j].append(i)
        seen=set()
        accepts={"refinery":{"crude_oil"},"chemical_plant":{"water","nitric_acid"}}
        for root in range(len(nodes)):
            if root in seen:continue
            stack=[root];seen.add(root);component=[]
            while stack:
                i=stack.pop();component.append(nodes[i])
                for j in adjacency[i]:
                    if j not in seen:seen.add(j);stack.append(j)
            fluids=set()
            for b in component:
                fluids.update(b.output_fluids)
                if b.kind=="fluid_tank":fluids.update(b.input_fluids)
            for fluid in fluids:
                flow=(24.0 if any(b.kind=="fluid_pump" and b.powered for b in component) else 8.0)*dt
                sources=[]
                for b in component:
                    if b.output_fluids.get(fluid,0)>0:
                        sources.append((b,"output_fluids"))
                    elif b.kind=="fluid_tank" and b.input_fluids.get(fluid,0)>0:
                        sources.append((b,"input_fluids"))
                for source,source_attr in sources:
                    source_store=getattr(source,source_attr)
                    for sink in component:
                        if sink is source:continue
                        is_storage=sink.kind=="fluid_tank"
                        if not is_storage and fluid not in accepts.get(sink.kind,set()):continue
                        capacity=500.0 if sink.kind=="fluid_tank" else 100.0
                        current=sink.input_fluids.get(fluid,0)
                        amount=min(source_store.get(fluid,0),flow,max(0.0,capacity-current))
                        if amount<=0:continue
                        source_store[fluid]-=amount
                        sink.input_fluids[fluid]=current+amount
                        if source_attr=="output_fluids":
                            self.inventory[fluid]=max(0.0,self.inventory.get(fluid,0)-amount)
                        flow-=amount
                        if flow<=1e-9:break
                    if flow<=1e-9:break
                if flow<=1e-9:continue

    def _update_logistics(self,dt):
        for m in (b for b in self.buildings if b.kind in ("miner","water_pump") and b.powered):
            is_water=m.kind=="water_pump"
            d=self.nearest_deposit(m.x,m.y,65,kind="water" if is_water else None,exclude=None if is_water else "water")
            if d and d.amount>0:
                m.progress+=(.8 if is_water else 1.2)*dt
                while m.progress>=1 and d.amount>0 and (m.output_fluids.get("water",0)<100 if is_water else m.stored<20):
                    m.progress-=1;d.amount=max(0,d.amount-1)
                    if is_water:
                        m.output_fluids["water"]=m.output_fluids.get("water",0)+1
                        self.inventory["water"]=self.inventory.get("water",0)+1
                    else:
                        m.stored+=1;m.output_kind=MINED_ITEMS[d.kind]
            if not is_water:
                m.cooldown-=dt;i=self._miner_belt(m)
                if i is not None and m.stored>=1 and m.cooldown<=0:
                    self.items.append(ConveyorItem(i,0,getattr(m,"output_kind","iron_ore")));m.stored-=1;m.cooldown=1/1.2
        # Producer buildings feed items onto belts from the belt's entry side.
        for i,belt in enumerate(self.conveyors):
            if any(item.conveyor_index==i for item in self.items):
                continue
            producer,item_kind=self._belt_source(i)
            if producer is not None:
                if producer.kind=="storage_chest":
                    producer.input_items[item_kind]-=1
                else:
                    producer.output_items[item_kind]-=1
                    self.inventory[item_kind]=max(0,self.inventory.get(item_kind,0)-1)
                self.items.append(ConveyorItem(i,0.0,item_kind))
        for item in self.items[:]:
            belt=self.conveyors[item.conveyor_index];item.progress+=72*dt
            if item.progress<BELT_LENGTH:continue
            nxt=self._belt_next(item.conveyor_index)
            if nxt is not None:item.conveyor_index=nxt;item.progress=0;continue
            inserter=self._inserter_at_end(item.conveyor_index)
            receiver=self._belt_receiver(item.conveyor_index,item.kind)
            if inserter is not None and (not inserter.powered or inserter.direction%4!=self.conveyors[item.conveyor_index].direction%4):
                receiver=None
            if receiver:
                if receiver.kind=="refinery" and item.kind=="crude_oil":
                    receiver.input_fluids["crude_oil"]=receiver.input_fluids.get("crude_oil",0)+1
                else:
                    receiver.input_items[item.kind]=receiver.input_items.get(item.kind,0)+1
                self.items.remove(item)
            else:item.progress=BELT_LENGTH-.5
        for b in self.buildings:
            # Recipes consume machine-local buffers and produce machine-local outputs.
            if not b.powered:continue
            output_before=dict(b.output_items)
            fluid_before=dict(b.output_fluids)
            if b.kind=="smelter":
                for ore,plate in (("iron_ore","iron_plate"),("copper_ore","copper_plate")):
                    n=min(b.input_items.get(ore,0),1.6*dt,max(0.0,60-b.output_items.get(plate,0)))
                    if n>0:
                        b.input_items[ore]-=n
                        b.output_items[plate]=b.output_items.get(plate,0)+n
            elif b.kind=="refinery":
                n=min(b.input_fluids.get("crude_oil",0),dt,min((100-b.output_fluids.get(k,0))/r for k,r in (("heavy_fuel",.4),("diesel",.4),("gasoline",.2),("petroleum_gas",.2))))
                if n>0:
                    b.input_fluids["crude_oil"]-=n
                    for k,r in (("heavy_fuel",.4),("diesel",.4),("gasoline",.2),("petroleum_gas",.2)):
                        b.output_fluids[k]=b.output_fluids.get(k,0)+n*r
            elif b.kind=="chemical_plant":
                amount=min(dt/3,b.input_items.get("saltpeter",0)/2,b.input_fluids.get("water",0),max(0.0,100-b.output_fluids.get("nitric_acid",0)))
                if amount>0:
                    b.input_items["saltpeter"]-=2*amount;b.input_fluids["water"]-=amount
                    b.output_fluids["nitric_acid"]=b.output_fluids.get("nitric_acid",0)+amount
                for raw,product in (("coal_ore","charcoal"),("sulfur_ore","sulfur")):
                    amount=min(dt,b.input_items.get(raw,0),max(0.0,(60-b.output_items.get(product,0))/.8))
                    if amount>0:
                        b.input_items[raw]-=amount
                        b.output_items[product]=b.output_items.get(product,0)+amount*.8
                amount=min(dt/3,b.input_fluids.get("nitric_acid",0),b.input_items.get("charcoal",0),b.input_items.get("sulfur",0),max(0.0,(60-b.output_items.get("gunpowder",0))/2))
                if amount>0:
                    b.input_fluids["nitric_acid"]-=amount
                    b.input_items["charcoal"]-=amount;b.input_items["sulfur"]-=amount
                    b.output_items["gunpowder"]=b.output_items.get("gunpowder",0)+2*amount
            elif b.kind=="research_lab":
                n=min(b.input_items.get("iron_plate",0),b.input_items.get("copper_plate",0),dt/4,max(0.0,60-b.output_items.get("research_data",0)))
                if n>0:
                    b.input_items["iron_plate"]-=n
                    b.input_items["copper_plate"]-=n
                    b.output_items["research_data"]=b.output_items.get("research_data",0)+n
            elif b.kind=="ammo_factory":
                recipes=[("cannon_round",{"copper_plate":1,"iron_plate":1,"gunpowder":1},4,2)]
                if "heavy_mg_round" in self.unlocked:
                    recipes.append(("heavy_mg_round",{"copper_plate":1,"gunpowder":1},8,2))
                if "mortar_shell" in self.unlocked:
                    recipes.append(("mortar_shell",{"iron_plate":3,"gunpowder":3},2,4))
                for product,inputs,yield_count,cycle in recipes:
                    amount=min(dt/cycle,max(0.0,(60-b.output_items.get(product,0))/yield_count))
                    for item,qty in inputs.items():
                        amount=min(amount,b.input_items.get(item,0)/qty)
                    if amount<=0:continue
                    for item,qty in inputs.items():b.input_items[item]-=amount*qty
                    b.output_items[product]=b.output_items.get(product,0)+amount*yield_count
            for item,amount in b.output_items.items():
                produced=amount-output_before.get(item,0)
                if produced>0:self.inventory[item]=self.inventory.get(item,0)+produced
            for item,amount in b.output_fluids.items():
                produced=amount-fluid_before.get(item,0)
                if produced>0:self.inventory[item]=self.inventory.get(item,0)+produced
        self.iron_plate=self.inventory["iron_plate"]

    def bottleneck_report(self):
        alerts=[]
        if any(item.progress>=BELT_LENGTH-1 for item in self.items):
            alerts.append("컨베이어 출구 정체")
        for b in self.buildings:
            if b.kind=="miner" and b.stored>=19 and self._miner_belt(b) is None:
                alerts.append("채굴기 적재 초과")
            elif b.kind=="smelter" and max(b.input_items.get("iron_ore",0),b.input_items.get("copper_ore",0))>=40:
                alerts.append("제련소 투입 적체")
            elif b.kind=="refinery" and b.input_fluids.get("crude_oil",0)>=40:
                alerts.append("정유소 원유 적체")
            elif b.kind=="chemical_plant" and (max(b.input_items.values(),default=0)>=40 or max(b.input_fluids.values(),default=0)>=40):
                alerts.append("화학공장 원료 적체")
            elif b.kind=="research_lab" and min(b.input_items.get("iron_plate",0),b.input_items.get("copper_plate",0))<1:
                alerts.append("연구실 금속 원료 부족")
            elif b.kind=="ammo_factory" and min(b.input_items.get("iron_plate",0),b.input_items.get("copper_plate",0),b.input_items.get("gunpowder",0))<1:
                alerts.append("탄약공장 컨베이어 원료 부족")
            elif b.kind=="cannon_turret" and b.input_items.get("cannon_round",0)<1:
                alerts.append("기관포탄 공급 대기")
            elif b.kind=="heavy_machine_gun" and b.input_items.get("heavy_mg_round",0)<1:
                alerts.append("중기관총 탄약 공급 대기")
            elif b.kind=="mortar" and b.input_items.get("mortar_shell",0)<1:
                alerts.append("박격포탄 공급 대기")
        return list(dict.fromkeys(alerts))[:3]

    def _building_pollution_rate(self,b):
        if not b.powered:return 0.0
        rates={"miner":0.08,"water_pump":0.01,"smelter":0.16,"refinery":0.20,"chemical_plant":0.24,"ammo_factory":0.18,"research_lab":0.04,"burner_generator":0.12}
        if b.kind=="water_pump":
            return rates["water_pump"] if b.output_fluids.get("water",0)>0 else 0.0
        if b.kind=="burner_generator":
            return rates["burner_generator"] if b.power_output>0 else 0.0
        if b.kind=="miner":
            deposit=self.nearest_deposit(b.x,b.y,65)
            return rates["miner"] if deposit is not None and b.stored<20 and deposit.amount>0 else 0.0
        if b.kind=="smelter":
            return rates["smelter"] if any(b.input_items.get(k,0)>0 for k in ("iron_ore","copper_ore")) else 0.0
        if b.kind=="refinery":
            return rates["refinery"] if b.input_fluids.get("crude_oil",0)>0 else 0.0
        if b.kind=="chemical_plant":
            raw=any(b.input_items.get(k,0)>0 for k in ("saltpeter","coal_ore","sulfur_ore"))
            intermediates=min(b.input_fluids.get("nitric_acid",0),b.input_items.get("charcoal",0),b.input_items.get("sulfur",0))>0
            return rates["chemical_plant"] if raw or intermediates else 0.0
        if b.kind=="ammo_factory":
            cannon=min(b.input_items.get("gunpowder",0),b.input_items.get("iron_plate",0),b.input_items.get("copper_plate",0))>0
            heavy="heavy_mg_round" in self.unlocked and min(b.input_items.get("gunpowder",0),b.input_items.get("copper_plate",0))>0
            mortar="mortar_shell" in self.unlocked and min(b.input_items.get("gunpowder",0),b.input_items.get("iron_plate",0))>=3
            return rates["ammo_factory"] if cannon or heavy or mortar else 0.0
        if b.kind=="research_lab":
            return rates["research_lab"] if min(b.input_items.get("iron_plate",0),b.input_items.get("copper_plate",0))>0 else 0.0
        return 0.0

    def _pollution_rate(self):
        return sum(self._building_pollution_rate(b) for b in self.buildings)

    def _update_pollution_clouds(self,dt):
        for b in self.buildings:
            emission=self._building_pollution_rate(b)
            mass=getattr(b,"pollution_mass",0.0)
            b.pollution_mass=max(0.0,mass+emission*dt-self.pollution_cloud_decay*dt)
        # The global alarm uses total pollution; this field models its local concentration.
    def pollution_concentration_at(self,x,y):
        concentration=0.0
        for b in self.buildings:
            mass=getattr(b,"pollution_mass",0.0)
            if mass<=0:continue
            radius=min(280.0,32.0+math.sqrt(mass)*18.0)
            distance=math.hypot(x-b.x,y-b.y)
            if distance<radius*3:
                concentration+=mass*math.exp(-distance/radius)
        return concentration

    def _select_raid_target(self):
        candidates=[b for b in self.buildings if getattr(b,"pollution_mass",0.0)>=8.0 and b.kind not in ("turret","cannon_turret","heavy_machine_gun","mortar")]
        if not candidates:return None
        bx,by=BASE_POS
        return max(candidates,key=lambda b:getattr(b,"pollution_mass",0.0)/(1.0+math.hypot(b.x-bx,b.y-by)/1200.0))

    def _raid_enemy_kind(self,wave_index):
        # Enemy composition escalates with accumulated industrial pollution.
        if self.pollution>=160.0 and wave_index%3==2:return "raider"
        if self.pollution>=100.0 and wave_index%3==1:return "heavy"
        return "infantry"

    def _spawn_raid_enemy(self,angle,wave_index):
        bx,by=BASE_POS
        kind=self._raid_enemy_kind(wave_index)
        target=self._select_raid_target()
        stats={
            "infantry":(65.0,34.0,12.0,1.0,190.0),
            "heavy":(190.0,22.0,24.0,1.35,270.0),
            "raider":(82.0,78.0,8.0,.65,55.0),
        }
        hp,speed,damage,interval,detection=stats[kind]
        self.enemies.append(Enemy(bx+math.cos(angle)*780,by+math.sin(angle)*620,
            hp=hp,speed=speed,target_building=target,strategic_target=target,
            kind=kind,attack_damage=damage,attack_interval=interval,detection_range=detection))

    def _nearest_defensive_threat(self,e):
        if e.kind=="raider":return None
        defenses=[b for b in self.buildings if b.kind in ("turret","cannon_turret","heavy_machine_gun","mortar")]
        nearby=[(math.hypot(b.x-e.x,b.y-e.y),b) for b in defenses]
        nearby=[pair for pair in nearby if pair[0]<=e.detection_range]
        return min(nearby,key=lambda pair:pair[0])[1] if nearby else None

    def update(self,dt):
        self.elapsed+=dt
        self._update_power_networks(dt)
        self._update_logistics(dt)
        self._update_fluid_networks(dt)
        self.pollution+=self._pollution_rate()*dt
        self._update_pollution_clouds(dt)
        if self.pollution>=self.pollution_threshold:
            if self.raid_remaining>0:
                self.raid_spawn_timer-=dt
                if self.raid_spawn_timer<=0:
                    wave_index=max(0,self.current_raid_size-self.raid_remaining)
                    a=(self.elapsed*.73+wave_index*.52)%math.tau;bx,by=BASE_POS
                    self._spawn_raid_enemy(a,wave_index)
                    self.raid_remaining-=1
                    if self.raid_remaining>0:self.raid_spawn_timer=.85
                    else:self.spawn_timer=max(4.0,18.0-(self.pollution-self.pollution_threshold)/18.0)
            else:
                if self.spawn_timer is None:self.spawn_timer=8.0
                self.spawn_timer-=dt
                if self.spawn_timer<=0:
                    self.current_raid_size=min(8,1+int((self.pollution-self.pollution_threshold)//25))
                    a=(self.elapsed*.73)%math.tau;bx,by=BASE_POS
                    self._spawn_raid_enemy(a,0)
                    self.raid_remaining=self.current_raid_size-1
                    if self.raid_remaining>0:self.raid_spawn_timer=.85
                    else:self.spawn_timer=max(4.0,18.0-(self.pollution-self.pollution_threshold)/18.0)
        else:
            self.spawn_timer=None
            self.raid_remaining=0
        for b in self.buildings:
            if b.kind not in ("turret","cannon_turret","heavy_machine_gun","mortar") or not b.powered:continue
            b.cooldown-=dt
            if b.cooldown<=0 and self.enemies:
                e=min(self.enemies,key=lambda q:math.hypot(q.x-b.x,q.y-b.y));dist=math.hypot(e.x-b.x,e.y-b.y);reach=620 if b.kind=="mortar" else (520 if b.kind=="cannon_turret" else 390)
                if dist<reach:
                    if b.kind=="cannon_turret":
                        if b.input_items.get("cannon_round",0)<1:continue
                        b.input_items["cannon_round"]-=1;self.bullets.append(Bullet(b.x,b.y,e,360,90));b.cooldown=1.35
                    elif b.kind=="heavy_machine_gun":
                        if b.input_items.get("heavy_mg_round",0)<1:continue
                        b.input_items["heavy_mg_round"]-=1;self.bullets.append(Bullet(b.x,b.y,e,560,9));b.cooldown=.16
                    elif b.kind=="mortar":
                        if b.input_items.get("mortar_shell",0)<1:continue
                        b.input_items["mortar_shell"]-=1;self.bullets.append(Bullet(b.x,b.y,e,230,120,92));b.cooldown=2.8
                    else:self.bullets.append(Bullet(b.x,b.y,e));b.cooldown=.55
        for p in self.bullets[:]:
            e=p.target
            if e not in self.enemies:self.bullets.remove(p);continue
            dx,dy=e.x-p.x,e.y-p.y;dist=math.hypot(dx,dy);step=p.speed*dt
            if dist<=step+8:
                e.hp-=p.damage
                if p.splash:
                    for other in self.enemies:
                        if other is not e and math.hypot(other.x-e.x,other.y-e.y)<=p.splash:other.hp-=p.damage*.65
                self.bullets.remove(p)
                for target in self.enemies[:]:
                    if target.hp<=0:self.enemies.remove(target);self.kills+=1;self.inventory["research_data"]+=2
            elif dist:p.x+=dx/dist*step;p.y+=dy/dist*step
        bx,by=BASE_POS
        for e in self.enemies[:]:
            if e.strategic_target not in self.buildings:e.strategic_target=None
            defense=self._nearest_defensive_threat(e)
            target=defense if defense is not None else e.strategic_target
            e.target_building=target
            if target is not None:
                dx,dy=target.x-e.x,target.y-e.y;dist=math.hypot(dx,dy);reach=target.radius+16
                if dist>reach and dist:
                    e.x+=dx/dist*e.speed*dt;e.y+=dy/dist*e.speed*dt
                else:
                    e.attack_cd-=dt
                    if e.attack_cd<=0:
                        target.hp-=e.attack_damage;e.attack_cd=e.attack_interval
                        if target.hp<=0:
                            self.buildings.remove(target)
                            if target is e.strategic_target:e.strategic_target=None
                            e.target_building=None
            else:
                dx,dy=bx-e.x,by-e.y;dist=math.hypot(dx,dy)
                if dist>58 and dist:e.x+=dx/dist*e.speed*dt;e.y+=dy/dist*e.speed*dt
                elif dist<=58:
                    e.attack_cd-=dt
                    if e.attack_cd<=0:self.base_hp-=e.attack_damage;e.attack_cd=e.attack_interval
        self.base_hp=max(0,self.base_hp)
