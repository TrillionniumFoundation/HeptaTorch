#!/usr/bin/env python3
"""Preserve both original mixed-group and preexisting-momentum native failures in full."""
import base64,hashlib,json,os,stat,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
DEST=ROOT/'mixed-overlap-history-delivery'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(j):return (json.dumps(j,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def physical(p):
    s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink()
    return {k:getattr(s,'st_'+k) for k in ('dev','ino','mode','size','mtime_ns','ctime_ns')}
def write(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
    assert p.read_bytes()==b
DEST.mkdir(exist_ok=False)
names=[]
for name in ['candidate','actual-mixed-v1','actual-overlap-state-v1']:
    names.extend(p for p in (ROOT/name).rglob('*') if p.is_file())
names.extend(ROOT/n for n in ['CHECK_MIXED_GROUPS.py','CHECK_OVERLAP_STATE.py','RUN_MIXED_GROUPS_ONCE.py','MIXED_CASES.json','OVERLAP_CASES.v1.json','MIXED_REQUEST.v1.json','OVERLAP_REQUEST.v1.json','MIXED_RUNNER_SOURCE_RELATION.json','OVERLAP_WORKER_SOURCE_RELATION.json','PACK_MIXED_OVERLAP_HISTORY.py'])
names=sorted(names,key=lambda p:p.relative_to(ROOT).as_posix());assert len(set(names))==len(names)
archive=DEST/'HeptaTorch_RankN_SGD_Mixed_Overlap_Original_Failures.zip';rows=[]
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in names:
        before=physical(p);b=p.read_bytes();assert physical(p)==before
        name=p.relative_to(ROOT).as_posix();z.writestr(name,b)
        rows.append(dict(path=name,**pin(b),original_physical=before))
with zipfile.ZipFile(archive) as z:
    assert len(z.infolist())==len(rows) and {i.filename for i in z.infolist()}=={r['path'] for r in rows}
    for r in rows:
        raw=z.read(r['path']);assert pin(raw)=={k:r[k] for k in ('bytes','sha256','git_blob_sha')}
        p=ROOT/r['path'];assert physical(p)==r['original_physical'] and p.read_bytes()==raw
        r['zip_CRC32']=z.getinfo(r['path']).CRC
body=archive.read_bytes();archive_pin=pin(body)
index=enc(dict(schema='heptatorch.current-client.mixed-overlap-original-failures.complete-capture.v1',archive=archive_pin,file_count=len(rows),decoded_bytes=sum(r['bytes'] for r in rows),all_original_CRC_SHA1_SHA256_EOF_and_physical_reads=True,no_new_native_or_model_execution=True,files=rows))
write(DEST/'COMPLETE_CAPTURE_INDEX.json',index)
parts=[]
for offset in range(0,len(body),196608):
    chunk=body[offset:offset+196608];name=f'ARCHIVE_PART_{len(parts):03d}.json'
    raw=enc(dict(schema='heptatorch.current-client.mixed-overlap-original-failures.archive-part.v1',archive_sha256=archive_pin['sha256'],offset=offset,decoded=pin(chunk),base64=base64.b64encode(chunk).decode()))
    write(DEST/name,raw);parts.append(dict(path=name,offset=offset,decoded=pin(chunk),**pin(raw)))
assert b''.join(base64.b64decode(json.loads((DEST/r['path']).read_bytes())['base64'],validate=True) for r in parts)==body
manifest=dict(schema='heptatorch.current-client.mixed-overlap-original-failures.complete-capsule.v1',archive=archive_pin,complete_index=pin(index),parts=parts,file_count=len(rows),decoded_bytes=sum(r['bytes'] for r in rows),actual_native_cases=8,original_mixed4_status="FAIL_TWO_ERROR_MAPPINGS",original_existing_buffer4_status="FAIL_ALL4_ERROR_AND_MOMENTUM_ORDER",original_failures_preserved=True,real_native_image_sha256='c6a7f14227e93a55800c13473d42ef5199ee671f938fc9865e7ed9298cfe167f',native_image_preserved_in_combination_original65_delivery=True,full_PyTorch_qualification=False)
write(DEST/'CAPSULE.json',enc(manifest))
print(json.dumps(dict(archive=archive_pin,files=len(rows),decoded_bytes=manifest['decoded_bytes'],parts=len(parts),index=pin(index)),sort_keys=True))
