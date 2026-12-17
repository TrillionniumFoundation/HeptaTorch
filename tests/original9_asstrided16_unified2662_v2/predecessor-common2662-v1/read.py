#!/usr/bin/env python3
"""Repeat the complete original AsStrided16 readback without starting any child."""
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
        base.need(not stat.S_ISLNK(state.st_mode), "no symlink in original complete evidence")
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
    base.need(not out.is_relative_to(original) and not original.is_relative_to(out), "independent fresh readback destination")
    out.mkdir(parents=True, exist_ok=False)
    admission, profile, common, worker, qualifier = entry.install(args.admission_config)
    inputs = common.Inputs()
    report = dict(schema="heptatorch.exact2662.original-asstrided16.complete-readback.v1",
        status="FAIL_INCOMPLETE", source_sha256=image.SOURCE, native_sha256=image.IMAGE,
        native_executed=False, Torch_executed=False, compiler_executed=False,
        original_files_modified=False, previous_PASS_transferred=False,
        original16_numeric_owner_or_error_predicates_modified=False,
        every_frame_Owner_endpoints_captured=False,
        every_recorded_complete_Owner_read_and_hashed=False,
        numeric_assertions_were_executed_in_original_native_children=True,
        numerical_tensor_values_after_unrecorded_intervening_frames_reconstructed=False,
        all35_qualified=False, default_runtime_promotion_qualified=False, full_pytorch_rewrite_complete=False)
    code = 1
    try:
        before = inventory(original, inputs)
        profile.admit_build(profile.build_directory, inputs.bind)
        native_raw = inputs.bind(original / "report.json")
        native = json.loads(native_raw)
        build_sha = base.sha(inputs.bind(profile.build_directory / "build.json"))
        population = qualifier.qualify_asstrided16(native, build_sha, original, inputs, repository=profile.repository)
        expected = dict(cases=16, frames=1920, assertions=10272, exact_words=21892,
            serialized_state_bytes=1860608, rollback_bytes=0, native_sessions=16, worker_sessions=4,
            native_EOF_count=32, worker_EOF_count=8, oracle_provenance_checks_per_group=11)
        base.need(all(population[key] == value for key, value in expected.items()), "entire original16 population")
        owner_files = [path for path in before if path.endswith(".owner.xz")]
        base.need(len(owner_files) == population["owner_unique_archives"],
                  "every complete recorded Owner archive occurs in the original pure-reader census")
        after = inventory(original, inputs)
        base.need(before == after, "entire original file census and every byte/mode unchanged after readback")
        inputs.recheck()
        report.update(status="PASS_COMPLETE_ORIGINAL_ASSTRIDED16_READBACK_ON_EXACT2662",
            original_qualifier_result=population, original_report=base.identity(native_raw),
            qualification_directory=str(original), complete_files_read=len(before),
            complete_file_bytes=sum(row["bytes"] for row in before.values()),
            complete_file_inventory=before, all_original_files_and_modes_unchanged=True,
            every_recorded_complete_Owner_read_and_hashed=True,
            complete_captured_Owner_archives=len(owner_files),
            complete_captured_Owner_logical_bytes=population["owner_unique_raw_bytes"],
            pure_scope="Original complete qualifier repeats all source inverses, original report/reference population, all native and worker exits/EOF, every wire command/response and full recorded Owner archive bytes. Original native numerical assertions are retained; no Owner is invented for unrecorded intermediate getter frames.")
        code = 0
    except BaseException as error:
        report.update(status="FAIL", error=repr(error), traceback=traceback.format_exc())
    finally:
        try:
            inputs.recheck()
            report["all_inputs_unchanged"] = True
        except BaseException as error:
            report.update(status="FAIL", all_inputs_unchanged=False, input_error=repr(error))
            code = 1
        report["inputs"] = inputs.rows
        (out / "report.json").write_bytes(image.json_bytes(report))
    print(json.dumps({key: report.get(key) for key in ("status", "complete_files_read",
        "complete_captured_Owner_archives", "complete_captured_Owner_logical_bytes", "error")}, sort_keys=True))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
