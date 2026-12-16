import math, pygame
from types import SimpleNamespace
from .config import BASE_POS
from .simulation import BELT_LENGTH
from .research import RESEARCH


class Renderer:
    """Factorio-inspired top-down 2.5D renderer: continuous ground, raised structures and cast shadows."""
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.SysFont("malgungothic", 18)
        self.small = pygame.font.SysFont("malgungothic", 13)

    def _poly(self, surface, color, points):
        pygame.draw.polygon(surface, color, [(int(x), int(y)) for x, y in points])

    def _building(self, surface, b, x, y, z):
        # Soft cast shadow and a beveled industrial footprint.
        w = {"miner": 34, "smelter": 39, "refinery": 48, "chemical_plant": 44,
             "ammo_factory": 44, "research_lab": 42}.get(b.kind, 34) * z
        h = w * .72
        shadow = pygame.Rect(int(x-w*.55), int(y-h*.20+8*z), max(2,int(w*1.15)), max(2,int(h*.82)))
        pygame.draw.ellipse(surface, (22,27,24), shadow)
        base = [(x-w*.55,y),(x,y-h*.30),(x+w*.55,y),(x,y+h*.34)]
        self._poly(surface, (39,46,43), [(a,b+5*z) for a,b in base])
        self._poly(surface, (69,77,72), base)
        palette = {
            "miner": ((176,130,65),(112,78,42),(220,180,102)),
            "smelter": ((113,132,143),(68,82,91),(168,184,188)),
            "refinery": ((81,145,139),(48,91,91),(151,190,174)),
            "chemical_plant": ((116,151,91),(66,95,58),(178,194,125)),
            "ammo_factory": ((153,124,77),(91,72,48),(198,169,111)),
            "research_lab": ((91,139,164),(55,85,109),(160,194,210)),
            "burner_generator": ((145,107,67),(80,61,42),(204,166,101)),
            "solar_panel": ((65,105,133),(38,63,83),(133,177,206)),
            "power_pole": ((118,123,104),(64,71,62),(185,184,146)),
            "pipe": ((92,119,126),(48,65,70),(161,186,190)),
            "fluid_tank": ((79,126,136),(43,75,82),(149,190,194)),
            "fluid_pump": ((89,132,133),(47,75,76),(162,194,180)),
            "water_pump": ((91,142,139),(48,86,82),(168,199,175)),
            "storage_chest": ((142,111,68),(80,60,39),(190,152,96)),
            "inserter": ((130,137,117),(66,75,64),(193,189,145)),
            "turret": ((156,77,60),(91,48,42),(207,128,92)),
            "cannon_turret": ((174,70,54),(96,43,38),(218,128,91)),
            "heavy_machine_gun": ((155,86,60),(88,48,42),(210,139,99)),
            "mortar": ((111,100,143),(64,57,88),(166,155,194)),
        }
        top, side, trim = palette.get(b.kind, ((130,135,132),(75,80,78),(190,190,180)))
        # Front/right walls create visible height without an isometric grid.
        self._poly(surface, side, [(x,y-h*.30),(x+w*.55,y),(x+w*.55,y+h*.25),(x,y+h*.59)])
        self._poly(surface, tuple(max(0,c-18) for c in side), [(x,y-h*.30),(x-w*.55,y),(x-w*.55,y+h*.24),(x,y+h*.59)])
        self._poly(surface, top, [(x-w*.55,y),(x,y-h*.34),(x+w*.55,y),(x,y+h*.34)])
        # Roof panels, vents and equipment vary by facility.
        self._poly(surface, trim, [(x-w*.30,y),(x,y-h*.19),(x+w*.28,y),(x,y+h*.17)])
        if b.kind=="pipe":
            pygame.draw.line(surface,(42,53,55),(x-w*.50,y+4*z),(x+w*.50,y+4*z),max(5,int(9*z)))
            pygame.draw.line(surface,(155,178,181),(x-w*.50,y),(x+w*.50,y),max(2,int(4*z)))
            pygame.draw.circle(surface,(177,194,190),(int(x),int(y)),max(2,int(5*z)))
        elif b.kind in ("fluid_tank","fluid_pump","water_pump"):
            pygame.draw.ellipse(surface,(43,56,54),(x-w*.42,y-h*.15,x+w*.42,y+h*.40))
            pygame.draw.rect(surface,top,(int(x-w*.36),int(y-h*.30),max(5,int(w*.72)),max(6,int(h*.58))))
            pygame.draw.ellipse(surface,trim,(x-w*.36,y-h*.40,w*.72,h*.20))
            if b.kind=="fluid_pump":
                pygame.draw.circle(surface,(45,55,53),(int(x),int(y)),max(4,int(8*z)))
                pygame.draw.line(surface,trim,(x,y-h*.3),(x+w*.35,y-h*.55),max(2,int(3*z)))
        elif b.kind=="inserter":
            dx,dy=((1,0),(0,1),(-1,0),(0,-1))[getattr(b,"direction",0)%4]
            pygame.draw.circle(surface,(47,54,49),(int(x),int(y)),max(4,int(8*z)))
            pygame.draw.line(surface,(66,74,67),(x,y),(x+dx*23*z,y+dy*23*z),max(3,int(5*z)))
            pygame.draw.circle(surface,trim,(int(x+dx*23*z),int(y+dy*23*z)),max(3,int(5*z)))
        elif b.kind=="storage_chest":
            pygame.draw.rect(surface,(85,62,39),(int(x-w*.42),int(y-h*.28),int(w*.84),int(h*.55)),border_radius=3)
            pygame.draw.rect(surface,trim,(int(x-w*.42),int(y-h*.28),int(w*.84),int(h*.55)),2,border_radius=3)
            pygame.draw.line(surface,(68,51,35),(x-w*.34,y),(x+w*.34,y),max(2,int(3*z)))
        elif b.kind=="power_pole":
            pygame.draw.line(surface,(73,78,69),(x,y-h*.28),(x,y-h*1.75),max(2,int(4*z)))
            pygame.draw.line(surface,(185,178,143),(x-w*.42,y-h*1.35),(x+w*.42,y-h*1.35),max(2,int(3*z)))
            pygame.draw.line(surface,(185,178,143),(x-w*.30,y-h*1.08),(x+w*.30,y-h*1.08),max(1,int(2*z)))
        elif b.kind=="solar_panel":
            panel=pygame.Rect(int(x-w*.42),int(y-h*.30),max(8,int(w*.84)),max(6,int(h*.45)))
            pygame.draw.rect(surface,(35,61,82),panel,border_radius=2)
            for px in range(1,4):
                pygame.draw.line(surface,(116,157,181),(panel.left+panel.width*px/4,panel.top),(panel.left+panel.width*px/4,panel.bottom),max(1,int(z)))
            for py in range(1,3):
                pygame.draw.line(surface,(116,157,181),(panel.left,panel.top+panel.height*py/3),(panel.right,panel.top+panel.height*py/3),max(1,int(z)))
        elif b.kind in ("refinery","chemical_plant","burner_generator"):
            for i in (-.22, .08, .28):
                pygame.draw.rect(surface, (185,194,178), (int(x+i*w),int(y-h*.55),max(3,int(5*z)),int(h*.72)))
                pygame.draw.ellipse(surface, (76,91,83), (int(x+i*w-2*z),int(y-h*.59),int(9*z),int(5*z)))
        elif b.kind in ("turret","cannon_turret","heavy_machine_gun","mortar"):
            pygame.draw.circle(surface, (45,49,47), (int(x),int(y)), max(4,int(13*z)))
            pygame.draw.circle(surface, trim, (int(x),int(y)), max(3,int(10*z)))
            length = (32 if b.kind=="cannon_turret" else 25) * z
            pygame.draw.line(surface, (54,58,56), (x,y-h*.10), (x+length,y-h*.46), max(3,int(7*z)))
            pygame.draw.line(surface, (190,185,164), (x,y-h*.10), (x+length,y-h*.46), max(1,int(3*z)))
        else:
            pygame.draw.rect(surface, (49,58,57), (int(x-w*.12),int(y-h*.20),max(4,int(w*.24)),max(3,int(h*.20))))
            pygame.draw.line(surface, (213,190,132), (x-w*.32,y+h*.06), (x+w*.32,y+h*.06), max(1,int(2*z)))

    def draw(self, world, sim, camera, zoom, selected, belt_direction=0, research_panel=False, preview=None):
        s = self.screen
        s.fill((65,76,58))
        ox, oy = camera
        # Continuous natural ground: irregular patches instead of visible tile cells.
        for x,y,k in world.decor:
            sx,sy=(x-ox)*zoom,(y-oy)*zoom
            if not (-35<sx<s.get_width()+35 and -35<sy<s.get_height()+35): continue
            if k == "grass":
                pygame.draw.ellipse(s,(72,86,62),(sx-12*zoom,sy-5*zoom,24*zoom,10*zoom))
                pygame.draw.ellipse(s,(91,103,70),(sx-4*zoom,sy-2*zoom,8*zoom,4*zoom))
            elif k == "rock":
                pygame.draw.ellipse(s,(54,60,53),(sx-8*zoom,sy-2*zoom,17*zoom,9*zoom))
                pygame.draw.ellipse(s,(112,116,99),(sx-7*zoom,sy-5*zoom,14*zoom,8*zoom))
            else:
                pygame.draw.ellipse(s,(49,69,48),(sx-11*zoom,sy-4*zoom,22*zoom,8*zoom))
                pygame.draw.ellipse(s,(83,98,65),(sx-7*zoom,sy-2*zoom,14*zoom,4*zoom))

        # Soft pollution haze remains spatial and translucent.
        plume=pygame.Surface(s.get_size(),pygame.SRCALPHA)
        for b in sim.buildings:
            mass=getattr(b,"pollution_mass",0.0)
            if mass<0.4: continue
            x,y=(b.x-ox)*zoom,(b.y-oy)*zoom
            radius=min(280.0,32.0+math.sqrt(mass)*18.0)*zoom
            if x+radius<0 or y+radius<0 or x-radius>s.get_width() or y-radius>s.get_height(): continue
            alpha=min(34,int(5+mass*.32))
            pygame.draw.circle(plume,(118,132,104,alpha),(int(x),int(y)),max(1,int(radius)))
        s.blit(plume,(0,0))

        # Mineral seams are rough, clustered outcrops rather than flat circles.
        dc={"iron":(126,137,137),"copper":(171,105,70),"saltpeter":(191,185,145),
            "oil":(48,52,52),"coal":(39,42,42),"sulfur":(191,177,82),"water":(68,132,172)}
        for d in world.deposits:
            if d.amount<=0: continue
            x,y=(d.x-ox)*zoom,(d.y-oy)*zoom
            radius=d.radius*zoom
            if -radius<x<s.get_width()+radius and -radius<y<s.get_height()+radius:
                pygame.draw.ellipse(s,(43,48,43),(x-radius,y-radius*.55+5*zoom,2*radius,1.1*radius))
                pygame.draw.ellipse(s,dc.get(d.kind,(120,132,133)),(x-radius*.78,y-radius*.48,1.56*radius,.88*radius))
                for n in range(5):
                    a=n*2.399
                    px=x+math.cos(a)*radius*.43;py=y+math.sin(a)*radius*.24
                    pygame.draw.ellipse(s,tuple(min(255,c+18) for c in dc.get(d.kind,(120,132,133))),
                                        (px-4*zoom,py-3*zoom,8*zoom,6*zoom))

        # Conveyors have recessed dark beds, raised side rails and moving belt slats.
        for belt in sim.conveyors:
            x,y=(belt.x-ox)*zoom,(belt.y-oy)*zoom
            dx,dy=belt.vector
            half=BELT_LENGTH*.46*zoom
            a=(x-dx*half,y-dy*half);b=(x+dx*half,y+dy*half)
            width=max(8,int(20*zoom))
            pygame.draw.line(s,(30,35,33),(a[0],a[1]+3*zoom),(b[0],b[1]+3*zoom),width+4)
            pygame.draw.line(s,(111,105,83),a,b,width)
            pygame.draw.line(s,(188,158,102),a,b,max(2,int(2*zoom)))
            for t in (-.65,-.25,.15,.55):
                px=x+dx*half*t;py=y+dy*half*t
                pygame.draw.line(s,(64,69,62),(px-dy*6*zoom,py+dx*6*zoom),(px+dy*6*zoom,py-dx*6*zoom),max(1,int(2*zoom)))
            pygame.draw.line(s,(178,150,99),(x-dy*8*zoom,y+dx*8*zoom),(x+dy*8*zoom,y-dx*8*zoom),max(1,int(2*zoom)))
            if belt.kind=="splitter":
                pygame.draw.circle(s,(213,190,132),(int(x),int(y)),max(4,int(8*zoom)))
                pygame.draw.line(s,(227,207,155),(x,y),(x+dx*half*.65-dy*10*zoom,y+dy*half*.65+dx*10*zoom),max(2,int(2*zoom)))
                pygame.draw.line(s,(227,207,155),(x,y),(x+dx*half*.65+dy*10*zoom,y+dy*half*.65-dx*10*zoom),max(2,int(2*zoom)))
            elif belt.kind in ("underground_in","underground_out"):
                pygame.draw.circle(s,(39,48,47),(int(x),int(y)),max(5,int(10*zoom)))
                pygame.draw.circle(s,(143,157,145),(int(x),int(y)),max(3,int(6*zoom)),max(1,int(2*zoom)))
                if belt.kind=="underground_in" and belt.pair_index is not None:
                    pygame.draw.circle(s,(192,177,126),(int(x),int(y)),max(2,int(3*zoom)))

        # Ore pieces sit on top of the moving belt surface.
        ic={"iron_ore":(174,181,177),"copper_ore":(220,139,91),"saltpeter":(225,218,181),
            "crude_oil":(43,46,44),"coal_ore":(24,27,27),"sulfur_ore":(215,190,83),
            "iron_plate":(155,166,170),"copper_plate":(205,125,82),"gunpowder":(66,61,47),
            "cannon_round":(198,170,105),"heavy_mg_round":(185,155,91),"mortar_shell":(100,112,95),
            "heavy_fuel":(62,72,63),"diesel":(82,91,74),"gasoline":(150,125,71),"petroleum_gas":(128,150,139)}
        for item in sim.items:
            belt=sim.conveyors[item.conveyor_index];dx,dy=belt.vector
            d=min(item.progress,BELT_LENGTH)
            x=(belt.x+dx*d-ox)*zoom;y=(belt.y+dy*d-oy)*zoom
            pygame.draw.ellipse(s,(28,31,29),(x-5*zoom,y-2*zoom,11*zoom,6*zoom))
            pygame.draw.ellipse(s,ic.get(item.kind,(191,151,89)),(x-4*zoom,y-4*zoom,8*zoom,6*zoom))

        # Main command fortress / base.
        bx,by=BASE_POS
        x,y=(bx-ox)*zoom,(by-oy)*zoom
        pygame.draw.ellipse(s,(29,35,32),(x-72*zoom,y-26*zoom,144*zoom,62*zoom))
        pygame.draw.ellipse(s,(94,105,100),(x-66*zoom,y-34*zoom,132*zoom,60*zoom))
        pygame.draw.ellipse(s,(145,155,146),(x-55*zoom,y-31*zoom,110*zoom,48*zoom))
        self._poly(s,(102,117,110),[(x-30*zoom,y-12*zoom),(x,y-32*zoom),(x+30*zoom,y-12*zoom),(x,y+8*zoom)])
        self._poly(s,(174,151,103),[(x-25*zoom,y-12*zoom),(x,y-28*zoom),(x+25*zoom,y-12*zoom),(x,y+4*zoom)])
        pygame.draw.rect(s,(64,72,68),(int(x-8*zoom),int(y-12*zoom),16*zoom,22*zoom))
        pygame.draw.line(s,(209,183,121),(x,y-22*zoom),(x,y-57*zoom),max(2,int(2*zoom)))

        # Fluid pipes connect machines through a visible blue-grey network.
        fluid_nodes=[b for b in sim.buildings if b.kind in ("pipe","fluid_tank","fluid_pump","water_pump","refinery","chemical_plant")]
        for i,a in enumerate(fluid_nodes):
            for b in fluid_nodes[i+1:]:
                infrastructure=a.kind in ("pipe","fluid_tank","fluid_pump") or b.kind in ("pipe","fluid_tank","fluid_pump")
                limit=72 if infrastructure else 92
                if math.hypot(a.x-b.x,a.y-b.y)<=limit:
                    ax,ay=(a.x-ox)*zoom,(a.y-oy)*zoom
                    bx,by=(b.x-ox)*zoom,(b.y-oy)*zoom
                    pygame.draw.line(s,(65,116,132),(ax,ay),(bx,by),max(2,int(5*zoom)))
        # Power cables visualize the active local electrical network.
        for i,a in enumerate(sim.buildings):
            if a.kind not in ("power_pole","burner_generator","solar_panel"):continue
            for b in sim.buildings[i+1:]:
                if b.kind in ("power_pole","burner_generator","solar_panel"):
                    limit=170
                else:
                    limit=170 if a.kind=="power_pole" else 105
                if math.hypot(a.x-b.x,a.y-b.y)<=limit:
                    ax,ay=(a.x-ox)*zoom,(a.y-oy)*zoom
                    bx,by=(b.x-ox)*zoom,(b.y-oy)*zoom
                    pygame.draw.line(s,(76,103,81),(ax,ay-24*zoom),(bx,by-24*zoom),max(1,int(2*zoom)))

        # Industrial structures cast shadows and expose roof/wall depth.
        for b in sorted(sim.buildings,key=lambda v:v.y):
            x,y=(b.x-ox)*zoom,(b.y-oy)*zoom
            if -100<x<s.get_width()+100 and -100<y<s.get_height()+100:
                self._building(s,b,x,y,zoom)

        # Hover inspection exposes real machine buffers and operating state.
        mx,my=pygame.mouse.get_pos()
        if mx<s.get_width()-260:
            wx,wy=ox+mx/zoom,oy+my/zoom
            nearby=[(math.hypot(b.x-wx,b.y-wy),b) for b in sim.buildings]
            nearby=[pair for pair in nearby if pair[0]<=pair[1].radius+12]
            if nearby:
                b=min(nearby,key=lambda pair:pair[0])[1]
                name={"miner":"채굴기","smelter":"제련소","refinery":"정유소","chemical_plant":"화학공장","ammo_factory":"탄약공장","research_lab":"연구소","burner_generator":"석탄 화력 발전기","power_pole":"전신주","pipe":"파이프","fluid_tank":"유체 저장 탱크","fluid_pump":"유체 펌프","water_pump":"지하수 펌프","storage_chest":"보관 상자","inserter":"투입기","turret":"기관총 포탑","cannon_turret":"대포 포탑","heavy_machine_gun":"중기관총","mortar":"박격포"}.get(b.kind,b.kind)
                inputs=list(b.input_items.items())
                outputs=list(b.output_items.items())
                fluid_in=list(b.input_fluids.items())
                fluid_out=list(b.output_fluids.items())
                def compact(entries):
                    return " · ".join(f"{k} {v:.1f}" for k,v in entries if v>0)[:62] or "없음"
                state="전력 부족" if b.power_demand and not b.powered else ("투입 대기" if not inputs and not fluid_in else ("출력 적체" if outputs or fluid_out else "가동 중"))
                box=pygame.Surface((350,148),pygame.SRCALPHA);box.fill((14,19,20,232))
                pygame.draw.rect(box,(111,132,115),(0,0,350,148),2,border_radius=7)
                box.blit(self.font.render(name+"  ·  "+state,True,(244,222,177)),(12,7))
                box.blit(self.small.render("고체 투입: "+compact(inputs),True,(191,207,191)),(12,36))
                box.blit(self.small.render("고체 출력: "+compact(outputs),True,(211,190,143)),(12,58))
                box.blit(self.small.render("유체 투입: "+compact(fluid_in),True,(135,190,207)),(12,80))
                box.blit(self.small.render("유체 출력: "+compact(fluid_out),True,(135,190,207)),(12,102))
                box.blit(self.small.render(f"내구도 {b.hp:.0f}  ·  전력 요구 {b.power_demand:.1f}  ·  공급 {b.power_output:.1f}",True,(172,185,177)),(12,124))
                s.blit(box,(18,210))

        # Contextual placement grid: visible only while a building is selected.
        if selected:
            grid_layer=pygame.Surface(s.get_size(),pygame.SRCALPHA)
            left=ox;top=oy;right=ox+(s.get_width()-260)/zoom;bottom=oy+s.get_height()/zoom
            gx0=40+math.floor((left-40)/48)*48;gy0=40+math.floor((top-40)/48)*48
            for gx in range(int(gx0),int(right)+49,48):
                sx=(gx-ox)*zoom
                pygame.draw.line(grid_layer,(205,215,190,38),(sx,0),(sx,s.get_height()),1)
            for gy in range(int(gy0),int(bottom)+49,48):
                sy=(gy-oy)*zoom
                pygame.draw.line(grid_layer,(205,215,190,38),(0,sy),(s.get_width()-260,sy),1)
            s.blit(grid_layer,(0,0))
        # Demolition preview highlights only the structure under the cursor.
        if selected=="demolish" and preview is not None:
            px,py,valid,reason,target=preview
            if valid:
                sx,sy=(px-ox)*zoom,(py-oy)*zoom
                pygame.draw.circle(s,(245,78,66),(int(sx),int(sy)),max(18,int(35*zoom)),max(3,int(3*zoom)))
                if isinstance(target,tuple):
                    belt=target[2];dx,dy=belt.vector;half=BELT_LENGTH*.46*zoom
                    pygame.draw.line(s,(245,78,66),(sx-dx*half,sy-dy*half),(sx+dx*half,sy+dy*half),max(4,int(23*zoom)))
                text=self.small.render("철거 대상 · 클릭하여 철거",True,(255,226,220))
            else:
                text=self.small.render(reason,True,(255,220,215))
            badge=pygame.Surface((text.get_width()+14,text.get_height()+8),pygame.SRCALPHA)
            badge.fill((45,20,20,225))
            mx,my=pygame.mouse.get_pos()
            tx=min(max(8,mx+18),max(8,s.get_width()-badge.get_width()-8))
            ty=min(max(205,my+18),max(205,s.get_height()-badge.get_height()-8))
            s.blit(badge,(tx,ty));s.blit(text,(tx+7,ty+4))

        # Placement ghost: uses the same snapped coordinates and validation as the actual placement.
        if selected and selected!="demolish" and preview is not None:
            px,py,valid,reason=preview
            sx,sy=(px-ox)*zoom,(py-oy)*zoom
            tint=(92,225,132) if valid else (238,82,72)
            if selected in ("conveyor","splitter","underground_belt","inserter"):
                dx,dy=((1,0),(0,1),(-1,0),(0,-1))[belt_direction%4]
                half=BELT_LENGTH*.46*zoom
                a=(sx-dx*half,sy-dy*half);b=(sx+dx*half,sy+dy*half)
                ghost=pygame.Surface(s.get_size(),pygame.SRCALPHA)
                pygame.draw.line(ghost,(*tint,90),a,b,max(10,int(20*zoom)))
                pygame.draw.line(ghost,(*tint,235),a,b,max(2,int(3*zoom)))
                for t in (-.65,-.25,.15,.55):
                    qx=sx+dx*half*t;qy=sy+dy*half*t
                    pygame.draw.line(ghost,(*tint,220),(qx-dy*7*zoom,qy+dx*7*zoom),(qx+dy*7*zoom,qy-dx*7*zoom),max(1,int(2*zoom)))
                tip=(sx+dx*half,sy+dy*half)
                left=(tip[0]-dx*12*zoom-dy*7*zoom,tip[1]-dy*12*zoom+dx*7*zoom)
                right=(tip[0]-dx*12*zoom+dy*7*zoom,tip[1]-dy*12*zoom-dx*7*zoom)
                self._poly(ghost,(*tint,235),[tip,left,right])
                s.blit(ghost,(0,0))
            else:
                ghost=pygame.Surface(s.get_size(),pygame.SRCALPHA)
                self._building(ghost,SimpleNamespace(kind=selected,direction=belt_direction),sx,sy,zoom)
                ghost.set_alpha(125 if valid else 90)
                s.blit(ghost,(0,0))
                pygame.draw.circle(s,tint,(int(sx),int(sy)),max(12,int(31*zoom)),max(2,int(2*zoom)))
            text=self.small.render(reason,True,(225,255,230) if valid else (255,220,215))
            badge=pygame.Surface((text.get_width()+14,text.get_height()+8),pygame.SRCALPHA)
            badge.fill((18,28,23,220) if valid else (45,20,20,225))
            tx=min(max(8,int(sx+18)),max(8,s.get_width()-badge.get_width()-8))
            ty=min(max(205,int(sy+18)),max(205,s.get_height()-badge.get_height()-8))
            s.blit(badge,(tx,ty))
            s.blit(text,(tx+7,ty+4))

        # Enemies use matching perspective, shadow and body highlights.
        for e in sim.enemies:
            x,y=(e.x-ox)*zoom,(e.y-oy)*zoom
            if not (-24<x<s.get_width()+24 and -24<y<s.get_height()+24): continue
            if e.target_building in sim.buildings:
                tx,ty=(e.target_building.x-ox)*zoom,(e.target_building.y-oy)*zoom
                pygame.draw.line(s,(132,67,55),(x,y),(tx,ty),max(1,int(1.5*zoom)))
            radius=max(4,int((14 if e.kind=="heavy" else 9 if e.kind=="raider" else 11)*zoom))
            body={"infantry":(183,66,49),"heavy":(93,105,116),"raider":(208,157,55)}.get(e.kind,(183,66,49))
            pygame.draw.ellipse(s,(27,30,28),(x-radius*1.25,y-radius*.35,x+radius*1.25,y+radius*.9))
            pygame.draw.ellipse(s,tuple(max(0,c-38) for c in body),(x-radius,y-radius*.85,x+radius,y+radius*.85))
            pygame.draw.ellipse(s,body,(x-radius,y-radius*1.1,x+radius,y+radius*.55))
            pygame.draw.ellipse(s,tuple(min(255,c+48) for c in body),(x-radius*.55,y-radius*.8,x+radius*.35,y-radius*.15))
            bar_w=max(10,int(30*zoom))
            max_hp={"infantry":65.0,"heavy":190.0,"raider":82.0}.get(e.kind,65.0)
            pygame.draw.rect(s,(40,30,28),(int(x-bar_w/2),int(y-radius-8),bar_w,3))
            pygame.draw.rect(s,body,(int(x-bar_w/2),int(y-radius-8),int(bar_w*max(0,e.hp)/max_hp),3))

        hud=pygame.Surface((s.get_width(),200),pygame.SRCALPHA);hud.fill((14,18,18,225));s.blit(hud,(0,0));v=sim.inventory
        lines=[f"ENDLESS FRONT | 철판 {v['iron_plate']:.0f} 구리판 {v['copper_plate']:.0f} | 기지 {sim.base_hp:.0f} | 격퇴 {sim.kills}",
        f"질산염 {v['saltpeter']:.0f} 화약 {v['gunpowder']:.1f} 기관포탄 {v['cannon_round']:.0f} 중기관총탄 {v['heavy_mg_round']:.0f} 박격포탄 {v['mortar_shell']:.0f}",
        f"물 {v['water']:.1f} · 중유 {v['heavy_fuel']:.1f} 경유 {v['diesel']:.1f} 휘발유 {v['gasoline']:.1f} | 전력 {sum(b.power_output for b in sim.buildings):.0f}/{sum(b.power_demand for b in sim.buildings if b.powered):.0f} | 연구 {len(sim.completed_research)}",
        f"산업 오염도 {sim.pollution:.1f}/{sim.pollution_threshold:.0f} | 적 탐지: "+("습격 중" if sim.raid_remaining>0 else ("습격 시작" if sim.pollution>=sim.pollution_threshold else ("주의" if sim.pollution>=sim.pollution_threshold*.75 else "미탐지"))),
        "1~9 산업·기본무기 | F1 중기관총 · F2 박격포",
        "WASD 이동 · 휠 확대 · 좌클릭 설치 · R/E/Q 또는 우클릭 컨베이어 회전 · T 연구 · ESC 취소",("병목: "+(" · ".join(sim.bottleneck_report()) if sim.bottleneck_report() else "없음")),sim.message]
        for i,line in enumerate(lines):s.blit(self.font.render(line,True,(230,232,218)),(18,5+i*24))
        if selected:s.blit(self.small.render("건설 선택: "+selected,True,(255,220,140)),(s.get_width()-220,12))
        if research_panel:
            panel=pygame.Surface((560,350),pygame.SRCALPHA);panel.fill((12,16,17,238));s.blit(panel,(s.get_width()-580,160));s.blit(self.font.render("연구 트리 (1~7 선택)",True,(245,215,150)),(s.get_width()-560,174))
            for i,(key,r) in enumerate(RESEARCH.items()):
                done=key in sim.completed_research;ready=all(p in sim.completed_research for p in r.prerequisites);status="완료" if done else ("가능" if ready else "잠김")
                s.blit(self.small.render(f"{i+1}. {r.name} [{status}] 연구자료 {r.cost.get('research_data',0)}",True,(150,225,155) if done else (225,225,210)),(s.get_width()-560,210+i*38))

    def draw_build_panel(self,sim,selected,direction,buildings):
        s=self.screen;w=s.get_width();h=s.get_height();x=w-260
        panel=pygame.Surface((260,h),pygame.SRCALPHA);panel.fill((15,20,21,238));s.blit(panel,(x,0))
        pygame.draw.line(s,(105,119,108),(x,0),(x,h),2)
        s.blit(self.font.render("건설",True,(245,222,174)),(x+16,16))
        s.blit(self.small.render("건물을 선택하면 배치 그리드가 표시됩니다",True,(177,190,174)),(x+16,48))
        for i,(kind,name,cost) in enumerate(buildings):
            y=92+i*23;unlocked=kind in sim.unlocked;active=kind==selected
            rect=pygame.Rect(x+10,y,240,21)
            bg=(67,83,68) if active else ((39,49,45) if unlocked else (28,32,32))
            pygame.draw.rect(s,bg,rect,border_radius=5)
            if active: pygame.draw.rect(s,(145,204,139),rect,2,border_radius=5)
            status=("무료" if cost==0 else f"철판 {cost}") if unlocked else "연구 잠김"
            col=(235,237,222) if unlocked else (112,119,112)
            s.blit(self.small.render(name,True,col),(x+18,y+4))
            label=self.small.render(status,True,(159,207,153) if unlocked else (190,120,105))
            s.blit(label,(x+248-label.get_width(),y+4))
        if selected in ("conveyor","splitter","underground_belt","inserter"):
            pygame.draw.rect(s,(65,82,72),(x+12,600,236,40),border_radius=5)
            orient="세로 방향 ↑" if direction%2 else "가로 방향 →"
            s.blit(self.small.render("방향 회전  ·  "+orient,True,(240,224,180)),(x+22,613))
        pygame.draw.rect(s,(75,53,48),(x+12,650,236,38),border_radius=5)
        s.blit(self.small.render("선택 취소",True,(245,211,197)),(x+95,662))
        demolish_bg=(112,48,42) if selected=="demolish" else (72,43,39)
        pygame.draw.rect(s,demolish_bg,(x+12,700,236,40),border_radius=5)
        if selected=="demolish": pygame.draw.rect(s,(255,145,120),(x+12,700,236,40),2,border_radius=5)
        s.blit(self.small.render("철거 모드" if selected=="demolish" else "철거",True,(255,220,210)),(x+105,713))
        s.blit(self.small.render("좌클릭 설치/철거 · 우클릭 취소",True,(151,165,153)),(x+18,h-28))