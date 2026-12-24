"""Animated top-down sorting floor for the local desktop application."""
import tkinter as tk
from .waste_classifier import NAMES
PALETTE=['#19b892','#5ca9ee','#eaa146','#8c82de','#e87992']

class Floor(tk.Canvas):
    def __init__(self,parent,world):
        super().__init__(parent,bg='#e8f1ef',bd=0,highlightthickness=0,width=420,height=290)
        self.world=world
        self.bind('<Configure>',lambda e:self.draw())
        self.bind('<Button-1>',self.toggle)
        self.previous=world.pos
        self.last_obstacle=world.moving
        self.fraction=1
    def toggle(self,e):
        if not hasattr(self,'tile'): return
        w=self.world
        cell=(round((e.x-self.x0)/self.tile),round((e.y-self.y0)/self.tile))
        if 0<=cell[0]<18 and 0<=cell[1]<13 and cell not in [w.pos,w.moving,*w.bins.values(),*(t[0] for t in w.items)]:
            w.walls.symmetric_difference_update({cell})
            w.path=[]
            self.draw()
    def draw(self):
        self.delete('all')
        w=self.world
        W,H=self.winfo_width(),self.winfo_height()
        if min(W,H)<100:return
        s=self.tile=min((W-90)/18,(H-16)/13)
        self.x0=(W-17*s-76)/2
        self.y0=(H-12*s)/2
        def pos(p):return self.x0+p[0]*s,self.y0+p[1]*s
        def mix(a,b):return pos(tuple(x+(y-x)*self.fraction for x,y in zip(a,b)))
        def rect(x,y,a,b,c):
            self.create_rectangle(x-a*s,y-b*s,x+a*s,y+b*s,fill=c,outline='')
        def oval(x,y,a,b,c):
            self.create_oval(x-a*s,y-b*s,x+a*s,y+b*s,fill=c,outline='')
        def line(x,y,points,color,width=2):
            self.create_line(*[v for i,j in points for v in (x+i*s,y+j*s)],fill=color,width=width,capstyle='round',joinstyle='round')
        for i in range(18):
            for j in range(13):
                x,y=pos((i,j))
                oval(x,y,.032,.032,'#b8d1cb')
                if (i,j) in w.walls:
                    rect(x,y,.46,.47,'#617d83')
                    rect(x,y-.075*s,.46,.39,'#8fa7ac')
                    line(x,y,[(-.3,-.28),(.26,-.28)],'#c1d1d3')
        if w.path and len(w.path)>1:
            self.create_line(*[v for p in w.path for v in pos(p)],width=3,fill='#13a481',dash=(6,4),arrow=tk.LAST)
        for i,k in enumerate(NAMES):
            x,y=pos(w.bins[k])
            c=PALETTE[i]
            rect(x,y,.34,.4,c)
            rect(x,y-.34*s,.41,.09,'#23434a')
            for a in (-.12,.12): rect(x+s*a,y+.07*s,.03,.2,'#ffffff')
            self.create_text(x+.58*s,y,text=k.title(),anchor='w',fill='#284648',font=('Segoe UI',9,'bold'))
        for p,k,score in w.items[int(w.carry):]:
            x,y=pos(p)
            oval(x,y+.34*s,.34,.09,'#c0d4cf')
            if k=='plastic':
                rect(x,y-.27*s,.12,.12,'#138b79')
                oval(x,y-.09*s,.22,.19,'#18b997')
                rect(x,y+.1*s,.22,.23,'#18b997')
                rect(x,y+.06*s,.22,.08,'#d4fff0')
                rect(x-.11*s,y+.22*s,.03,.07,'#87e3cc')
            elif k=='paper':
                rect(x,y,.28,.35,'#5ca9ee')
                rect(x-.03*s,y-.025*s,.23,.3,'#ffffff')
                for j in (-.17,-.04,.09,.22):line(x,y,[(-.19,j),(.12,j)],'#528ccb',1)
            elif k=='cardboard':
                self.create_polygon(*[v for a,b in [(0,-.4),(.39,-.21),(.39,.2),(0,.41),(-.39,.2),(-.39,-.21)] for v in (x+a*s,y+b*s)],fill='#e7a456',outline='#a56832')
                line(x,y,[(-.38,-.2),(0,0),(.38,-.2)],'#925227')
                line(x,y,[(0,0),(0,.38)],'#925227')
                line(x,y,[(-.18,-.3),(.19,-.1)],'#ffe1a0',3)
            elif k=='metal':
                oval(x,y+.26*s,.24,.095,'#605698')
                rect(x,y,.24,.27,'#897bcc')
                rect(x-.12*s,y,.047,.25,'#c6bdf6')
                oval(x,y-.27*s,.25,.09,'#d3ccf9')
                oval(x,y-.27*s,.1,.045,'#51477a')
            else:
                oval(x,y+.09*s,.32,.28,'#de6987')
                line(x,y,[(-.14,-.31),(0,-.17),(.11,-.33)],'#a34061',4)
                line(x,y,[(-.13,-.02),(-.18,.13)],'#ffb4c8',3)
            if score<=w.threshold:oval(x+.35*s,y-.32*s,.09,.09,'#c8343d')
        x,y=mix(self.last_obstacle,w.moving)
        rect(x,y+.32*s,.42,.07,'#9e4330')
        self.create_polygon(x-.32*s,y+.29*s,x,y-.43*s,x+.32*s,y+.29*s,fill='#fa7543')
        rect(x,y+.06*s,.19,.06,'#ffffff')
        x,y=mix(self.previous,w.pos)
        oval(x,y+.33*s,.46,.15,'#afc8c6')
        for direction in (-1,1):
            rect(x+direction*.38*s,y,.105,.3,'#213942')
            for j in (-.2,0,.2):rect(x+direction*.38*s,y+j*s,.09,.025,'#789197')
        oval(x,y,.4,.45,'#07675c')
        oval(x,y-.06*s,.36,.38,'#f8ffff')
        rect(x,y-.1*s,.28,.16,'#163a44')
        for i in (-1,1):
            oval(x+i*.13*s,y-.1*s,.054,.065,'#51ffcb')
            reach=.45+(.32*(1-self.fraction) if w.status.startswith(('Gripped','Sorted')) else 0)
            line(x,y,[(i*.24,.2),(i*.26,reach),(i*.13,reach)],'#0a6558',3)
        if w.carry:oval(x,y+.35*s,.17,.16,PALETTE[NAMES.index(w.items[0][1])])
