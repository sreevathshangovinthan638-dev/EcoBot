"""Immutable split manifest, checkpoint safeguards and validation-only selection."""
from pathlib import Path
import hashlib,json,time,os,threading
import pandas as pd
import psutil
from .monitor import watch

R=Path('results/experiment')
R.mkdir(exist_ok=True)
RUNS=('baseline','improved')

def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

def manifest():
    table=pd.read_csv('results/split.csv')
    assert table.id.is_unique and table.split.value_counts().to_dict()=={'train':1049,'val':225,'test':225}
    files=[Path('dataset/data.yaml'),Path('results/split.csv'),Path('models/yolov8n.pt')]
    for part,group in table.groupby('split'):
        for sub,ext in [('images','jpg'),('labels','txt')]:
            folder=Path('dataset')/sub/part
            actual=sorted(folder.glob('*.'+ext))
            assert {f.stem for f in actual}==set(group.id.astype(str))
            files.extend(actual)
    entries={p.as_posix():digest(p) for p in files}
    target=R/'manifest.json'
    if target.exists():
        if json.loads(target.read_text())!=entries: raise RuntimeError('Data or initialization changed')
    else: target.write_text(json.dumps(entries,indent=2))
    return digest(target)

def monitor():
    threading.Thread(target=watch,args=(os.getpid(),),daemon=True).start()

def guard(trainer):
    flag=Path('logs/pause.request')
    if flag.exists() or psutil.virtual_memory().available < 768*2**20:
        if trainer.epoch+1<trainer.epochs:
            raise RuntimeError('Training paused after checkpoint. Check memory and pause.request before resuming.')

def choose():
    from .model import load
    rows=[]
    for name in RUNS:
        m=load(name)
        met=m.val(data=str(Path('dataset/data.yaml').resolve()),split='val',device='cpu',
            imgsz=416,batch=4,workers=0,plots=True,project=str(R.resolve()),name=name+'_val')
        p,r,a,b=met.box.mean_results()
        rows.append(dict(model=name,precision=p,recall=r,macro_f1=float(met.box.f1.mean()),mAP50=a,mAP50_95=b))
    df=pd.DataFrame(rows)
    assert df.notna().all().all()
    df.to_csv(R/'validation.csv',index=False)
    winner=df.sort_values(['mAP50_95','mAP50','macro_f1'],ascending=False,kind='stable').iloc[0].model
    selection=dict(model=winner,weights=f'models/{winner}/weights/best.pt',criterion='validation mAP50-95, then mAP50, then macro F1',manifest=digest(R/'manifest.json'))
    (R/'selection.json').write_text(json.dumps(selection,indent=2))
    return winner

def report():
    import matplotlib.pyplot as plt
    import yaml
    val=pd.read_csv(R/'validation.csv').set_index('model')
    test=pd.read_csv('results/comparison.csv').set_index('model')
    assert set(test.index)==set(RUNS)
    winner=json.loads((R/'selection.json').read_text())['model']
    configs=[yaml.safe_load(Path('models',n,'args.yaml').read_text()) for n in RUNS]
    diffs={k:[v.get(k) for v in configs] for k in set().union(*configs) if configs[0].get(k)!=configs[1].get(k)}
    (R/'config_differences.json').write_text(json.dumps(diffs,indent=2))
    fig,axes=plt.subplots(2,2,figsize=(13,9))
    for ax,frame,split in zip(axes[0],[val,test],['Validation','Independent test']):
        frame.T.plot.bar(ax=ax,rot=20,title=split,ylim=(0,1))
    for n in RUNS:
        data=pd.read_csv(Path('models',n,'results.csv'))
        for ax,col in zip(axes[1],['train/box_loss','metrics/mAP50-95(B)']):
            ax.plot(data.epoch,data[col],label=n)
            ax.set_title(col)
            ax.set_xlabel('Epoch')
            ax.legend()
    fig.tight_layout()
    fig.savefig(R/'comparison.png')
    plt.close(fig)
    lines=['# Controlled comparison','Selected by validation mAP50-95 before test evaluation: '+winner,
           'All values below are fractions. The signed difference is improved minus baseline.']
    for name,frame in [('Validation',val),('Independent test',test)]:
        lines.extend(['','## '+name,'| Metric | Baseline | Improved | Difference |','|---|---:|---:|---:|'])
        for k in frame.columns:
            a,b=frame.loc['baseline',k],frame.loc['improved',k]
            lines.append(f'| {k} | {a:.5f} | {b:.5f} | {b-a:+.5f} |')
    usage=pd.read_csv('logs/resources.csv')
    lines.append(f'Peak observed process RSS {usage.rss_mb.max()} MiB. Minimum observed available system memory {usage.available_mb.min()} MiB.')
    lines.append((R/'duration.csv').read_text())
    (R/'comparison.md').write_text('\n'.join(lines),encoding='utf8')
