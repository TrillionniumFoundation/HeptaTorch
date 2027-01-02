#!/usr/bin/env python3
"""Compose two independent defaultdtype repairs on exact8ef6. Source/client only."""
import argparse,ast,copy,gc,hashlib,json,os,re,resource,signal,stat,sys,time,types,zlib
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def ident(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,b,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:need(f.write(b)==len(b),'whole create-only write '+str(path))
 os.chmod(path,mode);need(path.read_bytes()==b,'whole readback '+str(path))
def fixed(path,n,h):
 p=Path(path);st=p.stat();need(stat.S_ISREG(st.st_mode)and not p.is_symlink(),'ordinary fixed input')
 b=p.read_bytes();need((len(b),hashlib.sha256(b).hexdigest())==(n,h),'whole fixed identity '+str(path))
 need(p.stat()==st,'fixed physical read');return b,st
def physical(st):return[str(getattr(st,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
def exact_edits(before,after,edits,label):
 work=before
 for e in edits:
  need(work.count(e['before'])==1,'one complete forward edit '+label);work=work.replace(e['before'],e['after'],1)
 need(work==after,'whole forward equal '+label)
 for e in reversed(edits):
  need(work.count(e['after'])==1,'one complete inverse '+label);work=work.replace(e['after'],e['before'],1)
 need(work==before,'whole inverse equal '+label)
def signatures(raw):return re.findall(rb'^fn [^\n]+$',raw,re.M)
def fn_bodies(raw):
 text=raw.decode();out={}
 for m in re.finditer(r'^fn ([A-Za-z0-9_]+)\(',text,re.M):
  if text[m.start():text.index('\n',m.start())].endswith('external()'):continue
  end=text.index('\nend\n',m.start())+5;need(m[1]not in out,'unique function')
  out[m[1]]=text[m.start():end]
 return out
parser=argparse.ArgumentParser();parser.add_argument('--package',type=Path,required=True);parser.add_argument('--entry',type=Path,required=True);parser.add_argument('--shared-patch',type=Path,required=True);parser.add_argument('--rms-patch',type=Path,required=True);parser.add_argument('--client',type=Path,required=True);parser.add_argument('--client-manifest',type=Path,required=True);parser.add_argument('--rms-context',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);a=parser.parse_args()
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)));signal.alarm(90)
start=time.monotonic();cpu=time.process_time();need(not a.output.exists(),'new independent candidate output')
eb,est=fixed(a.entry,11421,'5db612314b092ded97cc99554b1c9cf9d31387b4739d4c151c8596f0ffa2b363')
sp,sst=fixed(a.shared_patch,65190,'a702558eca2138e378bd8eb1366b5a0678c21387739ca8adc937a6286546fdd2')
rp,rst=fixed(a.rms_patch,207578,'ef637e601688d1244fb2a9341467d56093b26a68b189053b0806337633766298')
cm,cmst=fixed(a.client_manifest,2064,'5b08ab1192dc45d680f57f8f7253a294c2214943523bc7c01c39b5826fd8595b')
rc,rcst=fixed(a.rms_context,353902,'4c9905a187cded07d1c638ef10350b031d2eb322af7548bf849ee816da3e6543')
S=json.loads(sp);R=json.loads(rp);clientpins=json.loads(cm);oldcontext=json.loads(rc)
E=types.ModuleType('_parent8ef_source');E.__file__=str(a.entry);exec(compile(eb,str(a.entry),'exec'),E.__dict__)
need(E.EXPECTED_PROFILE==dict(bytes=57024,sha256='41860bd80a327a7da9d4b516ffa4bb0a0abfa7c45fa11bf57e0c7e8252d84b29'),'exact parent entry binding')
parent=E.load(a.package);parent_check=E.check(parent);B=parent['builder'];oldprofile=parent['profile']
need(oldprofile['source_counts']==dict(functions=4738,blocks=45902,instructions=218109,units_planned=64),'whole8ef source population')
need(oldprofile['source_origin_index']is None and oldprofile['expected_native_sha256']is None and not oldprofile['runtime_qualified'],'original source-only policy')
expected14={'blocks':2560,'blocks_per_function':256,'functions':256,'image_bytes':16777216,'instructions':8192,'link_bytes':33554432,'object_bytes':1048576,'objects':64,'parameters':16,'results':3,'source_bytes':1048576,'stack_bytes':8388608,'stack_path_bytes':8384512,'stack_reserve_bytes':4096}
need(oldprofile['original14_limits']==B.LIMITS==expected14,'all original14 caps')
data=dict(parent['data']);runtime_path='source82/tools/current_runtime/source/runtime.hepta';unit_path='source82/tools/current_runtime/source/units/scan3920v1_26.hepta';manifest_path=oldprofile['source_manifest'];source_prefix=str(Path(manifest_path).parent.as_posix())+'/'
oldruntime=data[runtime_path];oldunit=data[unit_path];oldmanifest=data[manifest_path];oldprofile_raw=data['PROFILE.json']
need(ident(oldruntime)==dict(bytes=16475454,sha256='8ef6dabda54eb9d48acfa3386b32f98efb6f37e7aa6ed632c11e4b6e9368ee50'),'whole8ef exact runtime')
oldfunctions=fn_bodies(oldruntime);need(len(oldfunctions)==4738,'whole core population')
join=[]
for old in oldcontext['selected_functions']:
 need(oldfunctions[old['name']]==old['body']and pin(old['body'].encode())==old['content'],'all111 original RMS/state providers equal8ef')
 join.append(dict(name=old['name'],content=old['content'],whole_equal=True))
need(len(join)==111,'complete111 body join')
extra_names=['owned_rankn_adam_publish','ranknmmad3128_publish','ranknmmad3128_dtype','private_tensor','rankn_previous_private_tensor','rankn_as_strided_vjp_nonoverlap','rankn_shape_base','rankn_stride_base','rankn_to_copy_offset','typed_descriptor','valid','tget','gradient_binding','version_can_bump','optimizer_audit_reference','private_tensor_retain','private_tensor_release','node_release','public_node','rankn_previous_public_node','ranknmmad3128_grad_clear']
need(all(n in oldfunctions for n in extra_names),'all exact additional typed lifecycle providers')
extra=[dict(name=n,body=oldfunctions[n],content=pin(oldfunctions[n].encode()))for n in extra_names]
changes=[dict(S['shared_validator'],increment='shared-F64-scalar-step'),dict(S['future_Adagrad_companion'],increment='paired-Adagrad-delegation'),*[dict(x,increment='RMSprop-F64-parameter-admission')for x in R['changes']]]
need(len({x['function']for x in changes})==4,'four disjoint complete function changes')
for x in changes:
 name=x['function'];before=x['complete_before'];after=x['complete_after']
 need(oldfunctions[name]==before and pin(before.encode())==x['before']and pin(after.encode())==x['after'],'whole parent/before/after body pins '+name)
 exact_edits(before,after,x['edits'],name)
 need(before.splitlines()[0]==after.splitlines()[0],'unchanged exact full ABI '+name)
runtime=oldruntime;unit=oldunit
for x in changes:
 before=x['complete_before'].encode();after=x['complete_after'].encode()
 need(runtime.count(before)==unit.count(before)==1,'exact aggregate/unit whole body join')
 runtime=runtime.replace(before,after,1);unit=unit.replace(before,after,1)
newfunctions=fn_bodies(runtime)
need(list(newfunctions)==list(oldfunctions),'whole old function order/population retained')
changed_names={x['function']for x in changes}
unchanged=[]
for name,body in oldfunctions.items():
 if name not in changed_names:
  need(newfunctions[name]==body,'all other complete original bodies unchanged')
  unchanged.append(dict(name=name,content=pin(body.encode())))
need(len(unchanged)==4734,'4734 complete unchanged original bodies')
rebuilt_runtime=runtime;rebuilt_unit=unit
for x in reversed(changes):
 before=x['complete_before'].encode();after=x['complete_after'].encode()
 need(rebuilt_runtime.count(after)==rebuilt_unit.count(after)==1,'whole reverse unique')
 rebuilt_runtime=rebuilt_runtime.replace(after,before,1);rebuilt_unit=rebuilt_unit.replace(after,before,1)
need(rebuilt_runtime==oldruntime and rebuilt_unit==oldunit,'whole runtime/unit inverse recovers all original bytes')
need(signatures(runtime)==signatures(oldruntime)and signatures(unit)==signatures(oldunit),'all full old ABI/import declarations/order exact')
need(unit[:unit.index(b'\nfn ')]==oldunit[:oldunit.index(b'\nfn ')],'whole header/export prefix unchanged')
parsed_old=B.parse_source(oldunit,unit=True);parsed_new=B.parse_source(unit,unit=True)
need(parsed_old['imports']==parsed_new['imports']and parsed_old['exports']==parsed_new['exports']and len(parsed_new['signatures'])==256,'original unit26 imports/exports/256 declarations')
newsummary=B.parse_source(runtime);counts={k:newsummary[k]for k in('functions','blocks','instructions')};counts['units_planned']=64
need(counts==dict(functions=4738,blocks=45898,instructions=218087,units_planned=64),'actual four-change full population')
newmanifest=json.loads(oldmanifest);newmanifest['name']='current4738-defaultstep-rmsprop-f64-v1';newmanifest['runtime'].update({k:counts[k]for k in('functions','blocks','instructions')},sha256=pin(runtime)['sha256'])
unitrows=[x for x in newmanifest['units']if x['name']=='scan3920v1_26'];need(len(unitrows)==1 and source_prefix+unitrows[0]['path']==unit_path,'exact unit26 source manifest')
unitrows[0]['sha256']=pin(unit)['sha256'];newmanifest_raw=enc(newmanifest)
data[runtime_path]=runtime;data[unit_path]=unit;data[manifest_path]=newmanifest_raw
relation=dict(schema='heptatorch.defaultdtype16.shared-and-RMS-on8ef.complete-runtime-unit-inverse.v1',parent_runtime=pin(oldruntime),candidate_runtime=pin(runtime),whole_runtime_forward_inverse_equal=True,changes=changes,all4734_other_complete_bodies_unchanged=unchanged,all_original_ABI_and_function_order_unchanged=True,unit26=dict(path=unit_path,before=pin(oldunit),after=pin(unit),complete_before=oldunit.decode(),complete_after=unit.decode(),whole_inverse_equal=True,original256_declarations=True,all_imports_exports_unchanged=True),manifest=dict(path=manifest_path,before=pin(oldmanifest),after=pin(newmanifest_raw),complete_before=oldmanifest.decode(),complete_after=newmanifest_raw.decode()),all63_other_units_unchanged=[dict(path=source_prefix+x['path'],content=pin(data[source_prefix+x['path']]))for x in newmanifest['units']if x['name']!='scan3920v1_26'],RMS111_source_join=join,additional_complete_typed_lifecycle_providers=extra,source_or_client_oracle_modified=False,native_or_HIA_VM_executed=False)
relation_raw=enc(relation)
newprofile=copy.deepcopy(oldprofile);newprofile['name']=newmanifest['name'];newprofile['source_counts']=counts
for path in(runtime_path,unit_path,manifest_path):newprofile['files'][path]=ident(data[path])
newprofile['source_derivation']=dict(schema='heptatorch.defaultdtype16.shared-and-RMS-on8ef.source-derivation.v1',parent_profile=pin(oldprofile_raw),parent_runtime=pin(oldruntime),parent_source_derivation=oldprofile['source_derivation'],shared_patch=pin(sp),independent_RMS_patch=pin(rp),complete_runtime_unit_relation=pin(relation_raw),changed_original_functions=[x['function']for x in changes],added_private_functions=[],changed_units=['scan3920v1_26'],all4734_other_original_bodies_unchanged=True,all63_other_units_unchanged=True,all_prior_ABI_imports_exports_unchanged=True,all_original14_limits_unchanged=True,defaultstep_new_scope='slot0 dtype4 scalar rank0/count1 after complete old public/private/generation/kind/distinct validation; parameter0/4 rank<=64; existing original family parameter gates remain',RMS_new_scope='parameter dtype0/4 rank<=64 through original full private/geometry/leaf/nonoverlap and typed8-byte arithmetic/state/lifecycle routes',all_old_numerical_provider_bodies_unchanged=True,no_current_default_dtype_read_in_bind=True,native_or_application_qualification_inherited=False)
newprofile_raw=enc(newprofile);data['PROFILE.json']=newprofile_raw
oldline=b'EXPECTED_PROFILE = '+json.dumps(E.EXPECTED_PROFILE,separators=(',',':')).encode()
need(eb.count(oldline)==1,'exact original entry one binding line')
newline=b'EXPECTED_PROFILE = '+json.dumps(ident(newprofile_raw),separators=(',',':')).encode()
newentry=eb.replace(oldline,newline,1);need(newentry.replace(newline,oldline,1)==eb,'complete entry one-binding inverse')
a.output.mkdir(parents=True,exist_ok=False);package=a.output/'package';package.mkdir()
file_rows=[]
for path,body in sorted(data.items()):
 put(package/path,body,stat.S_IMODE((a.package/path).stat().st_mode))
 file_rows.append(dict(path=path,before=pin(parent['data'][path]),after=pin(body),unchanged=parent['data'][path]==body))
need(len(file_rows)==113 and sum(not x['unchanged']for x in file_rows)==4,'complete113 with only runtime/unit/manifest/profile changed')
put(a.output/'ENTRY.py',newentry);put(a.output/'COMPLETE_RUNTIME_UNIT_RELATION.json',relation_raw)
client_before={};client_stats={};need(len(clientpins)==16,'whole client16 declared')
actual_client=[]
for p in a.client.rglob('*'):
 need(not p.is_symlink(),'no client symlinks')
 if p.is_file():
  name=p.relative_to(a.client).as_posix()
  if '__pycache__'in p.parts:continue
  actual_client.append(name)
need(set(actual_client)==set(clientpins),'whole original client16 population')
for name,w in sorted(clientpins.items()):
 raw,st=fixed(a.client/name,w['bytes'],w['sha256']);client_before[name]=raw;client_stats[name]=st;ast.parse(raw)
need(client_before['optim/__init__.py'].decode()==R['client']['complete_before'],'exact original optim module for two declared edits')
client_after=dict(client_before);client_after['optim/__init__.py']=R['client']['complete_after'].encode()
exact_edits(R['client']['complete_before'],R['client']['complete_after'],R['client']['edits'],'whole RMS client module')
for name,body in client_after.items():ast.parse(body);put(a.output/'client'/'heptatorch'/name,body,stat.S_IMODE(client_stats[name].st_mode))
need(sum(client_before[n]!=client_after[n]for n in client_before)==1,'only original optim file changed')
oldtree=ast.parse(client_before['optim/__init__.py']);newtree=ast.parse(client_after['optim/__init__.py'])
for tree in(oldtree,newtree):
 rms=[n for n in tree.body if isinstance(n,ast.ClassDef)and n.name=='RMSprop'];need(len(rms)==1,'single RMS class')
 rms[0].body=[n for i,n in enumerate(rms[0].body)if i!=0 and not(isinstance(n,ast.FunctionDef)and n.name=='_parameter')]
need(ast.dump(oldtree,include_attributes=False)==ast.dump(newtree,include_attributes=False),'all other classes/functions AST exact')
clientmanifest={n:ident(body)for n,body in sorted(client_after.items())};clientmanifest_raw=enc(clientmanifest);put(a.output/'CLIENT16_MANIFEST.json',clientmanifest_raw)
clientrelation=dict(schema='heptatorch.rmsprop-f64.client16.complete-inverse.v1',before_manifest=pin(cm),after_manifest=pin(clientmanifest_raw),files=[dict(path=n,before=pin(client_before[n]),after=pin(client_after[n]),unchanged=client_before[n]==client_after[n])for n in sorted(client_before)],optim=R['client'],all_other15_module_bytes_unchanged=True,all_other_classes_and_methods_AST_unchanged=True,no_numerical_computation_added=True,new_native_execution=False)
clientrelation_raw=enc(clientrelation);put(a.output/'CLIENT_COMPLETE_RELATION.json',clientrelation_raw)
M=types.ModuleType('_new_shared_RMS_source');M.__file__=str(a.output/'ENTRY.py');exec(compile(newentry,M.__file__,'exec'),M.__dict__)
candidate=M.load(package);check=M.check(candidate);need(check['status']=='PASS_COMPLETE110_SOURCE_ONLY','original all113/64 complete check')
census=[];imported_total=0
for entry in newmanifest['units']:
 path=source_prefix+entry['path'];u=B.parse_source(data[path],unit=True)
 imported=[target.decode()for target in B.CALL.findall(data[path])if target.decode()in u['imports']]
 row=dict(name=entry['name'],path=path,content=pin(data[path]),functions=u['functions'],declarations=len(u['signatures']),blocks=u['blocks'],instructions=u['instructions'],imports=len(u['imports']),exports=len(u['exports']),imported_call_instructions=len(imported))
 imported_total+=len(imported);census.append(row)
census_raw=enc(dict(schema='heptatorch.defaultdtype16.shared-RMS.all64-census.v1',source_counts=counts,units=census,imported_call_instructions=imported_total,unit26_original_declarations=256,all14_caps_unchanged=True));put(a.output/'COMPLETE64_CENSUS.json',census_raw)
full=dict(schema='heptatorch.defaultdtype16.shared-RMS.complete113-profile-client-relation.v1',runtime_unit_relation=pin(relation_raw),complete_runtime_unit_relation=relation,profile=dict(before=pin(oldprofile_raw),after=pin(newprofile_raw),complete_before=oldprofile_raw.decode(),complete_after=newprofile_raw.decode()),entry=dict(before=pin(eb),after=pin(newentry),complete_before=eb.decode(),complete_after=newentry.decode(),edits=[dict(before=oldline.decode(),after=newline.decode())]),all113=file_rows,client_relation=clientrelation,old_SOURCE_check=parent_check,new_SOURCE_check=check,original14_limits=expected14)
full_raw=enc(full);put(a.output/'COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json',full_raw);put(a.output/'COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json.zlib',zlib.compress(full_raw,9))
need(zlib.decompress((a.output/'COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json.zlib').read_bytes())==full_raw,'complete relation compression inverse')
E.recheck(parent)
for name,raw in client_before.items():need((a.client/name).stat()==client_stats[name]and(a.client/name).read_bytes()==raw,'all original client input bytes/physical after')
for path,raw,st in[(a.entry,eb,est),(a.shared_patch,sp,sst),(a.rms_patch,rp,rst),(a.client_manifest,cm,cmst),(a.rms_context,rc,rcst)]:need(path.stat()==st and path.read_bytes()==raw,'all frozen input exact after')
used=time.process_time()-cpu;elapsed=time.monotonic()-start;need(used<=60 and elapsed<=90,'original constructor60/90/2GiB')
report=dict(schema='heptatorch.defaultdtype16.shared-RMS.complete113-construction.v1',status='PASS_COMPLETE113_CONSTRUCTION_AND_ORIGINAL64_SOURCE_CHECK_UNDER_CONSTRUCTOR_BUDGET',parent_profile=pin(oldprofile_raw),parent_runtime=pin(oldruntime),runtime=pin(runtime),PROFILE=pin(newprofile_raw),ENTRY=pin(newentry),source_counts=counts,imported_call_instructions=imported_total,complete_relation=pin(full_raw),complete_relation_zlib=pin((a.output/'COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json.zlib').read_bytes()),runtime_unit_relation=pin(relation_raw),census=pin(census_raw),client_manifest=pin(clientmanifest_raw),client_relation=pin(clientrelation_raw),client_optim=pin(client_after['optim/__init__.py']),all_original_inputs_unchanged=True,source_check=check,CPU_seconds=used,wall_seconds=elapsed,limits=dict(CPU_seconds=60,worker_seconds=90,AS_bytes=2147483648,nice=19),independent_original10CPU15wall256MiB_source_gate_pending=True,native_compiler_or_HIA_VM_or_Torch_executed=False,application_qualification_inherited=False)
rb=enc(report);put(a.output/'REPORT.json',rb);print(json.dumps(dict(status=report['status'],runtime=report['runtime'],PROFILE=report['PROFILE'],ENTRY=report['ENTRY'],source_counts=counts,imported_call_instructions=imported_total,report=pin(rb),relation=pin(full_raw),client_manifest=pin(clientmanifest_raw),CPU_seconds=used,wall_seconds=elapsed,directory=str(a.output))),flush=True)
