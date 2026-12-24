from .navigation import approach
from .battery_monitor import low
from .bin_monitor import full
from .obstacle_avoidance import blocked
from .waste_segregation import compartment

def decide(category,confidence,x,distance,battery,fill,threshold,estop=False):
    compartment(category)
    for stop,reason in [(estop,'emergency'),(low(battery),'battery'),(full(fill),'full'),
                        (blocked(distance),'obstacle'),(not 0<=x<=1,'position'),
                        (not 0<threshold<confidence<=1,'confidence')]:
        if stop: return 'STOP',reason
    return approach(x,distance),''

class Link:
    # Simulated status and stop acknowledgements only.
    def __init__(self,port):
        self.port=port
        self.seq=0
    def send(self,cmd):
        if cmd not in ('STOP','STATUS','ESTOP'): raise ValueError(cmd)
        self.seq+=1
        packet=f'{self.seq} {cmd}\\n'.replace('\\n','\n').encode()
        self.port.write(packet)
        if self.port.readline()!=f'{self.seq} SAFE\n'.encode():
            self.port.write(b'0 STOP\n')
            raise TimeoutError('controller acknowledgement missing')

