"""Paired simulated layouts, no image data and no detector inference."""
import csv,random,sys,sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.world import World
from src.planning import plan
def benchmark():
    rows=[]
    with TemporaryDirectory(dir='results') as temp:
        for seed in range(30):
            rng=random.Random(seed)
            proto=World()
            fixed={proto.pos,*proto.bins.values(),*(t[0] for t in proto.items)}
            candidates=[(i,j) for i in range(18) for j in range(13) if i!=8 and (i,j) not in fixed|proto.walls]
            for _ in range(1000):
                extra=set(rng.sample(candidates,20))
                if all(plan(proto.pos,t,proto.walls|extra)[0] for t in fixed): break
            else: raise ValueError('No connected map')
            for algo in ('A*','Dijkstra'):
                w=World(algo,db=Path(temp)/'trials.db')
                w.walls.update(extra)
                moves=0
                while w.items and w.tick<250 and w.energy>15:
                    previous=w.pos
                    w.step()
                    assert w.pos not in w.walls|{w.moving}
                    moves+=int(w.pos!=previous)
                rows.append([seed,algo,w.tick,w.expanded,moves,w.done,w.failed,len(w.items),round(w.energy,2)])
    with open('results/planner_trials.csv','w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['seed','planner','ticks','expanded','moves','sorted','rejected','remaining','battery'])
        writer.writerows(rows)
    for sub in (rows[::2],rows[1::2]):
        print(sub[0][1], [sum(x)/30 for x in list(zip(*sub))[2:]])
    print('fewer expansions',sum(a[3]<b[3] for a,b in zip(rows[::2],rows[1::2])))
    print('equal ticks',sum(a[2]==b[2] for a,b in zip(rows[::2],rows[1::2])))
if __name__=='__main__': benchmark()
