import argparse, csv, hashlib, json, sqlite3
from pathlib import Path
from transform import records, normalize
BASE = Path(__file__).resolve().parent

def run(source, database):
    source, database = Path(source), Path(database)
    database.parent.mkdir(parents=True, exist_ok=True)
    payload = source.read_bytes()
    digest = hashlib.sha256(payload).hexdigest()
    with sqlite3.connect(database) as db:
        db.execute('PRAGMA foreign_keys=ON')
        db.executescript((BASE/'sql/schema.sql').read_text())
        db.executescript((BASE/'sql/marts.sql').read_text())
        if db.execute('SELECT 1 FROM batches WHERE digest=?',(digest,)).fetchone():
            return {'status':'already_loaded','digest':digest}
        rows = records(payload)
        accepted = rejected = 0
        with db:
            db.execute('INSERT INTO batches VALUES (?,?,?,?)',(digest,source.name,0,0))
            for n, row in enumerate(rows,1):
                db.execute('INSERT INTO raw_records VALUES (?,?,?)',(digest,n,json.dumps(row)))
                db.execute('SAVEPOINT row_load')
                try:
                    normalize(db,row)
                except (ValueError, KeyError, TypeError, sqlite3.IntegrityError) as exc:
                    db.execute('ROLLBACK TO row_load')
                    db.execute('INSERT INTO rejects VALUES (?,?,?)',(digest,n,str(exc)))
                    rejected += 1
                else:
                    accepted += 1
                finally:
                    db.execute('RELEASE row_load')
            db.execute('UPDATE batches SET accepted=?,rejected=? WHERE digest=?',(accepted,rejected,digest))
        return {'status':'loaded','accepted':accepted,'rejected':rejected,'digest':digest}

def export(database, destination):
    destination = Path(destination); destination.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(database) as db:
        for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type='view' ORDER BY name"):
            cursor = db.execute('SELECT * FROM "'+name+'"')
            with (destination/(name+'.csv')).open('w',newline='') as f:
                writer=csv.writer(f); writer.writerow([c[0] for c in cursor.description]); writer.writerows(cursor)

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--input',type=Path,required=True); parser.add_argument('--db',type=Path,default=BASE/'output/warehouse.db'); parser.add_argument('--export',type=Path,default=BASE/'output/marts')
    args=parser.parse_args(); print(json.dumps(run(args.input,args.db),indent=2)); export(args.db,args.export)
