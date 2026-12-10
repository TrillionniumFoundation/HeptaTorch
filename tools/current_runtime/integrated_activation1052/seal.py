#!/usr/bin/env python3
"""Freeze the exact combined source and every independent component ancestry."""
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
        raise ValueError("isolated unoptimized CPython3.12 source seal")
    spec = importlib.util.spec_from_file_location("integrated1052_source_seal", HERE / "project.py")
    p = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = p
    exec(compile((HERE / "project.py").read_bytes(), str(HERE / "project.py"), "exec",
                 dont_inherit=True, optimize=0), p.__dict__)
    parent = p.read(args.parent_source.resolve(strict=True), p.PARENT)
    candidate = p.construct(parent)
    p.need(p.recover_parent(candidate) == parent, "independent complete actual1027 byte inverse")
    actual = p.bodies(candidate)
    oracle = json.loads(p.read(HERE / "oracle-contract.json"))
    p.need(oracle["schema"] == "heptatorch.integrated-activation1052.premeasurement-oracle-contract.v1"
           and oracle["native_numerical_execution_performed"] is False
           and oracle["component_qualification_must_be_reexecuted_on_combined_ELF"] is True
           and oracle["comparison"]["finite_relative_tolerance"] == 2e-6
           and oracle["comparison"]["finite_absolute_tolerance"] == 2e-7,
           "premeasurement numerical predicates and no transferred qualification")
    record = dict(schema="heptatorch.integrated-activation1052.source-contract.v1",
        parent_source_sha256=p.PARENT, parent_functions=len(p.bodies(parent)),
        source_sha256=p.sha(candidate), functions=len(actual), components=p.BINDINGS,
        changed_functions=sorted(p.CHANGED), added_functions=list(p.added_functions()),
        local_inputs={name: p.sha(p.read(HERE / name)) for name in p.LOCAL},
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
           and all(p.read(path) == raw for path, raw in watched.items()), "all whole component export chains")
    args.output_source.parent.mkdir(parents=True, exist_ok=True)
    with args.output_source.open("xb") as stream:
        stream.write(candidate)
    print(json.dumps(dict(status="SEALED_SOURCE_ONLY", source_sha256=p.sha(candidate), functions=len(actual),
        source_contract_sha256=p.sha(p.read(HERE / "source-contract.json")),
        original800_sha256=p.sha(original), component_native_qualification_transferred=False)), flush=True)


if __name__ == "__main__":
    main()
