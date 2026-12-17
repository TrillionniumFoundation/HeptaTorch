#!/usr/bin/env python3
"""Entire original3600s full resource gate with exact48-case acceptance."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE))
import binding,admission
ORIGINAL=ROOT/"tests/f64_inplace_ad_saved_v1/gate_stage.py"
raw=binding.read(ORIGINAL,'ebdb1166311b07497281e162f970d5e9c7483ed0b003c5f17adb82395751a9c4')
source,DERIVATION=admission.cold.derive.apply(raw,[('Bound the complete105-case native or full replay without changing any inner predicate.', 'Bound all48 empty-gradient SGD cases with every original process and resource predicate.', 1), ('import binding\n', 'import binding\nimport admission\n', 1), ('heptatorch.f64-saved-full-native-resource.v1', 'heptatorch.f64-empty48-full-native-resource.v1', 1), ('heptatorch.f64-saved-full-gate-attempt.v1', 'heptatorch.f64-empty48-full-gate-attempt.v1', 1), ('PASS_105_NATIVE_F64_SAVED_CASES', 'PASS_48_NATIVE_F64_EMPTY_SGD', 1), ('report["cases"]==report["sessions"]==105', 'report["cases"]==report["sessions"]==48', 1), ('report["actual_backward_calls"]==321 and report["genuine_Saved_errors"]==24', 'report["actual_backward_calls"]==0 and report["actual_sgd_calls"]==144 and report["prefix_rollbacks"]==336 and report["stale_capability_rejections"]==96', 1), ('all105 complete actual numeric or pure sessions', 'all48 complete actual numeric or pure sessions', 1), ('FAIL_COMPLETE_F64_SAVED_GATE_RETAINED', 'FAIL_COMPLETE_F64_EMPTY48_GATE_RETAINED', 1)],"whole original full resource gate for empty48")
binding.need(binding.pin(source.encode())=={'bytes': 4576, 'sha256': 'c978922d8ce3406da906d7f0b443f1d7017d4a77f3dbe520b07573487c0cc67c'},"complete original resource and process implementation")
scope=dict(__name__="empty48_complete_resource_gate",__file__=str(HERE/"gate_stage.py"))
exec(compile(source,str(ORIGINAL)+":empty48","exec",dont_inherit=True,optimize=0),scope)
main=scope["main"]
if __name__=="__main__":main()
