"""Independent source-cut, typed-CFG and byte-I/O checks for the HIA patch.

All external boundaries are explicitly recorded.  The full command/Owner,
allocation and native protocol contracts still require actual native runs.
"""
from pathlib import Path
import hashlib
import itertools
import json
import math
import re
import struct
import time
import zlib

import hia_model as H

HERE = Path(__file__).resolve().parent
PREP = HERE / "prepared-v2"
RUNTIME = HERE.parent / "sgd-original3043-performance-audit-v1/runtime.hepta"
COMMON = "rankn_typed_classify_common_tensor"
LAYOUT = "rankn_typed_classify_layout"
VALUE = "rankn_typed_classify_value"
FILL = "rankn_typed_classify_fill"
SMALL = {9, 10, 11, 12}
OLD = {0, 1, 2, 4, 5, 6}


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def write(name, raw):
    path = HERE / name
    if path.exists():
        H.need(path.read_bytes() == raw, "existing result differs: " + name)
    else:
        path.write_bytes(raw)


def source():
    raw = RUNTIME.read_bytes()
    H.need(pin(raw) == {"bytes": 15712633, "sha256": "8dda68d14ba883b73ff82eb8d046def26385d5cf98b7e0b8fd6cbbbceb949395"}, "current runtime")
    functions = {m[1].decode(): m.group().decode() for m in re.finditer(rb"^fn ([^(]+)\([^\n]*\n.*?^end\n", raw, re.M | re.S)}
    H.need(len(functions) == 4470, "all current definitions")
    patch = json.loads((PREP / "PATCH_WITH_WHOLE_INVERSES.json").read_bytes())
    for name, row in patch["functions"].items():
        H.need(functions[name] == row["before_utf8"], "whole current preimage")
        restored = row["after_utf8"].encode()
        for edit in reversed(row["edits"]):
            H.need(pin(restored) == edit["whole_after"], "inverse whole after")
            pos, before, after = edit["offset"], edit["before_utf8"].encode(), edit["after_utf8"].encode()
            H.need(restored[pos:pos + len(after)] == after, "inverse exact span")
            restored = restored[:pos] + before + restored[pos + len(after):]
            H.need(pin(restored) == edit["whole_before"], "inverse whole before")
        H.need(restored.decode() == functions[name], "full inverse restores actual source")
    return functions, patch


def admission(texts, left, right, action, sticky):
    state = {"error": sticky}
    def dtype(s, node):
        H.need(s is state and node in (1, 2), "bounded tensor_dtype input")
        return left if node == 1 else right
    def terror(s, value):
        if s["error"] == 0: s["error"] = value
        return 0
    vm = H.VM(texts, {"tensor_dtype": dtype, "terror": terror,
                     "r43_local_getw_scan3920v1_08": lambda s, at: s["error"] if at == 0 else (_ for _ in ()).throw(ValueError("unmodeled read"))},
              cuts={(COMMON, "geometry")})
    try:
        result = vm.run(COMMON, [state, 1, 2, action])
        H.need(result == 0, "refused admission returns zero")
        reached = False
    except H.Cut as cut:
        H.need(cut.function == COMMON and cut.block == "geometry" and cut.args_at_cut == [state, 1, 2, action], "whole geometry boundary")
        reached = True
    calls = [r["function"] for r in vm.calls[1:]]
    return {"geometry": reached, "error": state["error"], "calls": calls}


def check_admission(before, after):
    dtypes = list(range(19)) + [48, H.MASK]
    rows = []
    legacy = 0
    for left, right, action, sticky in itertools.product(dtypes, dtypes, (1, 2, 3), (0, 6)):
        b = admission(before, left, right, action, sticky)
        a = admission(after, left, right, action, sticky)
        want_before = left in OLD and right in OLD
        want_after = left in OLD | SMALL and right in OLD | SMALL
        H.need(b["geometry"] == want_before and a["geometry"] == want_after, "exact old/current admission set")
        H.need(b["error"] == (sticky if sticky or want_before else 7), "old sticky error")
        H.need(a["error"] == (sticky if sticky or want_after else 7), "current sticky error")
        if left not in SMALL and right not in SMALL:
            H.need((b["geometry"], b["error"]) == (a["geometry"], a["error"]), "all old-domain outcomes")
            H.need([x for x in b["calls"] if x != "tensor_dtype"] == [x for x in a["calls"] if x != "tensor_dtype"], "old non-dtype call order")
            legacy += 1
        rows.append({"left_dtype": left, "right_dtype": right, "action": action, "initial_error": sticky, "original": b, "candidate": a})
    return {"cases": len(rows), "unchanged_old_domain_cases": legacy, "rows": rows,
            "boundary": "stop on the original complete geometry block; tensor_dtype and sticky terror are explicit bounded externals"}


