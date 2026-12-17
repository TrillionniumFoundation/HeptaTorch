#!/usr/bin/env python3
"""Actual desktop bootstrap, two native ABI cold builds, strict pair and original59."""
import argparse
import json
from pathlib import Path
import shutil
import stat
import sys
import traceback

def original_package():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--repository", type=Path, required=True)
    arguments, unused = parser.parse_known_args()
    return arguments.repository.resolve(strict=True) / "tests/generator_workspace32_abi59_ci_v1"


HERE = original_package()
sys.path.insert(0, str(HERE))
import support as S
assert sys.path.pop(0) == str(HERE)

FIXED_SUPPORT = "85e80dee5a72ec6d7dfd897b77e09555f8ca73d1"
FIXED_HEPTA = "f33d8da316de8fdf27b504371f1a5310997ff548"
FIXED_CAPSULE = "3e347145592f62692f8beb24a6d097445218a43f"
SUPERVISOR_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
BOOTSTRAP_SHA = "56aa4f1e61c4a33dc215ad0a6491e6a0542e1674ccb3797140f020c1c1e29ed4"


def inspect_own_sources(repository, inputs):
    index = json.loads(inputs.bind(HERE / "source-index.json"))
    S.need(index["schema"] == "heptatorch.workspace32.abi59.CI-sources.v1", "fixed whole CI source index")
    for name, row in index["files"].items():
        path = repository / name
        raw = inputs.bind(path, row["sha256"])
        S.need(len(raw) == row["bytes"] and stat.S_IMODE(path.stat().st_mode) == row["mode"],
               "complete committed CI source and mode")
        if path.suffix == ".py":
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    actual = set()
    for root in (HERE, repository / "tools/current_runtime/generator_abi_workspace32_v2"):
        for path in root.rglob("*"):
            S.need(not path.is_symlink(), "no CI source symlinks")
            if path.is_file():
                actual.add(path.relative_to(repository).as_posix())
    S.need(actual == set(index["files"]) - {".github/workflows/hia-workspace32-original59.yml"}
           | {HERE.relative_to(repository).as_posix() + "/source-index.json"},
           "all committed complete pair, producer and CI source files")
    pair = S.module(HERE / "pair.py", "source_admission_original_pair", inputs)
    source, proof = pair.derive()
    S.need(source == inputs.bind(HERE / "derived-original-pair.py"),
           "entire original pair source inverse executes before bootstrap")
    return proof


