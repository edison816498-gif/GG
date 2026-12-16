import math
import pygame
from .config import WORLD_W, WORLD_H, BASE_POS

class Renderer:
    def __init__(self, screen):
        self.screen=screen
        self.font=pygame.font.SysFont("malgungothic", 18)
        self.small=pygame.font.SysFont("malgungothic", 13)

    def draw(self, world, sim, camera, zoom, selected):
        s=self.screen
        s.fill((48,58,48))
        # 연속 지형: 격자 대신 넓은 색 변화와 자연물로 표면을 구성.
        ox,oy=camera
        for x,y,kind in world.decor:
            sx=(x-ox)*zoom; sy=(y-oy)*zoom
            if -12<sx<s.get_width()+12 and -12<sy<s.get_height()+12:
                if kind=="grass":
                    pygame.draw.circle(s,(57,73,53),(int(sx),int(sy)),max(1,int(2*zoom)))
                elif kind=="rock":
                    pygame.draw.ellipse(s,(82,84,75),(sx-5*zoom,sy-3*zoom,10*zoom,6*zoom))
                else:
                    pygame.draw.circle(s,(48,65,47),(int(sx),int(sy)),max(2,int(5*zoom)),1)
        for d in world.deposits:
            if d.amount<=0: continue
            x,y=(d.x-oy)*zoom,.d.y-oy)*zoom
            r=d.radius*zoom
            if -r<x<s.get_width()+r and -r<y<s.get_height()+r:
                pygame.draw.circle(s,(74,78,76),(int(x),int(y)),int(r))
                pygame.draw.circle(s,(135,143,139),(int(x),int(y)),int(r*.72))
                for k in range(7):
                    a=k*math.tau/7
                    pygame.draw.circle(s,(86,96,92),(int(x+math.cos(a)*r*.42),int(y+math.sin(a)*r*.42)),max(2,int(5*zoom)))
        bx,by=BASE_POS
        pygame.draw.circle(s,(82,88,91),((bx-ox)*zoom,(by-oy)*zoom),int(62*zoom))
        pygame.draw.circle(s,(170,180,181),((bx-ox)*zoom,(by-oy)*zoom),int(45*zoom),max(2,int(5*zoom)))
        pygame.draw.rect(s,(190,160,95),((bx-ox-20)*zoom,(by-oy-20)*zoom,40*zoom,40*zoom))
        for b in sim.buildings:
            x,y=(b.x-ox)*zoom,(b.y-oy)*zoom
            col={"miner":(201,157,76),"smelter":(111,125,133),"turret":(177,82,61)}[b.kind]
            pygame.draw.circle(s,(28,32,31),(int(x),int(y)),int((b.radius+4)*zoom))
            pygame.draw.circle(s,col,(int(x),int(y)),int(b.radius*zoom))
            if b.kind=="turret":
                pygame.draw.line(s,(225,207,167),(x,y),(x+26*zoom,y-5*zoom),max(2,int(5*zoom)))
        for e in sim.enemies:
            x,y=(e.x-ox)*zoom,(e.y-oy)*zoom
            pygame.draw.circle(s,(125,54,48),(int(x),int(y)),max(4,int(15*zoom)))
            pygame.draw.circle(s,(220,100,78),(int(x),int(y)),max(2,int(9*zoom)))
        for p in sim.bullets:
            pygame.draw.circle(s,(255,220,126),(int((p.x-ox)*zoom),int((p.y-oy)*zoom)),max(2,int(4*zoom)))
        hud=pygame.Surface((s.get_width(),78),pygame.SRCALPHA); hud.fill((14,18,18,220)); s.blit(hud,(0,0))
        lines=[f"ENDLESS FRONT  |  철광석 {sim.ore:.0f}  |  철판 {sim.iron_plate:.0f}  |  기지 {sim.base_hp:.0f}  |  격퇴 {sim.kills}",
               "1 채굴기  /  2 제련소(45)  /  3 포탑(65)   ·   WASD 이동   ·   휠 확대   ·   좌클릭 건설",
               sim.message]
        for i,line in enumerate(lines):
            s.blit(self.font.render(line,True,(230,232,218)),(18,8+i*23))
        if selected:
            s.blit(self.small.render(f"건설 선택: {selected}",True,(255,220,140)),(s.get_width()-180,12))
