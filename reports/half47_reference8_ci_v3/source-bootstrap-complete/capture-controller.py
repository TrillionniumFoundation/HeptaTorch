#!/usr/bin/env python3
"""Freeze the complete source/bootstrap originals; never rerun their qualification."""
import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import traceback

def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--source-root', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    source = a.source_root.resolve(strict=True)
    out = a.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    fixed = source / 'repository/tests/fixed_torch_ci_v2'
    s = importlib.util.spec_from_file_location('capture_complete_common', fixed / 'common.py')
    common = importlib.util.module_from_spec(s)
    s.loader.exec_module(common)
    need = common.need
    report = dict(status='RUNNING', original_qualification_reexecuted=False,
                  actual_reference_cases_executed=0, Torch_executed=False, native_executed=False)
    try:
        need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
             'actual isolated complete capture controller')
        original_files = common.physical_files(source)
        need(len(original_files) == 32, 'all original source and bootstrap physical files')
        original_inputs = {str(path): common.identity(path) for path in original_files.values()}
        source_manifest = common.source_manifest(fixed, '39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46')
        common.source_manifest(source / 'repository/tests/half47_reference8_ci_v3',
                               'bf4860694235b8126f844b5f4594b527bbbc4895a03ab5d96993b0cb35dd2cf6')
        producer = out / 'producer'
        producer.mkdir()
        for name, path in sorted(common.physical_files(fixed).items()):
            destination = producer / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            with destination.open('xb') as target:
                target.write(common.read(path))
            destination.chmod(common.identity(path)['mode'])
            need(common.simple(common.identity(destination)) == common.simple(common.identity(path)),
                 'complete exact independent producer copy')
        need(len(common.physical_files(producer)) == 11, 'all11 original unchanged source files')
        common.source_manifest(producer, '39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46')
        process = common.module(producer / 'basis-process.py', 'complete_capture_pidfd',
            dict(bytes=9586, sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'))
        processes = []
        def execute(name, command):
            directory = out / 'processes' / name
            directory.mkdir(parents=True)
            intent = dict(argv=command, cwd=str(out))
            common.save(directory / 'request-intent.json', intent)
            receipt = process.execute(command, directory, 300, cwd=out, mirror_stderr=False)
            need(common.complete_receipt(receipt, command)
                 and json.loads(common.read(directory / 'runner.json')) == receipt,
                 'complete real capture or packet-only restore terminal')
            for channel in ('stdout', 'stderr'):
                need(common.simple(common.identity(directory / ('runner.' + channel)))
                     == dict(bytes=receipt[channel + '_bytes'], sha256=receipt[channel + '_sha256']),
                     'entire actual process stream')
            processes.append(dict(name=name, intent=intent, process=receipt))
        package = out / 'package'
        execute('capture', [sys.executable, '-I', '-S', '-B', str(producer / 'freeze.py'),
            '--environment', str(source), '--observation', str(out / 'no-second-observation-tree'),
            '--output', str(package)])
        archive = json.loads(common.read(package / 'archive.json'))
        files = json.loads(common.read(package / 'files.json'))
        need(archive['file_count'] == files['file_count'] == 43,
             'all32 physical originals plus11 independent exact producer files')
        restored = out / 'restored'
        execute('packet-only-restore', [sys.executable, '-I', '-S', '-B', str(package / 'unfreeze.py'),
            '--package', str(package), '--manifest-sha256', common.identity(package / 'archive.json')['sha256'],
            '--output', str(restored)])
        restore = json.loads(common.read(out / 'restored-restore-report.json'))
        need(restore['files'] == 43 and restore['original_absolute_paths_read'] is False
             and restore['qualification_replayed'] is False, 'all originals recovered from packet only')
        for name, path in sorted(original_files.items()):
            copy = restored / 'environment' / name
            found = common.identity(copy)
            expected = original_inputs[str(path)]
            need(common.simple(found) == common.simple(expected) and found['mode'] == expected['mode'],
                 'every restored original byte and original mode equals its source')
        common.unchanged(original_inputs)
        need(sorted(common.physical_files(source)) == sorted(original_files),
             'entire original physical population unchanged')
        report.update(status='PASS_COMPLETE32_ORIGINALS_AND11_PRODUCER_FROM_PACKET_ONLY',
            original_files=32, complete_files=43, original_inputs=original_inputs,
            producer_source_manifest=source_manifest, archive=archive, processes=processes,
            restore_report=common.identity(out / 'restored-restore-report.json'),
            original_physical_population_unchanged=True,
            actual_Torch_reference_qualified=False, original47_qualified=False, original239_qualified=False)
    except BaseException as error:
        report.update(status='FAIL_COMPLETE_SOURCE_BOOTSTRAP_CAPTURE',
            error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    common.save(out / 'report.json', report)
    print(json.dumps({k: report.get(k) for k in ('status','original_files','complete_files','error')}), flush=True)
    return 0 if report['status'] == 'PASS_COMPLETE32_ORIGINALS_AND11_PRODUCER_FROM_PACKET_ONLY' else 1

if __name__ == '__main__':
    raise SystemExit(main())
