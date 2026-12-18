#!/usr/bin/env python3
"""Preserve exact source-only inputs and outputs; upload bounded immutable blobs.
No reference update, build, native program, or Torch execution.
"""
import base64
import hashlib
import io
import json
import lzma
import shutil
import stat
import subprocess
import sys
import tarfile
from pathlib import Path

SOURCE_ROOT = Path('/tmp/heptatorch-training3392-overlap2954-source-c10d-v1')
OUT = Path('/tmp/heptatorch-typed-overlap-training3470-preservation-c10d-v1')
REPO = 'TrillionniumFoundation/HeptaTorch'
CHUNK = 1048576


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def physical(s):
    return {k: getattr(s, k) for k in
            ('st_dev', 'st_ino', 'st_size', 'st_mode', 'st_mtime_ns', 'st_ctime_ns', 'st_nlink')}


def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(), 'ordinary whole input')
    raw = path.read_bytes()
    need(physical(before) == physical(path.lstat()) and len(raw) == before.st_size, 'stable complete input')
    return raw, before


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + '\n')


def git_sha(raw):
    return hashlib.sha1(('blob ' + str(len(raw)) + '\0').encode() + raw).hexdigest()


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, 'isolated source preservation')
    need(shutil.disk_usage('/tmp').free >= 20 * 1024 ** 3 + 256 * 1024 ** 2, '20GiB free-space floor')
    OUT.mkdir(exist_ok=False)
    report_raw, _ = read(SOURCE_ROOT / 'source-v1/report.json')
    source_report = json.loads(report_raw)
    need(source_report['status'] == 'PASS_COMPLETE_3392_AND_2954_BYTE_INVERSES_ALL3470_SOURCE_ONLY'
         and source_report['complete3392_byte_inverse'] is True and source_report['complete2954_byte_inverse'] is True,
         'entire actual source report')
    need(source_report['source'] == dict(bytes=11491228, sha256='b3604c4569ac1f2212745d71ccf510d1c459c6a0ae79ef72ffc725615afda6dc'), 'fixed candidate')
    rows, originals, seen = [], {}, {}

    def add(path, name, role):
        path = path.resolve(strict=True)
        if str(path) in seen:
            seen[str(path)]['roles'].append(role)
            return
        raw, s = read(path)
        row = dict(path=name, original_path=str(path), roles=[role],
                   mode=stat.S_IMODE(s.st_mode), physical_identity=physical(s), **pin(raw))
        need(name not in originals, 'distinct archive member names')
        rows.append(row); originals[name] = raw; seen[str(path)] = row

    for path in sorted(SOURCE_ROOT.rglob('*')):
        if path.is_dir():
            continue
        add(path, 'execution/' + path.relative_to(SOURCE_ROOT).as_posix(), 'actual-source-producer-output')
    for index, (name, expected) in enumerate(sorted(source_report['source_inputs'].items())):
        path = Path(name); raw, s = read(path)
        need(pin(raw) == {k: expected[k] for k in ('bytes', 'sha256')}
             and stat.S_IMODE(s.st_mode) == expected['mode']
             and physical(s) == expected['physical_identity'], 'complete source input still unchanged')
        add(path, 'original-inputs/' + str(index).zfill(2) + '/' + path.name, 'exact-source-admission-input')
    roots = {
        'first-parent-comparison': Path('/tmp/heptatorch-prior-source2954-joint3392-audit-c10d-v1'),
        'common2876-ancestry': Path('/tmp/heptatorch-prior-common2876-training3392-audit-c10d-v1'),
    }
    for label, root in roots.items():
        for path in sorted(root.rglob('*')):
            if path.is_dir():
                continue
            add(path, label + '/' + path.relative_to(root).as_posix(), 'prior-complete-source-audit')
    add(Path(__file__), 'preservation/preserve_and_transport.py', 'this-complete-preserver')
    manifest = json.dumps(dict(schema='complete3470-source-originals.v1', files=rows), sort_keys=True, indent=2).encode() + b'\n'
    archive = OUT / 'HeptaTorch_Training3392_TypedOverlap2954_Source3470_CompleteOriginals_v1.tar.xz'
    with tarfile.open(archive, 'x:xz', preset=9, format=tarfile.PAX_FORMAT) as tar:
        for row in rows:
            info = tarfile.TarInfo(row['path']); info.size = row['bytes']; info.mode = row['mode']; info.mtime = 0
            tar.addfile(info, io.BytesIO(originals[row['path']]))
        info = tarfile.TarInfo('archive-manifest.json'); info.size = len(manifest); info.mode = 0o644; info.mtime = 0
        tar.addfile(info, io.BytesIO(manifest))
    observed = set()
    with tarfile.open(archive, 'r:xz') as tar:
        for member in tar:
            need(member.isfile() and member.name not in observed, 'entire regular unique archive population')
            observed.add(member.name)
            raw = tar.extractfile(member).read()
            if member.name == 'archive-manifest.json':
                need(raw == manifest and member.mode == 0o644, 'complete embedded manifest')
            else:
                expected = next(row for row in rows if row['path'] == member.name)
                need(raw == originals[member.name] and pin(raw) == {k: expected[k] for k in ('bytes', 'sha256')}
                     and member.mode == expected['mode'], 'complete original member bytes and mode')
    need(observed == set(originals) | {'archive-manifest.json'}, 'all archived members read')
    tar_sha = hashlib.sha256(); tar_bytes = 0
    with lzma.LZMAFile(archive) as stream:
        while chunk := stream.read(1048576):
            tar_sha.update(chunk); tar_bytes += len(chunk)
        need(stream.read(1) == b'', 'complete XZ CRC and EOF')
    for row in rows:
        raw, s = read(Path(row['original_path']))
        need(raw == originals[row['path']] and physical(s) == row['physical_identity'], 'every original unchanged after packaging')
    archive_raw, _ = read(archive)
    readback = dict(status='PASS_COMPLETE_SOURCE3470_ORIGINALS_ARCHIVE', archive=dict(path=str(archive), **pin(archive_raw)),
                    original_files=len(rows), original_bytes=sum(row['bytes'] for row in rows),
                    members=len(observed), full_tar=dict(bytes=tar_bytes, sha256=tar_sha.hexdigest()),
                    full_XZ_CRC_and_EOF=True, all_original_inputs_unchanged=True,
                    numerical_qualification_added=False, manifest=pin(manifest))
    save(OUT / 'archive-readback.json', readback)
    (OUT / 'archive-manifest.json').write_bytes(manifest)
    gh = shutil.which('gh'); need(gh is not None, 'existing official gh executable')
    parts = []
    for index, offset in enumerate(range(0, len(archive_raw), CHUNK)):
        piece = archive_raw[offset:offset+CHUNK]
        stem = OUT / ('part-' + str(index).zfill(2))
        payload = json.dumps(dict(content=base64.b64encode(piece).decode(), encoding='base64')).encode()
        request = [gh, 'api', '--method', 'POST', 'repos/' + REPO + '/git/blobs', '--input', '-']
        post = subprocess.run(request, input=payload, capture_output=True, timeout=120, check=False)
        stem.with_suffix('.post.stdout').write_bytes(post.stdout); stem.with_suffix('.post.stderr').write_bytes(post.stderr)
        need(post.returncode == 0, 'immutable blob POST failed for ' + str(index))
        result = json.loads(post.stdout); expected_git = git_sha(piece)
        need(result['sha'] == expected_git, 'complete returned Git blob identity')
        get = subprocess.run([gh, 'api', 'repos/' + REPO + '/git/blobs/' + expected_git], capture_output=True, timeout=120, check=False)
        stem.with_suffix('.get.stdout').write_bytes(get.stdout); stem.with_suffix('.get.stderr').write_bytes(get.stderr)
        need(get.returncode == 0, 'immutable whole blob GET failed for ' + str(index))
        fetched = json.loads(get.stdout)
        recovered = base64.b64decode(fetched['content'])
        need(fetched['sha'] == expected_git and fetched['encoding'] == 'base64'
             and fetched['size'] == len(piece) and recovered == piece, 'entire fresh server blob readback')
        parts.append(dict(index=index, offset=offset, **pin(piece), git_blob=expected_git))
        save(OUT / 'transport-progress.json', dict(archive=readback['archive'], completed_parts=parts,
             complete=offset+len(piece)==len(archive_raw), ref_changed=False))
    report = dict(status='PASS_COMPLETE_SOURCE3470_ARCHIVE_AND_BOUNDED_GIT_BLOBS', archive=readback['archive'],
                  archive_readback=readback, parts=parts, archive_manifest=pin(manifest),
                  source_report=pin(report_raw), numerical_qualification_added=False, ref_changed=False)
    save(OUT / 'transport-report.json', report)
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
