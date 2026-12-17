#!/usr/bin/env python3
"""Reproduce frozen2925 readonly failure and run the full original general-rank4 gate on2929."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import shutil
import sys
import traceback

CI = "tools/ci/typed_leaf_readonly2929_v1"
FIXTURE = "tests/typed_leaf_general_rank4_v1/fixture/general-rank4.py"
BASIS = "tests/typed_leaf_general_rank4_v1/basis-five-active4.py"
ADMISSION = "tests/typed_leaf_general_rank4_v1/source-admission.json"
REFERENCE = "tests/typed_leaf_general_rank4_v1/reference.py"
OLD_NATIVE = "tests/typed_leaf_general_rank4_v1/run-native.py"
OLD_BINDING = "tests/typed_leaf_general2912_v1/binding.py"
CAPTURE = "tools/current_runtime/typed_leaf_general2912_v1/build.py"
ENVIRONMENT = "tools/ci/fixed_python312_reference_v1/environment.py"
CAPSULE = "artifacts/current_runtime/typed_leaf_hole2894_v1/parent2849-and-exact-toolchain.tar.xz"
SOURCE2929 = dict(bytes=9679306, sha256="b22d6d47de1fbf8118c0a528d2cca87d45c5653567a37aa227332754b99193e5")

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(path):
    path = Path(path)
    a = path.stat()
    with path.open("rb") as handle:
        result = dict(bytes=a.st_size, sha256=hashlib.file_digest(handle, "sha256").hexdigest())
    b = path.stat()
    need((a.st_dev, a.st_ino, a.st_size, a.st_mode, a.st_mtime_ns) ==
         (b.st_dev, b.st_ino, b.st_size, b.st_mode, b.st_mtime_ns), "whole stable physical read")
    return result

def save(path, value):
    with Path(path).open("x") as handle:
        json.dump(value, handle, indent=2, sort_keys=True, allow_nan=False)
        handle.write("\n")

def census(repo, pins):
    result = {}
    for name, expected in sorted(pins.items()):
        rel = PurePosixPath(name)
        need(str(rel) == name and not rel.is_absolute() and ".." not in rel.parts and "\\" not in name,
             "canonical exact repository source path")
        path = repo / name
        need(path.is_file() and not path.is_symlink(), "whole regular fixed source")
        result[name] = pin(path)
        need(result[name] == expected, "whole fixed input: " + name)
    return result

def load(path, label, expected):
    need(pin(path) == expected, "whole fixed module")
    spec = importlib.util.spec_from_file_location(label, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(pin(path) == expected, "whole imported module remains exact")
    return module

def observer_inverse(repo):
    current = (repo / FIXTURE).read_text()
    old = (repo / BASIS).read_bytes()
    proof = json.loads((repo / ADMISSION).read_bytes())
    restored = current
    for edit in reversed(proof["substitutions"]):
        need(restored.count(edit["after"]) == edit["count"], "entire exact original observer inverse selector")
        restored = restored.replace(edit["after"], edit["before"])
    need(restored.encode() == old and proof["complete_original_source_byte_inverse"] is True
         and proof["cases"] == 4
         and proof["original_numeric_version_physical_storage_owner_retained_release_assertions_changed"] is False,
         "all original numerical, physical-storage, Version, held, Owner and release predicates")
    return dict(status="PASS_COMPLETE_ORIGINAL_FOUR_CASE_OBSERVER_SOURCE_INVERSE_ONLY",
        current=pin(repo / FIXTURE), original=pin(repo / BASIS), cases=4,
        all_original_observer_assertions_preserved=True, numerical_qualification=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repository", "source-lock", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--plan", action="store_true")
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:2] == (3, 12), "all original assertions under isolated CPython3.12 -I -S -B")
    repo = args.repository.resolve(strict=True)
    lock_path = args.source_lock.resolve(strict=True)
    need(pin(lock_path)["sha256"] == args.source_lock_sha256, "entire explicit source lock")
    lock = json.loads(lock_path.read_bytes())
    need(lock["schema"] == "heptatorch.readonly2929.native4-source-lock.v1"
         and lock["candidate_source"] == SOURCE2929 and lock["native_cases"] == 4
         and lock["baseline_expected_failure_cases_completed"] == 0,
         "the explicit separate baseline-failure and candidate-four population scope")
    pins = lock["files"]
    need(len(pins) == lock["file_count"] and len(pins) >= 75, "complete fixed source census")
    need(Path(__file__).resolve() == repo / CI / "run.py", "actual coordinator location")
    before = census(repo, pins)
    out = args.output.absolute()
    need(out.resolve() == out and not out.is_relative_to(repo), "new independent result root")
    out.mkdir(parents=True, exist_ok=False)
    save(out / "source-inputs-before.json", before)
    shutil.copy2(lock_path, out / "source-lock.json")
    copied = out / "repository"
    copied.mkdir()
    for name in pins:
        target = copied / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(repo / name, target)
        need((target.stat().st_dev, target.stat().st_ino) !=
             ((repo / name).stat().st_dev, (repo / name).stat().st_ino), "independent fixed-source copy")
    need(census(copied, pins) == before, "all complete copied sources")
    parsed = 0
    for name in pins:
        if name.endswith(".py"):
            ast.parse((copied / name).read_bytes(), filename=name)
            parsed += 1
    inverse = observer_inverse(copied)
    save(out / "complete-observer-source-inverse.json", inverse)
    capture = load(copied / CAPTURE, "readonly2929_unchanged_original_capture", pins[CAPTURE])
    parent = load(copied / "tools/ci/typed_leaf_four_axis2904_v1/cold.py",
        "readonly2929_whole_original_restorer",
        pins["tools/ci/typed_leaf_four_axis2904_v1/cold.py"])
    need(all(pins[name] == value for name, value in parent.SOURCE_PINS.items()),
         "the complete original public build/support source contract")
    plan = dict(status="PASS_READONLY2929_COMPLETE_SOURCE_AND_ORIGINAL_OBSERVER_PLAN_ONLY",
        fixed_files=len(pins), python_AST_sources=parsed, native_cases=4, backward_calls=12,
        baseline=dict(functions=2925, expected_original_readonly_failure=True,
                      qualified=False, completed_cases=0),
        candidate=dict(functions=2929, source=SOURCE2929, actual_objects_not_assumed=True),
        source_only_ancestors=[2849, 2873, 2876, 2885, 2894, 2895, 2904, 2912],
        actual_cold_builds_planned=2, original_native_inner_deadline_seconds=900,
        original_reference_inner_deadline_seconds=900,
        environment_total_deadline_seconds=7500,
        inherited876_not_replaced=True, historical_unknown_jobs_restarted=False,
        full_pytorch_rewrite_complete=False)
    save(out / "plan.json", plan)
    terminals = []
    current_binding = None
    current_reader = None
    current_cold = None
    try:
        if args.plan:
            restoration = parent.restore(copied / CAPSULE, out / "source-only-public-capsule")
            save(out / "source-only-capsule-readback.json", restoration)
            print(json.dumps({key: plan[key] for key in ("status", "fixed_files",
                "python_AST_sources", "native_cases", "actual_cold_builds_planned")}), flush=True)
            return
        flags = [sys.executable, "-I", "-S", "-B"]
        print(json.dumps(dict(stage="two-actual-cold-builds-starting")), flush=True)
        terminals.append(capture.run([*flags, str(copied / CI / "cold.py"),
            "--repository", str(copied), "--source-lock", str(out / "source-lock.json"),
            "--source-lock-sha256", args.source_lock_sha256,
            "--capsule", str(copied / CAPSULE), "--output", str(out / "build")],
            out / "processes/01-complete-source-chain-and-two-cold-builds", 9000))
        cold_report = json.loads((out / "build/report.json").read_bytes())
        need(cold_report["status"] == "PASS_ACTUAL2925_AND2929_COLD_AND_COMPLETE_READERS_ONLY"
             and cold_report["actual_cold_builds"] == 2
             and cold_report["candidate_source"] == SOURCE2929
             and cold_report["all_eight_source_control_bodies_bound"]
             and cold_report["complete_original_reader_and_supervisor_inverses"],
             "the whole actual cold/readback and complete source inverse gate")
        old_cold = out / "build/cold2925"
        current_cold = out / "build/cold2929"
        reader_path = Path(cold_report["generated_binding_path"])
        current_reader = load(reader_path, "readonly2929_generated_complete_reader",
                              cold_report["generated_binding"])
        current_binding = current_reader.bind(current_cold / "build.json", current_cold / "native/heptatorch")
        save(out / "complete2929-build-binding-before-native.json", current_binding)
        need(pin(current_cold / "aggregate.hepta") == SOURCE2929
             and pin(current_cold / "native/heptatorch") == cold_report["candidate_native"],
             "whole same newly compiled candidate source and executable")
        print(json.dumps(dict(stage="new-fixed-reference-environment-starting")), flush=True)
        terminals.append(capture.run([*flags, str(copied / ENVIRONMENT),
            "--repository", str(copied), "--prefix", str(out / "reference-prefix"),
            "--output", str(out / "environment")],
            out / "processes/02-original-complete-reference-installation", 7500))
        environment = json.loads((out / "environment/report.json").read_bytes())
        bootstrap = json.loads((out / "environment-bootstrap-admission/report.json").read_bytes())
        need(environment["status"] == "PASS_FRESH_FIXED_REFERENCE_ENVIRONMENT_AND_ACTUAL_IMPORT"
             and environment["actual_Torch_import_executed"] is True
             and bootstrap["status"] == "PASS_FRESH_FIXED_REFERENCE_FROM_SYSTEM_BASE_AND_INHERITED_IMPORT"
             and bootstrap["actual_Torch_import_executed"] is True,
             "complete new original installation and real inherited-loader Torch import")
        terminals.append(capture.run([*flags, str(copied / REFERENCE),
            "--python", environment["python"], "--wheel", environment["wheel"],
            "--fixture", str(copied / FIXTURE), "--basis", str(copied / BASIS),
            "--source-admission", str(copied / ADMISSION), "--output", str(out / "reference4")],
            out / "processes/03-original-fresh-reference4", 1200))
        reference = json.loads((out / "reference4/qualification.json").read_bytes())
        need(reference["status"] == "PASS_FRESH_GENERAL_RANK4_COMPLETE_THREE_LOADED_TORCH_REFERENCE"
             and reference["cases"] == 4 and reference["backward_calls"] == 12
             and reference["exact_observer_inverse"] and reference["all_four_helper_pins"]
             and reference["actual_Torch_executed"], "all original four-case reference predicates")
        baseline_process = out / "processes/04-frozen2925-original-readonly-failure"
        expected_exception = None
        try:
            capture.run([*flags, str(copied / OLD_NATIVE), "--build", str(old_cold),
                "--fixture", str(copied / FIXTURE), "--reference", str(out / "reference4/actual/report.json"),
                "--binding", str(copied / OLD_BINDING), "--output", str(out / "baseline2925")],
                baseline_process, 1200)
        except BaseException:
            expected_exception = traceback.format_exc()
            save(out / "baseline-supervisor-original-failure.json",
                 dict(status="ORIGINAL_BASELINE_EXIT1_PRESERVED", traceback=expected_exception))
        need(expected_exception is not None, "frozen baseline must retain the observed failure")
        terminals.append(capture.run([*flags, str(copied / CI / "verify_expected_failure.py"),
            "--baseline-output", str(out / "baseline2925"),
            "--supervisor-process", str(baseline_process), "--build", str(old_cold),
            "--binding", str(copied / OLD_BINDING), "--output", str(out / "baseline-failure-readback.json")],
            out / "processes/05-exact-baseline-failure-full-owner-readback", 1200))
        failure = json.loads((out / "baseline-failure-readback.json").read_bytes())
        need(failure["status"] == "PASS_EXACT_FROZEN2925_FAILURE_REPRODUCTION_AND_COMPLETE_RAW_READBACK"
             and failure["baseline_numerical_qualified"] is False
             and failure["complete_parent_readonly_failure_reproduced"]
             and failure["parent_failure_not_relabelled"], "complete independent failure reproduction")
        print(json.dumps(dict(stage="candidate2929-original-four-native-starting")), flush=True)
        native_path = Path(cold_report["generated_native_supervisor_path"])
        need(pin(native_path) == cold_report["generated_native_supervisor"],
             "whole reversibly derived candidate native supervisor")
        terminals.append(capture.run([*flags, str(native_path), "--build", str(current_cold),
            "--fixture", str(copied / FIXTURE), "--reference", str(out / "reference4/actual/report.json"),
            "--binding", str(reader_path), "--output", str(out / "candidate2929")],
            out / "processes/06-candidate2929-original-complete-native4", 1200))
        candidate = json.loads((out / "candidate2929/qualification.json").read_bytes())
        need(candidate["status"] == "PASS_ACTUAL2929_GENERAL_RANK4_COMPLETE_NATIVE_PREDICATES"
             and candidate["cases"] == 4 and candidate["layout_dtype_pairs"] == 2
             and candidate["backward_calls"] == 12 and candidate["actual_native_executed"]
             and candidate["original_observer_assertions_preserved"]
             and candidate["all_owner_gzip_crc_and_EOF"]
             and candidate["complete_build_binding_before_after_identical"],
             "all original numerical, Version, physical storage, readonly Owner and lifecycle predicates")
        after = current_reader.bind(current_cold / "build.json", current_cold / "native/heptatorch")
        save(out / "complete2929-build-binding-after-native.json", after)
        need(after == current_binding, "every complete candidate cold input and artifact remains unchanged")
        result = dict(status="PASS_ACTUAL2929_GENERAL_RANK4_WITH_COMPLETE2925_READONLY_FAILURE_REPRODUCTION",
            candidate_source=SOURCE2929, candidate_native=cold_report["candidate_native"],
            candidate_functions=2929, objects=cold_report["candidate_objects"],
            native_build_processes=cold_report["candidate_native_processes"],
            candidate_native_cases=4, candidate_backward_calls=12,
            frames=candidate["frames"], owner_observations=candidate["owner_observations"],
            all_unique_owner_bytes_read=candidate["all_unique_owner_bytes_read"],
            baseline_numerical_status="FAIL_GENERAL_RANK_LEAF4_NATIVE_LIFECYCLE",
            baseline_numerical_qualified=False, baseline_failure_reproduced=True,
            actual_cold_builds=2, all_original_assertions_unchanged=True,
            complete_original_reader_inverse_and_all_artifact_binding=True,
            complete_fresh_fixed_Torch_reference=True, original_readonly_Owner_assertion_now_passed=True,
            actual_reference_installation=pin(out / "environment/report.json"),
            inherited_loader_import=pin(out / "environment-bootstrap-admission/report.json"),
            reference_qualification=pin(out / "reference4/qualification.json"),
            parent_failure_readback=pin(out / "baseline-failure-readback.json"),
            candidate_qualification=pin(out / "candidate2929/qualification.json"),
            complete_returned_terminals=terminals, inherited876_still_required_on_same_image=True,
            previous_qualification_transferred=False, historical_unknown_jobs_restarted=False,
            original_lost_raw_reconstructed=False, complete_private17467_environment_claimed=False,
            maximum_rank18_native_complexity_measured=False, full_pytorch_rewrite_complete=False)
        save(out / "qualification.json", result)
        print(json.dumps({key: result[key] for key in ("status", "candidate_source",
            "candidate_native", "candidate_native_cases", "frames", "owner_observations")}), flush=True)
    except BaseException:
        save(out / "failure.json", dict(status="FAIL_READONLY2929_NATIVE4_PIPELINE_RETAINED",
            traceback=traceback.format_exc(), complete_returned_terminals=terminals,
            partial_success_not_promoted=True))
        raise
    finally:
        after = census(repo, pins)
        copied_after = census(copied, pins)
        save(out / "source-inputs-after.json", after)
        save(out / "copied-source-inputs-after.json", copied_after)
        need(before == after == copied_after
             and pin(lock_path)["sha256"] == args.source_lock_sha256
             and observer_inverse(copied) == inverse, "all complete fixed source and original observer bytes unchanged")
        if current_binding is not None:
            final = current_reader.bind(current_cold / "build.json", current_cold / "native/heptatorch")
            save(out / "complete2929-build-binding-final.json", final)
            need(final == current_binding, "all actual candidate cold artifacts unchanged on every exit path")

if __name__ == "__main__":
    main()
