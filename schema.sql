CREATE TABLE IF NOT EXISTS batches(digest TEXT PRIMARY KEY, source TEXT NOT NULL, accepted INTEGER NOT NULL, rejected INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS raw_records(digest TEXT REFERENCES batches(digest), row_num INTEGER, payload TEXT NOT NULL, PRIMARY KEY(digest,row_num));
CREATE TABLE IF NOT EXISTS rejects(digest TEXT, row_num INTEGER, reason TEXT NOT NULL, PRIMARY KEY(digest,row_num), FOREIGN KEY(digest,row_num) REFERENCES raw_records(digest,row_num));
CREATE TABLE IF NOT EXISTS events(event_id TEXT PRIMARY KEY,patient_id TEXT NOT NULL,visit_id TEXT NOT NULL,event_type TEXT CHECK(event_type IN ('admit','transfer','discharge')),ward TEXT NOT NULL,event_time TEXT NOT NULL,UNIQUE(visit_id,event_time));
