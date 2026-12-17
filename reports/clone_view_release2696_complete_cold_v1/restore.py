#!/usr/bin/env python3
"""Restore every exact2696 paired cold product and complete original source byte."""
import argparse
import base64
import hashlib
import io
import json
import lzma
from pathlib import Path
import sys
import tarfile


def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def restore(package, output):
    index_raw = (package / 'archive-index.json').read_bytes()
    index = json.loads(index_raw)
    need(index['schema'] == 'heptatorch.clone2696.complete-cold-originals.archive.v1',
         'explicit complete original archive schema')
    chunks = []
    for item in index['parts']:
        need(Path(item['name']).name == item['name'], 'bounded ordinary archive part')
        path = package / item['name']
        need(path.is_file() and not path.is_symlink(), 'entire regular archive part')
        raw = path.read_bytes()
        need(pin(raw) == {key: item[key] for key in ('bytes', 'sha256')}, 'complete ordered part identity')
        chunks.append(raw)
    compressed = base64.b64decode(b''.join(chunks), validate=True)
    need(pin(compressed) == index['archive'], 'entire original XZ byte stream')
    output.mkdir(parents=True, exist_ok=False)
    (output / 'originals').mkdir()
    restored, documents = {}, {}
    decoder = lzma.LZMADecompressor()
    tar_bytes = decoder.decompress(compressed)
    need(decoder.eof and not decoder.unused_data, 'entire only XZ stream to EOF without trailing bytes')
    with tarfile.open(fileobj=io.BytesIO(tar_bytes), mode='r:') as archive:
        members = archive.getmembers()
        expected = ['manifest.json'] + [row['member'] for row in index['originals']]
        need([member.name for member in members] == expected and len(set(expected)) == len(expected)
             and all(member.isfile() for member in members), 'every exact original member once and no extra entry')
        manifest = archive.extractfile(members[0]).read()
        need(pin(manifest) == index['manifest'] and json.loads(manifest) == index['originals'],
             'entire original file census independently recovered')
        for item, row in zip(members[1:], index['originals']):
            need(row['member'] == 'originals/%06d.bin' % len(restored), 'bounded ordered restoration path')
            raw = archive.extractfile(item).read()
            need(len(raw) == item.size and pin(raw) == {key: row[key] for key in ('bytes', 'sha256')},
                 'every full original member byte and extent')
            destination = output / row['member']
            with destination.open('xb') as stream:
                stream.write(raw)
            need(destination.read_bytes() == raw, 'every restored byte on disk')
            restored[row['original_path']] = dict(path=str(destination), **pin(raw))
            if row['original_path'] in index['roles'].values():
                documents[row['original_path']] = json.loads(raw)
    roles = {key: documents[path] for key, path in index['roles'].items()}
    collection, top, proof, admission = (roles[key] for key in ('collection', 'build', 'reader', 'admission'))
    source = '2d4c1bc3e5625eceef39f07e37349c5d2cb8ecc1934be05de29ba33e0e32377a'
    native = '3091037b375bf81ec65bf96112b720bcac6f6fae0ee52a612e7621ccad86afd0'
    need(top['status'] == 'PASS_CLONE_VIEW_RELEASE_PAIRED_COLD_BUILD_ONLY' and top['functions'] == 2696
         and top['source']['sha256'] == source and top['native_sha256'] == native
         and top['complete_products_identical'] and top['paired_artifacts'] == 166,
         'complete exact original paired cold result')
    need(proof['source_sha256'] == source and proof['native_sha256'] == native
         and proof['source_inverse_regenerated']
         and proof['counts'] == dict(native_products=332, native_processes=108, coordinator_processes=4),
         'entire independently read original source and paired cold evidence')
    need(admission['parent_functions'] == 2670 and admission['functions'] == 2696
         and admission['complete_parent_inverse'] and admission['complete_readonly_structure_closure']
         and len(admission['changed_parent_functions']) == 13 and admission['unchanged_parent_functions'] == 2657,
         'all original2670 source bytes recovered with exact changed/unchanged function census')
    products = {}
    for label in ('native-first', 'native-second'):
        build = top['builds'][label]
        need(build['units'] == 53 and len(build['artifacts']) == 166, 'all actual native units and product population')
        products[label] = build['artifacts']
        for name, expected in build['artifacts'].items():
            path = str(Path(build['path']) / name)
            need(path in restored and {key: restored[path][key] for key in ('bytes', 'sha256')} == expected,
                 'every original cold product recovered in full')
    need(products['native-first'] == products['native-second'], 'all exact paired product identities')
    for name in products['native-first']:
        left = restored[str(Path(top['builds']['native-first']['path']) / name)]['path']
        right = restored[str(Path(top['builds']['native-second']['path']) / name)]['path']
        need(Path(left).read_bytes() == Path(right).read_bytes(), 'every entire restored native product pair byte-identical')
    for tree, inventory in collection['trees'].items():
        actual = {path[len(tree) + 1:]: {key: row[key] for key in ('bytes', 'sha256')}
                  for path, row in restored.items() if path.startswith(tree + '/')}
        need(actual == inventory, 'every file of every declared original tree restored, including all raw CAS')
    for path, expected in collection['complete_originals'].items():
        need(path in restored and {key: restored[path][key] for key in ('bytes', 'sha256')} == expected,
             'each original collection input present as complete original bytes')
    need(len(restored) == index['complete_original_files']
         and sum(row['bytes'] for row in restored.values()) == index['complete_original_bytes'],
         'complete archive denominator')
    report = dict(schema='heptatorch.clone2696.complete-cold-archive-readback.v1',
        status='PASS_ALL_COMPLETE2696_COLD_PRODUCT_BYTES_RESTORED', archive=index['archive'],
        archive_index=pin(index_raw), originals=restored, complete_original_files=len(restored),
        complete_original_bytes=index['complete_original_bytes'], units_each=53, products_each=166,
        every_original_product_restored=True, all_paired_products_byte_identical=True,
        source_sha256=source, native_sha256=native, native_executed=False,
        actual_torch_executed=False, runtime_numerical_qualified=False, full_pytorch_rewrite_complete=False)
    (output / 'report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--package', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated whole original restoration')
    report = restore(args.package.resolve(strict=True), args.output)
    print(json.dumps({key: report[key] for key in ('status', 'complete_original_files',
        'complete_original_bytes', 'units_each', 'products_each')}, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
