from pathlib import Path
from ultralytics import YOLO
import pandas as pd
from .waste_classifier import NAMES
ROOT=Path.cwd()
def train(name='baseline',epochs=30,resume=False,interim=False):
    if name not in ('baseline','improved','smoke'): raise ValueError(name)
    data=ROOT/'dataset/data.yaml'
    if not data.exists(): raise FileNotFoundError('Run preprocessing first')
    folder=ROOT/'models'/name
    from .experiment import guard
    def hooks(model):
        model.add_callback('on_model_save',guard)
        if interim:
            from .interim import pause_at_ten
            model.add_callback('on_model_save',pause_at_ten)
    if resume:
        model=YOLO(folder/'weights/last.pt')
        hooks(model)
        return model.train(resume=True,patience=0)
    if folder.exists(): raise FileExistsError(folder)
    model=YOLO(ROOT/'models/yolov8n.pt')
    hooks(model)
    return model.train(data=str(data),epochs=epochs,device='cpu',workers=0,batch=4,
        imgsz=416,project=str(ROOT/'models'),name=name,save=True,save_period=5,
        seed=42,plots=True,patience=0,mosaic=.5 if name=='improved' else 0,
        degrees=8 if name=='improved' else 0,fliplr=.5,amp=False)

def load(name):
    p=ROOT/'models'/name/'weights/best.pt'
    if not p.is_file(): raise FileNotFoundError(p)
    model=YOLO(p)
    if list(model.names.values())!=NAMES: raise ValueError('Wrong classes')
    return model

def evaluate():
    rows=[]
    for name in ['baseline','improved']:
        m=load(name)
        metrics=m.val(data=str(ROOT/'dataset/data.yaml'),split='test',device='cpu',
            imgsz=416,batch=4,workers=0,plots=True,project=str(ROOT/'results'),name=name)
        p,r,map50,map95=metrics.box.mean_results()
        rows.append(dict(model=name,precision=p,recall=r,macro_f1=metrics.box.f1.mean(),
                         mAP50=map50,mAP50_95=map95))
        pd.DataFrame(rows).to_csv('results/comparison.csv',index=False)
        m.predict(source=str(next(Path('dataset/images/test').glob('*.jpg'))),save=True,
                  project=str(ROOT/'results'),name=name+'_preview',imgsz=416)
    return pd.DataFrame(rows)



