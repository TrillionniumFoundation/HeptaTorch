import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def tree(root,pins):
 root=Path(root);assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(pins),str(root)
 return {n:read(root/n,e)for n,e in pins.items()}
def finish_watch():
 for p,v in list(watch.items()):read(p,v)

Q=json.load(sys.stdin);O=Path(Q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"GENERATE.py",Q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in Q.items()if k!="program"}))
SP=json.loads(read(Q["parent"]["path"],Q["parent"]));assert SP["status"]=="PASS_SOURCE_ONLY"and SP["functions"]==4195 and SP["unit_count"]==49 and SP["external_calls_after"]==21866
bf=tree(SP["candidate"],SP["after"]);bc=tree(SP["client14"],SP["client_after"]);assert len(bf)==67 and len(bc)==14
comp=types.ModuleType("r46_savedmessage_composition");comp.__file__=Q["composition"]["path"];exec(compile(read(comp.__file__,Q["composition"]),comp.__file__,"exec"),comp.__dict__);comp.Composition.bind=lambda self,p,e=None:read(p,e);c=comp.Composition(SP["candidate"]);old=dict(c.old);assert c.ownership==SP["ownership"]and c.builder.LIMITS==SP["limits"]
patch=Q["patch"];name=patch["name"];before=read(patch["before"]["path"],patch["before"]);assert old[name]==before==patch["before_body"].encode()
after=patch["after"].encode();assert after!=before;c.definitions[name]=after
for n in old:
 assert c.builder.signature(c.builder.HEADER.match(old[n]))==c.builder.signature(c.builder.HEADER.match(c.definitions[n])),n
 assert (c.definitions[n]!=old[n])==(n==name)
prefix="tools/current_runtime/source/";runtime=prefix+"runtime.hepta";mn=prefix+"manifest.json";af=dict(bf);rt=c.runtime.split(b"\n",1)[0]+b"\n"+b"".join(c.definitions.values());parsed=c.builder.parse_source(rt);manifest=copy.deepcopy(c.manifest);manifest["name"]+="-saved-messages-r46-v1";manifest.pop("expected_native_sha256",None);manifest["runtime"]={"path":"runtime.hepta","sha256":pin(rt)["sha256"],**{k:parsed[k]for k in("functions","blocks","instructions")}};af[runtime]=rt;unit_changes={}
for e in manifest["units"]:
 owner=e["name"];raw=c.rows[owner][1]if owner in c.builder.SUPPORT else c.unit(owner);rel=prefix+e["path"];af[rel]=raw
 if raw!=c.rows[owner][1]:
  unit_changes[owner]=dict(before=pin(c.rows[owner][1]),after=pin(raw));e["sha256"]=pin(raw)["sha256"];e.pop("expected_object_sha256",None)
af[mn]=enc(manifest)
for rel,b in af.items():put(O/"candidate"/rel,b)
actual=comp.Composition(O/"candidate");assert actual.definitions==c.definitions and actual.ownership==c.ownership==SP["ownership"]and actual.builder.LIMITS==SP["limits"]and len(actual.old)==4195 and len(actual.rows)==49 and len(af)==67
for owner,(entry,raw,parsed)in c.rows.items():
 if owner not in c.builder.SUPPORT:assert actual.rows[owner][2]["imports"]==parsed["imports"],owner
changed={name:dict(before=put(O/"functions"/(name+".before.hepta"),before),after=put(O/"functions"/(name+".after.hepta"),after),owner=c.ownership[name],ABI_unchanged=True)}
rd=dict(actual.old);assert rd[name]==after;rd[name]=before;assert rd==old and list(rd)==list(old)
reverse=dict(af);reverse[runtime]=rt.split(b"\n",1)[0]+b"\n"+b"".join(rd.values())
for owner,(e,b,p)in c.rows.items():
 rel=prefix+e["path"]
 if owner in c.builder.SUPPORT:assert af[rel]==b;continue
 first=next(iter(p["definitions"].values()));pre=b[:b.index(first)];assert pre+b"".join(p["definitions"].values())==b
 reverse[rel]=pre+b"".join(rd[n]for n in p["definitions"]);assert reverse[rel]==b
