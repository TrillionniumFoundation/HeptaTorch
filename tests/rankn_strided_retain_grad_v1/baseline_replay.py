#!/usr/bin/env python3
"""Read every retained1908 old2436 raw frame using the complete original transport."""
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASELINE_REPLAY_SOURCE=HERE.parent/"rankn_strided_chained_layout_v1/baseline_replay.py"
DERIVATION_SPECIFICATION=HERE/"baseline-replay-edits.json"
def derive():
    raw=BASELINE_REPLAY_SOURCE.read_bytes();encoded=DERIVATION_SPECIFICATION.read_bytes()
    specification=json.loads(encoded)
    if hashlib.sha256(raw).hexdigest()!=specification["original_sha256"]:
        raise ValueError("whole frozen original complete baseline reader")
    source=raw
    for edit in specification["edits"]:
        before,after=edit["before"].encode(),edit["after"].encode()
        if source.count(before)!=edit["count"] or after in source:
            raise ValueError("whole counted retained reader edit: "+edit["name"])
        source=source.replace(before,after)
    inverse=source
    for edit in reversed(specification["edits"]):
        before,after=edit["before"].encode(),edit["after"].encode()
        if inverse.count(after)!=edit["count"]:raise ValueError("whole retained reader inverse")
        inverse=inverse.replace(after,before)
    if inverse!=raw:raise ValueError("every original complete reader byte recovered")
    if BASELINE_REPLAY_SOURCE.read_bytes()!=raw or DERIVATION_SPECIFICATION.read_bytes()!=encoded:
        raise ValueError("complete original and specification unchanged")
    return source,dict(original=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),
        specification=dict(bytes=len(encoded),sha256=hashlib.sha256(encoded).hexdigest()),
        derived=dict(bytes=len(source),sha256=hashlib.sha256(source).hexdigest()),
        complete_original_inverse=True,whole_transport_and_owner_predicates_unchanged=True)
_source,DERIVATION=derive()
_scope={"__name__":"heptatorch_retained1908_complete_baseline_reader",
    "__file__":str(HERE/"baseline_replay.py"),"DERIVATION":DERIVATION,
    "BASELINE_REPLAY_SOURCE":BASELINE_REPLAY_SOURCE,"DERIVATION_SPECIFICATION":DERIVATION_SPECIFICATION}
exec(compile(_source,str(HERE/"derived-retained1908-baseline-reader.py"),"exec"),_scope)
for _key,_value in _scope.items():
    if not _key.startswith("__"):globals()[_key]=_value
if __name__=="__main__":main()
