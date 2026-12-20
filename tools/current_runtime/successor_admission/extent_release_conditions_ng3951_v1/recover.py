#!/usr/bin/env python3
"""Restore complete release evidence and freshly replay the corrected conditional model."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import time
import traceback


def need(value, message):
    if not value:
        raise ValueError('release portable recovery: ' + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def identity(s):
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def read(path):
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, 'ordinary canonical package or evidence file')
    raw = path.read_bytes()
    need(identity(path.lstat()) == identity(before), 'complete stable read')
    return raw


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    path.chmod(0o644)
    need(read(path) == raw, 'whole saved recovery record')


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'nonoptimized isolated Python -I -S -B')
    package = Path(__file__).resolve().parent
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists() and not output.is_relative_to(package),
         'fresh separate portable output')
    output.mkdir(parents=True)
    started = time.monotonic()
    result = dict(schema='heptatorch.extent-release.portable-recovery.v1', status='FAIL_PORTABLE_RELEASE_RECOVERY',
        native_executed=False, Torch_executed=False, source33_admitted=False,
        whole_original35_qualified=False, global_memory_induction_complete=False,
        caller_ownership_composition_complete=False, default_runtime_promoted=False,
        full_rewrite_complete=False)
    try:
        index_raw = read(package / 'package.json')
        index = json.loads(index_raw)
        need(index['schema'] == 'heptatorch.extent-release.complete-publication.v1'
             and len(index['archives']) == 1 and index['archives'][0]['name'] == 'complete-originals',
             'one complete frozen original input closure')
        tools = {}
        for row in index['tools']:
            name = row['path']
            need(name in {'archive_io.py', 'capsule.py', 'evidence.py', 'recover.py', 'replay.py', 'transport.py'},
                 'closed publication tool population')
            value = read(package / name)
            need(pin(value) == row['pin'] and name not in tools, 'whole frozen tool identity')
            tools[name] = value
            save(output / 'portable-control' / name, value)
        need(len(tools) == 6, 'all six complete publication tools')
        save(output / 'portable-control/package.executed.json', index_raw)
        codec_raw = read(package / 'codec-derivation.json')
        need(pin(codec_raw) == index['codec_derivation'], 'whole shared-codec derivation')
        codec = json.loads(codec_raw)
        retained = read(package / 'retained-codecs/owner-recover.py')
        derived = [x for x in codec['files'] if x['path'] == 'archive_io.py']
        need(len(derived) == 1 and pin(retained) == derived[0]['source'], 'entire retained shared decoder source')
        row = derived[0]
        prefix = retained.split(row['prefix_delimiter'].encode())[0]
        need(prefix.count(row['replace_before'].encode()) == 1
             and prefix.replace(row['replace_before'].encode(), row['replace_after'].encode(), 1) == tools['archive_io.py'],
             'exact shared decoder derivation')
        for row in codec['files']:
            if row['path'] in ('capsule.py', 'transport.py'):
                need(pin(tools[row['path']]) == row['source'], 'unchanged complete shared archive codec')
        save(output / 'portable-control/codec-derivation.json', codec_raw)
        save(output / 'portable-control/retained-owner-recover.py', retained)
        archive_io = module(output / 'portable-control/archive_io.py', 'release_archive_io')
        evidence = module(output / 'portable-control/evidence.py', 'release_preserved_evidence')
        restored = archive_io.restore_archive(package, index['archives'][0], output)
        need(restored['logical_files'] == 562 and restored['logical_bytes'] == 102310884,
             'entire original release publication population')
        originals = output / 'restored/complete-originals'
        preserved = evidence.validate(originals)
        save(output / 'preserved-evidence-verification.json', enc(preserved))
        command = [sys.executable, '-I', '-S', '-B', str(output / 'portable-control/replay.py'),
                   '--source', str(originals / 'root-v2'), '--output', str(output / 'fresh-execution')]
        save(output / 'portable-control/request.json', enc(dict(argv=command,
             original_child_timeout_seconds=300, extra_total_wall_timeout=False,
             native_or_Torch_requested=False)))
        begin = time.monotonic()
        process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, start_new_session=True)
        stdout, stderr = process.communicate()
        save(output / 'portable-control/stdout', stdout)
        save(output / 'portable-control/stderr', stderr)
        terminal = dict(argv=command, pid=process.pid, exit_code=process.returncode,
            elapsed_seconds=time.monotonic()-begin, stdout=pin(stdout), stderr=pin(stderr),
            stdout_EOF=True, stderr_EOF=True, forced_cleanup=False)
        save(output / 'portable-control/terminal.json', enc(terminal))
        need(process.returncode == 0 and not stderr, 'complete fresh corrected-model execution')
        fresh = output / 'fresh-execution'
        checked = evidence.validate_record(originals / 'root-v2', fresh / 'actual', fresh, 2, live_identity=True)
        save(output / 'fresh-evidence-verification.json', enc(checked))
        for name in evidence.GOLD[2]:
            need(read(fresh / 'actual' / name) == read(originals / 'root-v2/actual-v2' / name),
                 'every corrected-model complete proof byte equals original actual')
        for name in ('b5', 'b10'):
            need(read(fresh / 'actual/controls' / ('exhausted-' + name + '.json'))
                 == read(originals / 'independent-v1/index-domain-diagnostic' / (name + '.json')),
                 'complete original independent boundary finding replayed exactly')
        need(read(fresh / 'replay.executed.py') == tools['replay.py'], 'actual fresh replay wrapper bytes')
        for name, value in tools.items():
            need(read(package / name) == value and read(output / 'portable-control' / name) == value,
                 'all package and executed tool bytes unchanged')
        archives = [restored]
        optional = package / 'archives/portable-review/index.json'
        if optional.exists():
            archives.append(archive_io.restore_archive(package, dict(name='portable-review',
                path='archives/portable-review/index.json', pin=pin(read(optional))), output))
        result.update(status='PASS_COMPLETE_RELEASE_RESTORATION_AND_FRESH_CORRECTED_MODEL_REPLAY',
            package=pin(index_raw), archives=archives,
            logical_originals_restored=sum(x['logical_files'] for x in archives),
            logical_original_bytes_restored=sum(x['logical_bytes'] for x in archives),
            complete_preserved_evidence=pin(enc(preserved)), fresh_actual_evidence=pin(enc(checked)),
            fresh_actual_report=pin(read(fresh / 'actual/report.json')),
            all_three_complete_proof_objects_byte_equal=True,
            both_complete_boundary_traces_equal_original_discovery=True,
            original_child_timeout_seconds=300, extra_total_wall_timeout=False,
            original_v1_complete_domain_claim_remains_withdrawn=True,
            newly_restored_physical_identities_not_original_qualification=True,
            optional_portable_review_restored=optional.exists())
    except BaseException:
        result['error'] = traceback.format_exc()
    result['elapsed_seconds'] = time.monotonic()-started
    save(output / 'report.json', enc(result))
    print(json.dumps(dict(status=result['status'], report=pin(enc(result)),
                         elapsed_seconds=result['elapsed_seconds'])), flush=True)
    return 0 if result['status'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())
