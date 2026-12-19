#!/usr/bin/env python3
"""Stream every selected CI physical file into complete bounded immutable parts."""
import argparse
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import tarfile

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('fixed215_freeze_common', HERE / 'common.py')
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
need = common.need
PART_BYTES = 32 << 20

class PartsSink:
    def __init__(self, directory):
        self.directory = directory
        self.current = None
        self.part_hash = None
        self.part_count = 0
        self.parts = []
        self.hash = hashlib.sha256()
        self.count = 0
    def write(self, value):
        total = len(value)
        offset = 0
        while offset < total:
            if self.current is None:
                name = 'payload.part-%03d.bin' % len(self.parts)
                self.current_name = name
                self.current = (self.directory / name).open('xb')
                self.part_hash = hashlib.sha256()
                self.part_count = 0
            amount = min(total - offset, PART_BYTES - self.part_count)
            block = value[offset:offset + amount]
            self.current.write(block)
            self.part_hash.update(block)
            self.hash.update(block)
            self.part_count += amount
            self.count += amount
            offset += amount
            if self.part_count == PART_BYTES:
                self.end_part()
        return total
    def flush(self):
        if self.current is not None:
            self.current.flush()
    def end_part(self):
        if self.current is not None:
            self.current.close()
            self.parts.append(dict(path=self.current_name, bytes=self.part_count,
                                   sha256=self.part_hash.hexdigest()))
            self.current = None
    def close(self):
        self.end_part()

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--environment', type=Path, required=True)
    parser.add_argument('--observation', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, 'assertions enabled for complete physical capture')
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    selections = {}
    selected_originals = set()
    groups = {}
    for label, root in (('environment', args.environment), ('observation', args.observation), ('producer', HERE)):
        root = root.absolute()
        need(not output.is_relative_to(root), 'archive output lies outside every original source tree')
        if not root.exists():
            groups[label] = dict(root=str(root), existed=False, files=0)
            continue
        files = common.physical_files(root)
        groups[label] = dict(root=str(root), existed=True, files=len(files), names=sorted(files))
        for name, path in files.items():
            archive_name = label + '/' + name
            need(archive_name not in selections, 'unique complete archive path')
            selections[archive_name] = path
            selected_originals.add(str(path))
    restoration = args.environment / 'restoration-report.json'
    if restoration.is_file():
        report = json.loads(common.read(restoration))
        for name, expected in report['complete_source_inputs'].items():
            path = Path(name)
            need(common.identity(path) == expected, 'all original bound source inputs still complete')
            if str(path) not in selected_originals:
                archive_name = 'other-original-bound-inputs/' + hashlib.sha256(str(path).encode()).hexdigest()
                selections[archive_name] = path
                selected_originals.add(str(path))
    rows = []
    for name, path in sorted(selections.items()):
        row = common.identity(path)
        rows.append(dict(path=name, original_path=str(path), **{k: v for k, v in row.items() if k != 'path'}))
    need(len(rows) == len(selected_originals), 'each physical original is captured once')
    common.save(output / 'files.json', dict(schema='heptatorch.fixed215.complete-physical-files.v2',
        files=rows, file_count=len(rows), logical_bytes=sum(row['bytes'] for row in rows), groups=groups))
    sink = PartsSink(output)
    try:
        with lzma.LZMAFile(sink, 'w', format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64, preset=3) as compressed:
            with tarfile.open(fileobj=compressed, mode='w|', format=tarfile.GNU_FORMAT) as archive:
                for row in rows:
                    path = Path(row['original_path'])
                    expected = {k: row[k] for k in ('bytes', 'sha256', 'mode', 'identity', 'nlink')}
                    before = common.identity(path)
                    need({k: before[k] for k in expected} == expected, 'entire original stable before archive')
                    info = tarfile.TarInfo(row['path'])
                    info.size, info.mode, info.mtime = row['bytes'], row['mode'], 0
                    info.uid = info.gid = 0
                    info.uname = info.gname = ''
                    with path.open('rb') as original:
                        archive.addfile(info, original)
                    after = common.identity(path)
                    need({k: after[k] for k in expected} == expected, 'entire original stable after archive')
    finally:
        sink.close()
    for row in sink.parts:
        need(common.simple(common.identity(output / row['path'])) == common.simple(row), 'every complete stored compressed part')
    for label, group in groups.items():
        if group['existed']:
            need(sorted(common.physical_files(group['root'])) == group['names'], 'complete original tree unchanged during capture')
    archive = dict(schema='heptatorch.fixed215.complete-physical-archive.v2',
        file_count=len(rows), logical_bytes=sum(row['bytes'] for row in rows),
        files_manifest=common.simple(common.identity(output / 'files.json')),
        compressed_archive=dict(bytes=sink.count, sha256=sink.hash.hexdigest()), parts=sink.parts,
        every_selected_original_byte_and_mode_captured=True, original_qualification_reexecuted=False)
    common.save(output / 'archive.json', archive)
    for name in ('common.py', 'unfreeze.py'):
        raw = common.read(HERE / name)
        with (output / name).open('xb') as target:
            target.write(raw)
    result = dict(status='PASS_ALL_PRESENT_PHYSICAL_ORIGINALS_CAPTURED',
        files=len(rows), logical_bytes=archive['logical_bytes'],
        compressed_archive=archive['compressed_archive'], parts=len(sink.parts),
        archive_manifest=common.simple(common.identity(output / 'archive.json')),
        source_qualification_or_native_PASS_inferred=False)
    common.save(output / 'capture-report.json', result)
    print(json.dumps(result), flush=True)

if __name__ == '__main__':
    main()
