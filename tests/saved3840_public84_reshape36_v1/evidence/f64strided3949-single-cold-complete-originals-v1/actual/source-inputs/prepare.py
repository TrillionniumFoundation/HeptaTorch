"""Freeze original150/141 sources and complete current C single-cold inputs."""
from pathlib import Path
import ast,gzip,hashlib,importlib.util,io,json,os,stat,tarfile
ROOT=Path(__file__).resolve().parent.parent
BASIS=Path('/run/heptatorch-scan3924-tracked-leaf-portable-v4/functional-independent-recovery-v2/originals/actual-functional-v2/package')
R=Path('/run/heptatorch-lifecycle-recovery-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def whole(p,w=None):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1;b=p.read_bytes();assert ident(s)==ident(p.lstat())
 if w is not None:
  assert pin(b)=={k:w[k]for k in('bytes','sha256')}
  if 'mode'in w:assert stat.S_IMODE(s.st_mode)==w['mode']
  if 'physical'in w:assert ident(s)==w['physical']
 return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(0o644);assert whole(p)==b
def module(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 os.umask(0o022);package=ROOT/'package';package.mkdir(exist_ok=False);oldraw=whole(BASIS/'source-lock.json',dict(bytes=29991,sha256='57e979ed000b37f649566f83a893554f7fd7004646f357fdcec3564d94c9faea'));old=json.loads(oldraw)
 names={r['path']for r in old['files']}|{'source-lock.json'};assert len(names)==150 and {p.relative_to(BASIS).as_posix()for p in BASIS.rglob('*')if p.is_file()}==names
 put(package/'basis150/source-lock.json',oldraw);consumers=0
 for row in old['files']:
  raw=whole(BASIS/row['path'],row);put(package/'basis150'/row['path'],raw)
  if row['path'].split('/')[0]in('legacy-admission','observer84','observer36','comparison84','comparison36'):put(package/row['path'],raw);consumers+=1
 assert consumers==141;before=whole(BASIS/'run.py');text=before.decode();edits=[]
 changes=[(" return pin(raw)\n"," provenance=module(HERE/'source_check.py','f64strided_original141_source').check(HERE);need(provenance['status']=='PASS_ORIGINAL150_BASIS_AND141_UNCHANGED_CONSUMERS','complete original141 provenance')\n return pin(raw)\n"),("binary=Path(binding['actual_root'])/'paired-native/native-first/heptatorch';rows=[]","binary=Path(binding['image_path']);rows=[]")]
 for a,b in changes:assert text.count(a)==1;text=text.replace(a,b,1);edits.append(dict(before=a,after=b,count=1))
 after=text.encode();ast.parse(after);reverse=text
 for e in reversed(edits):assert reverse.count(e['after'])==1;reverse=reverse.replace(e['after'],e['before'],1)
 assert reverse.encode()==before;put(package/'run.py',after);put(package/'derivation.json',enc(dict(before=pin(before),after=pin(after),edits=edits,complete_original_controller_recovered=True,original141_unchanged=True)))
 for dest,source in(('witness.py','witness-template.py'),('source_check.py','source-check-template.py')):put(package/dest,whole(ROOT/'source-inputs'/source))
 old_binding=json.loads(whole(BASIS/'binding.json'));references={}
 for name,row in old_binding['references'].items():
  raw=whole(Path(row['path']),row);target=ROOT/'fixed-reference'/(name+'.tar.gz');put(target,raw);references[name]=dict(path=str(target),**pin(raw))
 source_root=R/'prepared-f64-strided-ad-v2';build_root=R/'native-f64-strided-ad-v2';sr=whole(source_root/'source-report.json',dict(bytes=29234,sha256='4cbb65eb600a9b5b4aa1d5572e150f70519501a032edb077cd288a45bec1ef4c'));br=whole(build_root/'report.json',dict(bytes=78615,sha256='c12299ac1c6ec6480cf5312df2bc4d7acf66fdae86db3d387f8f0e2b95aad160'));qr=whole(build_root/'request.json',dict(bytes=2564,sha256='c04b5fed7851d9f42e0b9e0311b305e1e678698ab301357b3f16678f5cc553c6'));source=json.loads(sr);build=json.loads(br)
 assert build['native']==dict(bytes=13770752,sha256='ab343edc242afa0ae5ba4b040d1a88354c4e6179e028756e10b7e5b308269626')and source['source']==dict(bytes=11856163,sha256='926250861e2ee4ec96d0abd0ec469e83229fd713c7d088dd06599d9ce015f4b8')and source['full_source']==dict(bytes=12997142,sha256='d1caba58814172741d56c96c827c67a840384fe3e3ce3e68a91db5b553c0f55e')
 binding=dict(schema='f64strided3949.original84-36.binding.v1',scope='SINGLE_COLD_FUNCTIONAL_ONLY_PAIRED_AND_PUBLIC_ENTRY_UNQUALIFIED',actual_root=str(R),source_root=str(source_root),build_root=str(build_root),image_path=str(build_root/'heptatorch'),source=source['full_source'],projected=source['source'],image=build['native'],source_report=pin(sr),first_build=pin(br),build_request=pin(qr),references=references,paired_qualification_granted=False,public_entry_qualification_granted=False,old_physical_qualification_transferred=False)
 put(package/'binding.json',enc(binding));files=[dict(path=p.relative_to(package).as_posix(),mode=0o644,**pin(whole(p)))for p in sorted(package.rglob('*'))if p.is_file()];assert len(files)==296;lock=enc(dict(schema='f64strided3949.original84-36.closed-source.v1',files=files));put(package/'source-lock.json',lock)
 gate=module(package/'source_check.py','f64strided3949_complete_frozen_source').check(package);witness=module(package/'witness.py','f64strided3949_current_c_witness').check(binding);put(ROOT/'preflight-source-check.json',enc(gate));put(ROOT/'preflight-current-witness.json',enc(witness))
 records=dict(witness['inputs'])
 for directory in('source-inputs','package','fixed-reference'):
  for p in sorted((ROOT/directory).rglob('*')):
   if not p.is_file():continue
   raw=whole(p);s=p.lstat();item=dict(**pin(raw),mode=stat.S_IMODE(s.st_mode),physical=ident(s));key=str(p.resolve());assert key not in records or records[key]==item;records[key]=item
 manifest=enc(dict(schema='f64strided3949.complete-pre-native-input-custody.v1',scope=binding['scope'],files=[dict(path=p,**row)for p,row in sorted(records.items())],native_executed=False,Torch_executed=False,old_physical_qualification_transferred=False));custody=ROOT/'input-custody';custody.mkdir();put(custody/'manifest.json',manifest);blobs={}
 for path,row in records.items():blobs.setdefault(row['sha256'],path)
 archive=custody/'complete-inputs.tar.gz'
 with archive.open('xb')as target:
  with gzip.GzipFile(fileobj=target,mode='wb',compresslevel=1,mtime=0,filename='')as gz:
   with tarfile.open(fileobj=gz,mode='w|')as tar:
    def member(name,raw):
     t=tarfile.TarInfo(name);t.size=len(raw);t.mode=0o644;t.mtime=0;tar.addfile(t,io.BytesIO(raw))
    member('manifest.json',manifest)
    for digest,path in sorted(blobs.items()):member('blobs/'+digest,whole(Path(path),records[path]))
  target.flush();os.fsync(target.fileno())
 seen=set()
 with gzip.open(archive,'rb')as gz:
  with tarfile.open(fileobj=gz,mode='r|')as tar:
   for t in tar:
    assert t.isfile()and t.name not in seen;seen.add(t.name);raw=tar.extractfile(t).read();assert len(raw)==t.size
    if t.name=='manifest.json':assert raw==manifest;continue
    assert t.name.startswith('blobs/')and t.name[6:]in blobs;path=blobs[t.name[6:]];assert raw==whole(Path(path),records[path])
  while gz.read(1024*1024):pass
 assert seen=={'manifest.json'}|{'blobs/'+d for d in blobs}
 capsule=dict(status='PASS_ALL_CURRENT_INPUT_BYTES_PRESERVED_BEFORE_NATIVE',files=len(records),unique_blobs=len(blobs),logical_bytes=sum(r['bytes']for r in records.values()),manifest=pin(manifest),archive=pin(whole(archive)),all_members_whole_bytes_reread=True,native_executed=False,Torch_executed=False,scope=binding['scope']);put(custody/'report.json',enc(capsule))
 report=dict(status='PASS_C_SINGLE_COLD_WITNESS_AND_FROZEN_SOURCE_ONLY',package_files=297,source_lock=pin(lock),source_gate=gate,current_witness=pin(enc(witness)),input_custody=capsule,scope=binding['scope'],native_executed=False,Torch_executed=False,paired_qualification_granted=False,public_entry_qualification_granted=False);put(ROOT/'preparation.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
