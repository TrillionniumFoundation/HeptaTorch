#!/usr/bin/env python3
"""Compose one diagnosed graph53 failed-edge repair on exact8e108. Source only."""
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
parser=argparse.ArgumentParser();parser.add_argument('--package',type=Path,required=True);parser.add_argument('--entry',type=Path,required=True);parser.add_argument('--patch',type=Path,required=True);parser.add_argument('--client',type=Path,required=True);parser.add_argument('--client-manifest',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);a=parser.parse_args()
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)));signal.alarm(90)
start=time.monotonic();cpu=time.process_time();need(not a.output.exists(),'independent candidate output')
eb,est=fixed(a.entry,11421,'e15f658e19be913cf3aa7c1ac654d3230aa6aacdc704a9d33ecd6a30271b9f3f')
pb,pst=fixed(a.patch,44261,'c97c441a28851197baf51a76c1eed9711db123c89354c7c8de9c8885c4c5f260')
cm,cmst=fixed(a.client_manifest,2064,'a8628f5ea58c74e06dae31768f0d447e27893da812800ea18ee8d36a09664666')
patch=json.loads(pb);clientpins=json.loads(cm)
E=types.ModuleType('_original8e108_source');E.__file__=str(a.entry);exec(compile(eb,str(a.entry),'exec'),E.__dict__)
need(E.EXPECTED_PROFILE==dict(bytes=60558,sha256='47f1feb493bff8173ee37ab35966d7fbff322002eadefd72ee4cd8864f2f4ad6'),'exact parent PROFILE')
parent=E.load(a.package);parent_check=E.check(parent);B=parent['builder'];oldprofile=parent['profile']
need(oldprofile['source_counts']==dict(functions=4738,blocks=45898,instructions=218087,units_planned=64),'exact full source population')
expected14={'blocks':2560,'blocks_per_function':256,'functions':256,'image_bytes':16777216,'instructions':8192,'link_bytes':33554432,'object_bytes':1048576,'objects':64,'parameters':16,'results':3,'source_bytes':1048576,'stack_bytes':8388608,'stack_path_bytes':8384512,'stack_reserve_bytes':4096}
need(oldprofile['original14_limits']==B.LIMITS==expected14,'all14 original caps')
need(oldprofile['source_origin_index']is None and oldprofile['expected_native_sha256']is None and not oldprofile['runtime_qualified'],'source-only qualification retained')
data=dict(parent['data']);runtime_path='source82/tools/current_runtime/source/runtime.hepta';unit_path='source82/tools/current_runtime/source/units/scan3920v1_11.hepta';manifest_path=oldprofile['source_manifest'];source_prefix=Path(manifest_path).parent.as_posix()+'/'
oldruntime=data[runtime_path];oldunit=data[unit_path];oldmanifest=data[manifest_path];oldprofile_raw=data['PROFILE.json']
need(ident(oldruntime)==dict(bytes=16473525,sha256='8e10881b409ef7a50c774f07306ae9155a18155f7247f256bf25c05c151edc55'),'fixed full parent runtime')
oldfunctions=fn_bodies(oldruntime);need(len(oldfunctions)==4738,'all old functions')
need(len(patch['changed_functions'])==1,'single changed function')
x=patch['changed_functions'][0];name=x['name'];before=x['before']['text'];after=x['after']['text']
need(name=='half_dtype_audit'and oldfunctions[name]==before,'exact full target function equals dd860 diagnosed body')
need(pin(before.encode())=={k:x['before'][k]for k in('bytes','sha256','git_blob_sha')}and pin(after.encode())=={k:x['after'][k]for k in('bytes','sha256','git_blob_sha')},'exact before/after body')
exact_edits(before,after,x['edits'],name);need(before.splitlines()[0]==after.splitlines()[0],'full ABI preserved')
need(oldruntime.count(before.encode())==oldunit.count(before.encode())==1,'whole target occurs once in aggregate/unit11')
runtime=oldruntime.replace(before.encode(),after.encode(),1);unit=oldunit.replace(before.encode(),after.encode(),1)
need(runtime.replace(after.encode(),before.encode(),1)==oldruntime and unit.replace(after.encode(),before.encode(),1)==oldunit,'whole aggregate and unit inverse')
newfunctions=fn_bodies(runtime);need(list(newfunctions)==list(oldfunctions),'whole function order')
unchanged=[]
for n,v in oldfunctions.items():
 if n!=name:
  need(newfunctions[n]==v,'every other complete old body remains unchanged')
  unchanged.append(dict(name=n,content=pin(v.encode())))
need(len(unchanged)==4737,'all4737 unchanged old functions')
for row in patch['unchanged_providers']:
 need(oldfunctions[row['name']]==row['text']and newfunctions[row['name']]==row['text'],'complete existing lease provider unchanged')
