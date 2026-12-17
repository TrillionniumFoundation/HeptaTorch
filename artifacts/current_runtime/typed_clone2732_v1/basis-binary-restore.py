#!/usr/bin/env python3
"""Restore the complete pinned typed-clone2732 HIA/native capsule into a fresh directory."""
import argparse
import hashlib
import io
import json
import lzma
from pathlib import Path, PurePosixPath
import tarfile

MANIFEST_SHA256 = '39c5149ae06e4cd2dc4d8f3fd845ce13b9f6be5e567183d132362f2c19eab90d'
MANIFEST_BYTES = 102503
HERE = Path(__file__).resolve().parent

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read_manifest():
    raw = (HERE/'capsule-manifest.json').read_bytes()
    assert pin(raw) == dict(bytes=MANIFEST_BYTES, sha256=MANIFEST_SHA256)
    value = json.loads(raw)
    assert value['schema'] == 'heptatorch.typed-clone2732.portable-native-capsule.v1'
    return raw, value

def safe_relative(name):
    path = PurePosixPath(name)
    assert name and not path.is_absolute() and str(path) == name
    assert '..' not in path.parts and '\\' not in name
    return path

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert __debug__
    manifest_raw, manifest = read_manifest()
    output = args.output.absolute()
    assert output.resolve() == output
    assert not output.exists()
    packed = (HERE/'payload.tar.xz').read_bytes()
    assert pin(packed) == manifest['archive']['xz']
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    raw = decoder.decompress(packed, max_length=manifest['archive']['tar']['bytes']+1)
    assert decoder.eof and not decoder.unused_data
    assert pin(raw) == manifest['archive']['tar']
    members = manifest['members']
    with tarfile.open(fileobj=io.BytesIO(raw), mode='r:') as archive:
        observed = archive.getmembers()
        names = [item.name for item in observed]
        assert len(names) == len(set(names)) == len(members)
        assert names == sorted(members)
        output.mkdir(parents=True, exist_ok=False)
        for item in observed:
            relative = safe_relative(item.name)
            expected = members[item.name]
            assert item.isfile() and not item.issym() and not item.islnk()
            assert item.size == expected['bytes'] and item.mode == expected['mode']
            assert item.uid == item.gid == item.mtime == 0
            stream = archive.extractfile(item)
            assert stream is not None
            data = stream.read()
            assert pin(data) == {key:expected[key] for key in ('bytes','sha256')}
            target = output.joinpath(*relative.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as saved:saved.write(data)
            target.chmod(expected['mode'])
        assert all(byte == 0 for byte in raw[archive.offset:])
    observed = {}
    for name, expected in members.items():
        path = output.joinpath(*safe_relative(name).parts)
        assert path.is_file() and not path.is_symlink()
        assert (path.stat().st_mode & 0o777) == expected['mode']
        observed[name] = pin(path.read_bytes())
        assert observed[name] == {key:expected[key] for key in ('bytes','sha256')}
    assert {p.relative_to(output).as_posix() for p in output.rglob('*') if p.is_file()} == set(members)
    assert (HERE/'capsule-manifest.json').read_bytes() == manifest_raw
    assert pin((HERE/'payload.tar.xz').read_bytes()) == manifest['archive']['xz']
    with (output/'capsule-manifest.json').open('xb') as saved:saved.write(manifest_raw)
    report = dict(schema='heptatorch.typed-clone2732.portable-capsule-restore.v1',
        status='PASS_COMPLETE_PINNED_CAPSULE_RESTORE', files=len(members),
        logical_file_bytes=sum(value['bytes'] for value in members.values()),
        all_bytes_and_modes_restored=True, archive_single_xz_stream=True,
        manifest=pin(manifest_raw), restored=observed,
        native_executed=False, compiler_executed=False, torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    with (output/'restore-report.json').open('x') as saved:
        saved.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({key:report[key] for key in ('status','files','logical_file_bytes','manifest')}),flush=True)

if __name__ == '__main__':
    main()
