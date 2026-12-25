"""Exercise the one-click photo workflow with local weights and verify its SQLite record."""
import sqlite3
import sys
import time
import tkinter as tk
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.studio import Studio


def find_button(parent):
    if isinstance(parent, tk.Button) and parent['text'] == 'Run AI demo':
        return parent
    for child in parent.winfo_children():
        found = find_button(child)
        if found is not None:
            return found


def check():
    app = Studio()
    app.withdraw()
    errors = []
    app.report_callback_exception = lambda *args: errors.append(args)
    app.cfg.update(speed=100, threshold=75)
    try:
        app.update()
        button = find_button(app)
        with patch.object(app, 'available', []):
            button.invoke()
            assert app.page == 'home' and app.worker is None
        button.invoke()
        deadline = time.monotonic() + 100
        while time.monotonic() < deadline:
            app.update()
            assert app.winfo_exists() and not errors, errors
            if app.page == 'ai' and app.world and not app.world.items and not app.playing:
                break
            time.sleep(.025)
        else:
            raise AssertionError(app.note['text'])
        assert app.pred[3:] == ('photo', 'baseline_10')
        print([(k,round(c,4)) for _,_,k,c in app.pred[1]])
        with sqlite3.connect('logs/ai_world.db') as con:
            result = con.execute('SELECT sorted,rejected FROM sessions WHERE id=?',
                                 (app.world.run,)).fetchone()
        assert result == (1,1), result
        print('PASS real photo, automated simulation, SQLite', result)
    finally:
        app.close()


if __name__ == '__main__':
    check()

