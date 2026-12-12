import argparse, json
from .storage import save_result
from .workbook import read_table, reconcile
def main():
    p=argparse.ArgumentParser()
    p.add_argument("plan")
    p.add_argument("actual")
    p.add_argument("--mapping",required=True)
    p.add_argument("--db",required=True)
    a=p.parse_args()
    with open(a.mapping,encoding="utf-8") as f:
        m=json.load(f)
    result=reconcile(read_table(a.plan,m["plan"]),read_table(a.actual,m["actual"]))
    print(json.dumps(save_result(a.db,result),ensure_ascii=False,indent=2,default=str))
    return 2 if any(r["status"]=="blocked" for r in result) else 0
if __name__=="__main__":
    raise SystemExit(main())
