#!/usr/bin/env python3
"""Compose exact Adam/AMSGrad and class-index CE into one HIA program."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
PARENT = {"bytes": 11188689, "sha256": "e3727544e7035d1ef4966da56a7b646eb84a2a1edf90f6508436c2ceea2ec6cf"}
TRIPLE = {"bytes": 11156613, "sha256": "b1374c5f5a8f46588e9cbcc7e49e26a5e9f7ac24cb927cf776574b2024758b60"}
AMSGRAD = {"bytes": 11182522, "sha256": "2346dc3e40eb6950d04635d062d047082b1754cf11ff9a6b8619bbf4273486b2"}
CLASS_CE = {"bytes": 11218121, "sha256": "db0637b1c4e8611beb73dc95db65d9a15b706f2981307508b170ed97d1c13b5e"}
AMS_PATH = "tools/current_runtime/owned_amsgrad3410_v1"
ADAM_PATH = "tools/current_runtime/owned_adam_lerp3424_v1"
CE_PATH = "tools/current_runtime/class_index_cross_entropy_v2"

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def read(path):
    path = Path(path)
    first = path.lstat()
    need(stat.S_ISREG(first.st_mode) and first.st_nlink == 1 and not path.is_symlink(),
         "ordinary complete source: " + str(path))
    raw = path.read_bytes()
    last = path.lstat()
    need(len(raw) == first.st_size and all(getattr(first, field) == getattr(last, field)
         for field in ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable complete source: " + str(path))
    return raw

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result

def source_input_paths(repository=REPOSITORY):
    lock = json.loads(read(HERE / "basis-lock.json"))
    need(lock["schema"] == "heptatorch.joint-adam-ce3444.complete-basis.v1", "complete basis lock")
    need(len(lock["files"]) == 18, "all eighteen complete original basis files")
    return [HERE / "compose.py", HERE / "basis-lock.json"] + [
        Path(repository) / name for name in sorted(lock["files"])]

def source_inputs(repository):
    lock = json.loads(read(HERE / "basis-lock.json"))
    inputs = {str(path.resolve()): pin(read(path)) for path in source_input_paths(repository)}
    for name, expected in lock["files"].items():
        relative = Path(name)
        need(not relative.is_absolute() and ".." not in relative.parts, "contained original basis")
        need(inputs[str((Path(repository) / relative).resolve())] == expected, "complete fixed basis: " + name)
    return inputs

class FrozenSource:
    """Immutable recovered bytes accepted by the unchanged source producers."""
    def __init__(self, raw):
        self.raw = raw
    def read_bytes(self):
        return self.raw

def compose(parent, repository=REPOSITORY):
    repository = Path(repository).resolve()
    inputs = source_inputs(repository)
    parent = Path(parent)
    raw = read(parent)
    need(pin(raw) == PARENT, "entire qualified Adam3427 parent")
    inputs[str(parent.resolve())] = PARENT
    A = module(repository / AMS_PATH / "compose.py", "joint3444_original_amsgrad")
    L = module(repository / ADAM_PATH / "compose.py", "joint3444_original_adam_lerp")
    E = module(repository / CE_PATH / "compose.py", "joint3444_original_class_ce")
    E.source_inputs()
    adam_text = raw.decode()
    adam = A.functions(adam_text)
    need(len(adam) == 3427, "complete Adam parent census")
    lerp_helpers = A.functions(read(repository / ADAM_PATH / "helpers.hepta").decode())
    need(len(lerp_helpers) == 3, "three complete original lerp additions")
    for name, body in lerp_helpers.items():
        need(adam.get(name) == body, "unchanged complete lerp helper: " + name)
    before = '  v34:u64 = call(v31,v16,v33) {"function":"lerpf"}'
    after = '  v34:u64 = call(v0,v1,v2,v4,v31,v16,v33) {"function":"owned_adam_lerpf_layout"}'
    restored = dict(adam)
    for name in ("owned_adam_element", "owned_amsgrad_element4"):
        restored[name] = A.once(restored[name], after, before)
    ams_text = A.FUNCTION.sub(lambda m: "" if m[2] in lerp_helpers else restored[m[2]], adam_text)
    ams_raw = ams_text.encode()
    need(pin(ams_raw) == AMSGRAD, "whole Adam-to-AMSGrad source inverse")
    ams = A.functions(ams_text)
    ams_proof = json.loads(read(repository / AMS_PATH / "evidence/source-admission.json"))
    need(ams_proof["source"] == AMSGRAD and ams_proof["parent"] == TRIPLE
         and ams_proof["functions"] == 3424 and ams_proof["whole_parent_byte_inverse"],
         "original full AMSGrad source derivation")
    ams_added = set(ams_proof["added_functions"])
    need(len(ams_added) == 14 and ams_added <= set(ams), "fourteen original AMSGrad additions")
    restored = dict(ams)
    restored["owned_adam_audit_state"] = A.rename(
        ams["owned_amsgrad_audit_state3"], "owned_amsgrad_audit_state3", "owned_adam_audit_state")
    for row in reversed(json.loads(read(repository / AMS_PATH / "patches.json"))):
        restored[row["name"]] = A.once(restored[row["name"]], row["after"], row["before"])
    triple_text = A.FUNCTION.sub(lambda m: "" if m[2] in ams_added else restored[m[2]], ams_text)
    triple_raw = triple_text.encode()
    need(pin(triple_raw) == TRIPLE, "whole recovered qualified triple3410 source")
    triple = A.functions(triple_text)
    need(len(triple) == 3410, "all original triple functions recovered")
    rebuilt_ams, _, new_ams_proof = A.compose(FrozenSource(triple_raw))
    need(rebuilt_ams.encode() == ams_raw and new_ams_proof == ams_proof,
         "entire unchanged AMSGrad producer reproduces recovered intermediate")
    rebuilt_adam, _, adam_proof = L.compose(FrozenSource(ams_raw))
    fixed_adam_proof = json.loads(read(repository / "tests/owned_adam_lerp3424_v1/source-admission.json"))
    need(rebuilt_adam.encode() == raw and adam_proof == fixed_adam_proof,
         "entire unchanged Adam correction reproduces actual parent")
    ce_raw, ce_proof, ce = E.generate(triple_raw)
    need(pin(ce_raw) == CLASS_CE, "entire independently built class-index source")
    original_ce_controls = E.negative_controls(triple_raw, ce_raw, ce)
    need(len(original_ce_controls) == 9 and all(x["status"] == "REJECTED" for x in original_ce_controls),
         "all original CE source corruption controls retained")

    wrappers = set(E.WRAPPED)
    ce_added = set(ce) - set(triple)
    optimizer_added = set(adam) - set(triple)
    optimizer_changed = {name for name in triple if adam[name] != triple[name]}
    need(len(wrappers) == 5 and len(ce_added) == len(optimizer_added) == 17,
         "complete two independent component additions")
    need(not wrappers & optimizer_changed and not ce_added & set(adam)
         and not optimizer_added & set(ce), "disjoint real function changes and additions")
    need(all(adam[name] == triple[name] for name in wrappers),
         "all five CE predecessor bodies byte-identical in actual Adam parent")
    joint_text = adam_text
    for name in E.WRAPPED:
        need(joint_text.count(adam[name]) == 1, "one exact public predecessor")
        joint_text = joint_text.replace(adam[name], ce[name], 1)
    ce_suffix = "".join(ce[name] for name in sorted(ce_added))
    joint_text += ce_suffix
    candidate = joint_text.encode()
    current = A.functions(joint_text)
    need(len(current) == 3444 and set(current) == set(adam) | ce_added, "complete joint3444 census")
    for name in set(adam) - wrappers:
        need(current[name] == adam[name], "every other complete Adam body unchanged: " + name)
    for name in set(ce) - optimizer_changed:
        need(current[name] == ce[name], "every unaffected complete CE body unchanged: " + name)
    inverse_adam = joint_text[:-len(ce_suffix)]
    need(joint_text.endswith(ce_suffix), "complete CE suffix present")
    for name in reversed(E.WRAPPED):
        need(inverse_adam.count(ce[name]) == 1, "one full CE wrapper inverse")
        inverse_adam = inverse_adam.replace(ce[name], adam[name], 1)
    need(inverse_adam.encode() == raw, "whole candidate-to-Adam parent byte inverse")
    inverse_ce = A.FUNCTION.sub(
        lambda m: "" if m[2] in optimizer_added else (triple[m[2]] if m[2] in optimizer_changed else m[1]),
        joint_text)
    need(inverse_ce.encode() == ce_raw, "whole candidate-to-CE parent byte inverse")

    B = E.load(repository / CE_PATH / "basis-dense-builder.py", "joint3444_original_dense_parser")
    C = E.load(repository / CE_PATH / "basis-call-checker.py", "joint3444_original_call_checker")
    S = E.load(repository / CE_PATH / "basis-source-checker.py", "joint3444_original_ssa_checker")
    V = E.load(repository / CE_PATH / "basis-ssa-slot-checker.py", "joint3444_original_slot_checker")
    dense = B.parse_source(candidate)
    need(dense["functions"] == 3444 and not dense["imports"] and not dense["exports"]
         and {name: body.decode() for name, body in dense["definitions"].items()} == current,
         "original dense parser consumes every joint source byte")
    highest = 0
    for name, body in current.items():
        S.check_function(name, body.encode())
        highest = max(highest, V.highest_slot(body.encode()))
    need(highest <= 2047, "unchanged original SSA ceiling")
    calls = C.check_calls(adam, current)
    A.verify_hia(current, wrappers | ce_added | optimizer_changed | optimizer_added)

    controls = []
    at = candidate.index(current["classnll3410_admit"].encode())
    try:
        B.parse_source(candidate[:at] + b"\n" + candidate[at:])
    except ValueError as error:
        need("unparsed HIA top-level bytes" in str(error), "actual original dense-envelope rejection")
        controls.append({"name": "extra_top_level_separator", "status": "REJECTED", "error": str(error)})
    else:
        raise ValueError("joint dense parser accepted an extra separator")
    for missing in ("owned_adam_lerpf_layout", "classnll3410_backward"):
        damaged = dict(current)
        del damaged[missing]
        try:
            C.check_calls(adam, damaged)
        except (ValueError, KeyError, AssertionError) as error:
            controls.append({"name": "missing_" + missing, "status": "REJECTED", "error": str(error)})
        else:
            raise ValueError("original call checker accepted missing joint function " + missing)
    need(len(controls) == 3, "all joint integration corruption controls")
    for path, expected in inputs.items():
        need(pin(read(path)) == expected, "complete source input unchanged: " + path)
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "no Torch execution in source composition")
    report = {
        "schema": "heptatorch.joint-adam-ce3444.source.v1",
        "status": "PASS_COMPLETE_JOINT_ADAM_CE_SOURCE_ONLY",
        "source": pin(candidate), "functions": 3444, "parent": PARENT,
        "recovered_triple_parent": TRIPLE, "recovered_amsgrad_parent": AMSGRAD,
        "independently_reproduced_class_index_source": CLASS_CE,
        "original_amsgrad_and_adam_producers_reexecuted": True,
        "whole_candidate_to_adam_source_inverse": True,
        "whole_candidate_to_class_index_source_inverse": True,
        "all_five_public_predecessors_identical_in_both_parents": True,
        "changed_adam_parent_functions": sorted(wrappers),
        "preserved_adam_parent_functions": len(adam) - len(wrappers),
        "added_to_adam_parent": {name: pin(current[name]) for name in sorted(ce_added)},
        "optimizer_changes_against_triple": sorted(optimizer_changed),
        "optimizer_additions_against_triple": sorted(optimizer_added),
        "all3444_original_SSA_checks": True, "highest_SSA_slot": highest, "original_SSA_ceiling": 2047,
        "complete_call_ABI_and_DAG": calls,
        "dense_envelope": {key: dense[key] for key in ("functions", "blocks", "instructions")},
        "original_class_index_source_proof": ce_proof,
        "original_class_index_corruption_controls": original_ce_controls,
        "joint_integration_corruption_controls": controls,
        "input_files": inputs, "all_inputs_unchanged": True,
        "native_compilation_executed": False, "native_application_executed": False,
        "fixed_torch_executed": False, "numerical_qualification_transferred": False,
        "full_pytorch_rewrite_complete": False,
    }
    delta = "hia-asm.v1 hepta.hia.program.v8 joint_adam_ce3444_overlay\n" + "".join(
        current[name] for name in current if name in wrappers | ce_added)
    return joint_text, delta, report

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "invoke Python -I -S -B")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=REPOSITORY)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    actual, delta, report = compose(args.parent, args.repository)
    args.output.mkdir(parents=True, exist_ok=False)
    for name, raw in (
        ("aggregate.hepta", actual.encode()),
        ("overlay.hepta", delta.encode()),
        ("source-admission.json", (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()),
    ):
        path = args.output / name
        with path.open("xb") as stream:
            stream.write(raw)
        need(read(path) == raw, "complete output readback")
    print(json.dumps({key: report[key] for key in ("status", "source", "functions", "highest_SSA_slot")}), flush=True)

if __name__ == "__main__":
    main()
