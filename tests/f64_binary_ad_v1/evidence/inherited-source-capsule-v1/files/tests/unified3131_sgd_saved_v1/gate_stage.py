#!/usr/bin/env python3
"""Entire original resource profile, process supervisor and full population native/pure gate."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/"tests/f64_inplace_ad_saved_v1/gate_stage.py"
raw=ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest()!="ebdb1166311b07497281e162f970d5e9c7483ed0b003c5f17adb82395751a9c4":raise ValueError("whole original full resource gate")
edits=json.loads("[[\"heptatorch.f64-saved-full-native-resource.v1\",\"heptatorch.unified3131-sgd-saved-full-resource.v1\",1],[\"heptatorch.f64-saved-full-gate-attempt.v1\",\"heptatorch.unified3131-sgd-saved-full-gate-attempt.v1\",1],[\"PASS_105_NATIVE_F64_SAVED_CASES\",\"PASS_56_NATIVE_F64_SGD_SAVED_INTERACTIONS\",1],[\"report[\\\"cases\\\"]==report[\\\"sessions\\\"]==105\",\"report[\\\"cases\\\"]==report[\\\"sessions\\\"]==56\",1],[\"report[\\\"actual_backward_calls\\\"]==321 and report[\\\"genuine_Saved_errors\\\"]==24\",\"report[\\\"actual_backward_calls\\\"]==144 and report[\\\"genuine_Saved_errors\\\"]==32 and report[\\\"actual_sgd_calls\\\"]==64 and report[\\\"actual_zero_none_calls\\\"]==report[\\\"actual_zero_inplace_calls\\\"]==8\",1]]")
source=raw.decode()
for a,b,n in edits:
 if source.count(a)!=n or b in source:raise ValueError("whole source resource forward")
 source=source.replace(a,b)
inverse=source
for a,b,n in reversed(edits):
 if inverse.count(b)!=n:raise ValueError("whole source resource reverse")
 inverse=inverse.replace(b,a)
if inverse.encode()!=raw or ORIGINAL.read_bytes()!=raw:raise ValueError("entire original resource implementation and profile")
DERIVATION=dict(original_sha256=hashlib.sha256(raw).hexdigest(),effective_sha256=hashlib.sha256(source.encode()).hexdigest(),whole_original_source_inverse=True,all_original_resource_thresholds_and_timeouts_unchanged=True)
scope=dict(__name__="unified3131_original_complete_resource",__file__=str(Path(__file__).resolve()))
exec(compile(source,str(HERE/"effective-gate-stage.py"),"exec",dont_inherit=True,optimize=0),scope)
main=scope["main"]
if __name__=="__main__":main()
