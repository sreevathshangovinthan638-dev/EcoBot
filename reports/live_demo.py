"""Explicit live-only preview. Save no frames. Stop after 75 seconds or an accepted detection."""
from pathlib import Path
import sys,time
from collections import Counter
sys.path.insert(0,str(Path.cwd()))
from src.studio import Studio
app=Studio()
app.model.set('baseline_10')
app.cfg.update(speed=300,threshold=75)
app.show('camera')
app.lift()
app.attributes('-topmost',True)
app.after(1600,lambda:app.attributes('-topmost',False))
counts=Counter()
present=app.present
def observe(im,boxes,q,source,name):
    counts['frames']+=1
    if 'Detection active' in q:counts['usable']+=1
    if boxes:
        counts['boxes']+=len(boxes)
        print('predictions',[(k,round(c,3)) for x,y,k,c in boxes],flush=True)
    if counts['frames']%20==1: print(dict(counts),q,flush=True)
    present(im,boxes,q,source,name)
app.present=observe
def end():
    if app.page=='camera' and not app.stop.is_set():
        app.halt()
        app.note.configure(text='Live trial ended. No stable detection above 75%. Retry with Live auto-collect.')
    print('Finished',counts,flush=True)
    if app.kind=='ai':
        print('Virtual world',app.source,app.world.done,app.world.failed,flush=True)
app.after(250,app.auto_start)
app.after(75000,end)
app.mainloop()
