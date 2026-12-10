#!/usr/bin/env python3
"""Seal this exact native source version before any numerical measurement."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output-source", type=Path, required=True)
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize):
        raise ValueError("isolated stdlib-only seal")
    spec = importlib.util.spec_from_file_location("tanhshrink_source_sealer", HERE / "project.py")
    project = importlib.util.module_from_spec(spec)
    exec(compile((HERE / "project.py").read_bytes(), str(HERE / "project.py"), "exec",
                 dont_inherit=True, optimize=0), project.__dict__)
    parent = project.read(args.parent_source.resolve(strict=True), project.PARENT)
    kernels = {name:project.read(HERE / name) for name in project.KERNELS}
    candidate = project.construct(parent, b"".join(kernels[name] for name in project.KERNELS))
    local = {}
    for path in sorted(HERE.rglob("*")):
        if path.is_file():
            name = path.relative_to(HERE).as_posix()
            if path.name.startswith(".hepta-lock-"):
                project.need(path.stat().st_size == 0, "empty transport lock is not a source input")
                continue
            if name in project.KERNELS or name in ("source-contract.json", "README.md", "RESULTS.md") or name.startswith("evidence/"):
                continue
            if "__pycache__" in path.parts or name.endswith(".pyc"):
                raise ValueError("bytecode is not a source input")
            local[name] = project.sha(project.read(path))
    oracle = json.loads(project.read(HERE / "oracle-contract.json"))
    project.need(oracle["native_numerical_execution_performed"] is False
                 and oracle["comparison"]["finite_relative_tolerance"] == 2e-6
                 and oracle["comparison"]["finite_absolute_tolerance"] == 2e-7
                 and oracle["oracle_build_commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
                 "original premeasurement oracle contract")
    contract = dict(schema="heptatorch.tanhshrink-f32.source-contract.v1",
        parent_source_sha256=project.PARENT, parent_functions=1027,
        parent_project_sha256=project.BASE_PROJECT, parent_contract_sha256=project.BASE_CONTRACT,
        candidate_source_sha256=project.sha(candidate), candidate_functions=project.FUNCTIONS,
        operation={"command":3, "wire":project.WIRE, "graph":project.GRAPH},
        target_upstream_commit=oracle["target_upstream_commit"], oracle_build_commit=oracle["oracle_build_commit"],
        kernel_files={name:project.sha(raw) for name, raw in kernels.items()}, local_inputs=local,
        changed_functions=sorted(project.CHANGED), added_functions=sorted(project.ADDED),
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    with (HERE / "source-contract.json").open("x") as stream:
        json.dump(contract, stream, sort_keys=True, indent=2)
        stream.write("\n")
    args.output_source.parent.mkdir(parents=True, exist_ok=True)
    with args.output_source.open("xb") as stream:
        stream.write(candidate)
    project.need(project.apply_extension(parent) == candidate and project.recover_parent(candidate) == parent,
                 "complete sealed source and inverse")
    print(json.dumps(dict(status="SEALED_SOURCE_ONLY", source_sha256=project.sha(candidate),
        source_contract_sha256=project.sha(project.read(HERE / "source-contract.json")),
        functions=project.FUNCTIONS)), flush=True)


if __name__ == "__main__":
    main()
