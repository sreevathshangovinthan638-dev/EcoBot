import unittest,sqlite3,tempfile
from pathlib import Path
import numpy as np
from src.simulation import run,VirtualPort
from src.robot_control import Link,decide
from src.data_logger import record
from src.waste_classifier import material
from src.image_quality import quality
from src.object_tracking import Tracks
class Pipeline(unittest.TestCase):
    def test_quality(self):
        self.assertEqual([quality(np.full((40,40,3),i,np.uint8)) for i in [0,130,255]],['dark','blurry','overexposed'])
        self.assertEqual(quality(None),'invalid')
        self.assertEqual(quality(np.random.default_rng(1).integers(0,256,(64,64,3),dtype=np.uint8)),'ok')
    def test_mapping(self):
        self.assertEqual(list(map(material,[4,30,17,10,1])),list(range(5)))
    def test_gate(self):
        self.assertEqual(decide('paper',.75,.5,30,80,0,.75)[1],'confidence')
        self.assertEqual(decide('metal',.9,.5,float('nan'),80,0,.75)[1],'obstacle')
    def test_link(self):
        p=VirtualPort()
        p.readline=lambda:b''
        with self.assertRaises(TimeoutError): Link(p).send('STATUS')
        with self.assertRaises(ValueError): Link(p).send('PICK')
    def test_tracks(self):
        t=Tracks()
        self.assertEqual([t.first(i) for i in [None,3,3,5]],[False,True,False,True])
    def test_scenario(self):
        with tempfile.TemporaryDirectory() as folder:
            db=Path(folder)/'events.db'
            run(db)
            c=sqlite3.connect(db)
            try:
                self.assertEqual(c.execute("select count(distinct category) from events where status='collected'").fetchone()[0],5)
                self.assertEqual({r[0] for r in c.execute("select reason from events where status='failed'")},{'battery','obstacle','confidence','full','emergency'})
                for _ in range(2): record('same','metal',.8,.2,.3,'failed',2,85,0,'test',db=db)
                self.assertEqual(c.execute('select count(*) from events').fetchone()[0],11)
                with self.assertRaises(sqlite3.IntegrityError): record('bad','metal',2,.2,.3,'failed',2,85,0,'test',db=db)
            finally: c.close()
