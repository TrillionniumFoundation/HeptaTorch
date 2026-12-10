#!/usr/bin/env python3
"""Exercise production complete-source admission of the new qualification bridge."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def run():
    p = load(HERE / "prepare.py", "ownership_qualification_source_control_preparation")
    p.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
           and not sys.flags.optimize and sys.version_info[:2] == (3, 12),
           "original isolated CPython3.12 source controls")
    watched, proofs = p.verify_materialized()
    refused = []
    for name in p.COPIED:
        raw = p.read(HERE / name)
        damaged = [
            ("deleted-byte", raw[:-1]),
            ("appended-byte", raw + b"\n"),
            ("changed-first-byte", bytes([raw[0] ^ 1]) + raw[1:]),
        ]
        if name == "probe_negative_fixture_v2.py":
            before = b"project.need(after == before,"
            p.need(raw.count(before) == 1, "one actual full-Owner rollback predicate")
            damaged.append(("weakened-full-owner-predicate", raw.replace(before, b"project.need(True,", 1)))
        if name == "admission.py":
            before = b"need(bind(d.generated_path(key, role, components[key]), proof[\"derived_sha256\"]) == raw,"
            p.need(raw.count(before) == 1, "one actual pre-spawn whole-observer byte predicate")
            damaged.append(("weakened-worker-byte-predicate", raw.replace(before, b"need(True,", 1)))
        for label, value in damaged:
            p.need(value != raw, "every negative control changes actual bytes")
            try:
                p.admit_derived_bytes(name, value)
            except (ValueError, AssertionError):
                refused.append(dict(file=name, control=label, changed_sha256=p.sha(value)))
            else:
                raise AssertionError("changed complete original source admitted: " + name + ":" + label)
    p.need(len(refused) == 35, "all33 ordinary mutations and both weakened real predicates")
    p.need(all(p.read(path) == raw for path, raw in watched.items()), "all complete production sources unchanged")
    return dict(schema="heptatorch.activation-ownership.bridge-source-controls.v1",
        status="PASS_COMPLETE_ORIGINAL_BRIDGE_SOURCE_CONTROLS_ONLY",
        complete_files=len(proofs), rejected=refused, complete_original_inverses=proofs,
        native_candidate_qualified=False, native_executed=False, Torch_executed=False,
        original36_generated_observer_controls_still_required=True,
        complete_original_numerical_gates_still_required=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=result["status"], complete_files=result["complete_files"],
                         rejected=len(result["rejected"]), native_executed=False)), flush=True)


if __name__ == "__main__":
    main()
