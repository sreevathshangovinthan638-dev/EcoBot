"""Desktop queries, independent of the GUI and YOLO runtime."""
import csv, sqlite3, json, tempfile
from contextlib import closing
from pathlib import Path
from .world import World
from .waste_classifier import NAMES

SETTINGS=Path('logs/studio.json')
def options():
    defaults=dict(model='baseline_10',speed=200,threshold=75,camera=0,planner='A*')
    try:
        saved=json.loads(SETTINGS.read_text())
        for k,vals in dict(speed=[100,200,350,500],threshold=list(range(0,100)),camera=list(range(5)),planner=['A*','Dijkstra'],model=models()).items():
            if saved.get(k) in vals: defaults[k]=saved[k]
    except (ValueError,OSError,AttributeError): pass
    return defaults

def models():
    return sorted(p.parents[1].name for p in Path('models').glob('*/weights/best.pt'))

def records(origin='All'):
    events=[]
    for db,source in [('world','Scripted'),('ai_world','AI simulation'),('events','Scenarios')]:
        path=Path('logs')/(db+'.db')
        if not path.exists(): continue
        with closing(sqlite3.connect(path)) as con:
            con.row_factory=sqlite3.Row
            tables={r[0] for r in con.execute("select name from sqlite_master where type='table'")}
            if 'events' not in tables: continue
            names=dict(con.execute('select id,source from sessions')) if 'sessions' in tables else {}
            for row in con.execute('select * from events order by rowid desc'):
                r=dict(row)
                r['source']='Camera' if row['mode']=='camera' else source
                r['model']=names.get(row['id'][:32],'')
                if origin in ('All',r['source']): events.append(r)
    return sorted(events,key=lambda r:(r['date'],r['time']),reverse=True)

def compare():
    rows=[]
    with tempfile.TemporaryDirectory(dir='logs') as tmp:
        for planner in ('A*','Dijkstra'):
            w=World(planner,db=Path(tmp)/'compare.db')
            for _ in range(250):
                if not w.items: break
                w.step()
                if w.pos in w.walls|{w.moving}:raise ValueError('Collision')
            rows.append([planner,w.expanded,w.tick,w.done,w.failed,round(w.energy,2)])
    return rows

def history(name):
    path=Path('models',name,'results.csv')
    if not path.exists():return []
    with path.open(encoding='utf-8-sig') as f:
        return [r for r in csv.DictReader(f) if r.get('metrics/mAP50-95(B)') and all(r.values())]

def infer(frame,model,name,tracker=None):
    from .image_quality import quality
    if tracker is not None:
        from .live_quality import prepare
        frame,usable,state=prepare(frame)
        if not usable:return frame,[],state
    else:
        state=quality(frame)
        if state!='ok':return frame,[],state
    method=model.predict if tracker is None else model.track
    extra={} if tracker is None else dict(persist=True,tracker='bytetrack.yaml',conf=.25)
    pred=method(frame,**extra,imgsz=320 if name in ('verify3','smoke') else 416,device='cpu',
            agnostic_nms=True,iou=.5,verbose=False)[0]
    boxes=[]
    for box in pred.boxes:
        x,y=box.xywhn[0,:2].tolist()
        k=pred.names[int(box.cls.item())]
        if k not in NAMES: raise ValueError('Wrong material classes')
        boxes.append((x,y,k,float(box.conf.item())))
        if tracker is not None and box.id is not None:
            tracker(int(box.id.item()),x,y,k,float(box.conf.item()))
    return pred.plot(),boxes,state

def grid(boxes):
    result=[]
    for x,y,k,c in boxes:
        i,j=1+round(14*x),1+round(10*y)
        if i in (5,12): i-=1
        result.append(((i,j),k,c))
    return result

