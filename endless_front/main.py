import pygame
from .config import SCREEN_W,SCREEN_H,FPS,WORLD_W,WORLD_H
from .world import World
from .simulation import Simulation
from .renderer import Renderer

BUILDINGS = [
    ("miner", "채굴기", 0), ("conveyor", "컨베이어", 2), ("splitter", "분배기", 12), ("underground_belt", "지하 벨트", 10),
    ("smelter", "제련소", 45), ("turret", "기관총 포탑", 65),
    ("refinery", "정유 시설", 80), ("chemical_plant", "화학 공장", 90),
    ("ammo_factory", "탄약 공장", 110), ("cannon_turret", "대포 포탑", 130),
    ("research_lab", "연구소", 25), ("heavy_machine_gun", "중기관총", 115),
    ("mortar", "박격포", 125), ("power_pole", "전신주", 8),
    ("burner_generator", "석탄 화력 발전기", 40), ("solar_panel", "태양광 패널", 65),
    ("pipe", "파이프", 1), ("fluid_tank", "유체 저장 탱크", 20),
    ("fluid_pump", "유체 펌프", 12), ("water_pump", "지하수 펌프", 30),
    ("storage_chest", "보관 상자", 20), ("inserter", "투입기", 12),
]
PANEL_W = 260

def run():
    pygame.init()
    screen=pygame.display.set_mode((SCREEN_W,SCREEN_H),pygame.RESIZABLE)
    pygame.display.set_caption("ENDLESS FRONT — Factory Systems 0.6.0")
    clock=pygame.time.Clock();world=World();sim=Simulation(world);renderer=Renderer(screen)
    camera=[WORLD_W/2-SCREEN_W/2,WORLD_H/2-SCREEN_H/2]
    zoom=1.0;selected=None;direction=0;research_panel=False;running=True
    research_keys={pygame.K_1:"ballistics",pygame.K_2:"heavy_weapons",pygame.K_3:"indirect_fire",pygame.K_4:"chemical_warfare",pygame.K_5:"oil_processing",pygame.K_6:"motorization",pygame.K_7:"industrial_mobilization",pygame.K_8:"solar_power"}
    while running:
        dt=min(clock.tick(FPS)/1000,0.05)
        width,height=screen.get_size();panel_x=width-PANEL_W
        for e in pygame.event.get():
            if e.type==pygame.QUIT: running=False
            elif e.type==pygame.KEYDOWN:
                if e.key==pygame.K_ESCAPE: selected=None;research_panel=False
                elif e.key==pygame.K_t: research_panel=not research_panel;selected=None
                elif research_panel and e.key in research_keys: sim.research(research_keys[e.key])
                elif selected in ("conveyor","splitter","underground_belt","inserter") and e.key in (pygame.K_r,pygame.K_e,pygame.K_q):
                    direction=(direction+(1 if e.key in (pygame.K_r,pygame.K_e) else -1))%4
            elif e.type==pygame.MOUSEWHEEL:
                zoom=max(.55,min(1.6,zoom+e.y*.08))
            elif e.type==pygame.MOUSEBUTTONDOWN:
                mx,my=e.pos
                if e.button==3:
                    if selected in ("conveyor","splitter","underground_belt","inserter") and mx<panel_x: direction=(direction+1)%4
                    else: selected=None
                elif e.button==1:
                    if mx>=panel_x:
                        if 92<=my<92+len(BUILDINGS)*23:
                            index=(my-92)//23;kind,name,cost=BUILDINGS[index]
                            if kind in sim.unlocked: selected=kind;research_panel=False
                            else: sim.message=name+" 연구가 잠겨 있습니다."
                        elif 600<=my<644 and selected in ("conveyor","splitter","underground_belt","inserter"): direction=(direction+1)%4
                        elif 650<=my<690: selected=None
                        elif 700<=my<744: selected="demolish";research_panel=False
                    elif selected and not research_panel:
                        wx,wy=camera[0]+mx/zoom,camera[1]+my/zoom
                        if selected=="demolish": sim.demolish(wx,wy)
                        else: sim.place(selected,wx,wy,direction)
        keys=pygame.key.get_pressed();speed=520*dt/zoom
        if keys[pygame.K_a] or keys[pygame.K_LEFT]: camera[0]-=speed
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: camera[0]+=speed
        if keys[pygame.K_w] or keys[pygame.K_UP]: camera[1]-=speed
        if keys[pygame.K_s] or keys[pygame.K_DOWN]: camera[1]+=speed
        camera[0]=max(0,min(WORLD_W-width/zoom,camera[0]));camera[1]=max(0,min(WORLD_H-height/zoom,camera[1]))
        sim.update(dt)
        preview=None
        if selected and not research_panel:
            mx,my=pygame.mouse.get_pos()
            if mx<panel_x:
                wx,wy=camera[0]+mx/zoom,camera[1]+my/zoom
                if selected=="demolish":
                    preview=sim.preview_demolish(wx,wy)
                else:
                    px,py,valid,reason=sim.preview_place(selected,wx,wy,direction)
                    preview=(px,py,valid,reason)
        renderer.draw(world,sim,camera,zoom,selected,direction,research_panel,preview)
        renderer.draw_build_panel(sim,selected,direction,BUILDINGS)
        pygame.display.flip()
    pygame.quit()

if __name__=="__main__": run()