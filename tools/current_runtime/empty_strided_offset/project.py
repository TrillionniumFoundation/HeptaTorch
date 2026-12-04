#!/usr/bin/env python3
"""Extend checked empty as_strided offsets to native F32 and I64 tensors."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PARENT = "7c694aa22f70e7d9ed4f044fce73ad0e56d730b37fd8a38b3c5a3cd4a8165157"
CHANGED = ("to_strided_view", "public_f64_empty_strided_view", "so_f64_empty_offset_live")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def bodies(raw):
    matches = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw, re.M))
    result = {m[1].decode(): raw[m.start():raw.index(b"\nend\n", m.start()) + 5] for m in matches}
    if len(result) != len(matches):
        raise ValueError("duplicate native function")
    return result


def replace(raw, before, after):
    before, after = before.encode(), after.encode()
    if raw.count(before) != 1:
        raise ValueError("changed native transition anchor: " + before[:100].decode())
    return raw.replace(before, after, 1)


def project(parent):
    if sha(parent) != PARENT:
        raise ValueError("the complete fixed848 source is required")
    old = bodies(parent)
    new = {}
    new["to_strided_view"] = replace(old["to_strided_view"],
        "  branch direct_f64 f64_constructor(v120,v121,v122,v123,v124,v125,v126) guarded_constructor(v120,v121,v122,v123,v124,v125,v126)\n",
        '  empty_f32_code:u64 = const() {"value":0}\n'
        '  empty_i64_code:u64 = const() {"value":2}\n'
        '  empty_f32:bool = compare.eq(constructor_dtype,empty_f32_code)\n'
        '  empty_i64:bool = compare.eq(constructor_dtype,empty_i64_code)\n'
        '  empty_typed:bool = bool.or(empty_f32,empty_i64)\n'
        '  empty_grad_field:u64 = const() {"value":32}\n'
        '  empty_op_field:u64 = const() {"value":40}\n'
        '  empty_grad_at:u64 = int.add.wrap(v126,empty_grad_field)\n'
        '  empty_op_at:u64 = int.add.wrap(v126,empty_op_field)\n'
        '  empty_grad:u64 = call(v121,empty_grad_at) {"function":"getw"}\n'
        '  empty_op:u64 = call(v121,empty_op_at) {"function":"getw"}\n'
        '  empty_ad_bits:u64 = bit.or(empty_grad,empty_op)\n'
        '  empty_no_ad:bool = compare.eq(empty_ad_bits,empty_f32_code)\n'
        '  empty_direct:bool = bool.and(empty_typed,empty_no_ad)\n'
        '  direct_empty_dtype:bool = bool.or(direct_f64,empty_direct)\n'
        '  branch direct_empty_dtype f64_constructor(v120,v121,v122,v123,v124,v125,v126) guarded_constructor(v120,v121,v122,v123,v124,v125,v126)\n')
    new["public_f64_empty_strided_view"] = replace(old["public_f64_empty_strided_view"],
        '  os_limit:u64 = const() {"value":134217728}\n',
        '  os_byte_limit:u64 = const() {"value":1073741824}\n'
        '  os_limit:u64 = int.div.checked(os_byte_limit,os_width)\n')
    guard = old["so_f64_empty_offset_live"]
    # The first fixed threshold remains a safe lower bound for every admitted
    # width. The exact dtype-dependent threshold is checked once the descriptor
    # has been validated and its width can be read safely.
    guard = replace(guard,
        '  offset_guard_96:u64 = const() {"value":4}\n'
        '  offset_guard_97:bool = compare.ne(offset_guard_95,offset_guard_96)\n',
        '  offset_guard_96:u64 = const() {"value":4}\n'
        '  empty_i64:u64 = const() {"value":2}\n'
        '  empty_f32:u64 = const() {"value":0}\n'
        '  empty_is_f64:bool = compare.eq(offset_guard_95,offset_guard_96)\n'
        '  empty_is_i64:bool = compare.eq(offset_guard_95,empty_i64)\n'
        '  empty_is_f32:bool = compare.eq(offset_guard_95,empty_f32)\n'
        '  empty_wide:bool = bool.or(empty_is_f64,empty_is_i64)\n'
        '  empty_dtype_ok:bool = bool.or(empty_wide,empty_is_f32)\n'
        '  empty_not_dtype:bool = bool.not(empty_dtype_ok)\n'
        '  empty_element_width:u64 = select(empty_is_f32,offset_guard_96,offset_guard_88)\n'
        '  empty_max_bytes:u64 = const() {"value":1073741824}\n'
        '  empty_max_elements:u64 = int.div.checked(empty_max_bytes,empty_element_width)\n'
        '  empty_tag_mask:u64 = const() {"value":9223372036854775807}\n'
        '  empty_exact_offset:u64 = bit.and(offset_guard_41,empty_tag_mask)\n'
        '  empty_noncanonical:bool = compare.le(empty_exact_offset,empty_max_elements)\n'
        '  offset_guard_97:bool = bool.or(empty_not_dtype,empty_noncanonical)\n')
    guard = replace(guard,
        '  offset_guard_320:u64 = const() {"value":4}\n'
        '  offset_guard_321:bool = compare.ne(offset_guard_319,offset_guard_320)\n',
        '  empty_child_dtype_field:u64 = const() {"value":576}\n'
        '  empty_child_dtype_at:u64 = int.add.wrap(offset_guard_299,empty_child_dtype_field)\n'
        '  offset_guard_320:u64 = call(offset_guard_294,empty_child_dtype_at) {"function":"getw"}\n'
        '  offset_guard_321:bool = compare.ne(offset_guard_319,offset_guard_320)\n')
    new["so_f64_empty_offset_live"] = guard
    contract = json.loads((HERE / "source-contract.json").read_text())
    if (contract["schema"] != "heptatorch.empty-strided-offset-source-contract.v1"
            or contract["parent_source_sha256"] != PARENT
            or tuple(contract["changed_functions"]) != CHANGED):
        raise ValueError("changed empty-view native source contract")
    for name in CHANGED:
        raw = (HERE / (name + ".hepta")).read_bytes()
        if raw != new[name] or sha(raw) != contract["native_files"][name + ".hepta"]:
            raise ValueError("native function differs from complete checked transition: " + name)
        new[name] = raw
    result = parent
    for name in CHANGED:
        result = result.replace(old[name], new[name], 1)
    inverse = result
    for name in CHANGED:
        inverse = inverse.replace(new[name], old[name], 1)
    if inverse != parent or set(bodies(result)) != set(old):
        raise ValueError("complete source inverse mismatch")
    if sha(result) != contract["source_sha256"]:
        raise ValueError("complete native candidate source changed")
    return result


def verify(parent, candidate):
    if project(parent) != candidate:
        raise ValueError("candidate differs from exact empty-offset transition")
    old, new = bodies(parent), bodies(candidate)
    changed = sorted(name for name in old if old[name] != new[name])
    if changed != sorted(CHANGED):
        raise ValueError("undeclared changed functions")
    return {"schema": "heptatorch.empty-strided-offset-source.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "native_executed": False,
            "source_sha256": sha(candidate), "parent_source_sha256": sha(parent),
            "functions": len(new), "changed_functions": changed,
            "added_functions": [], "exact_inverse_verified": True,
            "all_other_function_bodies_unchanged": True,
            "full_pytorch_rewrite_complete": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    args = parser.parse_args()
    assert not sys.flags.optimize
    parent = args.parent_source.read_bytes()
    candidate = project(parent)
    args.output.mkdir(parents=True, exist_ok=False)
    aggregate = args.output / "aggregate.hepta"
    aggregate.write_bytes(candidate)
    (args.output / "projection.json").write_text(json.dumps(verify(parent, candidate), indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
               "--runtime", str(aggregate), "--name", "empty-strided-offset848",
               "--prefix", "empty848", "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
