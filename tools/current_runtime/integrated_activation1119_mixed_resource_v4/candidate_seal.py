#!/usr/bin/env python3
"""Seal additional mixed resource fixtures before measuring the explicit native candidate."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
INPUTS = ("resource_gate.py", "qualify.py", "read_record.py", "seal.py", "source-derivation.json",
          "budget_controls.py", "budget-controls.json")

INPUTS=INPUTS+("candidate_seal.py","candidate_identity.py","candidate-seal-derivation.json",
 "candidate-seal-controls.json","cold-identity-binding.json")

def need(value, message):
    if not value:
        raise AssertionError(message)
def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def read(path, expected=None):
    need(path.is_file() and not path.is_symlink() and path.stat().st_nlink == 1, "regular single-link source")
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    signature = lambda value: (value.st_dev, value.st_ino, value.st_size, value.st_mtime_ns, value.st_ctime_ns, value.st_mode)
    need(signature(before) == signature(after) and len(raw) == before.st_size, "complete stable source")
    need(expected is None or sha(raw) == expected, "complete independently pinned source")
    return raw
def load(path, name, expected):
    raw = read(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def main():
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and "torch" not in sys.modules, "source-only isolated CPython3.12")
    derivation = json.loads(read(HERE / "source-derivation.json"))
    parent = HERE.with_name("integrated_activation1083_mixed_resource_v3")
    parent_own = json.loads(read(parent / "source-contract.json",
        "c08ab5f6c90078aa0689d45a444e43b6c720603b06b71f6b575b21c150181294"))
    need(derivation["schema"] == "heptatorch.complete-owner-resource-window-derivation.v4"
         and set(derivation["members"]) == {"resource_gate.py", "qualify.py", "read_record.py", "seal.py"}
         and set(derivation["additional_inputs"]) == {"budget_controls.py", "budget-controls.json"},
         "complete independent pressure-window source layer")
    for name, digest in parent_own["inputs"].items():
        read(parent / name, digest)
    for name, row in derivation["members"].items():
        current = read(HERE / name, row["derived_sha256"]).decode()
        for change in reversed(row["changes"]):
            need(current.count(change["after"]) == change["count"], "unique entire v4 source inverse")
            current = current.replace(change["after"], change["before"])
        need(current.encode() == row["original_utf8"].encode()
             == read(parent / name, row["original_sha256"]),
             "whole independent v4 source restores the frozen failed v3 bytes")
    for name, digest in derivation["additional_inputs"].items():
        read(HERE / name, digest)
    v3_proof = json.loads(read(parent / "source-derivation.json",
        "82cc4a29aea26239df0d161c2b61dcc51a3b010a6450c5af1a44de54c52ee068"))
    original = HERE.with_name("integrated_activation1083_mixed_resource")
    for name, row in v3_proof["members"].items():
        current = read(parent / name, row["derived_sha256"]).decode()
        for change in reversed(row["changes"]):
            need(current.count(change["after"]) == change["count"], "unique whole original v3 source inverse")
            current = current.replace(change["after"], change["before"])
        restored = current.encode()
        need(restored == row["original_utf8"].encode()
             and restored == read(original / name, row["original_sha256"]),
             "complete v3 parent restores its original published resource source")
    parent_proof = json.loads(read(original / "source-derivation.json",
        "69897a67e98da46a2c774d10408d54d8fac3e9242c6b02c7455f754482615d24"))
    ancestor = HERE.with_name("integrated_activation1052_mixed_resource")
    for name, row in parent_proof["members"].items():
        current = read(original / name, row["derived_sha256"]).decode()
        for change in reversed(row["changes"]):
            need(current.count(change["after"]) == change["count"], "whole parent resource inverse site")
            current = current.replace(change["after"], change["before"])
        need(current.encode() == row["original_utf8"].encode()
             == read(ancestor / name, row["original_sha256"]),
             "every complete resource source recovered to the original published ancestor")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mixed-directory", required=True, type=Path)
    parser.add_argument("--expected-mixed-contract-sha256", required=True)
    parser.add_argument("--expected-native-sha256", required=True)
    args = parser.parse_args()
    mixed = args.mixed_directory.resolve(strict=True)
    need(mixed.parent == HERE.parent
         and re.fullmatch("integrated_activation1052_mixed_ownership[A-Za-z_0-9]*", mixed.name),
         "explicit independent mixed identity derivative")
    own = json.loads(read(mixed / "source-contract.json", args.expected_mixed_contract_sha256))
    for name, digest in own["inputs"].items():
        read(mixed / name, digest)
    module = load(HERE / "resource_gate.py", "resource_source_only_fixtures", sha(read(HERE / "resource_gate.py")))
    module.__file_source__ = read(HERE / "resource_gate.py").decode()
    controls = load(HERE / "budget_controls.py", "resource_v4_actual_budget_guards",
                    derivation["additional_inputs"]["budget_controls.py"])
    actual_controls = controls.run(module, read(parent / "resource_gate.py").decode(),
                                   read(HERE / "read_record.py").decode())
    need(json.loads(module.data(actual_controls)) == json.loads(read(HERE / "budget-controls.json",
         derivation["additional_inputs"]["budget-controls.json"])),
         "whole actual budget and recorded OS source-control results reexecuted unchanged")
    cases_module = load(mixed / "cases.py", "resource_original_case_definitions", module.FROZEN_CASES)
    need(own["inputs"]["gate.py"] == module.FROZEN_GATE, "original whole mixed gate unchanged")
    proof = json.loads(read(mixed / "candidate-derivation.json", own["inputs"]["candidate-derivation.json"]))
    identity = proof["candidate"]
    binder = load(HERE / "candidate_identity.py", "resource1119_actual_cold_identity", sha(read(HERE / "candidate_identity.py")))
    binder.verify_seal(__file__)
    identity, binding = binder.bind_candidate(identity, args.expected_native_sha256)
    need(identity["source_sha256"] == own["candidate_source_sha256"]
         and identity["functions"] == own["candidate_functions"]
         and identity["project_sha256"] == own["candidate_project_sha256"]
         and identity["contract_sha256"] == own["candidate_contract_sha256"],
         "complete declared candidate identity agrees with the explicit mixed inverse proof")
    candidate = Path(identity["candidate_directory"]).resolve(strict=True)
    need(candidate.parent == HERE.parent, "one exact canonical candidate source directory")
    read(candidate / "project.py", identity["project_sha256"])
    read(candidate / "source-contract.json", identity["contract_sha256"])
    rows = module.cases(cases_module)
    with (HERE / "cold-identity-binding.json").open("xb") as stream:
        stream.write(module.data(binding))
    contract = dict(schema="heptatorch.integrated-mixed-resource.source.v1",
        source_sha256=identity["source_sha256"], native_sha256=identity["native_sha256"],
        functions=identity["functions"], cases=2,
        inputs={name: sha(read(HERE / name)) for name in INPUTS},
        mixed_directory=str(mixed.relative_to(ROOT)),
        candidate_directory=str(candidate.relative_to(ROOT)),
        mixed_contract_sha256=args.expected_mixed_contract_sha256,
        mixed_qualifier_sha256=own["inputs"]["qualify.py"],
        generated_resource_cases_sha256=sha(module.data(rows)),
        original_graph_cases=list(module.SOURCE_CASES), original_graph_names=list(module.GRAPH_NAMES),
        shape=[256, 1, 256], input_strides=[1, 100000, 256], seed_strides=[1, 100000, 256],
        successful_backward_rounds=4, required_real_allocation_refusals=6,
        pressure_min_successful_allocations=1, pressure_max_allocations=128,
        pressure_window=module.budget_specification(), pressure_native_and_reference_predicates_unchanged=True,
        complete_original_gate_sha256=module.FROZEN_GATE,
        complete_original_cases_sha256=module.FROZEN_CASES,
        numeric_comparison_unchanged=True, all_original_alias_and_lifetime_predicates_unchanged=True,
        additional_to_original1092=True, native_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    raw = module.data(contract)
    with (HERE / "source-contract.json").open("xb") as stream:
        stream.write(raw)
    print(json.dumps(dict(status="SEALED_ADDITIONAL_RESOURCE_SOURCES_ONLY",
        source_contract_sha256=sha(raw), candidate_source_sha256=identity["source_sha256"],
        candidate_native_sha256=identity["native_sha256"], functions=identity["functions"],
        inputs=contract["inputs"], generated_resource_cases_sha256=contract["generated_resource_cases_sha256"],
        native_executed=False, Torch_executed=False, numerical_qualification_transferred=False), sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
