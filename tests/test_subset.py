"""Integration check on actual downloaded images, isolated from production splits."""
import json,tempfile,os
from pathlib import Path
from unittest.mock import patch
from unittest import TestCase
from src import prepare

class RealSubset(TestCase):
    def test_convert(self):
        root=Path('dataset/TACO')
        data=json.loads((root/'annotations.json').read_bytes())
        data['images']=data['images'][:100]
        ids={im['id'] for im in data['images']}
        data['annotations']=[a for a in data['annotations'] if a['image_id'] in ids]
        with tempfile.TemporaryDirectory(dir='results') as tmp:
            dst=Path(tmp)
            for im in data['images']:
                p=dst/'TACO'/im['file_name']
                p.parent.mkdir(parents=True,exist_ok=True)
                os.link(root/im['file_name'],p)
            (dst/'TACO/annotations.json').write_text(json.dumps(data))
            with patch.object(prepare,'D',dst),patch.object(prepare,'R',dst):
                table=prepare.audit(True)
            self.assertTrue((table>0).all().all())
            files=list((dst/'labels').glob('*/*.txt'))
            self.assertEqual(len(files),100)
            self.assertEqual(len({p.stem for p in files}),100)
            for p in files:
                for line in p.read_text().splitlines():
                    k,x,y,w,h=map(float,line.split())
                    self.assertTrue(0<=k<5 and 0<w<=1 and 0<h<=1)
                    self.assertTrue(w/2-1e-6<=x<=1-w/2+1e-6 and h/2-1e-6<=y<=1-h/2+1e-6)
