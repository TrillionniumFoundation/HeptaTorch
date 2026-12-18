import gzip
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import time

ROOT = Path(__file__).resolve().parent
READER = Path('/tmp/heptatorch-public-metadata3606-v1/custody-v2/custody.py')

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def write(name, raw):
    with (ROOT/name).open('xb') as stream:
        stream.write(raw)

def save(name, value):
    write(name, (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode())

chunks = list(sorted(ROOT.glob('chunk-*.bin')))
assert len(chunks) == 13
receipts = json.loads((ROOT/'transfer-receipts.json').read_bytes())
assert len(receipts['chunks']) == 13
values = []
for path, receipt in zip(chunks, receipts['chunks']):
    raw = path.read_bytes()
    assert pin(raw) == {key: receipt[key] for key in ('bytes', 'sha256')}
    assert receipt['offset'] == sum(map(len, values))
    values.append(raw)
raw = b''.join(values)
assert pin(raw) == dict(bytes=797354, sha256='b2c57adfacbdf44bc85552415a8e20de409ed002744fe77ad39790c0b8a4044d')
complete = gzip.decompress(raw)
assert pin(complete) == dict(bytes=12257280, sha256='4d23c5744116e0209f3fdde07a199c1305d1cf543e7628866b4be96deb9b2c85')
archive = ROOT/'complete-native-and-pure.tar.gz'
write(archive.name, raw)
assert pin(READER.read_bytes()) == dict(bytes=12708, sha256='ce02822f2dd2b689f55ed29d771dff33ab1335dc9c4b962f7f585c01974571bc')
argv = [sys.executable, '-I', '-S', '-B', str(READER), '--verify', str(archive), '--report', str(ROOT/'primary-readback.json')]
started = time.monotonic()
child = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=600)
write('reader.stdout', child.stdout)
write('reader.stderr', child.stderr)
save('reader-process.json', dict(argv=argv, exit_code=child.returncode, elapsed_seconds=time.monotonic()-started,
                               stdout=pin(child.stdout), stderr=pin(child.stderr), new_native=False, new_Torch=False))
assert child.returncode == 0 and child.stderr == b''
actual = json.loads((ROOT/'primary-readback.json').read_bytes())
expected = json.loads((ROOT/'H-report.json').read_bytes())
assert expected.pop('all_physical_inputs_rechecked') == 1623
assert actual == expected and actual['members'] == 1624
assert (actual['cases'], actual['accepted'], actual['expected_errors'], actual['frames'], actual['checks']) == (224, 212, 12, 4396, 20812)
reports = {}
with tarfile.open(fileobj=io.BytesIO(complete), mode='r:') as package:
    for member, destination, identity in (
        ('source/source-result/report.json', 'complete-source-report.json', dict(bytes=835885, sha256='232dbd90a6795ae8f40f376f9bd3cd80b03d8659ce45834f057f59f26ce081c2')),
        ('execution/native/report.json', 'complete-native-report.json', dict(bytes=1589259, sha256='3dd00d3a5509f63597fbfad518b1e769a77c2fdf8a5921d52db772d87d474ad2')),
        ('execution/pure/report.json', 'complete-pure-report.json', dict(bytes=2494778, sha256='9870d141059f24b2f960c76d6997e1a5ec27dcbee75d987a0420ccf678474440')),
    ):
        report_raw = package.extractfile(member).read()
        assert pin(report_raw) == identity
        write(destination, report_raw)
        reports[member] = json.loads(report_raw)
assert reports['execution/native/report.json']['cases'] == reports['execution/pure/report.json']['cases']
save('independent-join.json', dict(status='PASS_ALL1624_MEMBERS_AND_COMPLETE224_NATIVE_PURE_JOIN',
                                  archive=pin(raw), uncompressed=pin(complete), whole_H_report_equal=True,
                                  cases=224, accepted=212, expected_errors=12, frames=4396, checks=20812,
                                  complete_native_pure_case_dictionaries_equal=True,
                                  fixed_reference_included=True, new_native=False, new_Torch=False,
                                  original35_qualification=False, original_Owner_qualification=False))
print(json.dumps(dict(status='PASS_ALL1624_MEMBERS_AND_COMPLETE224_NATIVE_PURE_JOIN',
                      cases=224, frames=4396, checks=20812, archive=pin(raw)), sort_keys=True))
