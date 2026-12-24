"""Stream local real images for reproducible camera-free previews."""
import cv2,time,json
from pathlib import Path
from .image_quality import quality
from .model import load
from .targets import targets

def replay(model='smoke',show=False):
    m=load(model)
    files=sorted(Path('dataset/smoke/images/val' if model=='smoke' else 'dataset/images/val').glob('*.jpg'))
    if not files: raise ValueError('No preview images found')
    rows=[]
    try:
        for path in files:
            frame=cv2.imread(str(path))
            status=quality(frame)
            start=time.perf_counter()
            boxes=[]
            if status=='ok':
                r=m.predict(frame,imgsz=320 if model in ('smoke','verify3') else 416,verbose=False,agnostic_nms=True,iou=.5)[0]
                frame=r.plot()
                for b in r.boxes:
                    conf=b.conf.item()
                    boxes.append(dict(label=m.names[int(b.cls.item())],confidence=conf,accepted=conf>.75,centre=b.xywhn[0,:2].tolist()))
            rows.append(dict(image=path.name,quality=status,detections=boxes,elapsed_s=time.perf_counter()-start))
            if show and frame is not None:
                cv2.imshow('EcoBot / independent photos / Q exits',frame)
                if cv2.waitKey(700)&255 in [27,113]: break
    finally:
        if show: cv2.destroyAllWindows()
    Path('results/replay_'+model+'.json').write_text(json.dumps(rows,indent=2))
    print(len(rows),'real photos processed')
    return rows


