#!/usr/bin/env python3
"""Archive all new normal4/native/pure originals, failed setup, and complete input closure."""
import base64,hashlib,io,json,lzma,shutil,stat,tarfile
from pathlib import Path
H=Path(__file__).resolve().parent
R=H/'cloud2732-normal4-complete-archive-v1';P=R/'package';P.mkdir(parents=True,exist_ok=False)
roots=[H/('cloud-normal2732-four-v%d'%i) for i in range(1,6)]
roots += [H/'cloud2732-normal4-pure-v1',H/'cloud-candidate2732-v1']
files={p for root in roots for p in root.rglob('*') if p.is_file()}
files|={p for p in H.glob('run-cloud-normal4*.py')}
files|={H/'prepare-cloud-normal4.py',H/'run-cloud-pure4.py',H/'recovered-owner-client-fetch.json'}
top=json.loads((H/'cloud-candidate2732-v1/paired-v1/report.json').read_bytes())
files|={Path(p) for p in top['inputs']}
files|={Path(p['path']) for p in top['child_reports'].values()}
native=json.loads((H/'cloud-normal2732-four-v5/native4-v1/report.json').read_bytes())
pure=json.loads((H/'cloud2732-normal4-pure-v1/pure4-v1/complete-readback.json').read_bytes())
assert native['status']=='PASS_TYPED_CLONE2732_NORMAL4_NATIVE' and len(native['rows'])==4 and not native['failures']
assert pure['status']=='PASS_COMPLETE2732_NEW_CLOUD_NORMAL4_RAW_REPLAY' and pure['children_started']==0
records={};blobs={};buffer=io.BytesIO()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
with tarfile.open(fileobj=buffer,mode='w',format=tarfile.USTAR_FORMAT) as archive:
    for p in sorted(files):
        before=p.lstat();assert stat.S_ISREG(before.st_mode)
        raw=p.read_bytes();after=p.lstat()
        assert (before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns,before.st_mode)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns,after.st_mode)
        identity=pin(raw);sha=identity['sha256'];member='blobs/'+sha+'.bin'
        record=dict(original_path=str(p),member=member,mode=stat.S_IMODE(before.st_mode),**identity)
        records[str(p)]=record
        if sha not in blobs:
            blobs[sha]=dict(member=member,**identity)
            info=tarfile.TarInfo(member);info.size=len(raw);info.mode=0o600;info.uid=info.gid=0;info.mtime=0
            archive.addfile(info,io.BytesIO(raw))
        else:assert blobs[sha]['bytes']==len(raw)
tar=buffer.getvalue();xz=lzma.compress(tar,preset=6);encoded=base64.b64encode(xz);parts=[]
for i,at in enumerate(range(0,len(encoded),524288)):
    b=encoded[at:at+524288];name='complete-originals.tar.xz.base64-part%03d'%i;(P/name).write_bytes(b);parts.append(dict(name=name,**pin(b)))
index=dict(schema='heptatorch.cloud2732.normal4.complete-CAS-archive.v1',
    files=records,content_members=blobs,file_count=len(records),original_bytes=sum(x['bytes'] for x in records.values()),
    unique_content_members=len(blobs),unique_content_bytes=sum(x['bytes'] for x in blobs.values()),
    archive=pin(xz),tar=pin(tar),parts=parts,
    native_root=str(H/'cloud-normal2732-four-v5'),pure_root=str(H/'cloud2732-normal4-pure-v1'),
    candidate_root=str(H/'cloud-candidate2732-v1'),frozen_root=str(H/'cloud-normal2732-four-v4/frozen-original-tree'),
    frozen_map=str(H/'cloud-normal2732-four-v5/frozen-original-map.json'),
    original_pure_controller=str(H/'cloud2732-normal4-pure-v1/source/replay.py'),
    setup_failure_roots=[str(H/('cloud-normal2732-four-v%d'%i)) for i in range(1,5)],
    source=native['source'],native=native['native'],cases=4,frames=56,owners=64,logical_owner_bytes=44737536,
    native_and_pure_successes=True,complete_source_and_reference_closure_included=True,
    desktop48_capture_included=False,desktop48_qualification_transferred=False,
    old_desktop_jobs_restarted=False,full_pytorch_rewrite_complete=False)
(P/'archive-index.json').write_text(json.dumps(index,sort_keys=True,indent=2)+'\n')
shutil.copyfile(H/'restore-cloud-normal4.py',P/'restore.py');shutil.copyfile(Path(__file__),P/'prepare.py')
for p,r in records.items():
    value=Path(p);assert pin(value.read_bytes())=={k:r[k] for k in ('bytes','sha256')} and stat.S_IMODE(value.stat().st_mode)==r['mode']
print(json.dumps({k:index[k] for k in ('file_count','original_bytes','unique_content_members','unique_content_bytes','archive')},sort_keys=True),flush=True)

