"""UI control test with synthetic events only. No access to a camera or project event store."""
import sys,time
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path.cwd()))
from src.studio import Studio,data
from PIL import Image
app=Studio()
app.cfg['speed']=100
app.model.set('baseline_10')
def pump(sec):
    end=time.monotonic()+sec
    while time.monotonic()<end:
        app.update()
        time.sleep(.015)
try:
    with patch('src.studio.threading.Thread.start'),patch('src.studio.save'),patch('src.world.record'):
        app.show('camera')
        app.auto_start(True)
        assert app.demo45 and app.cfg['threshold']==75
        app.halt()
        assert not app.demo45
        app.auto_start(True)
        app.show('home')
        assert not app.demo45
        app.show('camera')
        app.auto_start(True)
        for i in range(2):
            app.present(Image.new('RGB',(10,10)),[(.2,.2,'plastic',.54)],'test','camera','baseline_10')
        pump(2)
        assert app.page=='ai' and app.world.threshold==.45
        pump(6)
        assert app.world.done==1 and app.world.threshold==.75
        assert data.options()['threshold']==75
        print('PASS one simulated pickup, stop, page change, restored 75%')
finally:app.destroy()
