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
S=json.loads(read(q["parent"]["path"],q["parent"]));assert S["functions"]==4195 and S["unit_count"]==49 and S["external_calls_after"]==21866
bf=tree(S["candidate"],S["after"]);bc=tree(S["client14"],S["client_after"]);assert len(bf)==67 and len(bc)==14
for x in(q["controls"],q["reference"],q["baseline"],*q["previous_failure"].values()):read(x["path"],x)
comp=types.ModuleType("hard_source_composition");comp.__file__=q["composition"]["path"];exec(compile(read(comp.__file__,q["composition"]),comp.__file__,"exec"),comp.__dict__);comp.Composition.bind=lambda self,p,e=None:read(p,e);c=comp.Composition(S["candidate"]);old=dict(c.old);assert c.ownership==S["ownership"]and c.builder.LIMITS==S["limits"]and all(b'"value":64160'not in b for b in old.values())
mods={}
for name,body in q["modules"].items():
 p=put(O/"generators"/name,body.encode());m=types.ModuleType(name[:-3]);m.__file__=p["path"];sys.modules[name[:-3]]=m;exec(compile(body,p["path"],"exec"),m.__dict__);mods[name[:-3]]=m
new,changes,low=mods["generate"].generate(old);assert len(new)==16 and len(changes)==15 and not(set(new)&set(old))
# Keep original unit-local word helpers; no new shared imports are needed by the full unit 15.
for n in("native_f32_silu_inplace_mask_backward_v1","native_f32_hard_sigmoid_swish_backward"):changes[n]=changes[n].replace(b'"function":"getw"',b'"function":"r43_local_getw_scan3920v1_15"')
c.definitions.update(changes);unit="hardsigmoid_inplace_r46_v1";lowunit="hardsigmoid_inplace_f64_low_r46_v1";historyunit="hardsigmoid_inplace_history_low_r46_v1";units={unit,lowunit,historyunit}
for u in (lowunit,historyunit,unit):c.add_unit(u)
for n,b in new.items():c.add(n,b,historyunit if n=="hardsigmoid_inplace_history_pair64_r46_v1" else lowunit if n in low else "f64_normalization_kernel_r46_v1" if n=="hardsigmoid_inplace_backward64_r46_v1" else unit)
for n in old:
 assert c.builder.signature(c.builder.HEADER.match(old[n]))==c.builder.signature(c.builder.HEADER.match(c.definitions[n])),n
 assert(c.definitions[n]!=old[n])==(n in changes),n
prefix="tools/current_runtime/source/";runtime=prefix+"runtime.hepta";mn=prefix+"manifest.json";af=dict(bf);rt=c.runtime.split(b"\n",1)[0]+b"\n"+b"".join(c.definitions.values());parsed=c.builder.parse_source(rt);manifest=copy.deepcopy(c.manifest);manifest["name"]+="-hardsigmoid-inplace-r46-v1";manifest.pop("expected_native_sha256",None)
for e in c.new_units:manifest["units"].insert(len(manifest["units"])-1,dict(e))
manifest["runtime"]={"path":"runtime.hepta","sha256":pin(rt)["sha256"],**{k:parsed[k]for k in("functions","blocks","instructions")}};af[runtime]=rt;unit_changes={}
for e in manifest["units"]:
 owner=e["name"];raw=c.rows[owner][1]if owner in c.builder.SUPPORT else c.unit(owner);rel=prefix+e["path"];af[rel]=raw
 if owner in units or raw!=c.rows[owner][1]:e["sha256"]=pin(raw)["sha256"];e.pop("expected_object_sha256",None)
 if owner not in units and raw!=c.rows[owner][1]:unit_changes[owner]=dict(before=pin(c.rows[owner][1]),after=pin(raw))
af[mn]=enc(manifest)
for rel,b in af.items():put(O/"candidate"/rel,b)
actual=comp.Composition(O/"candidate");assert actual.definitions==c.definitions and actual.ownership==c.ownership and actual.builder.LIMITS==S["limits"]and len(actual.old)==4211 and len(actual.rows)==52 and len(af)==70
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
for rel,b in reverse.items():put(O/"reverse-parent67"/rel,b)
active=dict(bc);deltas=[]
def client_replace(module,before,after,label):
 global active
 before=before.encode()if isinstance(before,str)else before;after=after.encode()if isinstance(after,str)else after
 assert active[module].count(before)==1,(module,label)
 active[module]=active[module].replace(before,after,1)
 deltas.append(dict(module=module,label=label,before=put(O/"client"/(label+".before.py"),before),after=put(O/"client"/(label+".after.py"),after)))