def check_layout(before, after):
    rows = []
    layout_names = ["rankn_minmax_layout", "rankn_clone_common_layout", "rankn_f32_classify_layout", "rankn_f64_classify_layout", "rankn_half_classify_layout"]
    for dtype, action, result in itertools.product(list(range(18)) + [H.MASK], (1, 2, 3), (0, 1, H.MASK)):
        def run(texts):
            calls = []
            externals = {"tensor_dtype": lambda s, node: dtype}
            for name in layout_names:
                externals[name] = lambda *args, _name=name: calls.append({"callee": _name, "args": list(args)}) or result
            vm = H.VM(texts, externals)
            value = vm.run(LAYOUT, [11, 21, 21, 5, 81, 101, action])
            H.need(value == result and len(calls) == 1, "whole original layout return propagation")
            return calls[0]
        b, a = run(before), run(after)
        if dtype in SMALL:
            expected = "rankn_minmax_layout" if action == 1 else "rankn_clone_common_layout"
            H.need(a["callee"] == expected and a["args"] == [11, 21, 21, 5, 81, 101], "integer layout precise arguments")
        else:
            H.need(a == b, "every other layout path unchanged")
        rows.append({"dtype": dtype, "action": action, "callee_result": result, "original": b, "candidate": a})
    return {"cases": len(rows), "rows": rows, "boundary": "selected original layout callee returns an arbitrary u64; callee body/layout semantics are not replaced"}


def check_values(texts):
    rows = []
    for dtype, action in itertools.product(sorted(SMALL), (1, 2, 3)):
        vm = H.VM(texts)
        marker_a, marker_b = object(), object()
        result = vm.run(VALUE, [marker_a, marker_b, dtype, action, H.MASK, H.MASK])
        H.need(result == int(action == 3), "arbitrary integer payload classification")
        H.need(len(vm.calls) == 1 and not vm.loads and not vm.stores, "all payload bits unused, no callee or memory access")
        rows.append({"dtype": dtype, "action": action, "result": result, "steps": vm.steps,
                     "arbitrary_payloads_not_inspected": True, "external_calls": 0})
    return {"cases": len(rows), "rows": rows,
            "proof_scope": "actual HIA control/data flow on two opaque independent payload values; all 8/16/32-bit integer encodings are covered because no payload operation occurs"}


def memory_fixture(dtype):
    memory = bytearray(131072)
    struct.pack_into("<Q", memory, 4096, 8192)
    for node in (1, 2, 3):
        base = 8192 + node * 672
        struct.pack_into("<Q", memory, base + 576, dtype if node != 3 else 1)
    return memory


def check_dtype_reads(texts):
    rows = []
    for dtype in list(range(19)) + [48, H.MASK]:
        memory = memory_fixture(dtype)
        original = bytes(memory)
        vm = H.VM(texts)
        result = vm.run("tensor_dtype", [memory, 1])
        H.need(result == dtype and bytes(memory) == original and not vm.stores, "exact full dtype reader is non-writing")
        expected = list(range(4096, 4104)) + list(range(8192 + 672 + 576, 8192 + 672 + 584))
        H.need([r["address"] for r in vm.loads] == expected, "exact page pointer then dtype bytes")
        rows.append({"dtype": dtype, "result": result, "reads": vm.loads, "writes": vm.stores})
    return {"cases": len(rows), "rows": rows,
            "boundary": "entire 7-body tensor_dtype read closure executes on a concrete descriptor table; no tensor validity or native qualification is inferred"}


