from uuid import uuid4
from .planning import plan
from .data_logger import record
from .waste_classifier import NAMES

class World:
    def __init__(self,algo='A*',items=None,db='logs/world.db'):
        self.threshold=.75
        self.algo=algo
        self.pos=(1,6)
        self.bins={k:(17,2+i*2) for i,k in enumerate(NAMES)}
        self.fill=dict.fromkeys(NAMES,0)
        self.walls={(5,y) for y in range(2,10) if y!=5}|{(12,y) for y in range(3,12) if y!=9}
        self.moving=(8,1)
        self.items=list(items) if items is not None else list(zip([(3,2),(10,3),(14,6),(3,10),(8,11),(9,7)],NAMES+['plastic'],[.91,.86,.97,.88,.95,.41]))
        self.carry=False
        self.path=[]
        self.energy=100
        self.tick=self.done=self.failed=self.expanded=self.start=0
        self.status='Ready'
        self.db=db
        self.run=uuid4().hex
    def finish(self,reason):
        (x,y),k,c=self.items.pop(0)
        if reason: self.failed+=1
        else:
            self.done+=1
            self.fill[k]+=10
        record(f'{self.run}-{self.done+self.failed}',k,c,x/17,y/12,'failed' if reason else 'collected',
               (self.tick-self.start)*.15,round(self.energy,2),self.fill[k],reason,db=self.db)
        self.carry=False
        self.path=[]
        self.status=reason or 'Sorted '+k
        self.start=self.tick
    def step(self):
        if not self.items:
            self.status='Complete'
            return
        if self.energy<=15:
            self.status='Low battery - R to charge'
            self.path=[]
            return
        self.tick+=1
        target,k,c=self.items[0]
        if not self.threshold<c<=1: return self.finish('Low confidence')
        if self.fill[k]>=90: return self.finish('Full bin')
        y=1+abs((self.tick//2)%20-10)
        if (8,y)!=self.pos and (8,y) not in self.walls: self.moving=(8,y)
        goal=self.bins[k] if self.carry else target
        self.path,n=plan(self.pos,goal,self.walls|{self.moving},self.algo)
        self.expanded+=n
        if not self.path:
            self.status='Blocked - waiting'
            return
        self.energy-=.32
        if len(self.path)>1:
            self.pos=self.path[1]
            self.status=('Deliver ' if self.carry else 'Approach ')+k
        elif self.carry: self.finish('')
        else:
            self.carry=True
            self.status='Gripped '+k
