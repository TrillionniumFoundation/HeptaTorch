"""Read all archived snapshot bytes; never execute the draft proof modules."""
from pathlib import Path, PurePosixPath
import argparse
import base64
import gzip
import hashlib
import io
import json
import os
import tarfile

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--restore', type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    index = json.loads((root / 'archive-index.json').read_text())
    expected = {row['path']: row for row in index['members']}
    need(len(expected) == len(index['members']), 'unique indexed members')
    compressed = bytearray()
    for row in index['parts']:
        raw = (root / row['path']).read_bytes()
        need(len(raw) == row['bytes'] and sha(raw) == row['sha256'], 'complete encoded part')
        decoded = base64.b64decode(raw.strip(), validate=True)
        need(len(decoded) == row['raw_bytes'] and sha(decoded) == row['raw_sha256'], 'complete raw part')
        compressed.extend(decoded)
    need(len(compressed) == index['archive']['bytes'] and sha(compressed) == index['archive']['sha256'],
         'whole original gzip snapshot')
    tar_bytes = gzip.decompress(compressed)
    need(len(tar_bytes) == index['raw_tar']['bytes'] and sha(tar_bytes) == index['raw_tar']['sha256'],
         'whole raw tar snapshot')
    if args.restore:
        need(not args.restore.exists(), 'restore requires a fresh root')
        args.restore.mkdir(parents=True)
    seen, rows = set(), []
    with tarfile.open(fileobj=io.BytesIO(tar_bytes), mode='r:') as archive:
        for member in archive:
            p = PurePosixPath(member.name)
            need(member.isfile() and not p.is_absolute() and all(x not in ('..', '.') for x in p.parts),
                 'ordinary relative member only')
            need(member.name not in seen and member.name in expected, 'unique and indexed member')
            seen.add(member.name)
            row = expected[member.name]
            raw = archive.extractfile(member).read()
            need(member.size == len(raw) == row['bytes'] and sha(raw) == row['sha256']
                 and member.mode == row['mode'], 'complete member bytes/hash/mode')
            if args.restore:
                destination = args.restore.joinpath(*p.parts)
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(raw)
                os.chmod(destination, row['mode'])
                need(destination.read_bytes() == raw, 'independent restored member')
            rows.append({'path': member.name, 'bytes': len(raw), 'sha256': sha(raw),
                         'mode': member.mode, 'whole_byte_verified': True})
    need(seen == set(expected), 'complete snapshot member population')
    report = {'status': 'PASS_ARCHIVE_INTEGRITY_ONLY', 'members': rows, 'member_count': len(rows),
              'member_bytes': sum(r['bytes'] for r in rows), 'archive': index['archive'],
              'raw_tar': index['raw_tar'], 'source_proof_reexecuted': False,
              'native_executed': False, 'full_source33_admission': 'HOLD',
              'whole_owner_kind_induction': 'HOLD'}
    need(not args.output.exists(), 'integrity report path is fresh')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'status': report['status'], 'members': len(rows),
                      'member_bytes': report['member_bytes'], 'source_proof_reexecuted': False}))

if __name__ == '__main__':
    main()
