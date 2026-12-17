"""Execute all eight unchanged original populations with the complete actual2895 binding."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import resource
import sys
import time
import traceback
import types

PREPARER_SHA = 'f64c79939382c62194f5aa35d4b8b3ebda3e447bdabc44f4673517373937f81f'
BINDING_SHA = 'b5274122935a0672edc0cca8d2b58ddf2d63efdd06382a13d26ae0bb0aaaa53a'
PROCESS_SHA = '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
SOURCE_SHA = 'c4a4c4b8b57539508907ed06f6470fdb062c9f736bca6765bc9a621947bfc556'
NATIVE_SHA = 'c61f6d7e965588d22e46f5ed20941fccdfda6f651daee64b482bf69ee55eecdc'


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(path):
    with Path(path).open('rb') as stream:
        return dict(bytes=Path(path).stat().st_size, sha256=hashlib.file_digest(stream, 'sha256').hexdigest())


def save(path, value):
    with path.open('x') as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False); stream.write('\n')


def load(path, name, sha):
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == sha, 'whole fixed producer before import: ' + name)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, 'whole producer unchanged during import: ' + name)
    return module


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    for name in ['basis', 'manifest', 'binding', 'inputs', 'admission', 'build', 'output']:
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'all original assertions under isolated Python without bytecode writes')
    for name in ['basis', 'manifest', 'binding', 'inputs', 'admission', 'build']:
        setattr(a, name, getattr(a, name).resolve(strict=True))
    out = a.output.absolute(); out.mkdir(exist_ok=False)
    original_affinity = sorted(os.sched_getaffinity(0))
    os.sched_setaffinity(0, {original_affinity[-1]})
    save(out / 'cpu-limit.json', dict(original_allowed=original_affinity,
                                    selected=sorted(os.sched_getaffinity(0)), threads=1))
    here = Path(__file__).resolve().parent
    preparer = load(here / 'prepare-inputs.py', 'full_immutable_2848_to2895_source_inverse', PREPARER_SHA)
    binding = load(a.binding, 'full_actual2895_build_reader', BINDING_SHA)
    process = load(a.inputs / 'current_runtime_process.py', 'original_pidfd_complete_process_reader', PROCESS_SHA)
    producer_paths = [Path(__file__).resolve(), here / 'prepare-inputs.py', a.binding, a.manifest, a.admission]
    producers_before = {str(path): pin(path) for path in producer_paths}
    save(out / 'producer-inputs-before.json', producers_before)
    input_before = preparer.verify(a.basis, a.manifest, a.binding, a.inputs)
    need(input_before == json.loads(a.admission.read_bytes()), 'complete previously recorded source admission')
    save(out / 'complete-source-admission-before.json', input_before)
    reader = a.inputs / 'reader-repository/tools/current_runtime/linker_image16_v1/application_reader.py'
    bound_before = binding.bind(a.build / 'build.json', a.build / 'native/heptatorch', artifact_reader=reader)
    save(out / 'complete-build-binding-before.json', bound_before)
    need(bound_before['source_sha256'] == SOURCE_SHA and bound_before['native_sha256'] == NATIVE_SHA,
         'actual2895 source and ELF, without prior image qualification transfer')
    run_dir = out / 'process'; run_dir.mkdir()
    command = [sys.executable, '-I', '-S', '-B', str(a.inputs / 'run-all.py'),
               '--build', str(a.build), '--output', str(out / 'groups')]
    save(run_dir / 'request.json', dict(argv=command, cwd=str(a.inputs), timeout_seconds=14400,
        exact_original_populations=8, exact_original_cases=816, basis_version=2848,
        candidate_version=2895, old2876_unknown_job_restarted=False))
    start = time.monotonic(); terminal = None; error = None
    try:
        terminal = process.execute(command, run_dir, 14400, cwd=a.inputs)
        save(run_dir / 'terminal.json', terminal)
    except BaseException as caught:
        error = caught
        save(out / 'execution-error.json', dict(type=type(caught).__name__, message=str(caught),
                                               traceback=traceback.format_exc()))
    finally:
        bound_after = binding.bind(a.build / 'build.json', a.build / 'native/heptatorch', artifact_reader=reader)
        save(out / 'complete-build-binding-after.json', bound_after)
        input_after = preparer.verify(a.basis, a.manifest, a.binding, a.inputs)
        save(out / 'complete-source-admission-after.json', input_after)
        producers_after = {str(path): pin(path) for path in producer_paths}
        save(out / 'producer-inputs-after.json', producers_after)
        need(bound_before == bound_after and input_before == input_after and producers_before == producers_after,
             'whole cold artifacts, source inverses and every original input unchanged')
    if error is not None:
        raise error
    clean = (terminal['started'] and terminal['exit_code'] == 0 and terminal['stdout_EOF']
             and terminal['stderr_EOF'] and terminal['stderr_bytes'] == 0 and not terminal.get('timed_out')
             and not terminal.get('forced_cleanup') and not terminal.get('cleanup_errors')
             and not terminal.get('running_descendants_after_cleanup'))
    need(clean, 'entire actual816 child exited successfully with both EOF and all exact-PID cleanup checks')
    result = json.loads((out / 'groups/summary.json').read_bytes())
    need(result['status'] == 'PASS_ACTUAL2895_ALL816_UNCHANGED_NATIVE_REGRESSIONS'
         and result['cases'] == 816 and len(result['populations']) == 8,
         'all eight complete original populations passed on actual2895')
    expected = json.loads((a.inputs / 'population-manifest.json').read_bytes())['populations']
    need([(r['population'], r['cases']) for r in result['populations']] ==
         [(r['name'], r['cases']) for r in expected], 'exact eight original populations, no subset substitution')
    need(result['source_sha256'] == SOURCE_SHA and result['native_sha256'] == NATIVE_SHA
         and result['actual_native_executed'] and not result['prior_native_PASS_transferred'],
         'exact actual source/image execution identity')
    need(result['all_original_numerical_and_owner_predicates_unchanged']
         and result['complete_original_and2895_artifact_binding_before_after']
         and len(result['complete_owner_readback']) == 8
         and all(r['all_paths_lengths_SHA256_GZIP_CRC_and_EOF_verified']
                 for r in result['complete_owner_readback']), 'every complete original response and Owner gate')
    report = dict(status='PASS_ACTUAL2895_ALL816_COMPLETE_ORIGINAL_NATIVE_GATES',
        cases=816, populations=8, frames=result['frames'], owner_snapshots=result['owner_snapshots'],
        owner_logical_bytes=result['owner_logical_bytes'], native_sha256=NATIVE_SHA, source_sha256=SOURCE_SHA,
        complete_original_summary=pin(out / 'groups/summary.json'), terminal=terminal,
        elapsed_seconds=time.monotonic()-start,
        max_child_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
        full55_object56_native_process15_input3_outer_process_binding_before_after=True,
        exact_154_original_numerical_observer_reference_files_unchanged=True,
        four_profile_wrappers_complete_2848_source_inverses=True,
        all_original_numerical_Version_held_storage_Owner_release_assertions_preserved=True,
        all_unique_Owner_capsules_full_SHA_length_GZIP_CRC_EOF_read=True,
        immutable_reference_files_reused=True, new_Torch_reference_execution=False,
        baseline2849_wrapper_reconstructed=False, old2876_unknown_job_restarted=False,
        prior_native_PASS_transferred=False, full_pytorch_rewrite_complete=False)
    save(out / 'qualification.json', report)
    print(json.dumps(report), flush=True)


if __name__ == '__main__':
    main()