def full_common_cut(texts, dtype, phase):
    state = {"error": 0}
    made = []
    count = 0 if phase == "empty" else 6
    def terror(s, error):
        if s["error"] == 0: s["error"] = error
        return 0
    def alloc(s, size):
        H.need(size == 96, "rank two allocation geometry")
        if phase == "allocation": s["error"] = 3; return 0
        return 4096
    def descriptor(*args):
        made.append(list(args[1:]))
        if phase == "descriptor": state["error"] = 3; return 0
        return 3
    externals = {
        "tensor_dtype": lambda s, n: dtype,
        "terror": terror,
        "dptr": lambda s, n: 1024 * n,
        "r43_local_getw_scan3920v1_08": lambda s, p: s["error"] if p == 0 else 777 if p == 80 else 2,
        "alloc": alloc,
        "rankn_shape_base": lambda s, n: n * 1024 + 96,
        "rankn_checked_broadcast_shape": lambda *a: 0 if phase == "shape" else 3,
        "rankn_i64_binary_count": lambda *a: 0 if phase == "count" else count + 1,
        "rankn_minmax_layout": lambda *a: 0 if phase == "layout" else 1,
        "rankn_clone_common_layout": lambda *a: 0 if phase == "layout" else 1,
        "rankn_make_descriptor": descriptor,
        FILL: lambda *a: 0 if phase == "fill" else 1,
        "rankn_descriptor_valid": lambda *a: 0 if phase == "validate" else 1,
    }
    vm = H.VM(texts, externals)
    value = vm.run(COMMON, [state, 1, 1, 3])
    return {"value": value, "error": state["error"], "descriptor_arguments": made,
            "calls": [c["function"] for c in vm.calls], "modeled_allocator_and_owner_boundary": True}


def check_common_suffix(before, after):
    H.need(before[COMMON].split("block geometry", 1)[1] == after[COMMON].split("block geometry", 1)[1], "complete allocation/shape/error/Owner suffix byte identity")
    rows = []
    expected = {"ordinary": (3, 0), "empty": (3, 0), "allocation": (0, 3),
                "shape": (0, 2), "count": (0, 9), "layout": (0, 9),
                "descriptor": (0, 3), "fill": (0, 9), "validate": (0, 9)}
    for dtype, phase in itertools.product(sorted(SMALL), expected):
        original_int = full_common_cut(before, 2, phase)
        current = full_common_cut(after, dtype, phase)
        H.need((current["value"], current["error"]) == expected[phase], "original error and return path")
        H.need(current["descriptor_arguments"] == original_int["descriptor_arguments"], "same independent detached Bool allocation arguments")
        def relevant(row):
            return [n for n in row["calls"] if n not in ("tensor_dtype", "rankn_mixed_compare_admit")]
        H.need(relevant(current) == relevant(original_int), "allocation/shape/layout/fill/validation/error call order")
        if phase == "empty": H.need(FILL not in current["calls"], "empty no element read")
        rows.append({"dtype": dtype, "phase": phase, "original_int64_model": original_int, "current_model": current})
    return {"cases": len(rows), "rows": rows, "suffix_preserved_whole_utf8": True,
            "scope": "complete HIA caller with explicit geometry/allocation/Owner external models; not actual allocations or native state"}


def coords(shape, index):
    out = [0] * len(shape)
    for axis in range(len(shape) - 1, -1, -1):
        out[axis] = index % shape[axis]
        index //= shape[axis]
    return out


