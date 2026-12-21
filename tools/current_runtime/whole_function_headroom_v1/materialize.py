#!/usr/bin/env python3
"""Repartition exact complete HIA function bodies under the original source checker."""
import argparse,copy,hashlib,json,os,re,stat,struct,sys,time,types
from pathlib import Path
RUNTIME="63b6b55e11de70a41d504d55fd6cbcefbf36c82855bdb208eb57077bbb4272af"
MANIFEST="634abca94cc0fa4439d0fecf3ab584979c1f7a9e6b29ddb1c83d613e6603dec2"
CENSUS="1886a868f076f187df88c714c4aca517ffa95132734a1de8362d789ac2181303"
BUILDER="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
INSPECTOR="71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
def require(v,m):
 if not v:raise ValueError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.stat();require(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular input required")
 return dict(device=s.st_dev,inode=s.st_ino,mode=stat.S_IMODE(s.st_mode),nlink=s.st_nlink,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def signature(s):return[[x.decode("ascii")for x in row]for row in s]
def envelope(builder,raw,parsed):
 first=builder.HEADER.search(raw);require(first is not None,"missing first function")
 prefix=raw[:first.start()];cursor=first.start();items=[]
 while cursor<len(raw):
  h=builder.HEADER.match(raw,cursor);require(h is not None,"whole envelope parse")
  n=h[1].decode()
  if h[5]==b"external()":
   items.append({"external":raw[cursor:h.end()].decode("ascii")});cursor=h.end()
  else:
   body=parsed["definitions"][n];require(raw[cursor:cursor+len(body)]==body,"whole envelope body")
   items.append({"definition":n});cursor+=len(body)
 rebuilt=prefix+b"".join(x["external"].encode()if"external"in x else parsed["definitions"][x["definition"]]for x in items)
 require(rebuilt==raw,"whole unit inverse envelope")
 return {"prefix":prefix.decode("ascii"),"items":items}
def reconstruct(env,bodies):
 return env["prefix"].encode()+b"".join(x["external"].encode()if"external"in x else bodies[x["definition"]]for x in env["items"])
def interfaces(units):
 answer={}
 for entry,raw,p in units:
  for n in p["exports"]:
   require(n not in answer,"duplicate global interface")
   answer[n]=signature(p["signatures"][n])
 return answer
def relocation_calls(builder,raw,parsed):
 local=set(parsed["definitions"])
 return sum(1 for b in parsed["definitions"].values()for n in builder.CALL.findall(b)if n.decode()not in local)
def assert_placement(plan,runtime,core_names,census):
 placement=plan["placements"];require(set(placement)==set(runtime["definitions"]),"placement must cover each runtime function exactly")
 require(set(placement.values())<=set(core_names),"placement target must be an existing core unit")
 require(all(any(u==v for v in placement.values())for u in core_names),"empty core unit forbidden")
 require(plan["basis_runtime_sha256"]==RUNTIME and plan["basis_manifest_sha256"]==MANIFEST,"plan source identity")
 require(plan["basis_census_sha256"]==CENSUS,"plan complete census identity")
 require(plan["runtime_or_function_body_changes"]==0,"body changes forbidden")
 require(plan["original_limits"]==census["limits"],"original limits changed")
 return placement

def main(argv=None):
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--basis",type=Path,required=True);ap.add_argument("--census",type=Path,required=True);ap.add_argument("--plan",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args(argv)
 require(not sys.flags.optimize,"assertions must remain enabled");start=time.monotonic();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);basis=a.basis.resolve(strict=True)
 captured={};records={}
 def bind(p,expected=None):
  p=p.resolve(strict=True);before=physical(p);raw=p.read_bytes();after=physical(p);require(before==after,"input changed during read")
  if expected:require(sha(raw)==expected,"SHA mismatch: "+str(p))
  if p in captured:require(captured[p]==raw and records[p]["physical"]==before,"rebound input changed")
  else:captured[p]=raw;records[p]=dict(path=str(p),bytes=len(raw),sha256=sha(raw),mode=before["mode"],physical=before)
  return raw
 def put(p,raw,mode=0o644):
  p.parent.mkdir(parents=True,exist_ok=True);require(not p.exists(),"output already exists: "+str(p))
  with p.open("xb")as f:f.write(raw)
  p.chmod(mode);require(p.read_bytes()==raw and stat.S_IMODE(p.stat().st_mode)==mode,"output whole readback")
  return dict(path=str(p.relative_to(out)),bytes=len(raw),sha256=sha(raw),mode=mode)
 bind(Path(__file__).resolve());planraw=bind(a.plan);plan=json.loads(planraw);censusraw=bind(a.census,CENSUS);census=json.loads(censusraw)
 B=basis/"candidate";oldroot=B/"tools/current_runtime/source";builderpath=B/"tools/current_runtime/build.py";br=bind(builderpath,BUILDER)
 builder=types.ModuleType("fixed_original_builder");builder.__file__=str(builderpath);exec(compile(br,str(builderpath),"exec"),builder.__dict__)
 oldmanifestraw=bind(oldroot/"manifest.json",MANIFEST);oldmanifest=json.loads(oldmanifestraw,object_pairs_hook=builder.unique_object)
 runtime,oldunits,oldsummary=builder.check_sources(oldmanifest,oldroot,bind);require(sha(runtime)==RUNTIME,"runtime identity")
 require(oldsummary["functions"]==3774 and oldsummary["units_planned"]==31,"fixed source population")
 parsed_runtime=builder.parse_source(runtime);core_names=[e["name"]for e,_,_ in oldunits if e["name"]not in builder.SUPPORT]
 placement=assert_placement(plan,parsed_runtime,core_names,census);require(builder.LIMITS==census["limits"]==plan["original_limits"],"all original limits")
 old_by={e["name"]:(e,r,p)for e,r,p in oldunits};old_owner={f:e["name"]for e,_,p in oldunits for f in p["definitions"]if e["name"]not in builder.SUPPORT}
 global_bodies={f:body for e,_,p in oldunits for f,body in p["definitions"].items()if f in p["exports"]}
 headers={}
 for f,body in global_bodies.items():
  h=builder.HEADER.match(body);require(h and h[1].decode()==f,"complete definition header")
  headers[f]=body[:h.end()].replace(h[5],b"external()")
 require(set(headers)==set(census["global_headers"]),"global header population")
 for f,h in headers.items():require(h.decode()==census["global_headers"][f],"global full signature declaration changed")
 candidate=out/"candidate";newroot=candidate/"tools/current_runtime/source";products=[]
 products.append(put(candidate/"tools/current_runtime/build.py",br,records[builderpath.resolve()]["mode"]))
 ip=B/"tools/stack_budget/inspect_stack.py";ir=bind(ip,INSPECTOR);products.append(put(candidate/"tools/stack_budget/inspect_stack.py",ir,records[ip.resolve()]["mode"]))
 products.append(put(newroot/"runtime.hepta",runtime,records[(oldroot/oldmanifest["runtime"]["path"]).resolve()]["mode"]))
 newmanifest=copy.deepcopy(oldmanifest);newmanifest["name"]=oldmanifest["name"]+"-whole-function-final-headroom-v1";newmanifest.pop("expected_native_sha256",None)
 inverses=[];unit_table=[];new_raw={};runtime_order=list(parsed_runtime["definitions"])
 for entry,raw,parsed in oldunits:
  name=entry["name"];newentry=next(x for x in newmanifest["units"]if x["name"]==name);old_members=set(parsed["definitions"])
  members={f for f,u in placement.items()if u==name}if name in core_names else old_members
  inv=envelope(builder,raw,parsed);inverses.append(dict(name=name,source_path=entry["path"],sha256=sha(raw),bytes=len(raw),envelope=inv))
  if members==old_members:new=raw
  else:
   first=raw[:raw.find(b"\n")+1];require(len(first)<=1024,"header source upper bound")
   order=[f for f in parsed["definitions"]if f in members]+[f for f in runtime_order if f in members-old_members]
   require(set(order)==members and len(order)==len(members),"whole local definition order")
   targets={x.decode()for f in members for x in builder.CALL.findall(parsed_runtime["definitions"][f])}
   imports=sorted(targets-members);exports=[f for f in parsed["exports"]if f in members]+[f for f in runtime_order if f in members-old_members]
   new=first+("exports("+",".join(exports)+")\n").encode()+b"".join(headers[f]for f in imports)+b"".join(parsed_runtime["definitions"][f]for f in order)
   newentry["sha256"]=sha(new);newentry.pop("expected_object_sha256",None)
  products.append(put(newroot/entry["path"],new,records[(oldroot/entry["path"]).resolve()]["mode"]));new_raw[name]=new
  require(newentry["sha256"]==sha(new),"new source manifest binding")
  q=builder.parse_source(new,unit=True)
  unit_table.append(dict(name=name,changed=new!=raw,old_source_bytes=len(raw),source_bytes=len(new),source_sha256=sha(new),functions=q["functions"],signatures=len(q["signatures"]),blocks=q["blocks"],instructions=q["instructions"],old_external_calls=relocation_calls(builder,raw,parsed),external_calls=relocation_calls(builder,new,q),exports=q["exports"],imports=sorted(q["imports"])))
 nmr=enc(newmanifest);products.append(put(newroot/"manifest.json",nmr,records[(oldroot/"manifest.json").resolve()]["mode"]))
 newinputs={}
 def newbind(p,pin=None):
  raw=p.read_bytes()
  if pin:require(sha(raw)==pin,"generated source input SHA")
  newinputs[str(p)]=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(p.stat().st_mode))
  return raw
 nr,newunits,newsummary=builder.check_sources(newmanifest,newroot,newbind)
 require(nr==runtime,"complete runtime unchanged")
 require(interfaces(oldunits)==interfaces(newunits),"global export ABI changed")
 newbodies={f:b for e,r,p in newunits for f,b in p["definitions"].items()if f in p["exports"]}
 newparsed={e["name"]:p for e,r,p in newunits}
 for e,r,p in newunits:
  if e["name"]in builder.SUPPORT:require(r==old_by[e["name"]][1],"complete pinned support body/source unchanged")
 require(global_bodies==newbodies,"all whole function bodies unchanged, including supports")
 for inv in inverses:
  inverse_bodies=newparsed[inv["name"]]["definitions"]if inv["name"]in builder.SUPPORT else newbodies
  rebuilt=reconstruct(inv["envelope"],inverse_bodies);oldraw=old_by[inv["name"]][1]
  require(rebuilt==oldraw and sha(rebuilt)==inv["sha256"],"complete unit inverse failed")
 actual=sum(x["external_calls"]for x in unit_table);oldexternal=sum(x["old_external_calls"]for x in unit_table)
 require(oldexternal==31475 and actual==plan["planned_external_calls"],"exact external call plan mismatch")
 planned={x["name"]:x for x in plan["unit_envelopes"]}
 for row in unit_table:
  if row["name"]not in planned:continue
  p=planned[row["name"]]
  for key in("signatures","instructions","blocks","external_calls"):require(row[key]==p[key],"plan exact unit count")
  require(row["functions"]==p["definitions"] and row["source_bytes"]<=p["source_bytes_upper"],"source upper bound/definition count")
 allmoves=[dict(function=f,body_bytes=len(parsed_runtime["definitions"][f]),body_sha256=sha(parsed_runtime["definitions"][f]),source_unit=old_owner[f],destination_unit=placement[f])for f in runtime_order if old_owner[f]!=placement[f]]
 fullcensus=[dict(function=f,body_bytes=len(body),body_sha256=sha(body),old_unit=old_owner[f],new_unit=placement[f],signature=signature(parsed_runtime["signatures"][f]))for f,body in parsed_runtime["definitions"].items()]
 inverse=dict(schema="heptatorch.whole-function-final-headroom.full-inverse.v1",runtime_sha256=RUNTIME,old_manifest_utf8=oldmanifestraw.decode("ascii"),old_manifest_sha256=MANIFEST,units=inverses)
 products.append(put(out/"source/whole-unit-inverse.json",enc(inverse)))
 products.append(put(out/"source/function-census.json",enc(fullcensus)))
 products.append(put(out/"source/movements.json",enc(allmoves)))
 products.append(put(out/"source/placement.json",planraw))
 products.append(put(out/"source/original-manifest.json",oldmanifestraw))
 for p,r in captured.items():require(physical(p)==records[p]["physical"]and p.read_bytes()==r,"original input changed after complete materialization")
 inputrows=[records[p]for p in sorted(records,key=str)]
 products.append(put(out/"inputs-before-after.json",enc(dict(inputs=inputrows,all_inputs_unchanged=True))))
 report=dict(schema="heptatorch.whole-function-final-headroom.source.v1",status="PASS_COMPLETE_SOURCE_REPARTITION",source_sha256=RUNTIME,old_manifest_sha256=MANIFEST,manifest_sha256=sha(nmr),plan_sha256=sha(planraw),census_sha256=CENSUS,original_builder_sha256=BUILDER,original_inspector_sha256=INSPECTOR,limits=builder.LIMITS,old_summary=oldsummary,new_summary=newsummary,units=unit_table,moved_functions=len(allmoves),complete_runtime_bytes_unchanged=True,complete_global_bodies_unchanged=True,global_interface_signatures_and_effects_unchanged=True,support_units_whole_bytes_unchanged=True,all_core_functions_once=True,whole_unit_envelope_and_body_inverse=True,whole_manifest_inverse=True,old_external_calls=oldexternal,external_calls=actual,relocation_count_requires_fresh_objects=True,products=products,input_count=len(inputrows),all_inputs_whole_bytes_and_physical_unchanged=True,elapsed_seconds=time.monotonic()-start,compiler_executed=False,result_executable_executed=False,torch_executed=False,source33_qualified=False,original35_qualified=False,global_owner_qualified=False,default_promoted=False)
 put(out/"source-report.json",enc(report));print(json.dumps({k:report[k]for k in("status","source_sha256","manifest_sha256","moved_functions","old_external_calls","external_calls","input_count","elapsed_seconds")},sort_keys=True))
 return 0
if __name__=="__main__":raise SystemExit(main())
