import json, requests, time, threading
local=threading.local()
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
root=Path('dataset/TACO').resolve()
def fetch(im):
    p=root/im['file_name']
    if root not in p.absolute().parents or ".." in p.parts: raise ValueError(p)
    if p.exists(): return
    p.parent.mkdir(exist_ok=True)
    for attempt in range(3):
        try:
            if not hasattr(local,'client'): local.client=requests.Session()
            r=local.client.get(im['flickr_url'],timeout=60)
            r.raise_for_status()
            tmp=p.with_suffix('.part')
            tmp.write_bytes(r.content)
            with Image.open(tmp) as f: f.verify()
            tmp.replace(p)
            return
        except Exception as e:
            error=str(e)
            time.sleep(2**attempt)
    print(p,error,flush=True)
if __name__=='__main__':
    with ThreadPoolExecutor(6) as pool:
        images=json.loads((root/'annotations.json').read_bytes())['images']
        images.sort(key=lambda i: 'amazonaws' in i['flickr_url'])
        list(pool.map(fetch,images))

