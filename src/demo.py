"""Real inference on local photos with a software-only collection state machine."""
import cv2,json,hashlib,sqlite3
import numpy as np
from pathlib import Path
from ultralytics import YOLO
from .image_quality import quality
from .robot_control import decide
from .waste_classifier import NAMES
from .model import load

def route(x,y,category,conf,battery,fill,threshold,obstacle=False):
    distance=15 if obstacle else 40+round(50*(1-y))
    for _ in range(40):
        action,reason=decide(category,conf,x,distance,battery,fill,threshold)
        yield action,reason,x,distance,battery,fill
        if action=='STOP': return
        battery-=.1
        if action=='LEFT': x+=.08
        elif action=='RIGHT': x-=.08
        elif action=='FORWARD': distance-=5
        elif action=='PICK':
            for step in ['Lower arm','Close gripper','Lift','Sort / '+category,'Release','Home']:
                if step=='Release': fill=min(100,fill+10)
                yield step,'',x,distance,battery,fill
            return

def demo(image='dataset/TACO/batch_1/000048.jpg',model='stock',show=False,obstacle=False,threshold=.75):
    frame=cv2.imread(str(image))
    status=quality(frame)
    if status!='ok': raise ValueError(status)
    stock=model=='stock'
    detector=YOLO('models/yolov8n.pt') if stock else load(model)
    pred=detector(frame,imgsz=416,verbose=False)[0]
    photo=cv2.resize(pred.plot(),(480,round(frame.shape[0]*480/frame.shape[1])))
    if photo.shape[0]>560: photo=cv2.resize(photo,(round(480*560/photo.shape[0]),560))
    folder=Path('results')/('demo_'+model+('_blocked' if obstacle else ''))
    folder.mkdir(exist_ok=True)
    cv2.imwrite(str(folder/'detections.jpg'),pred.plot())
    uid=hashlib.sha256(frame.tobytes()).hexdigest()
    db=sqlite3.connect('logs/demo.db')
    db.execute("""CREATE TABLE IF NOT EXISTS runs(
      image TEXT,model TEXT,scenario TEXT,object_no INTEGER,detected TEXT,confidence REAL,
      x REAL,y REAL,route TEXT,outcome TEXT,reason TEXT,battery REAL,fill REAL,seconds REAL,
      created TEXT DEFAULT CURRENT_TIMESTAMP,PRIMARY KEY(image,model,scenario,object_no))""")
    levels=dict.fromkeys(NAMES,0)
    battery=95
    rows=[]
    count=0
    try:
        for index,b in enumerate(pred.boxes):
            label=detector.names[int(b.cls.item())]
            conf=float(b.conf.item())
            x,y=b.xywhn[0,:2].tolist()
            # Generic COCO labels do not establish a material.
            category='other' if stock else label
            if stock and label not in ['cup','bottle','wine glass','fork','knife','spoon','bowl','book']: continue
            for tick,(action,reason,offset,cm,battery,fill) in enumerate(route(x,y,category,conf,battery,levels[category],threshold,obstacle),1):
                levels[category]=fill
                canvas=np.full((720,1200,3),(36,26,18),np.uint8)
                def line(s,a,b,size=.6,color=(220,230,235)):
                    cv2.putText(canvas,str(s),(a,b),cv2.FONT_HERSHEY_SIMPLEX,size,color,1,cv2.LINE_AA)
                line('ECOBOT   /   REAL IMAGE',35,46,.8,(98,220,161))
                canvas[75:75+len(photo),35:35+photo.shape[1]]=photo
                line(f'{model}  |  {label}  {conf:.1%}  |  object {index+1}',35,670)
                line('ROBOT SIMULATION',570,46,.8,(98,220,161))
                line(f'{action}  {reason}',570,98,.85)
                line(f'Range {cm} cm    Battery {battery:.1f}%    Sorted {count}',570,142)
                for j in range(6): cv2.line(canvas,(570,185+j*47),(1130,185+j*47),(63,54,47))
                px=850+int(440*(offset-.5))
                py=425-int(cm*2.6)
                cv2.line(canvas,(850,440),(px,py),(95,147,170),2)
                cv2.circle(canvas,(px,py),14,(55,180,240),-1)
                cv2.rectangle(canvas,(817,410),(883,466),(98,220,161),-1)
                line('Simulated fill levels',570,516)
                for j,k in enumerate(NAMES):
                    a=570+j*119
                    line(k,a,560,.5)
                    cv2.rectangle(canvas,(a,580),(a+99,596),(67,60,50),-1)
                    cv2.rectangle(canvas,(a,580),(a+int(levels[k]),596),(98,220,161),-1)
                    line(str(levels[k])+'%',a,625,.5)
                line('Stock labels route to other / review' if stock else 'Virtual compartments only',570,670)
                if show:
                    cv2.imshow('EcoBot | Q to stop',canvas)
                    if cv2.waitKey(130)&255 in [27,113]: return rows
            count+=int(action=='Home')
            outcome='sorted' if action=='Home' else 'rejected'
            row=(uid,model,f'{obstacle}-{threshold}',index,label,conf,x,y,category,outcome,reason,battery,fill,tick*.5)
            db.execute('INSERT OR IGNORE INTO runs VALUES('+','.join(['?']*14)+',CURRENT_TIMESTAMP)',row)
            db.commit()
            rows.append(dict(label=label,confidence=conf,centre=[x,y],simulated_route=category,outcome=outcome,reason=reason))
            cv2.imwrite(str(folder/f'object_{index}.png'),canvas)
        (folder/'events.json').write_text(json.dumps(rows,indent=2))
        print(model,len(rows),'candidates',count,'simulated sorts',folder)
        return rows
    finally:
        db.close()
        if show: cv2.destroyAllWindows()
