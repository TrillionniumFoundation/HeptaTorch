#!/usr/bin/env python3
"""Retain every actual file and complete ZIP after a closed process."""
import argparse,base64,hashlib,io,json,stat,zipfile,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def ver(p):
    s=p.stat();return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def need(v,m):
    if not v:raise AssertionError(m)
a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--label',required=True);args=a.parse_args()
need(args.label and all(c in 'abcdefghijklmnopqrstuvwxyz0123456789-_' for c in args.label),'simple label')
source=ROOT/'new-cases'/args.label;output=ROOT/'custody'/args.label;output.mkdir(parents=True,exist_ok=False)
terminal=json.loads((source/'TERMINAL.json').read_bytes())
need(terminal['child_reaped'] and terminal['process_group_gone'] and terminal['stdout_EOF'] and terminal['stderr_EOF'],'complete actual terminal before capture')
names=sorted(p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file())
rows=[];bodies={};physical={}
for name in names:
    p=source/name;need(not p.is_symlink() and stat.S_ISREG(p.stat().st_mode),'ordinary member')
    old=ver(p);body=p.read_bytes();need(old==ver(p),'stable body');bodies[name]=body;physical[name]=old
    row={'path':name,**pin(body)}
    if name.endswith('.gz'):
        d=zlib.decompressobj(31);raw=d.decompress(body)+d.flush()
        need(d.eof and not d.unused_data and not d.unconsumed_tail,'whole nested gzip')
        row['decoded']=pin(raw)
    rows.append(row)
buffer=io.BytesIO()
with zipfile.ZipFile(buffer,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for name in names:
        item=zipfile.ZipInfo(name,(1980,1,1,0,0,0));item.compress_type=zipfile.ZIP_DEFLATED;item.external_attr=0o100644<<16
        z.writestr(item,bodies[name])
raw=buffer.getvalue()
with zipfile.ZipFile(io.BytesIO(raw)) as z:
    need(z.namelist()==names and z.testzip() is None,'full ZIP inventory and CRC')
    for row in rows:
        need(z.read(row['path'])==bodies[row['path']],'whole ZIP member')
        row['CRC']=z.getinfo(row['path']).CRC
for name in names:need(ver(source/name)==physical[name] and (source/name).read_bytes()==bodies[name],'closed originals unchanged')
(output/'complete.zip').write_bytes(raw);parts=[]
for n,offset in enumerate(range(0,len(raw),262144)):
    chunk=raw[offset:offset+262144]
    doc={'schema':'heptatorch.empty-gradient.complete-zip-part.v2','part':n,'offset':offset,'zip':pin(raw),'decoded':pin(chunk),'base64':base64.b64encode(chunk).decode()}
    pr=enc(doc);name='part-%03d.json'%n;(output/name).write_bytes(pr)
    parts.append({'path':name,**pin(pr),'decoded':pin(chunk),'offset':offset})
index={'schema':'heptatorch.empty-gradient.complete-case-custody.v2','label':args.label,'ZIP':pin(raw),'parts':parts,'members':rows,'physical_originals':physical,'terminal':terminal,'all_original_files_retained':True,'complete_CRC_and_nested_EOF':True,'model_reexecuted':False,'old_lost_execution_identity_reconstructed':False,'program':pin(Path(__file__).read_bytes())}
(output/'INDEX.json').write_bytes(enc(index))
print(json.dumps({'label':args.label,'members':len(rows),'ZIP':pin(raw),'index':pin(enc(index)),'parts':len(parts)},sort_keys=True),flush=True)
