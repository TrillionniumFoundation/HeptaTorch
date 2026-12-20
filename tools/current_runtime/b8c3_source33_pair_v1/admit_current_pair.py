#!/usr/bin/env python3
"""Apply the unchanged NG strict reader and compare all 66 new cold products."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import time
import traceback
import types

HERE = Path(__file__).resolve().parent
SOURCE = '36e91ef9c68841ced1b990c5408b280c41ecede770f32f0314c5f42daf7081f5'
IMAGE = 'b8c3ff762d47bb62ea0c4240f0bb5de10b9e1bae6aff9acbbf2fd3b1ad5b6933'
MANIFEST = '909931b2fcb111a87ceabab1b7dce4b19f1101d629e1d751e9dc15db5a1bfdc5'
BUILDER = '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
READER = 'e1369043489fad5aca8a6291f24187f564e4571774eb33b378df022587315dba'
BEFORE_BUILD = 'a43d56f4e710fa16154007e97755c0a2c68f7563d517d774655218335afda586'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def need(ok, message):
    if not ok:
        raise ValueError(message)


def physical(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, 'ordinary single-link file: ' + str(path))
    return dict(device=s.st_dev, inode=s.st_ino, mode=stat.S_IMODE(s.st_mode), bytes=s.st_size,
                mtime_ns=s.st_mtime_ns, ctime_ns=s.st_ctime_ns, links=s.st_nlink)


class Inputs:
    def __init__(self):
        self.records = {}
        self.raw = {}

    def bind(self, path, expected=None):
        path = Path(path)
        need(path.is_absolute() and path.resolve(strict=True) == path, 'canonical physical path: ' + str(path))
        before = physical(path)
        raw = path.read_bytes()
        need(physical(path) == before, 'input changed during read: ' + str(path))
        digest = sha(raw)
        need(expected is None or digest == expected, 'complete expected input digest: ' + str(path))
        spelling = str(path)
        if spelling in self.raw:
            need(raw == self.raw[spelling] and before == self.records[spelling]['physical'],
                 'input changed after first binding: ' + spelling)
        self.raw[spelling] = raw
        self.records[spelling] = dict(bytes=len(raw), sha256=digest, physical=before)
        return raw

    def recheck(self):
        for spelling, raw in list(self.raw.items()):
            need(self.bind(Path(spelling), sha(raw)) == raw, 'complete input recheck')


def put(path, value):
    with path.open('xb') as f:
        f.write(encoded(value))


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--first-build-sha256', required=True)
    parser.add_argument('--second-build-sha256', required=True)
    parser.add_argument('--controller-report-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         'isolated assertion-enabled -I -S -B reader')
    args.output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    inputs = Inputs()
    report = dict(schema='heptatorch.source33.actual-direct-cold-pair.v1', status='RUNNING',
                  source_sha256=SOURCE, native_sha256=IMAGE, manifest_sha256=MANIFEST,
                  source33_qualified=False, original35_qualified=False, canonical800_inverse_qualified=False,
                  source_inverse_required=True, historical_qualification_transferred=False,
                  numerical_qualification_granted=False, result_executable_executed=False,
                  Torch_executed=False, compiler_executed_by_reader=False, default_modified=False)
    try:
        inputs.bind(Path(__file__).resolve())
        controller = json.loads(inputs.bind(HERE / 'receipts/cold-controller/report.json', args.controller_report_sha256))
        need(controller['status'] == 'PASS_TWO_SEQUENTIAL_DIRECT_COLD_BUILDS_PENDING_ORIGINAL_READER'
             and controller['actual_tool_processes'] == 64 and len(controller['stages']) == 2,
             'two complete actual new controller stages')
        digests = (args.first_build_sha256, args.second_build_sha256)
        need([r['build_sha256'] for r in controller['stages']] == list(digests), 'explicit two receipt identities')
        candidate = HERE / 'candidate'
        manifest_path = candidate / 'tools/current_runtime/source/manifest.json'
        manifest_raw = inputs.bind(manifest_path, MANIFEST)
        manifest = json.loads(manifest_raw)
        need(manifest['runtime']['sha256'] == SOURCE and manifest['expected_native_sha256'] == IMAGE
             and manifest['runtime']['functions'] == 3748 and len(manifest['units']) == 31,
             'one actual fully pinned source/image population')
        inputs.bind(candidate / 'tools/current_runtime/build.py', BUILDER)
        qpath = candidate / 'tools/current_runtime/qualification.py'
        qraw = inputs.bind(qpath, READER)
        qualifier = types.ModuleType('actual36e91_unchanged_NG_strict_cold_reader')
        qualifier.__file__ = str(qpath)
        exec(compile(qraw, str(qpath), 'exec', dont_inherit=True, optimize=0), qualifier.__dict__)
        need(qualifier.PROFILE_BYTES == manifest_raw, 'original reader loaded exact bound manifest bytes')
        old = json.loads(inputs.bind(HERE / 'reference/previous-build.json', BEFORE_BUILD))
        directories = [HERE / 'native-first', HERE / 'native-second']
        need(directories[0] != directories[1] and not directories[0].is_relative_to(directories[1])
             and not directories[1].is_relative_to(directories[0]), 'independent non-nested cold roots')
        built = []
        for directory, digest in zip(directories, digests, strict=True):
            result = qualifier.admit_build(directory, inputs.bind, digest)
            need(result['limits'] == old['limits'] and len(result['limits']) == 14,
                 'all original14 native capacity limits remain exact')
            need(result['status'] == 'PASS_NATIVE_BUILD_ONLY' and len(result['units']) == 31
                 and len(result['processes']) == 32 and result['functions'] == 3748,
                 'complete original direct strict reader populations')
            for spelling, row in result['inputs'].items():
                raw = inputs.bind(Path(spelling), row['sha256'])
                need(len(raw) == row['bytes'], 'complete original producer input byte count')
            terminal = json.loads(inputs.bind(HERE / 'receipts' / directory.name / 'terminal.json'))
            need(terminal['exit_code'] == 0 and not terminal['timed_out'] and terminal['all_inputs_unchanged'],
                 'actual unchanged supervised cold completion')
            built.append(result)
        need(built[0]['units'] == built[1]['units'], 'complete ordered source/object inventories match')
        names = [entry['name'] + suffix for entry in manifest['units'] for suffix in ('.hepta', '.o')]
        names += ['runtime.hepta', 'manifest.json', 'link.request.bin', 'heptatorch']
        need(len(names) == len(set(names)) == 66, 'all66 original NG direct-pair products')
        products = []
        for name in names:
            left, right = [d / name for d in directories]
            first = inputs.bind(left)
            need(inputs.bind(right) == first, 'complete paired product bytes: ' + name)
            a, b = inputs.records[str(left)]['physical'], inputs.records[str(right)]['physical']
            need(a['mode'] == b['mode'] and (a['device'], a['inode']) != (b['device'], b['inode']),
                 'equal mode and independently created physical products: ' + name)
            products.append(dict(path=name, bytes=len(first), sha256=sha(first), mode=a['mode'],
                                 first_physical=a, second_physical=b, complete_bytes_equal=True,
                                 independent_physical_files=True))
        profile = dict(schema='heptatorch.successor.actual-two-cold-profile.v1',
                       build_directory=str(directories[0]), second_build_directory=str(directories[1]),
                       build_sha256=digests[0], second_build_sha256=digests[1],
                       source_sha256=SOURCE, native_sha256=IMAGE, source_manifest=str(manifest_path),
                       cold_build_manifest=str(directories[0] / 'manifest.json'), manifest_sha256=MANIFEST,
                       source_manifest_role='actual pinned source-partition input consumed by both direct cold builders',
                       functions=3748, units=31, object_order=[u['name'] for u in manifest['units']],
                       object_sha256={u['name']:u['object_sha256'] for u in built[0]['units']},
                       derived_qualification_sha256=READER, actual_original_direct_builder_sha256=BUILDER,
                       historical_native_PASS_transferred=False, numerical_qualification_granted=False,
                       build_metadata_projected=False, complete_new_source_inverse_still_required=True)
        inputs.recheck()
        put(args.output / 'actual-profile.json', profile)
        put(args.output / 'pair-products.json', dict(status='PASS_ALL66_COMPLETE_PRODUCT_PAIRS', products=products,
                                                     actual_compiler_linker_processes=64, objects_reused=False))
        report.update(status='PASS_ORIGINAL_STRICT_READER_AND_66_COMPLETE_PRODUCT_PAIRS_ONLY',
                      functions=3748, units=31, actual_compiler_linker_processes=64, complete_equal_product_pairs=66,
                      original_qualification_sha256=READER, entire_original_admit_build_unchanged=True,
                      all14_limits_unchanged=True, build_metadata_projected=False,
                      all_inputs_unchanged=True, inputs=inputs.records,
                      builds=[dict(path=str(d), sha256=h) for d,h in zip(directories,digests,strict=True)],
                      actual_profile_sha256=sha(encoded(profile)), products=products,
                      elapsed_seconds=time.monotonic()-started)
        put(args.output / 'report.json', report)
        print(json.dumps({k:report[k] for k in ('status','source_sha256','native_sha256','manifest_sha256',
                                              'actual_compiler_linker_processes','complete_equal_product_pairs',
                                              'actual_profile_sha256','elapsed_seconds')}, sort_keys=True))
        return 0
    except BaseException:
        report.update(status='FAIL_ORIGINAL_STRICT_READER_OR_COMPLETE_PAIR', error=traceback.format_exc(),
                      inputs=inputs.records, elapsed_seconds=time.monotonic()-started)
        put(args.output / 'report.json', report)
        print(report['error'], file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
