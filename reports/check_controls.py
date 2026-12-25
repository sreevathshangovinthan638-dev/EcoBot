"""Use real controls with temporary preferences and exports. No physical camera."""
import sys,tempfile,csv,tkinter as tk
from tkinter import ttk
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from src.studio import Studio,data
def descendants(w):
    for child in w.winfo_children():
        yield child
        yield from descendants(child)
def click(text):
    b=next(v for v in descendants(ui.body) if isinstance(v,tk.Button) and v['text']==text)
    b.invoke()
    ui.update()
with tempfile.TemporaryDirectory() as folder,patch.object(data,'SETTINGS',Path(folder)/'preferences.json'):
    ui=Studio()
    errors=[]
    ui.report_callback_exception=lambda *e:errors.append(e)
    try:
        ui.geometry('950x585+0+0')
        for _,key in ui.pages:
            ui.show(key);ui.update()
            for b in descendants(ui):
                if isinstance(b,tk.Button):
                    assert b.winfo_ismapped(),(key,b['text'])
                    assert b.winfo_rooty()+b.winfo_height()<=ui.winfo_rooty()+ui.winfo_height()+2,(key,b['text'])
        from src.studio_guide import Guide
        ui.show('home');ui.update()
        guide=next(v for v in descendants(ui) if isinstance(v,Guide))
        click('Pause guide');assert guide.timer is None
        click('Play guide');assert guide.timer is not None
        guide.event_generate('<Button-1>',x=guide.winfo_width()-5,y=30)
        ui.update();assert ui.page=='history' and guide.timer is None
        ui.show('settings');ui.update()
        fields=[v for v in descendants(ui.body) if isinstance(v,ttk.Combobox)]
        fields[0].set('80');fields[3].set('Dijkstra');click('Save preferences')
        assert data.options()['threshold']==80
        ui.model.set('verify3');ui.switch();assert data.options()['model']=='verify3'
        ui.show('models');ui.update();assert len(data.history('verify3'))==3
        ui.show('robot');ui.update();assert ui.world.threshold==.8 and ui.world.algo=='Dijkstra'
        click('Start');click('Pause');click('Restart')
        ui.world.energy=10;ui.world.fill['plastic']=90
        ui.show('bins');ui.update();click('Recharge');click('Empty bins')
        assert ui.world.energy==100 and ui.world.fill['plastic']==0
        ui.origin.set('AI simulation');ui.show('history');ui.update()
        path=Path(folder)/'history.csv'
        with patch('tkinter.filedialog.asksaveasfilename',return_value=str(path)):click('Export CSV')
        with path.open(encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
        assert rows and not {'date','time'}.intersection(rows[0]) and all(r['source']=='AI simulation' for r in rows)
        ui.show('analytics');ui.update();click('Refresh')
        assert not errors,errors
        print('PASS settings, model selection, planner, restart, battery, bins, history, analytics, CSV, minimum layout')
    finally:ui.close()
