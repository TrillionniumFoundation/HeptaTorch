#!/usr/bin/env python3
"""Compose native round, rounding and abs AD with strided F64 unary operators."""
import argparse
import difflib
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PARENT = "7c694aa22f70e7d9ed4f044fce73ad0e56d730b37fd8a38b3c5a3cd4a8165157"
BASE854 = "87e459f0db0b18aa3e1f3b0fb752dc16c51e97b1a606f9a7fcba45bcbcc580e7"
PINS = {
    "unified_autograd/compose.py": "99108d175270380ee7e5f612dc57445ed74d9802700f61bd9fb6ced66bfeca93",
    "unified_round_arg/compose.py": "e0e73b5c03c0bf56a06a7c96e64730cde42d4d738c33dbed3276d2d67c27d25d",
    "opt_in_rounding_autograd/project.py": "ae8c535c98877d180d6c32653b55607e24718c5b271c4292ecfa426706e06d4b",
    "opt_in_rounding_autograd/source-contract.json": "fd7ccc6fa442a8fce8eeb5eaee90e582311266a7399ccbb5b4f86d3d128f5073",
    "opt_in_rounding_autograd/backward.hepta": "cc7a483b98aa00023bfdec43b9159c7ed9a0f4e759c8f1d682f14714ee50c11f",
    "opt_in_abs_f32_autograd/project.py": "c86afa161c7d22df15fdbceb080d23aae156f293b699098307c4b4a6eb2e8746",
    "opt_in_abs_f32_autograd/abs.hepta": "5c7b80a39aeccc0d755afb4c645f24f2f64d55ca032e23fe0d3541e4404e20ea",
    "opt_in_abs_f32_autograd/backward.hepta": "868b7d8eb28a08ac5ab43e11acb540694644ceec6464852f62ccab8fdc49b696",
    "opt_in_f64_unary_strided/project.py": "7d2386a4a4accc0b514826196f38c00fc9f72b655d6511aaf3b7e566ea1c6bde",
    "opt_in_f64_unary_strided/source-contract.json": "7e22f7c67f623b7563eff4c6a89b34df096278d9e15e2a493eb0d634061148bc",
    "opt_in_f64_unary_strided/unary.hepta": "2a34d8418ef7be30db58efb9351f7b0681c1394ea1416c50d8eb76a99e5d5c08",
}
ROUNDING_CHANGED = {b"opt_in_round_f32", b"partial_apply_node", b"gradient_direct",
                    b"to_original_incoming_describe"}
ABS_CHANGED = {b"unary", b"record_body", b"partial_apply_node", b"gradient_direct",
               b"to_original_incoming_describe"}
SHARED = {b"partial_apply_node", b"gradient_direct", b"to_original_incoming_describe"}
ROUNDING_ADDED = {b"opt_in_rounding_f32_backward"}
ABS_ADDED = {b"opt_in_abs_f32", b"opt_in_abs_f32_gradient_word", b"opt_in_abs_f32_backward"}
CHANGED = ROUNDING_CHANGED | ABS_CHANGED | {b"opt_in_f64_unary"}
ADDED = ROUNDING_ADDED | ABS_ADDED


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def checked(path):
    raw = (HERE.parent / path).read_bytes()
    if sha(raw) != PINS[path]:
        raise ValueError("component source changed: " + path)
    return raw


def load(path):
    checked(path)
    full = HERE.parent / path
    spec = importlib.util.spec_from_file_location("expanded_" + full.parent.name, full)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def replace(raw, old, new):
    if not old or raw.count(old) != 1:
        raise ValueError("ambiguous component merge anchor")
    return raw.replace(old, new, 1)


def disjoint_boolean_merge(original, rounding, absolute):
    """Apply the abs component's single exact line edit to the rounding body."""
    old_lines, new_lines = original.splitlines(keepends=True), absolute.splitlines(keepends=True)
    edits = [edit for edit in difflib.SequenceMatcher(None, old_lines, new_lines, autojunk=False).get_opcodes()
             if edit[0] != "equal"]
    if len(edits) != 1 or edits[0][0] != "replace":
        raise ValueError("the pinned abs Boolean transition is not one replacement")
    _, i, j, k, l = edits[0]
    old, new = b"".join(old_lines[i:j]), b"".join(new_lines[k:l])
    if replace(original, old, new) != absolute:
        raise ValueError("abs Boolean transition differs from its independently projected body")
    result = replace(rounding, old, new)
    if replace(result, new, old) != rounding:
        raise ValueError("combined Boolean transition did not recover rounding component")
    return result


