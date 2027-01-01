#!/usr/bin/env python3
"""Restore exact frozen inputs and derive the one-function Owner fusion source package."""
import argparse,ast,base64,copy,gzip,hashlib,io,json,os,re,resource,runpy,signal,stat,tarfile,time,zipfile,zlib
from pathlib import Path,PurePosixPath
TARGET='native_f32_graph_external_owner_r46_v1'
RT='source82/tools/current_runtime/source/runtime.hepta'
U='source82/tools/current_runtime/source/units/scan3920v1_27.hepta'
MF='source82/tools/current_runtime/source/manifest.json'
ZIP_PIN=dict(bytes=31516110,sha256='b8e41fecb79cf3274bb0292d606cbc9e60c3a5b7d4710a0cd6455f9e4d24a2cd')
LIMITS=dict(blocks=2560,blocks_per_function=256,functions=256,image_bytes=16777216,instructions=8192,link_bytes=33554432,object_bytes=1048576,objects=64,parameters=16,results=3,source_bytes=1048576,stack_bytes=8388608,stack_path_bytes=8384512,stack_reserve_bytes=4096)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def stable(p):
 need(not p.is_symlink()and p.is_file(),'ordinary stable file')
 a=p.stat();b=p.read_bytes();c=p.stat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns,c.st_ctime_ns),'same complete input version');return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(stable(p)==b,'whole create-only output');return pin(b)
