#!/usr/bin/env python3
"""Seal mixed qualification sources and fixed candidate identities; never grant native PASS."""
import ast
import hashlib
import json
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
REQUIRED = ("cases.py", "gate.py", "qualify.py", "read_record.py",
            "probe_reference.py", "seal.py", "oracle-contract.json", "candidate-derivation.json")

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def constant(tree, name):
    rows = [node.value for node in tree.body if isinstance(node, ast.Assign)
            and any(isinstance(target, ast.Name) and target.id == name for target in node.targets)]
    if len(rows) != 1:
        raise ValueError("one exact declared producer constant: " + name)
    return ast.literal_eval(rows[0])

def main():
    if not (sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
            and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and not sys.flags.optimize and "torch" not in sys.modules):
        raise ValueError("isolated unoptimized source-only CPython3.12 sealer")
    target = HERE / "source-contract.json"
    if target.exists():
        raise ValueError("existing source contract must be preserved before an explicit new revision")
    files = {name: (HERE/name).read_bytes() for name in REQUIRED}
    for name, raw in files.items():
        if name.endswith(".py"):
            ast.parse(raw, filename=str(HERE/name))
    if {p.name for p in HERE.glob("*.py")} != {name for name in REQUIRED if name.endswith(".py")}:
        raise ValueError("all and only the declared root Python input modules")
    tree = ast.parse(files["qualify.py"])
    source = constant(tree, "SOURCE")
    count = constant(tree, "FUNCTIONS")
    project_hash = constant(tree, "CANDIDATE_PROJECT")
    contract_hash = constant(tree, "CANDIDATE_CONTRACT")
    case_hash = constant(tree, "CASES")
    oracle_hash = constant(tree, "ORACLE_CONTRACT")
    if sha(files["cases.py"]) != case_hash or sha(files["oracle-contract.json"]) != oracle_hash:
        raise ValueError("unchanged premeasurement case source and comparison contract")
    candidate = HERE.parent / "integrated_activation1052_ownership"
    if sha((candidate/"project.py").read_bytes()) != project_hash:
        raise ValueError("fixed source inverse implementation")
    raw_parent = (candidate/"source-contract.json").read_bytes()
    if sha(raw_parent) != contract_hash:
        raise ValueError("fixed actual candidate source contract")
    parent = json.loads(raw_parent)
    if parent["source_sha256"] != source or parent["functions"] != count or count != 1052:
        raise ValueError("exact1052 whole-source candidate identity")
    module = runpy.run_path(str(HERE/"cases.py"), run_name="mixed1052_case_seal")
    oracle = json.loads(files["oracle-contract.json"])
    generated = module["contract"]()
    if generated != {key:value for key,value in oracle.items() if key != "cases_sha256"}:
        raise ValueError("unchanged full premeasurement oracle contract")
    result = dict(schema="heptatorch.integrated-activation1052-mixed.source-contract.v1",
        candidate_source_sha256=source, candidate_functions=count,
        candidate_project_sha256=project_hash, candidate_contract_sha256=contract_hash,
        inputs={name:sha(raw) for name,raw in files.items()},
        cases=1092, families=oracle["families"], generated_cases_sha256=oracle["generated_cases_sha256"],
        frozen_comparison_source_sha256=constant(tree,"COMPARATOR"),
        frozen_physical_replay_source_sha256="fc6aee39bbeefcfb0ae427f6b49b28bfa3e7ebdd68c62acb2dfb2732fb664dea",
        native_execution_performed=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    raw = (json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with target.open("xb") as stream:
        stream.write(raw)
    print(json.dumps(dict(status="SEALED_MIXED_SOURCE_ONLY",cases=1092,
        source_contract_sha256=sha(raw),candidate_source_sha256=source,
        qualifier_sha256=result["inputs"]["qualify.py"]),sort_keys=True))

if __name__ == "__main__":
    main()
