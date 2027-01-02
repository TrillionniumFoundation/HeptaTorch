#!/usr/bin/env python3
"""Prepare the complete original machine reader for the freshly built combined PolynomialLR/rankN image."""
import ast,base64,hashlib,io,json,os,stat,types,zipfile,time
from collections import Counter
from pathlib import Path
ROOT=Path('/home/qq/HeptaTorch-work/root-3c6fc5a6-native-r69-v1')
PACKAGE=Path('/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1/complete113-on-C8-v1/package')
OUT=ROOT/'machine-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def physical(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(p):
 assert not any(x.is_symlink()for x in(p,*p.parents))
 with p.open('rb')as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  b=f.read();z=os.fstat(f.fileno())
 assert physical(a)==physical(z)==physical(p.stat())and len(b)==a.st_size
 return b
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b
 return pin(b)
def ident(b):return{k:v for k,v in pin(b).items()if k in('bytes','sha256')}
start=time.monotonic();br=read(ROOT/'MACHINE_INPUTS.json')
assert pin(br)==dict(bytes=641610,sha256='9da34918f108e114207f5f5da35924b5bb491e2580ff90d6db6739cd801ada64',git_blob_sha='abf184c3d64e3cf6068dd116fe1dbbfa2a882ffd')
q=json.loads(br);assert not OUT.exists();OUT.mkdir()
controls=q['controls']
for name,row in controls.items():assert pin(row['complete_text'].encode())==row['content']
packed=base64.b64decode(q['tool_archive_base64'],validate=True);assert pin(packed)==q['tool_archive']
members={x['path']:x for x in q['tool_members']}
with zipfile.ZipFile(io.BytesIO(packed))as z:
 assert z.testzip()is None and set(z.namelist())==set(members)and len(z.infolist())==5
 for info in z.infolist():
  raw=z.read(info.filename);assert pin(raw)==members[info.filename]['content']
  assert (info.external_attr>>16)==members[info.filename]['mode']
  if info.filename.startswith('toolchain/build/sources/'):put(OUT/'header-basis'/info.filename,raw)
  else:assert read(Path('/home/qq/HeptaTorch-work/root-a79-recovery-r68-v1/installed/toolchain')/Path(info.filename).name)==raw
pr=read(PACKAGE/'PROFILE.json');profile=json.loads(pr)
assert profile['source_counts']==q['source_counts']
builder_path=PACKAGE/profile['builder']['path'];builder_raw=read(builder_path)
assert ident(builder_raw)=={k:profile['builder'][k]for k in('bytes','sha256')}
builder=types.ModuleType('fixed_complete_a79_builder_call_census');builder.__file__=str(builder_path)
exec(compile(builder_raw,str(builder_path),'exec',dont_inherit=True,optimize=0),builder.__dict__)
observed={}
def bind(p,expected=None):
 raw=builder.read_file(p,expected)
 assert p not in observed or observed[p]==raw
 observed[p]=raw
 return raw
mp=PACKAGE/profile['source_manifest'];mr=bind(mp)
runtime,units,summary=builder.check_sources(json.loads(mr,object_pairs_hook=builder.unique_object),mp.parent,bind)
assert len(units)==64 and all(summary[k]==v for k,v in q['source_counts'].items())
assert ident(runtime)==q['source']
rows=[]
for unit,source,parsed in units:
 imported=set(parsed['imports'])
 calls=Counter(x.decode('ascii')for x in builder.CALL.findall(source)if x.decode('ascii')in imported)
 rows.append(dict(name=unit['name'],source=pin(source),imported_calls=sum(calls.values()),per_import_calls=dict(sorted(calls.items()))))
total=sum(x['imported_calls']for x in rows)
for p,raw in observed.items():assert read(p)==raw
assert read(builder_path)==builder_raw and read(PACKAGE/'PROFILE.json')==pr
nr=read(ROOT/'native65/REPORT.json');build=read(ROOT/'native65/cold/build.json');image=read(ROOT/'native65/cold/heptatorch')
assert pin(nr)==q['native_report']and pin(build)==q['native_build']and pin(image)==q['native_image']
native=json.loads(nr);assert native['status']=='PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY'and native['exit_code']==0 and native['stdout_EOF']and native['stderr_EOF']and native['whole_inputs_after_equal']
assert native['original14_limits']==profile['original14_limits']and len(native['products']['actual_tool_processes'])==65
old=controls['BASE_CCBE_CONTROLLER.py']['complete_text'];new=old;edits=[]
def change(a,b,count=1):
 global new
 assert a!=b and new.count(a)==count,(a,new.count(a),count)
 new=new.replace(a,b);edits.append(dict(before=a,after=b,count=count))