def relative(s):
 p=PurePosixPath(s);need(str(p)==s and not p.is_absolute()and '\\'not in s and '..'not in p.parts and '.'not in p.parts,'safe relative path');return p
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--controls',type=Path,required=True);ap.add_argument('--archive',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19);signal.alarm(90);start=time.monotonic()
 R=a.controls.resolve();O=a.output.resolve();need(not O.exists(),'fresh preparation');O.mkdir(parents=True)
 index=json.loads(stable(R/'CHECKOUT_INPUTS.json'));data={}
 for row in index['files']:
  relative(row['name']);b=stable(R/row['name']);need(pin(b)=={k:row[k]for k in('bytes','sha256')}and git(b)==row['git_blob_sha'],'entire frozen checkout file '+row['name']);data[row['name']]=b
 need(index['original14_limits']==LIMITS,'all fourteen fixed limits')
 for name,b in data.items():
  if name.endswith('.py'):ast.parse(b,filename=name)
 for row in json.loads(data['CONTROLLER_DERIVATIONS.json'])['controllers']:
  source=data[row['original_file']];expected=data[row['candidate_file']];d=row['derivation'];need(pin(source)=={k:d['original'][k]for k in('bytes','sha256')}and pin(expected)==d['candidate'],'whole fixed controller endpoints')
  v=source
  for step in d['steps']:
   aa=step['before_utf8'].encode();bb=step['after_utf8'].encode();at=step['offset'];need(pin(v)==step['before']and v[at:at+len(aa)]==aa,'complete controller edit input');v=v[:at]+bb+v[at+len(aa):];need(pin(v)==step['after'],'complete controller edit output')
  need(v==expected,'entire derived controller')
  for step in reversed(d['steps']):
   aa=step['before_utf8'].encode();bb=step['after_utf8'].encode();at=step['offset'];need(v[at:at+len(bb)]==bb,'controller inverse extent');v=v[:at]+aa+v[at+len(bb):]
  need(v==source,'complete controller inverse')
 original=stable(a.archive);need(pin(original)==ZIP_PIN,'entire official artifact18366340266 original ZIP')
 official=O/'official';official.mkdir();official_rows=[];archive_files={};official_seen=set()
 with zipfile.ZipFile(io.BytesIO(original))as z:
  infos=z.infolist();need(len(infos)==543,'all543 official ZIP members')
  for e in infos:
   relative(e.filename);need(not e.is_dir()and not e.flag_bits&1 and not stat.S_ISLNK(e.external_attr>>16)and e.filename not in official_seen,'unique ordinary unencrypted ZIP member');official_seen.add(e.filename)
   b=z.read(e);need(len(b)==e.file_size,'entire ZIP member and CRC');put(official/e.filename,b);official_rows.append(dict(path=e.filename,**pin(b)))
   if e.filename.startswith('preparation/composition/package/')or e.filename in('native/result/cold/runtime.hepta','native/result/cold/scan3920v1_27.hepta','native/result/cold/scan3920v1_27.o','native/result/cold/build.json','native/result/cold/toolchain/stack-module-compiler'):archive_files[e.filename]=b
 manifest=json.loads(data['inputs/SEMANTIC_TRANSPORT_MANIFEST.json']);chunks=[];offset=0
 for i,p in enumerate(manifest['parts']):
  raw=data['inputs/transport/part-%03d.json'%i];need(pin(raw)=={k:p[k]for k in('bytes','sha256')}and git(raw)==p['git_blob_sha'],'entire semantic transport')
  q=json.loads(raw);b=base64.b64decode(q['data_base64'],validate=True)
  need(base64.b64encode(b).decode()==q['data_base64']and q['index']==i and q['offset']==offset and q['next_offset']==offset+len(b)and pin(b)==dict(bytes=p['decoded_bytes'],sha256=p['decoded_sha256']),'canonical contiguous semantic part');chunks.append(b);offset+=len(b)
 packed=b''.join(chunks);need(pin(packed)==manifest['complete_gzip'],'whole original model gzip')
 d=zlib.decompressobj(31);decoded=d.decompress(packed,manifest['complete_decoded_tar']['bytes']+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(decoded)==manifest['complete_decoded_tar'],'whole single gzip CRC ISIZE EOF and exact decoded cap')
 members={}
 with tarfile.open(fileobj=io.BytesIO(decoded),mode='r:')as t:
  for e in t:
   relative(e.name);need(e.isfile()and not e.sparse and e.name not in members,'unique regular semantic member')
   b=t.extractfile(e).read();need(len(b)==e.size,'whole semantic member');members[e.name]=b
 census=members.pop('COMPLETE_FILE_CENSUS.json');need(pin(census)==manifest['complete_embedded_census'],'whole embedded census')
 rows=json.loads(census)['files'];need(len(rows)==len(members)==4191 and set(members)=={r['path']for r in rows},'complete4191 original members')
 for row in rows:
  b=members[row['path']];need(pin(b)=={k:row[k]for k in('bytes','sha256')}and git(b)==row['git_blob_sha1'],'every full semantic member pin '+row['path'])
 vm=O/'vm';vm.mkdir();old=members['BEFORE.hepta'];middle=members['CANDIDATE.hepta'];new=data['inputs/FUSED.hepta']
 need(middle==data['inputs/BEFORE_FUSION.hepta'],'exact immediate predecessor body')
 relation=json.loads(data['inputs/FUSION_RELATION.json']);need(relation['before']['whole_utf8'].encode()==middle and relation['after']['whole_utf8'].encode()==new,'whole exact fusion source')
 forward=middle
 for e in relation['steps']:
  aa=e['before_utf8'].encode();bb=e['after_utf8'].encode();at=e['offset'];need(pin(forward)=={k:e['before'][k]for k in('bytes','sha256')}and forward[at:at+len(aa)]==aa,'whole source edit input');forward=forward[:at]+bb+forward[at+len(aa):];need(pin(forward)=={k:e['after'][k]for k in('bytes','sha256')},'whole source edit output')
 need(forward==new and len(relation['steps'])==5,'entire five edits');reverse=new
 for e in reversed(relation['steps']):
  aa=e['before_utf8'].encode();bb=e['after_utf8'].encode();at=e['offset'];need(reverse[at:at+len(bb)]==bb,'inverse extent');reverse=reverse[:at]+aa+reverse[at+len(bb):]
 need(reverse==middle,'complete inverse')
 closure=members['CANDIDATE_COMPLETE395_CLOSURE.hepta'];need(closure.count(middle)==1,'one complete395 target');fused=closure.replace(middle,new)
 need(fused.count(new)==1 and fused.replace(new,middle)==closure and pin(fused)==dict(bytes=1862095,sha256='942b14c44a1636f51f29bd8463d563a85908b657d14af9137388f671fc5323dd'),'complete fused395 exact forward inverse')
 for name,b in {
 'ORIGINAL_VM_AND_MODEL.py':data['inputs/ORIGINAL_VM_AND_MODEL.py'],'CHECK_MODEL.py':data['CHECK_MODEL.py'],
 'BEFORE.hepta':old,'INTERMEDIATE.hepta':middle,'CANDIDATE.hepta':new,
 'PARENT_COMPLETE395_CLOSURE.hepta':members['PARENT_COMPLETE395_CLOSURE.hepta'],'INTERMEDIATE_COMPLETE395_CLOSURE.hepta':closure,'CANDIDATE_COMPLETE395_CLOSURE.hepta':fused,
 'REAL_OWNER_CASE_SELECTION.json':members['REAL_OWNER_CASE_SELECTION.json'],'FUSION_PROOF.json':data['inputs/FUSION_PROOF.json']}.items():put(vm/name,b)
 projection_ns=runpy.run_path(str(vm/'CHECK_MODEL.py'),run_name='_fixed_projection_only')
 for name,b in [('PARENT_PROJECTION.hepta',old),('CANDIDATE_PROJECTION.hepta',new)]:put(vm/name,projection_ns['projection'](b.decode()).encode())
 selection=json.loads(members['REAL_OWNER_CASE_SELECTION.json']);need(len(selection)==5,'five unchanged Owner inputs')
 for item in selection:
  for name in(item['row']['raw'],item['row']['census']['path']):put(vm/'original_inputs'/name,members['model-v1/original/'+name])
 builder=data['inputs/BUILD.py'];put(O/'unit-inputs'/'build.py',builder);M=runpy.run_path(str(O/'unit-inputs'/'build.py'),run_name='_unchanged_original_builder');need(M['LIMITS']==LIMITS,'fixed original source budgets')
 parent_runtime=archive_files['native/result/cold/runtime.hepta'];parent_unit=archive_files['native/result/cold/scan3920v1_27.hepta']
 need(pin(parent_runtime)==dict(bytes=15674964,sha256='917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2')and pin(parent_unit)==dict(bytes=702919,sha256='064773d97a2415f0600df6c39980b082f0fa59bae531db2c1a415dd0a7ce1781'),'whole formal original source pair')
 transformed={}
 for key,b in[(RT,parent_runtime),(U,parent_unit)]:
  need(b.count(old)==1,'one original Owner body');v=b.replace(old,new);need(v.count(new)==1 and v.replace(new,old)==b,'complete runtime/unit inverse');transformed[key]=v
 need(transformed[U]==data['inputs/FUSED_UNIT27.hepta'],'exact reviewed full candidate unit')
 prior=json.loads(data['inputs/PRIOR_PROFILE.json']);need(prior['original14_limits']==LIMITS and len(prior['files'])==110,'original full110 profile')
 need(pin(parent_runtime.replace(old,middle))==prior['files'][RT]and pin(parent_unit.replace(old,middle))==prior['files'][U],'bridge complete immediate predecessor source')
 p2=copy.deepcopy(prior);p2['name']='current110-owner-fused-mismatch-ci-v1';p2['source_derivation']=dict(schema='heptatorch.owner-fusion.complete-source-derivation.v1',official_artifact=18366340266,official_zip=ZIP_PIN,prior_profile=pin(data['inputs/PRIOR_PROFILE.json']),fusion_relation=pin(data['inputs/FUSION_RELATION.json']),whole_function_changed=TARGET,whole_inverse_equal=True,native_qualification=None)
 parsed=M['parse_source'](transformed[RT]);need(parsed['functions']==4483 and parsed['blocks']==44388 and parsed['instructions']==210066,'whole expected fused runtime population')
 mf=json.loads(archive_files['preparation/composition/package/'+MF]);mf['name']=p2['name'];mf['runtime']['sha256']=pin(transformed[RT])['sha256']
 for k in('functions','blocks','instructions'):mf['runtime'][k]=parsed[k]
 entries=[e for e in mf['units']if e['name']=='scan3920v1_27'];need(len(entries)==1,'one unit provider');entries[0]['sha256']=pin(transformed[U])['sha256'];transformed[MF]=enc(mf)
 package=O/'package';package.mkdir()
 for path,want in prior['files'].items():
  if path in transformed:b=transformed[path];p2['files'][path]=pin(b)
  else:b=archive_files['preparation/composition/package/'+path];need(pin(b)==want,'every unchanged full110 source/client file '+path)
  put(package/path,b)
 p2['source_counts']={k:parsed[k]for k in('functions','blocks','instructions')};p2['source_counts']['units_planned']=64
 put(package/prior['builder']['path'],builder);profile_raw=enc(p2);put(package/'PROFILE.json',profile_raw)
 runtime,units,summary=M['check_sources'](mf,package/Path(MF).parent,M['read_file']);need(runtime==transformed[RT]and len(units)==64 and summary['complete_core_bodies_matched']==4483,'entire original source/ABI/DAG validator')
 for k in('original14_limits','original_supervised_gate','original_tool_calls'):need(p2[k]==prior[k],'all original limits retained')
 model=json.loads(data['inputs/COMPLETE395_SOURCE_BINDINGS.original.json']);need(len(model['all_complete_functions'])==395,'whole395 source binding population')
 for row in model['all_complete_functions']:
  if row['name']==TARGET:row['candidate']=pin(new)
 model['whole_candidate_closure']=pin(fused);model['fused_predecessor_closure']=pin(closure);modelraw=enc(model);put(O/'MODEL_BINDINGS.json',modelraw)
 compiler=archive_files['native/result/cold/toolchain/stack-module-compiler'];inspector=archive_files['preparation/composition/package/source82/tools/stack_budget/inspect_stack.py']
 for name,b in [('scan3920v1_27.before.hepta',parent_unit),('scan3920v1_27.before.o',archive_files['native/result/cold/scan3920v1_27.o']),('stack-module-compiler',compiler),('inspect_stack.py',inspector),('ORIGINAL_COLD_BUILD.json',archive_files['native/result/cold/build.json'])]:put(O/'unit-inputs'/name,b)
 need(pin(compiler)==dict(bytes=729088,sha256=M['COMPILER'])and pin(inspector)==dict(bytes=4962,sha256=M['INSPECTOR']),'exact original tools')
 report=dict(schema='heptatorch.owner-fusion.preparation.v1',status='PASS_FIXED_OWNER_FUSION_PREPARATION',official_zip=ZIP_PIN,official_artifact_id=18366340266,official_members=official_rows,semantic_gzip=manifest['complete_gzip'],semantic_tar=manifest['complete_decoded_tar'],semantic_census=manifest['complete_embedded_census'],all4191_members_verified=True,original14_limits=LIMITS,fused_unit=pin(transformed[U]),fused_runtime=pin(transformed[RT]),successor_profile=pin(profile_raw),model_bindings=pin(modelraw),source_summary=summary,complete395=pin(fused),all_other_source_files_unchanged=True,Python_VM_executed=False,native_compiler_executed=False,native_application_executed=False,elapsed_seconds=time.monotonic()-start)
 put(O/'PREPARATION_REPORT.json',enc(report));signal.alarm(0);print(json.dumps({k:v for k,v in report.items()if k not in('official_members','source_summary')},sort_keys=True))
if __name__=='__main__':main()
