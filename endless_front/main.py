import pygame
from .config import SCREEN_W,SCREEN_H,FPS,WORLD_W,WORLD_H
from .world import World
from .simulation import Simulation
from .renderer import Renderer
from .research import RESEARCH

def run():
    pygame.init();screen=pygame.display.set_mode((SCREEN_W,SCREEN_H),pygame.RESIZABLE);pygame.display.set_caption("ENDLESS FRONT — Python Prototype 0.4.0")
    clock=pygame.time.Clock();world=World();sim=Simulation(world);renderer=Renderer(screen);camera=[WORLD_W/2-SCREEN_W/2,WORLD_H/2-SCREEN_H/2]
    zoom=1.0;selected=None;direction=0;panel=False;running=True
    research_keys={pygame.K_1:"ballistics",pygame.K_2:"heavy_weapons",pygame.K_3:"indirect_fire",pygame.K_4:"chemical_warfare",pygame.K_5:"oil_processing",pygame.K_6:"motorization",pygame.K_7:"industrial_mobilization"}
    build_keys={pygame.K_F1:"heavy_machine_gun",pygame.K_F2:"mortar",pygame.K_1:"miner",pygame.K_2:"smelter",pygame.K_3:"turret",pygame.K_4:"conveyor",pygame.K_5:"refinery",pygame.K_6:"chemical_plant",pygame.K_7:"ammo_factory",pygame.K_8:"cannon_turret",pygame.K_9:"research_lab",pygame.K_KP1:"miner",pygame.K_KP2:"smelter",pygame.K_KP3:"turret",pygame.K_KP4:"conveyor",pygame.K_KP5:"refinery",pygame.K_KP6:"chemical_plant",pygame.K_KP7:"ammo_factory",pygame.K_KP8:"cannon_turret",pygame.K_KP9:"research_lab",pygame.K_F1:"heavy_machine_gun",pygame.K_F2:"mortar"}
    while running:
        dt=min(clock.tick(FPS)/1000,0.05)
        for e in pygame.event.get():
            if e.type==pygame.QUIT:running=False
            elif e.type==pygame.KEYDOWN:
                if e.key==pygame.K_ESCAPE:selected=None;panel=False
                elif e.key==pygame.K_t:panel=not panel;selected=None
                elif panel and e.key in research_keys:sim.research(research_keys[e.key])
                elif not panel and e.key in build_keys:selected=build_keys[e.key]
                elif not panel and selected=="conveyor" and e.key in (pygame.K_r,pygame.K_e,pygame.K_q):
                    direction=(direction+(1 if e.key in (pygame.K_r,pygame.K_e) else -1))%4
            elif e.type==pygame.MOUSEWHEEL:zoom=max(.55,min(1.6,zoom+e.y*.08))
            elif e.type==pygame.MOUSEBUTTONDOWN and e.button==3 and selected=="conveyor" and not panel:
                direction=(direction+1)%4
            elif e.type==pygame.MOUSEBUTTONDOWN and e.button==1 and selected and not panel:
                mx,my=e.pos;sim.place(selected,camera[0]+mx/zoom,camera[1]+my/zoom,direction)
        keys=pygame.key.get_pressed();speed=520*dt/zoom
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:camera[0]-=speed
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:camera[0]+=speed
        if keys[pygame.K_w] or keys[pygame.K_UP]:camera[1]-=speed
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:camera[1]+=speed
        camera[0]=max(0,min(WORLD_W-SCREEN_W/zoom,camera[0]));camera[1]=max(0,min(WORLD_H-SCREEN_H/zoom,camera[1]))
        sim.update(dt)
        preview=None
        if selected and not panel:
            mx,my=pygame.mouse.get_pos()
            wx,wy=camera[0]+mx/zoom,camera[1]+my/zoom
            px,py,valid,reason=sim.preview_place(selected,wx,wy,direction)
            preview=(px,py,valid,reason)
        renderer.draw(world,sim,camera,zoom,selected,direction,panel,preview)
        pygame.display.flip()
    pygame.quit()
if __name__=="__main__":run()
