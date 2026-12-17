#!/usr/bin/env python3
"""Restore all original GitHub artifact member bytes from a complete Git packet."""
import argparse
import base64
import hashlib
import io
import json
import lzma
from pathlib import Path, PurePosixPath
import stat
import tarfile

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()

def restore(package, output):
    package, output = Path(package).resolve(strict=True), Path(output).absolute()
    output.mkdir(parents=True, exist_ok=False)
    index = json.loads((package / 'payload-index.json').read_bytes())
    manifest_raw = (package / 'manifest.json').read_bytes()
    need(pin(manifest_raw) == index['manifest'], 'whole original artifact member manifest')
    manifest = json.loads(manifest_raw)
    packed = bytearray()
    for row in index['parts']:
        text = (package / row['name']).read_bytes()
        need(pin(text) == row['encoded'], 'whole encoded Git part')
        value = base64.b64decode(text, validate=True)
        need(pin(value) == row['raw'], 'whole compressed part')
        packed.extend(value)
    need(pin(packed) == index['compressed'], 'whole content archive')
    tar_raw = lzma.decompress(packed)
    need(pin(tar_raw) == index['tar'], 'whole decompressed archive')
    objects = {}
    with tarfile.open(fileobj=io.BytesIO(tar_raw), mode='r:') as tar:
        entries = tar.getmembers()
        need(len(entries) == len(manifest['cas']) and len({r.name for r in entries}) == len(entries),
             'complete unique stored body population')
        for entry in entries:
            need(entry.isfile() and entry.name.startswith('cas/'), 'ordinary content object')
            key = entry.name[4:]
            need(key in manifest['cas'] and entry.size == manifest['cas'][key], 'declared whole object')
            body = tar.extractfile(entry).read()
            need(pin(body) == dict(bytes=manifest['cas'][key], sha256=key), 'whole content object digest')
            objects[key] = body
    need(set(objects) == set(manifest['cas']), 'all original content objects recovered')
    rows = []
    for member in manifest['members']:
        name = member['path']
        relative = PurePosixPath(name)
        need(name and str(relative) == name and not relative.is_absolute()
             and '..' not in relative.parts and '\\' not in name, 'safe exact original ZIP member')
        body = objects[member['sha256']]
        need(pin(body) == {k: member[k] for k in ('bytes', 'sha256')}, 'whole member body')
        target = output.joinpath(*relative.parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as stream:
            stream.write(body)
        # Archive member modes are preserved as metadata. They do not recreate
        # the source runner's inode identity or original executable permission.
        target.chmod(0o644)
        need(pin(target.read_bytes()) == pin(body), 'full materialized member readback')
        rows.append(dict(path=name, **pin(body)))
    need(len(rows) == manifest['files'] and sum(r['bytes'] for r in rows) == manifest['logical_bytes'],
         'complete physical member census')
    result = dict(status='PASS_COMPLETE_ORIGINAL_ARTIFACT_MEMBER_BYTES',
        files=len(rows), logical_bytes=sum(r['bytes'] for r in rows),
        all_members=rows, metadata_preserved_in_manifest=True,
        original_source_filesystem_modes_inferred_from_ZIP=False,
        new_native_execution=False, Torch_imported=False,
        full_PyTorch_rewrite_complete=False)
    (output.parent / (output.name + '-restore-report.json')).write_bytes(encoded(result))
    return result

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--package', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, 'assertions enabled')
    result = restore(args.package, args.output)
    print(json.dumps({k: result[k] for k in ('status', 'files', 'logical_bytes')}), flush=True)

if __name__ == '__main__':
    main()
