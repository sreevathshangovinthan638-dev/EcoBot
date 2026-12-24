"""Integration check of the desktop event loop. Runs only when invoked explicitly."""
import runpy,sys,threading,time
from pathlib import Path
import pygame as pg
sys.path.insert(0,str(Path.cwd()))
sys.argv=['main.py','world']
states=[]
def exercise():
    for _ in range(200):
        if pg.display.get_init() and pg.display.get_surface() is not None: break
        time.sleep(.05)
    time.sleep(.7)
    states.append(pg.display.get_driver())
    for key in [pg.K_SPACE,pg.K_a,pg.K_r,pg.K_b,pg.K_SPACE]:
        pg.event.post(pg.event.Event(pg.KEYDOWN,key=key))
        time.sleep(.3)
    pg.image.save(pg.display.get_surface(),'results/screenshots/desktop.png')
    pg.event.post(pg.event.Event(pg.KEYDOWN,key=pg.K_n))
    time.sleep(.5)
    pg.event.post(pg.event.Event(pg.KEYDOWN,key=pg.K_ESCAPE))
if __name__=='__main__':
    t=threading.Thread(target=exercise,daemon=True)
    t.start()
    runpy.run_path('main.py',run_name='__main__')
    t.join(5)
    assert states and not pg.display.get_init()
    print('Pygame display and clean exit',states)
