from uuid import uuid4
from .robot_control import decide,Link
from .waste_segregation import compartment
from .data_logger import record
from .waste_classifier import NAMES

class VirtualPort:
    def write(self,p):
        seq,cmd=p.decode().split()
        self.reply=f'{seq} SAFE\n'.encode() if cmd in ['STATUS','STOP','ESTOP'] else b''
    def readline(self): return self.reply

def run(db='logs/events.db'):
    link=Link(VirtualPort())
    fill=dict.fromkeys(NAMES,0)
    battery=85
    for i,cat in enumerate(NAMES+['plastic']*5):
        x=.25 if i%2 else .75
        distance=15 if i==5 else 60
        if i==6: fill[cat]=95
        if i==7: fill[cat]=30
        if i==9: battery=10
        conf=.4 if i==7 else .92
        trace=[]
        for tick in range(30):
            link.send('STATUS')
            action,reason=decide(cat,conf,x,distance,battery,fill[cat],.75,i==8)
            trace.append(action)
            if action=='STOP':
                link.send('ESTOP' if i==8 else 'STOP')
                break
            battery-=.25
            if action=='LEFT': x+=.1
            if action=='RIGHT': x-=.1
            if action=='FORWARD': distance-=5
            if action=='PICK':
                trace.extend(['OPEN','LOWER','GRIP','LIFT',f'BIN {compartment(cat)}','RELEASE','HOME'])
                fill[cat]+=10
                break
        else: reason='timeout'
        link.send('STOP')
        print('SIMULATION',cat,trace,reason)
        record(uuid4().hex,cat,conf,x,.5,'failed' if reason else 'collected',len(trace)*.5,battery,fill[cat],reason,db=db)
