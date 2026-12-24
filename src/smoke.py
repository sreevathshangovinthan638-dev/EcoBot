"""One authorized small run, isolated from full dataset and evaluation."""
import json,os
from pathlib import Path
import pandas as pd
from . import prepare
from ultralytics import YOLO
import torch

def subset():
    source=Path('dataset/TACO')
    data=json.loads((source/'annotations.json').read_bytes())
    assert len(data['images'])==1500 and len(data['annotations'])==4784
    print('Available',sum((source/i['file_name']).is_file() for i in data['images']),'of 1500')
    dst=Path('dataset/smoke')
    data['images']=data['images'][:100]
    ids={i['id'] for i in data['images']}
    data['annotations']=[a for a in data['annotations'] if a['image_id'] in ids]
    assert len(data['annotations'])==302
    for im in data['images']:
        p=dst/'TACO'/im['file_name']
        p.parent.mkdir(parents=True,exist_ok=True)
        if not p.exists(): os.link(source/im['file_name'],p)
    (dst/'TACO/annotations.json').write_text(json.dumps(data))
    save=prepare.D,prepare.R
    try:
        prepare.D=dst
        prepare.R=Path('results/smoke_data')
        prepare.R.mkdir(exist_ok=True)
        print(prepare.audit(True))
        assert pd.read_csv(prepare.R/'audit.csv').empty
        assert pd.read_csv(prepare.R/'split.csv').split.value_counts().to_dict()=={'train':70,'val':15,'test':15}
    finally: prepare.D,prepare.R=save
    return str((dst/'data.yaml').resolve())

def train():
    if Path('models/smoke').exists(): raise FileExistsError('One run only')
    yaml=subset()
    torch.set_num_threads(4)
    m=YOLO('models/yolov8n.pt')
    m.train(data=yaml,epochs=3,imgsz=320,batch=4,workers=0,device='cpu',amp=False,
        project=str(Path('models').resolve()),name='smoke',seed=42,save=True,
        mosaic=0,plots=True,cache=False)
if __name__=='__main__': train()