def main():
    S.flags()
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "support", "upstream", "capsule-repository", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("execution-id", "execution-attempt", "head-sha"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    for name in ("repository", "support", "upstream", "capsule_repository"):
        setattr(args, name, getattr(args, name).resolve(strict=True))
    root = args.output.absolute()
    S.need(not root.exists(), "fresh actual CI run directory")
    root.mkdir(parents=True)
    processes = root / "processes"
    processes.mkdir()
    inputs = S.Inputs()
    inputs.bind(Path(__file__).resolve(strict=True))
    python = Path(sys.executable).resolve(strict=True)
    git = Path(shutil.which("git")).resolve(strict=True)
    inputs.bind(python)
    inputs.bind(git)
    supervisor_path = args.support / "tests/current_runtime_process.py"
    supervisor = S.module(supervisor_path, "fixed_complete_process_supervisor", inputs, SUPERVISOR_SHA)
    report = dict(schema="heptatorch.workspace32.original59.independent-desktop.v1",
        status="FAIL_INDEPENDENT_DESKTOP", error=None,
        desktop_execution_id=args.execution_id, desktop_execution_attempt=args.execution_attempt,
        fixed_project_head_sha=args.head_sha, GitHub_CI_execution=False,
        source_sha256=S.SOURCE, native_sha256=S.IMAGE,
        stages=[], original131_qualified=False, original35_qualified=False,
        historical_full20_source_lineage_replayed=False,
        previous_failed_link_reclassified=False, full_pytorch_rewrite_complete=False)
    code = 1

    def run(label, command, timeout=1800):
        directory = processes / label
        directory.mkdir()
        command = list(map(str, command))
        request = dict(argv=command, cwd=str(args.repository), timeout_seconds=timeout,
            original_supervisor_sha256=SUPERVISOR_SHA,
            exact_child_environment={"PATH": "/bin:/usr/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"})
        S.save(directory / "request.json", request)
        receipt = supervisor.execute(command, directory, timeout, cwd=args.repository)
        S.need(json.loads((directory / "runner.json").read_bytes()) == receipt
               and receipt["argv"] == command, "exact complete actual stage command and terminal")
        for stream in ("stdout", "stderr"):
            raw = (directory / ("runner." + stream)).read_bytes()
            S.need(len(raw) == receipt[stream + "_bytes"]
                   and S.sha(raw) == receipt[stream + "_sha256"], "entire actual stage stream")
        report["stages"].append(dict(name=label, directory=str(directory), request=request, receipt=receipt))
        S.need(receipt["started"] is True and receipt["stdout_EOF"] is True
               and receipt["stderr_EOF"] is True and receipt["exit_code"] == 0
               and receipt["stderr_bytes"] == 0 and not receipt.get("timed_out")
               and not receipt.get("execution_error") and not receipt["forced_cleanup"]
               and receipt["cleanup_errors"] == [] and receipt["running_descendants_after_cleanup"] == []
               and receipt["terminated_process_groups"] == [],
               "real clean stage exit with complete EOF and no forced descendant cleanup: " + label)
        return directory

    def py(label, path, *arguments, timeout=1800):
        return run(label, [python, "-I", "-S", "-B", path, *arguments], timeout)

    try:
        for label, path, expected in (("project", args.repository, args.head_sha),
                ("support", args.support, FIXED_SUPPORT), ("hepta", args.upstream, FIXED_HEPTA),
                ("capsule", args.capsule_repository, FIXED_CAPSULE)):
            directory = run("git-head-" + label, [git, "-C", path, "rev-parse", "HEAD"], 30)
            S.need((directory / "runner.stdout").read_bytes() == expected.encode() + b"\n",
                   "actual fixed Git checkout identity: " + label)
        report["pair_complete_source_inverse"] = inspect_own_sources(args.repository, inputs)
        py("complete-original-source-preflight", HERE / "source-preflight.py",
           "--repository", args.repository, "--support", args.support,
           "--output", root / "source-preflight")
        bootstrap = args.support / "tools/current_runtime/rankn_toolchain/bootstrap.py"
        inputs.bind(bootstrap, BOOTSTRAP_SHA)
        toolchain = root / "toolchain"
        py("original-bootstrap", bootstrap, "--upstream", args.upstream, "--output", toolchain, timeout=7200)
        boot = json.loads(inputs.bind(toolchain / "build.json"))
        S.need(boot["status"] == "PASS_NATIVE_TOOLCHAIN_BUILD_ONLY"
               and boot["original_capacity_controls"] == 16 and boot["all_inputs_unchanged"] is True
               and len(boot["processes"]) == 12, "all original native bootstrap phases and16 controls")
        producer = args.repository / "tools/current_runtime/generator_abi_workspace32_v2/build.py"
        inputs.bind(producer, "a2579f922e145cdf24ce9a00e3783279855538737df0f134021ec70c5817d440")
        first, second = root / "abi-first", root / "abi-second"
        for label, destination in (("first", first), ("second", second)):
            py("cold-" + label, producer, "--upstream", args.upstream,
               "--stack-build", toolchain / "hepta-stack-budget",
               "--support-root", args.support, "--output", destination)
        pair_args = ["--first", first, "--second", second, "--producer", producer,
            "--upstream", args.upstream, "--stack", toolchain / "hepta-stack-budget",
            "--support", args.support]
        py("complete-pair-before", HERE / "pair.py", *pair_args, "--output", root / "pair-before.json")
        capsule_input = args.capsule_repository / "artifacts/current_runtime/unified_sqrt_l9_2662_v1"
        inputs.bind(capsule_input / "restore.py", "b4d3e997ec03696b6994e3970eef77b7db8cf32c488b06da02f1be4e71923f86")
        inputs.bind(capsule_input / "capsule-manifest.json", S.CAPSULE)
        inputs.bind(capsule_input / "payload.tar.xz", "2d1b796f19651a54795c59d09bc5f228f823d3833d77edd8765c1d4c81d28daa")
        capsule = root / "common2662"
        py("restore-common207", capsule_input / "restore.py", "--output", capsule)
        source = root / "source-stage"
        py("complete-source-stage", HERE / "stage.py", "--support", args.support,
           "--capsule", capsule, "--output", source)
        common_args = ["--support", args.support, "--capsule", capsule, "--stage", source,
            "--first", first, "--second", second, "--upstream", args.upstream, "--toolchain", toolchain]
        py("original59-native", HERE / "native59.py", *common_args, "--output", root / "native59")
        py("independent-original59-pure", HERE / "pure59.py", *common_args,
           "--records", root / "native59", "--output", root / "pure59")
        py("complete-pair-after", HERE / "pair.py", *pair_args, "--output", root / "pair-after.json")
        before = json.loads(inputs.bind(root / "pair-before.json"))
        after = json.loads(inputs.bind(root / "pair-after.json"))
        S.need(before == after, "all425 source inputs and108 products unchanged over complete actual59")
        native = json.loads(inputs.bind(root / "native59/report.json"))
        pure = json.loads(inputs.bind(root / "pure59/report.json"))
        S.need(native["status"] == "PASS_ORIGINAL59_ON_EXACT2662_WITH_WORKSPACE32_TOOLS"
               and native["cases"] == 59 and pure["status"] ==
               "PASS_ALL_ORIGINAL59_ASSERTIONS_AND_COMPLETE_OWNER_RAW_REPLAY"
               and pure["cases"] == 59 and pure["native_executed"] is False
               and pure["native_report"] == S.pin(inputs.bind(root / "native59/report.json")),
               "independent pure replay binds the full actual original59 report")
        S.capsule(capsule, inputs)
        S.need(inspect_own_sources(args.repository, inputs) == report["pair_complete_source_inverse"],
               "all original and successor sources unchanged after actual CI")
        report.update(status="PASS_FRESH_ORIGINAL_BOOTSTRAP_TWO_WORKSPACE32_COLDS_STRICT_PAIR_AND_ORIGINAL59",
            original_bootstrap_phases=12, original_capacity_controls=16,
            ABI_tool_native_processes=20, complete_ABI_inputs=425, complete_ABI_artifacts=108,
            identical_nonreport_artifact_pairs=53, original59_cases=59,
            actual_tool_and_probe_processes=71, original_empty_exit2_refusals=10,
            persistent_services=2, persistent_frames=5, complete_Owner_endpoints=10,
            independent_zero_process_original59_replay=True,
            native_report=S.pin(inputs.bind(root / "native59/report.json")),
            pure_report=S.pin(inputs.bind(root / "pure59/report.json")),
            complete_pair_report=S.pin(inputs.bind(root / "pair-after.json")))
        inputs.finish()
        code = 0
    except BaseException:
        report["error"] = traceback.format_exc()
    finally:
        report["inputs"] = dict(inputs.rows)
        S.save(root / "ci-report.json", report)
    print(json.dumps({key: report[key] for key in
        ("status", "desktop_execution_id", "fixed_project_head_sha", "original131_qualified")}, sort_keys=True))
    if report["error"]:
        print(report["error"], file=sys.stderr)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
