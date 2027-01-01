#!/usr/bin/env python3
"""New d42 bindings for the unchanged completed original whole-machine reader."""
import ast,hashlib,json,os,re,stat,time,types
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
OLD=B/'source/adam-lowp-rankn-fb49ad9f-native65-machine64-v1/machine-v1/controls'
R=Path(__file__).resolve().parent
OUT=R/'controls'
P=B/'owner/adam-lowprecision-rankn-v1/metadata-transpose-first-refusal-v1/actual-source-v4/result/package'
N=B/'source/adam-lowp-rankn-d42bfcd2-native65-machine64-v1/natived42bfcd2-lowp-adam-rankn-local-v1'
FIELDS=('st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
WATCH={}
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def compact(x):return json.dumps(x,separators=(',',':'))
def identity(b):return {k:v for k,v in pin(b).items() if k!='git_blob_sha'}
def read(p,w=None):
 assert not any(q.is_symlink() for q in (p,*p.parents));a=p.lstat();assert stat.S_ISREG(a.st_mode)
 before=[getattr(a,k) for k in FIELDS];b=p.read_bytes();assert before==[getattr(p.lstat(),k) for k in FIELDS] and len(b)==a.st_size
 if w is not None:assert (len(b),hashlib.sha256(b).hexdigest())==w,(str(p),pin(b),w)
 WATCH[str(p)]={'physical_fields':before,**pin(b)};return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return {'path':str(p),**pin(b)}
def literal(s,k):
 n=[n for n in ast.parse(s).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==k for t in n.targets)];assert len(n)==1;return ast.literal_eval(n[0].value)
