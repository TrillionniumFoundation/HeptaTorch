#!/usr/bin/env python3
"""Preserve original2699 clone refusals for literal Torch-successful leaves."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import struct
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = "0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503"
NATIVE = "021c12e443ff88a63fcd1e683ededc72d94353053539ffc48dc280d4d33a92a5"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    base = load(ROOT / "tests/rankn_clone_autograd_v1/run.py", "overlap_complete_old_clone_transport")
    cases = load(HERE / "probe_inputs.py", "overlap_native_fixed_inputs")
    reference = json.loads((args.reference / "report.json").read_bytes())
    rows = cases.cases()
    need = base.s.need
    need(sha(args.binary.read_bytes()) == NATIVE and sha(args.source.read_bytes()) == SOURCE,
         "actual complete unchanged2699 source and ELF")
    need(reference["status"] == "PASS_ACTUAL_PINNED_TORCH_PREIMPLEMENTATION_PROBE"
         and reference["cases_sha256"] == cases.digest(rows)
         and sha((args.reference / "observations.jsonl.gz").read_bytes()) == reference["observations_sha256"],
         "complete literal eight-case actual Torch reference")
    with gzip.open(args.reference / "observations.jsonl.gz", "rt") as stream:
        observed = [json.loads(line) for line in stream]
    need(len(observed) == len(rows) == 8, "complete actual observation gzip EOF")
    record = dict(schema="heptatorch.clone-leaf-overlap.original-counterexamples.v1",
                  status="FAIL_NATIVE_COMPATIBILITY_GAP_NOT_YET_FIXED", source_sha256=SOURCE,
                  native_sha256=NATIVE, reference_sha256=sha((args.reference / "report.json").read_bytes()),
                  original_source_unchanged=True, native_qualification=False, results=[])
    active = None
    try:
        for index, (row, actual) in enumerate(zip(rows, observed)):
            need(shutil.disk_usage(output).free >= 512 * (1 << 20), "actual output512MiB reserve")
            need(actual["id"] == row["id"] and actual["recipe_sha256"] == cases.digest(row), "ordered literal actual input")
            directory = output / ("session-%02d" % index)
            directory.mkdir()
            active = base.Runner(args.binary.resolve(), directory, owner_cas=True)
            leaf = active.call([base.s.create(row["leaf"]), (202, 1, 1, base.s.wire.reference(1))], "leaf")[0]["value"]
            before = active.memory("actual-leaf-before")
            state = before.state(leaf, [], None, None, [leaf], [leaf])
            need(not base.observer.compare_state(state, actual["initial"], row["id"]), "complete actual initial leaf")
            active.call([base.command(1, leaf, row["format"])], "original-clone-gap", status=7)
            geometry = row["leaf"]
            words = [0, len(geometry["shape"]), geometry["offset"], geometry["storage_elements"],
                     *geometry["shape"], *geometry["strides"]]
            raw = struct.pack("<" + "Q" * len(words), *words)
            active.call([(60025, 1, 1, leaf, base.s.wire.Payload(raw), len(raw), 0, 0)],
                        "retained-overlap-remains-outside-scope", status=7)
            after = active.memory("actual-leaf-after").state(leaf, [], None, None, [leaf], [leaf])
            need(after == state, "complete leaf identity/layout/values/graph unchanged after both refusals")
            active.call([(147, 1, 5, leaf)], "release-original-leaf")
            active.memory("all-reclaimed").population([], [])
            record["results"].append(dict(id=row["id"], Torch_clone="success", Torch_backwards=4,
                original_native_clone_status=7, retained_view_status=7, complete_owner_rollbacks=2,
                all_owners_reclaimed=True, frames=active.calls, owners=active.owners))
            active.finish()
            active = None
        record["counterexample_capture_completed"] = True
    except BaseException:
        record["traceback"] = traceback.format_exc()
        raise
    finally:
        if active is not None:
            active.finish()
        (output / "report.json").write_text(json.dumps(record, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=record["status"], complete_counterexamples=len(record["results"]))))


if __name__ == "__main__":
    main()
