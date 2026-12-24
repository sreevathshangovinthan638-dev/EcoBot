import cv2
from uuid import uuid4
from .image_quality import quality
from .model import load
from .object_tracking import Tracks
from .data_logger import record
from .navigation import approach

def camera(index=0,name='smoke'):
    model=load(name)
    session=uuid4().hex
    tracks=Tracks()
    cap=cv2.VideoCapture(index)
    try:
        if not cap.isOpened(): raise RuntimeError('Camera unavailable')
        while True:
            ok,frame=cap.read()
            if not ok or frame is None or not frame.size: raise RuntimeError('Camera disconnected')
            note=quality(frame)
            if note=='ok':
                result=model.track(frame,persist=True,agnostic_nms=True,iou=.5,tracker='bytetrack.yaml',verbose=False,imgsz=320 if name in ('smoke','verify3') else 416)[0]
                frame=result.plot()
                for box in result.boxes:
                    x,y=box.xywhn[0,:2].tolist()
                    note=f'{x:.2f},{y:.2f} {approach(x,60)} (preview)'
                    if box.conf.item()<=.75: note="Review only - low confidence"
                    if box.id is not None and tracks.first(int(box.id.item())):
                        record(f'{session}-{int(box.id.item())}',model.names[int(box.cls.item())],
                            float(box.conf.item()),x,y,'observed',0,None,None,'','camera')
            cv2.putText(frame,note,(10,30),0,.7,(0,255,255),2)
            cv2.imshow('EcoBot preview only',frame)
            if cv2.waitKey(1)&255 in (27,113): break
    finally:
        cap.release()
        cv2.destroyAllWindows()



