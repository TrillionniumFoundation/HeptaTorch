#!/usr/bin/env python3
"""Run four mandatory F32 bit-correction replays against a prepared fixed858 image."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
SOURCE = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
IMAGE = "efa3e7164d6ad6a78f99d8632548585c43fe127713a3d4b967b2f5b340b894d4"
PARENT854 = "87e459f0db0b18aa3e1f3b0fb752dc16c51e97b1a606f9a7fcba45bcbcc580e7"
EXPANDED = "4003b18743e6e21c8662401d3f5bc4e02dcf382c0db18c44b7801f768d225f55"
EXPANDED_IMAGE = "ca22ffd950f56b380e140ebb8a180544ceae7fe1a5e1cf62d517cf8505196731"
FORWARD_ONLY = "334716a54a0a2cb0cdea74072648893372e59318cb0dd56aa84457d832be25d4"
FORWARD_IMAGE = "d16a92f2349e10ac22441f9f9572d04ea081b685a83a43513d6280b4b8ccbf79"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"
PINS = {
    "unified_autograd/mixed_gradients.py": "d3e1c85c42b767d50a64e33f6631e58c746e2046102b1ea1e6a7b7b1e796214e",
    "opt_in_f32_add_bits/qualify.py": "06386c04eff669d984ef900054b5f9bbed3a4b5daa7e4c9d8a33e37bf5104344",
    "opt_in_f32_add_bits/project.py": "3e6ba69e523595d88bc5ee8dd9c95551af9b91a439738a62aa73219e6741be09",
    "opt_in_f32_incoming_bits/project.py": "297c3d7c3d2dddfe63d893a951d03771bee0ece9e8816223847d1cd0bcaeac00",
    "unified_autograd/mixed_evidence.py": "33459bdb230e67ab38ba2cf8626b7dc909564322d6ed0e90453409437b078cc0",
    "unified_autograd/RECOVERY_20261204.md": "16c0cd177c63217190bb5e8b0d73b2b081bf245cb18d4f0e75c7e68c920607d6",
    "unified_autograd/expanded.py": "2ab75faafb3ca9fbda2bea68ec79fef05867c77cb4b4f95063c48fc8efc81a8a",
    "partition.py": "72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4",
    "build.py": "9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d",
}
ENVIRONMENT = {"OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1",
               "ATEN_CPU_CAPABILITY": "avx2"}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    with path.open("x") as stream:
        stream.write(json.dumps(value, indent=2, sort_keys=True) + "\n")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Driver:
    def __init__(self, args):
        self.args = args
        self.repo = args.repository
        self.runtime = self.repo / "tools/current_runtime"
        self.prepared = args.prepared_runtime
        self.output = args.output
        need(not sys.flags.optimize, "assertions must remain enabled")
        need(self.output != self.repo and self.repo not in self.output.parents,
             "execution output must be outside the source checkout")
        self.output.mkdir(parents=True, exist_ok=False)
        (self.output / "processes").mkdir()
        self.inputs = {}
        self.processes = []
        self.runtime_runs = []

    def bind(self, path, expected=None):
        path = Path(path)
        need(path.is_file() and not path.is_symlink(), "a regular input file is required: " + str(path))
        raw = path.read_bytes()
        digest = sha(raw)
        need(expected is None or digest == expected, "input identity differs: " + str(path))
        need(str(path) not in self.inputs or self.inputs[str(path)] == digest, "bound input changed: " + str(path))
        self.inputs[str(path)] = digest
        return raw

    def unchanged(self):
        for name, digest in tuple(self.inputs.items()):
            self.bind(Path(name), digest)

    def python(self, path, *arguments):
        return [sys.executable, "-I", "-S", "-B", str(path), *map(str, arguments)]

    def execute(self, label, command, expected_exit=0):
        stdout = self.output / "processes" / (label + ".stdout")
        stderr = self.output / "processes" / (label + ".stderr")
        record = {"stage": label, "argv": command, "expected_exit_code": expected_exit,
                  "environment": ENVIRONMENT, "started_unix": time.time(),
                  "stdout_EOF": False, "stderr_EOF": False}
        self.processes.append(record)
        save(self.output / "processes" / (label + ".command.json"), record)
        print(json.dumps({"stage": label, "status": "STARTED"}), flush=True)
        started = time.monotonic()
        with stdout.open("xb") as out, stderr.open("xb") as err:
            try:
                result = subprocess.run(command, cwd=self.repo, stdout=out, stderr=err,
                                        env=dict(os.environ, **ENVIRONMENT), timeout=3600)
                record.update(exit_code=result.returncode, stdout_EOF=True, stderr_EOF=True)
            except subprocess.TimeoutExpired:
                record.update(timed_out=True)
                raise
            finally:
                record["elapsed_seconds"] = time.monotonic() - started
                out.flush()
                err.flush()
                record.update(stdout_sha256=sha(stdout.read_bytes()), stderr_sha256=sha(stderr.read_bytes()))
                save(self.output / "processes" / (label + ".result.json"), record)
        print(json.dumps(record, sort_keys=True), flush=True)
        need(result.returncode == expected_exit,
             label + " returned " + str(result.returncode) + "; retained stderr: " + str(stderr))
        return record

    def admit_build(self, directory, source, image):
        native = directory / "native"
        receipt = json.loads(self.bind(native / "build.json"))
        need(receipt["status"] == "PASS_NATIVE_BUILD_ONLY" and receipt["objects_reused"] is False,
             "an actual cold build is required")
        need(receipt["functions"] == 858 and len(receipt["units"]) == 16, "all 858 functions and 16 objects required")
        need(receipt["source_sha256"] == source and receipt["native_sha256"] == image, "build identity differs")
        self.bind(directory / "aggregate.hepta", source)
        self.bind(native / "runtime.hepta", source)
        self.bind(native / "heptatorch", image)
        manifest_raw = self.bind(directory / "source/manifest.json", receipt["manifest_sha256"])
        self.bind(native / "manifest.json", receipt["manifest_sha256"])
        builder = load(self.runtime / "build.py", "f32_ci_build_admission")
        runtime, units, _ = builder.check_sources(json.loads(manifest_raw), directory / "source", self.bind)
        need(sha(runtime) == source and len(units) == 16, "whole source and every partition must agree")
        for unit in receipt["units"]:
            self.bind(native / (unit["name"] + ".o"), unit["object_sha256"])
            self.bind(native / (unit["name"] + ".hepta"), unit["source_sha256"])
        self.bind(native / "toolchain/stack-module-compiler", COMPILER)
        self.bind(native / "toolchain/stack-linker-session", LINKER)
        processes = receipt["processes"]
        need(len(processes) == 17, "16 compiler processes and one linker process required")
        for index, process in enumerate(processes):
            need(process["started"] and process["exit_code"] == 0
                 and process["stdout_EOF"] and process["stderr_EOF"] and process["stderr_bytes"] == 0,
                 "native compiler/linker process did not complete cleanly")
            expected_output = image if index == 16 else receipt["units"][index]["object_sha256"]
            need(process["stdout_sha256"] == expected_output, "native process output identity differs")
            self.bind(native / (process["name"] + ".stderr"), process["stderr_sha256"])
        self.bind(native / "link.request.bin", processes[-1]["input_sha256"])
        for name, item in receipt["inputs"].items():
            self.bind(Path(name), item["sha256"])
        return receipt

    def prepare(self):
        for name, digest in PINS.items():
            self.bind(self.runtime / name, digest)
        self.bind(Path(__file__).resolve())
        prepared = json.loads(self.bind(self.prepared / "preparation.json"))
        need(prepared["status"] == "PASS_NATIVE_BUILDS_ONLY" and prepared["profile"] == "fixed"
             and prepared["source_sha256"] == SOURCE and prepared["native_sha256"] == IMAGE
             and prepared["functions"] == 858 and prepared["units"] == 16
             and prepared["two_candidate_cold_builds_match"], "prepare.py --profile fixed output required")
        for process in prepared["processes"]:
            need(process["exit_code"] == 0 and process["stdout_EOF"] and process["stderr_EOF"],
                 "preparation process incomplete")
            for stream in ("stdout", "stderr"):
                self.bind(self.prepared / (process["stage"] + "." + stream), process[stream + "_sha256"])
        one = self.admit_build(self.prepared / "candidate", SOURCE, IMAGE)
        two = self.admit_build(self.prepared / "second", SOURCE, IMAGE)
        need([u["object_sha256"] for u in one["units"]] == [u["object_sha256"] for u in two["units"]],
             "two complete fixed-image cold builds must match")
        parent_path = self.prepared / "parent854/aggregate.hepta"
        parent = self.bind(parent_path, PARENT854)
        candidate = self.bind(self.prepared / "candidate/aggregate.hepta", SOURCE)
        add = load(self.runtime / "opt_in_f32_add_bits/project.py", "f32_ci_add_projector")
        incoming = load(self.runtime / "opt_in_f32_incoming_bits/project.py", "f32_ci_incoming_projector")
        expanded_module = load(self.runtime / "unified_autograd/expanded.py", "f32_ci_expanded_projector")
        need(candidate.count(incoming.AFTER) == 1, "the exact incoming correction anchor is required")
        forward = candidate.replace(incoming.AFTER, incoming.BEFORE, 1)
        need(sha(forward) == FORWARD_ONLY and forward.count(add.AFTER) == 1, "forward-only predecessor differs")
        expanded = forward.replace(add.AFTER, add.BEFORE, 1)
        need(sha(expanded) == EXPANDED, "expanded predecessor differs")
        review = {
            "schema": "heptatorch.f32-bits-portable-source-review.v1", "status": "PASS_SOURCE_REVIEW",
            "expanded": expanded_module.verify(parent, expanded),
            "forward_add": add.verify(expanded, forward),
            "incoming_merge": incoming.verify(forward, candidate),
            "source_sha256": SOURCE, "parent_source_sha256": EXPANDED,
            "changed_functions": ["scalar_binary", "incoming_merge_edge"],
            "functions": 858, "byte_identical_other_functions": 856,
            "whole_source_two_step_inverse_verified": True,
            "native_executed": False, "Torch_executed": False,
            "pre_restart_evidence_retained": False, "full_pytorch_rewrite_complete": False,
        }
        names = re.findall(rb"(?m)^fn ([^(]+)\(", expanded)
        need(len(names) == len(set(names)) == 858, "full function inventory differs")
        need(names == re.findall(rb"(?m)^fn ([^(]+)\(", candidate), "function order changed")
        changed = []
        for name in names:
            if add.body(expanded, name.decode()) != add.body(candidate, name.decode()):
                changed.append(name.decode())
        need(set(changed) == {"scalar_binary", "incoming_merge_edge"}, "a different native function changed")
        save(self.output / "source-review.json", review)
        compiler = self.prepared / "inputs/stack-module-compiler"
        linker = self.prepared / "inputs/generator-session-linker"
        self.bind(compiler, COMPILER)
        self.bind(linker, LINKER)
        for label, raw, prefix, image in (
            ("expanded858", expanded, "expandedad", EXPANDED_IMAGE),
            ("forward-only-fix", forward, "expandedadd", FORWARD_IMAGE),
        ):
            stage = self.output / label
            stage.mkdir()
            (stage / "aggregate.hepta").write_bytes(raw)
            self.execute(label + "-partition", self.python(
                self.runtime / "partition.py", "--runtime", stage / "aggregate.hepta",
                "--name", "native-" + label, "--prefix", prefix, "--output", stage / "source"))
            self.execute(label + "-build", self.python(
                self.runtime / "build.py", "--manifest", stage / "source/manifest.json",
                "--source-root", stage / "source", "--compiler", compiler, "--linker", linker,
                "--output", stage / "native"))
            self.admit_build(stage, sha(raw), image)
        self.unchanged()
        save(self.output / "portable-preparation.json", {
            "status": "PASS_PORTABLE_PREPARATION_ONLY", "source_sha256": SOURCE, "native_sha256": IMAGE,
            "prepared_fixed_cold_builds": 2, "fresh_counterexample_parent_cold_builds": 2,
            "functions_per_image": 858, "objects_per_image": 16,
            "runtime_executed": False, "Oracle_executed": False, "input_pins": self.inputs,
        })
        return one, two

    def mixed_command(self, build, label, level):
        command = [str(self.args.oracle_python), "-I", "-B",
                   str(self.runtime / "unified_autograd/mixed_gradients.py"),
                   "--repository", str(self.repo), "--build", str(build),
                   "--parent-source", str(self.prepared / "parent854/aggregate.hepta"),
                   "--install-report", str(self.args.install_report),
                   "--output", str(self.output / label)]
        if level > 0:
            command += ["--f32-add-projector", str(self.runtime / "opt_in_f32_add_bits/project.py")]
        if level > 1:
            command += ["--f32-incoming-projector", str(self.runtime / "opt_in_f32_incoming_bits/project.py")]
        return command

    def run_runtime(self):
        need(self.args.oracle_python.is_file(), "the installed Oracle Python executable is required")
        install_raw = self.bind(self.args.install_report)
        plans = [
            ("reproduced-forward-failure",
             self.mixed_command(self.output / "expanded858/native", "reproduced-forward-failure", 0), 1),
            ("reproduced-backward-failure",
             self.mixed_command(self.output / "forward-only-fix/native", "reproduced-backward-failure", 1), 1),
            ("mixed", self.mixed_command(self.prepared / "candidate/native", "mixed", 2), 0),
            ("add", [str(self.args.oracle_python), "-I", "-B",
                     str(self.runtime / "opt_in_f32_add_bits/qualify.py"),
                     "--repository", str(self.repo), "--build", str(self.prepared / "candidate/native"),
                     "--parent-build", str(self.output / "expanded858/native"),
                     "--parent-source", str(self.output / "expanded858/aggregate.hepta"),
                     "--incoming-projector", str(self.runtime / "opt_in_f32_incoming_bits/project.py"),
                     "--install-report", str(self.args.install_report), "--output", str(self.output / "add")], 0),
        ]
        packager = load(self.runtime / "unified_autograd/mixed_evidence.py", "f32_ci_evidence")
        for label, command, expected_exit in plans:
            record = self.execute(label, command, expected_exit)
            record.update(install_report_sha256=sha(install_raw), fresh_execution_after_restart=True,
                          pre_restart_evidence_retained=False)
            destination = self.output / label
            need(destination.is_dir(), "the unmodified qualifier did not produce its output directory")
            save(destination / "execution-command.json", record)
            for stream in ("stdout", "stderr"):
                raw = (self.output / "processes" / (label + "." + stream)).read_bytes()
                with (destination / ("outer-process." + stream)).open("xb") as target:
                    target.write(raw)
            if expected_exit:
                forward = label == "reproduced-forward-failure"
                build_name = "expanded858" if forward else "forward-only-fix"
                packager.failure_check(
                    json.loads((destination / "failure.json").read_bytes()),
                    json.loads((destination / "failure-context.json").read_bytes()),
                    json.loads((self.output / build_name / "native/build.json").read_bytes()), forward)
                record["status"] = "EXPECTED_COUNTEREXAMPLE_REPRODUCED"
            else:
                result = json.loads((destination / "qualification.json").read_bytes())
                need(result["status"] == "SCOPED_PASS", "the complete original qualifier must pass")
                record["status"] = "SCOPED_PASS"
            self.runtime_runs.append(record)
        need(len(self.runtime_runs) == 4, "all four executions are mandatory")
        self.unchanged()
        save(self.output / "fresh-executions.json", {
            "schema": "heptatorch.f32-bits-fresh-execution-driver.v1", "status": "PASS_FRESH_EXECUTION",
            "runs": self.runtime_runs, "fresh_execution_after_restart": True,
            "pre_restart_evidence_retained": False, "source_sha256": SOURCE, "native_sha256": IMAGE,
        })
        # These driver and process receipts become regular members of the raw
        # evidence archive without modifying any frozen qualifier or comparator.
        retained = self.output / "mixed/portable-driver"
        retained.mkdir()
        for path in (Path(__file__).resolve(), self.output / "fresh-executions.json",
                     self.output / "portable-preparation.json", self.prepared / "preparation.json"):
            with (retained / path.name).open("xb") as stream:
                stream.write(path.read_bytes())
        save(retained / "processes.json", self.processes)
        logs = retained / "process-logs"
        logs.mkdir()
        for path in sorted((self.output / "processes").iterdir()):
            need(path.is_file() and not path.is_symlink(), "a regular process receipt is required")
            with (logs / path.name).open("xb") as stream:
                stream.write(path.read_bytes())
        prepare_logs = retained / "prepare-logs"
        prepare_logs.mkdir()
        preparation = json.loads((self.prepared / "preparation.json").read_bytes())
        for process in preparation["processes"]:
            for kind in ("stdout", "stderr"):
                path = self.prepared / (process["stage"] + "." + kind)
                raw = self.bind(path, process[kind + "_sha256"])
                with (prepare_logs / path.name).open("xb") as stream:
                    stream.write(raw)
        self.execute("archive", self.python(
            self.runtime / "unified_autograd/mixed_evidence.py", "archive",
            "--build1", self.prepared / "candidate", "--build2", self.prepared / "second",
            "--mixed", self.output / "mixed", "--add", self.output / "add",
            "--parent", self.output / "expanded858", "--add-build", self.output / "forward-only-fix",
            "--forward-failure", self.output / "reproduced-forward-failure",
            "--backward-failure", self.output / "reproduced-backward-failure",
            "--recovery-record", self.runtime / "unified_autograd/RECOVERY_20261204.md",
            "--source-review", self.output / "source-review.json", "--output", self.output / "retained"))
        self.execute("archive-readback", self.python(
            self.runtime / "unified_autograd/mixed_evidence.py", "verify", self.output / "retained"))
        self.unchanged()
        readback = json.loads((self.output / "retained/verification.json").read_bytes())
        need(readback["status"] == "PASS_RETAINED_EVIDENCE", "the complete raw archive must independently read back")
        final = {
            "schema": "heptatorch.f32-bits-portable-ci.v1", "status": "PASS_FRESH_FOUR_RUNS",
            "source_sha256": SOURCE, "native_sha256": IMAGE, "functions": 858, "units": 16,
            "executions": self.runtime_runs, "mixed_cases": 950, "retained_cases": 50,
            "retained_backward_rounds": 150, "add_cases": 686, "frames": 32938,
            "archive_sha256": readback["archive_sha256"], "archive": str(self.output / "retained/evidence.tar.xz"),
            "fresh_execution_after_restart": True, "pre_restart_archive_retained": False,
            "frozen_qualifiers_unchanged": True, "all_inputs_unchanged": True,
            "default_runtime_changed": False, "canonical_credit": False, "full_pytorch_rewrite_complete": False,
        }
        save(self.output / "qualification.json", final)
        print(json.dumps(final, sort_keys=True), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared-runtime", type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--oracle-python", type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--install-report", type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--output", type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--repository", type=lambda value: Path(value).absolute(), default=HERE.parents[2])
    args = parser.parse_args()
    driver = Driver(args)
    try:
        driver.prepare()
        driver.run_runtime()
    except Exception as error:
        save(args.output / "failure.json", {
            "status": "FAIL", "error_type": type(error).__name__, "error": str(error),
            "traceback": traceback.format_exc(), "processes": driver.processes,
            "runtime_executions_completed": len(driver.runtime_runs),
            "pre_restart_archive_retained": False, "default_runtime_changed": False,
        })
        raise


if __name__ == "__main__":
    main()
