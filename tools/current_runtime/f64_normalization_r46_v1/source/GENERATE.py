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

import re
Q=json.load(sys.stdin);O=Path(Q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"GENERATE.py",Q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in Q.items()if k not in("program","modules")}));module_pins={}
mods={}
for filename,raw in Q["modules"].items():
 p=O/"generators"/filename;module_pins[filename]=put(p,raw.encode());name=filename[:-3];m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(raw,str(p),"exec"),m.__dict__);mods[name]=m
SP=json.loads(read(Q["parent"]["path"],Q["parent"]));assert SP["status"]=="PASS_SOURCE_ONLY"and SP["functions"]==4171 and SP["unit_count"]==46 and SP["external_calls_after"]==21568
bf=tree(SP["candidate"],SP["after"]);bc=tree(SP["client14"],SP["client_after"]);assert len(bf)==64 and len(bc)==14
comp=types.ModuleType("r46_f64norm_source_composition");comp.__file__=Q["composition"]["path"];exec(compile(read(comp.__file__,Q["composition"]),comp.__file__,"exec"),comp.__dict__);comp.Composition.bind=lambda self,p,e=None:read(p,e);c=comp.Composition(SP["candidate"]);old=dict(c.old);assert c.ownership==SP["ownership"]and c.builder.LIMITS==SP["limits"]
for p in Q["frozen_controls"].values():read(p["path"],p)
for record in Q["primary_sources"].values():read(record["file"]["path"],record["file"])
math=mods["math_generators"].math_functions();low=mods["low_generators"].low_functions(old);kernel,derivations=mods["kernel_generators"].kernel_functions(old);back=mods["backward_generators"].backward_functions();assert not(set(kernel)&set(back));kernel.update(back)
new={**math,**low,**kernel};assert len(new)==len(math)+len(low)+len(kernel)and not(set(new)&set(old))
changes=mods["low_generators"].existing_changes(old);assert len(changes)==12
c.definitions.update(changes)
units={"f64_normalization_low_r46_v1":low,"f64_normalization_math_r46_v1":math,"f64_normalization_kernel_r46_v1":kernel}
for name,rows in units.items():
 c.add_unit(name)
 for fn,b in rows.items():c.add(fn,b,name)
moves={"f64dag_queue_get_v1":"f64_normalization_low_r46_v1","f64dag_queue_find_v1":"f64_normalization_low_r46_v1","f64dag_execute_v1":"scan3920v1_19"}
assert not any(b'"function":"f64dag_execute_v1"'in b for b in old.values()),"original unused wrapper relocation must remain caller free"
for name,unit in moves.items():assert c.definitions[name]==old[name];c.ownership[name]=unit
for name in old:
 assert c.builder.signature(c.builder.HEADER.match(old[name]))==c.builder.signature(c.builder.HEADER.match(c.definitions[name])),name
 assert (c.definitions[name]!=old[name])==(name in changes)
prefix="tools/current_runtime/source/";runtime=prefix+"runtime.hepta";manifest_name=prefix+"manifest.json";af=dict(bf);rt=c.runtime.split(b"\n",1)[0]+b"\n"+b"".join(c.definitions.values());rp=c.builder.parse_source(rt);manifest=copy.deepcopy(c.manifest);manifest["name"]+="-f64-normalization-r46-v1";manifest.pop("expected_native_sha256",None)
for e in c.new_units:manifest["units"].insert(len(manifest["units"])-1,dict(e))
manifest["runtime"]={"path":"runtime.hepta","sha256":pin(rt)["sha256"],**{k:rp[k]for k in("functions","blocks","instructions")}}
af[runtime]=rt;unit_changes={}
for e in manifest["units"]:
 owner=e["name"];raw=c.rows[owner][1]if owner in c.builder.SUPPORT else c.unit(owner);rel=prefix+e["path"];af[rel]=raw
 if owner not in SP["source_summary"]["module_dependencies"]or raw!=c.rows[owner][1]:
  e["sha256"]=pin(raw)["sha256"];e.pop("expected_object_sha256",None)
 if owner in SP["source_summary"]["module_dependencies"]and raw!=c.rows[owner][1]:unit_changes[owner]=dict(before=pin(c.rows[owner][1]),after=pin(raw))
af[manifest_name]=enc(manifest)
for rel,b in af.items():put(O/"candidate"/rel,b)
actual=comp.Composition(O/"candidate");assert actual.definitions==c.definitions and actual.ownership==c.ownership and actual.builder.LIMITS==SP["limits"]
assert len(actual.rows)==49 and len(actual.old)==4171+len(new)and len(af)==67
changed_pins={};new_pins={}
for n,b in changes.items():changed_pins[n]=dict(before=put(O/"functions"/(n+".before.hepta"),old[n]),after=put(O/"functions"/(n+".after.hepta"),b),owner=c.ownership[n],ABI_unchanged=True)
for n,b in new.items():new_pins[n]=dict(body=put(O/"functions"/(n+".new.hepta"),b),owner=c.ownership[n],derivation=derivations.get(n))
for n in moves:
 put(O/"functions"/(n+".moved-unchanged.hepta"),old[n])
