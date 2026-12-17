#!/usr/bin/env python3
"""Restore complete pinned compiler support and both legacy linker input profiles."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import tarfile

ARCHIVE_GIT = 'f55c3b37f5ca5156d1bdefe001074d1f58adc49c'
MANIFEST_GIT = 'c33f23f0e01c25c1e7c0e427b0b3eb4ed31c375e'
CONTRACT_SHA = '8cbf1595eeaef6280621120dd407066ae4f992ff9f9129f3404f8c36965a304c'
PREFIX = 'executed/fixed-toolchain-cold02/hepta-stack-budget/'

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--history', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    history = args.history.resolve(strict=True)
    archive_path, manifest_path = history / 'complete.tar.xz', history / 'manifest.json'
    archive_fact, manifest_fact = identity(archive_path.read_bytes()), identity(manifest_path.read_bytes())
    need(archive_fact['bytes'] == 7078076 and archive_fact['git_blob_sha1'] == ARCHIVE_GIT,
         'whole fixed historical archive Git object')
    need(manifest_fact['bytes'] == 586300 and manifest_fact['git_blob_sha1'] == MANIFEST_GIT,
         'whole fixed original archive manifest Git object')
    manifest = json.loads(manifest_path.read_bytes())['files']

    def read_member(archive, name):
        member = archive.getmember(name)
        pin = manifest[name]
        need(member.isfile() and member.mode == pin['mode'] and member.size == pin['bytes'], 'original member metadata')
        raw = archive.extractfile(member).read()
        fact = identity(raw)
        need(all(fact[key] == pin[key] for key in ('bytes', 'sha256')), 'entire original member: ' + name)
        return raw

    output = args.output.absolute()
    need(output.resolve() == output, 'canonical new output')
    output.mkdir(parents=True, exist_ok=False)
    with tarfile.open(archive_path, 'r:xz') as archive:
        names = [member.name for member in archive.getmembers()]
        need(len(names) == len(set(names)), 'unique original archive members')
        mapping = json.loads(read_member(archive, 'captured-input-map.json'))
        contract = json.loads(read_member(archive, 'captured-inputs/0140-HIA_SELFHOST_CORE_SUPPORT.json'))
        need(manifest['captured-inputs/0140-HIA_SELFHOST_CORE_SUPPORT.json']['sha256'] == CONTRACT_SHA,
             'whole fixed official source contract')
        selected, official = {}, {}
        for relative, digest in contract['source_identity']['files'].items():
            if not relative.startswith(('hepta/', 'tools/')):
                continue
            matches = [(name, row) for name, row in mapping.items()
                       if name.endswith('/' + relative) and row['sha256'] == digest]
            need(len(matches) == 1, 'one original official file: ' + relative)
            original_path, row = matches[0]
            need({key: row[key] for key in ('bytes', 'mode', 'sha256')} == manifest[row['member']],
                 'original member and original path identity agree')
            need(row['member'] not in selected, 'one source member')
            selected[row['member']] = 'upstream/' + relative
            official[relative] = dict(recorded_original_path=original_path, **row)
        need(len(official) == 413, 'all official authoring support files')
        for relative in ('native/stack-module-compiler', 'native/stack-linker-linker', 'native/stack-linker-runtime',
                         'sources/linker-linker/authoring.txt', 'sources/linker-linker/source.hepta',
                         'sources/linker-linker/startup-prefix.bin', 'sources/linker-linker/startup.json',
                         'sources/linker-runtime/authoring.txt', 'sources/linker-runtime/source.hepta',
                         'sources/linker-runtime/startup-prefix.bin', 'sources/linker-runtime/startup.json',
                         'native/linkers-generation-1/runtime.hepta',
                         'native/stack-linker-session', 'sources/linker-session/source.hepta',
                         'sources/linker-session/authoring.txt', 'sources/linker-session/startup-prefix.bin',
                         'sources/linker-session/startup.json', 'native/linkers-generation-1/session.hepta'):
            selected[PREFIX + relative] = 'stack-build/' + relative
        selected['captured-inputs/0124-startup.py'] = 'startup.py'
        selected['captured-inputs/0140-HIA_SELFHOST_CORE_SUPPORT.json'] = 'upstream/docs/HIA_SELFHOST_CORE_SUPPORT.json'
        need(len(selected) == len(set(selected.values())) == 433, 'complete selected input population')
        actual = {}
        for name, destination in selected.items():
            relative = PurePosixPath(destination)
            need(not relative.is_absolute() and '..' not in relative.parts and str(relative) == destination,
                 'canonical safe destination')
            raw = read_member(archive, name)
            path = output / destination
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as stream:
                stream.write(raw)
            path.chmod(manifest[name]['mode'])
            need(path.read_bytes() == raw and stat.S_IMODE(path.stat().st_mode) == manifest[name]['mode'],
                 'whole restored input and mode')
            actual[name] = dict(destination=destination, **manifest[name])
    need(identity(archive_path.read_bytes()) == archive_fact and identity(manifest_path.read_bytes()) == manifest_fact,
         'whole original archive and manifest unchanged')
    report = dict(schema='heptatorch.runtime-linker-image16.fixed-input-recovery.v2',
        status='PASS_ALL_433_FIXED_BOOTSTRAP_AND_LEGACY_PROFILE_INPUTS',
        original_archive=dict(path=str(archive_path), **archive_fact),
        original_manifest=dict(path=str(manifest_path), **manifest_fact),
        official_upstream_files=official, files=actual, selected_files=len(actual),
        native_executed=False, numerical_qualification_transferred=False)
    (output / 'recovery.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps(dict(status=report['status'], files=len(actual), official_files=len(official),
                         bytes=sum(row['bytes'] for row in actual.values()))))

if __name__ == '__main__':
    main()
