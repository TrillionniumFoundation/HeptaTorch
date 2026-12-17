#!/usr/bin/env python3
"""Restore rank 5..64 floating matmul on the complete current runtime.

The public low-rank, Int64, and AD bodies remain whole aliases.  Geometry,
descriptor admission, physical offsets, and result publication are derived
from the current Int64 implementation, with explicit floating arithmetic.
"""
import argparse
import hashlib
import importlib.util
import json
import re
import stat
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREFIX = "ranknmm_restore_v1_"
PARENT = dict(bytes=10039892, sha256="38e93342621dd71cdfda15a943949c749358c0fd2b814665b660833e60e7f4f5")
REPLACED = ("matmul", "command_argument", "int64mm2962_publish")


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(value):
    if isinstance(value, str):
        value = value.encode()
    return dict(bytes=len(value), sha256=hashlib.sha256(value).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1,
         "ordinary complete input " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k)
         for k in ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable whole input " + str(path))
    return raw


def functions(text):
    rows = list(re.finditer(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", text, re.M))
    result = {m[1]: m[0] for m in rows}
    need(len(result) == len(rows), "unique complete function census")
    return result


def module(path, name):
    before = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(read(path) == before, "whole source unchanged after import")
    return result


def derive(old, directory=HERE):
    directory = Path(directory)
    basis = json.loads(read(directory / "original-functions.json"))
    need(not any(n.startswith(PREFIX) for n in old), "new native names are absent")
    for name, body in basis.items():
        if name not in REPLACED:
            need(old.get(name) == body, "complete current geometry/admission dependency " + name)
    M = module(directory / "basis-hia-dsl.py", "rankn_matmul_current_dsl")
    M.PREFIX = PREFIX
    F, A = M.Function, M.args
    added, replacements, edits = {}, {}, []

    def add(f):
        body = f.done()
        need(f.name not in added, "unique emitted function")
        added[f.name] = body

    def edit_body(name, suffix, changes):
        before = old[name]
        current = before
        all_changes = [("fn " + name + "(", "fn " + PREFIX + suffix + "(")] + changes
        record = []
        for previous, following in all_changes:
            count = current.count(previous)
            need(count > 0 and previous != following and following not in current,
                 ("whole precise function edit", name, previous, count))
            current = current.replace(previous, following)
            record.append(dict(before=previous, after=following, count=count))
        inverse = current
        for change in reversed(record):
            need(inverse.count(change["after"]) == change["count"], "whole function inverse count")
            inverse = inverse.replace(change["after"], change["before"])
        need(inverse == before, "entire original function recovered " + name)
        added[PREFIX + suffix] = current
        edits.append(dict(original_name=name, derived_name=PREFIX + suffix,
                          original=pin(before), derived=pin(current), edits=record,
                          complete_original_inverse=True))

    for name, suffix in zip(REPLACED, ("previous_matmul", "previous_argument", "previous_publish")):
        edit_body(name, suffix, [])

    # The numeric aperture is exactly four floating storage dtypes.
    f = F("dtype", A("dtype")); dtype, = f.start
    allowed = f.op("bool.or", f.op("compare.eq", dtype, f.const(0)), f.op("compare.eq", dtype, f.const(4)))
    half = f.op("bool.or", f.op("compare.eq", dtype, f.const(5)), f.op("compare.eq", dtype, f.const(6)))
    f.ret(f.choose(f.op("bool.or", allowed, half), f.const(1), f.const(0))); add(f)

    # All capacity helpers already subtract the physical storage byte offset.
    f = F("available", A("s", "node", "dtype")); s, node, dtype = f.start
    f.branch(f.op("compare.eq", dtype, f.const(4)), "wide", [s, node], "other", [s, node, dtype])
    s, node = f.block("wide", A("s", "node")); f.ret(f.call("rankn_f64_binary_available", s, node))
    s, node, dtype = f.block("other", A("s", "node", "dtype"))
    half = f.op("bool.or", f.op("compare.eq", dtype, f.const(5)), f.op("compare.eq", dtype, f.const(6)))
    f.branch(half, "half", [s, node], "single", [s, node, dtype])
    s, node = f.block("half", A("s", "node")); f.ret(f.call("rankn_half_compare_available", s, node))
    s, node, dtype = f.block("single", A("s", "node", "dtype"))
    f.branch(f.op("compare.eq", dtype, f.const(0)), "f32", [s, node], "format", [s])
    s, node = f.block("f32", A("s", "node")); f.ret(f.call("rankn_f32_binary_available", s, node))
    M.error(f, "format", 7); add(f)

    # Keep the modern typedview2765 descriptor route, and each original no-AD admission.
    f = F("admit", A("s", "node", "dtype")); s, node, dtype = f.start
    valid = f.call("rankn_descriptor_valid", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "dtype", [s, node, dtype], "corrupt", [s])
    s, node, dtype = f.block("dtype", A("s", "node", "dtype"))
    f.branch(f.op("compare.eq", dtype, f.const(0)), "f32", [s, node], "notf32", [s, node, dtype])
    s, node, dtype = f.block("notf32", A("s", "node", "dtype"))
    f.branch(f.op("compare.eq", dtype, f.const(4)), "f64", [s, node], "notf64", [s, node, dtype])
    s, node, dtype = f.block("notf64", A("s", "node", "dtype"))
    f.branch(f.op("compare.eq", dtype, f.const(5)), "f16", [s, node], "notf16", [s, node, dtype])
    s, node, dtype = f.block("notf16", A("s", "node", "dtype"))
    f.branch(f.op("compare.eq", dtype, f.const(6)), "bf16", [s, node], "format", [s])
    for label, target in (("f32", "rankn_f32_binary_admit"), ("f64", "rankn_f64_binary_admit"),
                          ("f16", "rankn_f16_compare_admit"), ("bf16", "rankn_bf16_compare_admit")):
        s, node = f.block(label, A("s", "node")); f.ret(f.call(target, s, node))
    M.error(f, "format", 7); M.error(f, "corrupt", 9); add(f)

    # Preserve all checked broadcast/vector/matrix offsets; only load width and
    # Half/BFloat16 widening differ from the current integer word reader.
    edit_body("int64mm_v1_value", "value", [
        ('call(start_s,start_node) {"function":"rankn_i64_binary_available"}',
         'call(start_s,start_node,start_dtype) {"function":"' + PREFIX + 'available"}'),
        ('  ret(v49)\nblock bad(',
         '  value_half:u64 = const() {"value":5}\n'
         '  value_bf:u64 = const() {"value":6}\n'
         '  value_is_half:bool = compare.eq(read_dtype,value_half)\n'
         '  value_is_bf:bool = compare.eq(read_dtype,value_bf)\n'
         '  value_typed:bool = bool.or(value_is_half,value_is_bf)\n'
         '  branch value_typed widen(v49,read_dtype) raw(v49)\n'
         'block widen(widen_word:u64,widen_dtype:u64)\n'
         '  widened_word:u64 = call(widen_word,widen_dtype) {"function":"half_mul_to_f32"}\n'
         '  ret(widened_word)\n'
         'block raw(raw_word:u64)\n'
         '  ret(raw_word)\nblock bad(')])
    edit_body("int64mm_v1_point", "point", [
        ('"function":"int64mm_v1_value"', '"function":"' + PREFIX + 'value"'),
        ('int.mul.wrap(wide_left,wide_right)', 'call(wide_left,wide_right) {"function":"mul64"}'),
        ('int.add.wrap(wide_total,v13)', 'call(wide_total,v13) {"function":"add64"}'),
        ('int.mul.wrap(single_left,single_right)', 'call(single_left,single_right) {"function":"mulf"}'),
        ('int.add.wrap(single_total,v17)', 'call(single_total,v17) {"function":"addf"}')])

    # A result is rounded to Half/BFloat16 only after its complete F32 contraction.
    f = F("store", A("s", "node", "index", "word", "dtype")); s, node, index, word, dtype = f.start
    available = f.own("available", s, node, dtype)
    f.branch(f.op("compare.ne", available, f.const(0)), "offset", [s, node, index, word, dtype, available], "corrupt", [s])
    s, node, index, word, dtype, available = f.block("offset", A("s", "node", "index", "word", "dtype", "available"))
    p = f.call("dptr", s, node); rank = f.load(s, p)
    shape = f.call("rankn_shape_base", s, node); strides = f.call("rankn_stride_base", s, node)
    encoded = f.call("rankn_checked_linear_offset", s, rank, shape, strides, index, available)
    f.branch(f.op("compare.ne", encoded, f.const(0)), "cast", [s, p, word, dtype, encoded], "corrupt", [s])
    s, p, word, dtype, encoded = f.block("cast", A("s", "p", "word", "dtype", "encoded"))
    half = f.op("bool.or", f.op("compare.eq", dtype, f.const(5)), f.op("compare.eq", dtype, f.const(6)))
    f.branch(half, "half", [s, p, word, dtype, encoded], "write", [s, p, word, dtype, encoded])
    s, p, word, dtype, encoded = f.block("half", A("s", "p", "word", "dtype", "encoded"))
    rounded = f.call("half_mul_cast", word, f.const(0), dtype, f.const(32704))
    f.jump("write", [s, p, rounded, dtype, encoded])
    s, p, word, dtype, encoded = f.block("write", A("s", "p", "word", "dtype", "encoded"))
    width = f.call("dtype_width", dtype); relative = f.op("int.sub.wrap", encoded, f.const(1))
    delta = f.op("int.mul.wrap", relative, width); data = f.load(s, p, 16)
    f.ret(f.call("typed_store", s, f.op("int.add.wrap", data, delta), width, word))
    M.error(f, "corrupt", 9); add(f)

    edit_body("int64mm_v1_fill", "fill", [
        ('"function":"int64mm_v1_point"', '"function":"' + PREFIX + 'point"'),
        ('call(store_s,store_output,store_i,store_value) {"function":"int64mm_v1_store"}',
         'call(store_s,store_output,store_i,store_value,store_dtype) {"function":"' + PREFIX + 'store"}')])
    edit_body("int64mm_v1_tensor", "tensor", [
        ('  v10:u64 = const() {"value":2}\n  v11:bool = compare.eq(v5,v10)\n'
         '  v12:u64 = const() {"value":2}\n  v13:bool = compare.eq(v5,v12)\n'
         '  v14:bool = bool.or(v11,v13)\n  v15:bool = bool.and(v9,v14)\n',
         '  numeric_dtype:u64 = call(v5) {"function":"' + PREFIX + 'dtype"}\n'
         '  numeric_one:u64 = const() {"value":1}\n'
         '  numeric_allowed:bool = compare.eq(numeric_dtype,numeric_one)\n'
         '  v15:bool = bool.and(v9,numeric_allowed)\n'),
        ('"function":"int64mm_v1_admit"', '"function":"' + PREFIX + 'admit"'),
        ('"function":"int64mm_v1_fill"', '"function":"' + PREFIX + 'fill"')])

    # Retain every original fresh Tensor/Storage/Version/edge predicate.  The
    # only semantic specialization here is the same four floating dtype gate.
    edit_body("int64mm_v2_publish", "publish", [
        ('  v20:u64 = const() {"value":2}\n  v21:bool = compare.eq(v19,v20)\n'
         '  v22:u64 = const() {"value":2}\n  v23:bool = compare.eq(v19,v22)\n'
         '  v24:bool = bool.or(v21,v23)\n',
         '  publish_dtype:u64 = call(v19) {"function":"' + PREFIX + 'dtype"}\n'
         '  publish_one:u64 = const() {"value":1}\n'
         '  v24:bool = compare.eq(publish_dtype,publish_one)\n')])

    f = F("public", A("s", "a", "b")); s, a, b = f.start
    valid = f.call("rankn_previous_valid", s, a)
    f.branch(f.op("compare.eq", valid, f.const(1)), "dtype", [s, a, b], "zero", [])
    s, a, b = f.block("dtype", A("s", "a", "b")); dtype = f.call("tensor_dtype", s, a)
    f.branch(f.op("compare.eq", f.own("dtype", dtype), f.const(1)), "right", [s, a, b], "previous", [s, a, b])
    s, a, b = f.block("right", A("s", "a", "b")); valid = f.call("rankn_previous_valid", s, b)
    f.branch(f.op("compare.eq", valid, f.const(1)), "rank", [s, a, b], "zero", [])
    s, a, b = f.block("rank", A("s", "a", "b"))
    ra = f.load(s, f.call("dptr", s, a)); rb = f.load(s, f.call("dptr", s, b))
    high = f.op("bool.or", f.op("compare.gt", ra, f.const(4)), f.op("compare.gt", rb, f.const(4)))
    f.branch(high, "generic", [s, a, b], "previous", [s, a, b])
    s, a, b = f.block("generic", A("s", "a", "b")); f.ret(f.own("tensor", s, a, b))
    s, a, b = f.block("previous", A("s", "a", "b")); f.ret(f.own("previous_matmul", s, a, b))
    M.result(f, "zero", 0)
    replacements["matmul"] = f.done().replace("fn " + PREFIX + "public(", "fn matmul(", 1)

    f = F("argument", A("s", "opcode", "position", "raw")); s, opcode, position, raw = f.start
    operand = f.op("bool.or", f.op("compare.eq", position, f.const(1)), f.op("compare.eq", position, f.const(2)))
    selected = f.op("bool.and", operand, f.op("compare.eq", opcode, f.const(32)))
    f.branch(selected, "lookup", [s, opcode, position, raw], "previous", [s, opcode, position, raw])
    s, opcode, position, raw = f.block("lookup", A("s", "opcode", "position", "raw"))
    node = f.call("rankn_previous_public_node", s, raw)
    f.branch(f.op("compare.ne", node, f.const(0)), "rank", [s, opcode, position, raw, node], "zero", [])
    s, opcode, position, raw, node = f.block("rank", A("s", "opcode", "position", "raw", "node"))
    rank = f.load(s, f.call("dptr", s, node)); dtype = f.call("tensor_dtype", s, node)
    selected = f.op("bool.and", f.op("compare.gt", rank, f.const(4)),
                    f.op("compare.eq", f.own("dtype", dtype), f.const(1)))
    f.branch(selected, "descriptor", [s, node], "previous", [s, opcode, position, raw])
    s, node = f.block("descriptor", A("s", "node")); valid = f.call("rankn_descriptor_valid", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "done", [node], "corrupt", [s])
    node, = f.block("done", A("node")); f.ret(node)
    s, opcode, position, raw = f.block("previous", A("s", "opcode", "position", "raw")); f.ret(f.own("previous_argument", s, opcode, position, raw))
    M.error(f, "corrupt", 9); M.result(f, "zero", 0)
    replacements["command_argument"] = f.done().replace("fn " + PREFIX + "argument(", "fn command_argument(", 1)

    f = F("public_publish", A("s", "node", "opcode")); s, node, opcode = f.start
    f.branch(f.op("compare.eq", opcode, f.const(32)), "inspect", [s, node, opcode], "previous", [s, node, opcode])
    s, node, opcode = f.block("inspect", A("s", "node", "opcode")); valid = f.call("rankn_previous_valid", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "dtype", [s, node, opcode], "zero", [])
    s, node, opcode = f.block("dtype", A("s", "node", "opcode")); dtype = f.call("tensor_dtype", s, node)
    f.branch(f.op("compare.eq", f.own("dtype", dtype), f.const(1)), "floating", [s, node, opcode], "previous", [s, node, opcode])
    s, node, opcode = f.block("floating", A("s", "node", "opcode")); f.ret(f.own("publish", s, node, opcode))
    s, node, opcode = f.block("previous", A("s", "node", "opcode")); f.ret(f.own("previous_publish", s, node, opcode))
    M.result(f, "zero", 0)
    replacements["int64mm2962_publish"] = f.done().replace("fn " + PREFIX + "public_publish(", "fn int64mm2962_publish(", 1)

    need(len(added) == 12 and set(replacements) == set(REPLACED), "exact twelve additions and three whole aliases")
    need(added[PREFIX + "tensor"].count('"function":"matmul_output_version"') == 1,
         "retain the exact current output Version semantics")
    proof = dict(schema="heptatorch.rankn-floating-current.function-graft.v1",
                 added_functions={n: pin(b) for n, b in added.items()},
                 replacements={n: dict(before=pin(old[n]), after=pin(b)) for n, b in replacements.items()},
                 whole_function_inverses=edits, complete_basis={n: pin(b) for n, b in basis.items()},
                 dtypes=[0, 4, 5, 6], maximum_rank=64, work_limit=16777216,
                 highrank_requires_grad_supported=False, current_descriptor_body_unchanged=True,
                 lowrank_and_Int64_parent_bodies_retained=True, Half_BFloat16_accumulation="F32, one final storage cast",
                 universal_BLAS_rounding_equivalence_claimed=False, numerical_qualified=False)
    return added, replacements, proof


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "actual isolated source gate")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source_index = json.loads(read(HERE / "source-index.json"))
    need({p.name for p in HERE.iterdir()} == set(source_index["files"]) | {"source-index.json"}, "exact complete source census")
    inputs = {str(HERE / "source-index.json"): pin(read(HERE / "source-index.json"))}
    for name, expected in source_index["files"].items():
        raw = read(HERE / name); need(pin(raw) == expected, "whole frozen source " + name)
        inputs[str(HERE / name)] = expected
    parent_raw = read(args.parent); need(pin(parent_raw) == PARENT, "exact whole current3070 tanh parent")
    parent = parent_raw.decode(); old = functions(parent); need(len(old) == 3070, "complete original3070 functions")
    added, replacements, graft = derive(old)
    current_text = parent
    for name, body in replacements.items():
        need(current_text.count(old[name]) == 1, "unique whole replaced function")
        current_text = current_text.replace(old[name], body, 1)
    suffix = "".join(added.values()); current_text += suffix
    inverse = current_text[:-len(suffix)]
    for name, body in replacements.items():
        need(inverse.count(body) == 1, "unique whole inverse replacement")
        inverse = inverse.replace(body, old[name], 1)
    need(inverse.encode() == parent_raw, "every parent byte restored")
    current = functions(current_text)
    need(len(current) == 3082 and set(current) == set(old) | set(added), "exact complete3082 census")
    need(all(current[n] == b for n, b in old.items() if n not in REPLACED), "all3067 other original functions remain whole bytes")
    checker = module(HERE / "basis-source-checker.py", "rankn_current_complete_ssa_checker")
    for name, body in current.items():
        checker.check_function(name, body.encode())
    calls = module(HERE / "basis-call-checker.py", "rankn_current_complete_call_checker")
    external = calls.check_calls(old, current)
    for path, expected in inputs.items():
        need(pin(read(path)) == expected, "every complete source input unchanged")
    need(read(args.parent) == parent_raw, "whole parent source unchanged")
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_text(current_text)
    (args.output / "complete-delta.hepta").write_text("".join(replacements.values()) + suffix)
    report = dict(status="PASS_COMPLETE_CURRENT3070_TO3082_SOURCE_INVERSE_ONLY", parent=pin(parent_raw),
                  source=pin(current_text), functions=3082, original_functions_unchanged=3067,
                  complete_parent_inverse=True, complete_SSA_blocks_and_call_DAG_checked=True,
                  exact_external_calls=external, graft=graft, inputs=inputs,
                  complete_native_build=False, numeric_or_Torch_qualification=False,
                  full_pytorch_rewrite_complete=False)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "source", "functions", "complete_parent_inverse",
                                            "complete_native_build", "numeric_or_Torch_qualification")}), flush=True)


if __name__ == "__main__":
    main()
