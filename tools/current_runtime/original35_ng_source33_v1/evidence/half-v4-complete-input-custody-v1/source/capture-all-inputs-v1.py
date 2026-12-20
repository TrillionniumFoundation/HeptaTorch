from pathlib import Path
import hashlib,io,json,lzma,stat,sys,tarfile,traceback
H=Path('/var/tmp/HeptaTorch-compatibility776-original35-ng-adapters-v1');V=H/'ng-source33-candidate-v4';C=V/'candidate';O=H/'half-v4-input-custody-v1';O.mkdir(exist_ok=False)
(O/'executed.py').write_text(sys.orig_argv[sys.orig_argv.index('-c')+1])
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 s=p.stat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink(),str(p);b=p.read_bytes();t=p.stat();v=lambda z:(z.st_dev,z.st_ino,z.st_size,z.st_mode,z.st_mtime_ns,z.st_ctime_ns,z.st_nlink);assert v(s)==v(t)and len(b)==s.st_size;return b,v(s),stat.S_IMODE(s.st_mode)
report=dict(status='FAIL_HALF_V4_COMPLETE_INPUT_CUSTODY',source_producer_reexecuted=False,native_executed=False,Torch_executed=False,source33_qualified=False,whole35_qualified=False)
try:
 raw,_,_=read(V/'half-only-v1/inputs.json');assert pin(raw)==dict(bytes=1063421,sha256='7e131d0340c8c3d54d81bf0ece01d786214daaf2aab6aa9bc2dd25b1b87918a8');records=json.loads(raw);assert len(records)==3251 and sum(x['bytes']for x in records.values())==583933727
 cp=C/'tools/current_runtime/successor_admission/ng_original35_source_v1/half-canonical800-source-proof/source-closure.json';cb,_,_=read(cp);closure=json.loads(cb);assert len(closure['files'])==1439
 for rel,row in closure['files'].items():
  key=str(cp.parent/rel);assert key in records and all(records[key][k]==row[k]for k in('bytes','sha256'))
 extras=[V/'half-only-v1'/x for x in('inputs.json','proof.json','report.json')]+[V/'source-change.json',V/'preparation-report.json']+[H/'source33-control-v4'/x for x in('prepare.py','basis_f64_preparer.py','canonical800-manifest.json')]
 members=[];unique={};versions={}
 for name in sorted(set(records)|{str(x)for x in extras}):
  b,v,mode=read(Path(name));identity=pin(b)
  if name in records:assert all(identity[k]==records[name][k]for k in('bytes','sha256')),name
  row=dict(path=name,mode=mode,**identity,original_registry_member=name in records,physical_version=list(v));members.append(row);versions[name]=v;unique.setdefault(identity['sha256'],row)
 index=dict(schema='heptatorch.half-v4.complete-source-input-custody.v1',members=members,original_registry_members=3251,original_registry_bytes=583933727,complete_historical_source_closure_members=1439,source_producer_reexecuted=False,native_executed=False,Torch_executed=False,source33_qualified=False,whole35_qualified=False,scope_note='All consumed source-proof inputs preserved, including ancillary historical JSON; no observation or native qualification transferred.');ib=enc(index);(O/'index.json').write_bytes(ib);archive=O/'complete-input-originals.tar.xz'
 with lzma.open(archive,'wb',format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=0)as z:
  with tarfile.open(fileobj=z,mode='w|',format=tarfile.PAX_FORMAT)as t:
   def add(name,b):
    info=tarfile.TarInfo(name);info.size=len(b);info.mode=0o644;info.mtime=0;t.addfile(info,io.BytesIO(b))
   add('index.json',ib)
   for digest,row in sorted(unique.items()):
    b,v,mode=read(Path(row['path']));assert v==versions[row['path']]and pin(b)=={k:row[k]for k in('bytes','sha256')};add('objects/'+digest,b)
 seen=set()
 with tarfile.open(archive,'r|xz')as t:
  for m in t:
   assert m.isfile();b=t.extractfile(m).read()
   if m.name=='index.json':assert b==ib
   else:
    digest=m.name.removeprefix('objects/');assert digest in unique and digest not in seen;assert pin(b)=={k:unique[digest][k]for k in('bytes','sha256')};seen.add(digest)
 assert seen==set(unique)
 for row in members:
  b,v,mode=read(Path(row['path']));assert v==versions[row['path']]and mode==row['mode']and pin(b)=={k:row[k]for k in('bytes','sha256')}
 h=hashlib.sha256();decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
 with archive.open('rb')as f:
  for b in iter(lambda:f.read(65536),b''):
   h.update(b);assert not decoder.eof;decoder.decompress(b);assert not decoder.unused_data
 assert decoder.eof and decoder.check==lzma.CHECK_CRC64
 report.update(status='PASS_HALF_V4_COMPLETE_INPUT_CUSTODY',members=len(members),logical_bytes=sum(x['bytes']for x in members),original_registry_members=3251,historical_closure_members=1439,unique_objects=len(unique),unique_bytes=sum(x['bytes']for x in unique.values()),index=pin(ib),archive=dict(bytes=archive.stat().st_size,sha256=h.hexdigest()),all_original_bytes_modes_and_versions_unchanged=True,all_archive_objects_whole_readback=True,xz_crc64_single_eof=True)
except BaseException:report['error']=traceback.format_exc()
(O/'report.json').write_bytes(enc(report));print(json.dumps(report),flush=True);raise SystemExit(report['status'].startswith('FAIL'))
