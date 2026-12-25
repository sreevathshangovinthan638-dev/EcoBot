"""Audit the retained centres in an existing replay. This is not an IoU metric."""
from pathlib import Path
import csv,json,sqlite3,tempfile
from contextlib import closing
from collections import Counter
from .world import World
from .studio_data import grid
from .waste_classifier import NAMES

def reference(x,y,boxes):
    matches=[(i,label) for i,(label,cx,cy,w,h) in enumerate(boxes)
             if abs(x-cx)<=w/2 and abs(y-cy)<=h/2]
    if not matches:return None,'outside'
    if len(matches)>1:return None,'ambiguous'
    return matches[0]

def audit():
    records=json.loads(Path('results/replay_baseline_10.json').read_text())
    expected={p.name for p in Path('dataset/images/val').glob('*.jpg')}
    if not (len(records)==len(expected)==225 and {r['image'] for r in records}==expected):
        raise ValueError('Full validation replay required')
    rows=[]
    with tempfile.TemporaryDirectory(dir='logs') as temp:
        path=Path(temp)/'audit.db'
        for r in records:
            labels=[]
            for line in Path('dataset/labels/val',Path(r['image']).stem+'.txt').read_text().splitlines():
                cls,*coords=line.split()
                labels.append((NAMES[int(cls)],*map(float,coords)))
            selected=sorted([b for b in r['detections'] if b['confidence']>.75],key=lambda b:-b['confidence'])
            if not selected:continue
            used=set()
            items=grid([(*b['centre'],b['label'],b['confidence']) for b in selected])
            w=World(items=items,db=path)
            destinations=[]
            for _ in range(250):
                if not w.items or w.energy<=15:break
                done=w.done
                w.step()
                if w.done>done:
                    destinations.append(next(k for k,v in w.bins.items() if v==w.pos))
                elif len(destinations)<w.done+w.failed:destinations.append('rejected')
            for i,b in enumerate(selected):
                idx,material=reference(*b['centre'],labels)
                dest=destinations[i] if i<len(destinations) else 'incomplete'
                result=material if idx is None else ('duplicate' if idx in used else 'agree' if material==dest else 'disagree')
                if idx is not None:used.add(idx)
                rows.append(dict(image=r['image'],score=b['confidence'],prediction=b['label'],virtual_bin=dest,reference=material,centre_check=result))
    with open('results/routing_audit.csv','w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=['image','score','prediction','virtual_bin','reference','centre_check'])
        out.writeheader();out.writerows(rows)
    print(len(records),'validation photos,',len(rows),'accepted proposals',Counter(r['centre_check'] for r in rows))
    return rows
if __name__=='__main__': audit()
