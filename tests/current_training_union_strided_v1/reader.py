"""All original raw reference, physical Oracle, lifetime and warning predicates for the new56."""
import json
from pathlib import Path
import binding,lifetime
HERE=Path(__file__).resolve().parent
ORIGINAL=binding.ROOT/"tests/unified3131_sgd_saved_v2/reader.py"
raw=binding.read(ORIGINAL,"652fb24fb63723e50bc593db448095a7f900fa82f695c71713ce4b3b103cfe89")
prior=dict(__name__="strided56_complete_original_reader",__file__=str(ORIGINAL))
exec(compile(raw,str(ORIGINAL),"exec",dont_inherit=True,optimize=0),prior)
previous=prior["source"].encode()
binding.need(binding.derive.pin(previous)=={"bytes":16511,"sha256":"fd24f5fe93cd7c2df4aad15fb9691f564236299f91d98726627337e7243ef4b6"},"entire original effective reader")
edits=json.loads("[[\"heptatorch.unified3131-sgd-saved.reference.v1\",\"heptatorch.current3151-sgd-strided.reference.v1\",1],[\"(events,errors,backwards)==(224,32,144)\",\"(events,errors,backwards)==(392,32,168)\",1],[\"==[56,224,192,32]\",\"==[56,392,360,32]\",1],[\"actual_cases=56,actual_events=224,actual_backward_calls=144\",\"actual_cases=56,actual_events=392,actual_backward_calls=168\",1],[\"PASS_FRESH56_SGD_SAVED_REFERENCE_AND_COMPLETE_ORACLE_CUSTODY\",\"PASS_FRESH56_STRIDED_SGD_REFERENCE_AND_COMPLETE_ORACLE_CUSTODY\",1],[\"result[\\\"actual_events\\\"]==224 and result[\\\"actual_backwards\\\"]==144\",\"result[\\\"actual_events\\\"]==392 and result[\\\"actual_backwards\\\"]==168\",1]]")
source,DERIVATION=binding.derive.apply(previous,edits,"whole original reader population-only inverse")
binding.need(binding.derive.pin(source.encode())=={"bytes":16515,"sha256":"9e9f3aa508c672f63243fc06d000220a9410b0d840a60f31ecb5788e43fa77a5"} and binding.read(ORIGINAL)==raw,"entire reader derivation and unchanged original")
warning_path=binding.HERE/"warning_admission.py"
binding.read(warning_path,"98353145dd23f25a6acc0f8df58b5b7e2658978bbafbfe8eb51bc68a40d58301")
warning=binding.load(warning_path,"strided56_actual_original_warning_admission")
scope=dict(__name__="strided56_complete_reference_reader",__file__=str(Path(__file__).resolve()),
 _REFERENCE_LIFETIME=lifetime.plan,_VALIDATE_WARNING_ROWS=warning.validate_rows)
exec(compile(source,str(ORIGINAL)+":whole-new56-population","exec",dont_inherit=True,optimize=0),scope)
clean,validate_rows,read_reference,full_capture_custody=(scope[k] for k in ("clean","validate_rows","read_reference","full_capture_custody"))
