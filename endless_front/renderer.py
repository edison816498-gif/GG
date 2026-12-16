import math
import pygame
from .config import BASE_POS
from .simulation import BELT_LENGTH

class Renderer:
    def __init__(self,screen):
        self.screen=screen
        self.font=pygame.font.SysFont("malgungothic",18)
        self.small=pygame.font.SysFont("malgungothic",13)

    def draw(self,world,sim,camera,zoom,selected,belt_direction=0):
        s=self.screen
        s.fill((48,58,48))
        ox,oy=camera
        for x,y,kind in world.decor:
            sx,sy=(x-ox)*zoom,(y-oy)*zoom
            if -12<sx<s.get_width()+12 and -12<sy<s.get_height()+12:
                if kind=="grass": pygame.draw.circle(s,(57,73,53),(int(sx),int(sy)),max(1,int(2*zoom)))
                elif kind=="rock": pygame.draw.ellipse(s,(82,84,75),(sx-5*zoom,sy-3*zoom,10*zoom,6*zoom))
                else: pygame.draw.circle(s,(48,65,47),(int(sx),int(sy)),max(2,int(5*zoom)),1)
        deposit_colors={"iron":(120,132,133),"copper":(176,105,65),"saltpeter":(198,190,143),"oil":(54,57,62)}
        for d in world.deposits:
            if d.amount<=0: continue
            x,y=(d.x-ox)*zoom,(d.y-oy)*zoom
            r=d.radius*zoom
            if -r<x<s.get_width()+r and -r<y<s.get_height()+r:
                color=deposit_colors.get(d.kind,(120,132,133))
                pygame.draw.circle(s,(42,45,43),(int(x),int(y)),max(1,int(r)))
                pygame.draw.circle(s,color,(int(x),int(y)),max(1,int(r*.72)))
                for k in range(7):
                    a=k*math.tau/7
                    pygame.draw.circle(s,(max(0,color[0]-25),max(0,color[1]-25),max(0,color[2]-25)),
                                       (int(x+math.cos(a)*r*.42),int(y+math.sin(a)*r*.42)),max(2,int(5*zoom)))
        for belt in sim.conveyors:
            x,y=(belt.x-ox)*zoom,(belt.y-oy)*zoom
            dx,dy=belt.vector
            half=BELT_LENGTH*.43*zoom
            pygame.draw.line(s,(35,39,38),(x-dx*half,y-dy*half),(x+dx*half,y+dy*half),max(7,int(18*zoom)))
            pygame.draw.line(s,(176,139,76),(x-dx*half,y-dy*half),(x+dx*half,y+dy*half),max(3,int(10*zoom)))
            pygame.draw.circle(s,(225,196,125),(int(x+dx*9*zoom),int(y+dy*9*zoom)),max(2,int(3*zoom)))
        item_colors={"iron_ore":(170,174,170),"copper_ore":(224,135,80),"saltpeter":(230,222,172),"crude_oil":(35,37,40)}
        for item in sim.items:
            belt=sim.conveyors[item.conveyor_index]
            dx,dy=belt.vector
            dist=min(item.progress,BELT_LENGTH)
            x=(belt.x+dx*dist-ox)*zoom
            y=(belt.y+dy*dist-oy)*zoom
            pygame.draw.circle(s,(32,34,32),(int(x),int(y)),max(3,int(7*zoom)))
            pygame.draw.circle(s,item_colors.get(item.kind,(191,151,89)),(int(x),int(y)),max(2,int(4*zoom)))
        bx,by=BASE_POS
        pygame.draw.circle(s,(82,88,91),(int((bx-ox)*zoom),int((by-oy)*zoom)),int(62*zoom))
        pygame.draw.circle(s,(170,180,181),(int((bx-ox)*zoom),int((by-oy)*zoom)),int(45*zoom),max(2,int(5*zoom)))
        pygame.draw.rect(s,(190,160,95),((bx-ox-20)*zoom,(by-oy-20)*zoom,40*zoom,40*zoom))
        colors={"miner":(201,157,76),"smelter":(111,125,133),"turret":(177,82,61),"refinery":(83,147,139)}
        for b in sim.buildings:
            x,y=(b.x-ox)*zoom,(b.y-oy)*zoom
            pygame.draw.circle(s,(28,32,31),(int(x),int(y)),int((b.radius+4)*zoom))
            pygame.draw.circle(s,colors.get(b.kind,(150,150,150)),(int(x),int(y)),max(2,int(b.radius*zoom)))
            if b.kind=="turret":
                pygame.draw.line(s,(225,207,167),(x,y),(x+26*zoom,y-5*zoom),max(2,int(5*zoom)))
            elif b.kind=="smelter": pygame.draw.circle(s,(238,170,84),(int(x),int(y)),max(2,int(5*zoom)))
            elif b.kind=="refinery":
                pygame.draw.rect(s,(192,210,195),(x-10*zoom,y-12*zoom,20*zoom,24*zoom),max(1,int(2*zoom)))
        for e in sim.enemies:
            x,y=(e.x-ox)*zoom,(e.y-oy)*zoom
            pygame.draw.circle(s,(125,54,48),(int(x),int(y)),max(4,int(15*zoom)))
            pygame.draw.circle(s,(220,100,78),(int(x),int(y)),max(2,int(9*zoom)))
        for p in sim.bullets:
            pygame.draw.circle(s,(255,220,126),(int((p.x-ox)*zoom),int((p.y-oy)*zoom)),max(2,int(4*zoom)))
        hud=pygame.Surface((s.get_width(),128),pygame.SRCALPHA)
        hud.fill((14,18,18,225)); s.blit(hud,(0,0))
        miners=sum(b.stored for b in sim.buildings if b.kind=="miner")
        smelter_stock=sum(sum(b.input_items.values()) for b in sim.buildings if b.kind=="smelter")
        oil_stock=sum(b.input_items.get("crude_oil",0) for b in sim.buildings if b.kind=="refinery")
        inv=sim.inventory
        lines=[
            f"ENDLESS FRONT | 철판 {inv.get('iron_plate',0):.0f} | 구리판 {inv.get('copper_plate',0):.0f} | 기지 {sim.base_hp:.0f} | 격퇴 {sim.kills}",
            f"채굴 대기 {miners:.0f} | 제련 대기 {smelter_stock:.0f} | 정유 대기 {oil_stock:.0f} | 중유 {inv.get('heavy_fuel',0):.1f} 경유 {inv.get('diesel',0):.1f}",
            "1 채굴기 / 2 제련소(45) / 3 포탑(65) / 4 컨베이어(2) / 5 정유소(80) · R 방향전환",
            "WASD 이동 · 휠 확대 · 좌클릭 설치 · ESC 선택취소",
            sim.message]
        for i,line in enumerate(lines):
            s.blit(self.font.render(line,True,(230,232,218)),(18,7+i*24))
        if selected:
            label={"conveyor":"컨베이어","miner":"채굴기","smelter":"제련소","turret":"포탑","refinery":"정유소"}.get(selected,selected)
            if selected=="conveyor": label+=f" / 방향 {('동','남','서','북')[belt_direction]}"
            s.blit(self.small.render(f"건설 선택: {label}",True,(255,220,140)),(s.get_width()-230,12))