def partial_merge(original, rounding, absolute):
    """Dispatch graph53 then graph54, followed by unchanged round52/square51."""
    original_branch = b"  branch is_round round_backward(v0,v1) square_select(v0,v1,v5,v7,is_square)\n"
    merged = (
        b'  rounding_graph_op:u64 = const() {"value":53}\n'
        b"  is_rounding:bool = compare.eq(v5,rounding_graph_op)\n"
        b'  abs_graph_op:u64 = const() {"value":54}\n'
        b"  is_abs:bool = compare.eq(v5,abs_graph_op)\n"
        b"  branch is_rounding rounding_backward(v0,v1) abs_select(v0,v1,v5,v7,is_square,is_round,is_abs)\n"
        b"block rounding_backward(szb:mutbuf,yzb:u64)\n"
        b'  rzb:u64 = call(szb,yzb) {"function":"opt_in_rounding_f32_backward"}\n'
        b"  ret(rzb)\n"
        b"block abs_select(sas:mutbuf,yas:u64,oas:u64,vas:bool,qas:bool,ras:bool,aas:bool)\n"
        b"  branch aas abs_backward(sas,yas) abs_previous(sas,yas,oas,vas,qas,ras)\n"
        b"block abs_backward(sa:mutbuf,ya:u64)\n"
        b'  ra:u64 = call(sa,ya) {"function":"opt_in_abs_f32_backward"}\n'
        b"  ret(ra)\n"
        b"block abs_previous(absp:mutbuf,abyp:u64,abop:u64,abvp:bool,absqp:bool,abrp:bool)\n"
        b"  branch abrp round_backward(absp,abyp) square_select(absp,abyp,abop,abvp,absqp)\n")
    for block in (
        b"block rounding_backward(szb:mutbuf,yzb:u64)\n"
        b'  rzb:u64 = call(szb,yzb) {"function":"opt_in_rounding_f32_backward"}\n  ret(rzb)\n',
        b"block abs_backward(sa:mutbuf,ya:u64)\n"
        b'  ra:u64 = call(sa,ya) {"function":"opt_in_abs_f32_backward"}\n  ret(ra)\n'):
        component = rounding if b"rounding_backward" in block else absolute
        if component.count(block) != 1 or merged.count(block) != 1:
            raise ValueError("merged reverse dispatch changed an executed component call")
    result = replace(original, original_branch, merged)
    if replace(result, merged, original_branch) != original:
        raise ValueError("merged reverse dispatch did not restore its complete predecessor")
    return result


def expand(parent854):
    """Return final858, exact source report, and its pre-F64-transition parent."""
    if sha(parent854) != BASE854:
        raise ValueError("the fixed common854 source is required")
    for path in PINS:
        checked(path)
    utility = load("unified_round_arg/compose.py")
    rounding_module = load("opt_in_rounding_autograd/project.py")
    abs_module = load("opt_in_abs_f32_autograd/project.py")
    f64_module = load("opt_in_f64_unary_strided/project.py")
    rounding = rounding_module.project(parent854)
    absolute = abs_module.project(parent854)
    rounding_report = rounding_module.verify(parent854, rounding)
    abs_report = abs_module.verify(parent854, absolute)
    base, rb, ab = map(utility.bodies, (parent854, rounding, absolute))
    if utility.changed(base, rb) != (ROUNDING_CHANGED, ROUNDING_ADDED):
        raise ValueError("rounding component native function inventory differs")
    if utility.changed(base, ab) != (ABS_CHANGED, ABS_ADDED):
        raise ValueError("abs component native function inventory differs")
    if ROUNDING_CHANGED & ABS_CHANGED != SHARED:
        raise ValueError("unexpected native component conflict")
    replacements = {name: rb[name] for name in ROUNDING_CHANGED - SHARED}
    replacements.update({name: ab[name] for name in ABS_CHANGED - SHARED})
    replacements[b"partial_apply_node"] = partial_merge(base[b"partial_apply_node"],
                                                       rb[b"partial_apply_node"], ab[b"partial_apply_node"])
    for name in SHARED - {b"partial_apply_node"}:
        replacements[name] = disjoint_boolean_merge(base[name], rb[name], ab[name])
    result = parent854
    for name, new in sorted(replacements.items()):
        result = replace(result, base[name], new)
    suffix = checked("opt_in_rounding_autograd/backward.hepta") + checked("opt_in_abs_f32_autograd/abs.hepta") + checked("opt_in_abs_f32_autograd/backward.hepta")
    result += suffix
    expected = {**base, **replacements, **{name: rb[name] for name in ROUNDING_ADDED},
                **{name: ab[name] for name in ABS_ADDED}}
    pre = utility.bodies(result)
    if pre != expected or len(pre) != 858:
        raise ValueError("undeclared byte or function change before F64 projection")
    inverse = result[:-len(suffix)]
    for name, new in sorted(replacements.items()):
        inverse = replace(inverse, new, base[name])
    if inverse != parent854:
        raise ValueError("expanded AD source did not recover every common854 byte")
    pre_f64 = result
    result = f64_module.transform(pre_f64)
    f64_report = f64_module.source_report(pre_f64, result, composed=True)
    final = utility.bodies(result)
    if utility.changed(base, final) != (CHANGED, ADDED) or len(CHANGED) != 7 or len(ADDED) != 4:
        raise ValueError("expanded858 does not have exactly seven changed and four added functions")
    expected[b"opt_in_f64_unary"] = (HERE.parent / "opt_in_f64_unary_strided/unary.hepta").read_bytes()
    if final != expected:
        raise ValueError("final858 function bodies differ from the declared composition")
    inverse_f64 = replace(result, final[b"opt_in_f64_unary"], base[b"opt_in_f64_unary"])
    if inverse_f64 != pre_f64:
        raise ValueError("F64 inverse did not recover the complete pre-F64858 source")
    report = {
        "schema": "heptatorch.unified-expanded-autograd-source.v1",
        "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "native_executed": False,
        "parent_source_sha256": BASE854, "base_source_sha256": BASE854,
        "base854_source_sha256": BASE854, "rounding855_source_sha256": sha(rounding),
        "abs857_source_sha256": sha(absolute), "pre_f64_source_sha256": sha(pre_f64),
        "source_sha256": sha(result), "functions": len(final),
        "changed_functions": [name.decode() for name in sorted(CHANGED)],
        "added_functions": [name.decode() for name in sorted(ADDED)],
        "shared_reverse_functions": [name.decode() for name in sorted(SHARED)],
        "function_sha256": {name.decode(): sha(final[name]) for name in sorted(CHANGED | ADDED)},
        "graph_operations": {"square": 51, "round": 52, "trunc_floor_ceil": 53, "abs": 54},
        "all_added_helpers_identical_to_executed_components": True,
        "exact_inverse_to_common854_verified": True, "exact_inverse_to_pre_f64_verified": True,
        "all_847_unrelated_parent_functions_unchanged": True,
        "rounding_component": rounding_report, "abs_component": abs_report,
        "f64_component": f64_report, "component_pins": PINS,
        "canonical_credit": False, "full_pytorch_rewrite_complete": False,
    }
    return result, report, pre_f64


