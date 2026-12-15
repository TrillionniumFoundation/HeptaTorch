#!/usr/bin/env python3
"""Execute complete published layout and AD populations on one newly built corrected dual image."""
import argparse
import contextlib
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINNED = {
    "tests/current_runtime_process.py": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
    "tests/common2019_base270_v1/reference.py": "3a5ff459c59be588b67a2e98ee0d1f963cde534394435762f2bdad3ef51ce954",
    "tests/rankn_roll_v1/reference.py": "9ddd602f1e9d2a1b622c4020f34d72553aeb024a5f5b330789f32f2b92a18c32",
    "tests/rankn_roll_actual_v1/native.py": "6f47155f26bdb0bf8b2d0721ab0880a4105fb65728723ff0816cdc008544e204",
    "tests/rankn_roll_actual_v1/capture_audit.py": "e10bd927fca78eaeaf2ca05983607a792aa9c53d47dcb1eec11aff7c94882611",
    "tests/rankn_expand_v1/reference.py": "37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd",
    "tests/rankn_expand_v1/run.py": "46fc0e34d248edc292291507efd775c2204178b46f866dffa332d6eeca105bab",
    "tests/rankn_expand_v1/owner_replay.py": "69a8eebcaf4bfd0480d6e780c73b488c9d0ef96c6bae81a0022d08f319b28acf",
    "tests/rankn_expand_v1/integration_repeat.py": "1aeed0dde57ec9cc7b94e326dc838dc9fdf172f59c6cdbe90859c5fa29653f3d",
    "tests/rankn_repeat_v1/reference.py": "1813f730f85f0ea4ae99bc39cca20df18ec13b8dbf5d6f9436eb6a42fa98d465",
    "tests/rankn_repeat_v1/native.py": "9cac9496ec25a64e64f828ee8298fb4f040cc7507df7ba5cbf1f49a05b223fc4",
    "tests/rankn_repeat_v1/controls.py": "e456238977df20d7819b420dbac83ca4d3a34b249fb6affb514bb591f0b53222",
    "tests/repeat_empty_guard_v1/reference.py": "cbb5d043375aac6e3a6a71ea3f46fccfe2b56bb8a89558406a4da297db4ea3ea",
    "tests/repeat_empty_guard_v1/native.py": "77f1d4adaed3fb341b39afee437c13b6a73dd0d14041e1520047aad335b7ed40",
    "tests/rankn_unfold_v1/reference.py": "7eb25df844878863f3fa4eb0351eb3595b635e39470b1d240dd4c073891153a7",
    "tests/rankn_unfold_v1/native.py": "5f8618582d945dc6d10944ed448e1d499cc1b3b1cfa2f684e8f9ccc41d5e6c72",
    "tests/unified_autograd_fresh_v1/collect.py": "17b695d3d8cd9bcd667ac53e057b4942dd77fb5e1e0b95df80ac247bd7f9b66c",
    "tests/unified_autograd_fresh_v1/reference.py": "c8147a03b38b7b262366854d355a893472b59e23c221e3687545da26724b06d0",
    "tests/typed_backward_branching_v1/run.py": "1ecc722f74226bdddf1dc1c5933816aeee8b17edd1138ba8a3b1f5cc88f51c58",
    "tests/typed_backward_ieee_v1/run.py": "2b9ad6a761e8382353036daaa309af6fb7eb7476a2309bb9c60061b2270d59c3",
    "tests/typed_backward_original_finite_v1/run.py": "da94e5a653865e8ff5dd4fdb2423db57574fb035c777f445587a7be2a1f7a3a6",
    "tests/rankn_float_copysign_v1/reference_environment.py": "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"
}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def file_identity(path, physical=False):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary single-link complete file")
    digest = hashlib.sha256()
    length = 0
    with path.open("rb") as stream:
        while block := stream.read(1 << 20):
            length += len(block)
            digest.update(block)
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    after = path.lstat()
    need(all(getattr(before, key) == getattr(after, key) for key in fields)
         and length == before.st_size, "stable whole-file read")
    result = dict(bytes=length, sha256=digest.hexdigest())
    if physical:
        result.update(mode=stat.S_IMODE(before.st_mode), device=before.st_dev,
                      inode=before.st_ino, mtime_ns=before.st_mtime_ns, ctime_ns=before.st_ctime_ns)
    return result


