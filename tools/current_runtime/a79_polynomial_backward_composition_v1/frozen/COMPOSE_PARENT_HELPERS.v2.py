#!/usr/bin/env python3
"""Deterministically compose complete a79 sum and tested PolynomialLR source branches."""
import argparse,ast,copy,hashlib,json,os,re,resource,signal,stat,time,traceback,types,zlib
from pathlib import Path
PREFIX="source82/tools/current_runtime/source/"
RUNTIME=PREFIX+"runtime.hepta"
PINS={
 "D7":{"entry":{"bytes":11421,"sha256":"5bafa21593eff55e4cf4b765853748ed2c8e706604e8065296c469a2825be68f"},"profile":{"bytes":86249,"sha256":"c22febfb63f43bd021b8f3d3d921a0c61bc217c029eabe3b31492ced3d2a6314"},"runtime":{"bytes":16237479,"sha256":"240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7"}},
 "a79":{"entry":{"bytes":11421,"sha256":"1d56a08302ddd0b94bf60baa584237680b2ab0a651e7d62fa3ad4ae18461c743"},"profile":{"bytes":95663,"sha256":"218aee28fcd8988e583d6771fea16d39cd151cd2d4bbc6a4ee1b34b7d3f59710"},"runtime":{"bytes":16319537,"sha256":"a79df63b3cced8f984d7b64284a66887917775521b783c0f1b6b2e82b547358a"}},
 "poly":{"entry":{"bytes":11421,"sha256":"685db8a96a30050ed97dba0861dfc2cace2b8fd8555eb8d8310cb2e4613997be"},"profile":{"bytes":94666,"sha256":"df2ac1b3848142594e279f37cf18f61772f94e6d62335f09ffeae390eba6a652"},"runtime":{"bytes":16263294,"sha256":"8c1a9eb304e6becef5af178132709f4cf7d7850e3ffa0a7dfd57bb5df79a9920"}}}
CLIENT_PINS={"a79":{"bytes":3088,"sha256":"bac099883298bffd3d3f06aabe549f4d06ce88fa2f2a7dbeb65232f8204e0870"},"poly":{"bytes":3088,"sha256":"ca4f34b64ae041840ff3544a408d25eb12bc57082e97671e3e62051ec469db2b"}}
POLY_CHANGED=["linearlr_command_v1","linearlr_header_valid_v1","linearlr_value_v1","linearlr_values_v1"]
POLY_ADDED=["polynomiallr_exponent_class_v1","polynomiallr_power_v1","polynomiallr_ratio_v1","polynomiallr_factor_v1","polynomiallr_value_v1"]
POLY_UNITS=[PREFIX+"units/f64_normalization_math_r46_v1.hepta",PREFIX+"units/scan3920v1_26.hepta"]
SUM_CHANGED=["command","reduce"]
COUNTS={"functions":4698,"blocks":45556,"instructions":216434,"units_planned":64}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def ident(b):return {k:pin(b)[k]for k in("bytes","sha256")}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete exclusive write")
 os.chmod(p,mode);need(p.read_bytes()==b,"complete output readback")
 return pin(b)
def module(raw,path,name):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def defs(raw):
 matches=list(re.finditer(rb"^fn ([A-Za-z_0-9]+)\(",raw,re.M));d={}
 for i,m in enumerate(matches):
  n=m[1].decode();need(n not in d,"duplicate function "+n)
  d[n]=raw[m.start():matches[i+1].start() if i+1<len(matches)else len(raw)].strip()+b"\n"
 return d
def abi(body):
 h=body.splitlines()[0]
 m=re.fullmatch(rb"fn ([A-Za-z_0-9]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([A-Za-z_0-9]+)\)",h)
 need(m is not None,"complete function ABI header")
 parameters=m[2].split(b",")if m[2]else []
 need(all(re.fullmatch(rb"[A-Za-z_0-9]+:[A-Za-z_0-9]+",p)for p in parameters),"complete named parameter types")
 return m[1],tuple(p.split(b":",1)[1]for p in parameters),m[3],m[4]
def one(raw,before,after,label):
 need(raw.count(before)==1,label+" exact before occurs once");out=raw.replace(before,after)
 need(out.count(after)==1 and out.replace(after,before)==raw,label+" whole inverse")
 return out
