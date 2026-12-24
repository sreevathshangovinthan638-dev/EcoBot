from pathlib import Path
import nbformat as nb
from nbclient import NotebookClient
def add(doc,why,code):
    doc.cells.extend([nb.v4.new_markdown_cell(why),nb.v4.new_code_cell(code)])
for p in sorted(Path('notebooks').glob('*.ipynb')):
    doc=nb.reads(p.read_text(encoding='utf-8-sig'),as_version=4)
    if not doc.cells: continue
    n=int(p.name[:2])
    doc.cells=doc.cells[:[0,6,6,6,4,4,6][n]]
    if n==1:
        doc.cells[3].source="""import pandas as pd, json
meta=json.loads(Path('dataset/TACO/annotations.json').read_bytes())
print(sum((Path('dataset/TACO')/i['file_name']).is_file() for i in meta['images']), 'of',len(meta['images']))
print(pd.read_csv('results/categories.csv').groupby('material')['count'].sum())
print(pd.read_csv('results/audit.csv').issue.value_counts())"""
        doc.cells[2].source='Count available files and review the last completed audit. Download counts can advance during the audit. Expect per-material totals and issue frequencies.'
    if n==2:
        doc.cells[3].source="""from src.prepare import audit
rebuild=False
if rebuild:
    print(audit(True))
else:
    print('Read only. Existing split summary follows.')"""
        doc.cells[2].source='Set rebuild only after downloads finish and outside a running experiment. It decodes photos, checks duplicates, clips minor edge errors and exports YOLO labels. Default is read only.'
        doc.cells[5].source="""import pandas as pd
for csv in ['results/smoke_data/split.csv','results/split.csv']:
    if Path(csv).exists():
        data=pd.read_csv(csv)
        print(csv,data.split.value_counts(),data.groupby('split').sum(numeric_only=True).drop(columns='id'),sep='\\n')"""
    if n==3:
        add(doc,'Read completed epochs and plot losses without starting another training run. Expect three rows for smoke and additional rows as the longer experiments progress.',"""import pandas as pd
from IPython.display import display,Image
for f in Path('models').glob('*/results.csv'):
    print(f.parent.name)
    display(pd.read_csv(f).tail())
    if f.with_suffix('.png').exists(): display(Image(filename=str(f.with_suffix('.png')),width=850))""")
    if n==4:
        add(doc,'Read the independent test results, then inspect confusion and precision-recall plots. Smoke scores cover only 15 images. The separate full comparison appears after both models finish.',"""import pandas as pd
from IPython.display import Image,display
for f in ['results/smoke_test/metrics.csv','results/verify3/metrics.csv','results/comparison.csv']:
    if Path(f).exists(): display(pd.read_csv(f))
for f in ['confusion_matrix.png','BoxPR_curve.png']:
    display(Image(filename='results/smoke_test/'+f,width=640))""")
    if n==5:
        add(doc,'Replay local validation photos without a webcam. Expect one record per independent image with quality status, predicted boxes and a provisional confidence decision.',"""from src.replay import replay
rows=replay('verify3')
print(rows[0])""")
    if n==6:
        add(doc,'Compare scripted grid navigation and real-prediction simulations in separate databases. Expect distinct summaries, including rejected predictions. Rerunning simulations adds events.',"""for source in ['world','ai_world']:
    print(source)
    print(report(source))""")
    if n==4:
        add(doc,'Check the full-data pilot separately. Expected output is the measured training duration and extrapolated time, not a final test score.', '''import json
p=Path('results/verify3/timing.json')
if p.exists(): print(json.loads(p.read_bytes()))''')
    for i in range(1,len(doc.cells),2):
        assert doc.cells[i-1].cell_type=='markdown'
        if 'Expected output' not in doc.cells[i-1].source:
            doc.cells[i-1].source+='\n\n**Expected output** — '+('The EcoBot root directory.' if i==1 else {
            1:'Source counts or annotated previews.',2:'A conversion status or class counts by split.',
            3:'Torch device information, an idle guarded training cell, or real saved epoch records.',
            4:'The guarded evaluation is idle by default. The results cell displays saved metrics and graphs.',
            5:'The live camera stays off by default. Replay prints observed predictions.',
            6:'Mode-specific summaries or a saved chart.'}[n])
    nb.write(doc,p)
    NotebookClient(doc,timeout=300,kernel_name='python3').execute()
    if n!=1: nb.write(doc,p)
    print(p,flush=True)


