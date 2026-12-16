import pygame
from .config import SCREEN_W, SCREEN_H, FPS, WORLD_W, WORLD_H
from .world import World
from .simulation import Simulation
from .renderer import Renderer

def run():
    pygame.init()
    screen=pygame.display.set_mode((SCREEN_W,SCREEN_H),pygame.RESIZABLE)
    pygame.display.set_caption("ENDLESS FRONT — Python Prototype 0.3.0")
    clock=pygame.time.Clock()
    world=World()
    sim=Simulation(world)
    renderer=Renderer(screen)
    camera=[WORLD_W/2-SCREEN_W/2,WORLD_H/2-SCREEN_H/2]
    zoom=1.0
    selected=None
    belt_direction=0
    running=True
    while running:
        dt=min(clock.tick(FPS)/1000,0.05)
        for event in pygame.event.get():
            if event.type==pygame.QUIT: running=False
            elif event.type==pygame.KEYDOWN:
                if event.key==pygame.K_ESCAPE: selected=None
                elif event.key in (pygame.K_1,pygame.K_KP1): selected="miner"
                elif event.key in (pygame.K_2,pygame.K_KP2): selected="smelter"
                elif event.key in (pygame.K_3,pygame.K_KP3): selected="turret"
                elif event.key in (pygame.K_4,pygame.K_KP4): selected="conveyor"
                elif event.key in (pygame.K_5,pygame.K_KP5): selected="refinery"
                elif event.key==pygame.K_r and selected=="conveyor": belt_direction=(belt_direction+1)%4
            elif event.type==pygame.MOUSEWHEEL: zoom=max(.55,min(1.6,zoom+event.y*.08))
            elif event.type==pygame.MOUSEBUTTONDOWN and event.button==1 and selected:
                mx,my=event.pos
                sim.place(selected,camera[0]+mx/zoom,camera[1]+my/zoom,belt_direction)
        keys=pygame.key.get_pressed()
        speed=520*dt/zoom
        if keys[pygame.K_a] or keys[pygame.K_LEFT]: camera[0]-=speed
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: camera[0]+=speed
        if keys[pygame.K_w] or keys[pygame.K_UP]: camera[1]-=speed
        if keys[pygame.K_s] or keys[pygame.K_DOWN]: camera[1]+=speed
        camera[0]=max(0,min(WORLD_W-SCREEN_W/zoom,camera[0]))
        camera[1]=max(0,min(WORLD_H-SCREEN_H/zoom,camera[1]))
        sim.update(dt)
        renderer.draw(world,sim,camera,zoom,selected,belt_direction)
        pygame.display.flip()
    pygame.quit()

if __name__=="__main__": run()
