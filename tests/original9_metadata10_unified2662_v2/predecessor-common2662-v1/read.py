#!/usr/bin/env python3
"""Repeat every original Metadata10 physical/numerical predicate from saved bytes."""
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
import lzma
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
    for key in ("admission-config", "qualification-directory", "execution-directory", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    args = parser.parse_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "all original pure-reader assertions enabled")
    original = args.qualification_directory.resolve(strict=True)
    execution = args.execution_directory.resolve(strict=True)
    out = args.output.resolve()
    base.need(not out.is_relative_to(original) and not original.is_relative_to(out)
        and not out.is_relative_to(execution), "fresh independent pure destination")
    out.mkdir(parents=True, exist_ok=False)
    admission, profile, binding, worker, qualifier = entry.install(args.admission_config)
    inputs = binding.Inputs()
    attempts = []

    def audit(event, arguments):
        if event in {"subprocess.Popen", "os.system", "os.exec", "os.posix_spawn", "os.posix_spawnp"}:
            attempts.append(event)
            raise RuntimeError("no native or reference process during pure Metadata10 readback")
        if event == "import" and arguments and (arguments[0] == "torch" or arguments[0].startswith("torch.")):
            raise RuntimeError("no Torch import during pure Metadata10 readback")

    sys.addaudithook(audit)
    report = dict(schema="heptatorch.exact2662.original-metadata10.complete-readback.v1", status="FAIL_INCOMPLETE",
        source_sha256=image.SOURCE, native_sha256=image.IMAGE, native_executed=False,
        Torch_executed=False, compiler_executed=False, original_files_modified=False,
        previous_PASS_transferred=False, original_ten_numeric_metadata_or_Owner_predicates_modified=False,
        original_failure_reference_reclassified=False, all35_qualified=False,
        default_runtime_promotion_qualified=False, full_pytorch_rewrite_complete=False)
    code = 1
    try:
        before, process_before = inventory(original, inputs), inventory(execution, inputs)
        profile.admit_build(profile.build_directory, inputs.bind)
        raw = inputs.bind(original / "report.json")
        observed = json.loads(raw)
        build_sha = base.sha(inputs.bind(profile.build_directory / "build.json"))
        counts = qualifier.qualify_metadata10(observed, profile.repository, profile.build_directory,
            build_sha, original, inputs, execution)
        base.need(all(counts[key] == value for key, value in dict(cases=10, native_sessions=10,
            native_EOF_observations=20).items()), "exact entire original Metadata10 population")
        base.need(counts["gradient_version_offsets_applied"] is False
            and counts["new_native_executed_by_qualification"] is False
            and counts["Torch_executed_by_qualification"] is False,
            "all original unshifted gradient versions and no native/Torch execution during qualification")
        owners, logical_bytes = [], 0
        for name in before:
            if not name.endswith(".owner.xz"):
                continue
            compressed = inputs.bind(original / name)
            decoder = lzma.LZMADecompressor()
            expanded = decoder.decompress(compressed)
            base.need(decoder.eof and not decoder.unused_data
                and Path(name).name == base.sha(expanded) + ".owner.xz", "complete captured Owner archive and EOF")
            owners.append(dict(path=name, **base.identity(expanded)))
            logical_bytes += len(expanded)
        base.need(len(owners) == counts["trace_owner_archives"]
            + sum(row["original_owner_archives"] for row in counts["case_readbacks"]),
            "every original operation and passively captured tensor Owner archive was used by the complete original reader")
        base.need(before == inventory(original, inputs) and process_before == inventory(execution, inputs),
                  "complete original and worker-process file census and bytes/modes unchanged")
        base.need(inputs.recheck() == [] and not attempts and "torch" not in sys.modules,
                  "all complete original inputs unchanged and no process/Torch execution")
        report.update(status="PASS_COMPLETE_ORIGINAL_METADATA10_RAW_NUMERICAL_AND_OWNER_READBACK_ON_EXACT2662",
            original_qualifier_result=counts, original_report=base.identity(raw),
            qualification_directory=str(original), execution_directory=str(execution),
            complete_files_read=len(before) + len(process_before),
            complete_file_bytes=sum(row["bytes"] for row in before.values()) + sum(row["bytes"] for row in process_before.values()),
            complete_file_inventory=before, complete_worker_process_inventory=process_before,
            all_original_files_and_modes_unchanged=True, every_frame_Owner_endpoints_captured=False,
            complete_captured_Owner_archives=len(owners), complete_captured_Owner_logical_bytes=logical_bytes,
            complete_captured_Owner_inventory=owners,
            pure_scope="Complete original Metadata10 pure reconstruction: every request/response, original recipe and comparator field, native and worker EOF, every saved operation Owner and passive tensor-read Owner, exact original descriptor/code identities, physical Storage/data/gradient versions. Admission and the actual wrapper argv only are reversibly adapted; no missing intermediate Owner bytes or fresh Torch execution are inferred.")
        code = 0
    except BaseException as error:
        report.update(status="FAIL", error=repr(error), traceback=traceback.format_exc())
    finally:
        changed = inputs.recheck()
        report.update(all_inputs_unchanged=not changed, input_recheck_errors=changed, inputs=inputs.records,
                      process_launch_attempts=attempts)
        if changed or attempts:
            report["status"] = "FAIL"
            code = 1
        (out / "report.json").write_bytes(image.json_bytes(report))
    print(json.dumps({key: report.get(key) for key in ("status", "complete_files_read",
        "complete_captured_Owner_archives", "complete_captured_Owner_logical_bytes", "error")}, sort_keys=True))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
