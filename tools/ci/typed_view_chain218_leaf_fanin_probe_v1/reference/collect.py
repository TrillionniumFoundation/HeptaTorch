#!/usr/bin/env python3
"""Collect forty-two chain/fan-in cases and independent leaf-fan-in metadata probes under complete private custody."""
import argparse
import fcntl
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reference_support as support

ENVIRONMENT_SHA = "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"
SUPERVISOR_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prefix", "copied-manifest", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repository", type=Path, required=True)
    args = parser.parse_args()
    support.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                 and sys.flags.dont_write_bytecode, "isolated host custody coordinator")
    repository = args.repository.resolve(strict=True)
    prefix = args.prefix.resolve(strict=True)
    manifest = args.copied_manifest.resolve(strict=True)
    python = prefix / "bin/python3.12"
    verifier = repository / "tests/rankn_float_copysign_v1/reference_environment.py"
    supervisor = repository / "tests/current_runtime_process.py"
    support.need(support.identity(verifier)["sha256"] == ENVIRONMENT_SHA, "whole original private verifier")
    support.need(support.identity(supervisor)["sha256"] == SUPERVISOR_SHA, "whole original process supervisor")
    selected = [HERE / name for name in ("reference_support.py", "reference-observer.py",
                "reference.py", "collect.py", "fixed-inputs.json")]
    for name, expected in (
        ("reference_support.py", "5278cf84c614073a551f52a9dd4210a1f774bf3bf061e3801965f526c199723f"),
        ("reference-observer.py", "95183dac3c6724b6ee808ec1827ccb21d556b259982649404ceac6b77163df3e"),
        ("fixed-inputs.json", "5443ea476e41b5e57be4100fc7f4534688b2c1f72d859196c017329fa50f42be")):
        support.need(support.identity(HERE / name)["sha256"] == expected,
                     ("complete frozen chain218 reference input", name))
    source_inventory = {str(path.relative_to(HERE)): support.identity(path) for path in selected}
    coordinator_inventory = {str(path): support.identity(path) for path in
                             (verifier, supervisor, repository / "tests/pinned_reference_custody.py")}
    manifest_identity = support.identity(manifest)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    for path in selected:
        target = output / "producer" / path.relative_to(HERE)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(path.read_bytes())
    staged = {name: support.identity(output / "producer" / name) for name in source_inventory}
    support.need(staged == source_inventory, "complete executed producer copies")
    process = support.load(supervisor, "original_complete_reference_process_supervisor")
    processes = []
    report = dict(schema="heptatorch.typed-chain218.leaf-fanin-probe.reference-custody.v1", status="RUNNING",
                  source_files=source_inventory, coordinator_files=coordinator_inventory,
                  copied_manifest=manifest_identity, processes=processes,
                  native_executed=False, full_pytorch_rewrite_complete=False)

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
            run("fixed42-leaf-fanin218", [str(output / "producer/reference.py"), "--output", str(output / "reference")])
            after = verify("installation-after")
            support.need(before == after, "complete private installation unchanged")
            support.need(support.identity(manifest) == manifest_identity, "complete original copied manifest unchanged")
            support.need(source_inventory == {str(path.relative_to(HERE)): support.identity(path)
                                              for path in selected}, "all source inputs unchanged")
            support.need(staged == {name: support.identity(output / "producer" / name) for name in staged},
                         "all executed staged producers unchanged")
            support.need(coordinator_inventory == {name: support.identity(Path(name))
                                                   for name in coordinator_inventory},
                         "whole original custody and process coordinator unchanged")
            reference = json.loads((output / "reference/report.json").read_bytes())
            support.need(reference["status"] == "PASS_REFERENCE_CAPTURE_COMPLETE42"
                         and reference["counts"]["cases"] == 42
                         and reference["counts"]["lifetimes"] == 42
                         and reference["counts"]["supported_inputs"] == 42
                         and reference["counts"]["domain_observations"] == 0
                         and reference["torch_version"] == "2.15.0+cpu",
                         "complete forty-two supported and zero excluded-domain rows")
            support.need(reference["source_inventory"] == staged
                         and reference["observer_report"] == support.identity(output / "reference/observer-report.json")
                         and reference["observations"] == support.identity(output / "reference/observations.jsonl"),
                         "whole actual staged producer and both complete reference outputs")
            report.update(status="PASS_COMPLETE_PRIVATE_REFERENCE_COLLECTION",
                          private_prefix=str(prefix), wheel=before["wheel"], wheel_members=12567,
                          installation_files=before["installation_files"],
                          complete_installation_verified_before_and_after=True,
                          fresh_staged_reference_sources_executed=True,
                          private_interpreter_executed=True, reference=reference)
    except BaseException as error:
        report.update(status="FAIL", error_type=type(error).__name__, error=str(error))
        raise
    finally:
        support.dump(output / "report.json", report)
    print(json.dumps(dict(status=report["status"], wheel_members=report["wheel_members"],
                          counts=reference["counts"]), sort_keys=True))


if __name__ == "__main__":
    main()
