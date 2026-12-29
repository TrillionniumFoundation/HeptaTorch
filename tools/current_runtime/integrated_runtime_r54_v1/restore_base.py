#!/usr/bin/env python3
"""Restore the complete published 6ca source110 base into a fresh directory."""
import argparse, hashlib, io, json, tarfile
from pathlib import Path, PurePosixPath
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
def pin(b): return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
def need(v, message):
    if not v: raise ValueError(message)

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True); args = parser.parse_args()
    package = REPO/'runtime/integrated_compat_r53'
    index_path = REPO/'tools/current_runtime/integrated_sgd_names_r54_v1/BASE_INDEX.json'
    original = index_path.read_bytes()
    need(pin(original)['sha256'] == '6ca4eb49ca8245fd5a1c7c22095b808cc4e7f361f65095f22b6f5eae890515f5', 'original composition index')
    metadata = (package/'SOURCE_INDEX.json').read_bytes(); packed = (package/'SOURCE.tar.xz').read_bytes()
    need(pin(metadata)['sha256'] == 'e951acc9303f80f7c3de9d4d7c521e88c9e1b353d74ba4929743a6a600b4e93d', 'original package index')
    need(pin(packed) == dict(bytes=2573448, sha256='7495b25395c0e49b6da2a3f659372f0fe385d8a0bf17bf58c56dee56d87f4241'), 'original source archive')
    files = json.loads(original)['files']
    need(files == json.loads(metadata)['files'] and len(files) == 110, 'same complete source110 population')
    output = args.output.resolve()
    need(not output.exists() and REPO not in output.parents, 'fresh external source directory')
    contents = {}
    with tarfile.open(fileobj=io.BytesIO(packed), mode='r:xz') as archive:
        members = archive.getmembers()
        need(len(members) == 110 and {m.name for m in members} == set(files), 'exact archive population')
        for member in members:
            relative = PurePosixPath(member.name)
            need(member.isfile() and not relative.is_absolute() and '..' not in relative.parts, 'regular safe member')
            raw = archive.extractfile(member).read()
            need(pin(raw) == files[member.name], 'complete member identity: '+member.name)
            contents[member.name] = raw
    output.mkdir(parents=True)
    for name, raw in contents.items():
        target = output/'candidate'/name; target.parent.mkdir(parents=True, exist_ok=True); target.write_bytes(raw)
        need(target.read_bytes() == raw, 'whole source write/readback')
    (output/'SOURCE_INDEX.json').write_bytes(original)
    need(index_path.read_bytes() == original and (package/'SOURCE_INDEX.json').read_bytes() == metadata
         and (package/'SOURCE.tar.xz').read_bytes() == packed, 'all package inputs unchanged')
    print(json.dumps(dict(status='PASS_EXACT_BASE_RESTORATION', files=110,
                          source_index=pin(original), native_executed=False), sort_keys=True))

if __name__ == '__main__': main()
