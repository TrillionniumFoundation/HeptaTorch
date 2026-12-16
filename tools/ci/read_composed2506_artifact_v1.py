#!/usr/bin/env python3
"""Read all original hosted ZIP/PAX evidence without extracting native code."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import sys
import tarfile
import time
import traceback
import zipfile

SOURCE = 'e7add973f53e3cf93e7b51efba174c60a0bed41a6d2a50c48e24c9df27e39a14'
NATIVE = 'cbb95a8f4bf109bcaf8c361e8f4c206730ef0847500a2df29bc4f7e78f1a44d1'
NAMES = {'evidence.tar.gz', 'evidence.tar.gz.manifest.jsonl.gz', 'evidence.tar.gz.verification.json'}
BLOCK = 1 << 20

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def identity(path):
    with path.open('rb') as stream:
        return {'bytes': path.stat().st_size, 'sha256': hashlib.file_digest(stream, 'sha256').hexdigest()}

def stable(path):
    s = path.stat()
    return (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)

def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')

class HashedReader:
    def __init__(self, stream):
        self.stream, self.count, self.digest = stream, 0, hashlib.sha256()
    def read(self, size=-1):
        data = self.stream.read(size)
        self.count += len(data)
        self.digest.update(data)
        return data
    def tell(self):
        return self.count

def read_archive(path, package, selected_names=()):
    """Verify every file byte, mode, link and both compression footers."""
    with zipfile.ZipFile(path) as outer:
        infos = outer.infolist()
        need(len(infos) == 3 and {i.filename for i in infos} == NAMES,
             'exact three original portable evidence members')
        need(all(not i.is_dir() and not i.flag_bits & 1 for i in infos),
             'regular unencrypted original evidence members')
        verification = outer.read('evidence.tar.gz.verification.json')
        need(len(verification) < BLOCK and json.loads(verification) == package,
             'original verification matches captured runner terminal record')
        manifest_bytes = outer.read('evidence.tar.gz.manifest.jsonl.gz')
        need(len(manifest_bytes) == package['manifest']['bytes']
             and sha(manifest_bytes) == package['manifest']['sha256'], 'whole compressed manifest')
        manifest = {}
        with gzip.open(io.BytesIO(manifest_bytes), 'rt', encoding='utf-8') as stream:
            for line in stream:
                row = json.loads(line)
                name = row.pop('path')
                relative = PurePosixPath(name)
                need(name not in manifest and not relative.is_absolute()
                     and '..' not in relative.parts and '\x00' not in name
                     and str(relative) == name, 'unique canonical relative entry')
                need(row['type'] in ('file', 'directory', 'symlink')
                     and isinstance(row['mode'], int) and 0 <= row['mode'] <= 0o7777,
                     'supported exact member type and mode')
                manifest[name] = row
        need(len(manifest) == package['entries']
             and sum(x['type'] == 'file' for x in manifest.values()) == package['files']
             and sum(x.get('bytes', 0) for x in manifest.values()) == package['original_bytes'],
             'whole original manifest denominator')
        selected, seen, file_bytes, files = {}, set(), 0, 0
        with outer.open('evidence.tar.gz') as compressed:
            counted = HashedReader(compressed)
            with gzip.GzipFile(fileobj=counted, mode='rb') as decoded:
                with tarfile.open(fileobj=decoded, mode='r|') as archive:
                    for member in archive:
                        need(member.name in manifest and member.name not in seen,
                             'one original tar member: ' + member.name)
                        row, expected = {'mode': member.mode}, manifest[member.name]
                        if member.isfile():
                            need(expected['type'] == 'file' and member.size == expected['bytes'],
                                 'complete original file length: ' + member.name)
                            digest, length, chunks = hashlib.sha256(), 0, []
                            keep = member.name in selected_names
                            need(not keep or member.size <= 32 * BLOCK, 'bounded selected JSON report')
                            with archive.extractfile(member) as source:
                                for block in iter(lambda: source.read(BLOCK), b''):
                                    digest.update(block)
                                    length += len(block)
                                    if keep:
                                        chunks.append(block)
                            row.update(type='file', bytes=length, sha256=digest.hexdigest())
                            file_bytes += length
                            files += 1
                            if keep:
                                selected[member.name] = b''.join(chunks)
                        elif member.isdir():
                            row.update(type='directory')
                        elif member.issym():
                            row.update(type='symlink', target=member.linkname)
                        else:
                            raise ValueError('unexpected original tar type: ' + member.name)
                        need(row == expected, 'all original bytes, mode and link: ' + member.name)
                        seen.add(member.name)
                # Drain the same stream: tar iteration can stop before gzip EOF.
                while decoded.read(BLOCK):
                    pass
            need(compressed.read(1) == b'', 'outer compressed member EOF')
            need(counted.count == package['archive']['bytes']
                 and counted.digest.hexdigest() == package['archive']['sha256'],
                 'complete original inner compressed archive')
        need(seen == set(manifest) and files == package['files']
             and file_bytes == package['original_bytes'], 'complete original member census')
        need(set(selected_names) == set(selected), 'every required original selected report')
        return manifest, selected, {'entries': len(seen), 'files': files,
            'original_file_bytes': file_bytes, 'all_member_bytes_modes_and_links_checked': True,
            'all_outer_zip_member_crcs_checked': True, 'manifest_gzip_crc_and_eof': True,
            'archive_gzip_crc_and_eof': True, 'inner_compressed_sha256_checked': True}

def check_native_build(native_build, manifest):
    units, processes = native_build['units'], native_build['processes']
    need(native_build['schema'] == 'heptatorch.complete-runtime-build.v1'
         and native_build['source_sha256'] == SOURCE and native_build['native_sha256'] == NATIVE
         and isinstance(units, list) and len(units) == 45
         and native_build['objects_reused'] is False and native_build['all_inputs_unchanged'] is True,
         'original complete cold native build')
    by_name = {row['name']: row for row in processes}
    need(len(by_name) == len(processes) == 46
         and set(by_name) == {unit['name'] for unit in units} | {'link'},
         '45 original compiler processes and one linker')
    for unit in units:
        need(unit['compiler_exit'] == 0 and unit['compiler_stderr_bytes'] == 0,
             'original unit compiler success')
        process = by_name[unit['name']]
        need(process['input_sha256'] == unit['source_sha256']
             and process['stdout_sha256'] == unit['object_sha256']
             and process['stdout_bytes'] == unit['object_bytes'], 'original unit/process binding')
    for name, process in by_name.items():
        need(process['started'] is True and process['exit_code'] == 0
             and process['stdout_EOF'] is process['stderr_EOF'] is True
             and process['stderr_bytes'] == 0 and process['stderr_sha256'] == sha(b''),
             'original complete successful compile/link process')
        paths = {'input': 'link.request.bin' if name == 'link' else name + '.hepta',
                 'stdout': 'heptatorch' if name == 'link' else name + '.o',
                 'stderr': 'link.stderr' if name == 'link' else name + '.stderr'}
        for field, path in paths.items():
            actual = manifest['application/native/' + path]
            need(actual['type'] == 'file'
                 and actual['bytes'] == process[field + '_bytes']
                 and actual['sha256'] == process[field + '_sha256'],
                 'every archived compiler/linker source and complete output: ' + path)
    need(manifest['application/native/runtime.hepta']['sha256'] == SOURCE
         and manifest['application/native/manifest.json']['sha256'] == native_build['manifest_sha256'],
         'complete original compiler source and partition manifest')

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--artifact', type=Path, required=True)
    p.add_argument('--completion-record', type=Path, required=True)
    p.add_argument('--population', choices=('core', 'layout1692', 'layout112', 'chain1032', 'version60', 'direct2088'), required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated assertion-enabled pure reader')
    artifact, completion = a.artifact.resolve(strict=True), a.completion_record.resolve(strict=True)
    need(artifact.is_file() and completion.is_file() and not a.output.exists(), 'regular inputs and fresh output')
    a.output.mkdir(parents=True, exist_ok=False)
    before = {str(x): stable(x) for x in (artifact, completion, Path(__file__))}
    started = time.monotonic()
    report = {'schema': 'heptatorch.composed2506.original-artifact-readback.v1',
        'status': 'FAIL_ORIGINAL_ARTIFACT_READBACK_INCOMPLETE', 'population': a.population,
        'native_executed_by_reader': False, 'torch_executed_by_reader': False,
        'new_numerical_execution_claimed': False, 'full_pytorch_rewrite_complete': False}
    save(a.output / 'report.json', report)
    try:
        captured = json.loads(completion.read_bytes())
        need(captured['schema'] == 'heptatorch.composed2506.hosted-completion.v1'
             and captured['source_sha256'] == SOURCE and captured['native_sha256'] == NATIVE,
             'captured exact2506 completion record')
        jobs = [x for x in captured['jobs'] if x['population'] == a.population]
        need(len(jobs) == 1 and jobs[0]['conclusion'] == 'success', 'one actual successful original job')
        job, original = jobs[0], jobs[0]['original_artifact']
        pin = {'bytes': original['size_in_bytes'], 'sha256': original['digest'].removeprefix('sha256:')}
        need(identity(artifact) == pin, 'every original GitHub artifact ZIP byte')
        package = job['runner_complete_archive_readback_from_decoded_log']
        names = {'application/build.json', 'application/native/build.json', 'gates/report.json'}
        if a.population == 'core':
            names.update('gates/native/' + x + '/report.json' for x in ('arg', 'logical', 'copy', 'clone', 'clone-cross'))
        elif a.population == 'layout1692':
            names.update(('gates/native/layout/report.json', 'gates/replay/layout/report.json'))
        else:
            names.update('gates/' + x for x in ('reference/report.json', 'native/report.json', 'replay/report.json', 'native/integration.json', 'replay/integration.json'))
            if a.population == 'chain1032':
                names.add('gates/controls/report.json')
        manifest, selected, census = read_archive(artifact, package, names)
        values = {key: json.loads(data) for key, data in selected.items()}
        build = values['application/build.json']
        need(build['schema'] == 'heptatorch.rankn-extensions.build.v4'
             and build['status'] == 'PASS_NATIVE_BUILD_ONLY' and build['functions'] == 2506
             and build['units'] == 45 and build['all_bound_inputs_unchanged'] is True,
             'complete original45-unit nine-stage native build')
        for name, expected in [('application/aggregate.hepta', {'bytes': 7813438, 'sha256': SOURCE}),
                               ('application/native/heptatorch', {'bytes': 9420800, 'sha256': NATIVE})]:
            need({k: manifest[name][k] for k in ('bytes', 'sha256')} == expected,
                 'actual complete archived source or ELF')
        need(build['source']['sha256'] == SOURCE and build['native']['sha256'] == NATIVE,
             'original CLI build source and ELF identities')
        native_build = values['application/native/build.json']
        check_native_build(native_build, manifest)
        gate = values['gates/report.json']
        terminal = job['terminal_gate_record_from_decoded_log']
        need(all(gate[key] == value for key, value in terminal.items()), 'original report matches complete terminal record')
        need(gate['all_inputs_unchanged'] is True and gate['native_executed'] is True,
             'original execution and complete source stability')
        runner_root = package['root'].rstrip('/') + '/'
        for key, row in gate['records'].items():
            need(row['path'].startswith(runner_root), 'original result belongs to archived root')
            relative = row['path'][len(runner_root):]
            need({k: manifest[relative][k] for k in ('bytes', 'sha256')} == {k: row[k] for k in ('bytes', 'sha256')},
                 'complete original report binding: ' + key)
            if relative in values:
                need(values[relative]['status'] == row['status'], 'original declared result status')
        for process in gate['processes']:
            need(process['exit_code'] == 0 and process['timed_out'] is False
                 and process['streams_complete'] is True, 'complete successful original coordinator child')
            for stream in ('stdout', 'stderr'):
                entry = manifest['gates/processes/' + process['name'] + '/' + stream + '.bin']
                need({k: entry[k] for k in ('bytes', 'sha256')} == process[stream], 'whole original child stream')
        if a.population == 'core':
            for key, count in (('arg', 766), ('logical', 959), ('copy', 1738), ('clone', 260)):
                value = values['gates/native/' + key + '/report.json']
                bound = value.get('build', value)
                need(value['cases'] == count and value['native_executed'] is True
                     and bound['source_sha256'] == SOURCE and bound['native_sha256'] == NATIVE,
                     'complete original same-image core population: ' + key)
            need(values['gates/native/clone/report.json']['backward_calls'] == 1040, 'all clone backward calls')
            cross = values['gates/native/clone-cross/report.json']
            need(cross['accepted_cases'] == 12 and cross['actual_backward_calls'] == 48
                 and cross['protocol_refusals'] == 26, 'complete original clone/layout interaction')
        elif a.population == 'layout1692':
            native, replay = (values['gates/' + x + '/layout/report.json'] for x in ('native', 'replay'))
            expected = captured['layout_scope_required_by_frozen_successful_coordinator']
            need(native['counts'] == replay['counts'] == expected
                 and native['full_population_executed'] is replay['full_population_executed'] is True,
                 'complete original1692 native and pure replay counts')
            need(replay['native_executed_by_reader'] is replay['torch_executed_by_reader'] is False,
                 'pure original layout reader')
        else:
            native, replay = (values['gates/' + x + '/report.json'] for x in ('native', 'replay'))
            bound = native['build']
            ni, ri = (values['gates/' + x + '/integration.json'] for x in ('native', 'replay'))
            need(bound == native['post_execution_build'] == replay['build'] == ni['build'] == ri['build'],
                 'all original complete graph build records identical')
            need(bound['source_sha256'] == SOURCE and bound['native_sha256'] == NATIVE
                 and bound['functions'] == 2506 and bound['complete_native_artifacts']['units'] == 45,
                 'exact original graph image')
            need(native['counts'] == replay['counts'] == ni['counts'] == ri['counts'] == terminal['counts']
                 and native['native_executed'] is native['actual_torch_differential'] is True
                 and replay['native_executed_by_reader'] is replay['torch_executed_by_reader'] is False,
                 'complete original graph counts and actual versus pure execution')
            reference = values['gates/reference/report.json']
            need(reference['cases'] == terminal['counts']['cases']
                 and reference['actual_torch_executed'] is True and reference['native_executed'] is False
                 and reference['immutable_installed_members'] == 12567, 'complete original actual reference custody')
        for name, data in selected.items():
            target = a.output / 'selected' / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            need(identity(target) == {k: manifest[name][k] for k in ('bytes', 'sha256')}, 'selected original report readback')
        need(before == {str(x): stable(x) for x in (artifact, completion, Path(__file__))}, 'all reader inputs unchanged')
        report.update(status='PASS_COMPLETE_ORIGINAL_ARCHIVE_AND_REPORT_BINDINGS',
            original_artifact={'id': original['id'], 'name': original['name'], **pin},
            source_sha256=SOURCE, native_sha256=NATIVE, run_id=job['run_id'], job_id=job['job_id'],
            archive_readback=census, selected_original_reports={k: {'bytes': len(v), 'sha256': sha(v)} for k, v in selected.items()},
            original_result_bindings=len(gate['records']), complete_original_child_processes=len(gate['processes']),
            original_terminal_gate=terminal, all_reader_inputs_unchanged=True, completion_record=identity(completion),
            reader=identity(Path(__file__)), qualification_transferred_to_successor=False)
    except BaseException:
        report.update(traceback=traceback.format_exc())
        raise
    finally:
        report['elapsed_seconds'] = time.monotonic() - started
        save(a.output / 'report.json', report)
    print(json.dumps({k: report[k] for k in ('status', 'population', 'archive_readback', 'original_result_bindings')}, sort_keys=True))

if __name__ == '__main__':
    main()