def compose(parent848):
    if sha(parent848) != PARENT:
        raise ValueError("the fixed preserving-profile848 source is required")
    parent854, common_report = load("unified_autograd/compose.py").compose(parent848)
    result, report, _ = expand(parent854)
    report = {**report, "parent_source_sha256": PARENT,
              "parent848_source_sha256": PARENT,
              "round_parent_source_sha256": common_report["round_parent_source_sha256"],
              "base854_report": common_report}
    return result, report


def verify(parent854, candidate):
    result, report, _ = expand(parent854)
    if result != candidate:
        raise ValueError("candidate differs from the exact combined858 source")
    return report


def source_report(parent848, candidate):
    result, report = compose(parent848)
    if result != candidate:
        raise ValueError("candidate differs from the complete848-to-858 composition")
    return report


def write_source(path, source, report, expected_build=None, before_f64=False):
    path.mkdir(parents=True, exist_ok=False)
    aggregate = path / "aggregate.hepta"
    aggregate.write_bytes(source)
    (path / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
               "--runtime", str(aggregate), "--name", "unified-expanded-autograd858" + ("-pre-f64" if before_f64 else ""),
               "--prefix", "expandedad", "--output", str(path / "source")]
    if expected_build:
        command += ["--expected-build", str(expected_build)]
    subprocess.run(command, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    parser.add_argument("--pre-f64-output", type=Path)
    parser.add_argument("--expected-pre-f64-build", type=Path)
    args = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    parent848 = args.parent_source.read_bytes()
    source, report = compose(parent848)
    write_source(args.output, source, report, args.expected_build)
    if args.pre_f64_output:
        parent854, _ = load("unified_autograd/compose.py").compose(parent848)
        final, _, pre_f64 = expand(parent854)
        if final != source:
            raise ValueError("composition changed during partitioning")
        pre_report = {"schema": "heptatorch.unified-expanded-autograd-pref64-source.v1",
                      "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "native_executed": False,
                      "parent_source_sha256": PARENT, "base_source_sha256": BASE854,
                      "round_parent_source_sha256": report["round_parent_source_sha256"],
                      "source_sha256": sha(pre_f64), "stage": "before_strided_f64_unary",
                      "final_source_sha256": sha(final), "functions": 858,
                      "changed_functions": [name.decode() for name in sorted(CHANGED - {b"opt_in_f64_unary"})],
                      "added_functions": [name.decode() for name in sorted(ADDED)],
                      "all_848_unrelated_parent_functions_unchanged": True,
                      "exact_inverse_to_common854_verified": True,
                      "final_successor_projection": report,
                      "canonical_credit": False, "full_pytorch_rewrite_complete": False}
        pre_report["function_sha256"] = {name: digest for name, digest in report["function_sha256"].items()
                                         if name != "opt_in_f64_unary"}
        write_source(args.pre_f64_output, pre_f64, pre_report, args.expected_pre_f64_build, before_f64=True)
    elif args.expected_pre_f64_build:
        raise ValueError("--expected-pre-f64-build requires --pre-f64-output")
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "pre_f64_source_sha256", "functions")}, sort_keys=True))


if __name__ == "__main__":
    main()
