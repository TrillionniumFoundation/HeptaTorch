"""Whole original reader specialized only by the explicit complete text inverse."""
import hashlib,json
from pathlib import Path
import lifetime
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/"tests/f64_inplace_ad_saved_v1/reader.py"
raw=ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest()!="5111ca4712d77a619fe594022ec420f7de78334cf9c2d1d895c16d98be6440fb":raise ValueError("whole original reader")
edits=json.loads("[[\"len(rows)==len(observed)==105\",\"len(rows)==len(observed)==56\",1],[\"   else:binding.need(event[\\\"before\\\"][\\\"leaf\\\"]==event[\\\"after\\\"][\\\"leaf\\\"],\\\"whole input unchanged by backward, clear or public release\\\")\",\"   elif event[\\\"action\\\"]!=\\\"sgd\\\":binding.need(event[\\\"before\\\"][\\\"leaf\\\"]==event[\\\"after\\\"][\\\"leaf\\\"],\\\"whole input unchanged by every non-SGD action\\\")\",1],[\"   if event[\\\"action\\\"]==\\\"clear\\\":\",\"   if event[\\\"action\\\"]==\\\"sgd\\\":\\n    before,after=event[\\\"before\\\"],event[\\\"after\\\"]\\n    binding.need(event[\\\"status\\\"]==\\\"success\\\" and event[\\\"optimizer_step_had_gradient\\\"]==(before[\\\"leaf_gradient\\\"] is not None),\\\"whole actual SGD status\\\")\\n    if before[\\\"leaf_gradient\\\"] is None:binding.need(before==after,\\\"SGD without a gradient is a complete no-op\\\")\\n    else:\\n     binding.need(after[\\\"leaf\\\"][\\\"snapshot\\\"][\\\"version\\\"]==before[\\\"leaf\\\"][\\\"snapshot\\\"][\\\"version\\\"]+1,\\\"one actual SGD parameter Version increment\\\")\\n     for key in (\\\"tensor_impl\\\",\\\"storage_impl\\\",\\\"tensor_data_ptr\\\",\\\"storage_data_ptr\\\"):\\n      binding.need(after[\\\"leaf\\\"][\\\"identity\\\"][key]==before[\\\"leaf\\\"][\\\"identity\\\"][key],\\\"same complete parameter identity through SGD\\\")\\n     for key in (\\\"shape\\\",\\\"strides\\\",\\\"offset\\\",\\\"numel\\\",\\\"storage_bytes\\\"):\\n      binding.need(after[\\\"leaf\\\"][\\\"snapshot\\\"][key]==before[\\\"leaf\\\"][\\\"snapshot\\\"][key],\\\"all parameter geometry through SGD\\\")\\n     binding.need(after[\\\"leaf_gradient\\\"]==before[\\\"leaf_gradient\\\"] and after[\\\"target_gradient\\\"]==before[\\\"target_gradient\\\"],\\\"SGD preserves both complete gradient values\\\")\\n   elif event[\\\"action\\\"]==\\\"zero-none\\\":\\n    binding.need(event[\\\"status\\\"]==\\\"success\\\" and event[\\\"zero_grad_set_to_none\\\"] is True and event[\\\"after\\\"][\\\"leaf_gradient\\\"] is None and event[\\\"after\\\"][\\\"target_gradient\\\"]==event[\\\"before\\\"][\\\"target_gradient\\\"],\\\"actual optimizer None clear\\\")\\n   elif event[\\\"action\\\"]==\\\"zero-inplace\\\":\\n    binding.need(event[\\\"status\\\"]==\\\"success\\\" and event[\\\"zero_grad_set_to_none\\\"] is False and event[\\\"after\\\"][\\\"target_gradient\\\"]==event[\\\"before\\\"][\\\"target_gradient\\\"],\\\"actual optimizer in-place zero\\\")\\n    a,b=event[\\\"before\\\"][\\\"leaf_gradient\\\"],event[\\\"after\\\"][\\\"leaf_gradient\\\"]\\n    if a is None:binding.need(b is None and event[\\\"before\\\"]==event[\\\"after\\\"],\\\"in-place zero does not allocate an absent gradient\\\")\\n    else:\\n     binding.need(b is not None and b[\\\"snapshot\\\"][\\\"version\\\"]==a[\\\"snapshot\\\"][\\\"version\\\"]+1,\\\"actual gradient zero Version\\\")\\n     for key in (\\\"tensor_impl\\\",\\\"storage_impl\\\",\\\"tensor_data_ptr\\\",\\\"storage_data_ptr\\\"):\\n      binding.need(a[\\\"identity\\\"][key]==b[\\\"identity\\\"][key],\\\"in-place zero keeps every complete gradient physical identity\\\")\\n   for values in (\\\"held_gradients_before\\\",\\\"held_gradients_after\\\"):\\n    for value in event[values]:clean(value)\\n   if event[\\\"action\\\"] in (\\\"sgd\\\",\\\"zero-none\\\") or event[\\\"status\\\"]==\\\"error\\\":\\n    binding.need(event[\\\"held_gradients_before\\\"]==event[\\\"held_gradients_after\\\"],\\\"every complete independently held gradient unchanged\\\")\\n   if event[\\\"action\\\"]==\\\"clear\\\":\",1],[\"(events,errors,backwards)==(438,24,321)\",\"(events,errors,backwards)==(224,32,144)\",1],[\"heptatorch.f64-inplace-ad-saved.reference.v1\",\"heptatorch.unified3131-sgd-saved.reference.v1\",1],[\"==[105,438,414,24]\",\"==[56,224,192,32]\",1],[\"len(lines)==105\",\"len(lines)==56\",1],[\"actual_cases=105,actual_events=438,actual_backward_calls=321\",\"actual_cases=56,actual_events=224,actual_backward_calls=144\",1],[\"PASS_FRESH105_REFERENCE_AND_COMPLETE_ORACLE_CUSTODY\",\"PASS_FRESH56_SGD_SAVED_REFERENCE_AND_COMPLETE_ORACLE_CUSTODY\",1],[\"result[\\\"actual_cases\\\"]==105 and result[\\\"actual_events\\\"]==438 and result[\\\"actual_backwards\\\"]==321 and result[\\\"actual_errors\\\"]==24\",\"result[\\\"actual_cases\\\"]==56 and result[\\\"actual_events\\\"]==224 and result[\\\"actual_backwards\\\"]==144 and result[\\\"actual_errors\\\"]==32\",1],[\"  events+=len(row[\\\"results\\\"]);errors+=case_errors;backwards+=row[\\\"actual_backward_calls\\\"]\",\"  binding.need(row[\\\"actual_sgd_calls\\\"]==sum(a==\\\"sgd\\\" for a in sample[\\\"actions\\\"]) and row[\\\"actual_zero_none_calls\\\"]==sum(a==\\\"zero-none\\\" for a in sample[\\\"actions\\\"]) and row[\\\"actual_zero_inplace_calls\\\"]==sum(a==\\\"zero-inplace\\\" for a in sample[\\\"actions\\\"]) and row[\\\"optimizer_lr_word\\\"]==sample[\\\"lr_word\\\"] and row[\\\"graph_held_across_every_optimizer_step\\\"],\\\"every actual optimizer action and unchanged graph ownership\\\")\\n  _REFERENCE_LIFETIME(sample,row)\\n  events+=len(row[\\\"results\\\"]);errors+=case_errors;backwards+=row[\\\"actual_backward_calls\\\"]\",1]]")
source=raw.decode()
for before,after,count in edits:
 if source.count(before)!=count or after in source:raise ValueError("reader forward cardinality")
 source=source.replace(before,after)
