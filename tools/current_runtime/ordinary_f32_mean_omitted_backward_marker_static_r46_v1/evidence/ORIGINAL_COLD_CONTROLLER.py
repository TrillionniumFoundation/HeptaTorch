import contextlib,hashlib,io,json,os,stat,sys,traceback,types
from pathlib import Path
qraw=sys.stdin.buffer.read();q=json.loads(qraw);out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False);expected_child=out/"cold";seen=[];inputs={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p);inputs[str(p)]=pin(b);return b
def put(n,b):
 p=out/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 return dict(path=str(p),**pin(b))
def audit(ev,a):
 if ev=="subprocess.Popen":
  exe,argv,cwd,env=a;name="stack-module-compiler"if len(seen)<64 else"stack-linker-session";expected=str(expected_child/"toolchain"/name)
  assert len(seen)<65 and exe==expected and argv==[expected]and str(cwd)==str(expected_child)and env=={"PATH":""}
  seen.append(dict(executable=exe,argv=argv,cwd=str(cwd),env=env))
 elif ev.startswith(("socket.","os.exec","os.spawn"))or ev in("os.system","os.fork","os.forkpty"):raise AssertionError(ev)
 if ev=="open":
  p,m,f=a;w=isinstance(m,str)and any(c in m for c in"wax+")or isinstance(f,int)and f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)
  if w:
   if isinstance(p,int):assert p>=3 and stat.S_ISFIFO(os.fstat(p).st_mode)
   else:assert isinstance(p,(str,bytes,os.PathLike))and Path(os.fsdecode(p)).absolute().is_relative_to(out)
 if ev in("os.mkdir","os.remove","os.rmdir","os.rename","os.chmod"):
  assert Path(os.fsdecode(a[0])).absolute().is_relative_to(out)
  if ev=="os.rename":assert Path(os.fsdecode(a[1])).absolute().is_relative_to(out)
