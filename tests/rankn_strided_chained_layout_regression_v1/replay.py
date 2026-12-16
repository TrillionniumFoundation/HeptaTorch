#!/usr/bin/env python3
"""Run every complete original replay predicate with the new local image adapter."""
import hashlib
import json
from pathlib import Path
import sys

_WRAPPER=Path(__file__).resolve()
_FROZEN=_WRAPPER.parent.parent/"rankn_strided_autograd_v1/replay.py"
_EXPECTED="54f822097072b38b0f0c123b36f391f2784daebb5791cefd59a46a068fe678b7"
_BYTES=_FROZEN.read_bytes()
if hashlib.sha256(_BYTES).hexdigest()!=_EXPECTED:
    raise ValueError("entire frozen original replay producer")
_NAMESPACE=dict(__name__="strided2398_original_replay",__file__=str(_WRAPPER))
exec(compile(_BYTES,str(_WRAPPER.parent/"unchanged-replay.py"),"exec"),_NAMESPACE)
for _name,_value in _NAMESPACE.items():
    if not _name.startswith("__"):
        globals()[_name]=_value
_ORIGINAL_MAIN=_NAMESPACE["main"]


def main():
    before=_WRAPPER.read_bytes()
    _ORIGINAL_MAIN()
    if _FROZEN.read_bytes()!=_BYTES or _WRAPPER.read_bytes()!=before:
        raise ValueError("whole original replay and adapter unchanged")
    output=Path(sys.argv[sys.argv.index("--output")+1])
    (output/"whole-original-replay.py").write_bytes(_BYTES)
    report=dict(schema="heptatorch.strided2398.original-replay-source.v1",
        status="PASS_COMPLETE_ORIGINAL_SOURCE_UNCHANGED",original_path=str(_FROZEN),
        bytes=len(_BYTES),sha256=_EXPECTED,complete_original_inverse=True,
        source_edits=0,original_predicates_changed=False,
        native_admission_derivation=native.DERIVATION)
    (output/"whole-source-inverse.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")


if __name__=="__main__":
    main()