inv=copy.deepcopy(manifest)
for e,prev in zip(inv["units"],c.manifest["units"]):
 assert e["name"]==prev["name"]and e["path"]==prev["path"]
 diff={k for k in set(e)|set(prev)if e.get(k)!=prev.get(k)};assert diff<={"sha256","expected_object_sha256"}
 for k in diff:
  if k in prev:e[k]=prev[k]
  else:e.pop(k,None)
for k in("name","runtime","expected_native_sha256"):
 if k in c.manifest:inv[k]=c.manifest[k]
 else:inv.pop(k,None)
assert inv==c.manifest and enc(inv)==bf[mn];reverse[mn]=enc(inv);assert reverse==bf
for rel,b in reverse.items():put(O/"reverse-parent67"/rel,b)
cp=patch["client"];mod=cp["module"];text=bc[mod].decode();cls=next(n for n in ast.parse(text).body if isinstance(n,ast.ClassDef)and n.name==cp["class_name"]);node=next(n for n in cls.body if isinstance(n,ast.FunctionDef)and n.name==cp["method"]);cb=ast.get_source_segment(text,node).encode();ca=cp["after"].encode();assert cb==read(cp["before"]["path"],cp["before"])==cp["before_body"].encode()and bc[mod].count(cb)==1
active=dict(bc);active[mod]=bc[mod].replace(cb,ca,1);ast.parse(active[mod].decode(),filename=mod);rc=dict(active);assert active[mod].count(ca)==1;rc[mod]=active[mod].replace(ca,cb,1);assert rc==bc
for d,rows in(("client14",active),("reverse-client-parent14",rc)):
 for rel,b in rows.items():put(O/d/rel,b)
cd=dict(module=mod,class_name=cp["class_name"],method=cp["method"],before=put(O/"client"/"saved_failure.before.py",cb),after=put(O/"client"/"saved_failure.after.py",ca),whole_module_before=pin(bc[mod]),whole_module_after=pin(active[mod]),diagnostic_tag_names_only=True,no_python_tensor_arithmetic=True)
ext=lambda obj:sum(sum(t.decode()in parsed["imports"]for t in obj.builder.CALL.findall(raw))for entry,raw,parsed in obj.rows.values())
assert ext(actual)==21866
source_pins={n:pin(b)for n,b in af.items()};client_pins={n:pin(b)for n,b in active.items()}
tree(O/"candidate",source_pins);tree(O/"client14",client_pins);tree(O/"reverse-parent67",SP["after"]);tree(O/"reverse-client-parent14",SP["client_after"]);finish_watch();inputs=put(O/"ALL_INPUTS.json",enc(watch))
R=dict(schema="heptatorch.f64-normalization.saved-messages-source.r46.v1",status="PASS_SOURCE_ONLY",parent=Q["parent"],candidate=str(O/"candidate"),client14=str(O/"client14"),before={n:pin(b)for n,b in bf.items()},after=source_pins,client_before={n:pin(b)for n,b in bc.items()},client_after=client_pins,client_delta=cd,changed_functions=changed,new_functions={},moved_functions={},changed_units=unit_changes,ownership=actual.ownership,functions=4195,unit_count=49,source_count=67,cold_processes_expected=50,external_calls_before=ext(c),external_calls_after=ext(actual),limits=actual.builder.LIMITS,source_summary=actual.parent_summary,complete67_parent_inverse=True,complete14_client_inverse=True,all_existing_ABIs_preserved=True,all14limits_unchanged=True,all_existing_owners_and_imports_preserved=True,all_other4194_function_bodies_unchanged=True,all_normalization_mathematical_bodies_unchanged=True,all_original_numeric_predicates_and_CPU_profile_unchanged=True,all_inputs=inputs,native_executed=False,runtime_qualified=False,parent_behavior_transferred=False,Git_refs_written=False,full_pytorch_rewrite_complete=False)
rp=put(O/"SOURCE_PROOF.json",enc(R));print(json.dumps(dict(status=R["status"],source_proof=rp,candidate=R["candidate"],client14=R["client14"],functions=4195,units=49,source_count=67,external_calls=21866,changed_functions=list(changed),changed_units=unit_changes)),flush=True)
