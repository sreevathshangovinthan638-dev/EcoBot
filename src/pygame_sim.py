import os
import pygame as pg
from .world import World
from .waste_classifier import NAMES

def run(headless=False,algo='A*',items=None,source='scripted'):
    from .run_stats import save
    if headless: os.environ['SDL_VIDEODRIVER']='dummy'
    pg.display.init()
    pg.font.init()
    screen=pg.display.set_mode((1100,700))
    pg.display.set_caption('EcoBot | Virtual sorting lab')
    palette=['#47cfad','#76bafe','#efb755','#be9aff','#ee879f']
    fonts={s:pg.font.SysFont('segoeui',s,bold=s>=22) for s in [14,16,18,22,28]}
    def label(x,y,text,size=16,color='#e4edf8'):
        screen.blit(fonts[size].render(str(text),True,color),(x,y))
    def xy(p): return 53+40*p[0],119+40*p[1]
    w=World(algo,items,db='logs/world.db' if items is None else 'logs/ai_world.db')
    paused=False
    last_snapshot=None
    w.planners={algo}
    clock=pg.time.Clock()
    try:
        while True:
            for e in pg.event.get():
                if e.type==pg.QUIT or (e.type==pg.KEYDOWN and e.key==pg.K_ESCAPE): return
                if e.type==pg.KEYDOWN:
                    if e.key==pg.K_SPACE: paused=not paused
                    if e.key==pg.K_r: w.energy=100
                    if e.key==pg.K_a: w.algo='Dijkstra' if w.algo=='A*' else 'A*'
                    if e.key==pg.K_b: w.fill=dict.fromkeys(NAMES,0)
                if e.type==pg.MOUSEBUTTONDOWN:
                    p=((e.pos[0]-33)//40,(e.pos[1]-99)//40)
                    if 0<=p[0]<18 and 0<=p[1]<13 and p not in [w.pos,w.moving,*w.bins.values(),*(t[0] for t in w.items)]:
                        w.walls.symmetric_difference_update({p})
            if not paused: w.step()
            w.planners.add(w.algo)
            snapshot=(w.done,w.failed,w.algo,len(w.items))
            if snapshot!=last_snapshot:
                save(w,source)
                last_snapshot=snapshot
            screen.fill('#101d2c')
            label(34,22,'EcoBot   /   Virtual sorting lab',28)
            label(35,62,'SIMULATION     '+('SCRIPTED TARGETS' if items is None else 'MODEL TARGETS')+'     /     '+w.algo,14,'#6bdec6')
            for x in range(18):
                for y in range(13):
                    p=x,y
                    a,b=xy(p)
                    pg.draw.rect(screen,'#48586c' if p in w.walls else '#1c3044',(a-18,b-18,36,36),border_radius=5)
            if len(w.path)>1: pg.draw.lines(screen,'#679497',False,list(map(xy,w.path)),3)
            for p,k,c in w.items[int(w.carry):]:
                pg.draw.circle(screen,palette[NAMES.index(k)],xy(p),10)
            for i,k in enumerate(NAMES):
                a,b=xy(w.bins[k])
                pg.draw.rect(screen,palette[i],(a-15,b-15,30,30),3,border_radius=6)
                label(a-5,b-11,i+1)
                label(795,306+i*49,f'{i+1}    {k.title()}     {w.fill[k]}%',16,palette[i])
                pg.draw.rect(screen,'#304359',(795,333+i*49,242,6))
                pg.draw.rect(screen,palette[i],(795,333+i*49,int(w.fill[k]*2.42),6))
            pg.draw.circle(screen,'#fc675f',xy(w.moving),14)
            pg.draw.circle(screen,'#e9f6ff',xy(w.pos),16)
            pg.draw.circle(screen,palette[NAMES.index(w.items[0][1])] if w.carry else '#205074',xy(w.pos),9)
            label(795,101,'Paused' if paused else w.status,18,'#6bdec6')
            label(795,145,f'Battery     {w.energy:.1f}%',22)
            label(795,192,f'Sorted  {w.done}     Rejected  {w.failed}')
            label(795,225,f'Nodes expanded   {w.expanded}')
            label(795,266,'COMPARTMENTS',14,'#a9bace')
            label(795,580,'Pending   '+str(len(w.items)),16)
            label(795,605,'Source   '+source,14)
            label(35,645,'Space   Pause       A   Switch planner       Click   Toggle wall       R   Recharge       B   Empty bins       Esc   Exit')
            pg.display.flip()
            if headless:
                if w.tick==6: pg.image.save(screen,'results/world.png')
                if not w.items or w.tick>500 or w.energy<=15:
                    print(w.algo,w.done,w.failed,w.tick,w.expanded)
                    return w
            else: clock.tick(7)
    finally:
        pg.quit()
        save(w,source)



