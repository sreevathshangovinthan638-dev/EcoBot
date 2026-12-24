import tempfile,sqlite3,unittest
from pathlib import Path
from src.run_stats import save
from src.world import World
class Sessions(unittest.TestCase):
    def test_event_and_session_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            db=Path(tmp)/'world.db'
            w=World(db=db)
            w.planners={'A*'}
            for _ in range(150):
                if not w.items: break
                w.step()
                save(w,'scripted')
            con=sqlite3.connect(db)
            try:
                self.assertEqual(con.execute('PRAGMA integrity_check').fetchone()[0],'ok')
                self.assertEqual(con.execute('select sorted,rejected,remaining from sessions').fetchall(),[(5,1,0)])
                self.assertEqual(con.execute('select count(distinct category) from events where status="collected"').fetchone()[0],5)
                self.assertEqual(con.execute('select count(*) from events').fetchone()[0],6)
            finally: con.close()
    def test_block_then_clear(self):
        w=World()
        w.walls.update({(0,6),(2,6),(1,5),(1,7)})
        w.step()
        self.assertEqual(w.pos,(1,6))
        self.assertEqual(w.status,'Blocked - waiting')
        w.walls.remove((1,5))
        w.step()
        self.assertEqual(w.pos,(1,5))
