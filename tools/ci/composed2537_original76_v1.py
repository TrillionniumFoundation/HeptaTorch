#!/usr/bin/env python3
"""Run the frozen complete original76 gate on a fresh exact2537 CI build."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import traceback

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "tests/rankn_extensions_legacy_v3"
SOURCE = "a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a"
NATIVE = "1c521aca5d469d6589d88cfcfd8f53051f372f3a45ddd562fcdff6d5f7909d42"
FROZEN = {
    "README.md": "00ab569735910b233066866fc9e44ec22f257fabc220fdd122c534f608234797",
    "binding.py": "15961f75d80bb1f0f63372e3f08514ce473aa8661b54d45c40d4f7e4349cd61f",
    "check.py": "413bee884e5abacd84cdf8de3ef44f702ff8109c27057c412909d68b13c00315",
    "derive.py": "5b9d27958edcfaec7cc337d28fd06fc03c00611c28c8c2e3cf760c0abe16779e",
    "entry.py": "4a07429d8b924a6298877d3542a92954290582696b3f739fdcaf6841615f8920",
    "run.py": "57cd720bbd1c4f390ff41362c32acc1f4095d2a6d68dacc08ac7c88b749a5958",
    "source-proof.json": "5193bcc9427a106de7c6bd6add045800f7cb8012aaa8b5e2ca3dafa3c013be5f",
    "resource_tmp_v1.py": "374ea2d47fd62bfa1674d0e7c3a8419306803b37189ca667513b2f3079eb3f0e",
    "workspace_resource.py": "5ebb7e1eaa6e4c8669893e1463e2326ce16928ecaa17e8866a9776d7d0de2cbe",
    "workspace-resource.md": "a55f980df9fb3b1f6ccdcd0689b6a427426d3129cce6e23d0c879a1bd44910d1",
}
FIXTURES = {
    "validation/current-runtime-baseline/complete.tar.xz": "7656fa9e918ed4ef73d29009da3cf6fb0840fe0b4d0775f3a37b7871ef25bde8",
    "validation/current-runtime-baseline/manifest.json": "e4ac41437792606e36524d85e1f2049c106527ffcbf8055cebf068c4f83547ca",
    "validation/current-runtime76-reference/complete.tar.xz": "ce4aff6daaf5bb727fa6a520cbecf98dd8e09e67ffffa6cb60171a210b82e490",
    "validation/current-runtime76-reference/manifest.json": "a3d49014e99b68a98a7cc41a787d4fa6102129b63aed720dc857b5d6e862ef4d",
    "continuation/20261117/evidence/root-sum-integral-original76-reviewed-intent-v1.json": "2fb7e1f6a95e5cd6d0fe80468e414d65731f7b9d87852a33ec3c1812fbff07e8",
    "continuation/20261117/evidence/root-sum-integral-native24-reviewed-intent-v2.json": "4050bf41236f33080d590d0b65bbf1359f9834d4001eb64883a62cbef2153efc",
    "tests/current_runtime_process.py": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
}
SELF_INPUTS = (
    "tools/ci/composed2537_original76_v1.py",
    "tools/ci/composed2537-original76.md",
    ".github/workflows/hia-original76-composed2537.yml",
    "tools/ci/package_evidence_v1.py",
    "tools/ci/split_evidence_v1.py",
    "tools/ci/split_evidence16_v1.py",
)


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "regular complete input: " + str(path))
    before = path.stat()
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    after = path.stat()
    fields = lambda row: (row.st_dev, row.st_ino, row.st_mode, row.st_size,
                          row.st_mtime_ns, row.st_ctime_ns)
    need(fields(before) == fields(after), "input unchanged while reading: " + str(path))
    return dict(bytes=before.st_size, sha256=digest)


def save(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    pending = path.with_name(path.name + ".tmp")
    pending.write_bytes(raw)
    pending.replace(path)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def complete_process(receipt):
    need(receipt["started"] is True and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["stderr_bytes"] == 0 and receipt["forced_cleanup"] is False
         and receipt["cleanup_errors"] == []
         and receipt["running_descendants_after_cleanup"] == [],
         "complete successful original process with both EOFs and no surviving child")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("application", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--plan", action="store_true")
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated Python with assertions, without site or bytecode writes")
    app = args.application.resolve(strict=True)
    output = args.output.absolute()
    need(not output.exists() and not output.is_relative_to(ROOT)
         and not output.is_relative_to(app) and not app.is_relative_to(output),
         "fresh CI evidence outside source and complete build inputs")
    for name, pin in FROZEN.items():
        need(identity(PACKAGE / name)["sha256"] == pin, "frozen original76 producer: " + name)
    need(sorted(path.name for path in PACKAGE.iterdir() if path.is_file()) == sorted(FROZEN),
         "the exact ten frozen original76 package files")
    for name, pin in FIXTURES.items():
        need(identity(ROOT / name)["sha256"] == pin, "fixed complete fixture input: " + name)
    binding = load(PACKAGE / "binding.py", "hosted2537_original76_frozen_binding")
    inputs = sorted(set(binding.source_paths()) | {ROOT / name for name in (*FIXTURES, *SELF_INPUTS)})
    before = {str(path.relative_to(ROOT)): identity(path) for path in inputs}
    build_report = app / "build.json"
    build = json.loads(build_report.read_bytes())
    need(build["schema"] == "heptatorch.rankn-extensions.build.v6"
         and build["status"] == "PASS_NATIVE_BUILD_ONLY"
         and build["functions"] == 2537 and build["units"] == 45
         and build["all_bound_inputs_unchanged"] is True,
         "complete eleven-stage exact2537 cold build")
    need(identity(app / "aggregate.hepta") == build["source"]
         and build["source"]["sha256"] == SOURCE
         and identity(app / "native/heptatorch") == build["native"]
         and build["native"]["sha256"] == NATIVE,
         "exact complete HIA source and linked executable; full admission executes inside the frozen gate")
    native = output / "legacy2537-original76-native"
    control = output / "legacy2537-original76-control"
    flags = [sys.executable, "-I", "-S", "-B"]
    resource = [*flags, str(PACKAGE / "workspace_resource.py"), "--repository", str(ROOT),
                "--build-report", str(build_report), "--output", str(native),
                "--control-directory", str(control)]
    stages = [
        dict(name="complete-source-check", timeout=300,
             argv=[*flags, str(PACKAGE / "check.py"), "--original-repository", str(ROOT),
                   "--build-report", str(build_report), "--output", str(output / "source-check")]),
        dict(name="resource-plan", timeout=300, argv=[*resource, "--plan"]),
        dict(name="complete-original76", timeout=4800, argv=[*resource, "--execute"]),
    ]
    plan = dict(schema="heptatorch.composed2537.original76-ci-plan.v1", stages=stages,
                source_sha256=SOURCE, native_sha256=NATIVE, frozen_original76=FROZEN,
                source_inputs=before, original_subgroups=[26, 32, 14, 4],
                original_cases=76, fixed_actual_reference_events=987,
                source_and_build_qualification_by_plan=False, native_executed_by_plan=False,
                current_resource_guards_relaxed=False, automatic_wait_or_start=False)
    if args.plan:
        print(json.dumps(plan, indent=2, sort_keys=True))
        return 0
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir()
    save(output / "plan.json", plan)
    report = dict(schema="heptatorch.composed2537.original76-ci.v1", status="RUNNING",
                  source_sha256=SOURCE, native_sha256=NATIVE, inputs=before, processes=[],
                  original_numerical_and_owner_predicates_modified=False,
                  actual_Torch_executed=False, previous_qualification_transferred=False,
                  per_frame_two_endpoint_capture_claimed=False,
                  all35_groups_qualified=False, default_runtime_promotion_qualified=False,
                  full_pytorch_rewrite_complete=False)
    try:
        for path in inputs:
            relative = path.relative_to(ROOT)
            destination = output / "coordinator-producers" / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, destination)
            need(identity(destination) == before[str(relative)], "whole retained coordinator input: " + str(relative))
        process = load(ROOT / "tests/current_runtime_process.py", "hosted2537_original76_original_process")
        for stage in stages:
            directory = output / "processes" / stage["name"]
            directory.mkdir()
            receipt = process.execute(stage["argv"], directory, stage["timeout"], cwd=ROOT)
            save(directory / "process.json", receipt)
            report["processes"].append(dict(name=stage["name"], receipt=receipt))
            save(output / "report.json", report)
            complete_process(receipt)
        summary = json.loads((native / "report.json").read_bytes())
        supervisor = json.loads((control / "original76/report.json").read_bytes())
        need(summary["status"] == "PASS_ORIGINAL76_EXPLICIT_GETTER_ON_INTEGRATED2537"
             and summary["actual_cases"] == 76
             and summary["source_sha256"] == SOURCE and summary["native_sha256"] == NATIVE
             and summary["inputs_unchanged"] is True,
             "the complete original76 native and captured-Owner result on exact2537")
        need(supervisor["status"] == "PASS_UNCHANGED_COMPLETE_GROUP_AND_RESOURCE_GUARDS"
             and supervisor["source_files_unchanged"] is True
             and supervisor["resource_violation"] is None
             and supervisor["process_tree"]["cleanup_errors"] == []
             and supervisor["process_tree"]["running_descendants_after_cleanup"] == [],
             "the unchanged resource policy and complete child cleanup")
        need([row["name"] for row in summary["processes"]] == [
            "fresh-complete-build-recheck", "original-native", "complete-captured-owner-readback",
            "fresh-complete-build-recheck-after"], "all four complete original phases in order")
        for row in summary["processes"]:
            complete_process(row["receipt"])
        need({str(path.relative_to(ROOT)): identity(path) for path in inputs} == before,
             "every full producer, original fixture and coordinator input remains unchanged")
        report.update(status="PASS_COMPOSED2537_COMPLETE_ORIGINAL76_AND_CAPTURED_OWNER_READBACK",
                      actual_cases=76, fixed_actual_reference_events=987,
                      native_frames=summary["native_frames"], native_assertions=summary["native_assertions"],
                      captured_owner_counts=summary["captured_owner_counts"],
                      native_executed=True, complete_captured_owner_reader_executed=True,
                      whole_build_read_before_and_after=True, all_inputs_unchanged=True,
                      suite_report=identity(native / "report.json"),
                      resource_report=identity(control / "original76/report.json"))
    except BaseException:
        report.update(status="FAIL_COMPOSED2537_ORIGINAL76_RETAINED", traceback=traceback.format_exc())
    finally:
        save(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "actual_cases", "native_frames", "traceback")
                      if key in report}, sort_keys=True))
    return 0 if report["status"].startswith("PASS_") else 1


if __name__ == "__main__":
    raise SystemExit(main())