def tail(raw,added):
 need(added,"nonempty private tail");at=raw.index(b"fn "+added[0].encode()+b"(")
 result=raw[at:];need(list(defs(result))==added,"exact added private tail");return result
def main():
 a=argparse.ArgumentParser(allow_abbrev=False)
 for n in("request","output"):a.add_argument("--"+n,type=Path,required=True)
 q=a.parse_args();need(not q.output.exists(),"fresh output required")
 q.output.mkdir(parents=True)
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90);need(os.nice(0)==19,"construction nice19")
 start=time.monotonic();cpu=time.process_time();report={"schema":"heptatorch.a79-polynomial.complete-composition.v1","status":"STARTED","construction_limits":{"CPU_seconds":60,"wall_seconds":90,"AS_bytes":2147483648,"nice":19},"original10_15_256_source_gate_executed":False,"native_VM_Torch_executed":False,"qualification_inherited":False}
 try:
  request_raw=q.request.read_bytes();req=json.loads(request_raw);need(set(req)=={"parents","clients"},"exact request sections")
  E={};C={};entries={};entry_versions={}
  for label in("D7","a79","poly"):
   spec=req["parents"][label];ep=Path(spec["entry"]);er=ep.read_bytes();need(ident(er)==PINS[label]["entry"],label+" fixed complete ENTRY")
   E[label]=module(er,ep,"_compose_"+label);need(E[label].EXPECTED_PROFILE==PINS[label]["profile"],"complete parent profile pin")
   er,ev=E[label].read(ep,PINS[label]["entry"]);entries[label]=er;entry_versions[label]=ev
   C[label]=E[label].load(Path(spec["package"]));need(len(C[label]["data"])==113 and ident(C[label]["data"][RUNTIME])==PINS[label]["runtime"],label+" complete113 and runtime")
  norm=lambda x:re.sub(rb"^EXPECTED_PROFILE = [^\n]+\n",b"EXPECTED_PROFILE = <bound-profile>\n",x,flags=re.M)
  need(norm(entries["D7"])==norm(entries["a79"])==norm(entries["poly"]),"all original ENTRY algorithms identical")
  base=C["D7"]["data"];sumdata=C["a79"]["data"];polydata=C["poly"]["data"]
  need(set(base)==set(sumdata)==set(polydata),"identical complete113 population")
  fn={k:defs(c["data"][RUNTIME])for k,c in C.items()}
  need(len(fn["D7"])==4671 and len(fn["a79"])==4693 and len(fn["poly"])==4676,"parent function populations")
  changed={k:[n for n in fn["D7"] if fn["D7"][n]!=fn[k][n]]for k in("a79","poly")}
  added={k:[n for n in fn[k] if n not in fn["D7"]]for k in("a79","poly")}
  need(changed["poly"]==POLY_CHANGED and changed["a79"]==SUM_CHANGED,"exact old function intersections")
  need(added["poly"]==POLY_ADDED and len(added["a79"])==22 and not set(added["a79"])&set(POLY_ADDED),"exact private additions")
  need(not set(changed["a79"])&set(changed["poly"]),"no modified body conflict")
  for branch in("a79","poly"):
   need(all(abi(fn["D7"][n])==abi(fn[branch][n])for n in fn["D7"]),"original public ABI unchanged "+branch)
  poly_tail=tail(polydata[RUNTIME],POLY_ADDED);sum_tail=tail(sumdata[RUNTIME],added["a79"])
  for branch,brtail in(("a79",sum_tail),("poly",poly_tail)):
   old=C[branch]["data"][RUNTIME][:-len(brtail)]
   for name in changed[branch]:old=one(old,fn[branch][name],fn["D7"][name],branch+" to common base "+name)
   need(old==base[RUNTIME],"whole branch to complete common D7 inverse "+branch)
  runtime=sumdata[RUNTIME]
  for name in POLY_CHANGED:
   need(fn["a79"][name]==fn["D7"][name],"full common before "+name)
   runtime=one(runtime,fn["D7"][name],fn["poly"][name],"compose "+name)
  runtime+=poly_tail
  need(len(runtime)==16345352,"exact sum plus polynomial complete runtime bytes")
  composed=defs(runtime);need(list(composed)==list(fn["a79"])+POLY_ADDED,"whole original4693 order plus five private bodies")
  need(all(composed[n]==fn["a79"][n]for n in fn["a79"] if n not in POLY_CHANGED),"all other4689 a79 complete bodies unchanged")
  need(all(composed[n]==fn["poly"][n]for n in POLY_CHANGED+POLY_ADDED),"all nine exact tested Polynomial bodies")
  inverse=runtime[:-len(poly_tail)]
  for name in POLY_CHANGED:inverse=one(inverse,fn["poly"][name],fn["a79"][name],"inverse a79 "+name)
  need(inverse==sumdata[RUNTIME],"whole a79 inverse")
  need(runtime.count(sum_tail)==1,"unique complete inherited sum private tail");inverse=runtime.replace(sum_tail,b"")
  for name in SUM_CHANGED:inverse=one(inverse,fn["a79"][name],fn["D7"][name],"inverse Polynomial "+name)
  need(inverse==polydata[RUNTIME],"whole tested Polynomial branch inverse")
  counts={"functions":len(composed),"blocks":len(re.findall(rb"^block ",runtime,re.M)),"instructions":runtime.count(b" = "),"units_planned":64}
  need(counts==COUNTS,"exact new source census")
  unitpaths=[p for p in base if "/units/" in p and p.endswith(".hepta")]
  need(len(unitpaths)==64,"exact64 unit paths")
  sum_units=[p for p in unitpaths if base[p]!=sumdata[p]];poly_units=[p for p in unitpaths if base[p]!=polydata[p]]
  need(sorted(poly_units)==sorted(POLY_UNITS) and len(sum_units)==3 and not set(sum_units)&set(poly_units),"whole unit intersections are empty")
  manifest_path=C["a79"]["profile"]["source_manifest"];manifest=json.loads(sumdata[manifest_path])
  all_manifest=[json.loads(C[k]["data"][manifest_path])for k in("D7","a79","poly")]
  need(all([(x["name"],x["path"])for x in m["units"]]==[(x["name"],x["path"])for x in manifest["units"]]for m in all_manifest),"same64 unit order")
  updates={RUNTIME:runtime,**{p:polydata[p]for p in POLY_UNITS}}
  for p in POLY_UNITS:need(sumdata[p]==base[p],"whole unmodified destination unit "+p)
  manifest["name"]="current4698-a79-polynomial-composed-v1"
  manifest["runtime"].update({k:counts[k]for k in("functions","blocks","instructions")});manifest["runtime"]["sha256"]=ident(runtime)["sha256"]
  touched=[]
  for u in manifest["units"]:
   p=PREFIX+u["path"]
   if p in POLY_UNITS:u["sha256"]=ident(updates[p])["sha256"];touched.append(p)
  need(sorted(touched)==sorted(POLY_UNITS),"manifest exact two unit replacements")
  updates[manifest_path]=enc(manifest)
  profile=copy.deepcopy(C["a79"]["profile"]);profile["name"]=manifest["name"];profile["source_counts"]=counts
  profile["source_derivation"]={"schema":"heptatorch.a79-polynomial.whole-source-composition.v1","common_D7":PINS["D7"],"sum_parent":PINS["a79"],"tested_polynomial_parent":PINS["poly"],"sum_ledger":"50f656518442d9e0cc06097bd87381be92f5acbd","polynomial_core_ledger":"07a8b9e7d79814d68dbce33a1ae71483045053e4","polynomial_public_ledger":"62328d44d20e19b9fb924fda33eab54cbed3f882","generator":ident(Path(__file__).read_bytes()),"changed_a79_functions":POLY_CHANGED,"added_private_functions":POLY_ADDED,"changed_units":POLY_UNITS,"all_sum_functions_and_full_bodies_retained":True,"both_whole_runtime_inverses":True,"all_original_ABI_and14_limits_unchanged":True,"sum_high_rank_backward_qualification":False,"native_qualification_inherited":False}
  for p,b in updates.items():profile["files"][p]=ident(b)
  profile["expected_native_sha256"]=None;profile["runtime_qualified"]=False;profile["full_pytorch_rewrite_complete"]=False
  for field in("original14_limits","toolchain","original_supervised_gate","builder","stack_inspector","source_roots"):
   need(profile[field]==C["a79"]["profile"][field]==C["poly"]["profile"][field]==C["D7"]["profile"][field],"unchanged complete contract "+field)
  updates["PROFILE.json"]=enc(profile);new={**sumdata,**updates}
  need(len(new)==113 and sum(new[p]!=sumdata[p]for p in new)==5,"exact complete113/five roles")
  for p,b in sorted(new.items()):put(q.output/"package"/p,b,stat.S_IMODE((Path(req["parents"]["a79"]["package"])/p).stat().st_mode))
  entry_before=entries["a79"];beforeline=next(x for x in entry_before.splitlines(keepends=True)if x.startswith(b"EXPECTED_PROFILE = "))
  afterline=("EXPECTED_PROFILE = "+json.dumps(ident(updates["PROFILE.json"]),separators=(",",":"))+"\n").encode()
  entry_after=one(entry_before,beforeline,afterline,"whole ENTRY fixed profile line");ast.parse(entry_after);put(q.output/"ENTRY.py",entry_after)
  N=module(entry_after,q.output/"ENTRY.py","_composed_complete_entry");candidate=N.load(q.output/"package")
  need(candidate["data"]==new,"complete113 output full readback")
  clients={};client_versions={};client_manifests={}
  for label in("a79","poly"):
   spec=req["clients"][label];mp=Path(spec["manifest"]);mr,mv=E[label].read(mp,CLIENT_PINS[label]);client_manifests[label]=(mp,mr,mv)
   manifest_client=E[label].parse(mr);need(len(manifest_client)==16,"original client16 population")
   root=Path(spec["root"]);paths={p.relative_to(root).as_posix()for p in root.rglob("*.py")};need(paths==set(manifest_client),"complete recursive client16 membership")
   clients[label]={};client_versions[label]={}
   for path,expected in sorted(manifest_client.items()):
    raw,version=E[label].read(E[label].relative(root,path),expected);need(pin(raw)==expected,"full client content Git identity")
    ast.parse(raw);clients[label][path]=raw;client_versions[label][path]=version
  need(set(clients["a79"])==set(clients["poly"]),"same exact16 client paths")
  client_differences=[p for p in clients["a79"]if clients["a79"][p]!=clients["poly"][p]]
  need(sorted(client_differences)==["_tensor.py","optim/lr_scheduler.py"],"exact disjoint client difference")
  client_out=dict(clients["a79"]);client_out["optim/lr_scheduler.py"]=clients["poly"]["optim/lr_scheduler.py"]
  old_ast=ast.parse(clients["a79"]["optim/lr_scheduler.py"]);new_ast=ast.parse(client_out["optim/lr_scheduler.py"])
  old_defs={x.name:x for x in old_ast.body if isinstance(x,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef))}
  new_defs={x.name:x for x in new_ast.body if isinstance(x,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef))}
  need(set(new_defs)-set(old_defs)=={"PolynomialLR"} and set(old_defs)<=set(new_defs),"only new scheduler definition")
  need(all(ast.dump(v,include_attributes=False)==ast.dump(new_defs[k],include_attributes=False)for k,v in old_defs.items()),"all existing scheduler definitions unchanged")
  for path,raw in client_out.items():put(q.output/"client/heptatorch"/path,raw);need(raw==clients["a79"][path]or path=="optim/lr_scheduler.py","all15 a79 client files retained")
  client_manifest={p:pin(b)for p,b in sorted(client_out.items())};put(q.output/"CLIENT16_MANIFEST.json",enc(client_manifest))
  unit_rows=[{"path":p,"D7":pin(base[p]),"a79":pin(sumdata[p]),"polynomial":pin(polydata[p]),"composed":pin(new[p]),"a79_whole_unchanged":new[p]==sumdata[p]}for p in sorted(unitpaths)]
  function_rows=[{"name":n,"a79":pin(fn["a79"][n]) if n in fn["a79"]else None,"polynomial":pin(fn["poly"][n])if n in fn["poly"]else None,"composed":pin(body),"a79_unchanged":n in fn["a79"]and body==fn["a79"][n]}for n,body in composed.items()]
  relation={"schema":"heptatorch.a79-polynomial.complete-source-client-inverses.v1","whole_runtime":{"D7":pin(base[RUNTIME]),"a79":pin(sumdata[RUNTIME]),"polynomial":pin(polydata[RUNTIME]),"composed":pin(runtime),"inverse_to_a79_byte_equal":True,"inverse_to_polynomial_byte_equal":True},"complete_polynomial_function_edits":[{"name":n,"before":fn["a79"][n].decode(),"after":composed[n].decode()}for n in POLY_CHANGED],"complete_added_private_functions":[{"name":n,"body":composed[n].decode()}for n in POLY_ADDED],"complete_inherited_sum_function_edits":[{"name":n,"D7":fn["D7"][n].decode(),"a79_retained":composed[n].decode()}for n in SUM_CHANGED],"all_function_rows":function_rows,"all64_unit_rows":unit_rows,"complete_replaced_units":[{"path":p,"before":sumdata[p].decode(),"after":new[p].decode()}for p in POLY_UNITS],"complete_roles":[{"path":p,"before":sumdata[p].decode(),"after":new[p].decode()}for p in(manifest_path,"PROFILE.json")],"ENTRY":{"before":entry_before.decode(),"after":entry_after.decode(),"old_line":beforeline.decode(),"new_line":afterline.decode()},"client":{"a79_manifest":CLIENT_PINS["a79"],"polynomial_manifest":CLIENT_PINS["poly"],"output_manifest":client_manifest,"complete_delta":[{"path":p,"a79":clients["a79"][p].decode(),"polynomial":clients["poly"][p].decode(),"composed":client_out[p].decode()}for p in client_differences],"all_other14_complete_members_equal":True,"all_a79_15_members_retained":True,"all_existing_scheduler_definitions_exact_AST":True},"abi_headers_changed_only_internal_parameter_names_and_entry_labels":[n for n in fn["D7"]if fn["D7"][n].splitlines()[0]!=composed[n].splitlines()[0]],"all_public_ABI_unchanged":True,"all14_caps_unchanged":True,"source_counts":counts}
  rb=enc(relation);put(q.output/"COMPLETE_SOURCE_CLIENT_RELATION.json",rb);put(q.output/"COMPLETE_SOURCE_CLIENT_RELATION.json.zlib",zlib.compress(rb,9))
  for label,c in C.items():
   E[label].recheck(c);er,ev=E[label].read(Path(req["parents"][label]["entry"]),PINS[label]["entry"]);need(er==entries[label]and ev==entry_versions[label],"complete original ENTRY physical equality")
  N.recheck(candidate)
  for label in clients:
   root=Path(req["clients"][label]["root"])
   for path,raw in clients[label].items():
    again,version=E[label].read(E[label].relative(root,path),ident(raw));need(again==raw and version==client_versions[label][path],"complete original client physical equality")
   mp,mr,mv=client_manifests[label];after,av=E[label].read(mp,CLIENT_PINS[label]);need(after==mr and av==mv,"whole client manifest physical equality")
  need(q.request.read_bytes()==request_raw,"whole immutable request equality")
  used=time.process_time()-cpu;wall=time.monotonic()-start;need(used<=60 and wall<=90,"actual original construction budget")
  report.update(status="PASS_DETERMINISTIC_COMPLETE113_CLIENT16_COMPOSITION_ONLY",runtime=pin(runtime),PROFILE=pin(updates["PROFILE.json"]),ENTRY=pin(entry_after),CLIENT16_MANIFEST=pin(enc(client_manifest)),source_counts=counts,complete_relation=pin(rb),complete_relation_zlib=pin(zlib.compress(rb,9)),exact_changed_a79_package_members=sorted(updates),unchanged_a79_package_members=108,all64_unit_rows=unit_rows,all4693_previous_ABI_preserved=True,whole_inverses_to_both_source_branches=True,all_parent_inputs_after_equal=True,parent_input_versions={k:{p:[str(v)for v in values]for p,values in c["versions"].items()}for k,c in C.items()},candidate_input_versions={p:[str(v)for v in values]for p,values in candidate["versions"].items()},all14_caps=profile["original14_limits"],CPU_seconds=used,wall_seconds=wall)
 except BaseException:report.update(status="FAIL_COMPOSITION_ONLY",error=traceback.format_exc(),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 signal.alarm(0);put(q.output/"REPORT.json",enc(report));print(json.dumps({k:report.get(k)for k in("status","runtime","PROFILE","ENTRY","CLIENT16_MANIFEST","source_counts","complete_relation","CPU_seconds","wall_seconds","error")},sort_keys=True),flush=True)
 return int(report["status"]!="PASS_DETERMINISTIC_COMPLETE113_CLIENT16_COMPOSITION_ONLY")
if __name__=="__main__":raise SystemExit(main())
