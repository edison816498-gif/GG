import math,pygame
from .config import BASE_POS
from .simulation import BELT_LENGTH
from .research import RESEARCH
class Renderer:
    def __init__(self,screen):
        self.screen=screen;self.font=pygame.font.SysFont("malgungothic",18);self.small=pygame.font.SysFont("malgungothic",13)
    def draw(self,world,sim,camera,zoom,selected,belt_direction=0,research_panel=False):
        s=self.screen;s.fill((48,58,48));ox,oy=camera
        for x,y,k in world.decor:
            sx,sy=(x-ox)*zoom,(y-oy)*zoom
            if -12<sx<s.get_width()+12 and -12<sy<s.get_height()+12:
                if k=="grass":pygame.draw.circle(s,(57,73,53),(int(sx),int(sy)),max(1,int(2*zoom)))
                elif k=="rock":pygame.draw.ellipse(s,(82,84,75),(sx-5*zoom,sy-3*zoom,10*zoom,6*zoom))
                else:pygame.draw.circle(s,(48,65,47),(int(sx),int(sy)),max(2,int(5*zoom)),1)
        # Soft, continuous pollution plumes around working industrial buildings.
        plume=pygame.Surface(s.get_size(),pygame.SRCALPHA)
        for b in sim.buildings:
            mass=getattr(b,"pollution_mass",0.0)
            if mass<0.4:continue
            x,y=(b.x-ox)*zoom,(b.y-oy)*zoom
            radius=min(280.0,32.0+math.sqrt(mass)*18.0)*zoom
            if x+radius<0 or y+radius<0 or x-radius>s.get_width() or y-radius>s.get_height():continue
            alpha=min(34,int(5+mass*.32))
            pygame.draw.circle(plume,(118,132,104,alpha),(int(x),int(y)),max(1,int(radius)))
            pygame.draw.circle(plume,(137,145,112,max(2,alpha//2)),(int(x),int(y)),max(1,int(radius*.58)))
        s.blit(plume,(0,0))
        dc={"iron":(120,132,133),"copper":(176,105,65),"saltpeter":(198,190,143),"oil":(54,57,62),"coal":(35,37,39),"sulfur":(202,184,76)}
        for d in world.deposits:
            if d.amount<=0:continue
            x,y=(d.x-ox)*zoom,(d.y-oy)*zoom;r=d.radius*zoom
            if -r<x<s.get_width()+r and -r<y<s.get_height()+r:
                pygame.draw.circle(s,(42,45,43),(int(x),int(y)),max(1,int(r)));pygame.draw.circle(s,dc.get(d.kind,(120,132,133)),(int(x),int(y)),max(1,int(r*.72)))
        for belt in sim.conveyors:
            x,y=(belt.x-ox)*zoom,(belt.y-oy)*zoom;dx,dy=belt.vector;h=BELT_LENGTH*.43*zoom
            pygame.draw.line(s,(35,39,38),(x-dx*h,y-dy*h),(x+dx*h,y+dy*h),max(7,int(18*zoom)));pygame.draw.line(s,(176,139,76),(x-dx*h,y-dy*h),(x+dx*h,y+dy*h),max(3,int(10*zoom)))
        ic={"iron_ore":(170,174,170),"copper_ore":(224,135,80),"saltpeter":(230,222,172),"crude_oil":(35,37,40),"coal_ore":(20,22,23),"sulfur_ore":(215,190,75)}
        for item in sim.items:
            b=sim.conveyors[item.conveyor_index];dx,dy=b.vector;d=min(item.progress,BELT_LENGTH);x=(b.x+dx*d-ox)*zoom;y=(b.y+dy*d-oy)*zoom
            pygame.draw.circle(s,ic.get(item.kind,(191,151,89)),(int(x),int(y)),max(3,int(5*zoom)))
        bx,by=BASE_POS;pygame.draw.circle(s,(82,88,91),(int((bx-ox)*zoom),int((by-oy)*zoom)),int(62*zoom));pygame.draw.circle(s,(170,180,181),(int((bx-ox)*zoom),int((by-oy)*zoom)),int(45*zoom),max(2,int(5*zoom)));pygame.draw.rect(s,(190,160,95),((bx-ox-20)*zoom,(by-oy-20)*zoom,40*zoom,40*zoom))
        colors={"miner":(201,157,76),"smelter":(111,125,133),"turret":(177,82,61),"refinery":(83,147,139),"chemical_plant":(112,155,91),"ammo_factory":(153,126,80),"cannon_turret":(185,73,55),"research_lab":(96,143,170),"heavy_machine_gun":(165,88,60),"mortar":(112,104,143)}
        for b in sim.buildings:
            x,y=(b.x-ox)*zoom,(b.y-oy)*zoom;pygame.draw.circle(s,(28,32,31),(int(x),int(y)),int((b.radius+4)*zoom));pygame.draw.circle(s,colors.get(b.kind,(150,150,150)),(int(x),int(y)),max(2,int(b.radius*zoom)))
            if b.kind in ("turret","cannon_turret"):pygame.draw.line(s,(225,207,167),(x,y),(x+(34 if b.kind=="cannon_turret" else 26)*zoom,y-5*zoom),max(2,int(6*zoom)))
        for e in sim.enemies:
            x,y=(e.x-ox)*zoom,(e.y-oy)*zoom
            if -20<x<s.get_width()+20 and -20<y<s.get_height()+20:
                if e.target_building in sim.buildings:
                    tx,ty=(e.target_building.x-ox)*zoom,(e.target_building.y-oy)*zoom
                    pygame.draw.line(s,(132,67,55),(x,y),(tx,ty),max(1,int(1.5*zoom)))
                radius=max(4,int((14 if e.kind=="heavy" else 9 if e.kind=="raider" else 11)*zoom))
                body={"infantry":(183,66,49),"heavy":(93,105,116),"raider":(208,157,55)}.get(e.kind,(183,66,49))
                pygame.draw.circle(s,(42,24,22),(int(x),int(y)),radius+2)
                pygame.draw.circle(s,body,(int(x),int(y)),radius)
                pygame.draw.circle(s,(238,205,150),(int(x),int(y)),max(2,radius//3))
                bar_w=max(10,int(30*zoom))
                max_hp={"infantry":65.0,"heavy":190.0,"raider":82.0}.get(e.kind,65.0)
                pygame.draw.rect(s,(40,30,28),(int(x-bar_w/2),int(y-radius-7),bar_w,3))
                pygame.draw.rect(s,body,(int(x-bar_w/2),int(y-radius-7),int(bar_w*max(0,e.hp)/max_hp),3))
        hud=pygame.Surface((s.get_width(),200),pygame.SRCALPHA);hud.fill((14,18,18,225));s.blit(hud,(0,0));v=sim.inventory
        lines=[f"ENDLESS FRONT | 철판 {v['iron_plate']:.0f} 구리판 {v['copper_plate']:.0f} | 기지 {sim.base_hp:.0f} | 격퇴 {sim.kills}",
        f"질산염 {v['saltpeter']:.0f} 화약 {v['gunpowder']:.1f} 기관포탄 {v['cannon_round']:.0f} 중기관총탄 {v['heavy_mg_round']:.0f} 박격포탄 {v['mortar_shell']:.0f}",
        f"연료 중유 {v['heavy_fuel']:.1f} 경유 {v['diesel']:.1f} 휘발유 {v['gasoline']:.1f} | 완료 연구 {len(sim.completed_research)}",
        f"산업 오염도 {sim.pollution:.1f}/{sim.pollution_threshold:.0f} | 적 탐지: "+("습격 중" if sim.raid_remaining>0 else ("습격 시작" if sim.pollution>=sim.pollution_threshold else ("주의" if sim.pollution>=sim.pollution_threshold*.75 else "미탐지"))),
        "1~9 산업·기본무기 | F1 중기관총 · F2 박격포",
        "WASD 이동 · 휠 확대 · 좌클릭 설치 · R 컨베이어 회전 · T 연구 패널 · ESC 취소",("병목: "+(" · ".join(sim.bottleneck_report()) if sim.bottleneck_report() else "없음")),sim.message]
        for i,line in enumerate(lines):s.blit(self.font.render(line,True,(230,232,218)),(18,5+i*24))
        if selected:s.blit(self.small.render("건설 선택: "+selected,True,(255,220,140)),(s.get_width()-220,12))
        if research_panel:
            panel=pygame.Surface((560,350),pygame.SRCALPHA);panel.fill((12,16,17,238));s.blit(panel,(s.get_width()-580,160));s.blit(self.font.render("연구 트리 (1~7 선택)",True,(245,215,150)),(s.get_width()-560,174))
            for i,(key,r) in enumerate(RESEARCH.items()):
                done=key in sim.completed_research;ready=all(p in sim.completed_research for p in r.prerequisites);status="완료" if done else ("가능" if ready else "잠김")
                s.blit(self.small.render(f"{i+1}. {r.name} [{status}] 연구자료 {r.cost.get('research_data',0)}",True,(150,225,155) if done else (225,225,210)),(s.get_width()-560,210+i*38))