def private_census(prefix, copied):
    files, inodes = {}, set()
    for directory, subdirs, names in os.walk(prefix):
        subdirs.sort()
        need(all(not (Path(directory) / name).is_symlink() for name in subdirs),
             "private reference directories contain no symlinks")
        for name in sorted(names):
            path = Path(directory) / name
            need(not name.endswith((".pyc", ".pyo")), "verified source is not shadowed by bytecode")
            row = file_identity(path, physical=True)
            inode = row["device"], row["inode"]
            need(inode not in inodes, "all private files have distinct inodes")
            inodes.add(inode)
            relative = path.relative_to(prefix).as_posix()
            if relative in copied:
                original = copied[relative]
                need(inode != (original["source_device"], original["source_inode"]),
                     "private file is independent of its public source")
            files[relative] = row
    need(set(files) == set(copied) | {"strict-oracle.lock"}, "exact complete private installation population")
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "prefix", "manifest", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=5400)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "run asserted coordinator with Python -I -S -B")
    need(sys.version_info[:2] == (3, 12) and args.timeout > 0, "CPython 3.12 and positive stage bound")
    application = args.application.resolve(strict=True)
    prefix = args.prefix.resolve(strict=True)
    manifest = args.manifest.resolve(strict=True)
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "new canonical complete execution directory")
    need(not output.is_relative_to(prefix) and not prefix.is_relative_to(output),
         "immutable reference installation is separate from mutable evidence")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.dual-roll-actual.same-image.v1", status="RUNNING",
        application=str(application), profile="dualactual2182", functions=2182,
        processes={}, gates={}, failures=[], native_executed=False,
        native_execution_attempted=False, native_gate_processes_started=[], native_gates_admitted=[],
        failed_stage_diagnostics={}, all_required_gates_completed=False, runtime_qualified=False,
        family_isolation_is_not_the_dual_contract=True,
        original_2077_private_qualification_replayed=False,
        mixed12_uses_historical_A_reference_and_explicit_B_model=True,
        shared8_uses_explicit_boundary_model=True, general_autograd_qualified=False,
        full_pytorch_rewrite_complete=False)
    binding = load(HERE / "binding.py", "dual_actual_coordinator_binding")
    inputs = binding.Inputs()
    supervisor = None
    baseline = census_before = None
    current = "preflight"

    def checkpoint():
        dump(output / "report.json", report)

    def diagnose_stage(label, directory, result_path, receipt):
        """Expose saved failure evidence without changing its bytes or admission verdict."""
        diagnostic = dict(stage=label, process_directory=str(directory),
                          result_path=str(result_path), child_report_present=result_path.is_file())
        if receipt is not None:
            diagnostic["process"] = {key: receipt.get(key) for key in (
                "started", "exit_code", "timed_out", "forced_cleanup", "cleanup_errors",
                "running_descendants_after_cleanup", "stdout_EOF", "stderr_EOF",
                "stdout_bytes", "stdout_sha256", "stderr_bytes", "stderr_sha256")}
        try:
            for path in (result_path, result_path.with_name("failure.json")):
                if not path.is_file():
                    continue
                raw = path.read_bytes()
                value = json.loads(raw)
                diagnostic[path.name] = dict(path=str(path), bytes=len(raw),
                    sha256=hashlib.sha256(raw).hexdigest(),
                    fields={key: value[key] for key in (
                        "status", "native_executed", "cases", "planned_cases", "completed",
                        "error", "error_type", "message", "traceback", "failures")
                        if key in value})
            stderr = directory / "runner.stderr"
            if stderr.is_file():
                raw = stderr.read_bytes()
                diagnostic["stderr"] = dict(path=str(stderr), bytes=len(raw),
                    sha256=hashlib.sha256(raw).hexdigest())
                # JSON quoting prevents child text being interpreted as workflow commands.
                # Original runner.stderr remains the authoritative complete byte stream.
                for index, line in enumerate(raw.decode("utf-8", errors="backslashreplace").splitlines(), 1):
                    print(json.dumps(dict(diagnostic="failed-child-stderr", stage=label,
                                          line=index, text=line)), flush=True)
        except BaseException as error:
            diagnostic["diagnostic_error"] = dict(type=type(error).__name__, message=str(error))
        report["failed_stage_diagnostics"][label] = diagnostic
        print(json.dumps(dict(diagnostic="failed-stage-evidence", evidence=diagnostic),
                         sort_keys=True), flush=True)
        checkpoint()

    def stage(label, relative, arguments, result_path, status, fields=None, private=False,
              image_path=None, count=None):
        nonlocal current
        current = label
        path = ROOT / relative
        inputs.read(path, dict(sha256=PINNED[relative]) if relative in PINNED else None)
        command = ([str(prefix / "bin/python3.12"), "-I", "-B"] if private else
                   [sys.executable, "-I", "-S", "-B"])
        command += [str(path)] + [str(value) for value in arguments]
        print(json.dumps(dict(stage=label, status="START")), flush=True)
        directory = output / "processes" / label
        directory.mkdir(parents=True, exist_ok=False)
        native_gate = image_path is not None and label not in ("roll-captures", "expand-owners")
        if native_gate:
            report["native_execution_attempted"] = True
            if report["native_executed"] is not True:
                report["native_executed"] = None
            checkpoint()
        receipt = None
        try:
            try:
                with open(os.devnull, "w") as quiet:
                    with contextlib.redirect_stdout(quiet), contextlib.redirect_stderr(quiet):
                        receipt = supervisor.execute(command, directory, args.timeout,
                                                     cwd=ROOT, mirror_stderr=False)
            finally:
                if (directory / "runner.json").is_file():
                    report["processes"][label] = json.loads((directory / "runner.json").read_bytes())
                    if native_gate and report["processes"][label].get("started"):
                        report["native_gate_processes_started"].append(label)
                    checkpoint()
            need(receipt["started"] and receipt["exit_code"] == 0
                 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
                 and not receipt.get("timed_out") and not receipt["forced_cleanup"]
                 and not receipt["cleanup_errors"] and not receipt.get("running_descendants_after_cleanup")
                 and receipt["stderr_bytes"] == 0,
                 label + ": successful complete supervised process and empty stderr")
            inputs.json(directory / "runner.json")
            for channel in ("stdout", "stderr"):
                inputs.read(directory / ("runner." + channel),
                            dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]))
            result = inputs.json(result_path)
            need(result["status"] == status, label + ": exact full-success status")
            for key, wanted in (fields or {}).items():
                actual = result
                for part in key.split("."):
                    actual = actual[part]
                need(actual == wanted, label + ": complete declared " + key)
            if image_path is not None:
                actual = result
                for part in image_path.split("."):
                    actual = actual[part]
                need(actual == baseline["native_sha256"], label + ": same independently built actual image")
            if count is not None:
                key, expected = count
                need(len(result[key]) == expected, label + ": entire case population")
            report["gates"][label] = dict(status=status, report=file_identity(result_path),
                report_path=str(result_path), same_image_verified=image_path is not None)
            if image_path is not None and label not in ("roll-captures", "expand-owners"):
                report["native_executed"] = True
                report["native_gates_admitted"].append(label)
            checkpoint()
            print(json.dumps(dict(stage=label, status=status)), flush=True)
            return result

        except BaseException:
            diagnose_stage(label, directory, result_path, receipt)
            raise

    def private_gate(label):
        return stage(label, "tests/common2019_base270_v1/reference.py",
            ["--prefix", prefix, "--manifest", manifest, "--output", output / (label + ".json")],
            output / (label + ".json"), "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION",
            {"wheel_members": 12567, "complete_wheel_member_bytes_and_modes_verified": True,
             "all_regular_files": True, "all_single_link": True, "all_private_inodes_unique": True,
             "public_installation_not_reused": True}, private=True)

    try:
        for relative, pin in PINNED.items():
            inputs.read(ROOT / relative, dict(sha256=pin))
        for name in ("binding.py", "ad_regressions.py", "fresh44.py", "roll4602.py", "run.py"):
            inputs.read(HERE / name)
        copied = inputs.json(manifest)
        supervisor = load(ROOT / "tests/current_runtime_process.py", "dual_actual_process_supervisor")
        baseline, inverse, binary, cold = binding.admit_application(application, inputs)
        report.update(source_sha256=baseline["source_sha256"], native_sha256=baseline["native_sha256"],
                      complete_current_build=baseline, source_and_reader_inverse=inverse, cold_pair=cold)
        dump(output / "cold-pair-before.json", cold)
        census_before = private_census(prefix, copied)
        dump(output / "private-census-before.json", census_before)
        private_before = private_gate("private-before")
        need(private_before["installation_files"] == len(census_before), "entire private reference census")
        report["private_reference_files"] = len(census_before)
        wheel = prefix / "pytorch-reference-wheel.whl"
        build_report = application / "native/build.json"
        references = output / "references"
        references.mkdir()
        native = output / "native"
        native.mkdir()

        ref = references / "roll4602"
        stage("reference-roll4602", "tests/rankn_roll_v1/reference.py",
            ["--wheel", wheel, "--output", ref], ref / "report.json",
            "PASS_ACTUAL_TORCH_ROLL_REFERENCE",
            {"cases": 4602, "planned_cases": 4602, "torch_executed": True,
             "counts.torch_successes": 2820, "counts.torch_errors": 1782}, private=True)
        target = native / "roll4602"
        stage("native-roll4602", "tests/dual_roll_actual_v1/roll4602.py",
            ["--runtime", binary, "--build-report", build_report, "--reference", ref, "--output", target],
            target / "report.json", "PASS_NATIVE_ROLL_ACTUAL_DIFFERENTIAL",
            {"cases": 4602, "planned_cases": 4602, "smoke": False, "native_executed": True,
             "actual_torch_comparison": True, "analytic_tensor_oracle_used": False,
             "population_representation_refusals": 0, "actual_accepted_domain_comparisons": 4602,
             "successes": 2820, "argument_refusals": 1782, "independent_root_successes": 2820,
             "native_oom_recovery_executed": True}, image_path="build.native_sha256")
        adapter_dir = target.with_name(target.name + "-adapter")
        adapter = inputs.json(adapter_dir / "report.json")
        need(adapter["status"] == "PASS_ORIGINAL_ROLL_GATE_WITH_EXPLICIT_CAPTURE_INITIALIZATION"
             and adapter["original_numerical_gate_completed"]
             and adapter["complete_original_source_inverse"]
             and adapter["all_original_numerical_and_owner_predicates_unchanged"]
             and adapter["original_full_owner_gzip_mode_selected"]
             and not adapter["original_source_modified"],
             "complete original roll gate with explicit complete-Owner capture initialization")
        original = inputs.read(adapter_dir / "original-producer.py", adapter["original"])
        derived = inputs.read(adapter_dir / "derived-producer.py", adapter["derived"])
        before = b"        self.output = output\n"
        after = before + b"        self.cas = None\n        self.cas_source = None\n"
        need(original == inputs.read(ROOT / "tests/rankn_roll_actual_v1/native.py",
                                      dict(sha256=PINNED["tests/rankn_roll_actual_v1/native.py"]))
             and original.count(before) == derived.count(after) == 1
             and derived.replace(after, before, 1) == original,
             "re-read entire executed roll producer and its exact two-field inverse")
        inputs.read(ROOT / "tests/rankn_expand_v1/run.py", adapter["support"])
        inputs.read(HERE / "roll4602.py", adapter["adapter"])
        report["roll_capture_initialization"] = adapter
        capture = output / "roll-captures"
        stage("roll-captures", "tests/rankn_roll_actual_v1/capture_audit.py",
            ["--native", target, "--binary", binary, "--build-report", build_report,
             "--reference", ref, "--output", capture],
            capture / "report.json", "PASS_COMPLETE_ORIGINAL_NATIVE_CAPTURES",
            {"all_original_captures_retained": True, "all_original_producer_bytes_unchanged": True,
             "all_owner_payloads_decompressed_and_hashed": True, "every_raw_frame_bound": True,
             "whole_failed_frame_owner_and_pointer_rollback": True,
             "actual_original_reference_checked": True, "numerical_rerun": False},
            image_path="build.native_sha256")

        ref = references / "expand2676"
        stage("reference-expand2676", "tests/rankn_expand_v1/reference.py",
            ["--wheel", wheel, "--output", ref], ref / "report.json",
            "PASS_ACTUAL_PINNED_TORCH_EXPAND_REFERENCE",
            {"count": 2676, "torch_executed": True, "immutable_installed_members": 12567}, private=True)
        target = native / "expand2814"
        expand = stage("native-expand2814", "tests/rankn_expand_v1/run.py",
            ["--runtime", binary, "--reference", ref / "cases.jsonl", "--owner-cas", "--output", target],
            target / "report.json", "PASS_NATIVE_EXPAND_SCOPED_TESTS",
            {"cases": 2814, "fixed_cases": 138, "supplied_reference_cases": 2676,
             "native_executed": True, "exit_code": 0, "owner_storage.kind": "whole-owner-cas"},
            image_path="native_sha256")
        stage("expand-owners", "tests/rankn_expand_v1/owner_replay.py",
            ["--directory", target, "--output", output / "expand-owners.json"],
            output / "expand-owners.json", "PASS_COMPLETE_OWNER_STORAGE_READBACK",
            {"observations": expand["owner_observations"], "owner_bytes_sampled": False,
             "numerical_assertions_rerun": False, "native_executable_reexecuted": False},
            image_path="native_sha256")

        ref = references / "repeat2004"
        stage("reference-repeat2004", "tests/rankn_repeat_v1/reference.py",
            ["--output", ref], ref / "report.json", "PASS_ACTUAL_TORCH_FINITE_REFERENCE",
            {"cases": 2004, "torch_executed": True, "torch_version": "2.15.0+cpu"}, private=True)
        target = native / "repeat2004"
        stage("native-repeat2004", "tests/rankn_repeat_v1/native.py",
            ["--binary", binary, "--build-report", build_report, "--reference", ref, "--output", target],
            target / "report.json", "PASS_NATIVE_REPEAT_FINITE_DIFFERENTIAL",
            {"cases": 2004, "smoke": False, "native_executed": True, "actual_torch_comparison": True},
            image_path="build.native_sha256")
        target = native / "repeat-controls"
        stage("repeat-controls", "tests/rankn_repeat_v1/controls.py",
            ["--binary", binary, "--build-report", build_report, "--output", target],
            target / "report.json", "PASS_NATIVE_REPEAT_CONTROLS",
            {"native_executed": True, "counts": dict(protocol_refusals=210, dimension_cap_successes=12,
                dimension_cap_refusals=12, autograd_refusals=26, actual_allocation_failures=6,
                same_child_recoveries=6)}, image_path="build.native_sha256")

        ref = references / "repeat-boundary432"
        stage("reference-repeat-boundary432", "tests/repeat_empty_guard_v1/reference.py",
            ["--output", ref], ref / "report.json", "PASS_ACTUAL_TORCH_BOUNDARY_REFERENCE",
            {"cases": 432, "successes": 288, "errors": 144, "torch_executed": True}, private=True)
        target = native / "repeat-boundary432"
        stage("native-repeat-boundary432", "tests/repeat_empty_guard_v1/native.py",
            ["--binary", binary, "--build-report", build_report, "--reference", ref,
             "--expected-source-sha", baseline["source_sha256"],
             "--expected-native-sha", baseline["native_sha256"], "--output", target],
            target / "report.json", "PASS_NATIVE_REPEAT_BOUNDARY_DIFFERENTIAL",
            {"cases": 432, "successes": 288, "errors": 144, "complete_failure_owner_rollbacks": 144,
             "all_owners_reclaimed": True, "native_executed": True, "actual_torch_comparison": True},
            image_path="build.native_sha256")

        ref = references / "unfold1800"
        stage("reference-unfold1800", "tests/rankn_unfold_v1/reference.py",
            ["--wheel", wheel, "--output", ref], ref / "report.json", "PASS_ACTUAL_TORCH_UNFOLD_REFERENCE",
            {"cases": 1800, "torch_executed": True, "immutable_installed_members": 12567}, private=True)
        target = native / "unfold1800"
        stage("native-unfold1800", "tests/rankn_unfold_v1/native.py",
            ["--runtime", binary, "--build-report", build_report, "--reference", ref, "--output", target],
            target / "report.json", "PASS_NATIVE_UNFOLD_ACTUAL_DIFFERENTIAL",
            {"cases": 1800, "native_executed": True, "actual_torch_comparison": True,
             "actual_accepted_domain_comparisons": 1800, "population_representation_refusals": 0},
            image_path="build.native_sha256")
        target = native / "expand-repeat36"
        stage("expand-repeat36", "tests/rankn_expand_v1/integration_repeat.py",
            ["--runtime", binary, "--output", target], target / "report.json",
            "PASS_NATIVE_EXPAND_REPEAT_INTEGRATION", {"native_executed": True, "exit_code": 0},
            image_path="native_sha256", count=("cases", 36))

        ref = references / "fresh30"
        stage("reference-fresh30", "tests/unified_autograd_fresh_v1/collect.py",
            ["--torch-python", prefix / "bin/python3.12", "--wheel", wheel, "--output", ref],
            ref / "report.json", "PASS_ACTUAL_TORCH_FROZEN30_FINITE_REFERENCE",
            {"cases": 30, "actual_torch_executed": True, "historical_observed_fields_equal": True})
        target = native / "fresh44"
        stage("native-fresh44", "tests/dual_roll_actual_v1/fresh44.py",
            ["--application", application, "--reference", ref, "--output", target],
            target / "report.json", "PASS_NEW_NATIVE44_AGAINST_FRESH_TORCH30",
            {"children": 44, "actual_torch_comparison": True},
            image_path="binding.native.sha256", count=("cases", 44))

        for suite, number, status in (
            ("mixed", 12, "PASS_NATIVE_MIXED12_OWNER_LIFETIMES"),
            ("shared", 8, "PASS_NATIVE_SHARED8_GRADIENT_BOUNDARIES"),
        ):
            target = native / (suite + str(number))
            checks = {"case_count": number, "native_executed": True}
            if suite == "mixed":
                checks.update(frames=404, owners=1336, mixed_transaction_rollbacks=12,
                              fresh_Torch_executed=False, historical_A_reference=True, B_model_is_not_Torch=True)
            else:
                checks.update(frames=356, owners=1012, successful_backwards=48,
                              complete_owner_rollbacks=36, actual_Torch_executed=False,
                              finite_and_IEEE_domains_remain_distinct=True)
            stage(suite + str(number), "tests/dual_roll_actual_v1/ad_regressions.py",
                ["--suite", suite, "--build", application / "native", "--output", target],
                target / "report.json", status, checks,
                image_path="complete_current_build.native_sha256", count=("cases", number))

        target = native / "branch12"
        stage("branch12", "tests/typed_backward_branching_v1/run.py",
            ["--binary", binary, "--torch-python", prefix / "bin/python3.12",
             "--require-torch", "--output", target],
            target / "report.json", "PASS_TORCH_AND_NATIVE_BRANCHING_REGRESSION",
            {"case_count": 12, "complete12": True, "actual_torch_executed": True,
             "backward_calls": 84, "transaction_rollbacks": 108},
            image_path="binary.sha256", count=("cases", 12))
        target = native / "ieee52"
        stage("ieee52", "tests/typed_backward_ieee_v1/run.py",
            ["--binary", binary, "--torch-python", prefix / "bin/python3.12",
             "--require-torch", "--output", target],
            target / "report.json", "PASS_TORCH_AND_NATIVE_IEEE_REGRESSION",
            {"case_count": 52, "actual_torch_executed": True, "backward_calls": 208,
             "all65536_patterns_each_opcode_dtype": True},
            image_path="binary.sha256", count=("cases", 52))
        target = native / "finite284"
        stage("finite284", "tests/typed_backward_original_finite_v1/run.py",
            ["--binary", binary, "--output", target],
            target / "report.json", "PASS_NATIVE_ORIGINAL_FINITE_SUCCESSOR_REGRESSION",
            {"cases_executed": 284, "complete284": True, "actual_torch_executed": False,
             "backwards": 1174, "full17_images": 17428, "transaction_rollbacks": 2026,
             "frames": 12362}, image_path="binary.sha256", count=("cases", 284))
        required = {
            "private-before", "reference-roll4602", "native-roll4602", "roll-captures",
            "reference-expand2676", "native-expand2814", "expand-owners",
            "reference-repeat2004", "native-repeat2004", "repeat-controls",
            "reference-repeat-boundary432", "native-repeat-boundary432",
            "reference-unfold1800", "native-unfold1800", "expand-repeat36",
            "reference-fresh30", "native-fresh44", "mixed12", "shared8", "branch12", "ieee52", "finite284",
        }
        need(set(report["gates"]) == required, "entire required execution population without selection")
        report.update(all_required_gates_completed=True, required_gate_count=len(required),
            fresh_layout_reference_cases=11514, native_layout_matrix_cases=11652,
            native_layout_integration_cases=36, native_AD_cases=412,
            fresh_AD_reference_cases=94, native_case_total_excluding_controls=12100,
            fresh_reference_cases=11608, native_controls_executed=True)
    except BaseException as error:
        report["failures"].append(dict(stage=current, type=type(error).__name__,
                                       message=str(error), traceback=traceback.format_exc()))
    finally:
        if supervisor is not None:
            try:
                private_after = private_gate("private-after")
                census_after = private_census(prefix, inputs.json(manifest))
                dump(output / "private-census-after.json", census_after)
                need(census_before is not None and census_after == census_before,
                     "all private interpreter, support and Torch bytes, modes and physical identities unchanged")
                need(private_after["installation_files"] == len(census_after), "complete final private population")
                report["complete_private_reference_custody_before_and_after"] = True
            except BaseException as error:
                report["failures"].append(dict(stage="private-after", type=type(error).__name__,
                                               message=str(error), traceback=traceback.format_exc()))
        if baseline is not None:
            try:
                final, inverse_after, _, cold_after = binding.admit_application(application, inputs)
                need(final == baseline and cold_after == report["cold_pair"]
                     and inverse_after == report["source_and_reader_inverse"],
                     "complete source ancestry, external build inputs and both original native builds unchanged")
                dump(output / "cold-pair-after.json", cold_after)
                report["complete_builds_and_source_inverses_unchanged"] = True
            except BaseException as error:
                report["failures"].append(dict(stage="build-after", type=type(error).__name__,
                                               message=str(error), traceback=traceback.format_exc()))
        try:
            report["complete_inputs"] = inputs.recheck()
        except BaseException as error:
            report["failures"].append(dict(stage="inputs-after", type=type(error).__name__,
                                           message=str(error), traceback=traceback.format_exc()))
        report["status"] = ("PASS_CORRECTED_DUAL_SAME_IMAGE_PUBLISHED_POPULATIONS"
                            if report["all_required_gates_completed"] and not report["failures"]
                            else "FAIL_CORRECTED_DUAL_SAME_IMAGE_POPULATIONS")
        checkpoint()
    for failure in report["failures"]:
        print(json.dumps(dict(diagnostic="coordinator-failure", **failure), sort_keys=True), flush=True)
    print(json.dumps({key: report[key] for key in
                     ("status", "profile", "functions", "native_executed", "native_execution_attempted",
                      "native_gate_processes_started", "native_gates_admitted", "all_required_gates_completed")},
                     sort_keys=True), flush=True)
    need(not report["failures"] and report["all_required_gates_completed"],
         "same-image execution failed; inspect original stage streams and report.json")


if __name__ == "__main__":
    main()
