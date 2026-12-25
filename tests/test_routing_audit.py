import unittest
from src.routing_audit import reference
class Audit(unittest.TestCase):
    def test_reject_ambiguous(self):
        self.assertEqual(reference(.4,.4,[('metal',.4,.4,.5,.4),('other',.4,.4,.3,.3)]),(None,'ambiguous'))
    def test_outside(self):
        self.assertEqual(reference(0,0,[('plastic',.5,.5,.2,.2)]),(None,'outside'))
    def test_single(self):
        self.assertEqual(reference(.55,.5,[('paper',.5,.5,.2,.2)]),(0,'paper'))
