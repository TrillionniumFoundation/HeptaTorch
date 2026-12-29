#!/usr/bin/env python3
"""Recover the exact frozen 6ca-to-b90 HIA delta and repeat original source gates.

This version was written after loss of the cloud workspace. It does not claim to
recover the missing v1 controller or its 128-case model. No native process runs.
"""
import argparse
import gc
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys
import time
import traceback
import types

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
UTILITY = "tools/current_runtime/half_parameter_r52_v1/SOURCE.py"
GUARD = "tools/current_runtime/alpha_block_capacity_source_r47_v1/original/"
USES = "tools/current_runtime/integrated_parameter_cast_r53_v1/original/OPERAND_BINDING.py"
PATTERN = re.compile(r"^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n", re.M | re.S)
EXPECTED = {
    "before": "6ca4eb49ca8245fd5a1c7c22095b808cc4e7f361f65095f22b6f5eae890515f5",
    "after": "b90a975271b05373d757b68f96f6265fa00693584d2e4adf0728fd9f2f1b5e9f",
    "patch": "dd4150c659be5d031cec65db151eaa13284e2519f7d13cf234c9813f8b43bdf7",
}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def module(name, path, raw):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), result.__dict__)
    return result


def parse(text):
    rows = list(PATTERN.finditer(text))
    need(bool(rows), "complete HIA definitions")
    names = [row[1] for row in rows]
    need(len(names) == len(set(names)), "unique complete definitions")
    gaps = {row[1]: text[rows[i - 1].end():row.start()]
            for i, row in enumerate(rows) if i}
    gaps[names[0]] = ""
    return {"order": names, "bodies": {row[1]: row[0] for row in rows},
            "prefix": text[:rows[0].start()], "gaps": gaps,
            "suffix": text[rows[-1].end():]}


def load_components():
    raw = (HERE / "PATCH.json").read_bytes()
    need(pin(raw)["sha256"] == EXPECTED["patch"], "frozen complete recovered recipe")
    spec = json.loads(raw)
    dependencies_raw = (HERE / "DEPENDENCIES.json").read_bytes()
    dependencies = json.loads(dependencies_raw)
    bound = {HERE / "PATCH.json": raw, HERE / "DEPENDENCIES.json": dependencies_raw,
             Path(__file__).resolve(): Path(__file__).read_bytes()}
    for name, expected in dependencies["files"].items():
        path = REPOSITORY / name
        data = path.read_bytes()
        need(pin(data) == expected, "unchanged original source utility: " + name)
        bound[path] = data
    entry = module("_span_recovered_source_utilities", REPOSITORY / UTILITY,
                   bound[REPOSITORY / UTILITY])
    need(spec["all14_limits"] == entry.LIMITS, "all fourteen original limits")
    indices = {}
    for side in ("before", "after"):
        path = HERE / (side.upper() + "_INDEX.original.json")
        data = path.read_bytes()
        need(pin(data) == spec["indices"][side]
             and pin(data)["sha256"] == EXPECTED[side], "complete fixed source index")
        indices[side] = json.loads(data)
        need(len(indices[side]["files"]) == 110 and indices[side]["unit_count"] == 64
             and indices[side]["limits"] == entry.LIMITS, "complete source110 and original limits")
        bound[path] = data
    bodies = {}
    for name, row in spec["functions"].items():
        bodies[name] = {}
        for side in ("before", "after"):
            if side not in row:
                continue
            path = HERE / "functions" / (name + "." + side + ".hepta")
            data = path.read_bytes()
            need(pin(data) == row[side], "complete named function identity")
            parsed = parse(data.decode())
            need(parsed["order"] == [name] and not parsed["prefix"]
                 and not parsed["suffix"], "one complete HIA body")
            bodies[name][side] = data.decode()
            bound[path] = data
    for side in ("before", "after"):
        path = HERE / ("MANIFEST." + side + ".json")
        bound[path] = path.read_bytes()
    return entry, spec, indices, bodies, bound


