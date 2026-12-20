"""Preserve actual rank-N client records and verify every original byte."""
from pathlib import Path
import base64, difflib, gzip, hashlib, io, json, stat, tarfile, zlib
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'publication-v1'
OUT.mkdir(exist_ok=False)
NATIVE = dict(bytes=13639680, sha256='c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf')

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def stamp(s):
    return dict(device=s.st_dev, inode=s.st_ino, mode=stat.S_IMODE(s.st_mode), links=s.st_nlink,
                bytes=s.st_size, mtime_ns=s.st_mtime_ns, ctime_ns=s.st_ctime_ns)

def read(path):
    before = path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1
    raw = path.read_bytes()
    assert stamp(before) == stamp(path.lstat())
    return raw, stamp(before)

def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + '\n')

def inverse(before, after):
    old, new = before.splitlines(True), after.splitlines(True)
    edits = []
    for tag, a, b, c, d in difflib.SequenceMatcher(a=old, b=new, autojunk=False).get_opcodes():
        if tag != 'equal':
            edits.append(dict(old_start=a, old_stop=b, new_start=c, new_stop=d,
                              before=''.join(old[a:b]), after=''.join(new[c:d])))
    rebuilt, restored = old[:], new[:]
    for e in reversed(edits):
        assert ''.join(rebuilt[e['old_start']:e['old_stop']]) == e['before']
        rebuilt[e['old_start']:e['old_stop']] = e['after'].splitlines(True)
        assert ''.join(restored[e['new_start']:e['new_stop']]) == e['after']
        restored[e['new_start']:e['new_stop']] = e['before'].splitlines(True)
    assert ''.join(rebuilt) == after and ''.join(restored) == before
    return dict(before=pin(before.encode()), after=pin(after.encode()), edits=edits,
                whole_forward_and_inverse_verified=True)

candidate = ROOT / 'candidate/heptatorch'
expected = {
    '__init__.py': (635, '93a3fcd624eb0930f22f9e67f44fcdfd349c727a417386975cddc65887c57e25'),
    '_native.py': (17770, '4cb219b0c18a736639fcbd4ea387f59103c20c777639102e6da0d46361f27a86'),
    '_tensor.py': (24411, '5ef05ff3968a37cd008ece8728817017fca95e66b7e9d15408cadfb0922eeb58'),
    '_rankn.py': (6043, 'bae8c4a6c0ee1cb5c29eb5647a5c8dd150151315aec54fecf80e1db26205c648'),
}
for name, (size, digest) in expected.items():
    assert pin(read(candidate / name)[0]) == dict(bytes=size, sha256=digest)
before = read(ROOT / 'baseline/heptatorch/_tensor.py')[0]
assert pin(before) == dict(bytes=22407, sha256='400554c822c926d76a9f8a88f730488f84eee682b00216806ee02daa47b39472')
for name in ('__init__.py', '_native.py'):
    assert read(ROOT / 'baseline/heptatorch' / name)[0] == read(candidate / name)[0]
proof = dict(schema='heptatorch.python.rankn.source-inverse.v1',
             tensor=inverse(before.decode(), read(candidate / '_tensor.py')[0].decode()),
             new_module=pin(read(candidate / '_rankn.py')[0]), new_module_inverse='remove _rankn.py',
             unchanged_modules=['__init__.py', '_native.py'], earlier_candidate_corrections={})
for name in ('_tensor.py', '_rankn.py'):
    proof['earlier_candidate_corrections'][name] = inverse(
        read(ROOT / 'candidate-attempt1/heptatorch' / name)[0].decode(),
        read(candidate / name)[0].decode())
save(OUT / 'source-inverse.json', proof)

actual = ROOT / 'complete-client-cold-v1'
report = json.loads(read(actual / 'report.json')[0])
assert report['status'] == 'PASS_CURRENT_COLD_IMAGE_PUBLIC_RANKN26_AND_LEGACY21'
assert report['total_cases'] == 47 and report['native'] == NATIVE and report['all_inputs_unchanged']
for name, expected_pin in report['inputs'].items():
    assert pin(read(Path(name))[0]) == expected_pin