change('/workspace/library-files/heptatorch-execution-cp175/root-integrated-runtime-v9/source/package',str(PACKAGE))
change('/workspace/library-files/heptatorch-execution-cp175/root-integrated-runtime-v9/native65',str(ROOT/'native65'))
change('/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1/compact-native-v3/toolchain',str(Path('/home/qq/HeptaTorch-work/root-a79-recovery-r68-v1/installed/toolchain')))
change('/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/original-artifact-18382311829',str(OUT/'header-basis'))
counts={k:profile['source_counts'][k]for k in('functions','blocks','instructions')};counts.update(external_calls=total,unit_count=64)
for name,obj in [('COUNTS',counts),('ENTRY',ident(read(Path('/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1/complete113-on-C8-v1/ENTRY.py')))),('PROFILE',ident(pr)),('REPORT',ident(nr)),('BUILD',ident(build)),('IMAGE',ident(image))]:
 matches=[line for line in new.splitlines()if line.startswith('EXPECTED_'+name+'=')];assert len(matches)==1
 change(matches[0],'EXPECTED_'+name+'='+json.dumps(obj,separators=(',',':')))
change('{"functions":4682,"blocks":45408,"instructions":215592,"units_planned":64}',json.dumps(q['source_counts'],separators=(',',':')))
change('J["complete_core_bodies_matched"]==4682','J["complete_core_bodies_matched"]==4715')
change('heptatorch.integratedccbe2dd1-repeatdims.new-local-original65-diagnostic.v1',native['schema'])
change('newccbe2dd1summeanconstant','new3c6fc5a6polynomialranknsumviewfix',new.count('newccbe2dd1summeanconstant'))
change('"aggregate_cgroup_unavailable":True','"aggregate_cgroup_qualification":False')
back=new
for e in reversed(edits):
 assert back.count(e['after'])==e['count']
 back=back.replace(e['after'],e['before'])
assert back==old
for marker in('BLOCK_SPEC=','EXPECTED_LIMITS='):
 assert [x for x in old.splitlines()if x.startswith(marker)]==[x for x in new.splitlines()if x.startswith(marker)]
ast.parse(new);target=OUT/'controls'
for name in('ORIGINAL_MACHINE64_CONTROLLER.py','ORIGINAL_SUPERVISED65.py','CHECK_COMPLETE_ORIGINAL_HEADER.py'):put(target/name,controls[name]['complete_text'].encode())
put(target/'ENTRY.py',read(Path('/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1/complete113-on-C8-v1/ENTRY.py')))
controller=put(target/'RUN_MACHINE64_LOCAL.py',new.encode());put(OUT/'RUN_MACHINE_ONCE.py',controls['RUN_MACHINE_ONCE.py']['complete_text'].encode())
census=dict(schema='heptatorch.3c6fc5a6.remote.all64-source-import-census.v1',source=pin(runtime),counts=summary,units=rows,imported_calls=total,original_builder=pin(builder_raw),complete_source_before_after_equal=True,native_executed=False)
cp=put(OUT/'ALL64_IMPORTED_CALL_CENSUS.json',enc(census))
relation=dict(schema='heptatorch.3c6fc5a6.remote.machine64-complete-controller-inverse.v1',parent=controls['BASE_CCBE_CONTROLLER.py']['content'],candidate=controller,parent_complete=old,candidate_complete=new,edits=edits,full_forward_equal=True,full_reverse_equal=True,original_five_complete_computation_blocks_equal=True,original14_limits_equal=True,original_outer_wrapper_unchanged=True,metadata_external_cgroup_qualification_not_claimed=True,source_import_census=cp,actual_native_report=pin(nr),input_bundle=pin(br))
rp=put(OUT/'COMPLETE_CONTROL_RELATION.json',enc(relation))
report=dict(schema='heptatorch.3c6fc5a6.remote.machine-preparation.v1',status='PASS_EXACT_CONTROLS_AND_ALL64_IMPORT_CENSUS',controller=controller,relation=rp,census=cp,imported_calls=total,source_counts=q['source_counts'],elapsed_seconds=time.monotonic()-start,native_or_linker_or_Torch_executed=False)
put(OUT/'PREPARATION_REPORT.json',enc(report));assert read(ROOT/'MACHINE_INPUTS.json')==br
print(json.dumps(report,sort_keys=True),flush=True)
