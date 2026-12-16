#!/usr/bin/env python3
"""Archive complete original reports, case streams, sources and process streams."""
import argparse
import base64
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import time

HERE = Path(__file__).resolve().parent
PREFIX = '/data/heptatorch-26f138-'


def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def save(path, data):
    with path.open('x') as stream:
        stream.write(json.dumps(data, sort_keys=True, indent=2) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--qualification', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated unoptimized original-byte archive producer')
    qualification_raw = args.qualification.read_bytes()
    qualification = json.loads(qualification_raw)
    need(qualification['status'] == 'PASS_COMPLETE_CLONE720_NATIVE_PURE_AND_READER_NEGATIVES',
         'complete actual qualification required before packaging')
    originals = dict(qualification['complete_originals'])
    originals[str(args.qualification.resolve(strict=True))] = pin(qualification_raw)
    for path in sorted(HERE.iterdir()):
        if path.is_file():
            originals[str(path.resolve(strict=True))] = pin(path.read_bytes())
    rows = [dict(original_path=path, member='originals/%06d.bin' % index, **expected)
            for index, (path, expected) in enumerate(sorted(originals.items()))]
    manifest = (json.dumps(rows, sort_keys=True, indent=2) + '\n').encode()
    args.output.mkdir(parents=True, exist_ok=False)
    archive_path = args.output / 'complete-originals.tar.xz'
    with tarfile.open(archive_path, mode='x:xz', preset=6) as archive:
        info = tarfile.TarInfo('manifest.json')
        info.size, info.mode, info.mtime = len(manifest), 0o644, 0
        archive.addfile(info, io.BytesIO(manifest))
        for row in rows:
            path = Path(row['original_path'])
            need(path.is_file() and not path.is_symlink(), 'complete original regular file')
            raw = path.read_bytes()
            need(pin(raw) == {key: row[key] for key in ('bytes', 'sha256')}, 'every complete original remains exact')
            info = tarfile.TarInfo(row['member'])
            info.size, info.mode, info.mtime = len(raw), 0o644, 0
            archive.addfile(info, io.BytesIO(raw))
    compressed = archive_path.read_bytes()
    encoded = base64.b64encode(compressed)
    parts = []
    for offset in range(0, len(encoded), 786432):
        raw = encoded[offset:offset + 786432]
        name = 'complete-originals.tar.xz.base64-part%03d' % len(parts)
        (args.output / name).write_bytes(raw)
        parts.append(dict(name=name, **pin(raw)))
    rb = PREFIX + 'clone720-readback-v2/'
    roles = dict(qualification=str(args.qualification.resolve()),
        native=PREFIX + 'clone720-gates-draft04/native2625-v1/report.json',
        pure=rb + 'candidate2625-pure-v2/report.json',
        baseline=PREFIX + 'clone720-gates-draft03/baseline2611-v1/report.json',
        baseline_pure=rb + 'baseline2611-pure-v2/report.json',
        negative_count=rb + 'negative-changed-count-v2/report.json',
        negative_owner=rb + 'negative-changed-owner-v2/report.json',
        reference=PREFIX + 'native-clone-retained720-v1/actual-reference-v1/report.json')
    need(set(roles.values()) <= set(originals), 'all entire semantic originals included')
    index = dict(schema='heptatorch.clone720.complete-originals.archive.v1',
        archive=pin(compressed), manifest=pin(manifest), parts=parts, originals=rows, roles=roles,
        complete_original_files=len(rows), complete_original_bytes=sum(row['bytes'] for row in rows),
        raw_owner_cas_archived=False, original_owner_cas_location=PREFIX + 'clone720-gates-draft04/native2625-v1',
        archive_scope=qualification['archival_scope'], all_original_failures_preserved=True)
    save(args.output / 'archive-index.json', index)
    (args.output / 'qualification-original.json').write_bytes(qualification_raw)
    for path in sorted(HERE.iterdir()):
        if path.is_file():
            (args.output / path.name).write_bytes(path.read_bytes())
    command = [sys.executable, '-I', '-S', '-B', str(HERE / 'read_originals.py'),
               '--package', str(args.output), '--output', str(args.output / 'full-restoration')]
    start = time.monotonic()
    result = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    (args.output / 'reader-stdout.bin').write_bytes(result.stdout)
    (args.output / 'reader-stderr.bin').write_bytes(result.stderr)
    save(args.output / 'reader-process.json', dict(argv=command, exit_code=result.returncode,
        stdout_EOF=True, stderr_EOF=True, stdout=pin(result.stdout), stderr=pin(result.stderr),
        elapsed_seconds=time.monotonic() - start))
    need(result.returncode == 0 and not result.stderr, 'entire archive restored by independent reader to terminal0')
    (args.output / 'archive-readback-original.json').write_bytes((args.output / 'full-restoration/report.json').read_bytes())
    need(args.qualification.read_bytes() == qualification_raw, 'complete qualification unchanged during packaging')
    print(json.dumps(dict(status='PASS_COMPLETE_CLONE720_ORIGINALS_ARCHIVED_AND_RESTORED',
        files=len(rows), original_bytes=index['complete_original_bytes'], archive_bytes=len(compressed),
        publication_parts=len(parts), raw_owner_cas_archived=False), sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
