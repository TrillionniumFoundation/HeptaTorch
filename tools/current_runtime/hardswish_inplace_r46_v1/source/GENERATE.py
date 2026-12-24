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

q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"GENERATE.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
S=json.loads(read(q["parent"]["path"],q["parent"]));assert S["functions"]==4211 and S["unit_count"]==52 and S["external_calls_after"]==22154
bf=tree(S["candidate"],S["after"]);old_client=tree(S["client14"],S["client_after"]);M=json.loads(read(q["client_parent"]["path"],q["client_parent"]))
assert M["status"]=="PASS_COMPLETE_CLIENT14_SOURCE_MERGE"and M["complete_parent_inverse"]and M["component_proofs"]["hardsigmoid"]==q["parent"]and M["native"]==q["base_native"]
for path,e in M["input_snapshot"].items():read(path,e);assert watch[path]["physical"]==e["physical"]
bc=tree(M["client14"],M["after"]);client_before={n:pin(b)for n,b in bc.items()};assert len(bf)==70 and len(bc)==14
assert {n:{k:e[k]for k in("bytes","sha256")}for n,e in M["before"].items()}==S["client_after"]

for x in(q["controls"],q["reference"],q["baseline"],*q["previous_failure"].values()):read(x["path"],x)
comp=types.ModuleType("hard_source_composition");comp.__file__=q["composition"]["path"];exec(compile(read(comp.__file__,q["composition"]),comp.__file__,"exec"),comp.__dict__);comp.Composition.bind=lambda self,p,e=None:read(p,e);c=comp.Composition(S["candidate"]);old=dict(c.old);assert c.ownership==S["ownership"]and c.builder.LIMITS==S["limits"]and all(b'"value":64164'not in b for b in old.values())
mods={}
for name in("emit.py","generate.py"):
 body=q["modules"][name]
 p=put(O/"generators"/name,body.encode());m=types.ModuleType(name[:-3]);m.__file__=p["path"];sys.modules[name[:-3]]=m;exec(compile(body,p["path"],"exec"),m.__dict__);mods[name[:-3]]=m
new,changes,newowners=mods["generate"].generate(old);assert len(new)==8 and len(changes)==19 and not(set(new)&set(old))
import re,collections
for n,body in {**changes,**new}.items():
 names=[]
 for line in body.decode().splitlines():
  bm=re.match(r"block [^(]+\(([^)]*)\)",line)
  if bm:names.extend(x.split(":")[0]for x in bm.group(1).split(",")if x)
  vm=re.match(r"  ([A-Za-z_][A-Za-z0-9_]*):[^ ]+ =",line)
  if vm:names.append(vm.group(1))
 assert not any(v>1 for v in collections.Counter(names).values()),(n,[k for k,v in collections.Counter(names).items()if v>1])
c.definitions.update(changes);units={"hardswish_inplace_math_r46_v1","hardswish_inplace_r46_v1"}
for u in("hardswish_inplace_math_r46_v1","hardswish_inplace_r46_v1"):c.add_unit(u)
for n,b in new.items():c.add(n,b,newowners[n])
for n in("r45_f64leafview_geometry","f64ad_geometry"):assert c.definitions[n]==old[n]

for n in old:
 assert c.builder.signature(c.builder.HEADER.match(old[n]))==c.builder.signature(c.builder.HEADER.match(c.definitions[n])),n
 assert(c.definitions[n]!=old[n])==(n in changes),n
prefix="tools/current_runtime/source/";runtime=prefix+"runtime.hepta";mn=prefix+"manifest.json";af=dict(bf);rt=c.runtime.split(b"\n",1)[0]+b"\n"+b"".join(c.definitions.values());parsed=c.builder.parse_source(rt);manifest=copy.deepcopy(c.manifest);manifest["name"]+="-hardswish-inplace-r46-v1";manifest.pop("expected_native_sha256",None)
for e in c.new_units:manifest["units"].insert(len(manifest["units"])-1,dict(e))
manifest["runtime"]={"path":"runtime.hepta","sha256":pin(rt)["sha256"],**{k:parsed[k]for k in("functions","blocks","instructions")}};af[runtime]=rt;unit_changes={}
for e in manifest["units"]:
 owner=e["name"];raw=c.rows[owner][1]if owner in c.builder.SUPPORT else c.unit(owner);rel=prefix+e["path"];af[rel]=raw
 if owner in units or raw!=c.rows[owner][1]:e["sha256"]=pin(raw)["sha256"];e.pop("expected_object_sha256",None)
 if owner not in units and raw!=c.rows[owner][1]:unit_changes[owner]=dict(before=pin(c.rows[owner][1]),after=pin(raw))
