import sqlite3,datetime
def record(uid,category,confidence,x,y,status,duration,battery,fill,reason,mode='simulation',db='logs/events.db'):
    now=datetime.datetime.now().isoformat(timespec='seconds')
    con=sqlite3.connect(db)
    try:
        with con:
            con.execute("""CREATE TABLE IF NOT EXISTS events(
             id TEXT PRIMARY KEY NOT NULL CHECK(length(id)>0),date TEXT,time TEXT,
             category TEXT NOT NULL CHECK(category IN ('plastic','paper','cardboard','metal','other')),
             confidence REAL NOT NULL CHECK(confidence BETWEEN 0 AND 1),
             x REAL NOT NULL CHECK(x BETWEEN 0 AND 1),y REAL NOT NULL CHECK(y BETWEEN 0 AND 1),
             status TEXT CHECK(status IN ('collected','failed','observed')),
             duration REAL NOT NULL CHECK(duration>=0),battery REAL CHECK(battery BETWEEN 0 AND 100),
             fill REAL CHECK(fill BETWEEN 0 AND 100),reason TEXT,
             mode TEXT CHECK(mode IN ('simulation','camera','physical')))""")
            con.execute('INSERT INTO events VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(id) DO NOTHING',
                (uid,*now.split('T'),category,confidence,x,y,status,duration,battery,fill,reason,mode))
    finally: con.close()
