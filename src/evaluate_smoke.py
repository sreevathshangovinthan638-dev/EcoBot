from pathlib import Path
import pandas as pd
from .model import load
def evaluate():
    model=load('smoke')
    out=Path('results/smoke_test')
    if (out/'metrics.csv').exists(): return pd.read_csv(out/'metrics.csv')
    metrics=model.val(data=str(Path('dataset/smoke/data.yaml').resolve()),split='test',imgsz=320,
        device='cpu',batch=4,workers=0,plots=True,project=str(out.parent.resolve()),name=out.name,exist_ok=True)
    p,r,m50,m95=metrics.box.mean_results()
    df=pd.DataFrame([dict(images=15,precision=p,recall=r,macro_f1=metrics.box.f1.mean(),mAP50=m50,mAP50_95=m95)])
    df.to_csv(out/'metrics.csv',index=False)
    sample=sorted(Path('dataset/smoke/images/test').glob('*.jpg'))[0]
    model.predict(str(sample),imgsz=320,save=True,project=str(out.resolve()),name='example',verbose=False)
    return df
if __name__=='__main__': print(evaluate())
