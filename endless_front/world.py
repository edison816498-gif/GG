import math,random
from dataclasses import dataclass
from .config import WORLD_W,WORLD_H
@dataclass
class Deposit:
    x:float
    y:float
    radius:float
    amount:int
    kind:str="iron"
class World:
    def __init__(self,seed=41):
        rng=random.Random(seed);self.deposits=[]
        groups=[
          ("iron",[(520,520),(2550,570),(650,1830),(2500,1840),(1600,420)],22,145,205,500,1100),
          ("copper",[(350,1120),(2860,1190),(1550,2150)],18,130,185,420,900),
          ("saltpeter",[(1050,350),(2150,2050)],16,110,155,300,650),
          ("oil",[(850,1250),(2350,900)],12,95,135,600,1200),
          ("coal",[(400,1750),(2800,1750)],14,120,165,500,950),
          ("sulfur",[(1200,2050),(2050,350)],12,100,145,250,600),
          ("water",[(720,1450),(2250,1450)],14,120,170,10000,18000)]
        for kind,centers,count,rmin,rmax,amin,amax in groups:
            for cx,cy in centers:
                radius=rng.randint(rmin,rmax)
                for _ in range(count):
                    a=rng.random()*math.tau;d=rng.random()**.65*radius
                    x=max(90,min(WORLD_W-90,cx+math.cos(a)*d));y=max(90,min(WORLD_H-90,cy+math.sin(a)*d))
                    self.deposits.append(Deposit(x,y,rng.randint(25,48),rng.randint(amin,amax),kind))
        self.decor=[(rng.randint(30,WORLD_W-30),rng.randint(30,WORLD_H-30),rng.choice(["grass","rock","scrub"])) for _ in range(360)]
