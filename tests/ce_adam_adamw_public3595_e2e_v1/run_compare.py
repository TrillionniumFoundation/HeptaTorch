#!/usr/bin/env python3
"""Supervise the frozen pure public12 reader; launch neither numerical backend."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback

SUPERVISOR = dict(bytes=9586, sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
SOURCE_MANIFEST = dict(bytes=5550, sha256='5888f13eb0bab8917c6e124b078a7f9cf7091ce0293751ed4425a7fa3a74e7b4')
SOURCE_PROOF = dict(bytes=6132, sha256='3bd354ec62ba5b00e4881a84e99ee38f8219e943e3b997e34f1fea7b287d7f4d')
REFERENCE_OUTER = dict(bytes=16893, sha256='d984dd43e42693cf603a78cac7c5631d56e9400add40a8c6d0dbb8caae088519')
REFERENCE = dict(bytes=753398, sha256='b14dd1d04c10c5aa5c031495421e31b9a2be342e9ec43234d33aaf1d6886c86b')
NATIVE = dict(bytes=13115392, sha256='877b59840454996307adf1cce9fcbdb04907398e8de589ecf6d633ab0f56c6c7')
BAD = ('timed_out', 'execution_error', 'forced_cleanup', 'cleanup_errors',
       'terminated_process_groups', 'running_descendants_after_cleanup')


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(), 'ordinary complete input')
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key) for key in
         ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')), 'stable complete input')
    return raw


def save(path, value):
    with Path(path).open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('source', 'native', 'reference', 'source-proof', 'supervisor', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--native-outer-bytes', type=int, required=True)
    parser.add_argument('--native-outer-sha256', required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'original isolated checked comparison process')
    args.output.mkdir(parents=True, exist_ok=False)
    report = dict(schema='heptatorch.ce-adam-adamw-public3595.pure-comparison-supervision.v1',
                  status='FAIL_RETAINED', native_executed=False, Torch_executed=False,
                  independent_public_qualification=True, legacy_fourteen_field_Owner_qualification='OPEN',
                  full_PyTorch_rewrite_complete=False)
    inputs = {}
    try:
        def admit(path, wanted=None):
            raw = read(path)
            actual = pin(raw)
            if wanted is not None:
                need(actual == wanted, 'complete frozen comparison input ' + str(path))
            inputs[str(Path(path).resolve())] = actual
            return raw

        admit(Path(__file__))
        manifest = json.loads(admit(args.source / 'source-manifest.json', SOURCE_MANIFEST))
        for name, wanted in manifest['files'].items():
            admit(args.source / name, wanted)
        proof = json.loads(admit(args.source_proof, SOURCE_PROOF))
        need(proof['status'] == 'PASS_COMPLETE_PUBLIC12_SOURCE_AND_SAVED_CONTROLS' and proof['files'] == 32 and
             proof['source_manifest'] == SOURCE_MANIFEST and proof['fixed_reference'] == REFERENCE and
             not proof['native_executed'] and not proof['Torch_executed'], 'actual dual source admission')
        native_raw = admit(args.native / 'report.json', dict(bytes=args.native_outer_bytes, sha256=args.native_outer_sha256))
        native = json.loads(native_raw)
        need(native['status'] == 'PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY' and native['native'] == NATIVE and
             native['cases'] == 12 and native['cycles'] == 96 and native['snapshots'] == 1044 and native['frames'] == 4110,
             'complete current independent public native observations')
        admit(args.reference / 'report.json', REFERENCE_OUTER)
        admit(args.reference / 'actual-provenance/ce-optimizer-report.json', REFERENCE)
        admit(args.supervisor, SUPERVISOR)
        module_spec = importlib.util.spec_from_file_location('public12_original_process', args.supervisor)
        process = importlib.util.module_from_spec(module_spec)
        module_spec.loader.exec_module(process)
        argv = [sys.executable, '-I', '-S', '-B', str(args.source / 'compare.py'),
                '--source', str(args.source), '--native', str(args.native), '--reference', str(args.reference),
                '--output', str(args.output / 'comparison'), '--manifest-sha256', SOURCE_MANIFEST['sha256']]
        save(args.output / 'config.json', dict(argv=argv, cwd=str(args.source), timeout_seconds=1800,
             source_manifest=SOURCE_MANIFEST, source_proof=SOURCE_PROOF, native_outer=pin(native_raw),
             fixed_reference=REFERENCE, inputs=inputs, legacy_fourteen_field_Owner_qualification='OPEN',
             independent_public_qualification=True, neither_backend_launched=True))
        directory = args.output / 'process'
        directory.mkdir()
        terminal = process.execute(argv, directory, 1800, cwd=args.source)
        save(args.output / 'terminal.json', terminal)
        report['process'] = terminal
        for stream in ('stdout', 'stderr'):
            admit(directory / ('runner.' + stream), dict(bytes=terminal[stream + '_bytes'], sha256=terminal[stream + '_sha256']))
        need(terminal['started'] and terminal['exit_code'] == 0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and
             terminal['stderr_bytes'] == 0 and terminal['timeout_seconds'] == 1800 and
             not any(terminal.get(key) for key in BAD), 'all unchanged original comparison terminal predicates')
        comparison_raw = admit(args.output / 'comparison/report.json')
        comparison = json.loads(comparison_raw)
        counts = comparison['counters']
        need(comparison['status'] == 'PASS_CE_ADAM_ADAMW12_PUBLIC_FIELDS_AND_COMPLETE_TRAFFIC' and
             comparison['difference_count'] == 0 and not comparison['differences'] and comparison['cases'] == 12 and
             comparison['cycles'] == 96 and counts['snapshots'] == counts['replayed_snapshots'] == 1044 and
             counts['field_comparisons'] == 12528 and counts['float32_words'] == 4944 and counts['exact_i64_words'] == 48 and
             counts['replayed_frames'] == 4110 and comparison['audit'] == dict(process_attempts=0, Torch_import_attempts=0) and
             not comparison['native_executed_here'] and not comparison['Torch_executed_here'] and
             not comparison['process_memory_accessed'], 'complete actual pure public-field and wire join')
        for path, wanted in inputs.items():
            need(pin(read(path)) == wanted, 'all entire comparison inputs unchanged')
        report.update(status='PASS_SUPERVISED_PURE_ADAM_ADAMW12_PUBLIC_JOIN', comparison=pin(comparison_raw),
                      cases=12, cycles=96, counters=counts, difference_count=0, inputs=inputs,
                      source_manifest=SOURCE_MANIFEST, fixed_reference=REFERENCE, native=NATIVE,
                      original_process_source_unchanged=True, original_comparison_timeout_seconds=1800)
    except BaseException:
        report['error'] = traceback.format_exc()
    save(args.output / 'report.json', report)
    print(json.dumps({name: report.get(name) for name in ('status', 'cases', 'cycles', 'counters', 'difference_count', 'error')}), flush=True)
    return int(report['status'] != 'PASS_SUPERVISED_PURE_ADAM_ADAMW12_PUBLIC_JOIN')


if __name__ == '__main__':
    raise SystemExit(main())
