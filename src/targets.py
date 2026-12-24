from pathlib import Path
import cv2,json
from .image_quality import quality
from .model import load
def targets(path,model='smoke'):
    frame=cv2.imread(str(path))
    q=quality(frame)
    if q!='ok': raise ValueError(q)
    pred=load(model).predict(frame,imgsz=320 if model in ('smoke','verify3') else 416,verbose=False,agnostic_nms=True,iou=.5)[0]
    items=[]
    metadata=[]
    for box in pred.boxes:
        x,y=box.xywhn[0,:2].tolist()
        cell=(1+round(14*x),1+round(10*y))
        if cell[0] in (5,12): cell=(cell[0]-1,cell[1])
        name=pred.names[int(box.cls.item())]
        conf=float(box.conf.item())
        items.append((cell,name,conf))
        metadata.append(dict(source=str(path),model=model,centre=[x,y],category=name,confidence=conf,virtual_cell=cell))
    Path('results/targets.json').write_text(json.dumps(metadata,indent=2))
    cv2.imwrite('results/targets.jpg',pred.plot())
    return items


