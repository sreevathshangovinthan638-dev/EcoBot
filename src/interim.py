"""Pause at ten epochs, snapshot each best checkpoint and compare validation only."""
from pathlib import Path
import json,time,shutil,os
import pandas as pd
from .experiment import manifest,guard
from .model import train,load
from .full_run import note

class DemoReady(Exception): pass

def pause_at_ten(trainer):
    if trainer.epoch+1==10:
        raise DemoReady()

def archive(name):
    root=Path('models')/name
    dst=Path('models')/(name+'_10')
    dst.mkdir(exist_ok=True)
    (dst/'weights').mkdir(exist_ok=True)
    df=pd.read_csv(root/'results.csv')
    assert list(df.epoch)==list(range(1,11))
    for f in ['weights/best.pt','weights/last.pt','args.yaml','results.csv']:
        shutil.copy2(root/f,dst/f)
    note(name+' ten epochs complete. Preserved checkpoints in '+str(dst))

def compare():
    import matplotlib.pyplot as plt
    out=Path('results/interim')
    out.mkdir(exist_ok=True)
    rows=[]
    for n in ['baseline','improved']:
        m=load(n+'_10')
        met=m.val(data=str(Path('dataset/data.yaml').resolve()),split='val',device='cpu',imgsz=416,
            workers=0,batch=4,plots=True,project=str(out.resolve()),name=n,exist_ok=True)
        p,r,a,b=met.box.mean_results()
        rows.append(dict(model=n,precision=p,recall=r,macro_f1=float(met.box.f1.mean()),mAP50=a,mAP50_95=b))
    df=pd.DataFrame(rows)
    assert df.notna().all().all()
    df.to_csv(out/'validation.csv',index=False)
    best=df.sort_values(['mAP50_95','mAP50','macro_f1'],ascending=False,kind='stable').iloc[0].model
    (out/'selection.json').write_text(json.dumps(dict(model=best+'_10',split='validation',epochs=10)))
    fig,axes=plt.subplots(1,2,figsize=(13,5))
    df.set_index('model').T.plot.bar(ax=axes[0],rot=22,title='Validation | Best checkpoint through epoch 10')
    for n in ['baseline','improved']:
        d=pd.read_csv('models/'+n+'_10/results.csv')
        axes[1].plot(d.epoch,d['metrics/mAP50-95(B)'],label=n,marker='o')
    axes[1].set_title('Validation mAP50-95 by epoch')
    axes[1].legend()
    fig.tight_layout()
    fig.savefig(out/'comparison.png')
    plt.close(fig)
    note('Ten-epoch validation choice: '+best+'. Metrics in results/interim/validation.csv. Final test remains reserved.')
    print(df.to_string(index=False))

def stage():
    if Path('logs/pause.request').exists(): raise RuntimeError('Inspect memory pause')
    manifest()
    archive('baseline')
    note('Starting improved to epoch 10 with the same 30-epoch schedule.')
    try:
        train('improved',epochs=30,resume=Path('models/improved/weights/last.pt').exists(),interim=True)
    except DemoReady:
        archive('improved')
    else: raise RuntimeError('Expected interim checkpoint')
    import gc
    gc.collect()
    manifest()
    compare()
    note('Interim comparison ready. Continuing both runs to epoch 30.')
