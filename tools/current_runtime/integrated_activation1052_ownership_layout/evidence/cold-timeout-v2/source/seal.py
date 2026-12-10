#!/usr/bin/env python3
"""Seal the explicit ownership/layout candidate without transferring any runtime result."""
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
    if not (sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize
            and sys.version_info[:2] == (3, 12)):
        raise ValueError("isolated unoptimized CPython3.12 ownership layout seal")
    spec = importlib.util.spec_from_file_location("ownership_layout_source_seal", HERE / "project.py")
    p = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = p
    exec(compile((HERE / "project.py").read_bytes(), str(HERE / "project.py"), "exec",
                 dont_inherit=True, optimize=0), p.__dict__)
    parent = p.read(args.parent_source.resolve(strict=True), p.PARENT)
    candidate = p.construct(parent)
    p.need(p.recover_parent(candidate) == parent, "complete frozen1052 inverse")
    record = dict(schema="heptatorch.integrated-activation1052-ownership-layout.source-contract.v1",
        parent_source_sha256=p.PARENT, parent_functions=1052, source_sha256=p.sha(candidate),
        functions=p.function_count(), changed_functions=sorted(p.CHANGED), added_functions=list(p.ADDED),
        parent_project_sha256=p.PARENT_PROJECT, parent_contract_sha256=p.PARENT_CONTRACT,
        local_inputs={name:p.sha(p.read(HERE/name)) for name in p.LOCAL},
        native_execution_performed=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    with (HERE / "source-contract.json").open("x") as stream:
        json.dump(record, stream, sort_keys=True, indent=2)
        stream.write("\n")
    watched = {}
    def bind(path, digest=None):
        raw = p.read(path, digest)
        p.need(path not in watched or watched[path] == raw, "one complete source identity")
        watched[path] = raw
        return raw
    original, proof = p.verify_source(candidate, bind)
    p.need(proof["whole_actual_to_original800_source_chain_verified"]
           and all(p.read(path) == raw for path, raw in watched.items()), "complete frozen ancestry")
    args.output_source.parent.mkdir(parents=True, exist_ok=True)
    with args.output_source.open("xb") as stream:
        stream.write(candidate)
    print(json.dumps(dict(status="SEALED_SOURCE_ONLY", source_sha256=p.sha(candidate),
        functions=p.function_count(), source_contract_sha256=p.sha(p.read(HERE/"source-contract.json")),
        original800_sha256=p.sha(original), numerical_qualification_transferred=False)), flush=True)


if __name__ == "__main__":
    main()
