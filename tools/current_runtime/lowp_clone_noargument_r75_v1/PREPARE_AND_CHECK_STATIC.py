import ast,hashlib,json,os,resource,signal,sys,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
signal.alarm(15)
start=(time.process_time(),time.monotonic())
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'complete create-only write')
 need(p.read_bytes()==b,'complete output readback')
payload=sys.stdin.buffer.read()
need(len(payload)<1048576,'bounded exact input bundle')
q=json.loads(payload);out=Path(q['output'])
need(out.is_absolute()and not out.exists(),'new isolated output')
out.mkdir(parents=True);put(out/'INPUTS.json',payload)
source=Path(q['parent_client']);mr=Path(q['parent_manifest']).read_bytes()
need(pin(mr)==q['parent_manifest_pin'],'complete original16 manifest')
manifest=json.loads(mr)['files'];need(len(manifest)==16,'original16 exact population')
need(set(manifest)=={'heptatorch/'+p.relative_to(source/'heptatorch').as_posix()for p in(source/'heptatorch').rglob('*.py')},'original complete Python population')
before={};parent_bindings={}
for name,want in manifest.items():
 p=source/name;raw=p.read_bytes();need(pin(raw)==want,'every complete parent client member')
 before[name]=raw;s=p.stat();parent_bindings[name]=dict(content=pin(raw),physical=[str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')])
patch=json.loads(q['patch']);need(len(patch['changed'])==1,'single method patch')
delta=patch['changed'][0];old=before['heptatorch/_tensor.py'].decode();new=q['candidate_tensor']
need(pin(old.encode())==patch['parent_tensor']and pin(new.encode())==patch['candidate_tensor'],'complete Tensor pins')
need(old.count(delta['before'])==new.count(delta['after'])==1,'whole clone body unique')
need(old.replace(delta['before'],delta['after'])==new and new.replace(delta['after'],delta['before'])==old,'whole module exact forward and inverse')
a,b=ast.parse(old),ast.parse(new)
def strip_clone(tree):
 c=next(n for n in tree.body if isinstance(n,ast.ClassDef)and n.name=='Tensor')
 matches=[n for n in c.body if isinstance(n,ast.FunctionDef)and n.name=='clone'];need(len(matches)==1,'single Tensor.clone AST')
 c.body.remove(matches[0]);return ast.dump(tree,include_attributes=False)
need(strip_clone(a)==strip_clone(b),'all other Python AST nodes exactly unchanged')
compile(new,'candidate/_tensor.py','exec')
newfiles={}
for name,raw in before.items():
 if name=='heptatorch/_tensor.py':raw=new.encode()
 put(out/'client'/name,raw);newfiles[name]=pin(raw)
cm=dict(schema='heptatorch.client16.lowp-clone-noargument.v1',files=newfiles)
put(out/'CLIENT16_MANIFEST.json',enc(cm))
controls=q['controls']
for name,text in controls.items():
 raw=text.encode();need(pin(raw)==q['control_pins'][name],'complete frozen control')
 if name.endswith('.py'):compile(text,name,'exec')
 put(out/'controls'/name,raw)
p=json.loads(controls['PLAN44.json']);oldp=json.loads(controls['ORIGINAL_PLAN44.json'])
need(p['cohort']==dict(cases=44,stages=132)and len(p['cases'])==44,'fixed44x3')
for x,y in zip(p['cases'],oldp['cases']):
 xx=dict(x);yy=dict(y)
 for k in('name','memory_format','backward_format','expected_noarg_opcode'):xx.pop(k,None);yy.pop(k,None)
 need(xx==yy,'all old input bits/dtype/geometry/grad flags unchanged')
 need(x['backward_format']=='omitted'and x['expected_noarg_opcode']==(18 if x['dtype']==4 and x['requires_grad']else 143),'exact omitted routing expectation')
 raw=bytes.fromhex(x['storage_hex']);need(pin(raw)==x['storage_pin'],'every finite case full input pin')
wr=json.loads(controls['COMPLETE_WORKER_INVERSE.json']);cur=wr['before']['text']
for e in wr['edits']:
 need(cur.count(e['before'])==e['occurrences'],'exact full worker edit count');cur=cur.replace(e['before'],e['after'])
need(cur==wr['after']['text']==controls['CHECK_CLONE44.py'],'whole final worker forward')
for e in reversed(wr['edits']):cur=cur.replace(e['after'],e['before'])
need(cur==wr['before']['text'],'whole worker inverse')
def fs(text):
 t=ast.parse(text);return{n.name:ast.get_source_segment(text,n)for n in t.body if isinstance(n,ast.FunctionDef)}
fa,fb=fs(wr['before']['text']),fs(wr['after']['text'])
need(set(fa)==set(fb),'same complete worker functions')
need(all(fa[k]==fb[k]for k in('load','site_audit','snapshot','caught')),'original observations and two-pass complete site reader unchanged')
request=json.loads(q['reference_request']);need(request['kind']=='reference'and request['cohort']==dict(cases=44,stages=132),'prepared reference role')
need(request['limits']==dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False),'unchanged reference limits')
put(out/'REFERENCE_REQUEST.prepared.json',q['reference_request'].encode());put(out/'COMPLETE_REFERENCE_REQUEST_INVERSE.json',q['reference_request_inverse'].encode());put(out/'COMPLETE_CLIENT_PATCH.json',q['patch'].encode())
for name,raw in before.items():
 p=source/name;need(p.read_bytes()==raw,'parent16 bytes unchanged')
 s=p.stat();need([str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]==parent_bindings[name]['physical'],'parent physical identity stable')
files=[]
for p in sorted(out.rglob('*')):
 if p.is_file():files.append(dict(path=p.relative_to(out).as_posix(),content=pin(p.read_bytes())))
report=dict(schema='heptatorch.clone-noarg44.prepared-static.v1',status='PASS_COMPLETE_CLIENT16_METHOD_INVERSE_CONTROL_AST_AND44_PLAN',files=files,client_manifest=pin(enc(cm)),input_bundle=pin(payload),parent_bindings=parent_bindings,limits=dict(CPU_seconds=10,alarm_seconds=15,outer_seconds=20,AS_bytes=268435456,nice=19),CPU_seconds=time.process_time()-start[0],wall_seconds=time.monotonic()-start[1],Torch_executed=False,native_executed=False,HIA_VM_executed=False,reference_request_materialized_in_library=False,fixed_Torch_physical_identity_requalified=False)
put(out/'REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],files=len(files),client_files=16,reference_cases=44,reference_stages=132,CPU_seconds=report['CPU_seconds'],wall_seconds=report['wall_seconds'],report=pin(enc(report)))))
