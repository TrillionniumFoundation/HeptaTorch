#!/usr/bin/env python3
"""Verify each full original builder inverse and unchanged resource limits."""
import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
    if not v:raise ValueError(m)
def main():
    record=json.loads((HERE/"build-controller-derivations.json").read_bytes())
    need(len(record["records"])==6,"all three complete layers of original builders")
    results=[]
    for row in record["records"]:
        raw=(HERE/row["basis"]).read_bytes();new=(HERE/row["target"]).read_bytes()
        need(pin(raw)==row["original"] and pin(new)==row["derived"],"whole builder identities")
        text=raw.decode()
        for change in row["changes"]:
            need(text.count(change["before"])==change["count"],"exact forward replacement count")
            text=text.replace(change["before"],change["after"])
        need(text.encode()==new,"entire derived builder")
        for change in reversed(row["changes"]):
            need(text.count(change["after"])==change["count"],"exact inverse count")
            text=text.replace(change["after"],change["before"])
        need(text.encode()==raw,"whole original builder recovered")
        before=ast.parse(raw);after=ast.parse(new)
        for var in ("BAD","LIMITS","RESOURCE","SUPERVISOR"):
            def assignment(tree):
                return [ast.dump(n.value,include_attributes=False) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==var for t in n.targets)]
            need(assignment(before)==assignment(after),"original "+var+" retained")
        results.append(dict(target=row["target"],original=row["original"],derived=row["derived"],complete_inverse=True))
    print(json.dumps(dict(status="PASS_COMPLETE_ORIGINAL_BUILD_AND_RESOURCE_INVERSES",records=results,original_limits_and_failure_predicates_unchanged=True),sort_keys=True))
if __name__=="__main__":main()
