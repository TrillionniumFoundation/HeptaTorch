"""Stage immutable source-lineage inputs and derive only the create admission guard."""
import ast
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path("/dev/shm/heptatorch-owner-transition3399-r154-v1")
PARENT = Path("/dev/shm/heptatorch-owner-transition3398-r153-v1")
CURRENT = Path("/dev/shm/heptatorch-ng6-f64div-r154-v1")


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def put(name, raw):
    path = ROOT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        assert path.read_bytes() == raw
    else:
        path.write_bytes(raw)
    assert path.read_bytes() == raw
    return pin(raw)


def function(raw, name):
    node = next(n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef) and n.name == name)
    return b"".join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


def main():
    ROOT.mkdir()
    selected = {
        "original-transition.py": PARENT / "inputs/transition.py",
        "parent-transition.py": PARENT / "transition3398.py",
        "parent-helper-inverse.json": PARENT / "whole-helper-inverse.json",
        "parent-a38-transition.py": PARENT / "inputs/transition-a38-prepare.py",
        "parent-a38-helper-inverse.json": PARENT / "inputs/a38-transition-a38-prepare-inverse.json",
        "parent-contract.json": PARENT / "actual/source-transition.json",
        "parent-complete-canonical800-inverse.json": PARENT / "actual/complete-canonical800-inverse.json",
        "parent-actual-report.json": PARENT / "actual/report.json",
        "new-source-admission.json": CURRENT / "out-v1/source-admission.json",
        "whole-function-inverses.json": CURRENT / "out-v1/whole-function-inverses.json",
        "original-function-provenance.json": CURRENT / "out-v1/function-provenance.json",
        "fixed215-FunctionsManual.cpp": CURRENT / "source/contracts/pytorch-fixed215-FunctionsManual.cpp",
        "fixed215-derivatives.yaml": CURRENT / "source/contracts/pytorch-fixed215-derivatives.yaml",
        "local-paired-report.json": CURRENT / "paired-local-v1/report.json",
        "local-first-build.json": CURRENT / "paired-local-v1/native-first/build.json",
        "local-second-build.json": CURRENT / "paired-local-v1/native-second/build.json",
        "local-first-products.json": CURRENT / "paired-local-v1/native-first-products.json",
        "local-second-products.json": CURRENT / "paired-local-v1/native-second-products.json",
        "local-partition.json": CURRENT / "paired-local-v1/partition/partition.json",
        "local-manifest.json": CURRENT / "paired-local-v1/partition/manifest.json",
    }
    for name in ("basis-source-checker.py", "basis-call-checker.py",
                 "basis-dense-parser.py", "basis-ssa-slot-checker.py"):
        selected["gates/" + name] = CURRENT / "source/gates" / name
    origins = {}
    for name, path in selected.items():
        raw = path.read_bytes()
        origins[name] = dict(path=str(path), pin=put("inputs/" + name, raw))
    archives = json.loads((PARENT / "inputs/source-archives.json").read_bytes())
    archives = {k: archives[k] for k in ("actual3398.hepta", "canonical800.hepta")}
    for specification in archives.values():
        for row in specification["parts"]:
            path = PARENT / "inputs" / row["path"]
            raw = path.read_bytes()
            put("inputs/" + row["path"], raw)
    admission = json.loads((ROOT / "inputs/new-source-admission.json").read_bytes())
    archive = (CURRENT / "out-v1/aggregate.hepta.gz.b64").read_bytes()
    archives["actual3399.hepta"] = dict(admission["source_archive"],
        parts=[dict(path="archives/actual3399.hepta.b64", offset=0, end=len(archive), pin=pin(archive))])
    put("inputs/archives/actual3399.hepta.b64", archive)
    put("inputs/source-archives.json", encode(archives))
    previous = (ROOT / "inputs/parent-transition.py").read_bytes()
    start = previous.index(b'    need(component_admission["schema"]')
    end = previous.index(b"    changed = {name for name in old", start)
    before = previous[start:end].decode()
    admission_canonical = hashlib.sha256(json.dumps(admission, sort_keys=True,
        separators=(",", ":"), allow_nan=False).encode()).hexdigest()
    after = '''    need(component_admission["schema"] == "heptatorch.f64-two-leaf-division.source-admission.r154.v1"
         and component_admission["status"] == "PASS_FULL3399_SOURCE_AND_COMPLETE_8773_PARENT_INVERSE"
         and component_admission["source"] == {"bytes": len(candidate), "sha256": sha(candidate)}
         and component_admission["functions"] == len(new) == 3399
         and component_admission["parent"] == {"bytes": 11133315, "sha256": "8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d"}
         and component_admission["parent_functions"] == 3398
         and component_admission["unchanged_parent_functions"] == 3394
         and component_admission["whole_parent_inverse_exact"] is True
         and component_admission["all_original_SSA_function_checks"] == len(new)
         and component_admission["strict_original_parser"]["functions"] == len(new)
         and component_admission["original_call_ABI_and_DAG"] == CALL_ABI
         and component_admission["whole_function_inverses"] == WHOLE_INVERSE
         and component_admission["all_inputs_unchanged"] is True
         and component_admission["audit"] == {"process_attempts": 0, "network_attempts": 0}
         and sha(json.dumps(component_admission, sort_keys=True, separators=(",", ":"),
                            allow_nan=False).encode()) == CANONICAL_ADMISSION_HASH,
         "the whole actual3399 original-SSA/dense-parser/call-ABI/DAG and 8773-parent admission is required")
'''
    after = after.replace("CALL_ABI", repr(admission["original_call_ABI_and_DAG"]))
    after = after.replace("WHOLE_INVERSE", repr(admission["whole_function_inverses"]))
    after = after.replace("CANONICAL_ADMISSION_HASH", repr(admission_canonical))
    assert previous.decode().count(before) == 1
    effective = previous.replace(before.encode(), after.encode(), 1)
    original = (ROOT / "inputs/original-transition.py").read_bytes()
    assert function(original, "restore") == function(previous, "restore") == function(effective, "restore")
    ast.parse(effective)
    put("transition3399.py", effective)
    put("whole-helper-inverse.json", encode(dict(
        schema="heptatorch.canonical3399.create-admission-whole-inverse.r154.v1",
        original=pin(previous), effective=pin(effective),
        original_text=previous.decode(), effective_text=effective.decode(),
        edits=[dict(before=before, after=after, count=1)],
        whole_restore_unchanged=pin(function(original, "restore")),
        no_original_restore_predicate_removed=True,
        actual_component_admission=pin((ROOT / "inputs/new-source-admission.json").read_bytes()),
        exact_admission_canonical_sha256=admission_canonical)))
    put("preparation.json", encode(dict(status="PREPARED_SOURCE_ONLY_INPUTS",
        origins=origins, source_archives=archives,
        new_helper=pin(effective), original_restore=pin(function(original, "restore")),
        cold_product_root=str(CURRENT / "paired-local-v1"),
        numerical_qualification_transferred=False,
        original_native_or_torch_or_replay_executed=False)))
    print(json.dumps(dict(status="PREPARED_SOURCE_ONLY_INPUTS", root=str(ROOT),
        helper=pin(effective), restore=pin(function(original, "restore")),
        immutable_input_files=len(list((ROOT / "inputs").rglob("*"))))))


if __name__ == "__main__":
    main()
