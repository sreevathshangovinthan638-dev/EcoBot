"""Create a lightweight, offline validation diagnostic without invoking the camera."""
from pathlib import Path
import nbformat as nb
from nbclient import NotebookClient
doc=nb.v4.new_notebook()
doc.metadata.kernelspec=dict(name='python3',display_name='Python 3',language='python')
def pair(reason,code):
    doc.cells.extend([nb.v4.new_markdown_cell(reason),nb.v4.new_code_cell(code)])
pair('# Validation routing audit\nUse the stored baseline_10 replay on validation only. Expect a summary of accepted proposals and a table of projected virtual destinations. No training or webcam is started.',"""import os
from pathlib import Path
if Path.cwd().name=='notebooks': os.chdir('..')
from src.routing_audit import audit
from IPython.display import display
import pandas as pd
routes=pd.DataFrame(audit())
display(routes)""")
pair('A centre that intersects several reference boxes has no unique material match. Show those cases separately. Expected output is a chart of agreement, disagreement and inconclusive matches. These are not IoU-based precision or recall.',"""import matplotlib.pyplot as plt
counts=routes.centre_check.value_counts().reindex(['agree','disagree','ambiguous','outside','duplicate'],fill_value=0)
fig,ax=plt.subplots(figsize=(8,3))
bars=ax.barh(counts.index,counts.values,color=['#117760','#c45842','#7b88ac','#849894','#849894'])
ax.bar_label(bars,padding=4)
ax.set_xlim(0,counts.max()+1)
ax.set_title('Virtual destination vs reference at detection centre')
ax.set_xlabel('Proposals above 75% confidence')
fig.tight_layout()
fig.savefig('results/routing_audit.png')
plt.show()""")
pair('Inspect high-confidence errors to prioritize future validation. Expect only cases with one reference material that differs from the virtual destination. Do not tune on the independent test set.',"""display(routes.loc[routes.centre_check=='disagree'].sort_values('score',ascending=False))""")
NotebookClient(doc,timeout=120,kernel_name='python3').execute()
nb.write(doc,'notebooks/09_routing_audit.ipynb')
