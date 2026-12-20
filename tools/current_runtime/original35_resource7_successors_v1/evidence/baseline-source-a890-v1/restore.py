"""Verify and optionally restore complete source and original failure evidence."""
from pathlib import Path, PurePosixPath
import argparse, base64, hashlib, io, json, re, stat, tarfile

HERE = Path(__file__).resolve().parent

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    transport = json.loads((HERE / 'archive-transport.json').read_bytes())
    need(set(transport['archives']) == {'complete_sources', 'original_baseline', 'read_transports'}, 'exact archive population')
    restored, indexes = {}, {}
    for name, spec in transport['archives'].items():
        raw, seen = bytearray(), set()
        for part in spec['parts']:
            path = PurePosixPath(part['path'])
            need(not path.is_absolute() and '..' not in path.parts and path.as_posix() not in seen, 'unique confined archive part')
            seen.add(path.as_posix())
            encoded = (HERE / path).read_bytes()
            need(pin(encoded) == part['encoded'], 'complete encoded part')
            decoded = base64.b64decode(encoded, validate=True)
            need(pin(decoded) == part['raw'] and part['offset'] == len(raw), 'complete contiguous raw part')
            raw.extend(decoded)
        index = json.loads((HERE / 'indexes' / (name + '.json')).read_bytes())
        need(pin(raw) == spec['archive'] == index['archive'], 'entire original archive')
        saved = {}
        with tarfile.open(fileobj=io.BytesIO(raw), mode='r:xz') as archive:
            members = archive.getmembers()
            need(len(members) == len(index['files']), 'entire member population')
            for member, row in zip(members, index['files']):
                path = PurePosixPath(member.name)
                need(member.isfile() and member.name == row['path'] and member.mode == row['mode'], 'ordinary pinned member and mode')
                need(not path.is_absolute() and '..' not in path.parts and member.name not in saved, 'unique confined member')
                value = archive.extractfile(member).read()
                need(pin(value) == {key: row[key] for key in ('bytes', 'sha256')}, 'whole original member')
                saved[member.name] = value
        restored[name], indexes[name] = saved, index
    sources = restored['complete_sources']
    need(len(sources) == 11 and sum(map(len, sources.values())) == 15078465, 'all eleven complete source members')
    for name, expected, functions in [
        ('actual/runtime.hepta', dict(bytes=11423800, sha256='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'), 3632),
        ('canonical800/runtime.hepta', dict(bytes=2664217, sha256='aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'), 800),
    ]:
        need(pin(sources[name]) == expected, 'entire exact HIA source')
        names = re.findall(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\(', sources[name], re.M)
        need(len(names) == len(set(names)) == functions, 'complete unique function population')
    baseline = restored['original_baseline']
    need(len(baseline) == 3, 'both original failed reports and original inventory')
    need(pin(baseline['original/resource7/report.json']) == dict(bytes=617064, sha256='c0cef9bd22ea4a1e4c4d147ee97906d30b3e2664b1d05a02a02c86985013bb27'), 'entire original failed resource7 report')
    need(pin(baseline['original/resource7/r3/actual/report.json']) == dict(bytes=689695, sha256='93302acdf0d0085c20cc1238b2d4159b4ddb501c1e05d6f0babfab022ab5748d'), 'entire original failed R3 report')
    original = json.loads(baseline['original/resource7/report.json'])
    r3 = json.loads(baseline['original/resource7/r3/actual/report.json'])
    need(original['status'] == 'FAIL' and original['native_executed'] is True, 'original failed outcome remains failed')
    need(r3['status'] == 'FAIL' and r3['case_count'] == 3 and r3['passed'] == 2, 'original R3 denominator and failure retained')
    need(len(restored['read_transports']) == 40, 'all preserved read records')
    if args.output:
        args.output.mkdir(parents=True, exist_ok=False)
        for archive_name, saved in restored.items():
            for row in indexes[archive_name]['files']:
                path = args.output / archive_name / row['path']
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open('xb') as handle:
                    handle.write(saved[row['path']])
                path.chmod(row['mode'])
                need(path.read_bytes() == saved[row['path']] and stat.S_IMODE(path.stat().st_mode) == row['mode'], 'restored exact bytes and mode')
    print(json.dumps(dict(status='PASS_COMPLETE_SOURCE_AND_ORIGINAL_FAILED_BASELINES', source_files=11,
        source_bytes=15078465, actual_source_functions=3632, canonical_source_functions=800,
        baseline_files=3, read_transport_files=40, original_resource7_status='FAIL',
        new_resource7_native_executed=False, Torch_executed=False,
        restored_files_have_new_physical_identities=bool(args.output), resource7_status='OPEN',
        whole35_status='OPEN', all17_full_subsystems_status='OPEN_HOLD', full_pytorch_rewrite_complete=False), sort_keys=True))

if __name__ == '__main__':
    main()
