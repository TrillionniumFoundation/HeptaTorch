import base64,hashlib,io,json,resource,signal,zipfile
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
P=Path('/workspace/library-files/heptatorch-execution-cp175/precision/f32-lowp-explicit-seed-v1/baseline-custody')
r=json.loads((P/'PACKET.json').read_bytes());idx=json.loads(r['index_raw']);out=bytearray()
for p in r['archive']:
 b=base64.b64decode(p['base64'],validate=True);assert p['offset']==len(out)and len(b)==p['bytes']and hashlib.sha256(b).hexdigest()==p['sha256'];out.extend(b)
assert len(out)==idx['zip']['bytes'] and hashlib.sha256(out).hexdigest()==idx['zip']['sha256']
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
with zipfile.ZipFile(io.BytesIO(out))as z:
 assert z.namelist()==[x['path']for x in idx['files']]
 for x in idx['files']:assert pin(z.read(x['path']))=={k:x[k]for k in ('bytes','sha256','git_blob_sha')}
report=dict(schema='heptatorch.lowp-seed.baseline-independent-complete-local-inverse.v1',status='PASS',archive_bytes=len(out),archive_sha256=hashlib.sha256(out).hexdigest(),members=len(idx['files']),total_original_bytes=idx['total_bytes'],whole_member_CRC_and_bytes_equal=True,physical_identity_inherited=False,native_reexecuted=False)
raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();(P/'COMPLETE_READBACK.json').write_bytes(raw);print(raw.decode(),end='')