inverse=source
for before,after,count in reversed(edits):
 if inverse.count(after)!=count:raise ValueError("reader inverse cardinality")
 inverse=inverse.replace(after,before)
if inverse.encode()!=raw or ORIGINAL.read_bytes()!=raw:raise ValueError("entire original reader inverse")
DERIVATION=dict(original_sha256=hashlib.sha256(raw).hexdigest(),effective_sha256=hashlib.sha256(source.encode()).hexdigest(),whole_original_source_inverse=True)
import importlib.util as _warning_import
_warning_path=HERE/"warning_admission.py"
_warning_raw=_warning_path.read_bytes()
_warning_pin=json.loads((HERE/"warning-lock.json").read_bytes())["admission_source"]
if len(_warning_raw)!=_warning_pin["bytes"] or hashlib.sha256(_warning_raw).hexdigest()!=_warning_pin["sha256"]:raise ValueError("whole warning capture helper")
_warning_spec=_warning_import.spec_from_file_location("sgd_saved_complete_warning_admission",_warning_path)
_warning=_warning_import.module_from_spec(_warning_spec)
_warning_spec.loader.exec_module(_warning)
if _warning_path.read_bytes()!=_warning_raw:raise ValueError("warning helper unchanged through import")
warning_edits=json.loads('[[" binding.need((events,errors,backwards)==(224,32,144),\\"whole fixed observation aggregation\\")\\n", " binding.need((events,errors,backwards)==(224,32,144),\\"whole fixed observation aggregation\\")\\n _VALIDATE_WARNING_ROWS(rows,observed,check_current=False)\\n", 1], [" proof[\\"complete_P8_capture_and_current_readback\\"]=full_capture_custody(directory)\\n", " proof[\\"complete_P8_capture_and_current_readback\\"]=full_capture_custody(directory)\\n proof[\\"complete_actual_warning_admission\\"]=_VALIDATE_WARNING_ROWS(rows,observed,check_current=True)\\n", 1]]')
_unmodified_effective=source
for _a,_b,_n in warning_edits:
 if source.count(_a)!=_n or _b in source:raise ValueError("warning-only forward cardinality")
 source=source.replace(_a,_b)
_warning_inverse=source
for _a,_b,_n in reversed(warning_edits):
 if _warning_inverse.count(_b)!=_n:raise ValueError("warning-only inverse cardinality")
 _warning_inverse=_warning_inverse.replace(_b,_a)
if _warning_inverse!=_unmodified_effective:raise ValueError("entire original SGD Saved effective source restored")
DERIVATION["warning_admission"]=dict(whole_previous_effective_source_inverse=True,
 previous_effective_sha256=hashlib.sha256(_unmodified_effective.encode()).hexdigest(),
 actual_effective_sha256=hashlib.sha256(source.encode()).hexdigest(),
 original_numeric_Owner_lifetime_and_process_predicates_unchanged=True,
 original_strict_stderr_unchanged=True, original_TORCH_WARN_ONCE_unchanged=True,
 native_executed=False,Torch_executed=False)
scope=dict(__name__="unified3131_reader",__file__=str(Path(__file__).resolve()))
scope["_VALIDATE_WARNING_ROWS"]=_warning.validate_rows
scope["_REFERENCE_LIFETIME"]=lifetime.plan
exec(compile(source,str(HERE/"effective-reader.py"),"exec",dont_inherit=True,optimize=0),scope)
clean=scope["clean"]
validate_rows=scope["validate_rows"]
read_reference=scope["read_reference"]
full_capture_custody=scope["full_capture_custody"]
