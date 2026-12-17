#!/usr/bin/env python3
"""Whole frozen1692 baseline derivative with new image/opcode admission and strict success counts."""
import ast
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASELINE_SOURCE=HERE/"baseline.py"
BASELINE_SHA="af3a92224a38e7e32b5226cb5190dfb62ceeba6466d2d6dc955105b1df696aaa"
DERIVATION_SPECIFICATION=HERE/"native-edits.json"

def derive():
    raw=BASELINE_SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=BASELINE_SHA:
        raise ValueError("entire frozen1692 baseline producer")
    encoded=DERIVATION_SPECIFICATION.read_bytes()
    specification=json.loads(encoded)
    if specification["original_sha256"]!=BASELINE_SHA:
        raise ValueError("whole original derivation identity")
    source=raw
    for edit in specification["edits"]:
        before,after=edit["before"].encode(),edit["after"].encode()
        if source.count(before)!=edit["count"] or after in source:
            raise ValueError("complete counted native edit: "+edit["name"])
        source=source.replace(before,after)
    inverse=source
    for edit in reversed(specification["edits"]):
        before,after=edit["before"].encode(),edit["after"].encode()
        if inverse.count(after)!=edit["count"]:
            raise ValueError("whole native inverse occurrence count")
        inverse=inverse.replace(after,before)
    if inverse!=raw:
        raise ValueError("every original baseline byte recovered")
    def definitions(value):
        text=value.decode()
        return {node.name:ast.get_source_segment(text,node) for node in ast.parse(text).body
                if isinstance(node,(ast.ClassDef,ast.FunctionDef))}
    old,new=definitions(raw),definitions(source)
    unchanged=("load","Runner","command","view_command","alias_command","state","derive_original_steps","arguments")
    if any(old[name]!=new[name] for name in unchanged):
        raise ValueError("all original complete numerical, Owner, transport and literal-input functions unchanged")
    reconstructed_execute=new["execute"]
    for edit in reversed(specification["edits"]):
        if edit["name"].startswith("case_"):
            reconstructed_execute=reconstructed_execute.replace(edit["after"],edit["before"])
    if reconstructed_execute!=old["execute"]:
        raise ValueError("entire case execution unchanged except three outcome labels")
    if BASELINE_SOURCE.read_bytes()!=raw or DERIVATION_SPECIFICATION.read_bytes()!=encoded:
        raise ValueError("complete frozen derivation inputs stable")
    proof=dict(original=dict(bytes=len(raw),sha256=BASELINE_SHA),
        specification=dict(bytes=len(encoded),sha256=hashlib.sha256(encoded).hexdigest()),
        derived=dict(bytes=len(source),sha256=hashlib.sha256(source).hexdigest()),
        complete_original_inverse=True,whole_unchanged_functions=list(unchanged),
        complete_case_execution_unchanged_except_labels=True,numerical_predicates_unchanged=True,
        actual_population_or_reference_modified=False)
    return source,proof

_source,DERIVATION=derive()
_scope={"__name__":"heptatorch_complete_layout1692_native2436","__file__":str(HERE/"native.py"),"DERIVATION":DERIVATION}
exec(compile(_source,str(HERE/"derived-native2436.py"),"exec"),_scope)
for _key,_value in _scope.items():
    if not _key.startswith("__"):
        globals()[_key]=_value

if __name__=="__main__":
    main()
