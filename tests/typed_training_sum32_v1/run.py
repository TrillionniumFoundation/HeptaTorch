"""Run every original Sum32 case in bounded host processes on HIA2210."""
import argparse
import json
from pathlib import Path
import shutil
import sys
import tarfile
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from worker import ReadAdapter, dump, load, need, sha

SOURCE_READER = "b76d3aeabd2814e9c1250df6fed88607a7622885ba00adc4d63f494f2fc61682"
FIXTURE_READER = "32094048199e062d79d61ae8e54356eeeb938854cb9a059f386d35e96f9834be"
SUPERVISOR = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"

def archive_case(directory, destination):
    paths = sorted(p for p in directory.rglob("*") if p.is_file())
    need(paths and not any(p.is_symlink() for p in directory.rglob("*")), "ordinary complete case records")
    manifest = {str(p.relative_to(directory)): dict(bytes=p.stat().st_size,
                sha256=sha(p.read_bytes()), mode=p.stat().st_mode & 0o777) for p in paths}
    with tarfile.open(destination, "x:gz", compresslevel=3) as packet:
        for path in paths:
            packet.add(path, arcname=str(path.relative_to(directory)), recursive=False)
    seen = set()
    with tarfile.open(destination, "r:gz") as packet:
        for member in packet:
            need(member.isfile() and member.name in manifest and member.name not in seen,
                 "complete unique archived case file")
            raw = packet.extractfile(member).read()
            need(raw == (directory / member.name).read_bytes()
                 and len(raw) == manifest[member.name]["bytes"]
                 and sha(raw) == manifest[member.name]["sha256"]
                 and member.mode == manifest[member.name]["mode"], "whole original archive file and mode")
            seen.add(member.name)
    need(seen == set(manifest), "every original case file read back")
    return dict(path=destination.name, bytes=destination.stat().st_size,
                sha256=sha(destination.read_bytes()), files=manifest,
                exact_census=True, every_original_byte_read_back=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-directory", type=Path, required=True)
    parser.add_argument("--expected-build-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated execution with original assertions")
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    source_path = ROOT / "tests/common2019_originalsum32_v1/source.py"
    source = load(source_path, "training_sum32_original_source_proof", SOURCE_READER)
    inputs = source.Inputs()
    reports, transports, archives, executions = [], [], [], []
    result = dict(schema="heptatorch.typed-training.original-sum32.v1", status="RUNNING",
                  cases=32, reference_events=626, completed_cases=0,
                  numerical_and_owner_predicates_modified=False, original_SumCase_unchanged=True,
                  one_fresh_host_process_per_original_case=True, previous_PASS_transferred=False,
                  fresh_Torch_execution=False, full_original35_qualified=False,
                  full_pytorch_rewrite_complete=False)
    started = time.monotonic()
    code = 1
    def save():
        temporary = out / "progress.json.tmp"
        temporary.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
        temporary.replace(out / "progress.json")
    try:
        for path in (Path(__file__), HERE / "worker.py", source_path):
            inputs.bind(path)
        dump(out / "original-source-proof.json", source.verify(inputs))
        fixed_path = ROOT / "tests/current_runtime_fixtures.py"
        fixed = load(fixed_path, "training_sum32_original_fixtures", source.FROZEN_SHA[str(fixed_path.relative_to(ROOT))])
        inputs.bind(fixed_path)
        baseline = fixed.restore_baseline(ROOT, out / "frozen700", inputs)
        dump(out / "original-legacy-proof.json", fixed.verify_legacy_sources(ROOT, baseline, inputs))
        fixture_path = ROOT / "tests/common2019_originalsum32_v1/fixture_gate.py"
        inputs.bind(fixture_path, FIXTURE_READER)
        fixture = load(fixture_path, "training_sum32_original_final_qualifier", FIXTURE_READER)
        restoration = fixture.Fixtures()
        restoration.cache, restoration.inputs, restoration.output = {}, inputs, out
        shared = restoration.shared()
        binding_path = ROOT / "tests/typed_training_v1/binding.py"
        inputs.bind(binding_path)
        binding = load(binding_path, "training_sum32_parent_build")
        before = binding.admit(args.build_directory, args.expected_build_sha256, ReadAdapter(inputs))
        dump(out / "complete-build-before.json", before)
        profile = out / "profile"
        profile.mkdir()
        for name, pin in (("heptatorch", binding.IMAGE), ("runtime.hepta", binding.SOURCE)):
            original = args.build_directory / name
            raw = inputs.bind(original, pin)
            path = profile / name
            path.write_bytes(raw)
            path.chmod(0o500 if name == "heptatorch" else 0o400)
            need(inputs.bind(path, pin) == raw and path.stat().st_ino != original.stat().st_ino,
                 "independent execution artifact copied and completely read back")
        supervisor_path = ROOT / "tests/current_runtime_process.py"
        inputs.bind(supervisor_path, SUPERVISOR)
        supervisor = load(supervisor_path, "training_sum32_original_supervisor", SUPERVISOR)
        (out / "case-reports").mkdir()
        (out / "case-archives").mkdir()
        result.update(source_sha256=binding.SOURCE, native_sha256=binding.IMAGE,
                      actual_build_sha256=args.expected_build_sha256, budget_seconds=3600)
        save()
        for index in range(32):
            remaining = 3600 - (time.monotonic() - started)
            need(remaining > 0, "original complete numerical stage budget")
            child = out / ("case-work-%02d" % index)
            process_dir = out / ("process-%02d" % index)
            process_dir.mkdir()
            argv = [sys.executable, "-I", "-S", "-B", str(HERE / "worker.py"),
                    "--case-index", str(index), "--build-directory", str(args.build_directory.resolve()),
                    "--expected-build-sha256", args.expected_build_sha256, "--profile", str(profile),
                    "--original-source", str(shared / "original32-source"),
                    "--parent-source", str(shared / "parent-native32-source"),
                    "--reference-source", str(shared / "reference32-source"),
                    "--reference", str(shared / "reference32/actual.json"), "--output", str(child)]
            receipt = supervisor.execute(argv, process_dir, remaining, cwd=ROOT, mirror_stderr=False)
            dump(process_dir / "process.json", receipt)
            executions.append(receipt)
            need(receipt["started"] and receipt["exit_code"] == 0 and receipt["stdout_EOF"]
                 and receipt["stderr_EOF"] and not receipt["forced_cleanup"]
                 and receipt["cleanup_errors"] == [] and receipt["running_descendants_after_cleanup"] == [],
                 "original supervised child completed normally: " + str(index))
            state = json.loads((child / "child-report.json").read_bytes())
            raw = (child / "case/report.json").read_bytes()
            report = json.loads(raw)
            need(state["status"] == "PASS_ONE_COMPLETE_ORIGINAL_SUM32_CASE"
                 and state["all_inputs_unchanged"] and state["original_case_report_sha256"] == sha(raw)
                 and report["index"] == index and report["status"] == "PASS", "whole original child report")
            (out / "case-reports" / ("%02d.json" % index)).write_bytes(raw)
            reports.append(report)
            transports.append(json.loads((child / "case/raw/transport.json").read_bytes()))
            archived = archive_case(child, out / "case-archives" / ("case-%02d.tar.gz" % index))
            dump(out / "case-archives" / ("case-%02d.json" % index), archived)
            archives.append({k: v for k, v in archived.items() if k != "files"})
            shutil.rmtree(child)
            result["completed_cases"] = len(reports)
            save()
            print(json.dumps(dict(case=index, status="PASS_COMPLETE_ORIGINAL_CASE_ARCHIVED",
                                  elapsed_seconds=time.monotonic() - started)), flush=True)
        after = binding.admit(args.build_directory, args.expected_build_sha256, ReadAdapter(inputs))
        need(before == after, "whole cold build unchanged through all32 cases")
        dump(out / "complete-build-after.json", after)
        errors = inputs.recheck()
        original_result = dict(schema="heptatorch.current-runtime.original-sum32-comparison.v1", status="PASS",
            case_count=32, passed=32, cases=reports, failed=0, blocked=0, event_count=626,
            completed_reference_events=sum(len(row["completed_reference_events"]) for row in reports),
            native_executed=True, Torch_executed=False, compiler_executed=False,
            all_inputs_unchanged=not errors, input_recheck_errors=errors, all_native_EOF=True,
            actual_build_sha256=args.expected_build_sha256, reference_sha256=fixture.SUM32_REFERENCE,
            transports=transports, old_PASS_transferred=False, schema_closure=False, full_project_status="HOLD",
            frames=sum(row["frames"] for row in reports), assertions=sum(row["assertions"] for row in reports))
        old_image = fixture.IMAGE
        fixture.IMAGE = binding.IMAGE
        population = fixture.qualify_sum32(original_result, args.expected_build_sha256)
        dump(out / "original-complete-report.json", original_result)
        result.update(status="PASS_ALL_ORIGINAL_SUM32_ON_TYPED_TRAINING2210", original_qualifier=population,
                      original_qualifier_image=old_image, selected_qualifier_image=binding.IMAGE,
                      original_qualifier_function_unchanged=True, case_archives=archives, executions=executions)
        code = 0
    except BaseException as error:
        result.update(status="FAIL", error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        errors = inputs.recheck()
        result.update(all_inputs_unchanged=not errors, input_recheck_errors=errors,
                      checked_inputs=inputs.rows, elapsed_seconds=time.monotonic() - started)
        if errors:
            result["status"], code = "FAIL", 1
        save()
        dump(out / "report.json", result)
    print(json.dumps({key: result[key] for key in ("status", "completed_cases")}), flush=True)
    return code

if __name__ == "__main__":
    raise SystemExit(main())