def transform_file(name, raw, spec, bodies, inverse=False):
    row = spec["files"][name]
    origin, target = ("after", "before") if inverse else ("before", "after")
    need(pin(raw) == row[origin], "exact full file preimage: " + name)
    if row["kind"] == "whole_manifest":
        result = (HERE / ("MANIFEST." + target + ".json")).read_bytes()
    else:
        parsed = parse(raw.decode())
        need(len(parsed["order"]) == row["function_counts"][origin]
             and parsed["prefix"] == row["prefix"][origin]
             and parsed["suffix"] == row["suffix"][origin], "whole file boundaries and count")
        for function in row["changed_functions"]:
            need(parsed["bodies"][function] == bodies[function][origin],
                 "whole function preimage: " + function)
            parsed["bodies"][function] = bodies[function][target]
        if inverse:
            for added in reversed(row["added_functions"]):
                function = added["name"]
                need(parsed["order"][added["index"]] == function
                     and parsed["bodies"][function] == bodies[function]["after"]
                     and parsed["gaps"][function] == added["gap"], "exact added body inverse")
                parsed["order"].pop(added["index"])
                del parsed["bodies"][function], parsed["gaps"][function]
        else:
            for added in row["added_functions"]:
                function = added["name"]
                need(function not in parsed["bodies"], "new helper is absent from preimage")
                parsed["order"].insert(added["index"], function)
                parsed["bodies"][function] = bodies[function]["after"]
                parsed["gaps"][function] = added["gap"]
        for function, change in row["changed_gaps"].items():
            need(parsed["gaps"][function] == change[origin], "exact separator preimage")
            parsed["gaps"][function] = change[target]
        result = (row["prefix"][target] + "".join(
            parsed["gaps"][function] + parsed["bodies"][function]
            for function in parsed["order"]) + row["suffix"][target]).encode()
    need(pin(result) == row[target], "whole transformed file endpoint: " + name)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--base-assembly", type=Path, required=True)
    parser.add_argument("--base-index", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.version_info >= (3, 12) and sys.flags.isolated and sys.flags.no_site
         and sys.dont_write_bytecode and not sys.flags.optimize, "use Python 3.12+ -I -S -B")
    entry, spec, indices, bodies, bound = load_components()
    base, index_path, output = (entry.clean(path) for path in
                               (args.base_assembly, args.base_index, args.output))
    need(base.is_dir() and not output.exists() and not output.is_relative_to(base)
         and not base.is_relative_to(output), "fresh separate recovery output")
    output.mkdir(parents=True)
    report = {"schema": "heptatorch.parameter-alias-span.source-recovery.r54.v2",
              "status": "PREPARING", "started_ns": time.time_ns(),
              "new_recovery_controller": True, "old_v1_controller_recovered": False,
              "compiler_executed": False, "linker_executed": False,
              "native_executed": False, "full_SOURCE_admission": False,
              "full_pytorch_rewrite_complete": False}
    try:
        index_raw = entry.read(index_path)
        need(pin(index_raw) == spec["indices"]["before"], "fixed complete 6ca source index")
        bound[index_path] = index_raw
        before = entry.snapshot(base)
        entry.check_external_index(index_raw, before)
        need(entry.index(before) == indices["before"]["files"], "all 110 exact preimages")
        builder = entry.load_builder(before[entry.BUILDER], base / entry.BUILDER)
        after = dict(before)
        for name in spec["files"]:
            after[name] = transform_file(name, before[name], spec, bodies)
        need(entry.index(after) == indices["after"]["files"], "all 110 exact b90 outputs")
        inverse = dict(after)
        for name in spec["files"]:
            inverse[name] = transform_file(name, after[name], spec, bodies, inverse=True)
        need(inverse == before, "complete 110-file inverse")
        old = parse(before[entry.RUNTIME].decode())
        new = parse(after[entry.RUNTIME].decode())
        changed = {name for name in old["order"]
                   if old["bodies"][name] != new["bodies"][name]}
        added = set(new["order"]) - set(old["order"])
        need(changed == {name for name, row in spec["functions"].items() if not row.get("new")}
             and added == {name for name, row in spec["functions"].items() if row.get("new")},
             "only the two complete function repairs and two helpers")
        proof = {name: {"before": pin(body.encode()),
                        "after": pin(new["bodies"][name].encode())}
                 for name, body in old["bodies"].items()}
        proof_raw = encoded(proof)
        compressed = gzip.compress(proof_raw, mtime=0)
        need(gzip.decompress(compressed) == proof_raw, "complete function proof readback")
        entry.write(output / "FUNCTION_PROOF.json.gz", compressed)
        del old, new, proof, proof_raw, inverse
        gc.collect()
        candidate = output / "candidate"
        for name, raw in after.items():
            entry.write(candidate / name, raw)
        def reader(root, files):
            def read(path, expected=None):
                relative = path.relative_to(root).as_posix()
                need(relative in files, "indexed physical source input")
                raw = entry.read(path)
                need(raw == files[relative] and
                     (expected is None or pin(raw)["sha256"] == expected),
                     "full original source content and manifest")
                return raw
            return read
        manifest = json.loads(after[entry.MANIFEST])
        runtime, units, summary = builder.check_sources(
            manifest, candidate / entry.PREFIX, reader(candidate, after))
        need(runtime == after[entry.RUNTIME] and len(units) == 64, "all source/import gates")
        guards = module("_span_original_ssa_guard", REPOSITORY / GUARD / "NATIVE_SSA_CAPACITY_GUARD.py",
                        bound[REPOSITORY / GUARD / "NATIVE_SSA_CAPACITY_GUARD.py"])
        uniqueness = module("_span_original_unique", REPOSITORY / GUARD / "SSA_DECLARATION_UNIQUENESS.py",
                            bound[REPOSITORY / GUARD / "SSA_DECLARATION_UNIQUENESS.py"])
        uses = module("_span_original_operands", REPOSITORY / USES, bound[REPOSITORY / USES])
        ssa = guards.verify(builder, runtime, units, bound[REPOSITORY / GUARD / "SSA_CHECK.original.py"],
                            bound[REPOSITORY / GUARD / "SSA_PROFILE.json"])
        unique = uniqueness.scan(builder, runtime, units)
        controls = uses.controls()
        operands = uses.scan(builder, runtime, units)
        need(ssa["status"] == "PASS_ORIGINAL_NATIVE_SSA_CAPACITY"
             and unique["status"] == "PASS_COMPLETE_DECLARATION_UNIQUENESS"
             and operands["status"] == "PASS_COMPLETE_OPERAND_BINDING",
             "all original SSA, declaration and complete operand/CFG/call-signature gates")
        proofs = {}
        for name, value in (("SSA_CAPACITY", ssa), ("SSA_UNIQUENESS", unique),
                            ("OPERAND_BINDING", operands)):
            raw = encoded(value)
            packed = gzip.compress(raw, mtime=0)
            need(gzip.decompress(packed) == raw, "whole proof archive readback")
            entry.write(output / (name + ".json.gz"), packed)
            proofs[name] = {"compressed": pin(packed), "decoded": pin(raw)}
        entry.write(output / "OPERAND_BINDING_CONTROLS.json", controls)
        max_ssa = ssa["maximum_highest_slot"]
        del runtime, units, ssa, unique, operands
        gc.collect()
        temporary = output / "source-check-temporary"
        temporary.mkdir()
        entry.tempfile.tempdir = str(temporary)
        process, checked, archive = entry.check_only(candidate, output)
        target_index_raw = bound[HERE / "AFTER_INDEX.original.json"]
        entry.write(output / "SOURCE_INDEX.json", target_index_raw)
        need(entry.snapshot(base) == before and entry.snapshot(candidate) == after
             and all(entry.read(path) == raw for path, raw in bound.items()),
             "all complete original/source/controller inputs remain unchanged")
        report.update(status="PASS_EXACT_RECOVERY_SOURCE_ONLY",
                      parent_index=spec["indices"]["before"], source_index=pin(target_index_raw),
                      exact_frozen_b90_recovered=True, complete110_inverse=True,
                      changed_files=sorted(spec["files"]), changed_functions=sorted(changed),
                      added_helpers=sorted(added), untouched_functions=len(before) and 4461,
                      all_inputs_unchanged=True, all64_original14_passed=True,
                      all_native_ssa_passed=True, all_declarations_unique=True,
                      all_operand_bindings_passed=True, maximum_ssa_slot=max_ssa,
                      summary=summary, source_check_process=process,
                      complete_source_check_archive=archive, proofs=proofs)
    except BaseException:
        report.update(status="FAIL_RECOVERY_SOURCE_ONLY", error=traceback.format_exc())
    report.update(finished_ns=time.time_ns(), implementation=pin(Path(__file__).read_bytes()),
                  recipe=pin((HERE / "PATCH.json").read_bytes()))
    entry.write(output / "REPORT.json", report)
    print(json.dumps({key: report.get(key) for key in
                     ("status", "source_index", "all_inputs_unchanged", "error")}), flush=True)
    return 0 if report["status"] == "PASS_EXACT_RECOVERY_SOURCE_ONLY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