def main():
 start=time.monotonic();cpu=time.process_time();assert not OUT.exists();OUT.mkdir(parents=True)
 before=read(OLD/'RUN_MACHINE64_LOCAL.py',(15968,'0eeee586a4e2f5ff111a135fb3b3ad48a680fabb89561bc09c155bd4a2501044')).decode()
 original_pins={'ORIGINAL_MACHINE64_CONTROLLER.py':(43046,'c559f8da34ef26931332214150215a076fcacd46f96250ca595c0582ef3fd345'),'ORIGINAL_SUPERVISED65.py':(21943,'127968b9fe07b1fd3f9eca56881e6bb6018a789caa6df8d11bd1774fda656ee8'),'CHECK_COMPLETE_ORIGINAL_HEADER.py':(24974,'039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c')}
 outputs=[]
 for name,w in original_pins.items():outputs.append(put(OUT/name,read(OLD/name,w)))
 pr=read(P/'PROFILE.json',(36380,'b415729c28f54fa75e26812672b8bb45d9ebd56d94d22e40dc860915b47ffc34'));profile=json.loads(pr)
 rr=read(N/'REPORT.json',(235386,'ade3ff2d694115579209882c476426adb79e97193793b2c61a075b8a23b829da'));report=json.loads(rr)
 br=read(N/'cold/build.json',(112143,'b4f39976805fb27e63f72af7656da439154d5eb9baac0d2bdef86a04953aff3c'));build=json.loads(br)
 image=read(N/'cold/heptatorch',(16662528,'8c1c32e6c3cd3a398d3b55a96ef0212a8b37c1c0892548e30b7fb230c84db134'))
 assert report['status']=='PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY' and report['exit_code']==0 and report['stdout_EOF'] is True and report['stderr_EOF'] is True and report['whole_inputs_after_equal'] is True and report['cleanup_actions']==[]
 assert build['status']=='PASS_NATIVE_BUILD_ONLY' and build['complete_core_bodies_matched']==4633 and len(build['processes'])==65 and len(build['units'])==64
 assert profile['source_counts']=={'functions':4633,'blocks':45024,'instructions':213059,'units_planned':64} and profile['source_origin_index'] is None
 builder_path=P/'source82/tools/current_runtime/build.py';builder_raw=read(builder_path,(18797,'96cf1d4b7e9f047da196179208a8f20fac4525f45e2689c6cfd335193e001051'))
 M=types.ModuleType('original_d42_source_population_reader');M.__file__=str(builder_path);exec(compile(builder_raw,str(builder_path),'exec',dont_inherit=True,optimize=0),M.__dict__)
 source_root=P/'source82/tools/current_runtime/source';manifest=json.loads(read(source_root/'manifest.json'));assert len(manifest['units'])==64
 census=[];imports=0
 for unit in manifest['units']:
  raw=read(source_root/unit['path']);assert hashlib.sha256(raw).hexdigest()==unit['sha256'];parsed=M.parse_source(raw,unit=True)
  n=sum(target.decode('ascii') in parsed['imports'] for body in parsed['definitions'].values() for target in M.CALL.findall(body));imports+=n
  census.append({'name':unit['name'],'source':identity(raw),'counts':{k:parsed[k] for k in ('functions','blocks','instructions')},'imported_call_occurrences':n})
 counts={'functions':4633,'blocks':45024,'instructions':213059,'external_calls':imports,'unit_count':64}
 outputs.append(put(OUT/'COMPLETE_IMPORTED_CALL_CENSUS.json',enc({'schema':'heptatorch.d42bfcd2.all64-import-census.v1','status':'PASS','counts':counts,'all64':census,'original_parser':pin(builder_raw)})))
 old_entry=read(OLD/'ENTRY.py',(11421,'84dcaa627c5daa7f3700430dfdba9d2ec5872bb81b2e7e383df6121a422666d2')).decode()
 entry=read(P.parent/'ENTRY.py',(11421,'a9ba5b98b48bbd8ff4a0288a349b63c9afb2fd88e4bec9d647420a5ebfe9fc73')).decode()
 oe=next(x for x in old_entry.splitlines() if x.startswith('EXPECTED_PROFILE = '));ne=next(x for x in entry.splitlines() if x.startswith('EXPECTED_PROFILE = '));assert old_entry.count(oe)==entry.count(ne)==1 and old_entry.replace(oe,ne)==entry and entry.replace(ne,oe)==old_entry
 outputs.append(put(OUT/'ENTRY.py',entry.encode()))
 after=before;edits=[]
 def change(a,b,n=1):
  nonlocal after
  assert after.count(a)==n and b not in after,(a,after.count(a));after=after.replace(a,b);edits.append({'before':a,'after':b,'count':n})
 def assignment(name,value):
  a=re.findall('^'+re.escape(name)+'=.*$',after,re.M);assert len(a)==1;change(a[0],name+'='+value)
 assignment('PACKAGE','Path('+json.dumps(str(P))+')');assignment('BUILD_ROOT','Path('+json.dumps(str(N))+')')
 for name,value in [('EXPECTED_COUNTS',counts),('EXPECTED_ENTRY',identity(entry.encode())),('EXPECTED_PROFILE',identity(pr)),('EXPECTED_REPORT',identity(rr)),('EXPECTED_BUILD',identity(br)),('EXPECTED_IMAGE',identity(image))]:assignment(name,compact(value))
 change('newfb49ad9flowpadamrankn','newd42bfcd2lowpadamrankn',5)
 change('profile["source_counts"]=={"functions":4627,"blocks":44985,"instructions":212917,"units_planned":64}','profile["source_counts"]=={"functions":4633,"blocks":45024,"instructions":213059,"units_planned":64}')
 change('heptatorch.currentfb49ad9f-lowprecision-adam-rankn.new-local-original65-diagnostic.v1','heptatorch.currentd42bfcd2-lowprecision-adam-rankn.new-local-original65-diagnostic.v1')
 change('J["complete_core_bodies_matched"]==4627','J["complete_core_bodies_matched"]==4633')
 trial=after
 for e in reversed(edits):assert trial.count(e['after'])==e['count'];trial=trial.replace(e['after'],e['before'])
 assert trial==before;ast.parse(after)
 assert literal(after,'BLOCK_SPEC')==literal(before,'BLOCK_SPEC') and literal(after,'EXPECTED_LIMITS')==literal(before,'EXPECTED_LIMITS')==profile['original14_limits']
 af={x.name:ast.dump(x,include_attributes=False) for x in ast.parse(after).body if isinstance(x,ast.FunctionDef)};bf={x.name:ast.dump(x,include_attributes=False) for x in ast.parse(before).body if isinstance(x,ast.FunctionDef)};assert af==bf
 outputs.append(put(OUT/'RUN_MACHINE64_LOCAL.py',after.encode()))
 outputs.append(put(OUT/'INPUT_PROFILE.json',pr))
 outputs.append(put(OUT/'COMPLETE_CONTROLLER_RELATION.json',enc({'schema':'heptatorch.d42bfcd2.machine64-complete-runtime-binding-inverse.v1','before_complete_utf8':before,'after_complete_utf8':after,'before':pin(before.encode()),'after':pin(after.encode()),'edits':edits,'whole_forward_inverse':True,'whole_reverse_inverse':True,'entry':{'before_complete_utf8':old_entry,'after_complete_utf8':entry,'before':pin(old_entry.encode()),'after':pin(entry.encode()),'edit':{'before':oe,'after':ne}},'all5_extraction_specs_and_all_helpers_unchanged':True,'original_full_two_constant_builder_compiler_linker_relation_unchanged':True,'original14caps_and600wall4GiB_nice19_unlimitedCPU_unchanged':True,'native_or_machine_or_VM_started':False})))
 for name,w in {'parent-linker.hepta':(307129,'cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c'),'candidate-linker.hepta':(309879,'0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0'),'page_stack_source.py':(7824,'d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c')}.items():read(Path('/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/original-artifact-18382311829/toolchain/build/sources')/name,w)
 for path,row in WATCH.items():
  raw=Path(path).read_bytes();assert pin(raw)=={k:row[k] for k in ('bytes','sha256','git_blob_sha')} and [getattr(Path(path).lstat(),k) for k in FIELDS]==row['physical_fields']
 result={'status':'PASS_EXACT_NEW_BINDINGS_ALL_ORIGINAL_ALGORITHMS','counts':counts,'files':outputs,'inputs':WATCH,'all_fixed_inputs_unchanged':True,'all5_extraction_specs_and_original14caps_unchanged':True,'new_compiler_or_native_or_VM_executed':False,'machine_started':False,'hard_resource_qualification':False,'full_SOURCE_admission':None,'CPU_seconds':time.process_time()-cpu,'wall_seconds':time.monotonic()-start}
 rp=put(R/'BINDING_ADMISSION_REPORT.json',enc(result));print(json.dumps({'status':result['status'],'report':rp,'counts':counts,'CPU_seconds':result['CPU_seconds'],'wall_seconds':result['wall_seconds']},sort_keys=True))
if __name__=='__main__':main()
