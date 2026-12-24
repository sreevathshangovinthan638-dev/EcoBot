from pathlib import Path
import nbformat as nb
from nbclient import NotebookClient
import sys
def book(title,*steps):
    doc=nb.v4.new_notebook()
    doc.metadata.kernelspec=dict(name='python3',display_name='Python 3',language='python')
    for why,code in [(f'# {title[3:].replace("_"," ").title()}\nRun from EcoBot or notebooks. Resolve the project root so all paths point to the same local files.',"""from pathlib import Path
import os
if Path.cwd().name=='notebooks': os.chdir('..')
assert Path('src').is_dir()
print(Path.cwd())"""),*steps]:
        doc.cells.extend([nb.v4.new_markdown_cell(why),nb.v4.new_code_cell(code)])
    path=Path('notebooks',title+'.ipynb')
    nb.write(doc,path)
    if '--execute' in sys.argv or ('--check' in sys.argv and title[:2]!='02'):
        NotebookClient(doc,timeout=900,kernel_name='python3').execute()
        if title[:2] != "01": nb.write(doc,path)
        print(title,flush=True)

book('01_dataset_analysis',('Decode images and check boxes before trusting the source. Review missing, clipped and repeated records separately.',"""from src.prepare import audit
import pandas as pd
print(audit())
print(pd.read_csv('results/audit.csv').issue.value_counts())"""),
('Inspect the five material counts and the first annotated examples to catch mapping or alignment errors.',"""from IPython.display import Image,display
for p in [Path('results/materials.png'),*sorted(Path('results').glob('sample*.jpg'))[:3]]:
    display(Image(filename=str(p),width=500))"""))
book('02_dataset_preprocessing',('Deduplicate decoded images, search deterministic 70/15/15 splits for class balance, then resize and export normalized YOLO boxes. Stop on unresolved files.',"""from src.prepare import audit
print(audit(True))"""),('Compare image counts and inspect configuration before training.',"""import pandas as pd
print(pd.read_csv('results/split.csv').split.value_counts())
print(Path('dataset/data.yaml').read_text())"""))
book('03_model_training',('Inspect CPU and CUDA availability to set expectations for training time.',"""import torch
print(torch.__version__,torch.cuda.is_available())"""),('Only enable after explicit approval. Compare equal budgets with and without mosaic and rotation. For interrupted runs call train(name, resume=True).',"""from src.model import train
approved=False
if approved:
    for name in ['baseline','improved']:
        train(name)"""))
book('04_model_evaluation',('After freezing both models and validation decisions, enable once to evaluate identical held-out images. Save curves, confusion matrices, predictions and macro metrics.',"""from src.model import evaluate
final_test=False
if final_test:
    print(evaluate())"""))
book('05_realtime_detection',('With camera permission and trained weights, enable local preview. Q or Esc exits. Track IDs deduplicate observations within one session. No actuation.',"""from src.detect_waste import camera
enable_camera=False
if enable_camera: camera()"""))
book('06_waste_analytics',('Query only simulated events. Scripted failures test safeguards, so the success fraction cannot estimate physical reliability.',"""from src.waste_analytics import report
print(report('simulation'))"""),('Review category counts, daily outcomes and telemetry for this simulation only.',"""from IPython.display import Image,display
display(Image(filename='results/simulation.png'))"""))

