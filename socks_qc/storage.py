import sqlite3,json,uuid
from datetime import datetime,timezone

def save_result(path,result):
    job=str(uuid.uuid4())
    status="blocked" if any(r.get("status")=="blocked" for r in result) else "needs_review"
    payload={"job_id":job,"status":status,"rows":result}
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, created_at TEXT NOT NULL, status TEXT NOT NULL, result_json TEXT NOT NULL)")
        db.execute("INSERT INTO jobs VALUES (?,?,?,?)",(job,datetime.now(timezone.utc).isoformat(),status,json.dumps(payload,default=str)))
    return payload
