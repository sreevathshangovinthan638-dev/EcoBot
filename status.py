from pathlib import Path
import csv,json
meta=json.loads(Path('dataset/TACO/annotations.json').read_bytes())
print('Original photos',sum((Path('dataset/TACO')/i['file_name']).is_file() for i in meta['images']),'/',len(meta['images']))
print('Converted images',len(list(Path('dataset/images').glob('*/*.jpg'))))
for name in ('smoke','verify3','baseline','improved'):
    f=Path('models')/name/'results.csv'
    if f.is_file():
        rows=list(csv.DictReader(f.open()))
        if rows: print(name,'epoch',rows[-1]['epoch'],'val mAP50',rows[-1]['metrics/mAP50(B)'])
    else: print(name,'no epoch results yet')
for f in ('logs/preparation.log','logs/controlled.log','logs/controlled.err','logs/staged.log','logs/staged.err'):
    p=Path(f)
    if p.is_file() and p.stat().st_size:
        with p.open('rb') as stream:
            stream.seek(max(0,p.stat().st_size-1024))
            print(f,stream.read().decode(errors='replace').strip().splitlines()[-1][:220])



usage=Path('logs/resources.csv')
if usage.exists():
    with usage.open() as f: rows=list(csv.DictReader(f))
    if rows: print('Last resource sample',rows[-1])
for f in ['logs/pause.request','results/experiment/selection.json','results/experiment/comparison.md']:
    if Path(f).exists(): print(Path(f).read_text(encoding='utf8'))