af[mn]=enc(manifest)
for rel,b in af.items():put(O/"candidate"/rel,b)
actual=comp.Composition(O/"candidate");assert actual.definitions==c.definitions and actual.ownership==c.ownership and actual.builder.LIMITS==S["limits"]and len(actual.old)==4219 and len(actual.rows)==54 and len(af)==72
changed={n:dict(before=put(O/"functions"/(n+".before.hepta"),old[n]),after=put(O/"functions"/(n+".after.hepta"),b),owner=c.ownership[n],ABI_unchanged=True)for n,b in changes.items()}
newpins={n:dict(body=put(O/"functions"/(n+".new.hepta"),b),owner=c.ownership[n])for n,b in new.items()}
rd=dict(actual.old)
for n in new:del rd[n]
for n in changes:assert rd[n]==changes[n];rd[n]=old[n]
assert rd==old and list(rd)==list(old)
reverse={rel:af[rel]for rel in bf};reverse[runtime]=rt.split(b"\n",1)[0]+b"\n"+b"".join(rd.values());prefixes={}
for owner,(e,b,p)in c.rows.items():
 if owner in units:continue
 rel=prefix+e["path"]
 if owner in c.builder.SUPPORT:assert af[rel]==b;continue
 first=next(iter(p["definitions"].values()));pre=b[:b.index(first)];assert b==pre+b"".join(p["definitions"].values());restored=pre+b"".join(rd[n]for n in p["definitions"]);assert restored==b;reverse[rel]=restored
 current=actual.rows[owner];first_after=next(iter(current[2]["definitions"].values()));post=current[1][:current[1].index(first_after)]
 if pre!=post:prefixes[owner]=dict(before=put(O/"unit-prefixes"/(owner+".before"),pre),after=put(O/"unit-prefixes"/(owner+".after"),post),exports_and_imports_explicit=True)
inv=copy.deepcopy(manifest);inv["units"]=[e for e in inv["units"]if e["name"]not in units]
for e,prev in zip(inv["units"],c.manifest["units"]):
 assert e["name"]==prev["name"]and e["path"]==prev["path"];diff={k for k in set(e)|set(prev)if e.get(k)!=prev.get(k)};assert diff<={"sha256","expected_object_sha256"}
 for k in diff:
  if k in prev:e[k]=prev[k]
  else:e.pop(k,None)
for k in("name","runtime","expected_native_sha256"):
 if k in c.manifest:inv[k]=c.manifest[k]
 else:inv.pop(k,None)
assert inv==c.manifest and enc(inv)==bf[mn];reverse[mn]=enc(inv);assert reverse==bf
for rel,b in reverse.items():put(O/"reverse-parent70"/rel,b)
active=dict(bc);deltas=[]
def client_replace(module,before,after,label):
 global active
 before=before.encode()if isinstance(before,str)else before;after=after.encode()if isinstance(after,str)else after
 assert active[module].count(before)==1,(module,label)
 active[module]=active[module].replace(before,after,1)
 deltas.append(dict(module=module,label=label,before=put(O/"client"/(label+".before.py"),before),after=put(O/"client"/(label+".after.py"),after)))
