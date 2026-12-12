import argparse, json, sqlite3, uuid
from datetime import datetime, timezone
from pathlib import Path
from .qc import check

def main():
    p = argparse.ArgumentParser()
    p.add_argument("input", type=Path)
    p.add_argument("--db", required=True, type=Path)
    a = p.parse_args()
    if a.input.stat().st_size > 5_000_000:
        p.error("input exceeds 5 MB")
    rows = json.loads(a.input.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or not rows:
        p.error("expected nonempty JSON array")
    job = str(uuid.uuid4())
    with sqlite3.connect(a.db) as db:
        db.execute("CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, created_at TEXT NOT NULL, status TEXT NOT NULL, result_json TEXT NOT NULL)")
        db.execute("INSERT INTO jobs VALUES (?,?,?,?)", (job, datetime.now(timezone.utc).isoformat(), "running", "{}"))
        db.commit()
        try:
            result = check(rows)
            status = "blocked" if any(r["findings"] for r in result) else "needs_review"
            payload = {"job_id":job,"status":status,"rows":result}
            db.execute("UPDATE jobs SET status=?,result_json=? WHERE id=?", (status,json.dumps(payload),job))
        except Exception:
            db.execute("UPDATE jobs SET status='failed' WHERE id=?", (job,))
            db.commit()
            raise
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 2 if status == "blocked" else 0

if __name__ == "__main__":
    raise SystemExit(main())