def check_fill(texts):
    geometries = [
        ("scalar", [], [], 0),
        ("empty0", [0], [1], 0),
        ("empty_inner", [2, 0, 3], [3, 3, 1], 0),
        ("dense", [2, 3], [3, 1], 0),
        ("transpose", [3, 2], [1, 3], 0),
        ("gaps_offset", [2, 3], [8, 2], 1),
        ("broadcast", [3, 4], [0, 1], 0),
        ("rank5", [1, 2, 1, 3, 1], [6, 3, 3, 1, 1], 1),
        ("rank64", [1] * 63 + [3], [3] * 63 + [1], 0),
    ]
    rows = []
    for dtype, action, (name, shape, strides, offset) in itertools.product(sorted(SMALL), (1, 2, 3), geometries):
        width = {9: 1, 10: 1, 11: 2, 12: 4}[dtype]
        memory = memory_fixture(dtype)
        count = math.prod(shape)
        input_base, output_base = 32768, 65536
        for node in (1, 3):
            base = 8192 + node * 672
            struct.pack_into("<Q", memory, base + 8, count)
            struct.pack_into("<Q", memory, base + 16, input_base if node == 1 else output_base)
        max_index = offset + (sum((n - 1) * st for n, st in zip(shape, strides)) if count else 0)
        pattern = [0, 1, (1 << (8 * width)) - 1, 1 << (8 * width - 1), (1 << (8 * width - 1)) - 1, 2]
        for i in range(max_index + 1):
            value = pattern[i % len(pattern)]
            memory[input_base + width * i:input_base + width * (i + 1)] = value.to_bytes(width, "little")
        old_memory = bytes(memory)
        def input_offset(s, source, output, index):
            H.need(source == 1 and output == 3 and 0 <= index < count, "bounded input offset call")
            return 1 + offset + sum(c * st for c, st in zip(coords(shape, index), strides))
        vm = H.VM(texts, {"rankn_minmax_input_offset": input_offset,
                         "rankn_to_copy_offset": lambda s, n, i: i + 1})
        result = vm.run(FILL, [memory, 1, 1, 3, action])
        expected_bytes = bytes([int(action == 3)]) * count
        H.need(result == 1 and memory[output_base:output_base + count] == expected_bytes, "all native HIA typed byte results")
        H.need(memory[:output_base] == old_memory[:output_base] and memory[output_base + count:] == old_memory[output_base + count:], "only destination bytes written")
        H.need(vm.stores == [{"address": output_base + i, "value": int(action == 3)} for i in range(count)], "one output byte per logical element")
        input_addresses = [row["address"] for row in vm.loads if input_base <= row["address"] < input_base + 8192]
        expected_addresses = []
        for index in range(count):
            physical = offset + sum(c * st for c, st in zip(coords(shape, index), strides))
            expected_addresses.extend(list(range(input_base + physical * width, input_base + (physical + 1) * width)) * 2)
        H.need(input_addresses == expected_addresses, "exact both existing input reads in logical order")
        rows.append({"dtype": dtype, "action": action, "geometry": name, "shape": shape,
            "strides": strides, "storage_offset": offset, "numel": count,
            "result": result, "output_hex": expected_bytes.hex(), "input_byte_reads": input_addresses,
            "output_byte_writes": vm.stores, "steps": vm.steps})
    return {"cases": len(rows), "rows": rows,
            "boundary": "two offset helpers receive independent coordinates; all current dptr/getw/dtype_width/typed_load/value/typed_store instructions execute on concrete byte buffers"}


def check_mutants(before, after):
    samples = [
        ("left_lower8", COMMON, 'si_first:u64 = const() {"value":9}', 'si_first:u64 = const() {"value":8}', 1),
        ("left_upper13", COMMON, 'si_last:u64 = const() {"value":12}', 'si_last:u64 = const() {"value":13}', 1),
        ("right_lower8", COMMON, 'sr_first:u64 = const() {"value":9}', 'sr_first:u64 = const() {"value":8}', 1),
        ("right_upper13", COMMON, 'sr_last:u64 = const() {"value":12}', 'sr_last:u64 = const() {"value":13}', 1),
        ("left_or", COMMON, 'bool.and(si_lower,si_upper)', 'bool.or(si_lower,si_upper)', 1),
        ("right_or", COMMON, 'bool.and(sr_lower,sr_upper)', 'bool.or(sr_lower,sr_upper)', 1),
        ("right_uses_left", COMMON, 'call(sr_s,sr_right) {"function":"tensor_dtype"}', 'call(sr_s,sr_left) {"function":"tensor_dtype"}', 1),
        ("right_skips_check", COMMON, 'branch sr_small geometry(sr_s,sr_left,sr_right,sr_action) legacy_admit_right(sr_s,sr_left,sr_right,sr_action)', 'branch sr_small geometry(sr_s,sr_left,sr_right,sr_action) geometry(sr_s,sr_left,sr_right,sr_action)', 1),
        ("layout_lower8", LAYOUT, 'const() {"value":9}', 'const() {"value":8}', 1),
        ("layout_upper13", LAYOUT, 'const() {"value":12}', 'const() {"value":13}', 1),
        ("layout_or", LAYOUT, 'bool.and(small_lower,small_upper)', 'bool.or(small_lower,small_upper)', 1),
        ("layout_omit_small", LAYOUT, 'bool.or(original_integral,small_integral)', 'bool.or(original_integral,original_integral)', 1),
        ("layout_isnan_to_clone", LAYOUT, 'compare.eq(v19,v20)', 'compare.ne(v19,v20)', 1),
        ("layout_wrong_original_dtype", LAYOUT, 'compare.eq(v7,v8)', 'compare.ne(v7,v8)', 1),
    ]
    results = []
    for name, target, old, new, count in samples:
        H.need(after[target].count(old) == count, "exact mutant site: " + name)
        mutated = dict(after)
        mutated[target] = mutated[target].replace(old, new)
        try:
            if target == COMMON: check_admission(before, mutated)
            else: check_layout(before, mutated)
        except (ValueError, KeyError, H.Trap) as exc:
            results.append({"name": name, "function": target, "before_text": old, "after_text": new,
                "occurrences": count, "whole_function": pin(mutated[target].encode()),
                "rejected": True, "error": str(exc)})
        else:
            raise ValueError("undetected semantic mutant " + name)
    return results


