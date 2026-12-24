import sqlite3
from pathlib import Path
from contextlib import closing

def save(world,source):
    with closing(sqlite3.connect(world.db)) as con,con:
        con.execute("""CREATE TABLE IF NOT EXISTS sessions(
        id TEXT PRIMARY KEY, source TEXT,planner TEXT,ticks INTEGER,
        expanded INTEGER,sorted INTEGER,rejected INTEGER,remaining INTEGER,
        battery REAL,updated TEXT DEFAULT CURRENT_TIMESTAMP)""")
        con.execute('INSERT OR REPLACE INTO sessions VALUES(?,?,?,?,?,?,?,?,?,CURRENT_TIMESTAMP)',
            (world.run,source,'mixed' if len(world.planners)>1 else world.algo,world.tick,world.expanded,world.done,world.failed,len(world.items),world.energy))

def analyze():
    import pandas as pd
    import matplotlib.pyplot as plt
    frames=[]
    for name in ('world','ai_world'):
        path=Path('logs',name+'.db')
        if not path.exists(): continue
        with closing(sqlite3.connect(path)) as con:
            if con.execute("select 1 from sqlite_master where name='sessions'").fetchone():
                frames.append(pd.read_sql('select * from sessions order by updated',con))
    if not frames: return pd.DataFrame()
    d=pd.concat(frames,ignore_index=True)
    d.to_csv('results/session_history.csv',index=False)
    completed=d[d.remaining==0]
    if completed.empty: return d
    table=completed.groupby(['source','planner']).agg(runs=('id','size'),mean_ticks=('ticks','mean'),
        mean_nodes=('expanded','mean'),sorted_total=('sorted','sum'),rejected_total=('rejected','sum'),
        final_battery_pct=('battery','mean'))
    table.to_csv('results/session_summary.csv')
    ax=table.mean_nodes.plot.barh(color='#097b72',figsize=(9,4),title='Simulation | Mean nodes expanded per completed run')
    ax.figure.tight_layout()
    ax.figure.savefig('results/planner.png')
    plt.close(ax.figure)
    return table

