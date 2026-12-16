#!/usr/bin/env python3
"""Complete retained1908 native byte replay through the whole original baseline reader."""
import ast
import hashlib
import importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASELINE_WRAPPER=HERE/"baseline_replay.py"
BASELINE_WRAPPER_SHA="521a798ce31ef09a1b2adbc5dc152d2290b82ecd4010de017d2ab7d3d4e5a0bd"
EDITS=[
  [
    "\"\"\"Reconstruct every old2436 baseline frame and complete Owner without native execution.\"\"\"",
    "\"\"\"Reconstruct every native1908 retained-gradient frame and complete Owner without execution.\"\"\"",
    1
  ],
  [
    "HERE/\"baseline.py\"",
    "HERE/\"native.py\"",
    1
  ],
  [
    "\"heptatorch.retained1908.old2436-baseline.v1\"",
    "\"heptatorch.retained1908.native-differential.v1\"",
    1
  ],
  [
    "\"OPEN_OLD2436_RETAINED_GRADIENT_DIFFERENTIAL\"",
    "\"PASS_NATIVE1908_RETAINED_NONLEAF_GRADIENT_DIFFERENTIAL\"",
    1
  ],
  [
    "report[\"retained_nonleaf_gradients_qualified\"] is False",
    "report[\"retained_nonleaf_gradients_qualified\"] is True",
    1
  ],
  [
    "\"whole old2436 differential remains explicitly OPEN\"",
    "\"complete native1908 actual differential is successful\"",
    1
  ],
  [
    "    binary,build_path=a.runtime.resolve(strict=True),a.build_report.resolve(strict=True)\n",
    "    need(report[\"counts\"][\"cases_attempted\"]==report[\"counts\"][\"cases_completed\"]==report[\"counts\"][\"full_agreements\"]==1908\n         and report[\"counts\"][\"capture_failures\"]==report[\"counts\"][\"actual_mismatches\"]==0\n         and report[\"counts\"][\"backward_success\"]==7632 and report[\"counts\"][\"backward_refusals\"]==0\n         and report[\"counts\"][\"retention_success\"]==11880 and report[\"counts\"][\"retention_refusals\"]==0,\n         \"all fixed retained1908 report counters before raw replay\")\n    binary,build_path=a.runtime.resolve(strict=True),a.build_report.resolve(strict=True)\n",
    1
  ],
  [
    "        BASELINE_REPLAY_SOURCE,DERIVATION_SPECIFICATION}",
    "        BASELINE_REPLAY_SOURCE,DERIVATION_SPECIFICATION,BASELINE_WRAPPER}",
    1
  ],
  [
    "\"heptatorch.retained1908.old2436-baseline-readback.v1\"",
    "\"heptatorch.retained1908.native-readback.v1\"",
    1
  ],
  [
    "\"PASS_COMPLETE_OLD2436_RETAINED_BASELINE_RAW_READBACK\"",
    "\"PASS_COMPLETE_NATIVE1908_RETAINED_RAW_READBACK\"",
    1
  ],
  [
    "old2436_retained_nonleaf_gradient_gap_remains_open=True",
    "native2478_retained_gradients_validated_by_complete_raw_replay=True",
    1
  ]
]

raw=BASELINE_WRAPPER.read_bytes()
if hashlib.sha256(raw).hexdigest()!=BASELINE_WRAPPER_SHA:raise ValueError("whole retained baseline reader wrapper")
spec=importlib.util.spec_from_file_location("retained1908_baseline_whole_reader",BASELINE_WRAPPER)
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
original,parent_proof=base.derive();source=original.decode()
for before,after,count in EDITS:
 if source.count(before)!=count or after in source:raise ValueError("whole counted native reader adaptation")
 source=source.replace(before,after)
inverse=source
for before,after,count in reversed(EDITS):
 if inverse.count(after)!=count:raise ValueError("whole native reader inverse cardinality")
 inverse=inverse.replace(after,before)
if inverse.encode()!=original or BASELINE_WRAPPER.read_bytes()!=raw:raise ValueError("entire baseline reader recovered")
def definitions(text):
 return {n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
before,after=definitions(original.decode()),definitions(source)
if before["Replay"]!=after["Replay"]:raise ValueError("entire original raw request/response/Owner replay remains unchanged")
DERIVATION=dict(original_wrapper=dict(bytes=len(raw),sha256=BASELINE_WRAPPER_SHA),parent_derivation=parent_proof,
 derived=dict(bytes=len(source.encode()),sha256=hashlib.sha256(source.encode()).hexdigest()),
 complete_original_inverse=True,complete_transport_predicates_unchanged=True,numerical_comparators_changed=False,
 edits=[dict(before=a,after=b,count=c) for a,b,c in EDITS])
scope={"__name__":"retained2478_complete_native_raw_reader","__file__":str(Path(__file__).resolve()),
 "BASELINE_WRAPPER":BASELINE_WRAPPER,"BASELINE_REPLAY_SOURCE":base.BASELINE_REPLAY_SOURCE,
 "DERIVATION_SPECIFICATION":base.DERIVATION_SPECIFICATION,"DERIVATION":DERIVATION}
exec(compile(source,str(HERE/"derived-native-replay.py"),"exec"),scope)
for name,value in scope.items():
 if not name.startswith("__"):globals()[name]=value
if __name__=="__main__":main()
