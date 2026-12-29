#!/usr/bin/env python3
"""Archive exact source proofs and actual cold receipts; ELF payloads remain local."""
import argparse,hashlib,io,json,pathlib,tarfile
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(value):return (json.dumps(value,indent=2,sort_keys=True)+'\n').encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('work','repository','successor-source','successor-native','output'):p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();w=a.work.resolve(strict=True);r=a.repository.resolve(strict=True);o=a.output.resolve();assert not o.exists();files={};inputs={}
 def include(path,name):
  assert path.is_file() and not path.is_symlink() and name not in files
  raw=path.read_bytes();files[name]=raw;inputs[str(path)]=pin(raw)
 for v in ('source-v1','source-v2','source-v3'):
  for f in sorted((w/v).iterdir()):
   if f.is_file():include(f,v+'/'+f.name)
 for v in ('history-v1','history-v2'):
  for f in sorted((w/v).iterdir()):
   if f.is_file() and f.suffix in ('.py','.json','.xz'):include(f,v+'/'+f.name)
 for v in ('cold-v1','cold-v2'):
  for n in ('REPORT.json','FAILURE.txt','cold-build.stdout','cold-build.stderr'):
   f=w/v/n
   if f.exists():include(f,v+'/'+n)
  include(w/v/'native/build.json',v+'/native/build.json')
  for f in sorted((w/v/'native').glob('*.stderr')):include(f,v+'/native/'+f.name)
  f=w/v/'native/link.stdout'
  if f.exists():include(f,v+'/native/link.stdout')
 for n in ('REPORT.json','scan3920v1_27.stderr'):include(w/'unit27-v2'/n,'unit27-v2/'+n)
 for n in ('V2_REPAIR.json','audit/REPAIR_V2.py','audit/SINGLE_UNIT_V2.py'):include(w/n,n)
 for f in sorted((w/'linker-audit').iterdir()):
  if f.is_file():include(f,'linker-source/'+f.name)
 review=r/'validation/integrated_highcomplex_review_r53_v1'
 for n in ('LINK_REVIEW.cold-v2.json','REPAIR.source-v2.json','CAPACITY_APPLIED.source-v3.json'):
  include(review/n,'independent-review/'+n)
 cross={n:pin((review/n).read_bytes()) for n in ('LINK_OBJECTS.cold-v2.json.gz','link_object_review.py',
       'USE_DEF.source-v1.json.gz','USE_DEF.source-v2.json.gz','USE_DEF.source-v3.json.gz','use_def_review.py')}
 files['INDEPENDENT_REVIEW_REFERENCES.json']=enc({'repository_directory':str(review.relative_to(r)),'files':cross})
 include(a.successor_source/'SOURCE_INDEX.json','successor/SOURCE_INDEX.json')
 include(a.successor_source/'REPORT.json','successor/SOURCE_REPORT.json')
 include(a.successor_native/'build.json','successor/build.json')
 for f in sorted(a.successor_native.glob('*.stderr')):include(f,'successor/'+f.name)
 include(pathlib.Path(__file__).resolve(),'ARCHIVE_CONTROLLER.py')
 parent=json.loads(files['source-v3/SOURCE_INDEX.json']);final=json.loads(files['successor/SOURCE_INDEX.json']);cold=json.loads(files['successor/build.json'])
 assert pin(files['source-v3/SOURCE_INDEX.json'])['sha256']=='69dd033d6695a3bfe7bb672ff3130e7317beab3324f2377cf0b6a308c44677f7'
 assert pin(files['successor/SOURCE_INDEX.json'])['sha256']=='6ca4eb49ca8245fd5a1c7c22095b808cc4e7f361f65095f22b6f5eae890515f5'
 assert parent['limits']==final['limits']==cold['limits'] and len(parent['limits'])==14
 assert cold['status']=='PASS_NATIVE_BUILD_ONLY' and len(cold['processes'])==65 and cold['all_inputs_unchanged'] and not cold['objects_reused']
 assert all(x['exit_code']==0 and x['stdout_EOF'] and x['stderr_EOF'] and x['stderr_bytes']==0 for x in cold['processes'])
 native=pin((a.successor_native/'heptatorch').read_bytes());assert native=={'bytes':cold['native_bytes'],'sha256':cold['native_sha256']}
 assert native['sha256']=='b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6'
 for base,index in ((w/'source-v3/candidate',parent),(a.successor_source/'candidate',final)):
  actual={f.relative_to(base).as_posix():pin(f.read_bytes()) for f in base.rglob('*') if f.is_file()}
  assert actual==index['files'] and len(actual)==110
 changes=sorted(n for n in parent['files'] if parent['files'][n]!=final['files'][n])
 assert changes==sorted('source82/tools/current_runtime/source/'+n for n in
       ('runtime.hepta','manifest.json','units/f64_normalization_low_r46_v1.hepta'))
 omitted={}
 for base in (w/'cold-v1/native',w/'cold-v2/native',a.successor_native):
  for f in base.iterdir():
   if f.is_file() and (f.suffix=='.o' or f.name in ('link.request.bin','heptatorch')):omitted[str(f)]=pin(f.read_bytes())
 lineage={'schema':'heptatorch.highcomplex.source-and-cold-chain.r53.v1',
   'source_v3':pin(files['source-v3/SOURCE_INDEX.json']),'successor_source':pin(files['successor/SOURCE_INDEX.json']),
   'parameter_changes_from_source_v3':changes,'successor_native':native,'original_limits':cold['limits'],
   'successor_cold_65_processes_pass':True,'source_v3_standalone_cold_performed':False,
   'runtime_qualification_inherited':False,'full_SOURCE_admission':False,'full3043_qualified':False,
   'full_pytorch_rewrite_complete':False,'omitted_binary_products_retained_locally':omitted,
   'omission_scope':'Archive includes complete source proofs and process receipts; object payloads, link requests, and executables are identified here and are not embedded.'}
 files['SOURCE_BUILD_LINEAGE.json']=enc(lineage)
 file_index={n:pin(v) for n,v in sorted(files.items())}
 files['MEMBERS.json']=enc({'schema':'heptatorch.highcomplex.receipt-archive-members.v1','files':file_index})
 o.parent.mkdir(parents=True,exist_ok=True)
 with tarfile.open(o,'w:xz',preset=6) as archive:
  for name,raw in sorted(files.items()):
   info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o644;info.mtime=0
   archive.addfile(info,io.BytesIO(raw))
 with tarfile.open(o,'r:xz') as archive:
  members=archive.getmembers();assert len(members)==len(files) and {m.name for m in members}==set(files)
  for member in members:assert member.isfile() and archive.extractfile(member).read()==files[member.name]
 assert all(pin(pathlib.Path(p).read_bytes())==expected for p,expected in inputs.items())
 assert pin((a.successor_native/'heptatorch').read_bytes())==native
 raw=o.read_bytes();index={'schema':'heptatorch.highcomplex.source-cold-archive.r53.v1',
   'status':'PASS_COMPLETE_SELECTED_RECEIPT_READBACK','archive':{'path':o.name,**pin(raw),
   'git_blob_sha':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()},
   'member_count':len(files),'expanded_bytes':sum(map(len,files.values())),
   'members':{n:pin(v) for n,v in sorted(files.items())},'all_selected_bytes_read_back':True,
   'all_selected_inputs_unchanged':True,'source_build_lineage':lineage,'native_executed':False}
 o.with_name('ARCHIVE_INDEX.json').write_bytes(enc(index));print(json.dumps({k:index[k] for k in ('status','archive','member_count','expanded_bytes')},sort_keys=True))
if __name__=='__main__':main()