traces = []
for path in sorted(actual.rglob('transport.json')):
    terminal = json.loads(read(path)[0])
    assert terminal['clean_eof'] and terminal['process_stopped'] and terminal['exit_code'] == 0
    assert not terminal['cleanup_errors'] and terminal['binary_before'] == terminal['binary_after'] == NATIVE
    payloads = {}
    for name, field in [('requests.frames.bin', 'requests.frames.bin'),
                        ('responses.frames.bin', 'responses.frames.bin'),
                        ('frames.jsonl', 'frames.jsonl'), ('stderr.bin', 'stderr'),
                        ('stdout-after-responses.bin', 'stdout_after_responses')]:
        raw = read(path.parent / name)[0]
        assert pin(raw) == terminal[field]
        payloads[name] = raw
    offsets = dict(request=0, response=0)
    entries = [json.loads(line) for line in payloads['frames.jsonl'].splitlines()]
    for number, entry in enumerate(entries, 1):
        assert entry['frame'] == number
        for field, filename in [('request', 'requests.frames.bin'), ('response', 'responses.frames.bin')]:
            start, size = offsets[field], entry[field]['bytes']
            assert pin(payloads[filename][start:start+size]) == entry[field]
            offsets[field] += size
    assert len(entries) == terminal['completed_frames'] == terminal['attempted_frames']
    assert offsets['request'] == len(payloads['requests.frames.bin'])
    assert offsets['response'] == len(payloads['responses.frames.bin'])
    traces.append(dict(path=str(path.relative_to(ROOT)), frames=len(entries), terminal=pin(read(path)[0])))
assert len(traces) >= 47
save(OUT / 'independent-frames.json', dict(status='PASS_COMPLETE_CURRENT47_FRAME_READBACK',
     native=NATIVE, traces=traces, processes=len(traces), frames=sum(r['frames'] for r in traces)))

groups = ['baseline', 'candidate-attempt1', 'candidate', 'original-native-probe-v1',
          'rankn-direct-protocol-v2', 'f64-dense-audit-stages-v1', 'actual-client-candidate-v1',
          'actual-client-candidate-v2', 'legacy21-candidate-v1', 'complete-client-cold-v1']
paths = []
for group in groups:
    paths.extend(p for p in (ROOT / group).rglob('*') if p.is_file())
paths.extend(p for p in ROOT.glob('*.py') if p.is_file())
paths.extend([OUT / 'source-inverse.json', OUT / 'independent-frames.json'])
assert len(paths) == len(set(paths))
rows = []
archive = OUT / 'complete-records.tar.gz'
with archive.open('xb') as disk, gzip.GzipFile(fileobj=disk, mode='wb', filename='', mtime=0, compresslevel=9) as zipped:
    with tarfile.open(fileobj=zipped, mode='w|', format=tarfile.PAX_FORMAT) as tf:
        for path in sorted(paths):
            raw, identity = read(path)
            name = str(path.relative_to(ROOT))
            member = tarfile.TarInfo(name)
            member.size, member.mode, member.mtime = len(raw), identity['mode'], 0
            tf.addfile(member, io.BytesIO(raw))
            rows.append(dict(path=name, **pin(raw), mode=identity['mode'], original_identity=identity))
raw_archive = read(archive)[0]
decoder = zlib.decompressobj(31)
unpacked = decoder.decompress(raw_archive) + decoder.flush()
assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
seen = []
with tarfile.open(fileobj=io.BytesIO(unpacked), mode='r:') as tf:
    for member, expected_row in zip(tf, rows, strict=True):
        assert member.isfile() and member.name == expected_row['path'] and member.mode == expected_row['mode']
        raw = tf.extractfile(member).read()
        assert pin(raw) == {k:expected_row[k] for k in ('bytes', 'sha256')}
        assert pin(read(ROOT / member.name)[0]) == pin(raw)
        seen.append(member.name)
assert len(seen) == len(rows)
parts = []
for number, offset in enumerate(range(0, len(raw_archive), 49152)):
    body = base64.b64encode(raw_archive[offset:offset+49152]) + b'\n'
    name = 'archive-part-' + str(number).zfill(4) + '.b64'
    (OUT / name).write_bytes(body)
    parts.append(dict(path=name, **pin(body)))
index = dict(schema='heptatorch.python.rankn.complete-records.v1', archive=pin(raw_archive),
             members=rows, parts=parts, original_members=len(rows),
             original_bytes=sum(r['bytes'] for r in rows), all_originals_whole_readback=True,
             full_gzip_crc_and_eof=True, current_actual_cases=47,
             historical_failures_retained=True, native=NATIVE,
             restored_copies_are_new_physical_files=True, full_pytorch_rewrite_complete=False)
save(OUT / 'archive-index.json', index)
save(OUT / 'preparation.json', dict(status='PASS_COMPLETE_ARCHIVE_AND_ALL_CURRENT_FRAMES',
     originals=len(rows), original_bytes=index['original_bytes'], archive=index['archive'],
     parts=len(parts), processes=len(traces), frames=sum(r['frames'] for r in traces),
     source_inverse=pin(read(OUT / 'source-inverse.json')[0]),
     independent_frames=pin(read(OUT / 'independent-frames.json')[0])))
print(json.dumps(json.loads((OUT / 'preparation.json').read_text()), sort_keys=True))
