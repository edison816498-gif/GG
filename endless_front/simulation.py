import math
from .entities import Building, Conveyor, ConveyorItem, Enemy, Bullet
from .config import BASE_POS

BELT_LENGTH = 48.0
BELT_COST = 2

class Simulation:
    def __init__(self, world):
        self.world = world
        self.buildings = [Building("miner",520,520), Building("smelter",664,520),
                          Building("turret",BASE_POS[0]+95,BASE_POS[1])]
        self.conveyors = [Conveyor(568,520,0), Conveyor(616,520,0)]
        self.items = []
        self.enemies, self.bullets = [], []
        self.ore = 0.0
        self.iron_plate = 0.0
        self.base_hp = 1000.0
        self.elapsed = 0.0
        self.spawn_timer = 8.0
        self.kills = 0
        self.message = "채굴기 → 컨베이어 → 제련소 생산라인이 연결되어 있습니다."

    def place(self, kind, x, y, direction=0):
        if kind == "conveyor":
            # 벨트는 시작 라인과 같은 48px 간격의 숨은 배치 기준에 자동 정렬됩니다.
            x = 40 + round((x - 40) / BELT_LENGTH) * BELT_LENGTH
            y = 40 + round((y - 40) / BELT_LENGTH) * BELT_LENGTH
            if any(math.hypot(c.x-x,c.y-y) < BELT_LENGTH-4 for c in self.conveyors):
                self.message = "컨베이어가 너무 가깝습니다. 한 칸 간격으로 배치하세요."
                return False
            if any(math.hypot(b.x-x,b.y-y) < b.radius+10 for b in self.buildings):
                self.message = "건물과 겹치는 위치에는 컨베이어를 놓을 수 없습니다."
                return False
            if self.iron_plate < BELT_COST:
                self.message = f"컨베이어 설치에는 철판 {BELT_COST}개가 필요합니다."
                return False
            self.iron_plate -= BELT_COST
            self.conveyors.append(Conveyor(x,y,direction % 4))
            self.message = "컨베이어 설치 완료. R 키로 방향을 바꿀 수 있습니다."
            return True
        if any(math.hypot(b.x-x,b.y-y) < b.radius+30 for b in self.buildings):
            self.message = "다른 건물과 너무 가깝습니다."
            return False
        if kind == "miner" and self.nearest_deposit(x,y,65) is None:
            self.message = "철광석 매장지 위에 채굴기를 배치해야 합니다."
            return False
        costs = {"miner":0,"smelter":45,"turret":65}
        if kind not in costs: return False
        if self.iron_plate < costs[kind]:
            self.message = f"철판이 부족합니다. 필요량: {costs[kind]}"
            return False
        self.iron_plate -= costs[kind]
        self.buildings.append(Building(kind,x,y))
        self.message = {"miner":"채굴기 설치","smelter":"제련소 설치","turret":"포탑 설치"}[kind]
        return True

    def nearest_deposit(self,x,y,max_dist=999999):
        choices=[(math.hypot(d.x-x,d.y-y),d) for d in self.world.deposits if d.amount>0]
        if not choices: return None
        dist,dep=min(choices,key=lambda item:item[0])
        return dep if dist <= max_dist+dep.radius else None

    def _miner_belt(self,miner):
        choices=[(math.hypot(c.x-miner.x,c.y-miner.y),i) for i,c in enumerate(self.conveyors)]
        if not choices: return None
        dist,index=min(choices)
        return index if dist<=70 else None

    def _belt_next(self,index):
        belt=self.conveyors[index]
        dx,dy=belt.vector
        ex,ey=belt.x+dx*BELT_LENGTH,belt.y+dy*BELT_LENGTH
        for i,candidate in enumerate(self.conveyors):
            if i!=index and math.hypot(candidate.x-ex,candidate.y-ey)<=15: return i
        return None

    def _belt_output_smelter(self,index):
        belt=self.conveyors[index]
        dx,dy=belt.vector
        ex,ey=belt.x+dx*BELT_LENGTH,belt.y+dy*BELT_LENGTH
        for building in self.buildings:
            if building.kind=="smelter" and building.input_ore<40 and math.hypot(building.x-ex,building.y-ey)<=48:
                return building
        return None

    def _update_logistics(self,dt):
        for miner in (b for b in self.buildings if b.kind=="miner"):
            deposit=self.nearest_deposit(miner.x,miner.y,65)
            if deposit and deposit.amount>0:
                miner.progress += 1.2*dt
                while miner.progress>=1.0 and miner.stored<20:
                    miner.progress-=1.0
                    deposit.amount=max(0,deposit.amount-1)
                    miner.stored+=1
            miner.cooldown -= dt
            belt_index=self._miner_belt(miner)
            if belt_index is not None and miner.stored>=1 and miner.cooldown<=0:
                self.items.append(ConveyorItem(belt_index,0.0))
                miner.stored-=1
                miner.cooldown=1.0/1.2

        for item in self.items[:]:
            belt=self.conveyors[item.conveyor_index]
            item.progress += 72.0*dt
            if item.progress<BELT_LENGTH: continue
            next_index=self._belt_next(item.conveyor_index)
            if next_index is not None:
                item.conveyor_index=next_index
                item.progress=0.0
                continue
            smelter=self._belt_output_smelter(item.conveyor_index)
            if smelter is not None:
                smelter.input_ore+=1
                self.items.remove(item)
            else:
                item.progress=BELT_LENGTH-0.5

        for smelter in (b for b in self.buildings if b.kind=="smelter"):
            refined=min(smelter.input_ore,1.6*dt)
            smelter.input_ore-=refined
            self.iron_plate+=refined

    def update(self,dt):
        self.elapsed+=dt
        self._update_logistics(dt)
        self.spawn_timer-=dt
        if self.spawn_timer<=0:
            angle=(self.elapsed*0.73) % math.tau
            bx,by=BASE_POS
            self.enemies.append(Enemy(bx+math.cos(angle)*780,by+math.sin(angle)*620))
            self.spawn_timer=max(3.0,11.0-self.elapsed/150)
        for b in self.buildings:
            if b.kind!="turret": continue
            b.cooldown-=dt
            if b.cooldown<=0 and self.enemies:
                target=min(self.enemies,key=lambda e:math.hypot(e.x-b.x,e.y-b.y))
                if math.hypot(target.x-b.x,target.y-b.y)<390:
                    self.bullets.append(Bullet(b.x,b.y,target))
                    b.cooldown=0.55
        for bullet in self.bullets[:]:
            target=bullet.target
            if target not in self.enemies:
                self.bullets.remove(bullet); continue
            dx,dy=target.x-bullet.x,target.y-bullet.y
            distance=math.hypot(dx,dy)
            step=bullet.speed*dt
            if distance<=step+8:
                target.hp-=bullet.damage
                self.bullets.remove(bullet)
                if target.hp<=0 and target in self.enemies:
                    self.enemies.remove(target); self.kills+=1
            elif distance:
                bullet.x+=dx/distance*step
                bullet.y+=dy/distance*step
        bx,by=BASE_POS
        for enemy in self.enemies[:]:
            dx,dy=bx-enemy.x,by-enemy.y
            distance=math.hypot(dx,dy)
            if distance>58 and distance:
                enemy.x+=dx/distance*enemy.speed*dt
                enemy.y+=dy/distance*enemy.speed*dt
            elif distance<=58:
                enemy.attack_cd-=dt
                if enemy.attack_cd<=0:
                    self.base_hp-=12
                    enemy.attack_cd=1.0
        self.base_hp=max(0,self.base_hp)
