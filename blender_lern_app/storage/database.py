from __future__ import annotations
import json,sqlite3
from pathlib import Path
from ..core.runtime import data_dir
class ProgressStore:
    def __init__(self,path:Path):
        self.path=path; path.parent.mkdir(parents=True,exist_ok=True)
        with self.db() as d:
            d.execute("CREATE TABLE IF NOT EXISTS progress(lesson_id TEXT PRIMARY KEY,completed INTEGER DEFAULT 0,attempts INTEGER DEFAULT 0,last_result TEXT)")
            d.execute("CREATE TABLE IF NOT EXISTS projects(id TEXT PRIMARY KEY,title TEXT,path TEXT DEFAULT '',notes TEXT DEFAULT '')")
            d.execute("CREATE TABLE IF NOT EXISTS achievements(id TEXT PRIMARY KEY,unlocked_at TEXT DEFAULT CURRENT_TIMESTAMP)")
            d.execute("CREATE TABLE IF NOT EXISTS quiz_results(id INTEGER PRIMARY KEY,quiz_id TEXT,score REAL,total REAL,created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
    @classmethod
    def default(cls): return cls(data_dir()/"progress.sqlite3")
    def db(self): return sqlite3.connect(self.path)
    def get(self,lid):
        with self.db() as d: r=d.execute("SELECT completed,attempts,last_result FROM progress WHERE lesson_id=?",(lid,)).fetchone()
        return {"completed":bool(r[0]),"attempts":r[1],"last_result":json.loads(r[2]) if r[2] else None} if r else {"completed":False,"attempts":0,"last_result":None}
    def record(self,lid,result):
        old=self.get(lid)
        with self.db() as d: d.execute("INSERT INTO progress VALUES(?,?,?,?) ON CONFLICT(lesson_id) DO UPDATE SET completed=MAX(progress.completed,excluded.completed),attempts=excluded.attempts,last_result=excluded.last_result",(lid,int(old["completed"] or result.get("passed",False)),old["attempts"]+1,json.dumps(result,ensure_ascii=False)))
    def all_progress(self):
        with self.db() as d: rows=d.execute("SELECT lesson_id,completed,attempts FROM progress").fetchall()
        return {r[0]:{"completed":bool(r[1]),"attempts":r[2]} for r in rows}
    def save_project(self,pid,title,path="",notes=""):
        with self.db() as d: d.execute("INSERT OR REPLACE INTO projects VALUES(?,?,?,?)",(pid,title,path,notes))
    def projects(self):
        with self.db() as d: return d.execute("SELECT id,title,path,notes FROM projects ORDER BY title").fetchall()
