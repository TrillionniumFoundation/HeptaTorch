#!/usr/bin/env python3
"""Retain six real old Bool bitwise_not refusals with complete Owner rollback."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = "615260cf726ae4f5eeec77e890006b0e25efc4f1292a83867c83a374926746ee"
NATIVE = "7c0b6d9a830e59e873661ebaf7726f0d81c827c827a76f89c512e22796d40125"
CASES = ("d1-length257-stride1", "d1-scalar255-word255", "d1-gapped-rank5",
         "d1-empty-strange", "d1-rank64", "d1-transpose")


def identity(path):
    path = Path(path)
    before = path.stat()
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    after = path.stat()
    assert (before.st_size, before.st_mtime_ns, before.st_ino, before.st_dev) == (
        after.st_size, after.st_mtime_ns, after.st_ino, after.st_dev)
    return dict(bytes=before.st_size, sha256=digest)


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--reference-control", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert identity(args.source)["sha256"] == SOURCE and identity(args.binary)["sha256"] == NATIVE
    report = json.loads((args.reference / "report.json").read_bytes())
    assert report["status"] == "PASS_311_ACTUAL_BOOL_BITWISE_NOT_LOGICAL_NOT_EQUIVALENCE"
    assert report["recipes"] == 311 and report["actual_Torch_calls"] == 622
    control = json.loads((args.reference_control / "process.json").read_bytes())
    assert control["exit_code"] == 0 and control["stdout_EOF"] and control["stderr_EOF"]
    assert control["stderr_bytes"] == 0 and not control.get("resource_violation") and not control.get("timed_out")
    for name, pin in report["outputs"].items():
        assert identity(args.reference / name) == pin
    with gzip.open(args.reference / "observations.jsonl.gz", "rt", encoding="utf-8") as stream:
        records = [json.loads(line) for line in stream]
    assert len(records) == len({row["id"] for row in records}) == 311
    indexed = {row["id"]: row for row in records}
    selected = [indexed[name] for name in CASES]
    assert all(row["whole_result_equal"] and row["input_unchanged"] and row["outputs_survive_input"] for row in selected)
    args.output.mkdir(parents=True, exist_ok=False)
    support = module(ROOT / "tests/rankn_index_views/support.py", "bool_not_old_complete_transport")
    support.pin_helpers()
    wire = support.load("tests/differentiable_view_native_review/protocol.py", "bool_not_old_wire")
    observer = support.load("tests/rankn_views/observer.py", "bool_not_old_owner")
    storage = support.load("tests/rankn_views/owner_cas.py", "bool_not_old_cas")
    producer_paths = [Path(__file__), ROOT / "tests/rankn_index_views/support.py",
                      *[ROOT / relative for relative in support.PINS]]
    producers = {str(path.relative_to(ROOT)): identity(path) for path in producer_paths}
    binding = dict(source=identity(args.source), binary=identity(args.binary), producers=producers,
        reference_report=identity(args.reference / "report.json"),
        reference_process=identity(args.reference_control / "process.json"),
        full_reference_observations=identity(args.reference / "observations.jsonl.gz"))
    for relative, pin in producers.items():
        destination = args.output / "producers" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes((ROOT / relative).read_bytes())
        assert identity(destination) == pin
    support.save(args.output / "inputs.json", binding)
    support.save(args.output / "actual-reference-cases.json", selected)
    cas = storage.Writer(args.output / "owner-cas")
    run = support.Run(args.binary.resolve(), args.output / "native", cas, wire, observer)
    results = []
    try:
        run.call([], label="initialize")
        for row in selected:
            case = row["id"]
            recipe = row["original_recipe"]
            created = run.call([support.create(wire, recipe), (147, 1, 2, wire.reference(1)),
                                (147, 1, 3, wire.reference(1))], label=case + "/create")
            handle = created[0]["value"]
            memory = observer.Memory(run.owner(case + "/input")["bytes"])
            memory.population([handle], [handle])
            support.observed_tensor(memory, handle, row["input"], created[1], created[2],
                                    is_view=False, base_handle=0)
            run.call([(157, 1, 4, handle, 0, 0, 0, 0)], label=case + "/old-bitwise-not-refusal", error=7)
            run.call([(147, 1, 5, handle)], label=case + "/release")
            observer.Memory(run.owner(case + "/empty")["bytes"]).population([], [])
            results.append(dict(id=case, native_status=7, actual_Torch_status="success",
                actual_Torch_result=row["bitwise_not"], complete_Owner_rollback=True,
                input_geometry=row["input"], entire_reclaimed_population=True))
        termination = run.finish()
        assert producers == {str(path.relative_to(ROOT)): identity(path) for path in producer_paths}
        assert identity(args.source) == binding["source"] and identity(args.binary) == binding["binary"]
        assert identity(args.reference / "report.json") == binding["reference_report"]
        assert identity(args.reference / "observations.jsonl.gz") == binding["full_reference_observations"]
        completed = dict(schema="heptatorch.bool-bitwise-not.old-counterexamples.v1",
            status="RETAINED_SIX_REAL_OLD_BOOL_BITWISE_NOT_REFUSALS", cases=results,
            source_sha256=SOURCE, native_sha256=NATIVE, session=termination,
            owner_cas=cas.report(), new_native_executed=False, full_contract_qualified=False,
            original_I64_unary_contract_modified=False)
        support.save(args.output / "report.json", completed)
        print(json.dumps(dict(status=completed["status"], cases=len(results), frames=termination["frames"],
                             complete_Owner_observations=termination["owner_observations"]), sort_keys=True))
    except BaseException:
        run.failure()
        support.save(args.output / "failure.json", dict(traceback=traceback.format_exc(), completed=results))
        raise


if __name__ == "__main__":
    main()

