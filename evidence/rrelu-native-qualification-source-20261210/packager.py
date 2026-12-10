"""Publish frozen RReLU component and qualifier sources with complete new evidence."""
import base64,hashlib,importlib.util,io,json,lzma,stat,sys,tarfile,traceback
from pathlib import Path
B=Path('/home/qq/heptatorch-work/20261210-96be4b2d');R=B/'HeptaTorch'
O=B/'publication-rrelu-native-qualification-source-v1';E='evidence/rrelu-native-qualification-source-20261210'
SCHEMA='heptatorch.rrelu-native-qualification-source.cas.v1'
def sha(b):return hashlib.sha256(b).hexdigest()
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def data(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,pin=None):
 p=Path(p);a=p.lstat();assert p.resolve()==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1
 b=p.read_bytes();s=p.lstat();key=lambda t:(t.st_dev,t.st_ino,t.st_size,t.st_mode,t.st_mtime_ns,t.st_ctime_ns)
 assert key(a)==key(s)and(pin is None or sha(b)==pin);return b,stat.S_IMODE(a.st_mode)
def save(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(mode)
def dump(p,v):save(p,data(v))
def files(root):
 result=[]
 for p in sorted(root.rglob('*')):
  assert not p.is_symlink()
  if p.is_dir()or p.name.startswith('.hepta-lock-'):continue
  read(p);result.append(p)
 return result
def main():
 assert sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
 assert Path.cwd()==R and'torch'not in sys.modules;O.mkdir(exist_ok=False)
 try:
  component=R/'tools/current_runtime/rrelu_f32';qual=R/'tools/current_runtime/rrelu_f32_qualification_v1'
  c=json.loads(read(component/'source-contract.json','f10120d21dee995fe4d4d0c180dce72b53260c238a814fa043632b4277ffebb6')[0])
  q=json.loads(read(qual/'input-contract.json','375be4f3484b3d2f790b4ef1ec529e3d50c253ac2e8601ff42f08f2511712abb')[0])
  source_paths=[]
  for name,pin in dict(c['local_inputs'],**c['kernel_files'],**{'source-contract.json':'f10120d21dee995fe4d4d0c180dce72b53260c238a814fa043632b4277ffebb6'}).items():
   path=component/name;read(path,pin);source_paths.append(path)
  for name,pin in dict(q['local_inputs'],**{'input-contract.json':'375be4f3484b3d2f790b4ef1ec529e3d50c253ac2e8601ff42f08f2511712abb'}).items():
   path=qual/name;read(path,pin);source_paths.append(path)
  assert len(source_paths)==57 and len(set(source_paths))==57
  control=json.loads(read(B/'rrelu-qualification-source-v1/source-controls.json','056dd7e8e3b730d1ce55bf231b96093dfb92acf47071349df82974c94622f988')[0])
  assert control['actual_negative_controls']==5452 and control['lifecycle_resource_source_controls']['refusal_count']==14
  assert control['native_executed']is control['Torch_executed']is False
  read(B/'rrelu-component-preflight-v2/report.json','e618fea87e40c7f06da82122e1cdc5348a8c3394ded6872c0bd6fde6d82651b1')
  read(B/'continuation-inputs/rrelu-frozen41-actual-source-receipts-v1.json','5b773c95bc1676b3b40d7ea94c226fc4f5a7733141c76a99b51525c8326056da')
  read(B/'rrelu-native-draft-v1/complete-reference-execution-v1/report.json','579c2704d59f2a61e5889b4b9789a68041d39bb6105812b86202681d2d26f489')
  paths=set(source_paths);root_censuses={}
  for name in ('rrelu-component-preflight-v1','rrelu-component-preflight-v2','rrelu-qualification-source-v1',
   'rrelu-native-draft-v1/complete-reference-execution-v1','rrelu-native-draft-v1/generator-adapter-probe-v1',
   'rrelu-native-draft-v1/generator-adapter-probe-v2','rrelu-tensor-phase-independent-review-v1'):
   root=B/name;assert root.is_dir();original_paths=files(root);paths.update(original_paths);root_censuses[root]=set(original_paths)
  for name in ('rrelu-native-draft-v1/complete-reference-authoritative-terminal-v1.json',
   'rrelu-native-draft-v1/generator-adapter-actual-terminals-v1.json',
   'continuation-inputs/rrelu-frozen41-actual-source-receipts-v1.json',
   'continuation-inputs/install-rrelu-qualification-v1.py','continuation-inputs/rrelu-qualification-upload-v1.json.xz'):
   path=B/name;read(path);paths.add(path)
  original_restore=read(B/'restore-rrelu-math-reference-v1.py','63db761a4f8d782823f4fedd8eedeb50a89330cc512e605c5d4a4f826946a6be')[0]
  before=b'heptatorch.rrelu-math-reference.cas.v1';after=SCHEMA.encode();assert original_restore.count(before)==1
  restore=original_restore.replace(before,after);assert restore.replace(after,before)==original_restore
  restorer=O/'restore.py';save(restorer,restore)
  dump(O/'restore-derivation.json',dict(original_sha256=sha(original_restore),derived_sha256=sha(restore),
   before=before.decode(),after=after.decode(),whole_original_inverse_exact=True,original_base64=base64.b64encode(original_restore).decode()))
  paths.add(Path(__file__).resolve());rows=[];objects={};original={}
  for p in sorted(paths):
   assert p.is_relative_to(B);raw,mode=read(p);name=str(p.relative_to(B));digest=sha(raw)
   assert name not in original and(digest not in objects or objects[digest]==raw)
   original[name]=(p,raw,mode);objects[digest]=raw;rows.append(dict(path=name,bytes=len(raw),mode=mode,sha256=digest))
  rows.sort(key=lambda r:r['path'])
  members=dict(schema=SCHEMA,files=rows,file_count=len(rows),original_bytes=sum(r['bytes']for r in rows),
   unique_objects=len(objects),unique_bytes=sum(map(len,objects.values())),source_and_reference_only=True,
   native_RReLU_executed=False,native_qualification_transferred=False)
  manifest_path=O/'complete-members.json';dump(manifest_path,members);manifest_raw=read(manifest_path)[0]
  archive=O/'complete-source-and-reference.tar.xz'
  with lzma.open(archive,'xb',preset=6,check=lzma.CHECK_CRC64)as stream:
   with tarfile.open(fileobj=stream,mode='w',format=tarfile.USTAR_FORMAT)as tar:
    for name,raw in [('manifest.json',manifest_raw)]+[('objects/'+h,objects[h])for h in sorted(objects)]:
     item=tarfile.TarInfo(name);item.size=len(raw);item.mode=0o400;item.uid=item.gid=item.mtime=0;item.uname=item.gname='';tar.addfile(item,io.BytesIO(raw))
  packed=read(archive)[0]
  spec=importlib.util.spec_from_file_location('complete_rrelu_source_restorer',restorer);m=importlib.util.module_from_spec(spec)
  exec(compile(restore,str(restorer),'exec',dont_inherit=True,optimize=0),m.__dict__)
  roundtrip=m.restore(archive,manifest_path,sha(packed),sha(manifest_raw),O/'complete-roundtrip')
  for name,(path,raw,mode)in original.items():
   assert read(path,sha(raw))==(raw,mode)and read(O/'complete-roundtrip'/name,sha(raw))==(raw,mode)
  dump(O/'roundtrip-report.json',roundtrip);entries=[];published=[]
  def publish(name,raw,binary=False):
   assert name not in {r['path']for r in published};target=O/'files'/name;save(target,raw)
   row=dict(path=name,type='blob',mode='100644');row['sha'if binary else'content']=gitsha(raw)if binary else raw.decode('utf-8')
   entries.append(row);published.append(dict(path=name,source_path=str(target),bytes=len(raw),sha256=sha(raw),git_blob_sha1=gitsha(raw),mode='100644',physical_mode=0o644,binary=binary))
  for path in sorted(source_paths):publish(str(path.relative_to(R)),read(path)[0])
  direct=[('component-source-only-report.json',B/'rrelu-component-preflight-v2/report.json'),
   ('component-source-terminal.json',B/'rrelu-component-preflight-v2/authoritative-terminal.json'),
   ('preserved-abi-failure.json',B/'rrelu-component-preflight-v1/failure.json'),
   ('preserved-abi-failure-terminal.json',B/'rrelu-component-preflight-v1/authoritative-terminal.json'),
   ('qualification-source-only-report.json',B/'rrelu-qualification-source-v1/report.json'),
   ('qualification-source-actual-tool-receipts.json',B/'continuation-inputs/rrelu-frozen41-actual-source-receipts-v1.json'),
   ('complete-reference-report.json',B/'rrelu-native-draft-v1/complete-reference-execution-v1/report.json'),
   ('tensor-phase-independent-review.json',B/'rrelu-tensor-phase-independent-review-v1/report.json'),
   ('complete-members.json',manifest_path),('restore.py',restorer),('restore-derivation.json',O/'restore-derivation.json'),
   ('roundtrip-report.json',O/'roundtrip-report.json'),('packager.py',Path(__file__).resolve())]
  for name,path in direct:publish(E+'/'+name,read(path)[0])
  parts=[]
  for i,start in enumerate(range(0,len(packed),9000000)):
   raw=packed[start:start+9000000];name=E+'/complete-source-and-reference.tar.xz.part-'+str(i).zfill(4)
   publish(name,raw,True);parts.append(dict(index=i,path=name,offset=start,bytes=len(raw),sha256=sha(raw),git_blob_sha1=gitsha(raw)))
  index=dict(schema='heptatorch.rrelu-native-source.parts.v1',archive_bytes=len(packed),archive_sha256=sha(packed),member_manifest_sha256=sha(manifest_raw),parts=parts)
  dump(O/'archive-index.json',index);publish(E+'/archive-index.json',data(index))
  scope=dict(status='PASS_FROZEN_COMPONENT_AND_QUALIFICATION_SOURCE_AND_REFERENCE_ONLY',
   component_functions=1102,added_functions=19,component_source_sha256=c['source_sha256'],
   component_project_sha256=c['local_inputs']['project.py'],frozen_component_files=16,frozen_qualification_files=41,
   input_contract_sha256=sha(read(qual/'input-contract.json')[0]),root_source_refusals=5452,
   lifecycle_resource_source_refusals=14,original_reference_cases=1826,main_cases=1754,rejection_cases=100,
   lifecycle_cases=116,resource_cases=4,complete_rng_state_bytes=5056,
   preserved_first_component_ABI_failure=True,full_reference_execution_preserved=True,
   Generator_adapter_only_native_probes_preserved=True,native_RReLU_executed=False,
   final_combined_source_binding_required=True,two_cold_and_complete_native_and_pure_replay_required=True,
   native_qualification_transferred=False,full_pytorch_rewrite_complete=False)
  publish(E+'/scope.json',data(scope))
  readme=('''# RReLU component and frozen native qualification sources\n\n'''
   '''This publication contains 16 complete component files and 41 frozen qualification inputs. The 1,102-function component extends the original 1,083-function candidate with 19 functions. Its first support-ABI admission failure remains intact; the corrected source passed all physical compiler-unit preflights and source-only controls. No RReLU native execution is claimed.\n\n'''
   '''The frozen qualification contains 1,754 main cases with first and repeated backward, 100 refusals, 116 lifecycle cases and four real resource scenarios. All 1,826 original observations remain mandatory. The expanded reference execution and the separate Generator-only probes are preserved in full. The source gate rejected 5,452 corruptions; the additional 14 lifecycle/resource source controls are reported separately. A final combined candidate still needs complete source binding, two cold builds, every actual native gate and complete pure replay.\n\n'''
   f'The lossless archive preserves {len(rows):,} original files and {members["original_bytes"]:,} bytes, with {len(objects):,} content objects. All original bytes, modes and names were restored and compared. The full original mathematical reference package remains in the preceding RReLU math-and-RNG publication.\n\n'
   '''Use archive-index.json to concatenate the parts in order. Pass the complete archive and complete-members.json, with their independently checked SHA256 values, to restore.py and choose a fresh destination. The archive contains exact prior failures and source inputs; no partial execution is reclassified as success.\n\n'''
   '''Internal function counts do not change the target of 2,590 native declarations, 688 derivative declarations or 17 complete system contracts. Full declaration and whole-system closure remain zero.\n''')
  publish(E+'/README.md',readme.encode())
  publish('tools/current_runtime/rrelu_f32/README.md',('''# Native CPU F32 RReLU source\n\nThe component implements forward, backward, saved-noise state, Generator updates and physical layout dispatch using HIA. Command 3 / selector 65560 carries the public input handle, raw F64 lower and upper bounds, training word, public Generator handle and a reserved zero word. The graph code is 81.\n\nThe complete component contains 1,102 HIA functions on the unchanged 1,083-function basis. Source admission and 23 physical compiler-unit preflights passed. These are source and compilation results; full two-cold native qualification remains required.\n\nThe frozen qualifier is in ../rrelu_f32_qualification_v1/. Complete source, reference, prior ABI failure and Generator-only evidence are in ../../../evidence/rrelu-native-qualification-source-20261210/. No full PyTorch API closure or native RReLU PASS is claimed.\n''').encode())
  for name,(path,raw,mode)in original.items():assert read(path,sha(raw))==(raw,mode)
  for root,initial in root_censuses.items():assert set(files(root))==initial,'complete original directory census unchanged'
  published.sort(key=lambda r:r['path']);entries.sort(key=lambda r:r['path'])
  manifest=dict(schema='heptatorch.rrelu-native-qualification-source.publication.v1',files=published,
   file_count=len(published),bytes=sum(r['bytes']for r in published),frozen_source_files=57,
   original_member_manifest_sha256=sha(manifest_raw),archive_index_sha256=sha(data(index)),scope=scope)
  dump(O/'manifest.json',manifest);dump(O/'tree-entries.json',entries)
  report=dict(status='PASS_COMPLETE_SOURCE_REFERENCE_PUBLICATION_AND_ALL_ORIGINAL_MEMBER_ROUNDTRIP',
   published_files=len(published),binary_files=len(parts),frozen_source_files=57,
   original_files=len(rows),original_bytes=members['original_bytes'],unique_objects=len(objects),
   archive_bytes=len(packed),archive_sha256=sha(packed),manifest_sha256=sha(data(manifest)),
   native_RReLU_executed=False,all_inputs_unchanged=True)
  dump(O/'report.json',report);print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  dump(O/'failure.json',dict(status='FAIL',traceback=traceback.format_exc(),native_RReLU_executed=False));raise
if __name__=='__main__':main()
