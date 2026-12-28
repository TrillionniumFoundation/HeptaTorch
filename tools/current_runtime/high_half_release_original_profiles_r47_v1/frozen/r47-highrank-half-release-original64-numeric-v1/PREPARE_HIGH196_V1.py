import ast,gc,hashlib,io,json,os,stat,subprocess,sys,time,traceback
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(v.is_symlink()for v in(p,*p.parents)),str(p)
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1,str(p);b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),str(p)
 assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 return b
def put(p,x):
 p=Path(p);b=x if isinstance(x,bytes)else enc(x);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def defn(b,n):
 z=[x for x in ast.parse(b).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))and x.name==n];assert len(z)==1,n
 x=z[0];return b"".join(b.splitlines(keepends=True)[x.lineno-1:x.end_lineno])
def invert(v):
 s=v["whole_before_utf8"]
 for e in v["exact_edits"]:
  count=e.get("count",1);assert s.count(e["before"])==count;s=s.replace(e["before"],e["after"])
 assert s==v["whole_after_utf8"]
 for e in reversed(v["exact_edits"]):
  count=e.get("count",1);assert s.count(e["after"])==count;s=s.replace(e["after"],e["before"])
 assert s==v["whole_before_utf8"];return True
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
 pe=json.loads(sys.argv[1]);packet=json.loads(read(pe));N=Path(packet["output"]);D=Path(packet["controls_directory"]);OP=Path(packet["operator_directory"])
 N.mkdir(parents=True,exist_ok=False);R=dict(schema="r47.high-half-release.original196-preparation.v1",status="RUNNING",packet=pe,native_executed=False,compiler_executed=False,Torch_executed=False,old_native_qualification_inherited=False,started_time_ns=time.time_ns())
 try:
  for e in [packet["cold_receipt"],*packet["prior318_receipts"]]:
   r=json.loads(read(e));assert r["exit_code"]==0 and r["output_complete"]is True and not r["supervisor_timeout"]and r["error"]is None
  assert pin(Path(sys.executable).read_bytes())=={k:packet["python"][k]for k in("bytes","sha256")}
  written={}
  for path,row in packet["files"].items():
   b=row["whole_utf8"].encode();assert pin(b)=={k:row[k]for k in("bytes","sha256")}
   if path.endswith(".py"):ast.parse(b,filename=path);compile(b,path,"exec")
   written[path]=put(path,b)
  current=read(packet["new_worker"]);previous=read(packet["parent_worker"]);iv=json.loads(read(packet["new_inverse"]));assert invert(iv)
  assert iv["whole_after_utf8"].encode()==current
  for n,p in iv["original_functions"].items():
   a=defn(iv["whole_before_utf8"].encode(),n);b=defn(current,n);assert a==b and pin(a)==p
  vi=json.loads(Path(D/"COMPLETE_BINDING_FORWARD_INVERSE.json").read_bytes());assert invert(vi)
  for n,v in json.loads(Path(OP/"COMPLETE_OPERATOR_FORWARD_INVERSE.json").read_bytes())["files"].items():assert invert(v)
  run=Path(OP/"RUN_LOCAL_TASK.py").read_text();entry=Path(OP/"LOCAL_TASK_STAGE_ENTRY.py").read_bytes();verifier=Path(OP/"OPERATOR_RECORDS.py").read_bytes()
  for label,p in(("entry_pin",pin(entry)),("verifier_pin",pin(verifier))):
   trees=ast.parse(run);matches=[x.value for x in ast.walk(trees)if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id==label for t in x.targets)]
   assert len(matches)==1 and ast.literal_eval(matches[0])==p
  oldq=json.loads(read(packet["frozen_request"]));rows=packet["original_execution"]["read_rebindings"]
  def oldread(e):
   row=rows.get(e["path"])
   if row is not None:
    assert row["original"]=={k:e[k]for k in("path","bytes","sha256")}
    assert {k:row["current"][k]for k in("bytes","sha256")}==pin(read(row["current"]))
    return read(row["current"])
   return read(e)
  plan=json.loads(oldread(oldq["plan"]));ref=json.loads(oldread(oldq["reference"]))
  reference=json.loads(oldread(ref["observations"]));fixed=json.loads(read(packet["population"]))
  assert ref["status"]=="PASS_FIXED_TORCH_CAST_AUTOGRAD_OBSERVATIONS_ONLY"and len(ref["eleven_checks"])==11 and all(ref["eleven_checks"].values())
  assert len(reference)==len(plan["cases"])==3043 and [x["case_id"]for x in reference]==[x["id"]for x in plan["cases"]]==list(range(3043))
  cases=[x for x in plan["cases"]if x["source"]in("float16","bfloat16")and len(x["base_shape"])in(5,6)and x["requires_grad"]is True]
  ids=[x["id"]for x in cases];expected=[reference[i]for i in ids]
  assert len(cases)==196 and cases==fixed["cases"]and fixed["original_plan"]==oldq["plan"]
  assert fixed["selected_count"]==196 and fixed["original_count"]==3043 and fixed["no_reference_rerun"]is True
  selection=dict(schema="r47.original3043.fixed196-execution-selection.v1",original_population=packet["population"],parent_plan=oldq["plan"],parent_reference_report=oldq["reference"],reference_observations=ref["observations"],selection=fixed["selection"],original_case_ids=ids,selected_cases_identity=pin(enc(cases)),selected_reference_identity=pin(enc(expected)),selected_count=196,parent_count=3043,original_case_order_preserved=True,original_comparer_unchanged=True,original_functions_unchanged=True,reference_rerun=False,native_executed=False)
  sp=put(D/"ORIGINAL196_SELECTION.json",selection)
  projection=put(D/"ORIGINAL196_SELECTION_PROOF.json",dict(fixed_population=packet["population"],all_cases_equal_to_original_plan=True,all_expected_equal_to_original_reference=True,original_case_ids=ids,case_rows=[dict(case_id=c["id"],original_case=pin(enc(c)),original_expected=pin(enc(w)))for c,w in zip(cases,expected)],source_dtype_counts={n:sum(c["source"]==n for c in cases)for n in("float16","bfloat16")},rank_counts={str(n):sum(len(c["base_shape"])==n for c in cases)for n in(5,6)},actual_native=None))
  jobs=[];preflights=[]
  tail_marker=b"batch_size=128;expected_native_sessions="
  assert current.count(tail_marker)==1;prefix=current.split(tail_marker)[0];ast.parse(prefix)
  for role in("canonical","matching"):
   ex=dict(packet["original_execution"]);ex.update(schema="r47.high-half-release-original196-native-request.v1",client_kind=role,worker=packet["new_worker"],controller_inverse=packet["new_inverse"],current_binding=packet["binding"],endpoint=packet["endpoint"],original196_selection=sp,output=str(N/"native-v1"/role),purpose="Complete frozen original196 high-rank half/BF16 cases on new high-half release source and original65 native, "+role+" role; no inherited native qualification")
   qp=put(D/role/"REQUEST.json",ex);launch=dict(packet["launch_template"]);launch.update(executable=packet["python"]["path"],args=["-I","-S","-B",packet["new_worker"]["path"]],idempotency_key="r47-high-half-release-original196-"+role+"-v1",stdin=enc(ex).decode())
   lp=put(D/role/"LAUNCH.json",launch)
   qi=put(D/role/"COMPLETE_REQUEST_LAUNCH_INVERSE.json",dict(schema="r47.original196.request-launch-inverse.v1",original_execution=packet["original_execution"],whole_before_execution_utf8=enc(packet["original_execution"]).decode(),whole_after_execution_utf8=enc(ex).decode(),original_launch_template=packet["launch_template"],whole_after_launch_utf8=enc(launch).decode(),all_original_resources_unchanged=ex["original_resources"]==packet["original_execution"]["original_resources"],selected_population=sp,original_functions=iv["original_functions"],original_reference_authority=oldq["reference_authority"],original_comparer=oldq["strict_comparer"],actual_native=None))
   argv=["/usr/bin/python3","-I","-S","-B",packet["operator"]["path"],"--launch",lp["path"],"--launch-sha256",lp["sha256"],"--controller",packet["new_worker"]["path"],"--controller-sha256",packet["new_worker"]["sha256"],"--task-kind","native196","--unit","heptatorch-r47-high-half-release-original196-"+role+"-v1.service","--output",str(N/"operator-native-v1"/role),"--execute"]
   jobs.append(dict(role=role,request=qp,launch=lp,inverse=qi,argv=argv,actual_native=None))
   pre=dict(ex);pre["output"]=str(N/"preflight-output-v1"/role);pb=enc(pre)
   ppre=put(D/role/"PREFIX_PREFLIGHT_REQUEST.json",pb);stdin_before=sys.stdin
   try:
    sys.stdin=io.TextIOWrapper(io.BytesIO(pb),encoding="utf-8")
    env={"__name__":"_original196_readonly_prefix","__file__":packet["new_worker"]["path"]}
    exec(compile(prefix,packet["new_worker"]["path"]+"::readonly-complete-prefix","exec"),env)
    assert env["selected_cases"]==cases and env["selected_expected"]==expected and env["selected_ids"]==ids
    assert env["current_fact"]["new196_qualification"]is None and env["current_fact"]["native"]==json.loads(read(packet["endpoint"]))["native"]
    for e in list(env["watched"].values()):env["read"](e)
    pp=put(N/"preflight-output-v1"/role/"PREFIX_READBACK.json",dict(status="PASS_COMPLETE_ORIGINAL196_PREFIX_ONLY",request=ppre,whole_prefix=pin(prefix),original14functions=iv["original_functions"],selected_population=sp,cases=196,all_watched_inputs=env["watched"],binding=env["current_binding_record"],native_executed=False,compiler_executed=False,Torch_executed=False))
    preflights.append(pp)
   finally:sys.stdin=stdin_before
   env.clear();del env;gc.collect()
   prep_argv=argv[:-1];prep_argv[prep_argv.index("--output")+1]=str(N/"operator-prepare-v1"/role)
   so=N/("operator-prepare-"+role+".stdout");se=N/("operator-prepare-"+role+".stderr")
   with so.open("xb")as out,se.open("xb")as err:
    p=subprocess.run(prep_argv,stdin=subprocess.DEVNULL,stdout=out,stderr=err,cwd="/home/qq/HeptaTorch-work",env={"PYTHONHASHSEED":"0"},timeout=60)
   assert p.returncode==0 and not se.read_bytes()
   rr=json.loads((N/"operator-prepare-v1"/role/"FINAL_REPORT.json").read_bytes());assert rr["status"]=="PREPARED_ORIGINAL_TASK_NOT_EXECUTED"and rr["actual_receipt"]is None
   jobs[-1]["prepare_report"]=dict(path=str(N/"operator-prepare-v1"/role/"FINAL_REPORT.json"),**pin((N/"operator-prepare-v1"/role/"FINAL_REPORT.json").read_bytes()))
  for path,e in written.items():read(e)
  R.update(status="PASS_ORIGINAL196_CONTROLS_AND_FULL_PREFIX_ONLY",selected_population=sp,selection_proof=projection,original14functions_unchanged=True,controller=packet["new_worker"],controller_inverse=packet["new_inverse"],endpoint=packet["endpoint"],binding=packet["binding"],jobs=jobs,full_prefix_preflights=preflights,source=json.loads(read(packet["endpoint"]))["source_index"],native=json.loads(read(packet["endpoint"]))["native"],files=written,all_inputs_unchanged=True)
 except BaseException as e:R.update(status="FAIL_ORIGINAL196_PREPARATION",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
 R["finished_time_ns"]=time.time_ns();rp=put(N/"PREPARATION_REPORT.json",R);hp=put(N/"HANDOFF.json",dict(status=R["status"],report=rp,jobs=R.get("jobs"),native_executed=False,compiler_executed=False,Torch_executed=False))
 print(json.dumps(dict(status=R["status"],report=rp,handoff=hp),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_ORIGINAL196_CONTROLS_AND_FULL_PREFIX_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
