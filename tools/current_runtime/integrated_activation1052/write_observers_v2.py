#!/usr/bin/env python3
"""Publish the unchanged nine workers without a duplicate report keyword."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DERIVATION = "95da753147fd5a6c3eb764444803d6ae26fb132e7c068aa28c320fb08b301a3e"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-contract-sha256", required=True)
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and not sys.flags.optimize and sys.version_info[:2] == (3, 12)):
        raise ValueError("isolated unchanged CPython3.12 source derivation")
    path = HERE / "derive_components.py"
    raw = path.read_bytes()
    if sha(raw) != DERIVATION:
        raise ValueError("complete frozen nine-worker derivation implementation")
    spec = importlib.util.spec_from_file_location("combined_complete_original_derivation", path)
    d = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = d
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), d.__dict__)
    generated, locked, components = d.generate_all(args.expected_contract_sha256)
    d.need(len(generated) == 9, "all nine complete original observer roles")
    rows, previous = [], []
    for (component, role), (worker, proof) in generated.items():
        d.need(proof.get("component") == component,
               "the complete original derivation proof already binds this component")
        destination = d.generated_path(component, role, components[component])
        if destination.exists():
            d.need(d.read(destination) == worker, "the previous partial worker is byte-identical")
            previous.append(dict(path=destination.relative_to(ROOT).as_posix(), sha256=sha(worker)))
        else:
            destination.parent.mkdir(parents=True, exist_ok=True)
            with destination.open("xb") as stream:
                stream.write(worker)
        d.need(d.verify_generated(destination, component, role, args.expected_contract_sha256) == proof,
               "the unchanged production reader admits every complete generated worker")
        record = dict(proof)
        record.update(component=component, role=role, path=destination.relative_to(ROOT).as_posix())
        rows.append(record)
    d.need(d.read(path, DERIVATION) == raw, "the complete original generator is physically unchanged")
    result = dict(schema="heptatorch.integrated-activation1052.observer-derivations.v1",
        status="PASS_COMPLETE_SOURCE_DERIVATIONS_ONLY", qualification_contract_sha256=args.expected_contract_sha256,
        actual=locked["actual"], workers=rows,
        writer_revision=dict(source_sha256=sha(Path(__file__).read_bytes()),
            original_derivation_sha256=DERIVATION, original_derivation_implementation_modified=False,
            original_generated_worker_bytes_modified=False, duplicate_component_report_keyword_removed=True,
            previously_written_workers_verified_without_overwrite=previous,
            original_failed_writer_reclassified=False),
        native_executed=False, Torch_executed=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    with (HERE / "observer-derivations.json").open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps(dict(status=result["status"], complete_observers=len(rows),
                         original_worker_bytes_unchanged=True, resumed_worker_files=len(previous))), flush=True)


if __name__ == "__main__":
    main()
