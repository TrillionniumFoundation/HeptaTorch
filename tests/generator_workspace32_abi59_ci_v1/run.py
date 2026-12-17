#!/usr/bin/env python3
"""Execute fresh workspace32 cold tools, the strict pair reader and original ABI59."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import signal
import stat
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRODUCER = ROOT / "tools/current_runtime/generator_abi_workspace32_v2/build.py"
PAIR = HERE / "pair.py"
ABI59 = ROOT / "tests/generator_abi_workspace32_v1/run.py"
WORKFLOW = ROOT / ".github/workflows/hia-generator-workspace32-abi59.yml"
SOURCE = "d4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53"
IMAGE = "56f847253bbac1256714b503accb8465f25021ba073bf3b0d74aa45a2861c39d"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
PINS = {
    "tools/current_runtime/generator_abi_workspace32_v2/build.py":
        "a2579f922e145cdf24ce9a00e3783279855538737df0f134021ec70c5817d440",
    "tools/current_runtime/generator_abi_workspace32_v2/source.py":
        "384e11dbe859d03adaad2f5dd3148274a3b5099b3ce91d272aef668011d8a7da",
    "tests/generator_workspace32_abi59_ci_v1/pair.py":
        "fd6abb7d7f268491914ee202147f4d4fbce9458e677b04abc8569d6547cf0845",
    "tests/generator_workspace32_abi59_ci_v1/basis/original-pair.py":
        "1ed39e618b2cfeb1e263416a72792c503c3d1431973de857266cef590a24cd15",
    "tests/generator_workspace32_abi59_ci_v1/pair-edits.json":
        "be8fbce69224c643c43e202fbad6d7976298cdf7c44b667a925a6c73b54c496b",
    "tests/generator_workspace32_abi59_ci_v1/derived-original-pair.py":
        "da71786a59b460ad2c7e8d85d93e78e1f661d3dcc584140a79a7f77038fa1837",
    "validation/current-generator131-source/complete.tar.xz":
        "08a61e25450142adcdcd9741ea298d2bcbfd9063fa195c2d824574217e394e88",
}


def need(value, message):
    if not value:
        raise ValueError(message)


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    temporary = path.with_name(path.name + ".tmp")
    with temporary.open("wb") as stream:
        stream.write(data)
    temporary.replace(path)


def identity(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary single-link complete file: " + str(path))
    digest = hashlib.sha256()
    count = 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
            count += len(block)
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, field) == getattr(after, field) for field in fields)
         and count == before.st_size, "whole file stable during read: " + str(path))
    return dict(bytes=count, sha256=digest.hexdigest(), mode=stat.S_IMODE(after.st_mode),
                physical={field: getattr(after, field) for field in fields})


def inventory(root):
    rows = {}
    for directory, directories, filenames in os.walk(root, followlinks=False):
        directories[:] = sorted(name for name in directories if name != ".git")
        for name in directories:
            need(not (Path(directory) / name).is_symlink(), "ordinary source directory")
        for name in sorted(filenames):
            if name == ".git":
                continue
            path = Path(directory) / name
            rows[str(path.relative_to(root))] = identity(path)
    return dict(sorted(rows.items()))


def check_sources():
    for relative, expected in PINS.items():
        need(identity(ROOT / relative)["sha256"] == expected,
             "whole fixed source: " + relative)
    raw = ABI59.read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    need(len(raw) == 10365 and blob == "dc9da2938c08879af38191e289ff21c0d0d49cbd",
         "complete actually exercised original59 runner")
    need(WORKFLOW.is_file(), "this independent workflow is present")


def plan(output, upstream):
    flags = [sys.executable, "-I", "-S", "-B"]
    stack = output / "toolchain/hepta-stack-budget"
    image16 = output / "linker-image16/generator-session-linker-image16"
    application = output / "common2711-build"
    stages = []

    def add(name, script, arguments=(), timeout=600):
        stages.append(dict(name=name, argv=[*flags, str(script), *map(str, arguments)],
                           timeout_seconds=timeout, cwd=str(ROOT)))

    add("strict-pair-python-source-preflight", PAIR, ["--help"])
    add("restore-fixed2662-source-capsule",
        ROOT / "artifacts/current_runtime/unified_sqrt_l9_2662_v1/restore.py",
        ["--output", output / "parent2662"])
    add("restore-fixed2547-donor-capsule",
        ROOT / "artifacts/current_runtime/common2671_gate_inputs_v1/restore.py",
        ["--output", output / "inputs2671"])
    donor2547 = output / "inputs2671/donor2547/aggregate.hepta"
    add("compose-source2553", ROOT / "tools/ci/common2699_full_gates_v1/donor.py",
        ["--parent", donor2547, "--output", output / "donor2553"])
    add("compose-source2671", ROOT / "tools/current_runtime/unified_isfinite_logical_not_v1/build.py",
        ["--parent", output / "parent2662/runtime/aggregate.hepta",
         "--donor-parent", donor2547, "--source-only", "--output", output / "source2671"])
    add("compose-source2678", ROOT / "tools/current_runtime/unified_typed_classify_v1/build.py",
        ["--parent", output / "source2671/aggregate.hepta",
         "--donor-parent", output / "donor2553/aggregate.hepta",
         "--source-only", "--output", output / "source2678"])
    add("compose-source2699", ROOT / "tools/current_runtime/rankn_retained_leaf_layout_v1/build.py",
        ["--parent", output / "source2678/aggregate.hepta",
         "--source-only", "--output", output / "source2699"])
    add("bootstrap-fixed-native-toolchain", ROOT / "tools/current_runtime/rankn_toolchain/bootstrap.py",
        ["--upstream", upstream, "--output", output / "toolchain"], 3600)
    add("cold-image16-entropy-linker", ROOT / "tools/current_runtime/linker_image16_v1/build.py",
        ["--upstream", upstream, "--stack-build", stack, "--output", output / "linker-image16"], 1200)
    add("cold-common2711-via-public-cli", ROOT / "tools/runtime_cli/build.py",
        ["--profile", "common2711", "--parent", output / "source2699/aggregate.hepta",
         "--compiler", stack / "native/stack-module-compiler", "--linker-image16", image16,
         "--output", application], 2100)
    for label in ("first", "second"):
        add("cold-workspace32-" + label, PRODUCER,
            ["--upstream", upstream, "--stack-build", stack,
             "--support-root", ROOT, "--output", output / ("abi-" + label)], 1800)
    pair_arguments = [
        "--first", output / "abi-first", "--second", output / "abi-second",
        "--producer", PRODUCER, "--upstream", upstream, "--stack", stack, "--support", ROOT]
    add("strict-pair-before", PAIR,
        [*pair_arguments, "--output", output / "pair-before.json"], 600)
    add("execute-original59", ABI59,
        ["--repository", ROOT, "--build", application / "native",
         "--stack-build", output / "abi-first", "--output", output / "original59"], 900)
    add("strict-pair-after", PAIR,
        [*pair_arguments, "--output", output / "pair-after.json"], 600)
    need(len(stages) == 15, "complete fifteen-stage native execution plan")
    return dict(schema="heptatorch.workspace32-original59.hosted-plan.v1",
                stages=stages, upstream=str(upstream), output=str(output),
                application_functions=2711, application_cold_builds=1,
                workspace32_cold_builds=2, original_ABI_case_count=59,
                source_only_ancestor_populations=[2671, 2678, 2699],
                ancestor_native_builds_claimed=False, full_Generator131_qualified=False,
                original35_qualified=False, full_pytorch_rewrite_complete=False)


def execute_stage(stage, output):
    directory = output / "processes" / stage["name"]
    directory.mkdir(parents=True, exist_ok=False)
    save(directory / "request.json", stage)
    started = time.monotonic()
    record = dict(name=stage["name"], argv=stage["argv"], cwd=stage["cwd"],
                  timeout_seconds=stage["timeout_seconds"], started=False,
                  stdout_EOF=False, stderr_EOF=False, timed_out=False, exit_code=None)
    save(directory / "process.json", record)
    process = None
    stdout, stderr = b"", b""
    try:
        process = subprocess.Popen(stage["argv"], cwd=stage["cwd"],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            start_new_session=True)
        record.update(started=True, pid=process.pid)
        save(directory / "process.json", record)
        try:
            stdout, stderr = process.communicate(timeout=stage["timeout_seconds"])
        except subprocess.TimeoutExpired:
            record["timed_out"] = True
            os.killpg(process.pid, signal.SIGKILL)
            stdout, stderr = process.communicate()
        record.update(exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)
    except BaseException:
        if process is not None and process.poll() is None:
            os.killpg(process.pid, signal.SIGKILL)
            stdout, stderr = process.communicate()
            record.update(exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)
        record["exception"] = traceback.format_exc()
        raise
    finally:
        (directory / "stdout.bin").write_bytes(stdout)
        (directory / "stderr.bin").write_bytes(stderr)
        record.update(elapsed_seconds=time.monotonic() - started,
                      stdout=identity(directory / "stdout.bin"),
                      stderr=identity(directory / "stderr.bin"))
        save(directory / "process.json", record)
    if stderr:
        print(stderr.decode("utf-8", errors="replace")[-12000:], file=sys.stderr, flush=True)
    need(record["started"] and not record["timed_out"] and record["exit_code"] == 0
         and record["stdout_EOF"] and record["stderr_EOF"] and not stderr,
         "complete original stage failed; all raw streams retained: " + stage["name"])
    print(json.dumps(dict(stage=stage["name"], status="PASS_COMPLETE_ACTUAL_PROCESS",
                          pid=record["pid"], elapsed_seconds=record["elapsed_seconds"])), flush=True)
    return record


def check_result(output):
    for count in (2671, 2678, 2699):
        directory = output / ("source" + str(count))
        report = json.loads((directory / "build.json").read_bytes())
        need(report["schema"] == "heptatorch.common" + str(count) + ".build.v1"
             and report["status"] == "PASS_COMPLETE_SOURCE_ONLY" and report["functions"] == count
             and report["tools"] == {} and report["processes"] == []
             and report["native_executed"] is False, "actual original source-only ancestry")
        actual = identity(directory / "aggregate.hepta")
        need(actual["sha256"] == report["source"]["sha256"]
             and actual["bytes"] == report["source"]["bytes"], "complete original composed source")

    application = output / "common2711-build"
    native = json.loads((application / "native/build.json").read_bytes())
    need(native["schema"] == "heptatorch.complete-runtime-build.v1"
         and native["status"] == "PASS_NATIVE_BUILD_ONLY"
         and native["functions"] == native["complete_core_bodies_matched"] == 2711
         and native["units_planned"] == len(native["units"]) == 52
         and len(native["processes"]) == 53 and native["objects_reused"] is False
         and native["all_inputs_unchanged"] is True, "all52 actual cold application objects and link")
    need(identity(application / "aggregate.hepta")["sha256"] == native["source_sha256"] == SOURCE
         and identity(application / "native/heptatorch")["sha256"] == native["native_sha256"] == IMAGE
         and native["compiler_sha256"] == COMPILER and native["linker_sha256"] == LINKER,
         "whole fixed common2711 application and native tool identities")

    before = (output / "pair-before.json").read_bytes()
    after = (output / "pair-after.json").read_bytes()
    need(before == after, "entire strict pair before/after proof unchanged")
    pair = json.loads(before)
    need(pair["schema"] == "heptatorch.generator131.abi-linkers-input32-image16-workspace32.pair.v1"
         and pair["status"] == "PASS_COMPLETE_NATIVE_TOOL_COLD_PAIR"
         and pair["original_inputs"] == 422 and pair["additional_inputs"] == 3
         and pair["total_input_files"] == 425 and pair["native_processes"] == 20
         and pair["total_artifacts"] == 108 and pair["identical_nonreport_artifact_pairs"] == 53
         and pair["all_full_streams_and_source_inverses_verified"] is True
         and pair["all_inputs_and_artifacts_stable"] is True
         and pair["ABI59_qualified"] is False and pair["Generator131_qualified"] is False,
         "actual stronger complete original pair, without transferred qualification")
    expected_builds = [str(output / "abi-first"), str(output / "abi-second")]
    need([row["path"] for row in pair["builds"]] == expected_builds,
         "pair binds these two newly executed cold outputs")
    abi = json.loads((output / "original59/report.json").read_bytes())
    original = json.loads((output / "original59/original59/report.json").read_bytes())
    need(abi["status"] == "PASS_ORIGINAL59_COMMON2711_WORKSPACE32"
         and abi["source_sha256"] == SOURCE and abi["native_sha256"] == IMAGE
         and abi["original_cases"] == 59 and abi["original_objects"] == 52
         and abi["native_executed"] is True and abi["all_inputs_unchanged"] is True
         and abi["full_Generator131_qualified"] is False
         and abi["original_report"] == original
         and original["status"] == "PASS" and original["case_count"] == len(original["cases"]) == 59
         and all(row["status"] == "PASS" for row in original["cases"]),
         "complete actual original59 result from these tools and this application")
    return dict(application_source=identity(application / "aggregate.hepta"),
                application_native=identity(application / "native/heptatorch"),
                application_native_report=identity(application / "native/build.json"),
                strict_pair_before=identity(output / "pair-before.json"),
                strict_pair_after=identity(output / "pair-after.json"),
                original59=identity(output / "original59/original59/report.json"),
                ABI59_runner_report=identity(output / "original59/report.json"))


def execute(output, upstream, planned):
    output.mkdir(parents=True, exist_ok=False)
    save(output / "plan.json", planned)
    report = dict(schema="heptatorch.workspace32-original59.hosted-result.v1",
                  status="RUNNING", processes=[], full_Generator131_qualified=False,
                  original35_qualified=False, full_pytorch_rewrite_complete=False)
    save(output / "report.json", report)
    try:
        before = dict(repository=inventory(ROOT), upstream=inventory(upstream))
        save(output / "complete-source-inputs.json", before)
        save(output / "runner.json", dict(
            commit=os.environ.get("GITHUB_SHA"), run_id=os.environ.get("GITHUB_RUN_ID"),
            run_attempt=os.environ.get("GITHUB_RUN_ATTEMPT"), python=sys.version,
            executable=sys.executable, machine=platform.machine(), platform=platform.platform(),
            repository=str(ROOT), upstream=str(upstream),
            prior_local_or_hosted_success_transferred=False))
        for stage in planned["stages"]:
            report["processes"].append(execute_stage(stage, output))
            save(output / "report.json", report)
        products = check_result(output)
        check_sources()
        need(before == dict(repository=inventory(ROOT), upstream=inventory(upstream)),
             "all complete current project and upstream source bytes/modes/identities unchanged")
        report.update(status="PASS_FRESH_WORKSPACE32_STRICT_PAIR_AND_ORIGINAL59",
            application_functions=2711, application_units=52, application_native_processes=53,
            application_cold_builds=1, workspace32_cold_builds=2, original_ABI_cases=59,
            source_sha256=SOURCE, native_sha256=IMAGE, products=products,
            strict_pair_native_processes=20, strict_pair_inputs=425, strict_pair_artifacts=108,
            strict_pair_identical_artifact_pairs=53, entire_pair_before_after_identical=True,
            ABI59_qualified=True, all_complete_source_inputs_unchanged=True,
            ancestor_source_only=True, ancestor_native_builds_claimed=False,
            previous_failed_execution_reclassified=False)
    except BaseException:
        report.update(status="FAIL_ACTUAL_WORKSPACE32_ATTEMPT_RETAINED",
                      traceback=traceback.format_exc(), original_outputs_deleted=False)
        raise
    finally:
        save(output / "report.json", report)
    print(json.dumps({key: report[key] for key in
        ("status", "application_functions", "workspace32_cold_builds", "original_ABI_cases",
         "ABI59_qualified", "full_Generator131_qualified")}, sort_keys=True), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--plan", action="store_true")
    modes.add_argument("--execute", action="store_true")
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.platform == "linux" and platform.machine() == "x86_64",
         "actual Linux x86_64 CPython3.12 -I -S -B with assertions")
    upstream = args.upstream.resolve(strict=True)
    output = args.output.absolute()
    need(output.resolve() == output and not os.path.lexists(output)
         and not output.is_relative_to(ROOT) and not output.is_relative_to(upstream),
         "fresh ordinary output outside both immutable source checkouts")
    check_sources()
    planned = plan(output, upstream)
    if args.plan:
        print(json.dumps(planned, sort_keys=True, indent=2))
    else:
        execute(output, upstream, planned)


if __name__ == "__main__":
    main()
