#!/usr/bin/env python3
"""Small explicit transport fixtures for the complete original2829 streaming reader."""
import argparse
import copy
import hashlib
import io
import json
import lzma
from pathlib import Path
import stat
import sys
import tarfile
import types
import zipfile

HERE = Path(__file__).resolve().parent


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def build_tar(change=None):
    records = [('.', 'dir', b'', 0o755), ('folder', 'dir', b'', 0o775),
               ('folder/a.bin', 'file', bytes(range(256)) * 3, 0o644),
               ('run.sh', 'file', b'#!/bin/sh\nexit 0\n', 0o755)]
    if change:
        records = change(records)
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode='w', format=tarfile.PAX_FORMAT) as archive:
        for name, kind, payload, mode in records:
            info = tarfile.TarInfo(name)
            info.mode, info.size = mode, len(payload)
            if kind == 'dir':
                info.type, info.size = tarfile.DIRTYPE, 0
                archive.addfile(info)
            elif kind == 'link':
                info.type, info.linkname, info.size = tarfile.SYMTYPE, '/tmp/not-an-input', 0
                archive.addfile(info)
            else:
                archive.addfile(info, io.BytesIO(payload))
    pins = {}
    for name, kind, payload, mode in build_tar.original_records:
        if kind == 'file':
            pins[name] = dict(mode='100' + format(mode, '03o'), size=len(payload),
                sha=hashlib.sha1(b'blob ' + str(len(payload)).encode() + b'\0' + payload).hexdigest())
    return stream.getvalue(), pins


build_tar.original_records = [('.', 'dir', b'', 0o755), ('folder', 'dir', b'', 0o775),
    ('folder/a.bin', 'file', bytes(range(256)) * 3, 0o644), ('run.sh', 'file', b'#!/bin/sh\nexit 0\n', 0o755)]


def make_parts(root, compressed, *, index_change=None, member_change=None):
    root.mkdir()
    base, remainder = divmod(len(compressed), 6)
    offset, parts, payloads = 0, [], []
    for number in range(1, 7):
        size = base + (number <= remainder)
        payload = compressed[offset:offset + size]
        parts.append(dict(index=number, offset=offset, **pin(payload)))
        payloads.append(payload)
        offset += size
    index = dict(archive=pin(compressed), parts=parts)
    if index_change:
        index_change(index)
    index_raw = (json.dumps(index, indent=2, sort_keys=True) + '\n').encode()
    rows = []
    for number, payload in enumerate(payloads, 1):
        path = root / ('part-%02d.zip' % number)
        members = [('complete-validation2829.part', payload, 0o100644), ('transport-index.json', index_raw, 0o100644)]
        if member_change:
            members = member_change(number, members)
        with zipfile.ZipFile(path, 'x') as archive:
            for name, data, mode in members:
                item = zipfile.ZipInfo(name)
                item.create_system, item.external_attr = 3, mode << 16
                archive.writestr(item, data)
        raw = path.read_bytes()
        rows.append(dict(local_name=path.name, **pin(raw), members=[
            dict(path=name, archive_mode=mode, **pin(data)) for name, data, mode in members]))
    return index_raw, rows


