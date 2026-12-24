import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
def report(mode='simulation'):
    source=mode if mode in ('world','ai_world') else 'events'
    con=sqlite3.connect('logs/'+source+'.db')
    d=pd.read_sql('select * from events where mode=? order by rowid',con,params=['simulation' if source!='events' else mode])
    con.close()
    if d.empty: raise ValueError('No records')
    ok=d.status.eq('collected')
    attempts=d.status.ne('observed')
    seconds=d.duration.sum()
    drop=(-d.battery.diff()).clip(lower=0).sum()
    if source!='events':
        drop=d.groupby(d.id.str.split('-').str[0]).battery.apply(lambda s: 100-s.iloc[0]+(-s.diff()).clip(lower=0).sum()).sum()
    stats=pd.Series(dict(detected=len(d),collected=ok.sum(),success=ok[attempts].mean(),
        failure=d.status.eq('failed')[attempts].mean(),mean_collection_s=d.duration[ok].mean(),
        collected_per_active_min=60*ok.sum()/seconds if seconds else None,
        battery_drop_points=drop))
    prefix='results/'+mode
    stats.to_csv(prefix+'_summary.csv')
    fig,axes=plt.subplots(3,2,figsize=(11,10))
    fig.suptitle(mode.upper()+' | EcoBot')
    sns.countplot(data=d,x='category',hue='status',ax=axes[0,0])
    d.groupby(['date','status']).size().unstack().plot.bar(ax=axes[0,1],rot=0)
    sns.histplot(d.confidence,ax=axes[1,0])
    d.battery.plot(ax=axes[1,1],title='Battery % by event')
    d.groupby('category').fill.max().plot.bar(ax=axes[2,0],title='Peak fill %')
    d.status.value_counts().plot.bar(ax=axes[2,1],title='Outcomes')
    fig.tight_layout()
    fig.savefig(prefix+'.png')
    plt.close(fig)
    return stats


