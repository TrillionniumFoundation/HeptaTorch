#!/usr/bin/env python3
"""Supervise the normal25 new-image3435 case and unchanged private Torch custody gates."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON_SHA = "73ec98140a33a5e67bd5abf6c9bd6cd226c0541b847011559145a5eb75bea10b"
_common_path = HERE / "common.py"
assert hashlib.sha256(_common_path.read_bytes()).hexdigest() == COMMON_SHA
_spec = importlib.util.spec_from_file_location("smallreduce_application_common", _common_path)
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)

import argparse
import json
import os
import stat
import sys
import traceback


def environment_inventory(root, snapshots, expected=None):
    """Copy every actual private regular file; retain symlink text without following it."""
    rows = {}
    if expected is None:
        snapshots.mkdir(parents=True, exist_ok=False)
    for directory, names, files in os.walk(root, followlinks=False):
        for name in sorted(names + files):
            path = Path(directory) / name
            relative = path.relative_to(root).as_posix()
            before = path.lstat()
            physical = {key: getattr(before, key) for key in G.C.PHYSICAL_FIELDS}
            if stat.S_ISLNK(before.st_mode):
                rows[relative] = dict(kind="symlink", target=os.readlink(path), physical=physical)
                continue
            if stat.S_ISDIR(before.st_mode):
                continue
            G.need(stat.S_ISREG(before.st_mode), "ordinary complete private environment entity")
            raw = path.read_bytes()
            G.need(physical == {key: getattr(path.lstat(), key) for key in G.C.PHYSICAL_FIELDS},
                   "stable whole private environment file")
            fact = G.identity(raw)
            destination = snapshots / (fact["sha256"] + ".bin")
            if not destination.exists():
                G.need(expected is None, "no new private environment input after execution")
                with destination.open("xb") as stream:
                    stream.write(raw)
                destination.chmod(0o400)
            copied, copied_physical = G.C.read(destination)
            G.need(copied == raw and stat.S_IMODE(copied_physical["st_mode"]) == 0o400,
                   "complete actual private file readonly snapshot")
            rows[relative] = dict(kind="file", identity=fact, physical=physical, snapshot=destination.name)
    if expected is not None:
        G.need(rows == expected, "entire original private environment and all actual physical records unchanged")
    return dict(sorted(rows.items()))


def preparation(supervisor, name, argv, output, timeout):
    directory = output / "processes" / name
    directory.mkdir(parents=True, exist_ok=False)
    G.dump(directory / "request.json", dict(argv=list(map(str, argv)), cwd=str(G.ROOT), timeout_seconds=timeout))
    receipt = supervisor.execute(list(map(str, argv)), directory, timeout, cwd=G.ROOT)
    G.dump(directory / "terminal.json", receipt)
    for channel in ("stdout", "stderr"):
        raw = G.C.read(directory / ("runner." + channel))[0]
        G.need(G.identity(raw) == dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]),
               "complete original installation stdout and stderr retained")
    G.need(receipt["started"] is True and receipt["exit_code"] == 0
           and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
           and receipt["forced_cleanup"] is False
           and not any(receipt.get(key) for key in ("timed_out", "execution_error", "cleanup_errors",
                                                   "running_descendants_after_cleanup", "terminated_process_groups")),
           "successful bounded original installation process")
    return receipt


def main():
    G.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
           and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
           "isolated actual non-reference supervising process")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("producer-root", "native-baseline", "upstream", "source", "cold", "private-root", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    G.need(not output.is_relative_to(G.ROOT), "application evidence is outside the staged immutable source tree")
    output.mkdir(parents=True, exist_ok=False)
    reads = G.Reads()
    contract = G.source_inventory(reads)
    staging = G.parse(reads.bind(G.ROOT / "stage-custody.json"))
    G.need(staging["status"] == "PASS_EXACT_INDEPENDENT_STAGE" and staging["baseline_commit"] == G.BASELINE,
           "exact independent source staging")
    for relative, record in staging["files"].items():
        raw = reads.bind(G.ROOT / relative, record["identity"])
        G.need(reads.rows[str(G.ROOT / relative)]["physical"] == record["current_physical"]
               and G.C.read(Path(record["original_path"])) == (raw, record["original_physical"]),
               "complete staged and original source entities remain distinct and unchanged")
    supervisor, supervisor_code = G.original(G.PROCESS, "smallreduce_application_original_supervisor")
    helper, helper_code = G.original(G.REFERENCE_HELPER, "smallreduce_application_original_reference_custody")
    python = [sys.executable, "-I", "-S", "-B"]
    result = dict(schema="heptatorch.main3777.bool25.application.v1",
                  status="FAIL_BOUNDED_ACTUAL_APPLICATION", native_executed=False, Torch_executed=False,
                  native_launch_attempted=False, reference_launch_attempted=False,
                  runtime_qualified=False, full_pytorch_rewrite_complete=False, qualification="HOLD",
                  complete_actual_original_code=dict(supervisor=supervisor_code, helper=helper_code),
                  current3777_same_workspace_images_reused=True,
                  original_failed_application_reexecuted=False,
                  original_failed_application_run=50411623228,
                  original_failure_reclassified=False, compiler_executed=False)
    private_before = None
    private = args.private_root.resolve()
    G.need(not private.exists() and not private.is_relative_to(output.parent)
           and not private.is_relative_to(G.ROOT), "fresh private environment outside retained evidence/source roots")
    G.dump(output / "private-environment-location.json", dict(path=str(private), source_label_only=True))
    try:
        G.C.stage(supervisor, G.ROOT, output, "cold-binding",
                  python + [str(HERE / "cold_binding.py"), "--producer-root", str(args.producer_root.resolve(strict=True)),
                            "--native-baseline", str(args.native_baseline.resolve(strict=True)), "--upstream", str(args.upstream.resolve(strict=True)),
                            "--source", str(args.source.resolve(strict=True)), "--cold", str(args.cold.resolve(strict=True)),
                            "--output", str(output / "cold-binding")], 900)
        binding = output / "cold-binding/binding.json"
        G.need(G.parse(reads.bind(binding))["status"] == "PASS_COMPLETE_ACTUAL_SOURCE_AND_COLD_BINDING",
               "whole original cold provenance and actual independent paired ELF bytes")
        preparation(supervisor, "private-environment", [sys.executable, "-I", "-B", "-m", "venv", str(private)], output, 120)
        # Keep this lexical venv entry for execution; resolving its symlink would discard the private environment.
        private_python = private / "bin/python3.12"
        G.need(private_python.is_file() and os.access(private_python, os.X_OK), "actual new private CPython entry")
        build = G.ROOT / "build"
        build.mkdir(exist_ok=False)
        lock = G.parse(reads.bind(G.ROOT / "compatibility/pytorch-oracle-lock.json"))
        wheel = lock["oracle"]["wheel"]
        url = wheel["url"] + "#sha256=" + wheel["sha256"]
        requirement = G.ROOT / "compatibility/pytorch-reference-requirements.txt"
        preparation(supervisor, "install-fixed-reference", [str(private_python), "-B", "-m", "pip", "install",
                    "--disable-pip-version-check", "--force-reinstall", "--index-url", "https://download.pytorch.org/whl/cpu",
                    "--report", str(build / "pytorch-install.json"), "-r", str(requirement), url], output, 900)
        preparation(supervisor, "install-fixed-support", [str(private_python), "-B", "-m", "pip", "install",
                    "--disable-pip-version-check", "--force-reinstall", "--report",
                    str(build / "pytorch-reference-support-install.json"), "-r", str(requirement)], output, 900)
        preparation(supervisor, "materialize-original-wheel", [str(private_python), "-B",
                    str(G.ROOT / "tests/prepare_independent_reference_wheel.py"),
                    "--repository", str(G.ROOT)], output, 900)
        preparation(supervisor, "prepare-original-installed", [str(private_python), "-B",
                    str(G.ROOT / G.REFERENCE_HELPER), "--prepare-installed", "--repository", str(G.ROOT)], output, 900)
        private_before = environment_inventory(private, output / "private-file-snapshots")
        G.dump(output / "private-environment-before.json", private_before)
        reference_execution = output / "processes/reference"
        reference_execution.mkdir(parents=True, exist_ok=False)
        result["reference_launch_attempted"] = True
        result["Torch_executed"] = None
        argv = [str(private_python), "-B", str(HERE / "reference.py"), "--output", str(output / "reference")]
        receipt = helper.supervise(supervisor, argv, reference_execution, 300, G.ROOT, reads.bind)
        G.dump(reference_execution / "process.json", receipt)
        G.need(receipt["exit_code"] == 0 and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
               and receipt["stderr_bytes"] == 0 and receipt["forced_cleanup"] is False
               and not any(receipt.get(key) for key in ("timed_out", "execution_error", "cleanup_errors",
                                                       "running_descendants_after_cleanup", "terminated_process_groups")),
               "complete successful exact original300-second reference child")
        reference = G.parse(reads.bind(output / "reference/report.json"))
        G.need(reference["status"] == "PASS_BOOL_NOT25_ACTUAL_PINNED_AVX2_REFERENCE_TRAJECTORY",
               "actual original wheel and all complete AVX2 reference observations")
        result["Torch_executed"] = reference["Torch_executed"]

        private_after = environment_inventory(private, output / "private-file-snapshots", private_before)
        G.dump(output / "private-environment-after.json", private_after)
        result["native_launch_attempted"] = True
        result["native_executed"] = None
        G.C.stage(supervisor, G.ROOT, output, "native",
                  python + [str(HERE / "native.py"), "--binding", str(binding), "--output", str(output / "native")], 1800)
        native = G.parse(reads.bind(output / "native/report.json"))
        G.need(native["status"] == "PASS_BOOL_NOT25_CURRENT3777_DOUBLE_COLD_NATIVE_TRAJECTORIES", "complete actual native trajectory report")
        result["native_executed"] = native["native_executed"]
        G.C.stage(supervisor, G.ROOT, output, "pure",
                  python + [str(HERE / "replay.py"), "--binding", str(binding), "--native", str(output / "native"),
                            "--native-process", str(output / "processes/native/terminal.json"),
                            "--output", str(output / "pure")], 900)
        G.C.stage(supervisor, G.ROOT, output, "qualify",
                  python + [str(HERE / "qualify.py"), "--binding", str(binding), "--native", str(output / "native"),
                            "--pure", str(output / "pure"), "--reference", str(output / "reference"),
                            "--reference-process", str(reference_execution), "--output", str(output / "qualification")], 900)
        qualification = G.parse(reads.bind(output / "qualification/report.json"))
        G.need(qualification["status"] == "PASS_ACTUAL_BOOL_NOT25_CURRENT3777_NATIVE_AND_REFERENCE",
               "entire actual native/actual-reference join")
        environment_inventory(private, output / "private-file-snapshots", private_before)
        result.update(status="PASS_ACTUAL_BOOL_NOT25_CURRENT3777_NATIVE_AND_REFERENCE",
                      qualification="PASS_BOUNDED_BOOL_NOT25_CURRENT3777_ONLY",
                      bounded_bool_not25_qualified=True,
                      actual_qualification=qualification,
                      complete_private_environment_unchanged=True,
                      complete_private_environment_retained_as_readonly_byte_snapshots=True,
                      source_custody=reads.unchanged())
    except BaseException as error:
        result["failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        raise
    finally:
        for role, field in (("reference", "Torch_executed"), ("native", "native_executed")):
            path = output / role / "report.json"
            if path.exists():
                try:
                    result[field] = G.parse(G.C.read(path)[0])[field]
                except BaseException as report_error:
                    result.setdefault("evidence_errors", []).append(dict(role=role, error=repr(report_error)))
        result["captured_input_reads"] = dict(sorted(reads.rows.items()))
        result["actual_process_receipts"] = {
            path.parent.name: G.parse(G.C.read(path)[0])
            for path in sorted((output / "processes").glob("*/runner.json"))}
        G.dump(output / "report.json", result)
        print(json.dumps({key: result[key] for key in ("schema", "status", "qualification", "native_executed", "Torch_executed")}), flush=True)


if __name__ == "__main__":
    main()