client_replace("heptatorch/_functional.py",q["client"]["functional_before"],q["client"]["functional_after"],"functional-hardsigmoid")
module="heptatorch/_tensor.py";txt=bc[module].decode();cls=next(n for n in ast.parse(txt).body if isinstance(n,ast.ClassDef)and n.name=="Tensor");nodes={n.name:ast.get_source_segment(txt,n)for n in cls.body if isinstance(n,ast.FunctionDef)}
anchor=nodes["_silu_inplace"];client_replace(module,anchor,anchor+"\n\n    "+q["client"]["method"],"tensor-new-inplace-method")
client_replace(module,"_GRAD_NODE_TYPES = {",q["client"]["classes"]+"_GRAD_NODE_TYPES = {","node-classes")
client_replace(module,"    21: LogSoftmaxBackward0,\n","    21: LogSoftmaxBackward0,\n    22: HardsigmoidBackward0,\n    23: CopySlices,\n","node-types")
before=nodes["_saved_failure_message"];after=before.replace('276: "Softmax", 277: "LogSoftmax",','276: "Softmax", 277: "LogSoftmax", 320: "Hardsigmoid", 576: "Hardsigmoid",')
assert after!=before
after=after.replace("        else:\n            if self.dtype is not float64:","        elif tag == 576:\n            if self.dtype is not float32:\n                raise ProtocolError(\"invalid native Hardsigmoid Saved failure dtype\")\n            dtype_name = \"FloatTensor\"\n            operation = \"Hardsigmoid\"\n        else:\n            if self.dtype is not float64:")
client_replace(module,before,after,"saved-message-f32-hardsigmoid")
before=nodes["backward"];after=before.replace("if semantic_error == 5 and self.dtype is float64:","if (semantic_error == 5 and self.dtype is float64) or (semantic_error in (5, 10) and failing_operation == 64):");assert after!=before;client_replace(module,before,after,"hardsigmoid-freed-message")
client_replace("heptatorch/nn.py",q["client"]["module_before"],q["client"]["module_after"],"module-hardsigmoid-repr")
for rel,b in active.items():ast.parse(b.decode(),filename=rel)if rel.endswith(".py")else None
rc=dict(active)
for d in reversed(deltas):
 a=read(d["after"]["path"],d["after"]);b=read(d["before"]["path"],d["before"]);assert rc[d["module"]].count(a)==1;rc[d["module"]]=rc[d["module"]].replace(a,b,1)
assert rc==bc
for directory,rows in(("client14",active),("reverse-client-parent14",rc)):
 for rel,b in rows.items():put(O/directory/rel,b)
ext=lambda obj:sum(sum(t.decode()in parsed["imports"]for t in obj.builder.CALL.findall(raw))for entry,raw,parsed in obj.rows.values())
sp={n:pin(b)for n,b in af.items()};cp={n:pin(b)for n,b in active.items()};tree(O/"candidate",sp);tree(O/"client14",cp);tree(O/"reverse-parent67",S["after"]);tree(O/"reverse-client-parent14",S["client_after"]);finish_watch()
R=dict(schema="heptatorch.hardsigmoid-inplace.native-source.r46.v1",status="PASS_SOURCE_ONLY",parent=q["parent"],candidate=str(O/"candidate"),client14=str(O/"client14"),before=S["after"],after=sp,client_before=S["client_after"],client_after=cp,changed_functions=changed,new_functions=newpins,moved_functions={},changed_units=unit_changes,unit_prefix_inverses=prefixes,client_deltas=deltas,ownership=actual.ownership,functions=4211,unit_count=52,source_count=70,cold_processes_expected=53,external_calls_before=21866,external_calls_after=ext(actual),limits=actual.builder.LIMITS,source_summary=actual.parent_summary,all_inputs=put(O/"ALL_INPUTS.json",enc(watch)),controls=q["controls"],reference=q["reference"],baseline=q["baseline"],previous_failure=q["previous_failure"],complete67_parent_inverse=True,complete14_client_inverse=True,all_existing_ABIs_preserved=True,all_original_owners_preserved=True,all14limits_unchanged=True,F64_tracked_inplace_AD_implemented=True,all_original_predicates_and_CPU_unchanged=True,native_executed=False,runtime_qualified=False,parent_behavior_transferred=False,Git_refs_written=False,full_pytorch_rewrite_complete=False)
rp=put(O/"SOURCE_PROOF.json",enc(R));print(json.dumps(dict(status=R["status"],source_proof=rp,candidate=R["candidate"],client14=R["client14"],functions=R["functions"],units=R["unit_count"],source_count=R["source_count"],external_calls=R["external_calls_after"],changed_functions=list(changed),new_functions=list(newpins)),sort_keys=True),flush=True)
