from pathlib import Path
from collections import defaultdict
import hashlib,json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from PIL import Image,ImageDraw,ImageOps
from .waste_classifier import NAMES,material

D=Path('dataset')
R=Path('results')
def audit(convert=False):
    data=json.loads((D/'TACO/annotations.json').read_bytes())
    images={i['id']:i for i in data['images']}
    cats={i['id']:i['name'] for i in data['categories']}
    labels=defaultdict(list)
    issues=[]
    counts=[]
    for a in data['annotations']:
        i=a['image_id']
        im=images[i]
        w,h=im['width'],im['height']
        x,y,b,c=a['bbox']
        k=material(a['category_id'])
        counts.append((cats[a['category_id']],NAMES[k]))
        if min(x,y)<0 and min(x,y)>=-2:
            issues.append((i,"clipped",a["id"]))
            b,c=b+min(0,x),c+min(0,y)
            x,y=max(0,x),max(0,y)
        if not (0<=x<x+b<=w and 0<=y<y+c<=h):
            issues.append((i,'invalid bbox',a['id']))
            continue
        labels[i].append((k,x,y,b,c))
    df=pd.DataFrame(counts,columns=['category','material'])
    df.value_counts().to_csv(R/'categories.csv')
    df.material.value_counts().plot.bar()
    plt.tight_layout()
    plt.savefig(R/'materials.png')
    plt.close()
    seen={}
    valid=[]
    for i,im in images.items():
        p=D/'TACO'/im['file_name']
        if (D/'TACO').resolve() not in p.resolve().parents: raise ValueError(p)
        try:
            with Image.open(p) as raw:
                f=raw.convert('RGB')
                if f.size!=(im['width'],im['height']):
                    f=ImageOps.exif_transpose(raw).convert('RGB')
                if f.size!=(im['width'],im['height']): raise ValueError('size mismatch')
                digest=hashlib.sha256(f.tobytes()).hexdigest()
                if digest in seen:
                    issues.append((i,'duplicate',seen[digest]))
                    continue
                seen[digest]=i
                if len(valid)<3:
                    draw=ImageDraw.Draw(f)
                    for k,x,y,b,c in labels[i]:
                        draw.rectangle((x,y,x+b,y+c),outline='red',width=5)
                        draw.text((x,y),NAMES[k],fill='yellow',font_size=30)
                    f.thumbnail((800,800))
                    f.save(R/f'sample{i}.jpg')
                valid.append((i,p))
        except (OSError,ValueError) as e: issues.append((i,type(e).__name__,str(e)))
    pd.DataFrame(issues,columns=['image','issue','detail']).to_csv(R/'audit.csv',index=False)
    print(len(images),len(counts),len(valid),len(issues))
    if not convert: return df.material.value_counts()
    if any(t[1] not in ('duplicate','clipped') for t in issues): raise ValueError('Review results/audit.csv first')
    n=len(valid)
    hist=np.array([np.bincount([a[0] for a in labels[i]],minlength=5) for i,p in valid])
    rng=np.random.default_rng(42)
    def split():
        order=rng.permutation(n)
        if n>1000:
            # Keep the entire development subset out of the final test partition.
            eligible=[j for j in order if valid[j][0]>=100]
            test=set(eligible[:n-round(.85*n)])
            order=np.array([j for j in order if j not in test]+sorted(test))
        return np.split(order,[round(.7*n),round(.85*n)])
    def score(groups):
        return sum(np.square(hist[g].sum(0)/hist.sum(0)-len(g)/n).sum() for g in groups)
    groups=min((split() for _ in range(500)),key=score)
    rows=[]
    for name,g in zip(['train','val','test'],groups):
        if not hist[g].sum(0).all(): raise ValueError('Missing class')
        for sub in ['images','labels']: (D/sub/name).mkdir(parents=True,exist_ok=True)
        for j in g:
            i,p=valid[j]
            with Image.open(p) as raw:
                f=raw.convert('RGB')
                if f.width!=images[i]['width']: f=ImageOps.exif_transpose(raw).convert('RGB')
                w,h=f.size
                f.thumbnail((640,640))
                f.save(D/'images'/name/f'{i}.jpg',quality=95)
            lines=[f'{k} {(x+b/2)/w} {(y+c/2)/h} {b/w} {c/h}' for k,x,y,b,c in labels[i]]
            (D/'labels'/name/f'{i}.txt').write_text('\n'.join(lines))
            rows.append([i,name,*hist[j]])
        for sub,ext in [('images','jpg'),('labels','txt')]:
            assert {p.stem for p in (D/sub/name).glob('*.'+ext)}=={str(valid[j][0]) for j in g}
    table=pd.DataFrame(rows,columns=['id','split',*NAMES])
    table.to_csv(R/'split.csv',index=False)
    (D/'data.yaml').write_text('path: '+D.resolve().as_posix()+'\ntrain: images/train\nval: images/val\ntest: images/test\nnames: '+json.dumps(NAMES))
    return table.groupby('split')[NAMES].sum()
if __name__=='__main__': print(audit(True))


