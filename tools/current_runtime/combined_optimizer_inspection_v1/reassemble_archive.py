#!/usr/bin/env python3
"""Restore the exact archive from bounded Git transport parts."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--index', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    index = json.loads(args.index.read_text())
    assert index['schema'] == 'heptatorch.combined-optimizer-inspection.archive-parts.v1'
    assert index['parts'] and len({p['path'] for p in index['parts']}) == len(index['parts'])
    digest = hashlib.sha256()
    size = 0
    with args.output.open('xb') as output:
        for number, part in enumerate(index['parts']):
            name = PurePosixPath(part['path'])
            assert len(name.parts) == 1 and not name.is_absolute() and name.name not in ('.', '..')
            assert part['number'] == number and part['offset'] == size
            part_digest = hashlib.sha256()
            part_size = 0
            with args.index.parent.joinpath(name.name).open('rb') as source:
                while True:
                    block = source.read(1024 * 1024)
                    if not block:
                        break
                    output.write(block)
                    digest.update(block)
                    part_digest.update(block)
                    size += len(block)
                    part_size += len(block)
            assert part_size == part['bytes'] and part_digest.hexdigest() == part['sha256']
    assert size == index['archive']['bytes'] and digest.hexdigest() == index['archive']['sha256']
    print(json.dumps(dict(status='PASS_EXACT_ARCHIVE_REASSEMBLED', bytes=size,
                         sha256=digest.hexdigest(), parts=len(index['parts'])), sort_keys=True))


if __name__ == '__main__':
    main()
