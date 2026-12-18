import base64
import copy
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path('/tmp/heptatorch-public-metadata3606-v1')
OUT = ROOT / 'observer-H-source-request-v1'
PACKAGE = ROOT / 'observer-v2'
HROOT = '/tmp/HeptaTorch-public-cumsum224-metadata3607-source-H-v1'
HPATH = '/tmp/HeptaTorch-public-cumsum224-metadata3607-source-bootstrap-v1.py'

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))

def save(name, raw):
    if not isinstance(raw, bytes):
        raw = (json.dumps(raw, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    with (OUT / name).open('xb') as stream:
        stream.write(raw)
    return pin(raw)

old = (OUT / 'basis-bootstrap.py').read_bytes()
assert pin(old) == dict(bytes=84000, sha256='f9d2cbe914ecb2e5ee0a82bb82f357a3742db5fead0cc94b7a171954135c9bc5')
files = []
for path in sorted(PACKAGE.rglob('*')):
    if path.is_file():
        raw = path.read_bytes()
        files.append(dict(name=path.relative_to(PACKAGE).as_posix(), **pin(raw), base64=base64.b64encode(raw).decode()))
assert len(files) == 26
bundle = (json.dumps(dict(schema='heptatorch.public-cumsum224.metadata3607-source-transport.v1', files=files), sort_keys=True, separators=(',', ':')) + '\n').encode()
packed = gzip.compress(bundle, mtime=0)
assert gzip.decompress(packed) == bundle
save('source-bundle.json.gz', packed)
current = old.decode()
edits = []
def edit(before, after, count=1):
    global current
    assert before != after and current.count(before) == count, (before[:100], current.count(before), count)
    current = current.replace(before, after)
    edits.append(dict(before=before, after=after, count=count))

old_encoded = current.split('packed=base64.b64decode("', 1)[1].split('",validate=True)', 1)[0]
edit(old_encoded, base64.b64encode(packed).decode())
edit('len(packed)==61296 and hashlib.sha256(packed).hexdigest()=="8825bb2dfee5ce5eb1044e00a941f61747d8fbc7e61e2b6504b2d925134ff4df"',
     'len(packed)=='+str(len(packed))+' and hashlib.sha256(packed).hexdigest()=="'+sha(packed)+'"')
edit('len(raw)==186508 and hashlib.sha256(raw).hexdigest()=="ca53f170cf83e3c2cb306386b4b373df05551dbb81de15c857237e87a58fa7ba"',
     'len(raw)=='+str(len(bundle))+' and hashlib.sha256(raw).hexdigest()=="'+sha(bundle)+'"')
edit('len(bundle["files"])==18', 'len(bundle["files"])==26')
edit('/tmp/HeptaTorch-public-float-cumsum224-native-source-H-v1', HROOT, 3)
edit('repository/tests/public_float_cumsum_v1/native', 'repository/tests/public_float_cumsum_v2/native')
edit('d1521aa4be663efec0c55a793696f42c9e793c88a4260b86f7b24cf3f0ef93b4', '817387ff22a355eba1752217ee465f5b8388e0702612e082114a4bfd3d1e6e35')
edit('/tmp/HeptaTorch-public-float-cumsum3604-native-H-v2', '/tmp/HeptaTorch-public-rankn-metadata3607-native-H-v1', 2)
edit('93f128c4eeb889a57fdaac7cce39a79046b5fceb099753d49c49616bbcb23253', 'ade22732741aec99f7a64f1a82f9b2ed3e1c9b5e6fcbd430bafdd3ebf2b7e756')
edit('"13135872"', '"13139968"')
edit('RESTORED_COMPLETE18_PUBLIC224_CONSUMER', 'RESTORED_COMPLETE26_PUBLIC224_METADATA_CONSUMER')
raw = current.encode()
restored = current
for row in reversed(edits):
    assert restored.count(row['after']) == row['count'], row['after'][:100]
    restored = restored.replace(row['after'], row['before'])
assert restored.encode() == old
compile(raw, HPATH, 'exec', dont_inherit=True, optimize=0)
bootstrap = save('bootstrap.py', raw)
original_request = json.loads((OUT / 'basis-request.json').read_bytes())
request = copy.deepcopy(original_request)
request['args'] = ['-I', '-S', '-B', '-c', 'from pathlib import Path;import hashlib;p=Path('+json.dumps(HPATH)+');b=p.read_bytes();assert len(b)=='+str(len(raw))+' and hashlib.sha256(b).hexdigest()=='+json.dumps(sha(raw))+';exec(compile(b,str(p),"exec"),{"__name__":"__main__","__file__":str(p)})']
request['idempotency_key'] = 'heptatorch-public-cumsum224-metadata3607-source-v1-20261216'
assert {k:v for k,v in request.items() if k not in ('args','idempotency_key')} == {k:v for k,v in original_request.items() if k not in ('args','idempotency_key')}
assert request['timeout_seconds'] == 1200 and request['memory_max_bytes'] == 4294967296 and request['cpu_quota_percent'] == 200 and request['nice'] == 10
save('request.json', request)
proof = dict(schema='heptatorch.public-cumsum224.metadata3607-source-transport.v1', status='PASS_COMPLETE_ORIGINAL_TRANSPORT_INVERSE', original=pin(old), successor=bootstrap, edits=edits, complete_inverse=True,
             package_files=26, bundle=pin(bundle), packed=pin(packed), H_root=HROOT, H_bootstrap=HPATH,
             original_h_resource_limits_unchanged=True, source_wrapper_unchanged=True, fixed_reference_unchanged=True, Torch_executed=False, native_executed=False)
save('whole-transport-inverse.json', proof)
summary = {k:v for k,v in proof.items() if k != 'edits'}
summary['edits_count'] = len(edits)
save('transport-summary.json', summary)
print(json.dumps(summary, sort_keys=True))
