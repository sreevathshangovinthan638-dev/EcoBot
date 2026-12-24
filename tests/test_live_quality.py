import unittest
import numpy as np
import cv2
from src.live_quality import prepare, Stable
class Live(unittest.TestCase):
    def test_blackout(self):
        self.assertFalse(prepare(np.full((240,320,3),7,np.uint8))[1])
    def test_lowlight(self):
        frame=cv2.imread('dataset/images/val/839.jpg')
        dark=(frame*.32).astype(np.uint8)
        lifted,valid,msg=prepare(dark)
        self.assertTrue(valid,msg)
        self.assertGreater(lifted.mean(),dark.mean())
    def test_blur(self):
        flat=np.tile(np.linspace(30,200,320,dtype=np.uint8),(240,1))
        self.assertFalse(prepare(cv2.cvtColor(flat,cv2.COLOR_GRAY2BGR))[1])
    def test_stable(self):
        gate=Stable()
        box=(.5,.45,'plastic',.91)
        self.assertIsNone(gate.update([box],.75))
        self.assertIsNone(gate.update([(.1,.2,'metal',.85)],.75))
        self.assertIsNone(gate.update([box],.75))
        self.assertEqual(gate.update([box],.75),box)
        self.assertIsNone(gate.update([(.5,.45,'plastic',.75)],.75))
