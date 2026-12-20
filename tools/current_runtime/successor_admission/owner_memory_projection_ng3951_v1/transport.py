#!/usr/bin/env python3
"""Encode a fully verified original capsule without altering its bytes."""
import base64
import hashlib
import json
from pathlib import Path


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encode(source, package, name):
    source, package = Path(source), Path(package)
    target = package / 'archives' / name
    target.mkdir(parents=True, exist_ok=False)
    (target / 'parts').mkdir()
    proof = json.loads((source / 'readback.json').read_bytes())
    archive = (source / 'complete-originals.tar.xz').read_bytes()
    assert proof['status'] == 'PASS_COMPLETE_ORIGINAL_BYTES_MODES_CAS_AND_UNCHANGED_INPUTS'
    assert pin(archive) == proof['archive']
    rows = []
    for number, offset in enumerate(range(0, len(archive), 48000)):
        raw = archive[offset:offset + 48000]
        value = base64.b64encode(raw) + b'\n'
        path = target / 'parts' / ('part-%04d.b64' % number)
        with path.open('xb') as f:
            f.write(value)
        assert path.read_bytes() == value and base64.b64decode(value[:-1], validate=True) == raw
        rows.append(dict(path=path.relative_to(package).as_posix(), offset=offset, **pin(value),
                         raw_bytes=len(raw), raw_sha256=hashlib.sha256(raw).hexdigest()))
    for name_in in ('manifest.json', 'readback.json'):
        raw = (source / name_in).read_bytes()
        with (target / name_in).open('xb') as f:
            f.write(raw)
        assert (target / name_in).read_bytes() == raw
    result = dict(schema='heptatorch.ng3951.owner-memory.archive-transport.v1', name=name,
        archive=proof['archive'], raw_tar=proof['raw_tar'], manifest=proof['manifest'],
        manifest_path=(target / 'manifest.json').relative_to(package).as_posix(),
        readback_path=(target / 'readback.json').relative_to(package).as_posix(), parts=rows,
        logical_files=proof['logical_files'], logical_bytes=proof['logical_bytes'], unique_blobs=proof['unique_blobs'])
    value = (json.dumps(result, sort_keys=True, indent=2) + '\n').encode()
    with (target / 'index.json').open('xb') as f:
        f.write(value)
    assert (target / 'index.json').read_bytes() == value
    return dict(name=name, path=(target / 'index.json').relative_to(package).as_posix(), pin=pin(value))
