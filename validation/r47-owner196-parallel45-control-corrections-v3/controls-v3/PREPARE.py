"""Create-only preparation and static verification. Does not call any model."""
import ast,concurrent.futures,copy,hashlib,json,os,resource,signal,stat,sys,time,types
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def read(path,e=None):
 p=Path(path);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute source")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link regular input");raw=f.read();z=os.fstat(f.fileno())
 t=p.stat();need(all(getattr(a,k)==getattr(z,k)==getattr(t,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 if e is not None:need(pin(raw)=={k:e[k]for k in("bytes","sha256")},"whole input pin "+str(p))
 return raw
def put(path,raw):
 with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(read(path)==raw,"whole new output");return dict(path=str(path),**pin(raw))
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60)
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"exact Python mode")
 need(len(sys.argv)==3,"transport and sha");qr=read(sys.argv[1]);need(pin(qr)["sha256"]==sys.argv[2],"complete transport");Q=json.loads(qr)
 start=time.monotonic();cpu=time.process_time();oldroot=Path(Q["old_root"]);oldmanifest=read(Q["old_manifest"]["path"],Q["old_manifest"]);old=json.loads(oldmanifest)
 files={name:read(oldroot/name,e)for name,e in old["files"].items()}
 for name,e in Q["copies"].items():files[name]=read(e["path"],e)
 for name,e in Q["texts"].items():
  raw=e["whole_utf8"].encode();need(pin(raw)=={k:e[k]for k in("bytes","sha256")},"whole new frozen text");files[name]=raw
 s41=json.loads(files["SPEC41.original.json"]);S=copy.deepcopy(s41);guard=json.loads(files["GUARD_SPEC.json"]);tail=json.loads(files["FREE_TAIL_SPEC.json"])
 for name,e in {**guard["functions"],**tail["functions"]}.items():
  need(name not in S["functions"],"disjoint source refinements")
  S["functions"][name]=dict(before=dict(bytes=e["before"]["bytes"],sha256=e["before"]["sha256"],text=e["before"]["whole_utf8"]),after=dict(bytes=e["after"]["bytes"],sha256=e["after"]["sha256"],text=e["after"]["whole_utf8"]),exact_edits=[dict(before=x.get("before",x.get("before_utf8")),after=x.get("after",x.get("after_utf8")))for x in e["exact_edits"]],reason="Separately verified whole-HIA read/trap-preserving resource refinement; no original38 feature or three getter body is changed.")
 S["equivalent_resource_refinements"]=Q["source_declaration"];files["SPEC.json"]=enc(S)
 manifest=json.loads(Q["manifest"]["whole_utf8"]);need(pin(Q["manifest"]["whole_utf8"].encode())=={k:Q["manifest"][k]for k in("bytes","sha256")},"manifest pin")
 need(set(files)==set(manifest["files"]),"all original and added control membership")
 for name,raw in files.items():need(pin(raw)==manifest["files"][name],"exact final control "+name)
 out=Path(Q["output"]);need(not out.exists()and not any(p.is_symlink()for p in(out,*out.parents)),"fresh isolated control root");out.mkdir()
 jobs=list(files.items())+[("CONTROL_MANIFEST.json",Q["manifest"]["whole_utf8"].encode()),("CONTROL_MANIFEST_PARALLEL_INVERSE.json",Q["manifest_inverse"]["whole_utf8"].encode())]
 need(len({str(out/n)for n,_ in jobs})==len(jobs),"unique independent new outputs")
 with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
  futures=[pool.submit(put,out/name,raw)for name,raw in jobs];written=[f.result()for f in futures]
 syntax=[]
 for name,raw in jobs:
  if name.endswith(".py"):tree=ast.parse(raw,filename=name);compile(tree,name,"exec");syntax.append(dict(file=name,**pin(raw)))
 V=types.ModuleType("_owner_parallel_static");exec(compile(files["VERIFY_PARALLEL.py"],"VERIFY_PARALLEL.py","exec"),V.__dict__)
 FV=types.ModuleType("_factory_metadata_static");exec(compile(files["VERIFY_FACTORY_METADATA.py"],"VERIFY_FACTORY_METADATA.py","exec"),FV.__dict__)
 parallel_model,factory_static=FV.restore(files["OWNER_MODEL.py"],files["OWNER_FACTORY_METADATA_INVERSE.json"])
 proof=V.verify(files["OWNER_MODEL.line.original.py"],parallel_model,files["OWNER_MODEL_PARALLEL_INVERSE.json"],files["PHASE_DEPENDENCY_AUDIT.json"],files["OWNER_PHASE_SCHEDULER.py"])
 proof=dict(proof,actual_model=pin(files["OWNER_MODEL.py"]),factory_metadata_projection=factory_static)
 need(proof["status"]=="PASS_WHOLE_CONTROL_INVERSE_AND_ORIGINAL42_BODY_AST","complete static original42 proof")
 inverses={}
 for name in("OWNER_MODEL_PARALLEL_INVERSE.json","MODEL_CONTROLLER_PARALLEL_INVERSE.json"):
  I=json.loads(files[name]);text=I["before"]["whole_utf8"]
  for e in I["edits"]:
   at=e["offset"];need(text[at:at+len(e["before_utf8"])]==e["before_utf8"],"complete control forward");text=text[:at]+e["after_utf8"]+text[at+len(e["before_utf8"]):]
  need(text==I["after"]["whole_utf8"],"whole control after")
  for e in reversed(I["edits"]):
   at=e["offset"];need(text[at:at+len(e["after_utf8"])]==e["after_utf8"],"complete control inverse");text=text[:at]+e["before_utf8"]+text[at+len(e["after_utf8"]):]
  need(text==I["before"]["whole_utf8"],"whole control before");inverses[name]=dict(edits=len(I["edits"]),full_inverse=True)
 I=json.loads(files["MODEL_CONTROLLER_V1_V2_INVERSE.json"]);text=I["before"]["whole_utf8"]
 for e in I["edits"]:
  at=e["offset"];need(text[at:at+len(e["before_utf8"])]==e["before_utf8"],"V1-V2 whole control forward");text=text[:at]+e["after_utf8"]+text[at+len(e["before_utf8"]):]
 need(text==json.loads(files["MODEL_CONTROLLER_V2_V3_INVERSE.json"])["before"]["whole_utf8"]and text==I["after"]["whole_utf8"],"V2 complete historical controller endpoint")
 for e in reversed(I["edits"]):
  at=e["offset"];need(text[at:at+len(e["after_utf8"])]==e["after_utf8"],"V2-V1 whole control inverse");text=text[:at]+e["before_utf8"]+text[at+len(e["after_utf8"]):]
 need(text==I["before"]["whole_utf8"],"whole original failed controller retained")
 J=json.loads(files["MODEL_CONTROLLER_V2_V3_INVERSE.json"]);text=J["before"]["whole_utf8"]
 for e in J["edits"]:
  at=e["offset"];need(text[at:at+len(e["before_utf8"])]==e["before_utf8"],"V2-V3 whole control forward");text=text[:at]+e["after_utf8"]+text[at+len(e["before_utf8"]):]
 need(text.encode()==files["MODEL_CONTROLLER.py"]and text==J["after"]["whole_utf8"],"V3 actual controller complete endpoint")
 for e in reversed(J["edits"]):
  at=e["offset"];need(text[at:at+len(e["after_utf8"])]==e["after_utf8"],"V3-V2 whole control inverse");text=text[:at]+e["before_utf8"]+text[at+len(e["after_utf8"]):]
 need(text==J["before"]["whole_utf8"],"whole failed V2 control restored")
 inverses["MODEL_CONTROLLER_V2_V3_INVERSE.json"]=dict(edits=len(J["edits"]),full_inverse=True)
 # Execute only the actual controller's immutable input/source/AST prefix.
 # Stop before the model ModuleType construction; no model or HIA callable runs.
 controller=files["MODEL_CONTROLLER.py"];ct=ast.parse(controller);main=next(n for n in ct.body if isinstance(n,ast.FunctionDef)and n.name=="main")
 tr=next(n for n in main.body if isinstance(n,ast.Try));stop=next(i for i,n in enumerate(tr.body)if isinstance(n,ast.Assign)and any(isinstance(v,ast.Name)and v.id=="M"for v in n.targets))
 need(stop>1 and isinstance(tr.body[0],ast.Assign)and isinstance(tr.body[stop].value,ast.Call)and isinstance(tr.body[stop].value.func,ast.Attribute)and tr.body[stop].value.func.attr=="ModuleType","exact pre-model prefix boundary")
 C=types.ModuleType("_static_controller_prefix");exec(compile(controller,"MODEL_CONTROLLER.py","exec"),C.__dict__)
 C.__dict__.update(q=json.loads(files["REQUEST_OWNER.json"]),out=Path(json.loads(files["REQUEST_OWNER.json"])["output"]),R={})
 selected=ast.Module(body=tr.body[:stop],type_ignores=[]);ast.fix_missing_locations(selected);exec(compile(selected,"MODEL_CONTROLLER.py.static-prefix","exec"),C.__dict__)
 need(C.static["status"]=="PASS_WHOLE_CONTROL_INVERSE_AND_ORIGINAL42_BODY_AST"and C.logical==C.data["runtime"],"actual entire immutable prefix passed")
 inverses["MODEL_CONTROLLER_V1_V2_INVERSE.json"]=dict(edits=len(I["edits"]),full_inverse=True,actual_pre_model_prefix=True,static_prefix_stops_before_model_loading=True,source45_full_forward_inverse=True)
 # Build only the original factory context. Its exact cut excludes the first
 # original VM constructor/call; no Owner fixture or HIA instruction executes.
 FM=types.ModuleType("_factory_context_only");FM.__file__=str(out/"OWNER_MODEL.py");exec(compile(files["OWNER_MODEL.py"],FM.__file__,"exec"),FM.__dict__)
 ctx=FM.factory(C.data["runtime"],C.data["specification"],C.data["owner_model"],C.data["vm"],C.data["snapshot"],C.data["wire"])
 need(len(ctx["old"])==len(ctx["new"])==4459,"complete original factory dictionaries")
 full=json.loads(C.data["specification"])
 for name,e in full["functions"].items():need(ctx["new"][name]==e["after"]["text"]and ctx["old"][name]==e["before"]["text"],"complete45 source body in built factory "+name)
 fp=ctx["projection"]["resource_component_metadata_projection"];need(fp["whole_inverse"]is True and fp["original41_rows_unchanged"]is True and set(fp["functions"])=={"so_slot_lookup","so_storage_live","private_hold","so_audit_records"},"complete four-row factory metadata projection")
 factory_proof=put(Path(Q["factory_proof"]),enc(dict(schema="r47.owner196.preparation-factory-context-proof.v1",status="PASS_COMPLETE_FACTORY_CONTEXT_WITHOUT_HIA",model=pin(files["OWNER_MODEL.py"]),specification=pin(C.data["specification"]),factory_projection=ctx["projection"],interpreter_extension=ctx["interpreter_extension"],definitions=len(ctx["new"]),all45_HIA_bodies_exact=True,original_VM_verify_unchanged=True,dynamic_Owner_model_executed=False,HIA_executed=False)))
 for name,raw in jobs:need(read(out/name)==raw,"all new controls complete readback")
 request=json.loads(files["REQUEST_OWNER.json"])
 for e in request["inputs"].values():read(e["path"],e)
 need(request["timeout_seconds"]==180 and request["memory_max_bytes"]==2147483648 and request["parallel"]["max_workers"]==4,"unchanged total model resources")
 report=dict(schema="r47.owner196.parallel45-controls-preparation.v1",status="PASS_CREATE_ONLY_CONTROLS_AST_AND_COMPLETE42_RELATION",transport=pin(qr),controls=written,files_count=len(written),python_syntax=syntax,control_inverses=inverses,static_scheduling_proof=proof,all22_model_inputs_complete=True,factory_preparation=factory_proof,factory_context_constructed=True,model_executed=False,dynamic_Owner_model_executed=False,HIA_executed=False,native_executed=False,elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 R=put(Path(Q["report"]),enc(report));print(json.dumps(dict(status=report["status"],report=R,files_count=len(written),AST=len(syntax),elapsed_seconds=report["elapsed_seconds"],cpu_seconds=report["cpu_seconds"]),sort_keys=True),flush=True)
if __name__=="__main__":main()
