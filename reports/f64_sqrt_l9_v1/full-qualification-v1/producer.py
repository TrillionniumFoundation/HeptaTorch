from pathlib import Path
import hashlib,json,lzma,sys,tarfile,time
new=Path('/data/heptatorch-26f138-f64-sqrt-l9-qualification-v1')
old=Path('/data/heptatorch-26f138-f64-sqrt-public2475-audit-v1')
build=Path('/data/heptatorch-26f138-f64-sqrt-l9-candidate01')
root=Path('/data/heptatorch-26f138-f64-sqrt-l9-complete-reports-v1');root.mkdir(exist_ok=False)
(root/'producer.py').write_text(sys.orig_argv[sys.orig_argv.index('-c')+1])
items={
 'new-native.json':new/'native-v1/report.json',
 'new-pure.json':new/'replay-v1/report.json',
 'new-observed.json':new/'observed.json',
 'new-build-before.json':new/'native-v1/complete-build-before.json',
 'new-build-after.json':new/'native-v1/complete-build-after.json',
 'new-source-preflight.json':new/'source-preflight.json',
 'new-native-process.json':new/'processes/native/process.json',
 'new-pure-process.json':new/'processes/pure/process.json',
 'old-numerical-fail.json':old/'native-v1/report.json',
 'old-pure-preserved-fail.json':old/'replay-v1/report.json',
 'actual-reference.json':old/'actual-reference-v1/reference/report.json',
 'actual-reference-suite.json':old/'actual-reference-v1/report.json',
 'exact-rounding-diagnosis-not-oracle.json':Path('/data/heptatorch-26f138-f64-sqrt-public2475-rounding-diagnosis-v1/report.json'),
 'paired-build.json':build/'paired-v1/report.json',
 'native-first-build.json':build/'paired-v1/native-first/build.json',
 'native-second-build.json':build/'paired-v1/native-second/build.json',
 'partition.json':build/'paired-v1/source/partition.json',
 'source-admission.json':build/'paired-v1/composed/source-admission.json',
 'complete-build-readback.json':new/'complete-build-readback-v1.json',
}
rows=[]
def physical(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
for name,path in items.items():
 before=path.stat();h=hashlib.sha256();size=0;dest=root/(name+'.xz')
 with path.open('rb') as src,lzma.open(dest,'wb',preset=6) as target:
  for data in iter(lambda:src.read(1048576),b''):h.update(data);size+=len(data);target.write(data)
 after=path.stat();assert physical(before)==physical(after) and size==before.st_size
 back=hashlib.sha256();readbytes=0
 with lzma.open(dest,'rb') as stream:
  for data in iter(lambda:stream.read(1048576),b''):back.update(data);readbytes+=len(data)
 assert back.digest()==h.digest() and readbytes==size
 compressed=dest.read_bytes();rows.append(dict(name=name,original_path=str(path),original_bytes=size,original_sha256=h.hexdigest(),original_physical=physical(before),file=dest.name,bytes=len(compressed),sha256=hashlib.sha256(compressed).hexdigest(),complete_XZ_EOF_readback=True))
 print(json.dumps({k:v for k,v in rows[-1].items() if k!='original_physical'}),flush=True)
manifest=dict(schema='heptatorch.f64-sqrt-l9.complete-original-reports.v1',status='PASS_COMPLETE_ALL_REPORT_XZ_READBACK',originals=rows,complete_original_files=len(rows),complete_original_bytes=sum(x['original_bytes'] for x in rows),producer_sha256=hashlib.sha256((root/'producer.py').read_bytes()).hexdigest(),old_FAIL_reclassified=False,raw_runtime_dirs_included=False,full_pytorch_rewrite_complete=False)
(root/'manifest.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
tar=root/'HeptaTorch_F64_Sqrt_L9_Complete_Reports_v1.tar'
with tarfile.open(tar,'w') as archive:
 for path in sorted(root.iterdir()):
  if path!=tar:archive.add(path,arcname=path.name,recursive=False)
readback=[]
with tarfile.open(tar,'r') as archive:
 for member in archive:
  assert member.isfile() and member.name==Path(member.name).name
  stream=archive.extractfile(member);h=hashlib.sha256();n=0
  for data in iter(lambda:stream.read(1048576),b''):h.update(data);n+=len(data)
  assert n==member.size and h.hexdigest()==hashlib.sha256((root/member.name).read_bytes()).hexdigest()
  readback.append(dict(name=member.name,bytes=n,sha256=h.hexdigest()))
assert len(readback)==len(rows)+2
summary=dict(status='PASS_COMPLETE_REPORT_ARCHIVE_AND_MEMBER_READBACK',archive=dict(path=str(tar),bytes=tar.stat().st_size,sha256=hashlib.sha256(tar.read_bytes()).hexdigest()),manifest=dict(bytes=(root/'manifest.json').stat().st_size,sha256=hashlib.sha256((root/'manifest.json').read_bytes()).hexdigest()),original_files=len(rows),original_bytes=manifest['complete_original_bytes'],members=readback)
(root/'archive-readback.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n');print(json.dumps(summary),flush=True)