sys.addaudithook(audit)
try:
 cp=put("CONTROLLER.py",q["program"].encode());qp=put("REQUEST.json",qraw);ix=json.loads(read(q["source_index"]));base=json.loads(read(q["object_reference_report"]))
 old_qraw=read(q["original_input_request"]);old_q=json.loads(old_qraw);old_c=old_q["program"];rebuilt=old_c
 for e in q["controller_edits"]:
  assert e["count"]==1 and rebuilt.count(e["before"])==1 and rebuilt.index(e["before"])==e["before_position"];rebuilt=rebuilt.replace(e["before"],e["after"],1)
 assert rebuilt==q["program"]
 for e in reversed(q["controller_edits"]):
  assert rebuilt.count(e["after"])==1;rebuilt=rebuilt.replace(e["after"],e["before"],1)
 assert rebuilt==old_c
 cj=put("CONTROLLER_COMPLETE_FORWARD_REVERSE.json",enc(dict(whole_before=old_c,whole_after=q["program"],edits=q["controller_edits"],complete_reverse_equal=True)))
 qj=put("REQUEST_COMPLETE_FORWARD_REVERSE.json",enc(dict(whole_before_utf8=old_qraw.decode(),whole_after_utf8=qraw.decode(),fields=[dict(key=k,before_exists=k in old_q,before=old_q.get(k),after_exists=k in q,after=q.get(k))for k in sorted(set(old_q)|set(q))if old_q.get(k)!=q.get(k)or(k in old_q)!=(k in q)])))
 original_launch=json.loads(read(q["original_runtime_request"]))
 assert original_launch["args"]==["-I","-B","-S","-c",old_c]and original_launch["executable"]=="/usr/bin/python3"
 assert original_launch["timeout_seconds"]==600 and original_launch["memory_max_bytes"]==4294967296 and original_launch["cpu_quota_percent"]is None and original_launch["env"]=={}and original_launch["nice"]==0 and original_launch["cwd"]is None
 put("ORIGINAL_RESOURCE_AND_EXACT_REUSE.json",enc(dict(original_runtime_request=q["original_runtime_request"],new_outer=dict(timeout_seconds=600,memory_max_bytes=4294967296,cpu_quota_percent=None,cwd=None,env={},nice=0),new_children=dict(count=65,compiler=64,linker=1,timeout_seconds_each=120),original_builder_whole_bytes_preserved=True)))
 parent=json.loads(read(old_q["source_index"]));H=json.loads(read(q["static_handoff"]));R=json.loads(read(H["report"]));inverse=json.loads(read(H["inverse"]))
 assert H["status"]==R["status"]=="PASS_ISOLATED_OMITTED_MEAN_MARKER_STATIC_REPAIR"and H["index"]==q["source_index"]
 assert R["after_counts"]==dict(functions=4415,blocks=44788,instructions=209988)and R["external_calls"]==24227
 for key in("transform","verifier","proof","scope"):read(H[key])
 keys=set(ix["source82"]);assert keys==set(parent["source82"])==set(inverse["after_source82"])==set(inverse["before_source82"])
 changed=set()
 for key in sorted(keys):
  a=read(parent["source82"][key]);b=read(ix["source82"][key]);assert pin(a)==inverse["before_source82"][key]and pin(b)==inverse["after_source82"][key]
  if a!=b:changed.add(key)
 assert changed=={"tools/current_runtime/source/runtime.hepta","tools/current_runtime/source/manifest.json","tools/current_runtime/source/units/scan3920v1_02.hepta"}
 assert set(ix["client14"])==set(parent["client14"])and len(ix["client14"])==14
 for key in sorted(ix["client14"]):
  assert read(ix["client14"][key])==read(parent["client14"][key]);assert pin(read(ix["client14"][key]))==inverse["client14_after"][key]==inverse["client14_before"][key]
 owner_key="tools/current_runtime/source/units/scan3920v1_02.hepta"
 assert read(H["before_owner"])==read(parent["source82"][owner_key])and read(H["after_owner"])==read(ix["source82"][owner_key])
 assert q["changed_owner"]=="scan3920v1_02"and q["limits"]==old_q["limits"]==R["limits"]
 assert q["compiler"]==old_q["compiler"]and q["linker"]==old_q["linker"]
 assert q["builder"]==ix["source82"]["tools/current_runtime/build.py"]and read(q["builder"])==read(old_q["builder"])
 assert len(ix["source82"])==82 and len(ix["client14"])==14
 for e in list(ix["source82"].values())+list(ix["client14"].values()):read(e)
 br=read(q["builder"]);M=types.ModuleType("original_complete_build");M.__file__=q["builder"]["path"];exec(compile(br,M.__file__,"exec"),M.__dict__)
 assert M.LIMITS==q["limits"] and M.COMPILER==q["compiler"]["sha256"]and M.LINKER==q["linker"]["sha256"]
 read(q["compiler"]);read(q["linker"]);mf=ix["source82"]["tools/current_runtime/source/manifest.json"]
 argv=["--manifest",mf["path"],"--source-root",str(Path(mf["path"]).parent),"--compiler",q["compiler"]["path"],"--linker",q["linker"]["path"],"--output",str(expected_child)]
 put("ORIGINAL_BUILDER_ARGV.json",enc(argv));stdout=io.StringIO();stderr=io.StringIO()
 with contextlib.redirect_stdout(stdout),contextlib.redirect_stderr(stderr):result=M.main(argv)
 put("original-builder.stdout",stdout.getvalue().encode());put("original-builder.stderr",stderr.getvalue().encode())
 assert result==0 and not stderr.getvalue(),"original main failed"
 report_raw=(expected_child/"build.json").read_bytes();r=json.loads(report_raw)
 assert r["status"]=="PASS_NATIVE_BUILD_ONLY"and r["objects_reused"]is False and len(r["units"])==64 and len(r["processes"])==len(seen)==65
 assert r["all_inputs_unchanged"]and r["functions"]==r["complete_core_bodies_matched"]==4415 and r["units_planned"]==64 and r["blocks"]==44788 and r["instructions"]==209988
 original={x["name"]:x for x in base["units"]};assert len(original)==64 and set(original)=={x["name"]for x in r["units"]};unchanged=[];changed_unit=None
 for unit in r["units"]:
  old=original[unit["name"]];source_key="tools/current_runtime/source/units/"+unit["name"]+".hepta"
  assert unit["source_sha256"]==ix["source82"][source_key]["sha256"]and old["source"]["sha256"]==parent["source82"][source_key]["sha256"]
  if unit["name"]==q["changed_owner"]:
   assert changed_unit is None;changed_unit=dict(before=old,after=unit)
  else:
   assert unit["source_sha256"]==old["source"]["sha256"]and unit["object_sha256"]==old["object"]["sha256"]and unit["object_bytes"]==old["object"]["bytes"];unchanged.append(unit["name"])
 assert len(unchanged)==63 and changed_unit is not None
 for p in r["processes"]:assert p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0
 image=(expected_child/"heptatorch").read_bytes()
 assert r["native_sha256"]==pin(image)["sha256"]and r["native_bytes"]==len(image)and r["limits"]==q["limits"]
 assert r["stack"]["maximum_path_bytes"]<=q["limits"]["stack_path_bytes"]and len(image)<=q["limits"]["image_bytes"]
 for p,e in inputs.items():assert pin(Path(p).read_bytes())==e
 rp=put("REPORT.json",enc(dict(status="PASS_ORIGINAL_COMPLETE64_COLD_BUILD_MEAN_MARKER_REPAIR",source_index=q["source_index"],static_handoff=q["static_handoff"],original_builder=q["builder"],controller=cp,request=qp,controller_whole_inverse=cj,request_whole_inverse=qj,original_build_report=dict(path=str(expected_child/"build.json"),**pin(report_raw)),native=dict(path=str(expected_child/"heptatorch"),**pin(image)),objects_reused=False,new_compiler_processes=64,new_linker_processes=1,all63_unchanged_object_identities_match_reference=True,changed_owner_actual_object=changed_unit,unchanged_owner_names=unchanged,reference=q["object_reference_report"],old_reference_native=base["native"],old_reference_stack=base["stack"],all82_source_and14_client_identities_unchanged=True,original14_limits=M.LIMITS,stack=r["stack"],actual_child_requests=seen,inputs=put("ALL_INPUTS.json",enc(inputs)),SOURCE_historical_admission=None,native_behavior_executed=False,whole_PyTorch_rewrite_complete=False)))
 print(json.dumps(dict(status="PASS_ORIGINAL_COMPLETE64_COLD_BUILD_MEAN_MARKER_REPAIR",report=rp,native=dict(path=str(expected_child/"heptatorch"),**pin(image)),compiler_processes=64,linker_processes=1),sort_keys=True),flush=True)
except BaseException:
 put("FAILURE.txt",traceback.format_exc().encode());put("FAILED_INPUTS.json",enc(inputs));raise
