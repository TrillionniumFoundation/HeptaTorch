#!/usr/bin/env python3
"""Read complete fixed optimizer dispatch bodies before native application tests."""
from pathlib import Path
import hashlib
import json
import re
import resource
import signal
import time

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[1]
REL = "source82/tools/current_runtime/source/runtime.hepta"
PARENT = BASE / "owner/adam-f64-state-v1/source-v1/package" / REL
CANDIDATE = ROOT / "source-v1/package" / REL

def pin(body):
    return {"bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}

def definitions(raw):
    text = raw.decode("utf-8")
    result = {}
    for match in re.finditer(r"^fn (\w+)\([^\n]*entry\([^\n]*\)\n", text, re.M):
        end = text.index("\nend\n", match.end()) + 5
        assert match[1] not in result
        result[match[1]] = text[match.start():end]
    assert len(result) == 4540
    return result

def main():
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    resource.setrlimit(resource.RLIMIT_AS, (2147483648, 2147483648))
    signal.alarm(90)
    start, cpu = time.monotonic(), time.process_time()
    before, after = PARENT.read_bytes(), CANDIDATE.read_bytes()
    assert pin(before) == {"bytes": 15868752, "sha256": "fce3c16f1d1657c14f54b73fafa6974815951ec81f16f9eb2ea4406cffe787ac"}
    assert pin(after) == {"bytes": 15869210, "sha256": "8b83e0a19c9142758dd3c590645e15e236c5a51871d4c4f2c91490d99e41e6fd"}
    old, new = definitions(before), definitions(after)
    changed = {n for n in old if old[n] != new[n]}
    assert changed == {"owned_rankn_adam_counts", "adam_public_state_command_r46_v1", "adam_public_state_bind_r46_v1", "adam_public_state_tensor_r46_v1"}
    calls = {n: set(re.findall(r'"function":"([^"]+)"', b)) for n, b in new.items()}
    expected_callers = {
        "owned_rankn_adam_address": {"adam_f32_element_capacity_r46_v1", "owned_adagrad_address", "owned_adam_element", "owned_amsgrad_element4", "owned_rankn_adam_gradient_value", "owned_rankn_adam_zero_fill", "owned_rmsprop_optional_address", "rmsprop_f64_previous_owned_rmsprop_element"},
        "owned_rankn_adam_gradient_value": {"adam_f32_element_capacity_r46_v1", "owned_adagrad_element", "owned_adam_element", "owned_amsgrad_element4", "rmsprop_f64_previous_owned_rmsprop_element"},
        "owned_adam_element": {"adam_f64_previous_amsgrad_element"},
        "owned_amsgrad_element4": {"adam_f64_previous_amsgrad_element"},
        "adam_f64_previous_amsgrad_element": {"adam_scalar65_amsgrad_element", "owned_amsgrad_element"},
        "adam_f32_element_capacity_r46_v1": {"adam_scalar66_f32_amsgrad_element", "adam_scalar66_f32_element"},
        "adam_scalar66_f32_amsgrad_element": {"adam_scalar66_element"},
        "adam_scalar66_f32_element": {"adam_scalar66_element"},
        "owned_rmsprop_optional_address": {"rmsprop_f64_previous_owned_rmsprop_element"},
        "rmsprop_f64_previous_owned_rmsprop_element": {"owned_rmsprop_parameter_element"},
        "owned_adam_new_moment": {"owned_rmsprop_parameter_moment"},
        "owned_rankn_adam_moment": {"owned_adam_new_moment"},
        "owned_rankn_adam_zero": {"owned_rmsprop_parameter_zero"},
        "owned_rankn_adam_zero_fill": {"owned_rankn_adam_zero"},
    }
    graph = {}
    for name, expected in expected_callers.items():
        actual = {caller for caller, targets in calls.items() if name in targets}
        assert actual == expected, (name, sorted(actual), sorted(expected))
        graph[name] = sorted(actual)
    guards = {
        "owned_amsgrad_element": ['  wide:bool = compare.eq(dtype,four)\n', '  branch wide choose(w,parameter,average,square,index,cfg,maximum) previous(w,parameter,average,square,index,cfg,maximum)\n'],
        "adam_scalar65_amsgrad_element": ['  wide:bool = compare.eq(dtype,four)\n', '  branch wide choose(w,parameter,average,square,index,cfg,maximum) previous(w,parameter,average,square,index,cfg,maximum)\n'],
        "adam_scalar66_element": ['  p8:u64 = const() {"value":0}\n  p9:bool = compare.eq(p7,p8)\n', '  branch p9 f32(p0,p1,p2,p3,p4,p5,p6) f64(p0,p1,p2,p3,p4,p5,p6)\n'],
        "owned_adagrad_address": ['  f64:u64 = const() {"value":4}\n  wide:bool = compare.eq(dtype,f64)\n', '  branch wide double(s,node,index) single(s,node,index)\n'],
        "owned_adagrad_element": ['  f64:u64 = const() {"value":4}\n  wide:bool = compare.eq(dtype,f64)\n', '  branch wide double(s,parameter,index,cfg,paddr,sumaddr) single(s,parameter,index,cfg,paddr,sumaddr)\n'],
        "owned_rmsprop_parameter_element": ['  f64:u64 = const() {"value":4}\n  wide:bool = compare.eq(dtype,f64)\n', '  branch wide selected(s,parameter,square,average,momentum,index,cfg) previous(s,parameter,square,average,momentum,index,cfg)\n'],
        "owned_rmsprop_parameter_moment": ['  f64:u64 = const() {"value":4}\n  wide:bool = compare.eq(dtype,f64)\n', '  result:u64 = call(w_s,w_node) {"function":"owned_rmsprop_f64_new_moment"}\n'],
        "owned_rmsprop_parameter_zero": ['  f64:u64 = const() {"value":4}\n  wide:bool = compare.eq(dtype,f64)\n', '  result:u64 = call(w_s,w_node) {"function":"owned_rmsprop_f64_zero"}\n'],
    }
    for name, pieces in guards.items():
        assert old[name] == new[name]
        assert '"function":"tensor_dtype"' in new[name]
        assert all(new[name].count(piece) == 1 for piece in pieces), name
    wide_numeric = {"adam_f64_element", "adam_f64_amsgrad_element4", "adam_scalar65_element", "adam_scalar65_amsgrad_element4"}
    for name in wide_numeric:
        assert old[name] == new[name]
        assert "owned_rmsprop_f64_address" in calls[name]
        assert "owned_rmsprop_f64_gradient_value" in calls[name]
        assert "putw" in calls[name]
        assert not ({"owned_rankn_adam_address", "owned_rankn_adam_gradient_value", "get4", "put4"} & calls[name])
    assert '  width:u64 = const() {"value":8}\n' in new["owned_rmsprop_f64_address"]
    assert '  value:u64 = call(as,at) {"function":"r43_local_getw_integration3941_partition_r40_v1"}\n' in new["owned_rmsprop_f64_gradient_value"]
    assert '  made:u64 = call(ms,f64,mr,mc,mc,mz,mg,mh,mz) {"function":"rankn_make_descriptor"}\n' in new["owned_rmsprop_f64_extended_moment"]
    assert '  stored:u64 = call(fs,at,positive_zero) {"function":"putw"}\n' in new["owned_rmsprop_f64_extended_zero"]
    extra = {"owned_rmsprop_f64_address", "owned_rmsprop_f64_gradient_value", "owned_rmsprop_f64_new_moment", "owned_rmsprop_f64_extended_moment", "owned_rmsprop_f64_zero", "owned_rmsprop_f64_extended_zero", "owned_rmsprop_parameter_zero_none", "owned_rmsprop_f64_vector_lane", "owned_rankn_adam_geometry", "owned_rankn_adam_basic", "owned_rankn_adam_leaf", "owned_rankn_adam_plain", "rankn_adview_common_private_base", "private_tensor", "ranknmmad3128_any", "ranknmmad3128_leaf", "owned_adam_initialize"}
    names = set(expected_callers) | set(guards) | wide_numeric | extra
    names.update(caller for values in expected_callers.values() for caller in values)
    assert all(old[n] == new[n] for n in names)
    assert PARENT.read_bytes() == before and CANDIDATE.read_bytes() == after
    result = {
        "schema": "heptatorch.root-f64-rank64.complete-typed-route-review.v2",
        "status": "PASS_FIXED_SOURCE_TYPED_DISPATCH_REVIEW_ONLY",
        "parent": pin(before), "candidate": pin(after),
        "all4540_definitions_read": True, "changed_functions": sorted(changed),
        "exact_width4_helper_caller_sets": graph,
        "typed_selector_checks": guards,
        "reviewed_complete_unchanged_bodies": {n: {"pin": pin(new[n].encode()), "calls": sorted(calls[n]), "complete_utf8": new[n]} for n in sorted(names)},
        "scope": "Fixed source review of typed optimizer dispatch, state allocation and gradient clearing; native numerical and application acceptance are separate.",
        "native_executed": False, "damaged_owner_or_malformed_wire_executed": False,
        "CPU_seconds": time.process_time() - cpu, "wall_seconds": time.monotonic() - start,
    }
    path = ROOT / "TYPED_SOURCE_ROUTE_REVIEW.json"
    raw = (json.dumps(result, sort_keys=True, indent=2) + "\n").encode()
    with path.open("xb") as stream:
        assert stream.write(raw) == len(raw)
    assert path.read_bytes() == raw
    print(json.dumps({"status": result["status"], "complete_bodies": len(names), "report": pin(raw)}))

if __name__ == "__main__":
    main()