need(signatures(runtime)==signatures(oldruntime)and signatures(unit)==signatures(oldunit),'all ABI and import declarations unchanged')
need(unit[:unit.index(b'\nfn ')]==oldunit[:oldunit.index(b'\nfn ')],'full unit prefix unchanged')
uo=B.parse_source(oldunit,unit=True);un=B.parse_source(unit,unit=True)
need(uo['imports']==un['imports']and uo['exports']==un['exports']and uo['signatures']==un['signatures'],'original full imports exports signature mapping')
summary=B.parse_source(runtime);counts={k:summary[k]for k in('functions','blocks','instructions')};counts['units_planned']=64
need(counts==dict(functions=4738,blocks=45900,instructions=218095,units_planned=64),'actual complete two-block eight-instruction delta')
manifest=json.loads(oldmanifest);manifest['name']='current4738-graph53-lease-half-audit-v1';manifest['runtime'].update({k:counts[k]for k in('functions','blocks','instructions')},sha256=pin(runtime)['sha256'])
rows=[u for u in manifest['units']if u['name']=='scan3920v1_11'];need(len(rows)==1 and source_prefix+rows[0]['path']==unit_path,'exact unit11')
rows[0]['sha256']=pin(unit)['sha256'];manifest_raw=enc(manifest)
data[runtime_path]=runtime;data[unit_path]=unit;data[manifest_path]=manifest_raw
unit_relation=dict(path=unit_path,before=pin(oldunit),after=pin(unit),complete_before=oldunit.decode(),complete_after=unit.decode(),whole_inverse_equal=True,imports_exports_and_all_ABI_unchanged=True)
relation=dict(schema='heptatorch.graph53.half-audit.on8e108.complete-runtime-unit-inverse.v1',parent_runtime=pin(oldruntime),candidate_runtime=pin(runtime),patch=patch,whole_runtime_forward_inverse_equal=True,all4737_other_complete_bodies_unchanged=unchanged,all_original_ABI_and_order_unchanged=True,unit11=unit_relation,manifest=dict(path=manifest_path,before=pin(oldmanifest),after=pin(manifest_raw),complete_before=oldmanifest.decode(),complete_after=manifest_raw.decode()),all63_other_units_unchanged=[dict(path=source_prefix+u['path'],content=pin(data[source_prefix+u['path']]))for u in manifest['units']if u['name']!='scan3920v1_11'],native_or_HIA_VM_or_Torch_executed=False)
relation_raw=enc(relation)
profile=copy.deepcopy(oldprofile);profile['name']=manifest['name'];profile['source_counts']=counts
for path in(runtime_path,unit_path,manifest_path):profile['files'][path]=ident(data[path])
profile['source_derivation']=dict(schema='heptatorch.graph53.half-audit.on8e108.source-derivation.v1',parent_profile=pin(oldprofile_raw),parent_runtime=pin(oldruntime),parent_source_derivation=oldprofile['source_derivation'],patch=pin(pb),complete_runtime_unit_relation=pin(relation_raw),changed_original_functions=[name],added_private_functions=[],changed_units=['scan3920v1_11'],all4737_other_original_bodies_unchanged=True,all63_other_units_unchanged=True,all_prior_ABI_imports_exports_unchanged=True,all_original14_limits_unchanged=True,scope='Only old complete half_dtype_audit failed admission, clean status, complete existing lease public-state predicate; retain original view state and2byte storage geometry. No shared validator, global audit, scratch census, numerical arithmetic or client change.',native_or_application_qualification_inherited=False)
profile_raw=enc(profile);data['PROFILE.json']=profile_raw
oldline=b'EXPECTED_PROFILE = '+json.dumps(E.EXPECTED_PROFILE,separators=(',',':')).encode();need(eb.count(oldline)==1,'one original profile binding')
newline=b'EXPECTED_PROFILE = '+json.dumps(ident(profile_raw),separators=(',',':')).encode();entry=eb.replace(oldline,newline,1);need(entry.replace(newline,oldline,1)==eb,'whole ENTRY inverse')
a.output.mkdir(parents=True,exist_ok=False);package=a.output/'package';package.mkdir()
file_rows=[]
for path,body in sorted(data.items()):
 put(package/path,body,stat.S_IMODE((a.package/path).stat().st_mode))
 file_rows.append(dict(path=path,before=pin(parent['data'][path]),after=pin(body),unchanged=parent['data'][path]==body))
need(len(file_rows)==113 and sum(not x['unchanged']for x in file_rows)==4,'all113 with runtime unit11 manifest PROFILE only changed')
put(a.output/'ENTRY.py',entry);put(a.output/'PATCH.json',pb);put(a.output/'COMPLETE_RUNTIME_UNIT_RELATION.json',relation_raw)
need(len(clientpins)==16,'exact external currentclient16')
client_before={};client_stats={};actual_client=[]
for p in a.client.rglob('*'):
 need(not p.is_symlink(),'client symlink refused')
 if p.is_file()and '__pycache__'not in p.parts:actual_client.append(p.relative_to(a.client).as_posix())
