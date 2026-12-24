"""Build, run and preserve the demonstration notebook without starting training."""
from pathlib import Path
import nbformat as nb
from nbclient import NotebookClient
doc=nb.v4.new_notebook()
doc.metadata.kernelspec=dict(name='python3',display_name='Python 3',language='python')
def cell(reason,code):
    doc.cells.extend([nb.v4.new_markdown_cell(reason),nb.v4.new_code_cell(code)])
cell('# EcoBot desktop demonstration\nResolve the project directory and open local files. Expect the active EcoBot folder. This notebook does not initiate model fitting.',"""import os, sqlite3, json
from pathlib import Path
from contextlib import closing
import pandas as pd
from IPython.display import display, Image
if Path.cwd().name=='notebooks': os.chdir('..')
print(Path.cwd())""")
cell('Verify that SQLite opens cleanly and the latest completed scripted trial has a matching event count. Expect one row per planner and session. Interrupted window checks are excluded.',"""with closing(sqlite3.connect('logs/world.db')) as db:
    print(db.execute('PRAGMA integrity_check').fetchone())
    runs=pd.read_sql('''SELECT s.id,s.planner,s.ticks,s.expanded,s.sorted,s.rejected,s.battery,
        count(e.id) as event_count
        FROM sessions s LEFT JOIN events e ON substr(e.id,1,32)=s.id
        WHERE s.remaining=0 AND s.source='scripted' GROUP BY s.id ORDER BY s.updated''',db)
assert (runs.event_count==runs.sorted+runs.rejected).all()
display(runs.tail(6))""")
cell('Summarize virtual route planning effort and outcomes by source and planner. Expect a table and graph. The counts below measure simulated actions only.',"""from src.run_stats import analyze
display(analyze())
display(Image(filename='results/planner.png',width=760))""")
cell('Inspect two Pygame frames captured by the renderer. Expect a robot carrying virtual material and a completed sorting run.',"""for frame in ['scripted_Astar_16','scripted_Astar_end']:
    display(Image(filename='results/screenshots/'+frame+'.png',width=880))""")
cell('Compare saved best weights through epoch ten on validation only. Expect two detector rows and a plot once both checkpoints exist. A pending message means the comparison has not run.',"""r=Path('results/interim')
if (r/'comparison.png').exists():
    display(pd.read_csv(r/'validation.csv'))
    print(json.loads((r/'selection.json').read_text()))
    display(Image(filename=str(r/'comparison.png'),width=900))
else:
    print('Ten-epoch comparison pending')""")
cell('Review the latest model-to-grid projection. Expect category, confidence and virtual coordinates when predictions are available. A successful virtual delivery is not evidence of correct classification.',"""p=Path('results/targets.json')
if p.exists(): display(pd.DataFrame(json.loads(p.read_text())))
else: print('No AI replay yet')""")
NotebookClient(doc,timeout=240,kernel_name='python3').execute()
nb.write(doc,'notebooks/08_desktop_demo.ipynb')
