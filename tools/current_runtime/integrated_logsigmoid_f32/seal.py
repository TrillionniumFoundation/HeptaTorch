#!/usr/bin/env python3
"""Seal the complete composition and verify both component source inverses."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("integrated_logsigmoid_seal", HERE / "project.py")
    p = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = p
    exec(compile((HERE / "project.py").read_bytes(), str(HERE / "project.py"), "exec",
                 dont_inherit=True, optimize=0), p.__dict__)
    p.need(sys.flags.isolated and not sys.flags.optimize, "isolated enabled source sealing")
    parent = p.read(args.parent_source.resolve(strict=True), p.PARENT)
    candidate = p.construct(parent)
    record = dict(schema="heptatorch.integrated-logsigmoid-f32.source-contract.v1",
        parent_source_sha256=p.PARENT, parent_functions=1027, source_sha256=p.sha(candidate),
        functions=p.FUNCTIONS, components=p.BINDINGS, changed_functions=sorted(p.CHANGED),
        added_functions=list(p.ADDED), local_inputs={name:p.sha(p.read(HERE/name)) for name in p.LOCAL},
        native_execution_performed=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    with (HERE / "source-contract.json").open("x") as stream:
        json.dump(record, stream, sort_keys=True, indent=2)
        stream.write("\n")
    watched = {}

    def bind(path, digest=None):
        raw = p.read(path, digest)
        p.need(path not in watched or watched[path] == raw, "one source input identity")
        watched[path] = raw
        return raw

    canonical, proof = p.verify_source(candidate, bind)
    p.need(proof["whole_actual_to_original800_source_chain_verified"]
           and all(p.read(path) == raw for path, raw in watched.items()), "complete unchanged source ancestry")
    print(json.dumps(dict(status="SEALED_SOURCE_ONLY", source_sha256=p.sha(candidate),
        functions=p.FUNCTIONS, original800_sha256=p.sha(canonical),
        source_contract_sha256=p.sha(p.read(HERE/"source-contract.json")))), flush=True)


if __name__ == "__main__":
    main()
