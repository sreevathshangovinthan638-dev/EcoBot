"""Pygame rendering only. World owns all decisions and recorded statistics."""
import pygame as pg
from pathlib import Path
from .waste_classifier import NAMES
COLORS=['#4edab0','#7bbcff','#f7bc67','#c39cff','#f48fa9']
FG='#eff6fc'
MUTED='#aac0d2'
DARK='#101e2d'
GREEN='#62e6bc'
def xy(p): return 53+40*p[0],119+40*p[1]

class Display:
    def __init__(self,screen,source):
        self.screen=screen
        self.source=source
        self.fonts={}
    def label(self,x,y,value,size=16,color=FG,bold=False,right=False):
        key=(size,bold)
        if key not in self.fonts: self.fonts[key]=pg.font.SysFont('segoeui',size,bold=bold)
        surface=self.fonts[key].render(str(value),True,color)
        self.screen.blit(surface,(x-surface.get_width() if right else x,y))
    def rect(self,color,x,y,w,h,r=6):
        if w>0: pg.draw.rect(self.screen,color,(x,y,w,h),border_radius=r)
    def item(self,p,k,confidence):
        x,y=xy(p)
        color=COLORS[NAMES.index(k)]
        if k=='plastic':
            self.rect(color,x-7,y-9,14,21,4)
            self.rect(color,x-4,y-13,8,6,1)
            self.rect(DARK,x-5,y-3,10,7,2)
        if k=='metal':
            self.rect(color,x-8,y-11,16,22,4)
            for offset in [-8,6]: self.rect(DARK,x-6,y+offset,12,2,0)
        if k=='paper':
            self.rect(color,x-9,y-11,18,22,2)
            for j in range(3): self.rect(DARK,x-6,y-6+5*j,10,2,0)
        if k=='cardboard':
            pg.draw.polygon(self.screen,color,[(x,y-12),(x+12,y-6),(x+12,y+6),(x,y+12),(x-12,y+6),(x-12,y-6)])
            pg.draw.lines(self.screen,DARK,False,[(x-11,y-6),(x,y),(x+11,y-6)],2)
            pg.draw.line(self.screen,DARK,(x,y),(x,y+11),2)
        if k=='other':
            pg.draw.circle(self.screen,color,(x,y),12)
            self.label(x-4,y-11,'?',16,DARK,True)
        if confidence<=.75: pg.draw.circle(self.screen,'#fc705e',(x+11,y-11),5)
    def render(self,w,paused):
        s=self.screen
        s.fill('#0c1926')
        self.rect('#132839',773,23,303,598,17)
        self.label(32,15,'EcoBot',32,FG,True)
        self.label(164,29,'AUTONOMOUS SORTING   /   SIMULATION',14,MUTED,True)
        self.label(34,64,'Planner   '+w.algo,15,GREEN,True)
        self.label(212,64,'Expanded   '+str(w.expanded),15,MUTED)
        self.label(409,64,'Tick   '+str(w.tick),15,MUTED)
        self.label(745,64,'Source   '+self.source,15,MUTED,right=True)
        for i in range(18):
            for j in range(13):
                x,y=xy((i,j))
                self.rect('#1a3042',x-19,y-19,38,38,5)
                if (i,j) in w.walls:
                    self.rect('#40586c',x-17,y-17,34,34)
                    self.rect('#526c80',x-14,y-14,28,4)
        if len(w.path)>1:
            pg.draw.lines(s,'#509e94',False,list(map(xy,w.path)),3)
            for p in w.path[1:]: pg.draw.circle(s,'#99e6cf',xy(p),4)
        for p,k,c in w.items[int(w.carry):]: self.item(p,k,c)
        for i,k in enumerate(NAMES):
            a,b=xy(w.bins[k])
            self.rect(COLORS[i],a-13,b-11,26,25,4)
            self.rect(COLORS[i],a-16,b-15,32,4,2)
            self.label(a-5,b-10,i+1,15,DARK,True)
            y=318+i*48
            self.label(797,y,f'{i+1}    {k.title()}',16,COLORS[i],True)
            self.label(1052,y,str(w.fill[k])+'%',16,FG,right=True)
            self.rect('#31495e',797,y+26,255,6)
            self.rect(COLORS[i],797,y+26,round(w.fill[k]*2.55),6)
        x,y=xy(w.moving)
        pg.draw.polygon(s,'#ff825f',[(x,y-15),(x+16,y+12),(x-16,y+12)])
        self.label(x-3,y-11,'!',16,DARK,True)
        x,y=xy(w.pos)
        for a in [-18,12]: self.rect('#899fb1',x+a,y-10,6,22)
        self.rect(FG,x-14,y-15,28,30,8)
        self.rect('#15415a',x-11,y-11,22,12,4)
        for a in [-5,5]: pg.draw.circle(s,GREEN,(x+a,y-5),2)
        self.rect(COLORS[NAMES.index(w.items[0][1])] if w.carry else '#487588',x-8,y+5,16,6,3)
        self.label(797,43,'ROBOT STATUS',13,MUTED,True)
        self.label(797,66,'Paused' if paused else w.status,18,GREEN,True)
        detail='No pending targets'
        if w.items:
            _,kind,conf=w.items[0]
            detail=f'Next   {kind.title()}   /   {conf:.1%}'
        self.label(797,98,detail,15,MUTED)
        self.label(797,140,'Battery',16,FG,True)
        self.label(1052,140,f'{w.energy:.1f}%',16,FG,right=True)
        self.rect('#31495e',797,169,255,9)
        self.rect(GREEN if w.energy>20 else '#ff825f',797,169,round(w.energy*2.55),9)
        for i,(title,value) in enumerate([('Sorted',w.done),('Rejected',w.failed),('Pending',len(w.items))]):
            self.label(797+90*i,203,value,26,FG,True)
            self.label(797+90*i,238,title,14,MUTED)
        self.label(797,282,'COMPARTMENTS',13,MUTED,True)
        self.label(797,572,'Collect above 75% confidence',15,MUTED)
        self.label(34,637,'SPACE  Pause     A  Planner     Click  Wall     R  Recharge     B  Empty bins     N  Restart     S  Screenshot     ESC  Exit',15,FG,True)
        self.label(34,668,'Red triangle = moving obstacle      /      Red dot = low confidence      /      All movement and bin levels are simulated',14,MUTED)
        pg.display.flip()
    def capture(self,name):
        p=Path('results/screenshots')
        p.mkdir(exist_ok=True)
        pg.image.save(self.screen,str(p/(name+'.png')))
