#!/usr/bin/env python3
"""Fresh complete SGD/Saved observations; the original whole Oracle lifecycle is preserved."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/"tests/f64_inplace_ad_saved_v1/reference.py"
raw=ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest()!="7abb052af8d20678919fa65466bd9bcc7e198c83ace97aa9c44991391f4bf1bd":raise ValueError("whole original Saved105 reference source")
edits=json.loads("[[\"    import gc\\n\",\"    import gc, struct\\n\",1],[\"    if sample[\\\"retained\\\"]:\\n        target.retain_grad()\\n\",\"    if sample[\\\"retained\\\"]:\\n        target.retain_grad()\\n    learning_rate = struct.unpack(\\\"<f\\\", struct.pack(\\\"<I\\\", sample[\\\"lr_word\\\"]))[0]\\n    optimizer = torch.optim.SGD([leaf], lr=learning_rate, momentum=0, weight_decay=0,\\n                                dampening=0, nesterov=False, foreach=False, fused=False)\\n    pin.need(struct.pack(\\\"<f\\\", optimizer.param_groups[0][\\\"lr\\\"]) == struct.pack(\\\"<I\\\", sample[\\\"lr_word\\\"]),\\n             \\\"actual optimizer uses the exact declared binary32 learning rate\\\")\\n\",1],[\"        result = dict(action=action, status=\\\"success\\\", before=before)\\n\",\"        result = dict(action=action, status=\\\"success\\\", before=before,\\n                      held_gradients_before=[value(gradient) for gradient in held_gradients])\\n\",1],[\"        elif action == \\\"clear\\\":\\n\",\"        elif action == \\\"sgd\\\":\\n            optimizer.step()\\n            current = state()\\n            if before[\\\"leaf_gradient\\\"] is None:\\n                pin.need(current == before, \\\"SGD without a gradient changes no observed object or Version\\\")\\n            else:\\n                pin.need(current[\\\"leaf\\\"][\\\"snapshot\\\"][\\\"version\\\"] == before[\\\"leaf\\\"][\\\"snapshot\\\"][\\\"version\\\"] + 1,\\n                         \\\"actual optimizer step changes parameter Version exactly once, including empty or zero gradients\\\")\\n                pin.need(current[\\\"leaf_gradient\\\"] == before[\\\"leaf_gradient\\\"]\\n                         and current[\\\"target_gradient\\\"] == before[\\\"target_gradient\\\"],\\n                         \\\"SGD preserves both complete gradient objects\\\")\\n                for key in (\\\"tensor_impl\\\", \\\"storage_impl\\\", \\\"tensor_data_ptr\\\", \\\"storage_data_ptr\\\"):\\n                    pin.need(current[\\\"leaf\\\"][\\\"identity\\\"][key] == before[\\\"leaf\\\"][\\\"identity\\\"][key],\\n                             \\\"SGD preserves each complete parameter physical identity\\\")\\n                for key in (\\\"shape\\\", \\\"strides\\\", \\\"offset\\\", \\\"numel\\\", \\\"storage_bytes\\\"):\\n                    pin.need(current[\\\"leaf\\\"][\\\"snapshot\\\"][key] == before[\\\"leaf\\\"][\\\"snapshot\\\"][key],\\n                             \\\"SGD preserves all parameter geometry and storage extent\\\")\\n            result[\\\"optimizer_step_had_gradient\\\"] = before[\\\"leaf_gradient\\\"] is not None\\n        elif action in (\\\"zero-none\\\", \\\"zero-inplace\\\"):\\n            to_none = action == \\\"zero-none\\\"\\n            optimizer.zero_grad(set_to_none=to_none)\\n            current = state()\\n            pin.need(current[\\\"leaf\\\"] == before[\\\"leaf\\\"] and current[\\\"target\\\"] == before[\\\"target\\\"]\\n                     and current[\\\"target_gradient\\\"] == before[\\\"target_gradient\\\"],\\n                     \\\"optimizer zero_grad modifies only the parameter gradient\\\")\\n            if to_none:\\n                pin.need(current[\\\"leaf_gradient\\\"] is None, \\\"actual zero_grad(None) clears only the binding\\\")\\n            elif before[\\\"leaf_gradient\\\"] is None:\\n                pin.need(current == before, \\\"actual zero_grad(False) with no gradient is an exact no-op\\\")\\n            else:\\n                a, b = before[\\\"leaf_gradient\\\"], current[\\\"leaf_gradient\\\"]\\n                pin.need(b is not None and b[\\\"snapshot\\\"][\\\"version\\\"] == a[\\\"snapshot\\\"][\\\"version\\\"] + 1,\\n                         \\\"actual zero_grad(False) mutates the existing gradient Version\\\")\\n                for key in (\\\"tensor_impl\\\", \\\"storage_impl\\\", \\\"tensor_data_ptr\\\", \\\"storage_data_ptr\\\"):\\n                    pin.need(a[\\\"identity\\\"][key] == b[\\\"identity\\\"][key], \\\"zero_grad(False) keeps the actual gradient object\\\")\\n            result[\\\"zero_grad_set_to_none\\\"] = to_none\\n        elif action == \\\"clear\\\":\\n\",1],[\"        result[\\\"after\\\"] = state()\\n\",\"        result[\\\"after\\\"] = state()\\n        result[\\\"held_gradients_after\\\"] = [value(gradient) for gradient in held_gradients]\\n        if action in (\\\"sgd\\\", \\\"zero-none\\\") or result[\\\"status\\\"] == \\\"error\\\":\\n            pin.need(result[\\\"held_gradients_before\\\"] == result[\\\"held_gradients_after\\\"],\\n                     \\\"all independently held gradient objects survive no-gradient, SGD and refusal events unchanged\\\")\\n\",1],[\"    final = state()\\n    leaf = constant = None\\n\",\"    final = state()\\n    optimizer = None\\n    leaf = constant = None\\n\",1],[\"        actual_Torch_executed=True, native_executed=False,\\n\",\"        actual_Torch_executed=True, native_executed=False,\\n        actual_sgd_calls=sum(action == \\\"sgd\\\" for action in sample[\\\"actions\\\"]),\\n        actual_zero_none_calls=sum(action == \\\"zero-none\\\" for action in sample[\\\"actions\\\"]),\\n        actual_zero_inplace_calls=sum(action == \\\"zero-inplace\\\" for action in sample[\\\"actions\\\"]),\\n        optimizer_lr_word=sample[\\\"lr_word\\\"], graph_held_across_every_optimizer_step=True,\\n\",1],[\"heptatorch.f64-inplace-ad-saved.\",\"heptatorch.current3151-sgd-strided.\",1],[\"fixed[\\\"cases\\\"] == 105\",\"fixed[\\\"cases\\\"] == 56\",1],[\"fixed[\\\"calls\\\"] == 438\",\"fixed[\\\"calls\\\"] == 392\",1],[\"cases=105, events=438, forward_calls=105, backward_calls=321, error_events=24,\",\"cases=56, events=392, forward_calls=56, backward_calls=168, error_events=32,\",1],[\"for before, after, count in edits:\",\"edits.append((\\\"fcntl.flock(lock, fcntl.LOCK_EX)\\\", \\\"fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)\\\", 1))\\nfor before, after, count in edits:\",1]]")
source=raw.decode()
for before,after,count in edits:
 if source.count(before)!=count or after in source:raise ValueError("whole interaction reference forward cardinality")
 source=source.replace(before,after)
inverse=source
for before,after,count in reversed(edits):
 if inverse.count(after)!=count:raise ValueError("whole interaction reference reverse cardinality")
 inverse=inverse.replace(after,before)
if inverse.encode()!=raw or ORIGINAL.read_bytes()!=raw:raise ValueError("entire original reference restored")
DERIVATION=dict(original_bytes=len(raw),original_sha256=hashlib.sha256(raw).hexdigest(),effective_sha256=hashlib.sha256(source.encode()).hexdigest(),whole_original_reference_inverse=True,original_process_loaded_files_and_Oracle_predicates_preserved=True,shared_lock_identity_preserved=True,nonblocking_exclusion_explicit=True,new_literal_layout_population_and_optimizer_actions=True,source_derivation_not_numerical_qualification=True)
import importlib.util as _warning_import
_warning_path=HERE/"warning_admission.py"
_warning_raw=_warning_path.read_bytes()
_warning_pin=json.loads((HERE/"warning-lock.json").read_bytes())["admission_source"]
if len(_warning_raw)!=_warning_pin["bytes"] or hashlib.sha256(_warning_raw).hexdigest()!=_warning_pin["sha256"]:raise ValueError("whole warning capture helper")
_warning_spec=_warning_import.spec_from_file_location("strided_sgd_complete_warning_admission",_warning_path)
_warning=_warning_import.module_from_spec(_warning_spec)
_warning_spec.loader.exec_module(_warning)
if _warning_path.read_bytes()!=_warning_raw:raise ValueError("warning helper unchanged through import")
warning_edits=[('    import gc, struct\n', '    import gc, struct\n    _warning_sources_before = _WARNING_SOURCES()\n', 1), ('                returned = target.backward(seed, retain_graph=index < 2)\n', '                with _WARNING_CONTEXT(result, sample):\n                    returned = target.backward(seed, retain_graph=index < 2)\n', 1), ('        result["after"] = state()\n', '        result["after"] = state()\n        _WARNING_EVENT(result, sample)\n', 1), ('    return observation\n', '    _WARNING_ROW(sample, observation, _warning_sources_before)\n    return observation\n', 1)]
_unmodified_effective=source
for _a,_b,_n in warning_edits:
 if source.count(_a)!=_n or _b in source:raise ValueError("warning-only forward cardinality")
 source=source.replace(_a,_b)
_warning_inverse=source
for _a,_b,_n in reversed(warning_edits):
 if _warning_inverse.count(_b)!=_n:raise ValueError("warning-only inverse cardinality")
 _warning_inverse=_warning_inverse.replace(_b,_a)
if _warning_inverse!=_unmodified_effective:raise ValueError("entire original strided SGD effective source restored")
DERIVATION["warning_admission"]=dict(whole_previous_effective_source_inverse=True,
 previous_effective_sha256=hashlib.sha256(_unmodified_effective.encode()).hexdigest(),
 actual_effective_sha256=hashlib.sha256(source.encode()).hexdigest(),
 original_numeric_Owner_lifetime_and_process_predicates_unchanged=True,
 original_strict_stderr_unchanged=True,original_TORCH_WARN_ONCE_unchanged=True,
 native_executed=False,Torch_executed=False)
scope=dict(__name__="current3151_strided_complete_sgd_reference",__file__=str(Path(__file__).resolve()))
scope.update(_WARNING_SOURCES=_warning.sources,_WARNING_CONTEXT=_warning.backward_context,_WARNING_EVENT=_warning.finish_event,_WARNING_ROW=_warning.finish_row)
exec(compile(source,str(HERE/"effective-reference.py"),"exec",dont_inherit=True,optimize=0),scope)
_original_main=scope["main"]
def main():
 _original_main()
 _warning.collector_complete()
if __name__=="__main__":main()
