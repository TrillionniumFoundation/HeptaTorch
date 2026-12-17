"""Recover the fixed original source transport without running a native program."""
import base64
import hashlib
import io
import json
import lzma
from pathlib import Path, PurePosixPath
import stat
import tarfile

SOURCE = Path('/dev/shm/root-heptatorch-recovery-c10d-v5/old-transport.json')
OUTPUT = Path('/dev/shm/heptatorch-generator35-c10d-v1/recovered-transport-v1')
TRANSPORT = 'cd599741db51086493430eadb2cd7a4bc35615b95216a2b64782a70703f7ea54'
MANIFEST = 'e0a9f338adfafe2aac4e0fafa9786616640d5a5d24f3c187eba333af3c7ed70f'

def need(value, message):
    if not value:
        raise ValueError(message)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def main():
    original = SOURCE.read_bytes()
    envelope = json.loads(original)
    compressed = base64.b64decode(envelope['base64'], validate=True)
    need(len(compressed) == envelope['bytes'] == 145856
         and digest(compressed) == envelope['sha256'] == TRANSPORT, 'exact whole transport')
    decoder = lzma.LZMADecompressor()
    expanded = decoder.decompress(compressed)
    need(decoder.eof and decoder.unused_data == b'', 'complete original XZ EOF')
    need(not OUTPUT.exists(), 'fresh source-only recovery')
    OUTPUT.mkdir()
    rows = {}
    with tarfile.open(fileobj=io.BytesIO(expanded), mode='r:') as archive:
        members = archive.getmembers()
        need(len({m.name for m in members}) == len(members), 'unique entire transport')
        complete = archive.extractfile('transport-manifest.json').read()
        manifest = json.loads(complete)
        need({m.name for m in members} == set(manifest['files']) | {'transport-manifest.json'},
             'every and only original transport member')
        for member in members:
            path = PurePosixPath(member.name)
            need(member.isfile() and not path.is_absolute() and '..' not in path.parts
                 and str(path) == member.name, 'safe regular source member')
            raw = archive.extractfile(member).read()
            need(len(raw) == member.size, 'whole source EOF')
            pin = dict(bytes=len(raw), sha256=digest(raw), mode=member.mode)
            if member.name != 'transport-manifest.json':
                need(pin == manifest['files'][member.name], 'complete original source identity')
            target = OUTPUT / member.name
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as stream:
                stream.write(raw)
            target.chmod(member.mode)
            need(target.read_bytes() == raw and stat.S_IMODE(target.stat().st_mode) == member.mode,
                 'complete restored bytes and mode')
            rows[member.name] = pin
    source = OUTPUT / 'original-source'
    raw = (source / 'package-manifest.json').read_bytes()
    need(digest(raw) == MANIFEST, 'entire original62 manifest')
    package = json.loads(raw)
    need(package['file_count'] == len(package['files']) == 62, 'all original62 sources')
    need({p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file()}
         == set(package['files']) | {'package-manifest.json'}, 'complete original62 source population')
    for name, pin in package['files'].items():
        path = source / name
        data = path.read_bytes()
        need(dict(bytes=len(data), sha256=digest(data), mode=stat.S_IMODE(path.stat().st_mode)) == pin,
             'every complete original62 file and mode')
    need(SOURCE.read_bytes() == original, 'original transfer envelope unchanged')
    report = dict(schema='heptatorch.generator35.complete-original-source-recovery.v1',
        status='PASS_ALL_ORIGINAL62_SOURCES_AND_TRANSPORT_BYTES_ONLY',
        transport=dict(bytes=len(compressed),sha256=TRANSPORT),
        original_source_manifest_sha256=MANIFEST,original_source_files=62,
        complete_transport_members=len(rows),files=rows,
        native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
    (OUTPUT.parent/'source-recovery.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','original_source_files','complete_transport_members')},sort_keys=True))

if __name__ == '__main__':
    main()
