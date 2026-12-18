"""Select verified archived source bytes and retained bootstrap; never execute them."""
import ast,hashlib,importlib.util,io,json,lzma,os,stat,tarfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'package-v3/tools/current_runtime/portable_training3478_source_v1'
STAGE=ROOT/'selected-source-capsule-v3'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def git(raw):return hashlib.sha1(('blob %d\0'%len(raw)).encode()+raw).hexdigest()
def need(x,s):
 if not x:raise AssertionError(s)
def stable(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and path.resolve(strict=True)==path,'canonical regular input');raw=path.read_bytes();b=path.lstat();fields=('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns');need(all(getattr(a,k)==getattr(b,k)for k in fields)and len(raw)==a.st_size,'stable input');return raw,stat.S_IMODE(a.st_mode)
def save(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(raw)
 path.chmod(mode);need(stable(path)==(raw,mode),'new file full readback')
OUT.mkdir(parents=True,exist_ok=False);STAGE.mkdir(exist_ok=False)
catalog=[];archive_origins={}
for label in ['3470','3476','3478']:
 base=ROOT/('source-archive'+label);report=json.loads((base/'report.json').read_text());archive_origins[label]={k:report[k]for k in('archive','uncompressed_tar','original_manifest')}
 for name,row in report['files'].items():catalog.append((base/'files'/name,dict(kind='complete_fixed_archive_member',archive=label,member=name,historical_record=row)))
base=ROOT/'actual2960-readback-v2';report=json.loads((base/'report.json').read_text());archive_origins['actual2960']={k:report[k]for k in('archive','uncompressed_tar','original_manifest')}
for name,row in report['files'].items():catalog.append((base/'files'/name,dict(kind='complete_fixed_archive_member',archive='actual2960',member=name,historical_record=row)))
selected={}
def add(relative,path,origin=None,expected=None):
 raw,mode=stable(path)
 if expected is not None:need(pin(raw)==expected,relative+' exact full pin')
 need(relative not in selected,relative+' exactly once')
 save(STAGE/relative,raw,mode)
 selected[relative]={**pin(raw),'mode':mode,'git_blob':git(raw),'origin':origin or dict(kind='fixed_git_source',git_blob=git(raw))}
 return raw
def add_bytes(relative,raw,mode,origin):
 need(relative not in selected,'unique generated file');save(STAGE/relative,raw,mode);selected[relative]={**pin(raw),'mode':mode,'git_blob':git(raw),'origin':origin};return raw
def archived(relative,size,sha):
 expected=dict(bytes=size,sha256=sha)
 matches=[]
 for path,origin in catalog:
  row=origin['historical_record']
  if row['bytes']==size and row['sha256']==sha:matches.append((path,origin))
 need(matches,'available whole source '+relative)
 path,origin=sorted(matches,key=lambda x:str(x[0]))[0]
 return add(relative,path,origin,expected)
# Every old support/ancestry source is kept intact. Cold ELF/object/receipt files are excluded.
base=ROOT/'actual2960-readback-v2/files/current-root/repository'
for path in sorted(base.rglob('*')):
 if path.is_file():
  name='current-root/repository/'+path.relative_to(base).as_posix();origin=next(o for p,o in catalog if p==path)
  add('repository/'+path.relative_to(base).as_posix(),path,origin)
newbase=ROOT/'source-capsule2962/repository'
for path in sorted(newbase.rglob('*')):
 if path.is_file():add('repository/'+path.relative_to(newbase).as_posix(),path,dict(kind='fixed_executed_source_capsule_member',executed_producer=pin((ROOT/'additional/executed-source-control2962.py').read_bytes()),member=path.relative_to(newbase).as_posix()))
add('repository/tests/typed_leaf_overlap2962_v1/binding.py',ROOT/'additional/binder2962.py')
module='repository/tools/current_runtime/typed_overlap_training3476_v1/'
for name,source in [('build.py','builder.py'),('compose.py','compose.py'),('basis-join3470.py','basis-join.py'),('support-admission.py','support-admission.py')]:add(module+name,ROOT/source)
for name in ['owners-inverse.json','partition-inverse.json','scalartype-valid-size.hepta']:add(module+'support-evidence/'+name,ROOT/'additional'/name)
for name,source in [('basis-full-parser.py','basis-full-parser.py'),('basis-source-checker.py','basis-source-checker.py'),('basis-parent-build.py','build.py')]:
 add(module+name,newbase/'tools/current_runtime/typed_leaf_overlap2962_v1'/source,dict(kind='fixed_source_capsule_copy',source='repository/tools/current_runtime/typed_leaf_overlap2962_v1/'+source))
for name in ['compiler','linker_image16']:
 path=ROOT/'actual2960-readback-v2/files/current-root/fixed-inputs'/name
 add('toolchain/'+name,path,next(o for p,o in catalog if p==path))
add('history/original3478-plan.json',ROOT/'plan.json')
add('producers/compose3476.py',ROOT/'source-archive3478/files/execution/provenance/basis-compose3476.py',next(o for p,o in catalog if p==ROOT/'source-archive3478/files/execution/provenance/basis-compose3476.py'))
def constants(path):
 tree=ast.parse(path.read_bytes());result={}
 for n in tree.body:
  if isinstance(n,ast.Assign):
   try:v=ast.literal_eval(n.value)
   except (ValueError,TypeError):continue
   for t in n.targets:
    if isinstance(t,ast.Name):result[t.id]=v
 return result
bp=constants(ROOT/'basis-join.py');pins=bp['PINS'];print('basis PINS',pins,flush=True)
source_ids={}
for name,value in pins.items():
 if name in ('checker','parser'):continue
 need(isinstance(value,tuple)and len(value)==3,'expected source pin tuple')
 rel='sources/'+name+'.hepta';archived(rel,value[0],value[1]);source_ids[name]=rel
more={'source3470':(11491228,'b3604c4569ac1f2212745d71ccf510d1c459c6a0ae79ef72ffc725615afda6dc'),'common2876':(9389554,'66b5d07bdb2cb62f62792309db95ba9d0e7d2a0cef1437fa8347beb4b1c85c95'),'training3392':(11107213,'e95664e298554e1daf29d94820b60e07ff629659607311f7cca041dd9f31d22e'),'source3476':(11516068,'96a9b61753b5e4be6d129b6ae869d6695efb210eb3d8971c935ed5b15e372025'),'source2960':(9798409,'2215f496575c2779cba9fd7831c769d68aa5daf392435ddf2d85fb217b6036f6'),'source2962':(9805106,'6cf67cb616a79cfd4d9909ec81f1f623a451654a676c117e9b0da93364fcdb24'),'source3478':(11522765,'a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1')}
for name,(size,sha)in more.items():rel='sources/'+name+'.hepta';archived(rel,size,sha);source_ids[name]=rel
# Reconstruct the dense support from whole exact inverse witnesses; final hashes remain original locks.
support=constants(ROOT/'support-admission.py');old=support['OLD'];dense=support['DENSE']
for relative in old:
 raw,mode=stable(STAGE/'repository'/relative);need(pin(raw)==old[relative],'whole original support')
 if relative.endswith('/owners.hepta')or relative.endswith('/partition_portable.py'):
  filename='owners-inverse.json'if relative.endswith('/owners.hepta')else 'partition-inverse.json';proof=json.loads((ROOT/'additional'/filename).read_text());need(pin(raw)==proof['original'],'support inverse original')
  result=raw
  for e in proof['edits']:
   before,after=e['before'].encode(),e['after'].encode();offset=e['offset'];need(result[offset:offset+len(before)]==before,'forward exact offset');result=result[:offset]+after+result[offset+len(before):]
  need(pin(result)==proof['generated'],'full generated support')
 elif relative.endswith('/build_portable.py')or 'linker_input32_v1/'in relative:
  a=old['tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta']['sha256'].encode();b=dense['tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta']['sha256'].encode();need(raw.count(a)==1,'only owner pin');result=raw.replace(a,b,1)
 elif 'linker_image16_v1/portable.py' in relative:
  a=old['tools/current_runtime/linker_input32_v1/portable.py']['sha256'].encode();b=dense['tools/current_runtime/linker_input32_v1/portable.py']['sha256'].encode();need(raw.count(a)==1,'only input32 pin');result=raw.replace(a,b,1)
 else:result=raw
 need(pin(result)==dense[relative],'every complete dense support source')
 add_bytes('dense-support/'+relative,result,mode,dict(kind='complete_source_inverse_reconstruction',original='repository/'+relative,original_pin=old[relative],derived_pin=dense[relative],proof_module=module+'support-admission.py'))
plan=json.loads((ROOT/'plan.json').read_text());direct={}
for historical,row in plan['complete_fixed_inputs'].items():
 if '/composed/builder/'in historical:relative='dense-support/'+historical.split('/composed/builder/',1)[1]
 elif '/repository/'in historical:relative='repository/'+historical.split('/repository/',1)[1]
 elif '/fixed-inputs/'in historical:relative='toolchain/'+historical.split('/fixed-inputs/',1)[1]
 else:
  matches=[rel for rel in source_ids.values()if {k:selected[rel][k]for k in('bytes','sha256')}==row];need(len(matches)==1,'unique original source role');relative=matches[0]
 need(relative in selected and {k:selected[relative][k]for k in('bytes','sha256')}==row,'all33 complete direct source/tool inputs')
 direct[historical]=dict(current_relative=relative,**row,current_mode=selected[relative]['mode'],historical_physical_identity_transferred=False)
need(len(direct)==len(set(x['current_relative']for x in direct.values()))==33,'exact33 physical roles')
manifest={'schema':'heptatorch.portable3478.complete-source-capsule.v1','profile':'SOURCE_ONLY','files':selected,'file_count':len(selected),'bytes':sum(x['bytes']for x in selected.values()),'source_roles':source_ids,'original33_inputs':direct,'archive_origins':archive_origins,'qualification_transferred':False,'compiler_or_native_or_Torch_executed':False}
mr=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode();save(OUT/'capsule-manifest.json',mr)
buffer=io.BytesIO()
with tarfile.open(fileobj=buffer,mode='w',format=tarfile.USTAR_FORMAT)as tar:
 for name in sorted(selected):
  raw,mode=stable(STAGE/name);m=tarfile.TarInfo(name);m.size=len(raw);m.mode=mode;m.uid=m.gid=m.mtime=0;tar.addfile(m,io.BytesIO(raw))
 m=tarfile.TarInfo('capsule-manifest.json');m.size=len(mr);m.mode=0o644;m.mtime=0;tar.addfile(m,io.BytesIO(mr))
full=buffer.getvalue();packed=lzma.compress(full,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6);parts=[]
for index,offset in enumerate(range(0,len(packed),1048576)):
 body=packed[offset:offset+1048576];name='inputs/source-capsule.tar.xz.part-%03d'%index;save(OUT/name,body);parts.append(dict(path=name,offset=offset,index=index,**pin(body),git_blob=git(body)))
lock={'schema':'heptatorch.portable3478.source-input-lock.v1','profile':'SOURCE_ONLY','archive':pin(packed),'uncompressed_tar':pin(full),'manifest':pin(mr),'ordered_parts':parts,'source_roles':source_ids,'original33_inputs':direct,'file_count':len(selected),'raw_bytes':manifest['bytes'],'original_source':plan['expected_source'],'source_composer':module+'compose.py','support_admission':module+'support-admission.py','history_builder':module+'build.py','old_scope_unchanged':True,'qualification_transferred':False}
save(OUT/'inputs.json',(json.dumps(lock,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(dict(files=len(selected),raw_bytes=manifest['bytes'],archive=pin(packed),parts=len(parts),direct_inputs=len(direct)),sort_keys=True),flush=True)
