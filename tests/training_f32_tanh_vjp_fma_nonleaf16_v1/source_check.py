#!/usr/bin/env python3
"""Read every complete original16 input and both the old and fused-VJP binding inverses."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path):
    path = Path(path)
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1 and not path.is_symlink(),
         "complete ordinary source " + str(path))
    raw = path.read_bytes()
    z = path.lstat()
    need(len(raw) == a.st_size and all(getattr(a, key) == getattr(z, key)
         for key in ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable whole source " + str(path))
    return raw

def whole(original, current, proof):
    need(pin(original) == proof["original"] and pin(current) == proof["derived"],
         "complete original and current source identities")
    value = original.decode()
    for edit in proof["edits"]:
        need(value.count(edit["before"]) == edit["count"], "every whole forward occurrence")
        value = value.replace(edit["before"], edit["after"])
    need(value.encode() == current, "whole forward source equality")
    for edit in reversed(proof["edits"]):
        need(value.count(edit["after"]) == edit["count"], "every whole inverse occurrence")
        value = value.replace(edit["after"], edit["before"])
    need(value.encode() == original and proof["whole_original_inverse"],
         "entire original source recovered")
    return dict(original=pin(original), current=pin(current), edits=len(proof["edits"]),
                complete_forward=True, complete_inverse=True)

def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated checked source preparation")
    ledger = {}
    def get(path):
        path = Path(path)
        raw = read(path)
        ledger[str(path)] = pin(raw)
        return raw
    lock = json.loads(get(HERE / "source-lock.json"))
    need(lock["schema"] == "heptatorch.training-f32-tanh-vjp-fma.nonleaf16.sources.v1",
         "exact complete source contract")
    for group in ("own", "shared", "basis", "production"):
        for relative, expected in lock[group].items():
            name = Path(relative)
            need(not name.is_absolute() and ".." not in name.parts, "contained source name")
            raw = get(REPO / name)
            need(pin(raw) == expected, "complete frozen " + group + " input " + relative)
            if name.suffix == ".py":
                compile(raw, str(REPO / name), "exec", dont_inherit=True)
    original_inputs = json.loads(get(HERE / "original-inputs.json"))
    for group in ("native", "reference"):
        for row in original_inputs[group]:
            raw = get(Path(row["physical_path"]))
            need(pin(raw) == {k:row[k] for k in ("bytes", "sha256")},
                 "entire original " + group + " source " + row["physical_path"])
            if Path(row["physical_path"]).suffix == ".py":
                compile(raw, row["physical_path"], "exec", dont_inherit=True)
    native = Path(original_inputs["native_root"])
    reference = Path(original_inputs["reference_root"])
    plan_raw = get(native / "cases.json")
    need(plan_raw == get(reference / "cases.json"), "every literal native/reference case byte")
    plan = json.loads(plan_raw)
    need(len(plan["cases"]) == 16 and
         {(c["rank"], c["unary_operation"], c["order"], c["backward_opcode"]) for c in plan["cases"]} ==
         {(rank, op, order, opcode) for rank in (5, 64) for op in (14, 15)
          for order in ("prefix", "suffix") for opcode in (57, 58)},
         "all original sixteen cases without projection")
    need(all(c["seed"]["dtype"] == 0 and all(v["dtype"] == 0 and v["requires"] == 1
         for v in c["inputs"].values()) for c in plan["cases"]), "original actual F32 gradients and seeds")
    checks = {}
    for name, original, current, inverse in (
        ("native", "basis-native-controller.py", "native_controller.py", "native-controller-inverse.json"),
        ("strict", "basis-strict-controller.py", "strict_controller.py", "strict-controller-inverse.json"),
        ("compare", "basis-compare.py", "compare.py", "comparator-inverse.json")):
        checks[name] = whole(get(HERE / original), get(HERE / current), json.loads(get(HERE / inverse)))
    migration = json.loads(get(HERE / "current3395-inverses.json"))
    need(set(migration["files"]) ==
         {"binding.py", "source_check.py", "native_controller.py", "strict_controller.py", "compare.py"},
         "every complete original3395 controller and source-check transition")
    for name, proof in migration["files"].items():
        checks["complete_current3395_" + name] = whole(
            get(REPO / "tests/training_f32_joint3395_nonleaf16_v1" / name),
            get(HERE / name), proof)
    old = get(HERE / "basis-compare.py").decode()
    new = get(HERE / "compare.py").decode()
    first = '    rs = obj(R / "summary.json")'
    middle = '    plan_raw = get(N / "source/tests/rankn_nonleaf_f32_probe_v1/cases.json")'
    last_old = '    for filename, wanted in bound.items():'
    last_new = '    current_after = current_binding.admit'
    old_reference = old[old.index(first):old.index(middle)]
    new_reference = new[new.index(first):new.index(middle)]
    old_numeric = old[old.index(middle):old.index(last_old)]
    new_numeric = new[new.index(middle):new.index(last_new)]
    need(old_reference == new_reference and old_numeric == new_numeric,
         "every original reference, numerical, graph and Owner assertion byte preserved")
    def fields(source):
        node = next(n for n in ast.parse(source).body if isinstance(n, ast.Assign)
                    and any(isinstance(x, ast.Name) and x.id == "FIELDS" for x in n.targets))
        return ast.literal_eval(node.value)
    expected_fields = ("dtype", "element_size", "shape", "strides", "numel", "storage_bytes",
                       "storage_offset", "version", "requires_grad", "is_leaf", "is_view",
                       "retains_grad", "logical_hex", "storage_hex")
    need(fields(old) == fields(new) == expected_fields, "all original fourteen strict tensor fields")
    path = HERE / "binding.py"
    spec = importlib.util.spec_from_file_location("tanh_fma3395_original16_source_check_binding", path)
    binding = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = binding
    spec.loader.exec_module(binding)
    config = binding.configuration(get)
    binding.frozen_sources(get)
    shared = binding._module(get)
    need(shared.validate_inverse(), "original shared cold reader whole inverses")
    complete_source_lineage = binding.lineage(Path(config["paired"]), get)
    # Only the actual profile and source are read here; the entire current paired
    # reader executes before and after the original native and strict controllers.
    profile_raw = get(Path(config["profile_path"]))
    profile = json.loads(profile_raw)
    need(pin(profile_raw)["sha256"] == config["profile_sha256"] and
         profile["status"] == "PASS_OBSERVED_COMPLETE_PAIR",
         "actual completed current profile, without transferring numerical qualification")
    for filename, wanted in ledger.items():
        need(pin(read(filename)) == wanted, "all complete checked inputs unchanged")
    report = dict(schema="heptatorch.training-f32-tanh-vjp-fma.nonleaf16.source.v1",
        status="PASS_COMPLETE_SOURCE_INVERSES_AND_ORIGINAL_POPULATION_ONLY",
        source_inputs=ledger, all_inputs_unchanged=True, whole_source_inverses=checks,
        original_native_sources=len(original_inputs["native"]),
        original_reference_sources=len(original_inputs["reference"]),
        literal_cases=16, comparison_fields=list(expected_fields), planned_tensor_snapshots=192,
        planned_field_comparisons=2688, reference_block=pin(old_reference.encode()),
        numerical_and_Owner_block=pin(old_numeric.encode()),
        actual_execution_profile=pin(profile_raw), complete_fused_VJP_source_lineage=complete_source_lineage,
        new_native_executed=False,
        new_Torch_executed=False, current_numerical_qualification=False)
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=report["status"], source_inputs=len(ledger),
        cases=16, fields=14, inverses=checks), sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
