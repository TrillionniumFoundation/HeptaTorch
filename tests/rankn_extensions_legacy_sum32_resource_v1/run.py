#!/usr/bin/env python3
"""Plan or explicitly supervise the unchanged complete exact2537 Sum32 suite."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_extensions_legacy_v3/resource_tmp_v1.py"
ORIGINAL_SHA = "374ea2d47fd62bfa1674d0e7c3a8419306803b37189ca667513b2f3079eb3f0e"
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
SUITE_STATUS = "PASS_FULL_ORIGINAL_SUM32_AND_COMPLETE_OWNER_REPLAY_ON_EXTENSIONS2537"
FROZEN_PACKAGE_SHA = "2519321aed72cc0d6eedfa272b767b1638beb406e4071222d704ccbd0faef2e2"
_spec = importlib.util.spec_from_file_location("sum32_resource_complete_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)


def derive():
    raw = utility.read(ORIGINAL, ORIGINAL_SHA)
    resources = b'''def resources():
    fs = os.statvfs(OUTPUT_FILESYSTEM)
    tmp = os.statvfs('/tmp')
    available = next(int(line.split()[1]) * 1024 for line in Path('/proc/meminfo').read_text().splitlines()
                     if line.startswith('MemAvailable:'))
    total = allocated = count = 0
    roots = list(OUTPUT_FILESYSTEM.glob('legacy2537-sum32-*'))
    roots += list(Path('/tmp').glob('HeptaTorch-legacy2537-sum32-*'))
    for root in roots:
        for path in root.rglob('*') if root.is_dir() else (root,):
            if path.is_symlink():
                raise ValueError('Unexpected symlink in owned Sum32 evidence: '+str(path))
            if path.is_file():
                try:
                    row = path.stat()
                except FileNotFoundError:
                    continue
                total += row.st_size
                allocated += row.st_blocks * 512
                count += 1
    return dict(output_free_bytes=fs.f_bavail*fs.f_frsize,
                tmp_free_bytes=tmp.f_bavail*tmp.f_frsize,
                mem_available_bytes=available, total_new_logical_bytes=total,
                total_new_allocated_bytes=allocated, files=count)'''
    guard = b'''def guard(row, initial=False):
    if row['output_free_bytes'] < (TMP_FLOOR if initial else GLOBAL_TMP_FLOOR):
        return 'OUTPUT_FILESYSTEM_FREE_BELOW_1340MIB_BEFORE_START' if initial else 'OUTPUT_FILESYSTEM_FREE_BELOW_700MIB'
    if row['tmp_free_bytes'] < GLOBAL_TMP_FLOOR:
        return 'INDEPENDENT_TMP_FREE_BELOW_700MIB'
    if row['mem_available_bytes'] < (MEMORY_FLOOR if initial else RUNTIME_MEMORY_FLOOR):
        return 'MEMAVAILABLE_BELOW_2_5GB_BEFORE_START' if initial else 'RUNTIME_MEMAVAILABLE_BELOW_512MIB'
    if max(row['total_new_logical_bytes'],row['total_new_allocated_bytes']) >= STOP_WRITING_AT:
        return 'OUTPUT_GUARD_AT_480MIB_BEFORE_512MIB_LIMIT'
    return None'''
    edits = [
        (b"original76", b"sum32", raw.count(b"original76"),
         "only this complete Sum32 population and owned evidence prefixes"),
        (b"ROOT = Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch')", b"ROOT = SELECTED_ROOT", 1,
         "one explicitly selected repository, with all frozen Sum32 producers bound"),
        (b"APPLICATION = Path('/tmp/HeptaTorch-extensions2537-cli-build-v1')",
         b"APPLICATION = SELECTED_APPLICATION", 1, "the existing exact2537 outer build"),
        (b"HERE = Path(__file__).resolve().parent", b"HERE = SELECTED_CONTROL\nOUTPUT_FILESYSTEM = SELECTED_OUTPUT.parent", 1,
         "all supervisor evidence is independent of the frozen source tree"),
        (b"TMP_FLOOR = 1_600_000_000", b"TMP_FLOOR = (512 + 700 + 128) * 1024 * 1024", 1,
         "workspace startup requires the full512MiB cap plus700MiB reserve plus128MiB margin"),
        (b"MEMORY_FLOOR = 2_000_000_000", b"MEMORY_FLOOR = 2_500_000_000", 1,
         "explicit 2.5GB initial MemAvailable guard for the complete Sum32 population"),
        (utility.function_span(raw, "resources").replace(b"original76", b"sum32"), resources, 1,
         "measure the actual workspace output filesystem, independent tmpfs and all owned Sum32 outputs"),
        (utility.function_span(raw, "guard"), guard, 1,
         "one immediate admission check and continuous resource guards, without a waiting loop"),
        (b"output.parent != Path('/tmp') or not output.name.startswith('HeptaTorch-legacy2537-sum32-')",
         b"output != SELECTED_OUTPUT or output.parent != ROOT.parent or not output.name.startswith('legacy2537-sum32-')", 1,
         "fresh explicitly selected workspace output, outside every build/reference/source input"),
        (b"Fresh owned /tmp output required", b"Fresh owned workspace Sum32 output required", 1,
         "actual output location in the refusal message"),
        (b"ROOT/'tests/rankn_extensions_legacy_v3'", b"ROOT/'tests/rankn_extensions_legacy_v4'", 1,
         "all ten frozen Sum32 sources are checked before and after execution"),
        (b"ROOT/'tests/rankn_extensions_legacy_v3/run.py'", b"ROOT/'tests/rankn_extensions_legacy_v4/suite.py'", 1,
         "the unchanged complete32 native/pure coordinator"),
        (b"    argv=[sys.executable", b"    if source_files != EXPECTED_SOURCE_FILES:\n        raise ValueError('Complete frozen Sum32 package changed')\n    argv=[sys.executable", 1,
         "require every byte of the separately frozen ten-file producer package"),
        (b"heptatorch.legacy2537.sum32-resource-supervisor.v3",
         b"heptatorch.legacy2537.sum32-resource-supervisor.v1", 1, "distinct Sum32 resource receipt"),
        (b"required_tmp_free_bytes=TMP_FLOOR,global_minimum_tmp_free_bytes=GLOBAL_TMP_FLOOR,",
         b"required_output_free_bytes=TMP_FLOOR,global_minimum_output_free_bytes=GLOBAL_TMP_FLOOR,\n"
         b"                independent_minimum_tmp_free_bytes=GLOBAL_TMP_FLOOR,", 1,
         "separate workspace and tmpfs budget dimensions"),
        (b"original_eager_input_custody_retained=True,",
         b"original_identity_input_custody_retained=True,\n"
         b"                complete_reference_admission_and_frame_capture_retained=True,", 1,
         "the unchanged Sum32 Inputs retains full identities, not the original76 eager byte cache"),
        (b'output_accounting_prefix="HeptaTorch-legacy2537-sum32-",',
         b'output_accounting_prefixes=["legacy2537-sum32-", "HeptaTorch-legacy2537-sum32-"],', 1,
         "count both existing source-check receipts and newly written workspace evidence"),
        (b"minima=dict(tmp_free_bytes=before['tmp_free_bytes'],mem_available_bytes=before['mem_available_bytes'])",
         b"minima=dict(output_free_bytes=before['output_free_bytes'],tmp_free_bytes=before['tmp_free_bytes'],\n"
         b"                mem_available_bytes=before['mem_available_bytes'])\n    peak_owned_rss_bytes=0", 1,
         "record both actual filesystem reserves and observed owned process RSS"),
        (b"                tree.track()\n                row=resources();samples+=1",
         b"                owned_rss=0\n                for owned_pid, owned in tree.running().items():\n"
         b"                    try:\n                        status=Path('/proc')/str(owned_pid)/'status'\n"
         b"                        value=next((int(line.split()[1])*1024 for line in status.read_text().splitlines()\n"
         b"                                    if line.startswith('VmRSS:')),0)\n"
         b"                        current=process_module.process_row(owned_pid)\n"
         b"                        if current is not None and current['start_ticks']==owned['start_ticks']:\n"
         b"                            owned_rss+=value\n"
         b"                    except (FileNotFoundError,ProcessLookupError):\n                        pass\n"
         b"                peak_owned_rss_bytes=max(peak_owned_rss_bytes,owned_rss)\n"
         b"                row=resources();samples+=1", 1,
         "measure only the exact owned process incarnations; no tensor calculations are introduced"),
        (b"time.monotonic()-started>4500", b"time.monotonic()-started>8100", 1,
         "preserve the full two3600-second native/pure and two300-second admission phase allowances"),
        (b"minima=minima,peak_logical_bytes=peak,resource_samples=samples,",
         b"minima=minima,peak_logical_bytes=peak,resource_samples=samples,\n"
         b"                  peak_observed_owned_rss_bytes=peak_owned_rss_bytes,", 1,
         "record actual observed process memory, separate from a planning estimate"),
        (b"original_final_qualification=top.get('original_final_qualification'),\n"
         b"            captured_owner_counts=top.get('captured_owner_counts'),error=top.get('error'))",
         b"reference_events=top.get('reference_events'), original_final_qualifier=top.get('original_final_qualifier'),\n"
         b"            owner_counts=top.get('owner_counts'),error=top.get('error'))", 1,
         "the actual unchanged Sum32 report schema"),
        (b"'PASS_ORIGINAL76_EXPLICIT_GETTER_ON_INTEGRATED2537'",
         repr(SUITE_STATUS).encode(), 1, "only the complete Sum32 suite's original success state"),
        (b"          and max(after['total_new_logical_bytes']",
         b"          and report['native_execution_result']['actual_cases']==32\n"
         b"          and report['native_execution_result']['reference_events']==626\n"
         b"          and max(after['total_new_logical_bytes']", 1,
         "explicit complete32/626 success, in addition to the unchanged full suite predicates"),
    ]
    body, inverse = utility.edited(raw, edits, allowed_functions={"resources", "guard", "main"})
    inverse.update(schema="heptatorch.extensions2537.sum32.resource-only-inverse.v1",
                   original_file=str(ORIGINAL), whole_original_supervisor_recovered=True,
                   original_native_pure_reference_owner_or_rollback_code_modified=False,
                   automatic_wait_or_start_added=False, complete_group_only=True)
    return body, inverse


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repository", "build-report", "output", "control-directory", "frozen-package"):
        p.add_argument("--" + name, type=Path, required=True)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan", action="store_true")
    mode.add_argument("--execute", action="store_true")
    a = p.parse_args()
    utility.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                 "isolated unoptimized resource supervision")
    root, outer = a.repository.resolve(strict=True), a.build_report.resolve(strict=True)
    output, control = a.output.absolute(), a.control_directory.absolute()
    utility.need(root == ROOT and outer.name == "build.json"
                 and output.parent == root.parent and output.name.startswith("legacy2537-sum32-")
                 and control.parent == root.parent and control.name.startswith("legacy2537-sum32-")
                 and output != control and not output.exists(), "fresh exact workspace execution roots")
    manifest = json.loads(utility.read(a.frozen_package.resolve(strict=True), FROZEN_PACKAGE_SHA))
    expected = {str(root / name): {key: row[key] for key in ("bytes", "sha256")}
                for name, row in manifest["files"].items()}
    utility.need(len(expected) == 10 and all(Path(path).parent == root / "tests/rankn_extensions_legacy_v4"
                                          for path in expected), "ten explicit complete Sum32 producers")
    for path, pin in expected.items():
        utility.need(utility.identity(utility.read(path, pin["sha256"])) == pin,
                     "unchanged whole frozen Sum32 input")
    body, inverse = derive()
    control.mkdir(exist_ok=True)
    for name, value in (("resource-derived.py", body), ("resource-inverse.json",
                        (json.dumps(inverse, sort_keys=True, indent=2) + "\n").encode())):
        path = control / name
        if path.exists():
            utility.need(path.read_bytes() == value, "same previously reviewed resource-only derivation")
        else:
            path.write_bytes(value)
    module = utility.module(body, control / "resource-derived.py", "sum32_complete_resource_controller",
                            dict(SELECTED_ROOT=root, SELECTED_APPLICATION=outer.parent,
                                 SELECTED_OUTPUT=output, SELECTED_CONTROL=control,
                                 EXPECTED_SOURCE_FILES=expected))
    if a.plan:
        current = module.resources()
        request = dict(schema="heptatorch.extensions2537.sum32.resource-plan.v1",
                       status="PLAN_ONLY_NO_NATIVE_EXECUTION", resources=current,
                       resource_blocker=module.guard(current, initial=True),
                       native_executed=False, Torch_executed=False, automatic_start=False,
                       output=str(output), control_directory=str(control), frozen_sources=expected,
                       source_inverse=utility.identity(body), complete_original_inverse=inverse,
                       start_output_free_bytes=module.TMP_FLOOR,
                       independent_and_runtime_filesystem_reserve_bytes=module.GLOBAL_TMP_FLOOR,
                       start_memavailable_bytes=module.MEMORY_FLOOR,
                       runtime_memavailable_reserve_bytes=module.RUNTIME_MEMORY_FLOOR,
                       cumulative_output_limit_bytes=module.BUDGET, early_stop_bytes=module.STOP_WRITING_AT,
                       suite_argv=[sys.executable, "-I", "-S", "-B",
                                   str(root / "tests/rankn_extensions_legacy_v4/suite.py"),
                                   "--repository", str(root), "--original-repository", str(root),
                                   "--build-report", str(outer), "--output", str(output)])
        with (control / "plan.json").open("x") as f:
            json.dump(request, f, sort_keys=True, indent=2); f.write("\n")
        print(json.dumps({key: request[key] for key in ("status", "resources", "resource_blocker", "automatic_start")}))
        return 0
    sys.argv = [str(control / "resource-derived.py"), "--suite", "sum32", "--output", str(output)]
    return module.main()


if __name__ == "__main__":
    raise SystemExit(main())
