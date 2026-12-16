#!/usr/bin/env python3
"""Complete reversible successor of the original1692 baseline raw reader."""
import ast
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASELINE_READER=HERE/"baseline_replay.py"
BASELINE_READER_SHA="af2ff2469640170bb22af355c9f27939707dfbb1458d19ae8675e091e082922e"
DERIVATION_SPEC=HERE/"replay-edits.json"
def derive():
    original=BASELINE_READER.read_bytes()
    if hashlib.sha256(original).hexdigest()!=BASELINE_READER_SHA:
        raise ValueError("every original complete1692 baseline reader byte")
    encoded=DERIVATION_SPEC.read_bytes();specification=json.loads(encoded)
    if specification["original_sha256"]!=BASELINE_READER_SHA:
        raise ValueError("complete original reader identity")
    source=original
    for edit in specification["edits"]:
        before,after=edit["before"].encode(),edit["after"].encode()
        if source.count(before)!=edit["count"] or after in source:
            raise ValueError("complete reader edit: "+edit["name"])
        source=source.replace(before,after)
    inverse=source
    for edit in reversed(specification["edits"]):
        before,after=edit["before"].encode(),edit["after"].encode()
        if inverse.count(after)!=edit["count"]:
            raise ValueError("complete reader inverse occurrence count")
        inverse=inverse.replace(after,before)
    if inverse!=original:
        raise ValueError("entire original reader recovered")
    def attempt(raw):
        text=raw.decode()
        return next(ast.get_source_segment(text,node) for node in ast.parse(text).body
            if isinstance(node,ast.ClassDef) and node.name=="Replay")
    if attempt(original)!=attempt(source):
        raise ValueError("complete original attempted-frame transport unchanged")
    if BASELINE_READER.read_bytes()!=original or DERIVATION_SPEC.read_bytes()!=encoded:
        raise ValueError("whole reader inputs stable")
    return source,dict(original=dict(bytes=len(original),sha256=BASELINE_READER_SHA),
        specification=dict(bytes=len(encoded),sha256=hashlib.sha256(encoded).hexdigest()),
        derived=dict(bytes=len(source),sha256=hashlib.sha256(source).hexdigest()),
        complete_original_inverse=True,whole_original_attempt_transport_unchanged=True,
        entire_original_case_and_owner_comparisons_unchanged=True)
_source,READBACK_DERIVATION=derive()
_scope={"__name__":"heptatorch_full2436_raw_reader","__file__":str(HERE/"replay.py"),
        "READBACK_DERIVATION":READBACK_DERIVATION}
exec(compile(_source,str(HERE/"derived-replay2436.py"),"exec"),_scope)
for _name,_value in _scope.items():
    if not _name.startswith("__"):
        globals()[_name]=_value
if __name__=="__main__":
    main()
