#!/usr/bin/env python3
"""Add native low-rank F64 matmul while retaining the whole original F32/AD implementation."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
PARENT = "2a58b7e5394e099c45f157e5f653d542652082e539e4be7433a3b070a27516d8"
DSL = "22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77"
PREFIX = "f64matmul2781_"

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path):
    path = Path(path)
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink == 1,
         "ordinary single-link source: " + str(path))
    raw = path.read_bytes()
    b = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(a, k) == getattr(b, k) for k in fields) and len(raw) == a.st_size,
         "whole source stable: " + str(path))
    return raw

def functions(source):
    matches = list(re.finditer(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", source, re.M))
    rows = {m[1]: m[0] for m in matches}
    need(len(rows) == len(matches), "all native function names unique")
    return rows

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "actual -I -S -B with assertions")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw = read(args.parent)
    need(pin(raw)["sha256"] == PARENT, "exact complete frozen parent2774-v12")
    source = raw.decode()
    old = functions(source)
    need(len(old) == 2774 and PREFIX not in source, "whole parent function census")
    helper_index_raw = read(HERE / "original-helper-index.json")
    helper_index = json.loads(helper_index_raw)
    for name, expected in helper_index.items():
        need(pin(old[name]) == expected, "whole previously read mathematical helper unchanged: " + name)
    basis = read(HERE / "basis-hia-dsl.py")
    need(pin(basis)["sha256"] == DSL, "whole fixed HIA authoring utility")
    spec = importlib.util.spec_from_file_location("f64_matmul_fixed_hia_authoring", HERE / "basis-hia-dsl.py")
    M = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(M)
    M.PREFIX = PREFIX
    F, A = M.Function, M.args
    emitted, inverse = [], []

    def clone(name, suffix, substitutions):
        original = old[name]
        edits = [("fn " + name + "(", "fn " + PREFIX + suffix + "("), *substitutions]
        result, records = original, []
        for before, after in edits:
            count = result.count(before)
            need(count > 0 and before != after and after not in result,
                 "explicit reversible native edit: " + name + " " + before[:70])
            result = result.replace(before, after)
            records.append(dict(before=before, after=after, count=count))
        undo = result
        for edit in reversed(records):
            need(undo.count(edit["after"]) == edit["count"], "all complete inverse edit occurrences")
            undo = undo.replace(edit["after"], edit["before"])
        need(undo == original, "whole original native function restored: " + name)
        inverse.append(dict(original_name=name, new_name=PREFIX + suffix, original=pin(original),
                            successor=pin(result), edits=records, whole_inverse=True))
        emitted.append(result)

    # Whole F32 forward and backward entry remains available, with only a renamed declaration.
    clone("matmul", "previous", [])

    # The geometry, empty extent handling, broadcast rules, resource bounds and version rule
    # are the original matmul body. No original record, backward helper, or numeric kernel is edited.
    block_before = """  v722:u64 = const() {"value":25}
  forward_version:u64 = call(v705,v720,v706,v707) {"function":"matmul_output_version"}
  v723:u64 = call(v705,v720,v722,v706,v707) {"function":"record"}
  v724:u64 = call(v705,v720) {"function":"dptr"}
  v725:u64 = const() {"value":176}
  v726:u64 = int.add.wrap(v724,v725)
  v727:u64 = call(v705,v726,v716) {"function":"putw"}
  v728:u64 = const() {"value":184}
  v729:u64 = int.add.wrap(v724,v728)
  v730:u64 = call(v705,v729,v712) {"function":"putw"}"""
    block_after = """  forward_version:u64 = call(v705,v720,v706,v707) {"function":"matmul_output_version"}
  v724:u64 = call(v705,v720) {"function":"dptr"}"""
    clone("matmul", "tensor", [
        ('{"function":"valid_f32"}', '{"function":"f64_valid"}'),
        ('{"function":"tnew"}', '{"function":"' + PREFIX + 'new"}'),
        (block_before, block_after),
        ('  v787:u64 = const() {"value":4}', '  v787:u64 = const() {"value":8}'),
        ('{"function":"matmul_forward_point"}', '{"function":"' + PREFIX + 'point"}'),
        ('  v791:u64 = call(v750,v789,v790) {"function":"put4"}',
         '  v791:u64 = call(v750,v789,v787,v790) {"function":"typed_store"}'),
    ])

    # The original broadcast index arithmetic is retained. Read k/batch-rank from
    # the admitted input geometry, without inventing AD edges or writing op metadata.
    clone("matmul_forward_index", "index", [
        ('  v36:u64 = call(v25,v35) {"function":"getw"}',
         '  v36:u64 = call(v25,forward_left_b2,forward_right_b2) {"function":"' + PREFIX + 'batches"}'),
        ('  v182:u64 = call(v143,v181) {"function":"getw"}',
         '  v182:u64 = call(v143,forward_left_b9) {"function":"' + PREFIX + 'inner"}'),
        ('  v197:u64 = call(v156,v196) {"function":"getw"}',
         '  v197:u64 = call(v156,forward_left_b10) {"function":"' + PREFIX + 'inner"}'),
    ])

    f = F("inner", A("s", "a"))
    s, a = f.start
    p = f.call("dptr", s, a)
    rank = f.load(s, p)
    last = f.op("int.sub.wrap", rank, f.const(1))
    address = f.op("int.add.wrap", f.at(p, 96), f.op("int.mul.wrap", last, f.const(8)))
    f.ret(f.call("getw", s, address))
    emitted.append(f.done())

    f = F("batches", A("s", "a", "b"))
    s, a, b = f.start
    ra = f.load(s, f.call("dptr", s, a))
    rb = f.load(s, f.call("dptr", s, b))
    rank = f.choose(f.op("compare.gt", ra, rb), ra, rb)
    two = f.const(2)
    f.ret(f.choose(f.op("compare.gt", rank, two), f.op("int.sub.wrap", rank, two), f.const(0)))
    emitted.append(f.done())

    f = F("new", A("s", "rank", "shape", "requires"))
    s, rank, shape, requires = f.start
    f.branch(f.op("compare.eq", requires, f.const(0)),
             "allocate", [s, rank, shape], "bad", [s])
    s, rank, shape = f.block("allocate", A("s", "rank", "shape"))
    f.ret(f.call("typed_descriptor", s, rank, shape, f.const(0), f.const(1), f.const(4)))
    M.error(f, "bad", 5)
    emitted.append(f.done())

    f = F("point", A("s", "y", "i", "a", "b"))
    s, y, i, a, b = f.start
    k = f.own("inner", s, a)
    zero = f.const(0)
    f.jump("loop", [s, y, i, a, b, k, zero, zero])
    s, y, i, a, b, k, j, total = f.block("loop", A("s", "y", "i", "a", "b", "k", "j", "total"))
    f.branch(f.op("compare.lt", j, k), "step", [s, y, i, a, b, k, j, total], "done", [total])
    s, y, i, a, b, k, j, total = f.block("step", A("s", "y", "i", "a", "b", "k", "j", "total"))
    left = f.own("index", s, y, f.const(0), i, j, a, b)
    right = f.own("index", s, y, f.const(1), i, j, a, b)
    av = f.call("tget", s, a, left)
    bv = f.call("tget", s, b, right)
    product = f.call("mul64", av, bv)
    value = f.call("add64", total, product)
    f.jump("loop", [s, y, i, a, b, k, f.op("int.add.wrap", j, f.const(1)), value])
    total, = f.block("done", A("total"))
    f.ret(total)
    emitted.append(f.done())

    f = F("public", A("s", "a", "b"))
    s, a, b = f.start
    ok = f.call("valid", s, a)
    f.branch(f.op("compare.eq", ok, f.const(0)), "zero", [], "inspect", [s, a, b])
    s, a, b = f.block("inspect", A("s", "a", "b"))
    dtype = f.call("tensor_dtype", s, a)
    f.branch(f.op("compare.eq", dtype, f.const(4)), "f64", [s, a, b], "original", [s, a, b])
    s, a, b = f.block("f64", A("s", "a", "b"))
    f.ret(f.own("tensor", s, a, b))
    s, a, b = f.block("original", A("s", "a", "b"))
    f.ret(f.own("previous", s, a, b))
    M.result(f, "zero", 0)
    wrapper = f.done()
    need(wrapper.count("fn " + PREFIX + "public(") == 1, "one public declaration")
    wrapper = wrapper.replace("fn " + PREFIX + "public(", "fn matmul(")
    # The original argument resolver admits only the implemented F64 opcode32.
    # Other dtypes/opcodes and all raw-handle, public-lifetime and shape checks remain.
    gate_before = '  wide_not_admitted:bool = bool.and(v131,wide_not_unary)\n  v132:bool = bool.and(v123,wide_not_admitted)'
    gate_after = '  wide_not_admitted:bool = bool.and(v131,wide_not_unary)\n  f64_matmul_opcode:u64 = const() {"value":32}\n  f64_not_matmul:bool = compare.ne(v73,f64_matmul_opcode)\n  f64_still_not_admitted:bool = bool.and(wide_not_admitted,f64_not_matmul)\n  v132:bool = bool.and(v123,f64_still_not_admitted)'
    gate_original = old["command_argument"]
    need(gate_original.count(gate_before) == 1 and gate_after not in gate_original,
         "one complete original F64 command-argument admission")
    gate = gate_original.replace(gate_before, gate_after, 1)
    need(gate.replace(gate_after, gate_before, 1) == gate_original,
         "whole original argument admission inverse")
    need(len(emitted) == 7, "seven explicit additional native functions")
    suffix = "".join(emitted)
    need(source.count(old["matmul"]) == 1, "one original whole matmul function")
    complete = source.replace(old["matmul"], wrapper, 1).replace(gate_original, gate, 1) + suffix
    restored = complete[:-len(suffix)].replace(gate, gate_original, 1)
    need(restored.count(wrapper) == 1, "exact wrapper inverse")
    restored = restored.replace(wrapper, old["matmul"], 1)
    need(restored.encode() == raw, "whole original parent byte inverse")
    current = functions(complete)
    need(len(current) == 2781 and set(current) == set(old) | {PREFIX + x for x in
         ("previous", "tensor", "index", "inner", "batches", "new", "point")},
         "whole exact successor native function census")
    need(all(current[name] == body for name, body in old.items() if name not in ("matmul", "command_argument")),
         "all 2772 other original functions unchanged")
    need(current[PREFIX + "previous"].replace("fn " + PREFIX + "previous(", "fn matmul(", 1)
         == old["matmul"], "complete original F32/AD entry kept")
    out = args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    (out / "aggregate.hepta").write_bytes(complete.encode())
    (out / "kernels.hepta").write_text(wrapper + suffix)
    report = dict(schema="heptatorch.f64-matmul2781.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        parent=dict(path=str(args.parent), **pin(raw), functions=2774), source=pin(complete),
        functions=2781, added_functions=7, original_functions_unchanged=2772,
        original_F32_matmul_and_AD_body_retained=True, complete_parent_inverse=True,
        copied_geometry_whole_inverses=inverse, original_helper_inventory=helper_index,
        command_argument_inverse=dict(original=pin(gate_original), successor=pin(gate),
            before=gate_before, after=gate_after, count=1, whole_inverse=True),
        source_inputs={str(HERE/"basis-hia-dsl.py"):pin(basis),
                       str(HERE/"original-helper-index.json"):pin(helper_index_raw),
                       str(Path(__file__).resolve()):pin(read(__file__))},
        changes=["F64 opcode32 argument admission", "F64 low-rank matmul dispatch", "F64 sequential contraction in native HIA",
                 "native eight-byte output storage", "derive broadcast indices from actual inputs",
                 "preserve original empty, shape, work bound, public lifetime and output-version paths"],
        new_descriptor_fields=False, new_opcode=False, original_numeric_predicates_modified=False,
        requires_grad_F64_matmul_supported=False, ranks_above_four_supported=False,
        complete_native_build=False, numeric_or_Torch_qualification=False,
        full_pytorch_rewrite_complete=False)
    (out/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:report[key] for key in ("status","source","functions","complete_parent_inverse",
          "complete_native_build","numeric_or_Torch_qualification")},sort_keys=True))
if __name__ == "__main__":
    main()
