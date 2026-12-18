from pathlib import Path
import gzip,hashlib,importlib.util,json,os,re,signal,stat,struct,subprocess,sys,time,traceback
C=json.loads(sys.stdin.read());os.umask(0o022);R=Path(C["root"]);R.mkdir(exist_ok=False)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1
 raw=p.read_bytes();b=p.lstat();assert all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"));return raw
def save(path,value):
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def module(path,name):
 sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
(R/"controller.py").write_text(C.pop("controller_code"));profile_raw=C.pop("profile").encode();assert pin(profile_raw)==C["profile_pin"];(R/"fixed-stack-profile.json").write_bytes(profile_raw);save(R/"request.json",C)
profile=json.loads(profile_raw);assert profile["unchanged_per_unit_limits"]["highest_ssa_slot"]==2047
inputs={}
def bind(path,expected=None):
 p=Path(path);raw=read(p);identity=pin(raw)
 if expected is not None:assert identity["sha256"]==expected
 assert str(p) not in inputs or inputs[str(p)]==identity;inputs[str(p)]=identity;return raw
Bpath=Path(C["builder"]);Ipath=Path(C["inspector"]);bind(Bpath,C["builder_pin"]);bind(Ipath,C["inspector_pin"])
B=module(Bpath,"original_canonical_parser");I=module(Ipath,"original_stack_inspector")
manifest_raw=bind(C["manifest"],C["manifest_pin"]);manifest=json.loads(manifest_raw)
source,units,summary=B.check_sources(manifest,Path(C["source_root"]),bind)
assert summary["functions"]==3335 and len(units)==29
compiler=Path(C["compiler"]);bind(compiler,profile["compiler"]["executable_sha256"])
native_root=Path(C["native_build"]);build_raw=bind(native_root/"build.json",C["build_pin"]);build=json.loads(build_raw);assert build["manifest_sha256"]==pin(manifest_raw)["sha256"]
rows=[];mismatches=[];views=[]
name_pattern=rb"([A-Za-z_][A-Za-z_0-9]*):[A-Za-z_][A-Za-z_0-9]*"
for (entry,raw,parsed),receipt in zip(units,build["units"]):
 assert entry["name"]==receipt["name"] and entry["sha256"]==receipt["source_sha256"]
 obj=bind(native_root/(entry["name"]+".o"),entry["expected_object_sha256"])
 view=I.inspect(raw,obj);views.append(view)
 for record in view["records"]:
  slot=struct.unpack_from("<Q",obj,record["stack_record_offset"]+48)[0]
  if record["imported"]:assert slot==0;continue
  name=record["name"];body=parsed["definitions"][name];all_names=re.findall(name_pattern,body);names=set(all_names)
  predicted=max(0,len(names)-1)
  row=dict(unit=entry["name"],function=name,source=pin(body),unique_typed_names=len(names),declarations=len(all_names),underscore_present=b"_" in names,predicted_highest_slot=predicted,actual_highest_slot=slot,actual_frame=record["decoded_frame"],predicted_frame=(predicted+2)*16+576)
  rows.append(row)
  if predicted!=slot:mismatches.append(row)
budget=I.longest(views);assert budget["maximum_path_bytes"]<=B.LIMITS["stack_path_bytes"]
rows_raw=(json.dumps(rows,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode();packed=gzip.compress(rows_raw,mtime=0);(R/"all-function-slot-model.json.gz").write_bytes(packed);assert gzip.decompress(packed)==rows_raw
save(R/"model-mismatches.json",mismatches)
cases=[]
for n in (2046,2047,2048):
 d=R/("boundary-"+str(n));d.mkdir()
 lines=["hia-asm.v1 hepta.hia.program.v8 slot_boundary_"+str(n),"exports(chain)","fn chain(seed:u64) -> (u64) effects() entry(start)","block start(seed:u64)"]
 previous="seed"
 for i in range(n):
  name="v"+str(i);lines.append("  "+name+":u64 = int.add.wrap("+previous+",seed)");previous=name
 lines.extend(["  ret("+previous+")","end"]);raw=("\n".join(lines)+"\n").encode()
 assert len(set(re.findall(name_pattern,B.parse_source(raw,unit=True)["definitions"]["chain"])))-1==n
 (d/"input.hepta").write_bytes(raw);save(d/"request.json",dict(argv=[str(compiler)],cwd=str(d),timeout_seconds=120,input=pin(raw),expected_success=n<=2047))
 start=time.monotonic();p=subprocess.Popen([str(compiler)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=d,env={"PATH":""},start_new_session=True)
 timed_out=False
 try:out,err=p.communicate(raw,timeout=120)
 except subprocess.TimeoutExpired:
  timed_out=True;os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate()
 (d/"compiler.stdout").write_bytes(out);(d/"compiler.stderr").write_bytes(err)
 t=dict(pid=p.pid,exit_code=p.returncode,elapsed_seconds=time.monotonic()-start,timed_out=timed_out,stdout_EOF=True,stderr_EOF=True,input=pin(raw),stdout=pin(out),stderr=pin(err))
 save(d/"terminal.json",t)
 case=dict(highest_ssa_slot=n,complete_source=pin(raw),terminal=t,expected_success=n<=2047)
 if p.returncode==0:
  v=I.inspect(raw,out);assert len(v["records"])==1 and not v["records"][0]["imported"]
  slot=struct.unpack_from("<Q",out,v["records"][0]["stack_record_offset"]+48)[0];frame=v["records"][0]["decoded_frame"]
  case.update(actual_highest_slot=slot,actual_frame=frame)
  assert slot==n and frame==(n+2)*16+576
 case["expectation_met"]=not timed_out and err==b"" and ((p.returncode==0) if n<=2047 else (p.returncode==2 and out==b""))
 cases.append(case);print(json.dumps(dict(boundary=n,exit_code=p.returncode,output_bytes=len(out),expectation_met=case["expectation_met"])),flush=True)
for path,want in inputs.items():assert pin(read(path))==want
status="PASS_CURRENT_COMPLETE_SLOT_MODEL_AND_ACTUAL_BOUNDARIES" if not mismatches and all(c["expectation_met"] for c in cases) else "FAIL_SLOT_MODEL_OR_BOUNDARY"
report=dict(schema="heptatorch.native-ssa-slot-complete-diagnostic.r139.v1",status=status,compiler=pin(read(compiler)),fixed_primary_profile=C["profile_pin"],highest_ssa_slot_limit=2047,source=pin(source),units=len(units),defined_functions=len(rows),all_actual_import_records_verified=True,mismatches=len(mismatches),maximum_actual_slot=max(r["actual_highest_slot"] for r in rows),maximum_source_predicted_slot=max(r["predicted_highest_slot"] for r in rows),complete_all_function_rows=pin(rows_raw),complete_rows_gzip=pin(packed),actual_boundary_cases=cases,native_stack=budget["maximum_path_bytes"],all_inputs_unchanged=True,inputs=inputs,application_workloads_executed=False,full_pytorch_rewrite_complete=False)
save(R/"report.json",report);print(json.dumps({k:report[k] for k in ("status","defined_functions","mismatches","maximum_actual_slot","maximum_source_predicted_slot")}),flush=True);raise SystemExit(int(status!="PASS_CURRENT_COMPLETE_SLOT_MODEL_AND_ACTUAL_BOUNDARIES"))
