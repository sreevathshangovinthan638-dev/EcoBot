import sys,time,traceback,sqlite3,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.studio import Studio
from PIL import ImageGrab
from unittest.mock import patch,MagicMock
from src import studio_data as data
import tempfile
root=Path('results/screenshots')
root.mkdir(parents=True,exist_ok=True)
app=Studio()
errors=[]
def error(*exc):
    traceback.print_exception(*exc)
    errors.append(exc)
app.report_callback_exception=error
def pump(delay):
    until=time.monotonic()+delay
    while time.monotonic()<until:
        app.update();time.sleep(.02)
def shot(name):
    pump(.3)
    x,y=app.winfo_rootx(),app.winfo_rooty()
    for attempt in range(3):
        try:
            ImageGrab.grab(window=int(app.wm_frame(),16)).save(root/('studio_'+name+'.png'))
            break
        except OSError:
            pump(.1)
    else:
        print('Capture unavailable',name);return
    print('captured',name,flush=True)
def wait_job():
    start=time.time()
    while app.worker.is_alive() and time.time()-start<80:pump(.1)
    pump(.25)
    assert not app.worker.is_alive()
try:
    for _,k in app.pages:
        app.show(k);pump(.1)
        if k in ['home','settings','models','compare','analytics','history']:shot(k)
    app.show('robot');app.cfg['speed']=100;app.toggle();pump(1.55)
    app.toggle();shot('robot')
    app.show('bins');shot('bins')
    app.show('image')
    app.model.set('baseline_10')
    app.detect('dataset/images/val/839.jpg');wait_job()
    print(app.hint['text'],flush=True)
    assert app.pred and len(app.pred[1])==2
    shot('image')
    app.transfer();app.toggle()
    pump(1.1);shot('ai')
    for _ in range(120):
        if not app.playing:break
        pump(.1)
    assert (app.world.done,app.world.failed)==(1,1)
    shot('sorted')
    with sqlite3.connect('logs/ai_world.db') as c:
        assert c.execute('select sorted,rejected from sessions where id=?',(app.world.run,)).fetchone()==(1,1)
    import cv2
    app.show('camera')
    mock=MagicMock()
    mock.isOpened.return_value=True
    mock.read.side_effect=[(True,cv2.imread('dataset/images/val/839.jpg')),(False,None)]
    with patch('cv2.VideoCapture',return_value=mock),patch('src.data_logger.record') as tracked:
        app.detect(None);wait_job()
    assert 'disconnected' in app.hint['text'] and mock.release.called and tracked.called
    app.show('image')
    app.detect('not-an-image.jpg');wait_job()
    assert not app.pred
    app.geometry('950x585+0+0')
    for _,k in app.pages:
        app.show(k);pump(.07)
        if k in ['home','robot','models']:shot(k+'_small')
    assert not errors
    print('PASS')
finally:app.close()
