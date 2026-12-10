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
INPUTS = ("resource_gate.py", "qualify.py", "read_record.py", "seal.py", "source-derivation.json")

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
    original = HERE.with_name("integrated_activation1083_mixed_resource")
    for name, row in derivation["members"].items():
        current = read(HERE / name, row["derived_sha256"]).decode()
        for change in reversed(row["changes"]):
            need(current.count(change["after"]) == change["count"], "unique complete resource source inverse")
            current = current.replace(change["after"], change["before"])
        restored = current.encode()
        need(restored == row["original_utf8"].encode()
             and restored == read(original / name, row["original_sha256"]),
             "complete published original resource source bytes restored")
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
    args = parser.parse_args()
    mixed = args.mixed_directory.resolve(strict=True)
    need(mixed.parent == HERE.parent
         and re.fullmatch("integrated_activation1052_mixed_ownership[A-Za-z_0-9]*", mixed.name),
         "explicit independent mixed identity derivative")
    own = json.loads(read(mixed / "source-contract.json", args.expected_mixed_contract_sha256))
    for name, digest in own["inputs"].items():
        read(mixed / name, digest)
    module = load(HERE / "resource_gate.py", "resource_source_only_fixtures", sha(read(HERE / "resource_gate.py")))
    cases_module = load(mixed / "cases.py", "resource_original_case_definitions", module.FROZEN_CASES)
    need(own["inputs"]["gate.py"] == module.FROZEN_GATE, "original whole mixed gate unchanged")
    proof = json.loads(read(mixed / "candidate-derivation.json", own["inputs"]["candidate-derivation.json"]))
    identity = proof["candidate"]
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
        pressure_min_successful_allocations=1, pressure_max_allocations=128, pressure_vm_headroom_bytes=65536,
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
