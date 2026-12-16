#!/usr/bin/env python3
"""Create lossless publication files from the nine fixed original report byte strings."""
import argparse
import base64
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--originals', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    reader = Path(__file__).with_name('read-originals.py')
    spec = importlib.util.spec_from_file_location('fixed_boundary16_report_reader', reader)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    args.output.mkdir(parents=True, exist_ok=False)
    manifest = dict(schema='heptatorch.retained-public-boundaries16.originals.v1', originals={},
                    all_original_fields_preserved=True, old2504_only=True,
                    unified60024_native_qualified=False, includes_complete_owner_raw=False)
    for name, (length, sha) in module.PINNED.items():
        raw = (args.originals / name).read_bytes()
        module.need(module.pin(raw) == dict(bytes=length, sha256=sha), 'entire immutable original selected')
        target, encoding = module.PUBLISHED[name]
        if encoding == 'literal':
            published = raw
        else:
            compressed = gzip.compress(raw, compresslevel=9, mtime=0)
            envelope = dict(schema='heptatorch.lossless-complete-original.v1', encoding=encoding,
                            original=dict(name=name, **module.pin(raw)), compressed=module.pin(compressed),
                            payload=base64.b64encode(compressed).decode('ascii'))
            published = (json.dumps(envelope, sort_keys=True, separators=(',', ':')) + '\n').encode()
        (args.output / target).write_bytes(published)
        manifest['originals'][name] = dict(file=target, encoding=encoding, original=module.pin(raw),
                                            published=module.pin(published))
    (args.output / 'originals-manifest.json').write_text(json.dumps(manifest, sort_keys=True, indent=2) + '\n')
    (args.output / 'read-originals.py').write_bytes(reader.read_bytes())
    (args.output / 'make-publication.py').write_bytes(Path(__file__).read_bytes())
    restored, _ = module.restore(args.output)
    module.need(all(restored[n] == (args.originals / n).read_bytes() for n in module.PINNED), 'independent complete original restoration')
    print(json.dumps(dict(status='PASS_LOSSLESS_NINE_ORIGINAL_PUBLICATION',
                         files=len(restored), bytes=sum(len(x) for x in restored.values())), sort_keys=True))


if __name__ == '__main__':
    main()
