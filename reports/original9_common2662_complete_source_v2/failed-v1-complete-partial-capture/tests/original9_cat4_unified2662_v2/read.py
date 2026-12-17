#!/usr/bin/env python3
"""Run the byte-identical original Cat4 physical and numerical pure-reader body."""
import sys
_EARLY_PROCESS_ATTEMPTS=[]
def _original9_earliest_pure_audit(event,arguments):
    if event.startswith(('subprocess.','os.exec','os.spawn','os.posix_spawn')) or event in ('os.system','os.fork','os.forkpty','pty.fork'):
        _EARLY_PROCESS_ATTEMPTS.append(event)
        raise RuntimeError('no process during original complete pure replay: '+event)
    if event=='import' and arguments and (arguments[0]=='torch' or arguments[0].startswith('torch.')):
        _EARLY_PROCESS_ATTEMPTS.append('import:'+arguments[0])
        raise RuntimeError('no Torch during original complete pure replay')
sys.addaudithook(_original9_earliest_pure_audit)
import argparse
import json
from pathlib import Path
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import entry
base, image = entry.base, entry.image


def inventory(directory, inputs):
    result = {}
    for path in sorted(Path(directory).rglob("*")):
        state = path.lstat()
        base.need(not stat.S_ISLNK(state.st_mode), "no symlink in complete original evidence")
        if stat.S_ISDIR(state.st_mode):
            continue
        base.need(stat.S_ISREG(state.st_mode) and state.st_nlink == 1, "unique regular evidence file")
        raw = inputs.bind(path)
        result[str(path.relative_to(directory))] = dict(**base.identity(raw), mode=stat.S_IMODE(state.st_mode))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("admission-config", "qualification-directory", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    args = parser.parse_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "all original pure-reader assertions enabled")
    original = args.qualification_directory.resolve(strict=True)
    out = args.output.resolve()
    base.need(not out.is_relative_to(original) and not original.is_relative_to(out), "fresh independent pure destination")
    out.mkdir(parents=True, exist_ok=False)
    admission, profile, binding, native, qualifier = entry.install(args.admission_config)
    inputs = binding.Inputs()
    report = dict(schema="heptatorch.exact2662.original-cat4.complete-readback.v1", status="FAIL_INCOMPLETE",
        source_sha256=image.SOURCE, native_sha256=image.IMAGE, native_executed=False,
        Torch_executed=False, compiler_executed=False, original_files_modified=False,
        previous_PASS_transferred=False, original_four_numeric_owner_or_error_predicates_modified=False,
        original_failure_reference_reclassified=False, all35_qualified=False,
        default_runtime_promotion_qualified=False, full_pytorch_rewrite_complete=False)
    code = 1
    try:
        before = inventory(original, inputs)
        profile.admit_build(profile.build_directory, inputs.bind)
        raw = inputs.bind(original / "report.json")
        observed = json.loads(raw)
        build_sha = base.sha(inputs.bind(profile.build_directory / "build.json"))
        counts = qualifier.qualify_cat4(observed, profile.repository, profile.build_directory,
            build_sha, original, inputs)
        base.need(all(counts[key] == value for key, value in dict(cases=4, frames=4,
            original_success_cases=3, expanded_capacity_controls=1, native_sessions=4,
            native_EOF_observations=8, owner_observations=8).items()), "exact entire original Cat4 population")
        base.need(counts["original_failure_reference_reclassified"] is False
            and counts["new_native_execution_by_qualification"] is False
            and counts["Torch_executed_by_qualification"] is False,
            "original capacity control remains distinct from historical capacity failure")
        owners = [name for name in before if name.endswith(".owner.xz")]
        base.need(len(owners) == counts["owner_observations"] == 8, "both original Owner endpoints of all four packets")
        base.need(before == inventory(original, inputs), "complete original file census and bytes/modes unchanged")
        base.need(inputs.recheck() == [], "all complete original inputs unchanged")
        report.update(status="PASS_COMPLETE_ORIGINAL_CAT4_RAW_NUMERICAL_AND_OWNER_READBACK_ON_EXACT2662",
            original_qualifier_result=counts, original_report=base.identity(raw),
            qualification_directory=str(original), complete_files_read=len(before),
            complete_file_bytes=sum(row["bytes"] for row in before.values()), complete_file_inventory=before,
            all_original_files_and_modes_unchanged=True, every_frame_Owner_endpoints_captured=True,
            complete_captured_Owner_archives=8, complete_captured_Owner_logical_bytes=counts["owner_raw_bytes"],
            pure_scope="Entire original pure qualifier body is byte-identical: all request and response conversions/inverses, all projected numerical payload bytes, four native children and eight EOF reads, both complete Owner endpoints with original full84Q predicates, and the unchanged three-success plus one-expanded-capacity classification.")
        code = 0
    except BaseException as error:
        report.update(status="FAIL", error=repr(error), traceback=traceback.format_exc())
    finally:
        changed = inputs.recheck()
        report.update(all_inputs_unchanged=not changed, input_recheck_errors=changed, inputs=inputs.records)
        if changed:
            report["status"] = "FAIL"
            code = 1
        (out / "report.json").write_bytes(image.json_bytes(report))
    print(json.dumps({key: report.get(key) for key in ("status", "complete_files_read",
        "complete_captured_Owner_archives", "complete_captured_Owner_logical_bytes", "error")}, sort_keys=True))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
