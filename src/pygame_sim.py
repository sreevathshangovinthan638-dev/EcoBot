import os
from datetime import datetime
import pygame as pg
from .world import World
from .waste_classifier import NAMES
from .desktop import Display
from .run_stats import save

def run(headless=False,algo='A*',items=None,source='scripted'):
    previous=os.environ.get('SDL_VIDEODRIVER')
    if headless: os.environ['SDL_VIDEODRIVER']='dummy'
    pg.display.init()
    pg.font.init()
    screen=pg.display.set_mode((1100,700))
    pg.display.set_caption('EcoBot | Virtual sorting lab')
    ui=Display(screen,source)
    def start(planner):
        w=World(planner,items,db='logs/world.db' if items is None else 'logs/ai_world.db')
        w.planners={planner}
        return w
    w=start(algo)
    paused=False
    last_snapshot=None
    clock=pg.time.Clock()
    prefix=source+'_'+algo.replace('*','star')
    try:
        while True:
            for e in pg.event.get():
                if e.type==pg.QUIT or (e.type==pg.KEYDOWN and e.key==pg.K_ESCAPE): return
                if e.type==pg.KEYDOWN:
                    if e.key==pg.K_SPACE: paused=not paused
                    if e.key==pg.K_r: w.energy=100
                    if e.key==pg.K_a: w.algo='Dijkstra' if w.algo=='A*' else 'A*'
                    if e.key==pg.K_b: w.fill=dict.fromkeys(NAMES,0)
                    if e.key==pg.K_s: ui.capture(datetime.now().strftime('%Y%m%d_%H%M%S'))
                    if e.key==pg.K_n:
                        save(w,source)
                        w=start(w.algo)
                        paused=False
                        last_snapshot=None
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
            ui.render(w,paused)
            if headless:
                if w.tick in [6,16,60]: ui.capture(prefix+'_'+str(w.tick))
                if w.tick==6: pg.image.save(screen,'results/world.png')
                if not w.items or w.tick>500 or w.energy<=15:
                    if not w.items: w.status='Complete'
                    ui.render(w,False)
                    ui.capture(prefix+'_end')
                    print(w.algo,w.done,w.failed,w.tick,w.expanded)
                    return w
            else: clock.tick(7)
    finally:
        pg.quit()
        save(w,source)
        if headless:
            if previous is None: os.environ.pop('SDL_VIDEODRIVER',None)
            else: os.environ['SDL_VIDEODRIVER']=previous
