"""Fail closed on mismatched benchmark index claims; no network or model loading."""
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/"labs"
def load(rel):
    p=(ROOT/rel).resolve()
    if not p.is_relative_to(ROOT) or not p.is_file():
        raise ValueError(f"Missing or unsafe path: {rel}")
    return json.loads(p.read_text(encoding="utf-8"))
def get(obj,path):
    for k in path:obj=obj[k]
    return obj
def main():
    rows=load("benchmarks.json")["entries"]
    seen=set();checks=measured=pending=0
    for row in rows:
        ident=row["id"]
        assert ident not in seen,ident
        seen.add(ident)
        source=(ROOT/row["source"]).resolve()
        assert source.is_relative_to(ROOT) and source.is_file(),source
        if row["status"]=="pending":
            assert row["receipt"] is None and not row["metrics"] and row["run_path"] is None,ident
            pending+=1
            continue
        assert row["status"]=="measured" and row["metrics"],ident
        receipt=load(row["receipt"])
        assert type(row["run_id"]) is int and row["run_id"]>0
        assert get(receipt,row["run_path"])==row["run_id"],ident
        measured+=1
        for metric in row["metrics"]:
            actual=get(receipt,metric["path"])
            value=metric["value"]
            if type(value) is bool:
                assert type(actual) is bool and actual==value,metric
            else:
                assert type(actual) in (int,float) and type(value) in (int,float),metric
                assert math.isfinite(actual) and math.isfinite(value)
                assert actual==value,(ident,metric["name"],actual,value)
            checks+=1
    assert measured>0
    print(f"PASS: {len(rows)} labs, {measured} measured receipts, {pending} pending, {checks} metric assertions")
if __name__=="__main__":main()
