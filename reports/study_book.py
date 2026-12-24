import nbformat as nb
from pathlib import Path
from nbclient import NotebookClient
doc=nb.v4.new_notebook()
doc.metadata.kernelspec=dict(name='python3',display_name='Python 3',language='python')
def pair(why,code):
    doc.cells.extend([nb.v4.new_markdown_cell(why),nb.v4.new_code_cell(code)])
pair('# EcoBot experiment monitor\nResolve paths so the local logs are accessible. Expect the project directory.',"""import os
from pathlib import Path
import pandas as pd
from IPython.display import display, Image
if Path.cwd().name=='notebooks': os.chdir('..')
print(Path.cwd())""")
pair('Inspect sampled memory and CPU to check resource headroom. Expect a summary and a plot of available RAM versus resident memory.',"""usage=pd.read_csv('logs/resources.csv')
display(usage.groupby('pid').agg(peak_RSS_MiB=('rss_mb','max'),min_available_MiB=('available_mb','min'),mean_cpu_pct=('cpu_pct_total','mean')))
usage[['rss_mb','available_mb']].plot(title='Training memory / MiB',xlabel='Sample')""")
pair('Read measured epochs without starting training. Expect one table per started model or a pending message.',"""for n in ['baseline','improved']:
    f=Path('models',n,'results.csv')
    print(n)
    if f.exists(): display(pd.read_csv(f).tail())
    else: print('No epoch results yet')""")
pair('Check the validation-only selection before viewing test scores. Expect pending status until both models have completed.',"""root=Path('results/experiment')
if (root/'selection.json').exists():
    print((root/'selection.json').read_text())
    display(pd.read_csv(root/'validation.csv'))
    if (root/'comparison.png').exists():
        display(pd.read_csv('results/comparison.csv'))
        display(Image(filename=str(root/'comparison.png')))
else: print('Validation selection pending')""")
pair('Aggregate completed virtual scenarios by input source and planner. Expect simulated counts and planning effort, separate from detector metrics.',"""from src.run_stats import analyze
display(analyze())
if Path('results/planner.png').exists(): display(Image(filename='results/planner.png'))""")
NotebookClient(doc,timeout=180,kernel_name='python3').execute()
nb.write(doc,'notebooks/07_experiment_monitor.ipynb')
