#!/usr/bin/env python3
"""Compose exact PolynomialLR and rank-N sum backward complete branches."""
import argparse,ast,copy,hashlib,json,os,re,resource,signal,stat,time,traceback,types,zlib
from pathlib import Path
PINS={"parent":{"entry":{"bytes":11421,"sha256":"821b21c02f2e5988a52bb7424b9249b5b076284bcc25e949b87b88a9d1e478a7"},"profile":{"bytes":24196,"sha256":"ea1ff823492bbe1c2a7d69c50e53514b11ce33168f3d6f2fa2f4e049cef39fff"},"runtime":{"bytes":16345352,"sha256":"3bd517a7d53876f6df79d8deb35cae5dffdba349f3f26fdc240ab019699a971a"}},"common":{"entry":{"bytes":11421,"sha256":"1d56a08302ddd0b94bf60baa584237680b2ab0a651e7d62fa3ad4ae18461c743"},"profile":{"bytes":95663,"sha256":"218aee28fcd8988e583d6771fea16d39cd151cd2d4bbc6a4ee1b34b7d3f59710"},"runtime":{"bytes":16319537,"sha256":"a79df63b3cced8f984d7b64284a66887917775521b783c0f1b6b2e82b547358a"}},"backward":{"entry":{"bytes":11422,"sha256":"ebe8a3d736bd558afeeddfcc405ba21a685f208f6cc6e8bfeac5002c0677e2e9"},"profile":{"bytes":100965,"sha256":"293dbe05228a373215c758142f45307b50e3af7f1a01bd18e98e8b8722c31379"},"runtime":{"bytes":16356930,"sha256":"e98548aedfe3927bd9b73bf2ae0345b318ada89ee1103a4cb5570f1c2f47ba3c"}}}
HELPER={"bytes":18346,"sha256":"bacccd7e4a7b6e129a6db23c4482adeb8bb18b0cf8d8ba6a16049dad499e90a2"}
FROZEN_INDEX={"bytes":3004,"sha256":"4142c6ad22264e082bcb2aed706f749e397a50c269809dba67f317448b61fe22"}
PARENT_CLIENT={"bytes":3088,"sha256":"a9ea7906133459842088f0276086748b1b1456ba7a3804a3d82250a0e1a60cca"}
POLY_CHANGED=["linearlr_command_v1","linearlr_header_valid_v1","linearlr_value_v1","linearlr_values_v1"]
POLY_ADDED=["polynomiallr_exponent_class_v1","polynomiallr_power_v1","polynomiallr_ratio_v1","polynomiallr_factor_v1","polynomiallr_value_v1"]
COUNTS={"functions":4711,"blocks":45665,"instructions":216919,"units_planned":64}
SR="source82/tools/current_runtime/source/";RT=SR+"runtime.hepta"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def ident(b):return{k:pin(b)[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete exclusive output")
 os.chmod(p,mode);need(p.read_bytes()==b,"complete output readback")
def module(b,p,n):
 m=types.ModuleType(n);m.__file__=str(p);exec(compile(b,str(p),"exec"),m.__dict__);return m
def bound(p,want):
 need(all(not x.is_symlink()for x in(p,*p.parents)),"no input symlinks")
 with p.open("rb")as f:a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
 v=tuple(getattr(a,k)for k in fields);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and v==tuple(getattr(z,k)for k in fields)==tuple(getattr(p.lstat(),k)for k in fields),"stable ordinary full input")
 need(all(pin(b)[k]==x for k,x in want.items()),"fixed complete content "+str(p));return b,v
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in("request","output"):ap.add_argument("--"+n,type=Path,required=True)
 a=ap.parse_args();need(not a.output.exists(),"fresh candidate output");a.output.mkdir(parents=True)
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
 start,cpu=time.monotonic(),time.process_time();report=dict(schema="heptatorch.polynomial-rankn-backward.complete-composition.v1",status="STARTED",original_limits=dict(CPU_seconds=60,wall_seconds=90,AS_bytes=2147483648,nice=19),native_VM_Torch_executed=False,original10_15_256_gate_executed=False,qualification_inherited=False)
 try:
  need(os.nice(0)==19,"original nice19")
  qr=a.request.read_bytes();q=json.loads(qr)
  need(set(q)=={"parent_result","common_package","common_entry","helper","old_scheduler","frozen"},"exact declared input roles")
  watched={}
  def take(p,want):
   b,v=bound(p,want);watched[str(p)]=(b,v,want);return b
  hp=Path(q["helper"]);hb=take(hp,HELPER);C=module(hb,hp,"_frozen_source_helpers")
  root=Path(q["parent_result"]);ep=root/"ENTRY.py";pb=take(ep,PINS["parent"]["entry"]);P=module(pb,ep,"_whole_parent")
  parent=P.load(root/"package");need(P.EXPECTED_PROFILE==PINS["parent"]["profile"]and ident(parent["data"][RT])==PINS["parent"]["runtime"],"full fixed3bd parent113")
  ep0=Path(q["common_entry"]);eb0=take(ep0,PINS["common"]["entry"]);A=module(eb0,ep0,"_whole_common")
  common=A.load(Path(q["common_package"]));need(A.EXPECTED_PROFILE==PINS["common"]["profile"]and ident(common["data"][RT])==PINS["common"]["runtime"],"full fixeda79 common113")
  F=Path(q["frozen"]);fi=take(F/"FROZEN_INPUTS.json",FROZEN_INDEX);idx=json.loads(fi);need(len(idx["files"])==11,"all eleven frozen inputs")
  frozen={r["name"]:take(F/r["name"],r["content"])for r in idx["files"]}
  patch=json.loads(frozen["BACKWARD_PATCH.json"]);unit_edits=json.loads(frozen["UNIT_EDITS.json"])
  need(ident(common["data"][RT])=={k:patch["parent_runtime"][k]for k in("bytes","sha256")},"original patch stays bound to a79")
  fs0=C.defs(common["data"][RT]);fsp=C.defs(parent["data"][RT]);need(len(fs0)==4693 and len(fsp)==4698,"exact common/parent populations")
  need([n for n in fs0 if fs0[n]!=fsp[n]]==POLY_CHANGED and[n for n in fsp if n not in fs0]==POLY_ADDED,"exact Polynomial four plus five delta")
  changes=patch["changed"];added=patch["new_functions"];names=[x["name"]for x in added]
  need([x["name"]for x in changes]==["normalization_cast_maybe_direct_r46_v1","command"]and len(names)==len(set(names))==13 and not set(names)&set(fsp),"exact backward two plus thirteen")
  need(not set(POLY_CHANGED)&{x["name"]for x in changes},"whole function intersection empty")
  for x in changes:
   before=x["before"].encode();after=x["after"].encode();need(fs0[x["name"]]==fsp[x["name"]]==before,"exact common complete changed body")
   need(C.abi(before)==C.abi(after),"old complete function ABI retained")
   forward=before
   for edit in x["edits"]:
    old,new=edit["before"].encode(),edit["after"].encode();need(forward.count(old)==edit.get("count",1),"exact declared body edit");forward=forward.replace(old,new)
   need(forward==after,"whole body edit forward")
   for edit in reversed(x["edits"]):
    old,new=edit["before"].encode(),edit["after"].encode();need(forward.count(new)==edit.get("count",1),"exact declared body inverse");forward=forward.replace(new,old)
   need(forward==before,"whole body inverse")
  for x in added:
   body=x["body"].encode();need(pin(body)==x["content"]and re.match(rb"fn ([A-Za-z_0-9]+)\(",body)[1].decode()==x["name"],"complete new body pin")
  tail="".join(x["body"]for x in added).encode()
  eruntime=common["data"][RT]
  for x in changes:eruntime=C.one(eruntime,x["before"].encode(),x["after"].encode(),"restore exact e985 "+x["name"])
  eruntime+=tail;need(ident(eruntime)==PINS["backward"]["runtime"],"entire exact historical e985 runtime")
  e_data=dict(common["data"]);e_data.update({RT:eruntime,"PROFILE.json":frozen["E985_PROFILE.json"],SR+"manifest.json":frozen["E985_MANIFEST.json"]})
  units=[]
  for name,edit in unit_edits.items():
   path=SR+"units/"+name+".hepta";before=common["data"][path];after=frozen["units/"+name+".hepta"]
   need(parent["data"][path]==before and ident(before)==edit["before_content"]and ident(after)==edit["after_content"],"disjoint full unit and exact e985 source")
   f=before
   for x in changes:
    if x["unit"]==name:f=C.one(f,x["before"].encode(),x["after"].encode(),"unit function "+x["name"])
   oldexp,newexp=edit["old_exports"].encode(),edit["new_exports"].encode();f=C.one(f,oldexp,newexp,"exports")
   local_tail="".join(x["body"]for x in added if x["unit"]==name).encode()
   f+=local_tail
   for decl in edit["removed_externals"]:
    d=decl.encode();need(f.count(d)==1,"exact removed external");f=f.replace(d,b"")
   decls=edit["added_externals"].encode();f=C.one(f,newexp,newexp+decls,"exact new imports")
   need(f==after,"whole unit forward equals frozen e985")
   b=C.one(after,newexp+decls,newexp,"unit imports inverse")
   if local_tail:need(b.endswith(local_tail),"whole private tail");b=b[:-len(local_tail)]
   b=C.one(b,newexp,oldexp,"exports inverse")
   for decl in sorted(edit["removed_externals"],key=lambda x:before.index(x.encode())):
    d=decl.encode();at=before.index(d);b=b[:at]+d+b[at:]
   for x in reversed(changes):
    if x["unit"]==name:b=C.one(b,x["after"].encode(),x["before"].encode(),"old function inverse")
   need(b==before,"whole unit reverse equals original common")
   e_data[path]=after;units.append(dict(path=path,before=before.decode(),after=after.decode(),complete_forward_inverse=True))
  need(len(units)==3 and set(e_data)==set(parent["data"])and len(e_data)==113,"exact e985 complete113 population")
  historical=a.output/"historical-e985"
  for path,b in e_data.items():put(historical/"package"/path,b,stat.S_IMODE((Path(q["common_package"])/path).stat().st_mode))
  put(historical/"ENTRY.py",frozen["E985_ENTRY.py"]);E=module(frozen["E985_ENTRY.py"],historical/"ENTRY.py","_exact_historical_e985")
  e=E.load(historical/"package");need(e["data"]==e_data and E.EXPECTED_PROFILE==PINS["backward"]["profile"],"all historical113 original bytes")
  norm=lambda b:re.sub(rb"^EXPECTED_PROFILE = [^\n]+\n",b"EXPECTED_PROFILE = <exact-bound-profile>\n",b,flags=re.M)
  need(norm(pb)==norm(eb0)==norm(frozen["E985_ENTRY.py"]),"unchanged original ENTRY algorithm")
  runtime=parent["data"][RT]
  for x in changes:runtime=C.one(runtime,x["before"].encode(),x["after"].encode(),"compose backward "+x["name"])
  runtime+=tail;need(len(runtime)==16382745,"exact composed runtime bytes")
  fs=C.defs(runtime);need(list(fs)==list(fsp)+names,"all4698 order and thirteen appended functions")
  need(all(fs[n]==fsp[n]for n in fsp if n not in{x["name"]for x in changes}),"all4696 previous complete bodies unchanged")
  need(all(fs[n]==fsp[n]for n in POLY_CHANGED+POLY_ADDED),"all nine exact tested Polynomial bodies retained")
  need(all(C.abi(fs[n])==C.abi(fsp[n])for n in fsp),"all original4698 public ABI preserved")
  inverse=runtime[:-len(tail)]
  for x in reversed(changes):inverse=C.one(inverse,x["after"].encode(),x["before"].encode(),"whole3bd inverse")
  need(inverse==parent["data"][RT],"whole inverse to frozen3bd")
  poly_tail=C.tail(parent["data"][RT],POLY_ADDED);need(runtime.count(poly_tail)==1,"complete unique Polynomial tail")
  inverse=runtime.replace(poly_tail,b"")
  for name in POLY_CHANGED:inverse=C.one(inverse,fsp[name],fs0[name],"wholee985 inverse "+name)
  need(inverse==eruntime,"whole inverse to exact historicale985")
  counts=dict(functions=len(fs),blocks=len(re.findall(rb"^block ",runtime,re.M)),instructions=runtime.count(b" = "),units_planned=64)
  need(counts==COUNTS,"complete new source census")
  manifest_path=parent["profile"]["source_manifest"];old_manifest=parent["data"][manifest_path];manifest=json.loads(old_manifest)
  need([(x["name"],x["path"])for x in manifest["units"]]==[(x["name"],x["path"])for x in json.loads(e_data[manifest_path])["units"]],"all64 unit names/order unchanged")
  updates={RT:runtime,**{u["path"]:u["after"].encode()for u in units}}
  manifest["name"]="current4711-polynomial-rankn-sum-backward-composed-v1"
  manifest["runtime"].update({k:counts[k]for k in("functions","blocks","instructions")});manifest["runtime"]["sha256"]=ident(runtime)["sha256"]
  for unit in manifest["units"]:
   path=SR+unit["path"]
   if path in updates:unit["sha256"]=ident(updates[path])["sha256"]
  updates[manifest_path]=enc(manifest);profile=copy.deepcopy(parent["profile"]);profile["name"]=manifest["name"];profile["source_counts"]=counts
  profile["source_derivation"]=dict(schema="heptatorch.polynomial-rankn-sum-backward.complete-source-relation.v1",common_a79=PINS["common"],polynomial_parent=PINS["parent"],backward_parent=PINS["backward"],source_core_ledger="edd961f2d02022c02c374c286b445f91932a69dc",backward_ledger="347b764ae23ea09cc47d8c04283abb63850669a6",backward_patch=pin(frozen["BACKWARD_PATCH.json"]),generator=pin(Path(__file__).read_bytes()),all4696_other_parent_bodies_unchanged=True,all_Polynomial_bodies_unchanged=True,whole_inverses_to_both_complete_branches=True,native_qualification_inherited=False)
  for path,b in updates.items():profile["files"][path]=ident(b)
  profile["expected_native_sha256"]=None;profile["runtime_qualified"]=False;profile["full_pytorch_rewrite_complete"]=False
  for field in("original14_limits","toolchain","builder","stack_inspector","original_supervised_gate","source_roots"):
   need(profile[field]==parent["profile"][field]==common["profile"][field]==e["profile"][field],"complete original contract "+field)
  updates["PROFILE.json"]=enc(profile);data={**parent["data"],**updates}
  need(len(data)==113 and sum(data[k]!=parent["data"][k]for k in data)==6,"exact six changed roles /107 unchanged")
  for path,b in sorted(data.items()):put(a.output/"package"/path,b,stat.S_IMODE((root/"package"/path).stat().st_mode))
  line=next(x for x in pb.splitlines(keepends=True)if x.startswith(b"EXPECTED_PROFILE = "))
  newline=("EXPECTED_PROFILE = "+json.dumps(ident(data["PROFILE.json"]),separators=(",",":"))+"\n").encode()
  entry=C.one(pb,line,newline,"whole ENTRY profile binding");ast.parse(entry);put(a.output/"ENTRY.py",entry)
  N=module(entry,a.output/"ENTRY.py","_composed_final_entry");n=N.load(a.output/"package");need(n["data"]==data,"all113 output bytes reread")
  pmraw=take(root/"CLIENT16_MANIFEST.json",PARENT_CLIENT);pm=json.loads(pmraw);need(len(pm)==16,"fixed16 parent client")
  clientroot=root/"client/heptatorch";need({p.relative_to(clientroot).as_posix()for p in clientroot.rglob("*.py")}==set(pm),"all16 actual original client members")
  clients={path:take(clientroot/path,want)for path,want in pm.items()}
  em=json.loads(frozen["E985_CLIENT_MANIFEST.json"]);need(set(em)==set(pm),"both full16 client populations")
  addition=json.loads(frozen["CLIENT_ADDITION.json"]);oldtensor=clients["_tensor.py"];newtensor=frozen["E985_TENSOR.py"];block=addition["only_added_block"].encode()
  need(pin(oldtensor)==addition["before"]and pin(newtensor)==addition["after"],"whole before/after tensor bytes")
  need(newtensor.count(block)==1 and newtensor.replace(block,b"")==oldtensor,"complete sole tensor insertion inverse")
  need(ast.dump(ast.parse(newtensor.replace(block,b"")),include_attributes=False)==ast.dump(ast.parse(oldtensor),include_attributes=False),"all original Tensor AST preserved")
  old_scheduler=take(Path(q["old_scheduler"]),em["optim/lr_scheduler.py"])
  eclients={**clients,"_tensor.py":newtensor,"optim/lr_scheduler.py":old_scheduler}
  need(all(pin(b)==em[path]for path,b in eclients.items()),"all16 original e985 client hashes")
  newclient={**clients,"_tensor.py":newtensor}
  for path,b in newclient.items():
   ast.parse(b);put(a.output/"client/heptatorch"/path,b)
  need(all(newclient[path]==clients[path]for path in clients if path!="_tensor.py"),"all15 parent client files retained")
  need(newclient["optim/lr_scheduler.py"]==clients["optim/lr_scheduler.py"],"whole PolynomialLR client retained")
  client_reverse={**newclient,"_tensor.py":oldtensor};need(client_reverse==clients,"entire client16 inverse to3bd")
  client_reverse={**newclient,"optim/lr_scheduler.py":old_scheduler};need(client_reverse==eclients,"entire client16 inverse toe985")
  cm={path:pin(b)for path,b in sorted(newclient.items())};put(a.output/"CLIENT16_MANIFEST.json",enc(cm))
  paths=[path for path in data if "/units/"in path and path.endswith(".hepta")]
  need(len(paths)==64,"all64 source unit members")
  changed_unit_paths={x["path"]for x in units};need(sum(data[p]!=parent["data"][p]for p in paths)==3 and all(data[p]==parent["data"][p]for p in paths if p not in changed_unit_paths),"all61 other complete units unchanged")
  unit_rows=[dict(path=p,common=pin(common["data"][p]),parent=pin(parent["data"][p]),backward=pin(e_data[p]),composed=pin(data[p]),parent_unchanged=data[p]==parent["data"][p])for p in sorted(paths)]
  function_rows=[dict(name=name,parent=pin(fsp[name])if name in fsp else None,composed=pin(body),parent_unchanged=name in fsp and body==fsp[name])for name,body in fs.items()]
  relation=dict(schema="heptatorch.polynomial-rankn-backward.complete-source-client-inverses.v1",whole_runtime=dict(common=pin(common["data"][RT]),parent=pin(parent["data"][RT]),backward=pin(eruntime),composed=pin(runtime),complete_inverse_to_parent=True,complete_inverse_to_backward=True),whole_original_patch=patch,complete_changed_units=units,all64_unit_rows=unit_rows,all_function_rows=function_rows,complete_roles=[dict(path=p,before=parent["data"][p].decode(),after=data[p].decode())for p in(manifest_path,"PROFILE.json")],ENTRY=dict(before=pb.decode(),after=entry.decode(),old_line=line.decode(),new_line=newline.decode()),client=dict(parent_manifest=pm,backward_manifest=em,candidate_manifest=cm,complete_tensor_before=oldtensor.decode(),complete_tensor_after=newtensor.decode(),only_tensor_added_block=block.decode(),complete_scheduler_parent_and_retained=clients["optim/lr_scheduler.py"].decode(),complete_e985_scheduler=old_scheduler.decode(),whole_inverse_to_both_client16=True,all15_parent_files_unchanged=True),historical_e985_restore=[dict(path=p,content=pin(b))for p,b in sorted(e_data.items())],all4698_original_ABI_unchanged=True,all_original14_limits_unchanged=True,source_counts=counts)
  rb=enc(relation);put(a.output/"COMPLETE_SOURCE_CLIENT_RELATION.json",rb);zb=zlib.compress(rb,9);put(a.output/"COMPLETE_SOURCE_CLIENT_RELATION.json.zlib",zb)
  for obj,cx in((P,parent),(A,common),(E,e),(N,n)):obj.recheck(cx)
  for path,(b,v,want)in watched.items():after,av=bound(Path(path),want);need(after==b and av==v,"all full source/control/client original inputs unchanged")
  need(a.request.read_bytes()==qr,"whole immutable request unchanged")
  used=time.process_time()-cpu;wall=time.monotonic()-start;need(used<=60 and wall<=90,"actual original construction resources")
  report.update(status="PASS_DETERMINISTIC_COMPLETE113_CLIENT16_COMPOSITION_ONLY",runtime=pin(runtime),PROFILE=pin(data["PROFILE.json"]),ENTRY=pin(entry),CLIENT16_MANIFEST=pin(enc(cm)),source_counts=counts,complete_relation=pin(rb),complete_relation_zlib=pin(zb),complete_parent_and_e985_inverses=True,complete_client16_both_inverses=True,all14_limits=profile["original14_limits"],all64_unit_rows=unit_rows,all_parent_inputs_after_equal=True,parent_input_versions={p:[str(x)for x in v]for p,v in parent["versions"].items()},candidate_input_versions={p:[str(x)for x in v]for p,v in n["versions"].items()},CPU_seconds=used,wall_seconds=wall)
 except BaseException:report.update(status="FAIL_COMPOSITION_ONLY",error=traceback.format_exc(),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 signal.alarm(0);put(a.output/"REPORT.json",enc(report));print(json.dumps({k:report.get(k)for k in("status","runtime","PROFILE","ENTRY","CLIENT16_MANIFEST","source_counts","complete_relation","CPU_seconds","wall_seconds","error")},sort_keys=True),flush=True)
 return int(report["status"]!="PASS_DETERMINISTIC_COMPLETE113_CLIENT16_COMPOSITION_ONLY")
if __name__=="__main__":raise SystemExit(main())
