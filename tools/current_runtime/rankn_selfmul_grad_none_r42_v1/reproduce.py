"""Cold-build and qualify the cumulative native self-multiply gradient state."""

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time
import traceback


PACKAGE = Path("tools/current_runtime/rankn_selfmul_grad_none_r42_v1")
PARENT = Path("tools/current_runtime/rankn_error_grad_r41_v2")
V24 = Path("tools/current_runtime/rankn_leaf_selfmul_r41_v1")
PARENT_IMAGE = "5d75eeff6dd88fabc25b2bf68b72024a59e852f9c170494721a95122543f2592"
CANDIDATE_IMAGE = "44f85bdfef50ba0cb8015b286caeb0e7038b2c7f6c01bbae3fbc5caf3ffb2e40"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def read(path):
    return json.loads(path.read_text())


def save(path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")
    os.replace(temporary, path)


def direct(path):
    path = path.absolute()
    require(".." not in path.parts and not any(part.is_symlink() for part in (path, *path.parents)),
            "direct non-symlink paths required")
    return path


class Entry:
    def __init__(self, args):
        self.repository = direct(args.repository)
        self.output = direct(args.output)
        self.timeout = args.timeout
        require(self.repository.is_dir() and not self.output.exists() and self.output.parent.is_dir(),
                "existing repository/output parent and absent output required")
        self.output.mkdir(mode=0o700)
        self.report = {"schema": "heptatorch.selfmul-gradient-state.end-to-end.r42.v1",
                       "status": "RUNNING", "phases": [], "full_pytorch_rewrite_complete": False,
                       "default_runtime_promoted": False, "current_torch_execution": False}
        self.inputs = {}
        for directory in (self.repository / PACKAGE, self.repository / "bindings/python/heptatorch",
                          self.repository / "tests/python_grad_assignment_r42_v1"):
            for path in sorted(directory.iterdir()):
                if path.suffix in (".py", ".hepta"):
                    self.inputs[str(path)] = pin(direct(path))
        self.publish()

    def publish(self):
        save(self.output / "report.json", self.report)

    def phase(self, name, arguments, *, expected_exit=0, environment=None):
        directory = self.output / "phases" / name
        directory.mkdir(parents=True, exist_ok=False)
        argv = [sys.executable, "-I", "-S", "-B", *map(str, arguments)]
        row = {"name": name, "argv": argv, "expected_exit": expected_exit,
               "status": "RUNNING", "environment": environment or {}, "automatic_retry": False}
        self.report["phases"].append(row)
        self.publish()
        print(json.dumps({"phase": name, "status": "RUNNING"}), flush=True)
        started = time.monotonic()
        process = None
        try:
            with (directory / "stdout.bin").open("xb") as stdout, (directory / "stderr.bin").open("xb") as stderr:
                process = subprocess.Popen(argv, cwd=self.repository, stdin=subprocess.DEVNULL,
                                           stdout=stdout, stderr=stderr, start_new_session=True,
                                           env=os.environ | (environment or {}))
                row["pid"] = process.pid
                try:
                    row["exit_code"] = process.wait(timeout=self.timeout)
                except BaseException:
                    try:
                        os.killpg(process.pid, signal.SIGTERM)
                    except ProcessLookupError:
                        pass
                    try:
                        process.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        os.killpg(process.pid, signal.SIGKILL)
                        process.wait()
                    raise
            row["streams"] = {name: pin(directory / name) for name in ("stdout.bin", "stderr.bin")}
            require(row["exit_code"] == expected_exit, "unexpected process exit in " + name)
            row["status"] = "PASS"
        except BaseException as error:
            row["status"] = "FAIL"
            row["error"] = {"type": type(error).__name__, "message": str(error)}
            raise
        finally:
            row["seconds"] = round(time.monotonic() - started, 6)
            row["process_stopped"] = process is not None and process.poll() is not None
            save(directory / "process.json", row)
            self.publish()
            print(json.dumps({"phase": name, "status": row["status"]}), flush=True)
        return directory

    def build(self, name, source, baseline, expected):
        destination = self.output / name
        self.phase(name, [source / "tools/current_runtime/build.py",
                         "--manifest", source / "tools/current_runtime/source/manifest.json",
                         "--source-root", source / "tools/current_runtime/source",
                         "--compiler", baseline / "toolchain/stack-module-compiler",
                         "--linker", baseline / "toolchain/stack-linker-session", "--output", destination])
        build = read(destination / "build.json")
        require(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["objects_reused"] is False
                and len(build["units"]) == 42 and len(build["processes"]) == 43
                and build["all_inputs_unchanged"] is True and build["link_exit"] == 0
                and build["native_sha256"] == expected and pin(destination / "heptatorch")["sha256"] == expected,
                "all 42 original compilations and one link must produce the fixed native image")
        self.report[name] = {"report": pin(destination / "build.json"),
                             "image": pin(destination / "heptatorch"), "cold_processes": 43}
        return destination / "heptatorch"

    def run(self, args):
        if args.baseline is None:
            baseline = self.output / "baseline-v24"
            self.phase("complete-v24-baseline", [self.repository / V24 / "reproduce.py",
                       "--repository", self.repository, "--output", baseline, "--timeout", str(args.timeout),
                       "--supervisor-children", args.supervisor_children])
        else:
            baseline = direct(args.baseline)
            require(not baseline.is_relative_to(self.output) and not self.output.is_relative_to(baseline),
                    "supplied qualified baseline must be disjoint from the new output")
        original = read(baseline / "report.json")
        require(original["status"] == "PASS" and len(original["phases"]) == 36
                and all(row["status"] == "PASS" for row in original["phases"]),
                "complete 36-phase V24 baseline required; full identity validation also runs before replay")
        require(pin(baseline / "toolchain/stack-module-compiler")["sha256"] == COMPILER
                and pin(baseline / "toolchain/stack-linker-session")["sha256"] == LINKER,
                "original native compiler and linker identities required")
        self.report["baseline"] = {"path": str(baseline), "report": pin(baseline / "report.json"),
                                   "executed_in_this_entry": args.baseline is None}
        parent_source, candidate_source = self.output / "source-v25r2", self.output / "source"
        self.phase("apply-v25r2", [self.repository / PARENT / "apply.py", "--basis", baseline / "source",
                                  "--output", parent_source])
        self.phase("apply-retained-query", [self.repository / PACKAGE / "apply.py", "--basis", parent_source,
                                           "--output", candidate_source])
        applied = read(candidate_source / "apply-report.json")
        require(applied["status"] == "PASS_SOURCE_ONLY" and applied["changed_functions"] == ["retained_query"]
                and applied["complete_source_inverse_files"] == 46 and applied["complete_runtime_inverse"] is True
                and applied["module_dependencies_unchanged"] is True and applied["external_calls"] == 32088,
                "complete source inverse and original compiler budgets required")
        parent = self.build("native-v25r2", parent_source, baseline, PARENT_IMAGE)
        candidate = self.build("native", candidate_source, baseline, CANDIDATE_IMAGE)
        client = baseline / "client"
        for name, binary, digest, expected_exit, expected_passes in (
                ("parent-state16", parent, PARENT_IMAGE, 2, 0),
                ("candidate-state16", candidate, CANDIDATE_IMAGE, 0, 16)):
            destination = self.output / name
            self.phase(name, [self.repository / PACKAGE / "run.py", "--client", client,
                             "--binary", binary, "--expected-image-sha256", digest, "--output", destination],
                       expected_exit=expected_exit)
            report = read(destination / "report.json")
            require(report["cases"] == 16 and report["passed"] == expected_passes
                    and report["failed"] == 16 - expected_passes and report["complete_population"] is True
                    and report["image"]["sha256"] == digest
                    and all(row["lifetime"]["status"] == "PASS" and row["wire_replay"] is True for row in report["results"]),
                    "complete fixed gradient-state population and all lifetime/replay checks required")
            if expected_exit:
                require(report["status"] == "FAILURES_PRESERVED"
                        and all(row["error"]["native_status"] == 7 for row in report["results"]),
                        "preserve the exact original retained-query refusal in every parent case")
            else:
                require(report["status"] == "PASS", "candidate gradient-state qualification required")
            self.report[name] = {key: report[key] for key in ("status", "cases", "passed", "failed", "image")}
        self.phase("error16", [self.repository / "tools/current_runtime/rankn_error_grad_r41_v1/native.py",
                              "--client", client, "--binary", candidate,
                              "--expected-image-sha256", CANDIDATE_IMAGE, "--output", self.output / "error16"])
        errors = read(self.output / "error16/report.json")
        require(errors["status"] == "PASS" and errors["cases"] == errors["passed"] == 16
                and errors["lifetime_passed"] == errors["wire_replay_passed"] == 16
                and errors["semantic_differences"] == 0 and errors["image"]["sha256"] == CANDIDATE_IMAGE,
                "unchanged frozen actual-Torch error observations required")
        self.report["error16"] = {key: errors[key] for key in ("status", "cases", "passed", "semantic_differences")}
        self.phase("complete-original-wire-replay", [self.repository / PACKAGE / "replay_baseline.py",
                   "--baseline", baseline, "--binary", candidate, "--expected-image-sha256", CANDIDATE_IMAGE,
                   "--output", self.output / "wire-replay"])
        replay = read(self.output / "wire-replay/report.json")
        require(replay["status"] == "PASS" and replay["counts"]["passed_sessions"] == 2457
                and replay["counts"]["complete_population"] is True
                and replay["all_selected_baseline_inputs_unchanged"] is True,
                "all 2457 original native sessions must remain byte-for-byte equal")
        self.report["original_wire_replay"] = replay["counts"]
        tests = self.phase("live-client35", ["-m", "unittest", "discover", "-s",
                           self.repository / "tests/python_grad_assignment_r42_v1", "-p", "test_*.py", "-v"],
                           environment={"HEPTATORCH_GRAD_TEST_BINARY": str(candidate),
                                        "HEPTATORCH_GRAD_TEST_SHA256": CANDIDATE_IMAGE})
        result = (tests / "stderr.bin").read_text()
        require(re.search(r"\nRan 35 tests in [0-9.]+s\n\nOK\n\Z", result) is not None,
                "all 35 live-client tests must execute and pass without skips")
        self.report["live_client"] = {"tests": 35, "mocked_transport_tests": 18, "native_tests": 17,
                                      "native_selfmul_rank_subcases": 16, "skipped": 0}
        require(all(pin(Path(path)) == expected for path, expected in self.inputs.items()),
                "all accepted new source, runner, test and live client bytes unchanged")
        self.report.update(status="PASS", source_apply=pin(candidate_source / "apply-report.json"),
                           accepted_inputs=self.inputs, all_accepted_inputs_unchanged=True,
                           candidate_image=pin(candidate), native_compilations=84, native_links=2,
                           external_calls=32088, external_call_limit=32768,
                           paired_client=pin(client / "client-index.json"),
                           deterministic_wire_replay_is_not_an_independent_mathematical_oracle=True)
        self.publish()


def main():
    require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
            "run with unoptimized python3 -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--timeout", type=float, default=1800)
    parser.add_argument("--supervisor-children", choices=("native", "proc-stat"), default="native")
    args = parser.parse_args()
    require(math.isfinite(args.timeout) and args.timeout > 0, "finite positive phase timeout required")
    entry = Entry(args)
    try:
        entry.run(args)
    except BaseException as error:
        entry.report.update(status="FAILURES_PRESERVED", error={"type": type(error).__name__,
                            "message": str(error), "traceback": traceback.format_exc()})
        entry.publish()
        print(json.dumps({"status": entry.report["status"], "error": entry.report["error"]}), flush=True)
        return 130 if isinstance(error, KeyboardInterrupt) else 2
    print(json.dumps({"status": "PASS", "candidate_image": entry.report["candidate_image"],
                      "phases": len(entry.report["phases"])}), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
