"""Run only the two approved experiments, with durable completion markers."""
from pathlib import Path
import time,json,subprocess,sys,os
import pandas as pd

def note(message):
    line=time.strftime('%Y-%m-%d %H:%M')+' | '+message
    print(line,flush=True)
    Path('logs').mkdir(exist_ok=True)
    with open('logs/training.log','a',encoding='utf8') as f: f.write(line+'\n')

    # Publish only milestones. Keep diagnostics and clock readings in local logs.
    milestones = ('baseline ten epochs complete', 'improved ten epochs complete',
                  'Ten-epoch validation choice', 'Interim comparison ready',
                  'baseline training complete', 'improved training complete',
                  'Selected using validation only', 'Comparison complete')
    if message.startswith(milestones):
        progress = Path('PROJECT_PROGRESS.md')
        text = progress.read_text(encoding='utf-8-sig') if progress.exists() else ''
        entry = '- ' + message.split('. Latest session seconds')[0]
        if entry not in text.splitlines():
            with progress.open('a',encoding='utf8') as out:
                if '## Experiment milestones' not in text:
                    out.write('\n## Experiment milestones\n\n')
                out.write(entry+'\n')

def check():
    meta=json.loads(Path('dataset/TACO/annotations.json').read_bytes())
    assert len(meta['images'])==1500 and len(meta['annotations'])==4784
    missing=sum(not (Path('dataset/TACO')/i['file_name']).exists() for i in meta['images'])
    if missing: raise ValueError(f'{missing} missing images')
    audit=pd.read_csv('results/audit.csv')
    assert set(audit.issue)<= {'clipped','duplicate'}
    s=pd.read_csv('results/split.csv')
    assert s.id.is_unique and len(s)+sum(audit.issue=='duplicate')==1500
    assert s[s.split=='test'].id.min()>=100
    assert set(s.split)=={'train','val','test'}
    for i in s.itertuples():
        assert Path(f'dataset/images/{i.split}/{i.id}.jpg').exists()
        assert Path(f'dataset/labels/{i.split}/{i.id}.txt').exists()
    note('Full preprocessing verified. '+str(s.split.value_counts().to_dict()))


def run():
    from .experiment import monitor,manifest,choose,report,R
    monitor()
    check()
    from .model import train,evaluate
    if '--demo' in sys.argv:
        from .interim import stage
        stage()
    for name in ['baseline','improved']:
        marker=Path('models')/name/'finished.txt'
        if marker.is_file(): continue
        if Path('logs/pause.request').exists(): raise RuntimeError('Inspect low-memory pause before resuming')
        resume=marker.parent.exists()
        if resume and not (marker.parent/'weights/last.pt').exists(): raise RuntimeError('Review incomplete checkpoint')
        note(name+' split and initialization SHA256 '+manifest())
        note(name+' training, 30 epochs, resume='+str(resume))
        start=time.time()
        train(name,epochs=30,resume=resume)
        duration=time.time()-start
        df=pd.read_csv(marker.parent/'results.csv')
        assert list(df.epoch)==list(range(1,31))
        assert (marker.parent/'weights/best.pt').is_file()
        path=R/'duration.csv'
        pd.DataFrame([dict(model=name,epoch_time_seconds=df.time.iloc[-1],latest_session_seconds=duration)]).to_csv(path,mode='a',header=not path.exists(),index=False)
        marker.write_text('30 epochs complete')
        note(name+' training complete. Latest session seconds '+str(round(duration,1)))
    manifest()
    winner=choose()
    note('Selected using validation only: '+winner)
    note('Final independent evaluation: '+evaluate().to_json(orient='records'))
    report()
    note('Comparison complete. See results/experiment/comparison.md and comparison.png.')
if __name__=='__main__':
    try: run()
    except Exception as exc:
        note('Stopped: '+str(exc))
        raise