need(set(actual_client)==set(clientpins),'complete client16 inventory')
for n,w in sorted(clientpins.items()):
 b,st=fixed(a.client/n,w['bytes'],w['sha256']);ast.parse(b);client_before[n]=b;client_stats[n]=st
 put(a.output/'client'/'heptatorch'/n,b,stat.S_IMODE(st.st_mode))
put(a.output/'CLIENT16_MANIFEST.json',cm)
M=types.ModuleType('_new_graph53_source');M.__file__=str(a.output/'ENTRY.py');exec(compile(entry,M.__file__,'exec'),M.__dict__)
candidate=M.load(package);check=M.check(candidate);need(check['status']=='PASS_COMPLETE110_SOURCE_ONLY','all113/64 original check')
census=[];total=0
for u in manifest['units']:
 path=source_prefix+u['path'];parsed=B.parse_source(data[path],unit=True)
 targets=[v.decode()for v in B.CALL.findall(data[path])if v.decode()in parsed['imports']]
 total+=len(targets);census.append(dict(name=u['name'],path=path,content=pin(data[path]),functions=parsed['functions'],declarations=len(parsed['signatures']),blocks=parsed['blocks'],instructions=parsed['instructions'],imports=len(parsed['imports']),exports=len(parsed['exports']),imported_call_instructions=len(targets)))
census_raw=enc(dict(schema='heptatorch.graph53.half-audit.on8e108.all64-census.v1',source_counts=counts,units=census,imported_call_instructions=total,all14_caps_unchanged=True));put(a.output/'COMPLETE64_CENSUS.json',census_raw)
full=dict(schema='heptatorch.graph53.half-audit.on8e108.complete113-relation.v1',complete_runtime_unit_relation=relation,profile=dict(before=pin(oldprofile_raw),after=pin(profile_raw),complete_before=oldprofile_raw.decode(),complete_after=profile_raw.decode()),entry=dict(before=pin(eb),after=pin(entry),complete_before=eb.decode(),complete_after=entry.decode(),edits=[dict(before=oldline.decode(),after=newline.decode())]),all113=file_rows,client16=dict(manifest=pin(cm),all16_exact_bytes_unchanged=True,files=[dict(path=n,content=pin(b))for n,b in sorted(client_before.items())]),old_SOURCE_check=parent_check,new_SOURCE_check=check,original14_limits=expected14)
full_raw=enc(full);put(a.output/'COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json',full_raw);put(a.output/'COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json.zlib',zlib.compress(full_raw,9));need(zlib.decompress((a.output/'COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json.zlib').read_bytes())==full_raw,'complete relation compression inverse')
E.recheck(parent)
for n,b in client_before.items():need((a.client/n).stat()==client_stats[n]and(a.client/n).read_bytes()==b,'all parentclient physical and bytes unchanged')
for path,b,st in[(a.entry,eb,est),(a.patch,pb,pst),(a.client_manifest,cm,cmst)]:need(path.stat()==st and path.read_bytes()==b,'all fixed input unchanged')
used=time.process_time()-cpu;elapsed=time.monotonic()-start;need(used<=60 and elapsed<=90,'same original construction budget')
report=dict(schema='heptatorch.graph53.half-audit.on8e108.complete113-construction.v1',status='PASS_COMPLETE113_CONSTRUCTION_AND_ORIGINAL64_SOURCE_CHECK_UNDER_CONSTRUCTOR_BUDGET',parent_profile=pin(oldprofile_raw),parent_runtime=pin(oldruntime),runtime=pin(runtime),PROFILE=pin(profile_raw),ENTRY=pin(entry),source_counts=counts,imported_call_instructions=total,complete_relation=pin(full_raw),complete_relation_zlib=pin((a.output/'COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json.zlib').read_bytes()),runtime_unit_relation=pin(relation_raw),census=pin(census_raw),client_manifest=pin(cm),all16_client_module_bytes_unchanged=True,all_original_inputs_unchanged=True,source_check=check,CPU_seconds=used,wall_seconds=elapsed,limits=dict(CPU_seconds=60,worker_seconds=90,AS_bytes=2147483648,nice=19),independent_original10CPU15wall256MiB_source_gate_pending=True,native_compiler_or_HIA_VM_or_Torch_executed=False,application_qualification_inherited=False)
rb=enc(report);put(a.output/'REPORT.json',rb);print(json.dumps(dict(status=report['status'],runtime=report['runtime'],PROFILE=report['PROFILE'],ENTRY=report['ENTRY'],source_counts=counts,imported_call_instructions=total,report=pin(rb),relation=pin(full_raw),client_manifest=pin(cm),CPU_seconds=used,wall_seconds=elapsed,directory=str(a.output))),flush=True)
