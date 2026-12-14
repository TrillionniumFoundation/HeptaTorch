#!/usr/bin/env python3
"""Collect the separate twelve-case layout probe under original private custody.

All actual errors, Versions, layouts and logical/physical bytes are retained.
This coordinator does not produce expected gradients or change the original
four-case collector, its nine source files or its comparison denominator.
"""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
REFERENCE_DIRECTORY = "tools/current_runtime/typed_autograd217_v1/reference217-v1"
ENVIRONMENT_SHA = "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"
SUPERVISOR_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
SUPPORT_SHA = "5278cf84c614073a551f52a9dd4210a1f774bf3bf061e3801965f526c199723f"
OBSERVER_SHA = "496bfcb4bea108c4694be7b0ee4c4ea40390bb41ccd581e33e4f0036b2e6e3d8"
WORKER_PINS = {
    "layout-boundary-probe.py": [
        7734,
        "1b315b85f6246f89df1c33a7692340ba8d8f7729832d07c01d93a3fc14dfe8a3"
    ],
    "boundary-observer.py": [
        8424,
        "1a966320aa84afcbe31204b96f4bf63c4a73d08a6c2839033bdf5b7aae8b8db0"
    ],
    "fixed-layout-boundary-plan.json": [
        12697,
        "c2eadb3c079d77a37f6d4e4688349836daf9820d2eccd366c0eab15706619584"
    ]
}
FIELDS = ("shape", "strides", "numel", "storage_offset", "storage_bytes", "version",
          "requires_grad", "is_leaf", "grad_fn", "physical_hex", "logical_hex",
          "contiguous", "channels_last", "dtype", "element_width", "is_view", "base_is_none")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "prefix", "copied-manifest", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    repository = args.repository.resolve(strict=True)
    original = repository / REFERENCE_DIRECTORY
    support_path = original / "reference_support.py"
    support_raw = support_path.read_bytes()
    if len(support_raw) != 5224 or hashlib.sha256(support_raw).hexdigest() != SUPPORT_SHA:
        raise AssertionError("entire original support before importing its definitions")
    support = types.ModuleType("reference_support")
    support.__file__ = str(support_path)
    sys.modules["reference_support"] = support
    exec(compile(support_raw, str(support_path), "exec", dont_inherit=True, optimize=0), support.__dict__)
    support.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                 and sys.flags.dont_write_bytecode, "isolated host custody coordinator")
    prefix = args.prefix.resolve(strict=True)
    manifest = args.copied_manifest.resolve(strict=True)
    python = prefix / "bin/python3.12"
    verifier = repository / "tests/rankn_float_copysign_v1/reference_environment.py"
    supervisor = repository / "tests/current_runtime_process.py"
    support.need(support.identity(verifier)["sha256"] == ENVIRONMENT_SHA, "whole original private verifier")
    support.need(support.identity(supervisor)["sha256"] == SUPERVISOR_SHA, "whole original process supervisor")
    selected = {name: HERE / name for name in (*WORKER_PINS, "collect.py")}
    for name, (size, digest) in WORKER_PINS.items():
        support.need(support.identity(selected[name]) == dict(bytes=size, sha256=digest),
                     ("whole frozen separate boundary probe source", name))
    source_inventory = {name: support.identity(path) for name, path in selected.items()}
    original_sources = {"reference_support.py": support_path,
                        "reference-observer.py": original / "reference-observer.py"}
    original_inventory = {name: support.identity(path) for name, path in original_sources.items()}
    support.need(original_inventory == {
        "reference_support.py": dict(bytes=5224, sha256=SUPPORT_SHA),
        "reference-observer.py": dict(bytes=12583, sha256=OBSERVER_SHA)},
        "whole unchanged original complete17 observer and support")
    coordinator_inventory = {str(path): support.identity(path) for path in
                             (verifier, supervisor, repository / "tests/pinned_reference_custody.py")}
    manifest_identity = support.identity(manifest)
    output = args.output.resolve()
    support.need(not output.exists() and not output.is_relative_to(prefix)
                 and not output.is_relative_to(repository), "fresh independent probe output")
    output.mkdir(parents=True, exist_ok=False)
    for folder, sources in (("producer", selected), ("original-reference", original_sources)):
        for name, path in sources.items():
            target = output / folder / name
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(path.read_bytes())
    staged = {name: support.identity(output / "producer" / name) for name in selected}
    original_copies = {name: support.identity(output / "original-reference" / name)
                       for name in original_sources}
    support.need(staged == source_inventory and original_copies == original_inventory,
                 "complete staged probe sources and original-helper evidence")
    process = support.load(supervisor, "original_complete_reference_process_supervisor")
    processes = []
    report = dict(schema="heptatorch.typed-autograd217.layout-probe-custody.v1", status="RUNNING",
                  source_files=source_inventory, original_reference_files=original_inventory,
                  coordinator_files=coordinator_inventory, copied_manifest=manifest_identity,
                  processes=processes, native_executed=False, original_four_cases_modified=False,
                  new_probe_cases=12, numerical_equality_claimed=False,
                  no_Version_or_layout_normalization=True)

    def run(label, arguments):
        destination = output / "processes" / label
        destination.mkdir(parents=True)
        command = ["/usr/bin/env", "ATEN_CPU_CAPABILITY=avx2", "OMP_NUM_THREADS=1",
                   "MKL_NUM_THREADS=1", "OPENBLAS_NUM_THREADS=1", str(python), "-I", "-B", *arguments]
        receipt = process.execute(command, destination, 900, cwd=repository)
        processes.append(dict(stage=label, receipt=str(destination / "runner.json")))
        support.need(receipt["started"] and receipt["exit_code"] == 0, (label, receipt))
        support.need(receipt["stdout_EOF"] and receipt["stderr_EOF"]
                     and not receipt.get("timed_out") and not receipt.get("execution_error")
                     and not receipt["forced_cleanup"] and not receipt["cleanup_errors"]
                     and not receipt["running_descendants_after_cleanup"], (label, "complete clean process"))

    def verify(label):
        destination = output / (label + ".json")
        run(label, [str(verifier), "--prefix", str(prefix), "--wheel", str(prefix / "pytorch-reference-wheel.whl"),
                    "--copied-manifest", str(manifest), "--output", str(destination)])
        result = json.loads(destination.read_bytes())
        support.need(result["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
                     and result["wheel_members"] == 12567, "entire fixed official reference installation")
        return result

    try:
        with (prefix / "strict-oracle.lock").open("r+b") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            before = verify("installation-before")
            run("private-interpreter", ["-c", "import pathlib,sys; p=pathlib.Path(sys.argv[1]); "
                "assert pathlib.Path(sys.executable)==p/'bin/python3.12'; "
                "assert pathlib.Path(sys.prefix)==p and pathlib.Path(sys.base_prefix)==p; "
                "assert all(not pathlib.Path(x).exists() or pathlib.Path(x).resolve().is_relative_to(p) for x in sys.path); "
                "print(sys.version)", str(prefix)])
            run("layout-boundary12", [str(output / "producer/layout-boundary-probe.py"),
                "--repository", str(repository), "--output", str(output / "reference")])
            after = verify("installation-after")
            support.need(before == after, "complete private installation unchanged")
            support.need(support.identity(manifest) == manifest_identity, "complete original copied manifest unchanged")
            support.need(source_inventory == {name: support.identity(path)
                                              for name, path in selected.items()},
                         "all separate probe source inputs unchanged")
            support.need(staged == {name: support.identity(output / "producer" / name) for name in staged},
                         "all executed staged probe producers unchanged")
            support.need(original_inventory == {name: support.identity(path)
                                                 for name, path in original_sources.items()}
                         == {name: support.identity(output / "original-reference" / name)
                             for name in original_sources}, "both full original observer bodies unchanged")
            support.need(coordinator_inventory == {name: support.identity(Path(name))
                                                   for name in coordinator_inventory},
                         "whole original custody and process coordinator unchanged")
            reference_root = output / "reference"
            reference = json.loads((reference_root / "report.json").read_bytes())
            support.need(reference["schema"] == "heptatorch.typed-autograd217.layout-boundary-capture.v1"
                         and reference["status"] == "CAPTURE_COMPLETE_LAYOUT_BOUNDARY12"
                         and reference["counts"]["cases"] == 12
                         and reference["torch_version"] == "2.15.0+cpu"
                         and reference["python"] == str(python),
                         "all twelve separate original Torch probe outcomes captured")
            support.need(reference["source_inventory"] == {name: staged[name] for name in WORKER_PINS}
                         and reference["reused_source_inventory"] ==
                             {str(Path(REFERENCE_DIRECTORY) / name): pin
                              for name, pin in original_inventory.items()},
                         "exact actually executed worker and original observer sources")
            raw = (reference_root / "observations.jsonl").read_bytes()
            observer = json.loads((reference_root / "observer-report.json").read_bytes())
            support.need(reference["observations"] == support.identity(reference_root / "observations.jsonl")
                         and reference["observer_report"] == support.identity(reference_root / "observer-report.json"),
                         "whole original worker output identities")
            lines = raw.splitlines(keepends=True)
            specs = json.loads((output / "producer/fixed-layout-boundary-plan.json").read_bytes())["cases"]
            support.need(len(lines) == len(observer["rows"]) == len(specs) == 12
                         and all(line.endswith(b"\n") for line in lines),
                         "all twelve whole original JSONL records and ledger")
            counts = dict(cases=12, captured=0, errors=0, checkpoints=0, snapshots=0, fields=0,
                          successful_backward_calls=0)
            for index, (line, ledger, recipe) in enumerate(zip(lines, observer["rows"], specs)):
                row = json.loads(line)
                support.need(len(line) == ledger["bytes"]
                             and hashlib.sha256(line).hexdigest() == ledger["sha256"]
                             and row["case_id"] == ledger["case_id"] == recipe["case_id"] == index
                             and row["recipe"] == recipe, "complete actual recipe and original row bytes")
                for key in ("dtype", "layout", "view_kind", "status", "checkpoints", "snapshots", "fields"):
                    support.need(row[key] == ledger[key], ("complete original row ledger", index, key))
                support.need(row["status"] in ("captured", "error"), "every actual outcome retained")
                snapshots = sum(len(item["snapshots"]) for item in row["timeline"])
                support.need(row["checkpoints"] == len(row["timeline"])
                             and row["snapshots"] == snapshots and row["fields"] == 17 * snapshots,
                             "complete actual checkpoint and17-field counts")
                for item in row["timeline"]:
                    support.need(all(set(snap) == set(FIELDS) and len(snap) == 17
                                     for snap in item["snapshots"].values()),
                                 "all original17 fields, without a numerical or Version expectation")
                counts["captured" if row["status"] == "captured" else "errors"] += 1
                for key in ("checkpoints", "snapshots", "fields"):
                    counts[key] += row[key]
                counts["successful_backward_calls"] += sum(
                    item["operation"] in ("first-backward", "repeat-backward", "recreate-gradient")
                    for item in row["call_returns"])
            support.need(counts == reference["counts"], "whole actual twelve-case counts")
            report.update(status="PASS_COMPLETE_PRIVATE_LAYOUT_PROBE_CAPTURE",
                          private_prefix=str(prefix), wheel=before["wheel"], wheel_members=12567,
                          installation_files=before["installation_files"],
                          complete_installation_verified_before_and_after=True,
                          private_interpreter_executed=True,
                          executed_worker=str(output / "producer/layout-boundary-probe.py"),
                          original_helpers_read_from_repository_and_copied_for_evidence=True,
                          reference=reference, actual_counts=counts,
                          observations=support.identity(reference_root / "observations.jsonl"),
                          observer_report=support.identity(reference_root / "observer-report.json"),
                          actual_probe_cases=12, all_case_errors_retained=True,
                          original_4case_98checkpoint_466snapshot_denominator_unchanged=True)
            for line in lines:
                print(line.decode("utf-8"), end="", flush=True)
    except BaseException as error:
        report.update(status="FAIL", error_type=type(error).__name__, error=str(error),
                      traceback=traceback.format_exc(), automatic_retry=False,
                      original_inputs_and_partial_outputs_preserved=True)
        raise
    finally:
        support.dump(output / "report.json", report)
    print(json.dumps(dict(status=report["status"], wheel_members=report["wheel_members"],
                          counts=reference["counts"], native_executed=False,
                          numerical_equality_claimed=False, original_four_cases_modified=False), sort_keys=True))


if __name__ == "__main__":
    main()
