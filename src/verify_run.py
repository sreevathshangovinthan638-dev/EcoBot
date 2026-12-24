"""Authorized three-epoch verification only, using audited full TACO split."""
from pathlib import Path
import time,json,math
import pandas as pd
from .full_run import check,note
from .model import load
from ultralytics import YOLO

def verify():
    check()
    s=pd.read_csv('results/split.csv')
    for row in s.itertuples():
        lines=Path(f'dataset/labels/{row.split}/{row.id}.txt').read_text().splitlines()
        assert len(lines)==sum(row[3:])
        for line in lines:
            k,x,y,w,h=map(float,line.split())
            assert k in range(5) and 0<w<=1 and 0<h<=1
            assert w/2-1e-6<=x<=1-w/2+1e-6 and h/2-1e-6<=y<=1-h/2+1e-6
    note('YOLO label counts and bounds verified. Only the three-epoch full-data pilot is enabled.')

def main():
    base=Path('models/verify3')
    if base.exists(): raise FileExistsError('Avoid duplicate verification runs')
    verify()
    yaml=str(Path('dataset/data.yaml').resolve())
    m=YOLO('models/yolov8n.pt')
    start=time.monotonic()
    m.train(data=yaml,device='cpu',imgsz=320,batch=4,epochs=3,workers=0,
        project=str(base.parent.resolve()),name='verify3',amp=False,mosaic=0,save=True,
        seed=42,cache=False,plots=True)
    elapsed=time.monotonic()-start
    df=pd.read_csv(base/'results.csv')
    assert len(df)==3
    result=dict(seconds=elapsed,epoch_seconds_total=df.time.iloc[-1],estimated_30_at_320_s=df.time.iloc[-1]*10,
        estimated_30_at_416_s=df.time.iloc[-1]*10*(416/320)**2)
    out=Path('results/verify3')
    out.mkdir(exist_ok=True)
    (out/'timing.json').write_text(json.dumps(result,indent=2))
    note(f'Three epochs completed in {elapsed:.1f} seconds. No further training scheduled.')
    best=load('verify3')
    met=best.val(data=yaml,split='val',device='cpu',imgsz=320,batch=4,workers=0,plots=True,
            project=str(out.resolve()),name='validation')
    p,r,m50,m95=met.box.mean_results()
    results=dict(split='validation',precision=p,recall=r,macro_f1=met.box.f1.mean(),mAP50=m50,mAP50_95=m95)
    pd.DataFrame([results]).to_csv(out/'metrics.csv',index=False)
    note('Verification validation metrics '+str(results))
    print(result,results)
if __name__=='__main__': main()