# Recover every parent body and all definition ordering before reconstructing parent units.
rd=dict(actual.old)
for n in new:del rd[n]
for n in changes:assert rd[n]==changes[n];rd[n]=old[n]
assert rd==old and list(rd)==list(old)
reverse={rel:af[rel]for rel in bf};reverse[runtime]=rt.split(b"\n",1)[0]+b"\n"+b"".join(rd.values());prefix_proofs={}
for owner,(e,b,p)in c.rows.items():
 if owner in units:continue
 rel=prefix+e["path"]
 if owner in c.builder.SUPPORT:assert af[rel]==b;continue
 first=next(iter(p["definitions"].values()));offset=b.index(first);pre=b[:offset];assert b==pre+b"".join(p["definitions"].values())
 current=actual.rows[owner];cp=current[2];first_after=next(iter(cp["definitions"].values()));post=current[1][:current[1].index(first_after)];assert current[1]==post+b"".join(cp["definitions"].values())
 restored=pre+b"".join(rd[n]for n in p["definitions"]);assert restored==b;reverse[rel]=restored
 if restored!=af[rel]:prefix_proofs[owner]=dict(before=put(O/"unit-prefixes"/(owner+".before"),pre),after=put(O/"unit-prefixes"/(owner+".after"),post),whole_parent_definition_order_restored=True,imports_and_exports_explicit=True)
inv=copy.deepcopy(manifest);inv["units"]=[e for e in inv["units"]if e["name"]not in units]
for e,old_e in zip(inv["units"],c.manifest["units"]):
 assert e["name"]==old_e["name"]and e["path"]==old_e["path"];diff={k for k in set(e)|set(old_e)if e.get(k)!=old_e.get(k)};assert diff<={"sha256","expected_object_sha256"}
 for k in diff:
  if k in old_e:e[k]=old_e[k]
  else:e.pop(k,None)
for k in("name","runtime","expected_native_sha256"):
 if k in c.manifest:inv[k]=c.manifest[k]
 else:inv.pop(k,None)
assert inv==c.manifest and enc(inv)==bf[manifest_name];reverse[manifest_name]=enc(inv);assert reverse==bf
for rel,b in reverse.items():put(O/"reverse-parent64"/rel,b)
active=dict(bc);mod="heptatorch/_functional.py";text=bc[mod].decode();node=next(x for x in ast.parse(text).body if isinstance(x,ast.FunctionDef)and x.name=="_normalization_f32");before=ast.get_source_segment(text,node).encode();after=Q["client_after"].encode();assert before==Q["client_before"].encode()and bc[mod].count(before)==1
active[mod]=bc[mod].replace(before,after,1);ast.parse(active[mod].decode(),filename=mod);reverse_client=dict(active);assert active[mod].count(after)==1;reverse_client[mod]=active[mod].replace(after,before,1);assert reverse_client==bc
for directory,rows in(("client14",active),("reverse-client-parent14",reverse_client)):
 for rel,b in rows.items():put(O/directory/rel,b)
client_delta=dict(module=mod,before=put(O/"client"/"normalization.before.py",before),after=put(O/"client"/"normalization.after.py",after),whole_module_before=pin(bc[mod]),whole_module_after=pin(active[mod]),same_dtype_dispatch_only=True,no_python_tensor_arithmetic=True)
ext=lambda obj:sum(sum(t.decode()in parsed["imports"]for t in obj.builder.CALL.findall(raw))for entry,raw,parsed in obj.rows.values())
source_pins={n:pin(b)for n,b in af.items()};client_pins={n:pin(b)for n,b in active.items()}
tree(O/"candidate",source_pins);tree(O/"client14",client_pins);tree(O/"reverse-parent64",SP["after"]);tree(O/"reverse-client-parent14",SP["client_after"])
finish_watch();ai=put(O/"ALL_INPUTS.json",enc(watch))
R=dict(prior_attempts=Q.get("prior_attempts",[]),schema="heptatorch.f64-normalization.native-source.r46.v1",status="PASS_SOURCE_ONLY",parent=Q["parent"],candidate=str(O/"candidate"),client14=str(O/"client14"),before={n:pin(b)for n,b in bf.items()},after=source_pins,client_before={n:pin(b)for n,b in bc.items()},client_after=client_pins,client_delta=client_delta,changed_functions=changed_pins,new_functions=new_pins,moved_functions={n:dict(before_owner=c.original_ownership[n],after_owner=c.ownership[n],body=pin(old[n]),whole_body_byte_identical=True)for n in moves},unit_prefix_inverses=prefix_proofs,changed_units=unit_changes,ownership=actual.ownership,functions=len(actual.old),unit_count=len(actual.rows),source_count=len(af),cold_processes_expected=len(actual.rows)+1,external_calls_before=ext(c),external_calls_after=ext(actual),limits=actual.builder.LIMITS,source_summary=actual.parent_summary,complete64_parent_inverse=True,complete14_client_inverse=True,all_existing_ABIs_preserved=True,all14limits_unchanged=True,all_parent_functions_except_declared12_unchanged=True,all_F32_normalization_bodies_unchanged_except_dtype_dispatch=True,all_original_numeric_predicates_and_CPU_profile_unchanged=True,mathematical_primary_sources=Q["primary_sources"],generator_modules=module_pins,frozen_controls=Q["frozen_controls"],all_inputs=ai,native_executed=False,runtime_qualified=False,parent_behavior_transferred=False,Git_refs_written=False,full_pytorch_rewrite_complete=False)
rpin=put(O/"SOURCE_PROOF.json",enc(R));print(json.dumps(dict(status=R["status"],source_proof=rpin,candidate=R["candidate"],client14=R["client14"],functions=R["functions"],units=R["unit_count"],source_count=R["source_count"],external_calls=R["external_calls_after"],changed=list(changes),new_functions=len(new),moved=R["moved_functions"],modules=module_pins)),flush=True)
