#!/usr/bin/env python3
"""Verify every pinned normal4 archive member and restore the complete native capture."""
import argparse, base64, hashlib, importlib.util, io, json, lzma, stat, tarfile
from pathlib import Path, PurePosixPath


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--repository', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = args.repository.resolve(strict=True)
    package = root / 'reports/native_typed_clone2732_normal4_cloud_complete_v1'
    original = root / 'tools/current_runtime/typed_clone2732_normal4_ci_v1/run.py'
    original_raw = original.read_bytes()
    spec = importlib.util.spec_from_file_location('normal4_unchanged_complete_package_reader', original)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    before = module.snapshot(package)
    supplement = module.original_child_supplement(package)
    index = json.loads((package / 'archive-index.json').read_bytes())
    args.output.mkdir(parents=True, exist_ok=False)
    encoded = []
    for row in index['parts']:
        body = (package / row['name']).read_bytes()
        need(pin(body) == {key:row[key] for key in ('bytes','sha256')}, 'complete encoded part')
        encoded.append(body)
    compressed = base64.b64decode(b''.join(encoded), validate=True)
    need(pin(compressed) == index['archive'], 'complete original XZ identity')
    del encoded
    catalogue = {row['member']:row for row in index['content_members'].values()}
    need(len(catalogue) == index['unique_content_members'] == 644, 'complete unique content population')
    native_prefix = index['native_root'] + '/native4-v1/'
    selected = {name:row for name,row in index['files'].items() if name.startswith(native_prefix)}
    need(selected, 'the complete original native capture')
    aliases = {}
    for name, row in index['files'].items():
        path = PurePosixPath(name)
        need(path.is_absolute() and '..' not in path.parts and str(path) == name
             and row['original_path'] == name, 'whole exact original pathname')
        need(row['member'] in catalogue, 'every original alias has a declared immutable member')
        member = catalogue[row['member']]
        need(all(row[key] == member[key] for key in ('bytes','sha256')), 'every original alias retains all bytes')
        aliases.setdefault(row['member'], []).append((name,row))
    need(len(index['files']) == index['file_count'] == 2293
         and sum(row['bytes'] for row in index['files'].values()) == index['original_bytes'] == 505889723,
         'entire original logical population is validated')
    class Counted:
        def __init__(self, reader):
            self.reader, self.count, self.digest = reader, 0, hashlib.sha256()
        def read(self, size=-1):
            need(0 <= size <= 16*1024*1024, 'bounded streaming decompression read')
            raw = self.reader.read(size)
            self.count += len(raw)
            need(self.count <= index['tar']['bytes'], 'no decompressed suffix beyond the pinned tar')
            self.digest.update(raw)
            return raw
    restored, observed = {}, {}
    with lzma.LZMAFile(io.BytesIO(compressed), 'rb') as decoder:
        stream = Counted(decoder)
        with tarfile.open(fileobj=stream, mode='r|') as archive:
            for member in archive:
                need(member.name in catalogue and member.name not in observed, 'exact unique archive member')
                row = catalogue[member.name]
                need(member.isfile() and not member.issym() and not member.islnk()
                     and member.mode == 0o600 and member.size == row['bytes'], 'original immutable member type/mode/size')
                raw = archive.extractfile(member).read()
                identity = pin(raw)
                need(identity == {key:row[key] for key in ('bytes','sha256')}, 'every complete archive member verified')
                observed[member.name] = identity
                for name, alias in aliases.get(member.name, ()):
                    if name not in selected:
                        continue
                    destination = args.output / 'tree' / name.lstrip('/')
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    with destination.open('xb') as target:
                        target.write(raw)
                    destination.chmod(alias['mode'])
                    need(pin(destination.read_bytes()) == identity
                         and stat.S_IMODE(destination.stat().st_mode) == alias['mode'], 'every selected full original byte and mode')
                    restored[name] = dict(path=str(destination), mode=alias['mode'], **identity)
        while stream.read(1024*1024):
            pass
        need(dict(bytes=stream.count, sha256=stream.digest.hexdigest()) == index['tar'], 'complete streaming tar bytes and decoder EOF')
    need(set(observed) == set(catalogue) and set(restored) == set(selected), 'all archive members and selected originals consumed')
    need(module.snapshot(package) == before and original.read_bytes() == original_raw, 'all complete original package and reader unchanged')
    report = dict(schema='heptatorch.normal4.complete-archive-selected-native-restoration.v1',
        status='PASS_ALL644_MEMBERS_AND_ALL2293_ALIASES_SELECTED_COMPLETE_NORMAL4_NATIVE',
        complete_package_inputs=before, original_reader=pin(original_raw), original_child_supplement=supplement,
        archive=index['archive'], tar=index['tar'], entire_unique_members=644,
        entire_original_file_aliases=2293, entire_original_logical_bytes=505889723,
        all_member_bytes_verified=observed, selected_originals=restored,
        selected_original_files=len(restored), selected_original_bytes=sum(row['bytes'] for row in restored.values()),
        source=index['source'], native=index['native'], complete_original_full_restore_executed=False,
        complete_original_pure_reexecuted=False, numeric_qualification_transferred=False,
        native_executed=False, full_pytorch_rewrite_complete=False)
    (args.output / 'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps({key:report[key] for key in ('status','entire_unique_members','selected_original_files','selected_original_bytes')}))


if __name__ == '__main__':
    main()
