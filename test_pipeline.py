import unittest, tempfile, sqlite3
from pathlib import Path
from pipeline import run, export, BASE

class IntegrationTest(unittest.TestCase):
    def test_batch_quality_and_replay(self):
        with tempfile.TemporaryDirectory() as temp:
            db=Path(temp)/'warehouse.db'; source=BASE/'data/events.ndjson'
            result=run(source,db)
            self.assertEqual((result['accepted'],result['rejected']),(4,1))
            self.assertEqual(run(source,db)['status'],'already_loaded')
            with sqlite3.connect(db) as conn:
                self.assertEqual(conn.execute('SELECT COUNT(*) FROM raw_records').fetchone()[0],5)
                self.assertEqual(conn.execute('SELECT COUNT(*) FROM rejects').fetchone()[0],1)
                self.assertEqual(conn.execute('SELECT SUM(active_visits) FROM ward_census').fetchone()[0],1)
            export(db,Path(temp)/'marts')
            self.assertTrue(list((Path(temp)/'marts').glob('*.csv')))

if __name__=='__main__': unittest.main()
