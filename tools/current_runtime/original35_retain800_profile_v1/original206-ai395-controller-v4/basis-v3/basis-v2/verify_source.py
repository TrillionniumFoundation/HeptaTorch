#!/usr/bin/env python3
"""Verify every entire original-to-current source derivation without native execution."""
import ast,hashlib,json
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(ok,msg):
    if not ok:raise ValueError("complete header source inverse: "+msg)
def definitions(raw):
    lines=raw.splitlines(keepends=True)
    return {n.name:b"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
def verify(root):
    root=Path(root);controllers=json.loads((root/"controller-v1-to-v2-inverses.json").read_bytes())
    items=[
        ("basis-transition.py","transition_current3836_v1.py",json.loads((root/"transition-reader-inverse.json").read_bytes())),
        ("basis-prepare_execution.py","prepare_execution_header_v1.py",json.loads((root/"preparer-inverse.json").read_bytes())),
        ("basis-run_prepare-v1.py","run_prepare.py",controllers["run_prepare"]),
        ("basis-run_supervised-v1.py","run_supervised.py",controllers["run_supervised"]),
    ]
    rows=[]
    for original_name,derived_name,proof in items:
        old=(root/original_name).read_bytes();new=(root/derived_name).read_bytes()
        need(pin(old)==proof["original"]and pin(new)==proof["derived"],"entire endpoint identities")
        value=old
        for e in proof["edits"]:
            a,b=e["before"].encode(),e["after"].encode()
            need(value.count(a)==1,"one complete forward context");value=value.replace(a,b,1)
        need(value==new,"entire declared forward result")
        for e in reversed(proof["edits"]):
            a,b=e["before"].encode(),e["after"].encode()
            need(value.count(b)==1,"one complete reverse context");value=value.replace(b,a,1)
        need(value==old,"entire original source, including every assertion")
        rows.append(dict(original=original_name,derived=derived_name,original_pin=pin(old),derived_pin=pin(new),edits=len(proof["edits"]),whole_forward_and_inverse_exact=True))
    before=definitions((root/"basis-prepare_execution.py").read_bytes())
    after=definitions((root/"prepare_execution_header_v1.py").read_bytes())
    need(before.keys()==after.keys()and {n for n in before if before[n]!=after[n]}=={"prepare"}and before["source_transition"]==after["source_transition"],"unchanged original source_transition and remaining original functions")
    before=definitions((root/"basis-transition.py").read_bytes());after=definitions((root/"transition_current3836_v1.py").read_bytes())
    need(set(after)==set(before)|{"source_header"}and {n for n in before if before[n]!=after[n]}=={"bodies","restore"},"exact two envelope changes and one explicit helper")
    lock=json.loads((root/"basis-source-lock.json-v1").read_bytes());mapping={"basis-process.py":"basis-process.py","basis-prepare_execution.py":"basis-prepare_execution.py","run_prepare.py":"basis-run_prepare-v1.py","run_supervised.py":"basis-run_supervised-v1.py"}
    need(len(lock["files"])==4 and {r["path"]for r in lock["files"]}==set(mapping),"complete previous four source inputs")
    for row in lock["files"]:need(pin((root/mapping[row["path"]]).read_bytes())=={k:row[k]for k in("bytes","sha256")},"entire unchanged prior controller package")
    return dict(status="PASS_ALL_COMPLETE_ORIGINAL_SOURCE_INVERSES_ONLY",files=rows,original_source_transition_body_unchanged=True,original_process_supervisor_unchanged=True,whole_previous_controller_package_preserved=True,actual_compiled_source_or_image_changed=False,numerical_qualification_transferred=False)

