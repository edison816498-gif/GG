import math
from .entities import Building, Enemy, Bullet
from .config import BASE_POS

class Simulation:
    def __init__(self, world):
        self.world = world
        self.buildings = [Building("miner", 520, 520), Building("smelter", 620, 520),
                          Building("turret", BASE_POS[0]+95, BASE_POS[1])]
        self.enemies = []
        self.bullets = []
        self.ore = 0.0
        self.iron_plate = 0.0
        self.base_hp = 1000.0
        self.elapsed = 0.0
        self.spawn_timer = 8.0
        self.kills = 0
        self.message = "철광석 군집에 채굴기를 배치하고 생산망을 확장하세요."

    def place(self, kind, x, y):
        if any(math.hypot(b.x-x, b.y-y) < b.radius+30 for b in self.buildings):
            self.message = "다른 건물과 너무 가깝습니다."
            return False
        if kind == "miner":
            deposit = self.nearest_deposit(x, y, 65)
            if deposit is None:
                self.message = "철광석 매장지 위에 채굴기를 배치해야 합니다."
                return False
        costs = {"miner": 0, "smelter": 45, "turret": 65}
        if self.iron_plate < costs[kind]:
            self.message = f"철판이 부족합니다. 필요량: {costs[kind]}"
            return False
        self.iron_plate -= costs[kind]
        self.buildings.append(Building(kind, x, y))
        self.message = {"miner":"채굴기 설치","smelter":"제련소 설치","turret":"포탑 설치"}[kind]
        return True

    def nearest_deposit(self, x, y, max_dist=999999):
        choices = [(math.hypot(d.x-x, d.y-y), d) for d in self.world.deposits if d.amount > 0]
        if not choices:
            return None
        dist, dep = min(choices, key=lambda item:item[0])
        return dep if dist <= max_dist + dep.radius else None

    def update(self, dt):
        self.elapsed += dt
        miners = [b for b in self.buildings if b.kind == "miner"]
        smelters = [b for b in self.buildings if b.kind == "smelter"]
        for m in miners:
            dep = self.nearest_deposit(m.x, m.y, 65)
            if dep and dep.amount > 0:
                mined = min(dep.amount, 5.5*dt)
                dep.amount -= mined
                self.ore += mined
        # 초기 프로토타입에서는 인접한 제련소가 광석을 자동으로 받아 철판으로 가공.
        for s in smelters:
            if self.ore > 0:
                refined = min(self.ore, 3.0*dt)
                self.ore -= refined
                self.iron_plate += refined

        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            angle = (self.elapsed * 0.73) % (math.tau)
            bx, by = BASE_POS
            self.enemies.append(Enemy(bx + math.cos(angle)*780, by + math.sin(angle)*620))
            self.spawn_timer = max(3.0, 11.0 - self.elapsed/150)

        for b in self.buildings:
            if b.kind != "turret":
                continue
            b.cooldown -= dt
            if b.cooldown <=0 and self.enemies:
                target = min(self.enemies, key=lambda e: math.hypot(e.x-b.x,e.y-b.y))
                if math.hypot(target.x-b.x,target.y-b.y) < 390:
                    self.bullets.append(Bullet(b.x,b.y,target))
                    b.cooldown = 0.55

        for bullet in self.bullets[::]:
            t = bullet.target
            if t not in self.enemies:
                self.bullets.remove(bullet); continue
            dx,dy=t.x-bullet.x,t.y-bullet.y
            dist=math.hypot(dx,dy)
            step=bullet.speed*dt
            if dist <= step+8:
                t.hp -= bullet.damage
                self.bullets.remove(bullet)
                if t.hp <= 0 and t in self.enemies:
                    self.enemies.remove(t); self.kills += 1
            elif dist:
                bullet.x += dx/dist*step; bullet.y += dy/dist*step

        bx,by=BASE_POS
        for e in self.enemies[:]:
            dx,dy=bx-e.x,by-e.y
            dist=math.hypot(dx,dy)
            if dist > 58 and dist:
                e.x += dx/dist*e.speed*dt
                e.y += dy/dist*e.speed*dt
            elif dist <= 58:
                e.attack_cd -= dt
                if e.attack_cd <= 0:
                    self.base_hp -= 12
                    e.attack_cd = 1.0
        self.base_hp=max(0,self.base_hp)
