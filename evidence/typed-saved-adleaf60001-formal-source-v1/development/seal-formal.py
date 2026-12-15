#!/usr/bin/env python3
import base64
import hashlib
import io
import json
from pathlib import Path
import stat
import tarfile

BASE=Path(__file__).resolve().parent
OUT=BASE/'sealed-v1';OUT.mkdir(exist_ok=False)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def read(p):
    a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
    raw=p.read_bytes();b=p.lstat();assert all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink'))
    return raw,dict(path=str(p),**pin(raw),mode=stat.S_IMODE(a.st_mode),physical=[a.st_dev,a.st_ino,a.st_size,a.st_mode,a.st_mtime_ns,a.st_ctime_ns,a.st_nlink])
def dump(p,v):
    with p.open('x') as f:json.dump(v,f,sort_keys=True,indent=2);f.write('\n')
report=json.loads((BASE/'actual-source-first-v1/report.json').read_bytes())
sources={}
for path in report['bound_input_inventory']:sources['repository/'+str(Path(path).relative_to(BASE/'repository'))]=Path(path)
for path in (BASE/'actual-source-first-v1').rglob('*'):
    if path.is_dir():continue
    sources['source/'+str(path.relative_to(BASE/'actual-source-first-v1'))]=path
manifest=json.loads((BASE/'production-manifest.json').read_bytes())
for name in manifest:sources['repository/'+name]=BASE/'repository'/name
for name in ['generate-formal.py','generator-helpers.py','derive-policy.py','verify-source-template.py','check-formal.py','check-formal-before-external-pin-fix.py','check-formal-before-relative-output-fix.py','check-formal-before-archive-selection-fix.py','check-result-v4.json','production-manifest.json','workflow-inputs.json','generation-result.json','complete-module-inverse.json','original-execution-sdk.json','old228-source-report.json']:
    sources['development/'+name]=BASE/name
rows={};archive=OUT/'complete-source-and-local-SOURCE.tar.xz'
with tarfile.open(archive,'w:xz',preset=6,format=tarfile.PAX_FORMAT) as tar:
    for name,p in sorted(sources.items()):
        raw,row=read(p);rows[name]=row;info=tarfile.TarInfo(name);info.size=len(raw);info.mode=row['mode'];info.mtime=0;info.uid=info.gid=0;tar.addfile(info,io.BytesIO(raw))
seen=set();total=0
with tarfile.open(archive,'r:xz') as tar:
    for member in tar:
        assert member.isreg() and member.name in rows and member.name not in seen
        row=rows[member.name];raw=tar.extractfile(member).read();assert pin(raw)=={k:row[k] for k in ('bytes','sha256','git_blob_sha1')} and member.mode==row['mode']
        assert read(sources[member.name])[1]==row
        seen.add(member.name);total+=len(raw)
assert seen==set(rows)
dump(OUT/'member-manifest.json',dict(schema='heptatorch.saved60001.formal-original-SOURCE-members.v1',members=rows,member_count=len(rows),total_payload_bytes=total,restored_files_must_not_claim_original_inodes=True))
raw=archive.read_bytes();parts=[]
for i,off in enumerate(range(0,len(raw),262144)):
    part=raw[off:off+262144];text=base64.b64encode(part).decode();name='archive-part-%03d.txt'%i
    with (OUT/name).open('x') as f:f.write(text)
    assert base64.b64decode((OUT/name).read_bytes(),validate=True)==part
    parts.append(dict(name=name,offset=off,decoded=pin(part),carrier=pin(text.encode())))
dump(OUT/'transport.json',dict(schema='heptatorch.saved60001.formal-original-SOURCE-transport.v1',archive=pin(raw),manifest=pin((OUT/'member-manifest.json').read_bytes()),members=len(rows),payload_bytes=total,parts=parts,all_members_reread_and_original_sources_rechecked=True))
print(json.dumps(dict(archive=pin(raw),members=len(rows),payload_bytes=total,parts=len(parts)),sort_keys=True))
