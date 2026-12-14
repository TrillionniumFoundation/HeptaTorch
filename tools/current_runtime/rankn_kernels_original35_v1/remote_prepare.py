#!/usr/bin/env python3
"""Build twice, restore exact reference custody, then execute complete admission.

Every phase writes independent output and preserves its failure. The two builds
are real cold compiler/linker runs. Historical numerical results are never used
as the qualification result for the frozen1466 image.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import fcntl
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
SOURCE = "d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180"
IMAGE = "aecf086a4ea89c4fc0f256f60639f2b5bd610dc9bf37122f7fb0e6ecd58096c0"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError("original35 remote preparation: " + message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "source-repository", "predecessor", "work", "compiler", "linker", "wheel", "library",
                 "torch-python", "oracle-lock", "tool-build", "stack-build", "local-build-identities"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-tool-build-sha256", required=True)
    parser.add_argument("--predecessor-custody", type=Path)
    parser.add_argument("--expected-predecessor-custody-sha256")
    parser.add_argument("--run-after-prepare", action="store_true")
    args = parser.parse_args()
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and not sys.flags.optimize, "unoptimized CPython3.12 -I -S -B")
    repository, predecessor = args.repository.resolve(strict=True), args.predecessor.resolve(strict=True)
    work = args.work.absolute()
    need(work.resolve() == work and not work.exists(), "fresh independent preparation work directory")
    need(not work.is_relative_to(repository) and not repository.is_relative_to(work)
         and not work.is_relative_to(predecessor) and not predecessor.is_relative_to(work), "independent writable output")
    work.mkdir(parents=True)
    profile = json.loads(args.local_build_identities.read_bytes())
    need(profile["source_sha256"] == SOURCE and profile["native_sha256"] == IMAGE
         and profile["functions"] == 1466 and len(profile["units"]) == 28, "frozen local complete build identity")
    prepared = work / "original35-prepared"
    old_repo = args.source_repository.resolve(strict=True)
    core = [sys.executable, "-I", "-S", "-B"]
    report = dict(schema="heptatorch.rankn1466-original35.remote-preparation-and-run.v1",
        status="RUNNING", source_sha256=SOURCE, native_sha256=IMAGE, phases={},
        historical_numeric_result_transferred=False, original35_qualified=False, F64_qualified=False)

    def save():
        (work / "controller.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")

    def execute(name, command, timeout):
        directory = work / (name + "-execution")
        directory.mkdir()
        command = [str(value) for value in command]
        started = time.time_ns()
        (directory / "argv.json").write_text(json.dumps(command, indent=2) + "\n")
        error = None
        code = None
        with (directory / "stdout").open("xb") as stdout, (directory / "stderr").open("xb") as stderr:
            try:
                result = subprocess.run(command, cwd=repository, stdout=stdout, stderr=stderr, timeout=timeout)
                code = result.returncode
            except BaseException:
                error = traceback.format_exc()
        row = dict(argv=command, exit_code=code, error=error, start_ns=started, finish_ns=time.time_ns(),
                   stdout_path=str(directory / "stdout"), stderr_path=str(directory / "stderr"))
        for stream in ("stdout", "stderr"):
            raw = (directory / stream).read_bytes()
            row[stream + "_bytes"] = len(raw)
            row[stream + "_sha256"] = sha(raw)
        (directory / "process.json").write_text(json.dumps(row, sort_keys=True, indent=2) + "\n")
        return row

    code = 1
    try:
        save()
        build = repository / "tools/current_runtime/rankn_current/build.py"
        jobs = {
            "reference-restoration": core + [HERE / "stage_recovered.py", "--predecessor", predecessor,
                "--output", prepared, "--wheel", args.wheel, "--library", args.library],
        }
        for index in (1, 2):
            jobs["cold-" + str(index)] = core + [build, "--profile", "kernels1466", "--repo-root", repository,
                "--compiler", args.compiler, "--linker", args.linker, "--output", work / ("cold-" + str(index))]
        with ThreadPoolExecutor(max_workers=3) as pool:
            pending = {pool.submit(execute, name, command, 3600): name for name, command in jobs.items()}
            for future in as_completed(pending):
                name = pending[future]
                report["phases"][name] = future.result()
                save()
                print(json.dumps(dict(phase=name, exit_code=report["phases"][name]["exit_code"])), flush=True)
        need(all(row["exit_code"] == 0 and row["error"] is None and row["stderr_bytes"] == 0
                 for row in report["phases"].values()), "both cold builds and full restoration must actually pass")
        builds = []
        for index in (1, 2):
            root = work / ("cold-" + str(index)) / "native"
            built = json.loads((root / "build.json").read_bytes())
            need(built["status"] == "PASS_NATIVE_BUILD_ONLY" and built["source_sha256"] == SOURCE
                 and built["native_sha256"] == IMAGE and built["functions"] == 1466
                 and built["units"] == profile["units"], "remote objects exactly equal frozen local objects")
            builds.append(root)
        command = core + [HERE / "prepare.py", "--predecessor", predecessor, "--output", prepared,
            "--candidate-repository", repository, "--source-repository", old_repo,
            "--first-build", builds[0], "--second-build", builds[1],
            "--source-manifest", work / "cold-1/source/manifest.json"]
        if args.predecessor_custody is not None:
            need(args.expected_predecessor_custody_sha256 is not None, "explicit predecessor custody identity")
            command += ["--predecessor-custody", args.predecessor_custody,
                        "--expected-predecessor-custody-sha256", args.expected_predecessor_custody_sha256]
        else:
            need(args.expected_predecessor_custody_sha256 is None, "custody digest requires its manifest")
        report["phases"]["complete-source-preparation"] = execute("complete-source-preparation", command, 3600)
        save()
        row = report["phases"]["complete-source-preparation"]
        need(row["exit_code"] == 0 and row["error"] is None and row["stderr_bytes"] == 0,
             "complete source, all206 observers and all12570 references must be admitted")
        preparation_raw = (prepared / "rankn-preparation.json").read_bytes()
        preparation = json.loads(preparation_raw)
        need(preparation["status"] == "PASS_PREPARED_1466_ORIGINAL206_SOURCE_ONLY", "actual complete preparation result")
        report.update(status="PASS_COMPLETE_PREPARATION_ONLY", preparation_sha256=sha(preparation_raw))
        save()
        print(json.dumps(dict(status=report["status"], preparation_sha256=report["preparation_sha256"])), flush=True)
        if args.run_after_prepare:
            with args.oracle_lock.open("a+b") as handle:
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                report["oracle_lock_free_before_native_launch"] = True
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
            command = core + [HERE / "run.py", "--prepared", prepared, "--source-repository", old_repo,
                "--torch-python", args.torch_python, "--oracle-lock", args.oracle_lock,
                "--tool-build", args.tool_build, "--stack-build", args.stack_build,
                "--expected-preparation-sha256", sha(preparation_raw),
                "--expected-tool-build-sha256", args.expected_tool_build_sha256,
                "--output", work / "actual-complete-execution"]
            report["status"] = "RUNNING_COMPLETE_ORIGINAL35_AND_F64"
            save()
            print(json.dumps(dict(status=report["status"])), flush=True)
            row = execute("complete-native-controller", command, 64800)
            report["phases"]["complete-native-controller"] = row
            save()
            need(row["exit_code"] == 0 and row["error"] is None and row["stderr_bytes"] == 0,
                 "all actual unchanged source, F64, original35, ownership and resource gates")
            native_raw = (work / "actual-complete-execution/report.json").read_bytes()
            native = json.loads(native_raw)
            need(native["status"] == "PASS_ACTUAL_1466_ORIGINAL35_AND_F64", "actual full unchanged-controller result")
            report.update(status=native["status"], actual_execution_sha256=sha(native_raw),
                          original35_qualified=True, F64_qualified=True)
        code = 0
    except BaseException:
        report.update(status="FAIL_COMPLETE_PREPARATION_OR_EXECUTION", error=traceback.format_exc())
        traceback.print_exc()
    finally:
        save()
        print(json.dumps({key: report[key] for key in ("status", "original35_qualified", "F64_qualified")}), flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
