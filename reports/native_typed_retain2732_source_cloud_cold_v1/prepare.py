#!/usr/bin/env python3
"""Freeze exact2732 source and every original new-cloud double-cold product."""
import base64,hashlib,io,json,lzma,os,shutil,stat,tarfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
R=HERE/'local2732-publication-v1';P=R/'package';P.mkdir(parents=True,exist_ok=False)
C=HERE/'cloud-candidate2732-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    before=p.lstat();assert stat.S_ISREG(before.st_mode)
    data=p.read_bytes();after=p.lstat()
    assert (before.st_dev,before.st_ino,before.st_mode,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_mode,after.st_size,after.st_mtime_ns,after.st_ctime_ns)
    return data
files={p for p in C.rglob('*') if p.is_file()}
files|={p for p in (HERE/'local-source2732-v1').rglob('*') if p.is_file()}
for directory in ('typed_retain2732','basis2724','actual48'):
    files|={p for p in (HERE/directory).iterdir() if p.is_file()}
files|={HERE/name for name in ('checkpoint.json','recover-source2732.py','source2732-receipts.json','prepare-local-cold2732.py','run-local-cold2732.py')}
top=json.loads((C/'paired-v1/report.json').read_bytes())
assert top['status']=='PASS_TYPED_CLONE_PAIRED_COLD_BUILD_ONLY' and top['functions']==2732
for p in top['inputs']:files.add(Path(p))
for value in top['child_reports'].values():files.add(Path(value['path']))
records={};buffer=io.BytesIO()
with tarfile.open(fileobj=buffer,mode='w',format=tarfile.USTAR_FORMAT) as archive:
    for i,p in enumerate(sorted(files)):
        raw=read(p);member='originals/%06d.bin'%i;mode=stat.S_IMODE(p.stat().st_mode)
        info=tarfile.TarInfo(member);info.size=len(raw);info.mode=mode;info.mtime=0;info.uid=info.gid=0
        archive.addfile(info,io.BytesIO(raw));records[str(p)]=dict(original_path=str(p),member=member,identity=pin(raw),mode=mode)
tar=buffer.getvalue();compressed=lzma.compress(tar,preset=6);encoded=base64.b64encode(compressed);parts=[]
for i,start in enumerate(range(0,len(encoded),524288)):
    raw=encoded[start:start+524288];name='complete-local-originals.tar.xz.base64-part%03d'%i
    (P/name).write_bytes(raw);parts.append(dict(name=name,identity=pin(raw)))
index=dict(schema='heptatorch.typed-retain2732.local-source-cold-archive.v1',files=records,
    file_count=len(records),original_bytes=sum(x['identity']['bytes'] for x in records.values()),
    archive=pin(compressed),tar=pin(tar),parts=parts,candidate_root=str(C),source=top['source'],
    native=pin(read(C/'paired-v1/native-first/heptatorch')),parent_source=dict(bytes=8951677,sha256='2d4c1bc3e5625eceef39f07e37349c5d2cb8ecc1934be05de29ba33e0e32377a'),
    author_edits=str(HERE/'typed_retain2732/author-edits.json'),basis2724_root=str(HERE/'basis2724'),
    observer_v1=str(HERE/'typed_retain2732/native48-run-template.py'),observer_v2=str(HERE/'typed_retain2732/native48-v2-run-template.py'),
    mask_spec=str(HERE/'typed_retain2732/reader-mask-v2-inverse.json'),
    new_cloud_native_compiler_linker_processes=108,new_cloud_coordinators=4,
    tensor_runtime_qualified=False,torch_executed_in_new_cloud=False,
    original_desktop48=dict(job='1a281b83e88-10ced-2357b',reported_exit_code=1,reported_stdout_bytes=33753,
        first_failure_retrieval_pending=True,complete_original_capture_included=False),
    corrected_observer48_executed=False,parent_numeric_qualifications_transferred=False,
    old_desktop_jobs_restarted=False,full_pytorch_rewrite_complete=False)
(P/'archive-index.json').write_text(json.dumps(index,sort_keys=True,indent=2)+'\n')
shutil.copyfile(HERE/'restore-local2732.py',P/'restore.py');shutil.copyfile(Path(__file__),P/'prepare.py')
for p,v in records.items():assert pin(read(Path(p)))==v['identity'] and stat.S_IMODE(Path(p).stat().st_mode)==v['mode']
print(json.dumps(dict(files=len(records),bytes=index['original_bytes'],xz=index['archive'],parts=len(parts),package=str(P)),sort_keys=True),flush=True)