def main():
    started = time.monotonic()
    functions, patch = source()
    roots = ["tensor_dtype", "typed_load", "typed_store", "terror", "r43_local_getw_scan3920v1_08",
             "r43_local_getw_f32_f64_fill_joint_partition_r40_v1_extra_1", "getr"]
    selected, pending = set(), roots[:]
    while pending:
        name = pending.pop()
        if name in selected: continue
        selected.add(name)
        pending.extend(re.findall(r'"function":"([^"]+)"', functions[name]))
    selected |= {COMMON, LAYOUT, VALUE, FILL, "rankn_mixed_compare_admit", "dtype_width", "rankn_typed_classify_command"}
    before = {n: functions[n] for n in sorted(selected)}
    after = dict(before)
    for name, row in patch["functions"].items(): after[name] = row["after_utf8"]
    all_signatures = {n: H.signature(t) for n, t in functions.items()}
    typed = {n: {"before": H.validate(H.parse(before[n]), all_signatures),
                 "after": H.validate(H.parse(after[n]), all_signatures)} for n in before}
    admitted = check_admission(before, after)
    layouts = check_layout(before, after)
    values = check_values(after)
    reads = check_dtype_reads(after)
    suffix = check_common_suffix(before, after)
    fill = check_fill(after)
    mutants = check_mutants(before, after)
    dependencies = {n: {**pin(t.encode()), "text": t} for n, t in before.items()}
    write("MODEL_COMPLETE_INPUTS.json", enc(dependencies))
    result = {"schema": "heptatorch.r54.smallint-classify.source-model.v1", "status": "PASS_BOUNDED_SOURCE_MODEL_ONLY",
        "patch": pin((PREP / "PATCH_WITH_WHOLE_INVERSES.json").read_bytes()),
        "complete_hia_bodies": len(before), "typed_cfg": typed, "admission": admitted, "layout": layouts,
        "all_integer_payload_value_independence": values, "full_dtype_read_closure": reads,
        "complete_common_suffix": suffix, "actual_hia_byte_fill": fill, "negative_mutants": mutants,
        "native_execution": False, "reference_execution": False, "full_upstream_contract": False}
    raw = enc(result)
    compressed = zlib.compress(raw, 9)
    H.need(zlib.decompress(compressed) == raw, "complete model report compression roundtrip")
    write("COMPLETE_MODEL_RESULTS.json.zlib", compressed)
    summary = {"schema": result["schema"], "status": result["status"], "result": {"compressed": pin(compressed), "decoded": pin(raw)},
        "complete_hia_bodies": len(before), "admission_cases": admitted["cases"], "legacy_admission_cases": admitted["unchanged_old_domain_cases"],
        "layout_cases": layouts["cases"], "arbitrary_integer_payload_paths": values["cases"], "whole_dtype_reads": reads["cases"],
        "allocation_and_error_source_cuts": suffix["cases"], "full_byte_fill_cases": fill["cases"], "semantic_mutants_rejected": len(mutants),
        "model_boundaries_explicit": True, "new_native_or_oracle_executed": False,
        "elapsed_seconds_informational": time.monotonic() - started}
    (HERE / "LOCAL_MODEL_REPORT.json").write_bytes(enc(summary))
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
