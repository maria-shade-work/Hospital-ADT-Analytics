import json
from datetime import datetime

def records(payload): return [json.loads(line) for line in payload.decode().splitlines() if line.strip()]

def normalize(db,r):
    eid,pid,visit,kind,ward=(r[k] for k in ('event_id','patient_id','visit_id','event_type','ward'))
    if not all((eid,pid,visit,ward)) or kind not in ('admit','transfer','discharge'): raise ValueError('Invalid ADT event')
    ts=datetime.fromisoformat(r['timestamp'])
    if ts.utcoffset() is None: raise ValueError('Timestamp requires timezone')
    from datetime import timezone
    ts=ts.astimezone(timezone.utc).isoformat()
    previous=db.execute('SELECT patient_id,event_type,event_time FROM events WHERE visit_id=? ORDER BY event_time DESC LIMIT 1',(visit,)).fetchone()
    existing=db.execute('SELECT patient_id,visit_id,event_type,ward,event_time FROM events WHERE event_id=?',(eid,)).fetchone()
    if existing:
        if existing!=(pid,visit,kind,ward,ts): raise ValueError('Conflicting event ID')
        return
    if (previous is None and kind!='admit') or (previous and (previous[0]!=pid or previous[1]=='discharge' or ts<=previous[2] or kind=='admit')): raise ValueError('Invalid visit sequence')
    db.execute('INSERT INTO events VALUES (?,?,?,?,?,?)',(eid,pid,visit,kind,ward,ts))
