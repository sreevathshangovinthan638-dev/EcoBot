import unittest,tempfile
from pathlib import Path
from src.planning import plan
from src.world import World

class Planners(unittest.TestCase):
    def test_paths(self):
        for algo in ('A*','Dijkstra'):
            path,n=plan((0,0),(2,0),{(1,0)},algo)
            self.assertEqual(len(path),5)
            self.assertNotIn((1,0),path)
            self.assertFalse(plan((0,0),(2,0),{(1,0),(0,1)},algo)[0])
    def test_dynamic(self):
        with tempfile.TemporaryDirectory() as tmp:
            for algo in ('A*','Dijkstra'):
                w=World(algo,db=Path(tmp)/'sim.db')
                for _ in range(200):
                    w.step()
                    self.assertNotIn(w.pos,w.walls|{w.moving})
                self.assertEqual((w.done,w.failed),(5,1))
                self.assertEqual(sum(w.fill.values()),50)
    def test_limits(self):
        with tempfile.TemporaryDirectory() as tmp:
            w=World(db=Path(tmp)/'sim.db')
            w.energy=10
            w.step()
            self.assertEqual(w.pos,(1,6))
            w.energy=100
            w.fill['plastic']=90
            w.step()
            self.assertEqual(w.status,'Full bin')