client_replace("heptatorch/_functional.py",q["client"]["functional_before"],q["client"]["functional_after"],"functional-hardswish")
module="heptatorch/_tensor.py";txt=bc[module].decode();cls=next(n for n in ast.parse(txt).body if isinstance(n,ast.ClassDef)and n.name=="Tensor");nodes={n.name:ast.get_source_segment(txt,n)for n in cls.body if isinstance(n,ast.FunctionDef)}
anchor=nodes["_hardsigmoid_inplace"];client_replace(module,anchor,anchor+"\n\n    "+q["client"]["method"],"tensor-new-inplace-method")
client_replace(module,"_GRAD_NODE_TYPES = {",q["client"]["classes"]+"_GRAD_NODE_TYPES = {","node-classes")
client_replace(module,"    23: CopySlices,\n","    23: CopySlices,\n    26: HardswishBackward0,\n","node-types")
before=nodes["_saved_failure_message"];after=before.replace('320: "Hardsigmoid", 576: "Hardsigmoid",','320: "Hardsigmoid", 576: "Hardsigmoid", 321: "Hardswish", 577: "Hardswish",')
assert after!=before
after=after.replace("        elif tag == 576:","        elif tag in (576, 577):").replace('raise ProtocolError("invalid native Hardsigmoid Saved failure dtype")','raise ProtocolError(f"invalid native {typed_operations[tag]} Saved failure dtype")').replace('            operation = "Hardsigmoid"','            operation = typed_operations[tag]')
client_replace(module,before,after,"saved-message-hardswish")
before=nodes["backward"];after=before.replace("failing_operation == 64","failing_operation in (64, 65)");assert after!=before;client_replace(module,before,after,"hardswish-freed-message")
client_replace("heptatorch/nn.py",q["client"]["module_before"],q["client"]["module_after"],"module-hardswish-repr")
for rel,b in active.items():ast.parse(b.decode(),filename=rel)if rel.endswith(".py")else None
rc=dict(active)
for d in reversed(deltas):
 a=read(d["after"]["path"],d["after"]);b=read(d["before"]["path"],d["before"]);assert rc[d["module"]].count(a)==1;rc[d["module"]]=rc[d["module"]].replace(a,b,1)
assert rc==bc
for directory,rows in(("client14",active),("reverse-client-parent14",rc)):
 for rel,b in rows.items():put(O/directory/rel,b)
ext=lambda obj:sum(sum(t.decode()in parsed["imports"]for t in obj.builder.CALL.findall(raw))for entry,raw,parsed in obj.rows.values())
sp={n:pin(b)for n,b in af.items()};cp={n:pin(b)for n,b in active.items()};tree(O/"candidate",sp);tree(O/"client14",cp);tree(O/"reverse-parent70",S["after"]);tree(O/"reverse-client-parent14",client_before);finish_watch()
R=dict(schema="heptatorch.hardswish-inplace.native-source.r46.v1",status="PASS_SOURCE_ONLY",parent=q["parent"],client_parent=q["client_parent"],base_native=q["base_native"],candidate=str(O/"candidate"),client14=str(O/"client14"),before=S["after"],after=sp,client_before=client_before,client_after=cp,changed_functions=changed,new_functions=newpins,moved_functions={},changed_units=unit_changes,unit_prefix_inverses=prefixes,client_deltas=deltas,ownership=actual.ownership,functions=4219,unit_count=54,source_count=72,cold_processes_expected=55,external_calls_before=22154,external_calls_after=ext(actual),limits=actual.builder.LIMITS,source_summary=actual.parent_summary,all_inputs=put(O/"ALL_INPUTS.json",enc(watch)),controls=q["controls"],reference=q["reference"],baseline=q["baseline"],previous_failure=q["previous_failure"],complete70_parent_inverse=True,complete14_client_inverse=True,all_existing_ABIs_preserved=True,all_original_owners_preserved=True,all14limits_unchanged=True,F32_and_F64_Hardswish_inplace_AD_implemented=True,stopped_geometry_functions_modified=False,all_existing_Hardsigmoid_bodies_retained_except_explicit_activation_kind_union=True,all_original_predicates_and_CPU_unchanged=True,native_executed=False,runtime_qualified=False,parent_behavior_transferred=False,Git_refs_written=False,full_pytorch_rewrite_complete=False)
rp=put(O/"SOURCE_PROOF.json",enc(R));print(json.dumps(dict(status=R["status"],source_proof=rp,candidate=R["candidate"],client14=R["client14"],functions=R["functions"],units=R["unit_count"],source_count=R["source_count"],external_calls=R["external_calls_after"],changed_functions=list(changed),new_functions=list(newpins)),sort_keys=True),flush=True)