def run(output):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, 'Python -I -S -B')
    output.mkdir(parents=True, exist_ok=False)
    original = (HERE / 'restore.py').read_bytes()
    core = types.ModuleType('fixed_validation2829_transport_controls')
    core.__file__ = str(HERE / 'restore.py')
    exec(compile(original, core.__file__, 'exec', dont_inherit=True, optimize=0), core.__dict__)
    raw_tar, pins = build_tar()
    compressed = lzma.compress(raw_tar, format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64)
    rows = []

    def case(name, *, tar_change=None, index_change=None, member_change=None,
             zip_mutation=None, owned=False, expected=True, bad_owned_path=False, source_link=False):
        directory = output / name
        directory.mkdir()
        fixture = directory / ('cache' if owned and not bad_owned_path else 'original-zips')
        data = compressed
        if tar_change:
            altered, _ = build_tar(tar_change)
            data = lzma.compress(altered, format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64)
        index_raw, artifacts = make_parts(fixture, data, index_change=index_change, member_change=member_change)
        if zip_mutation:
            zip_mutation(fixture, artifacts)
        if source_link:
            original_path = fixture / artifacts[0]['local_name']
            renamed = fixture / 'whole-original.zip'
            original_path.rename(renamed)
            original_path.symlink_to(renamed.name)
        calls = []
        def provider(row):
            calls.append(row['local_name'])
            return fixture / row['local_name'], owned
        success, failure = False, None
        try:
            with core.Parts(index_raw, artifacts, provider, directory) as stream:
                with lzma.LZMAFile(stream, 'rb') as decoded:
                    files, dirs = core.restore_tar(decoded, directory / 'restored', pins, {'folder'})
            need(stream.at == 6 and stream.current is None and len(files) == 2 and dirs == {'.': 0o755, 'folder': 0o775},
                 'whole tiny fixture population and exact directory modes')
            for name_, _, payload, mode in build_tar.original_records[2:]:
                path = directory / 'restored' / name_
                need(path.read_bytes() == payload and stat.S_IMODE(path.stat().st_mode) == mode, 'whole tiny original bytes and mode')
            need(len(calls) == 6, 'exactly one supplied copy per original part')
            if owned:
                need(not any(fixture.glob('*.zip')), 'only fully verified private download caches retired')
            else:
                need(len(list(fixture.glob('*.zip'))) == 6, 'supplied original files are preserved')
            success = True
        except Exception as exc:
            failure = dict(type=type(exc).__name__, message=str(exc))
        need(success is expected, (name, success, failure))
        rows.append(dict(name=name, passed=success, expected_success=expected, error=failure,
                         supplied_parts=len(calls), explicit_tiny_fixture=True))

    case('all-six-original-parts-readonly')
    case('all-six-owned-download-caches', owned=True)
    case('scalar-root-duplicate', tar_change=lambda r: [r[0]] + r, expected=False)
    case('missing-root-marker', tar_change=lambda r: r[1:], expected=False)
    case('directory-mode-preserved', expected=True)
    case('directory-missing', tar_change=lambda r: [x for x in r if x[0] != 'folder'], expected=False)
    case('directory-duplicate', tar_change=lambda r: r[:2] + [r[1]] + r[2:], expected=False)
    case('file-missing', tar_change=lambda r: r[:-1], expected=False)
    case('file-duplicate', tar_change=lambda r: r + [r[-1]], expected=False)
    case('file-extra', tar_change=lambda r: r + [('extra', 'file', b'x', 0o644)], expected=False)
    case('file-corrupt', tar_change=lambda r: r[:-1] + [('run.sh', 'file', b'X' + r[-1][2][1:], 0o755)], expected=False)
    case('wrong-mode', tar_change=lambda r: r[:-1] + [('run.sh', 'file', r[-1][2], 0o644)], expected=False)
    case('symlink-member', tar_change=lambda r: r[:-1] + [('run.sh', 'link', b'', 0o777)], expected=False)
    case('path-parent-escape', tar_change=lambda r: r + [('../outside', 'file', b'x', 0o644)], expected=False)
    case('path-absolute', tar_change=lambda r: r + [('/absolute', 'file', b'x', 0o644)], expected=False)
    case('index-out-of-order', index_change=lambda d: d['parts'][1].update(index=3), expected=False)
    case('index-overlap', index_change=lambda d: d['parts'][1].update(offset=0), expected=False)
    case('index-bool', index_change=lambda d: d['parts'][0].update(index=True), expected=False)
    case('index-wrong-part-hash', index_change=lambda d: d['parts'][0].update(sha256='0' * 64), expected=False)
    case('index-wrong-whole-hash', index_change=lambda d: d['archive'].update(sha256='0' * 64), expected=False)
    case('zip-part-mode', member_change=lambda i, rows_: [(n, b, 0o100755 if j == 0 else m)
         for j, (n, b, m) in enumerate(rows_)] if i == 1 else rows_, expected=False)
    case('zip-index-disagreement', member_change=lambda i, rows_: [(n, b + b' ' if j == 1 else b, m)
         for j, (n, b, m) in enumerate(rows_)] if i == 2 else rows_, expected=False)
    def append_after_eof(folder, artifacts):
        path = folder / artifacts[0]['local_name']
        path.write_bytes(path.read_bytes() + b'forbidden-trailing-bytes')
        artifacts[0].update(pin(path.read_bytes()))
    case('zip-extra-after-eof', zip_mutation=append_after_eof, expected=False)
    def truncate(folder, artifacts):
        path = folder / artifacts[0]['local_name']
        path.write_bytes(path.read_bytes()[:-7])
    case('truncated-zip', zip_mutation=truncate, expected=False)
    case('symlink-input', source_link=True, expected=False)
    case('cannot-retire-outside-owned-cache', owned=True, bad_owned_path=True, expected=False)
    need((HERE / 'restore.py').read_bytes() == original, 'whole actual streaming reader unchanged')
    report = dict(status='PASS_EXPLICIT_TINY_COMPLETE_TRANSPORT_CONTROLS', restore_source=pin(original),
        cases=rows, positive_controls=sum(r['expected_success'] for r in rows),
        negative_controls=sum(not r['expected_success'] for r in rows),
        actual_network_download_executed=False, full_original2829_restored=False,
        native_executed=False, Torch_executed=False, original35_qualified=False)
    (output / 'report.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({k: report[k] for k in ('status', 'positive_controls', 'negative_controls')}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    run(parser.parse_args().output)
