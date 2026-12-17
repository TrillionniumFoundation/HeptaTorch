from pathlib import Path
import hashlib,importlib.util,json,stat,sys,zipfile
R=Path(__file__).resolve().parent
BUILD=Path("/tmp/heptatorch-root-unified3124-r116-restored/paired-v2/native-first")
ARCHIVES=Path("/workspace/scratch/26f138161a0c/unified3124-r117-numeric257-results")
GROUPS={"numeric92":(92,None),"boundaries153":(153,"tanh-z0-boundaries"),"nonfinite12":(12,"tanh-nonfinite")}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1
 raw=p.read_bytes();b=p.lstat();assert all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"))
 return raw
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert len(sys.argv)==2 and sys.argv[1] in GROUPS
group=sys.argv[1];count,population=GROUPS[group]
inputs_raw=read(R/"inputs.json");inputs=json.loads(inputs_raw)
for row in inputs["files"]:assert pin(read(R/row["path"]))=={k:row[k] for k in ("bytes","sha256")}
process=R/"process.py";assert pin(read(process))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
spec=importlib.util.spec_from_file_location("unified3124_r117_original_process_"+group,process);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
source_pin=dict(bytes=10210578,sha256="e43c07e24033eac642b95c043127686161d50e1425f5044527e42da03f2baa9b")
native_pin=dict(bytes=11694080,sha256="54f69c0944a54001caed0979463f6411fd5316239b62f277e5e4b1ea934cd08b")
assert pin(read(BUILD/"runtime.hepta"))==source_pin and pin(read(BUILD/"heptatorch"))==native_pin
out=R/"runs"/group;out.mkdir(parents=True,exist_ok=False)
argv=[sys.executable,"-I","-S","-B",str(R/"source/f64_unary_numeric92_v1/native.py"),"--build",str(BUILD),"--identity",str(R/"identity.json"),"--reference",str(R/"reference"/(group+".json")),"--support",str(R/"source/f64_clone_input_matmul54_native_v1"),"--output",str(out/"execution")]
if population:argv+=["--population",str(R/"source/f64_unary_numeric92_v1"/population)]
save(out/"request.json",dict(argv=argv,full_population=count,diagnostic_limit=None,source_manifest=pin(inputs_raw),source=source_pin,native=native_pin,original_comparison_unchanged=True,actual_Torch_reexecuted=False))
logs=out/"process";logs.mkdir();receipt=P.execute(argv,logs,7200,cwd=R,mirror_stderr=True);save(out/"terminal.json",receipt)
assert receipt["started"] and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not receipt["forced_cleanup"] and not any(receipt.get(k) for k in ("timed_out","execution_error","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
for row in inputs["files"]:assert pin(read(R/row["path"]))=={k:row[k] for k in ("bytes","sha256")}
assert read(R/"inputs.json")==inputs_raw and pin(read(BUILD/"runtime.hepta"))==source_pin and pin(read(BUILD/"heptatorch"))==native_pin
summary=dict(group=group,process_exit_code=receipt["exit_code"],all_inputs_unchanged=True,original_comparison_unchanged=True,actual_Torch_reexecuted=False)
report_path=out/"execution/report.json"
if report_path.exists():
 report_raw=read(report_path);report=json.loads(report_raw)
 assert report["full_scope"]==count and report["cases"]==count and not report["diagnostic_prefix"] and report["source"]==source_pin and report["native"]==native_pin
 summary.update({k:report[k] for k in ("status","cases","failed","frames","complete_owner_endpoints")});summary["report"]=pin(report_raw)
else:summary.update(status="NO_COMPLETE_REPORT",cases=None)
save(out/"summary.json",summary)
archive=ARCHIVES/(group+"-complete-originals.zip");members=[]
with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=True) as z:
 for p in sorted(out.rglob("*")):
  assert not p.is_symlink()
  if p.is_file():
   raw=read(p);name=p.relative_to(out).as_posix();mode=stat.S_IMODE(p.stat().st_mode);info=zipfile.ZipInfo(name);info.create_system=3;info.external_attr=(stat.S_IFREG|mode)<<16;info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9);members.append(dict(path=name,mode=mode,**pin(raw)))
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None and len(z.infolist())==len(members) and set(z.namelist())=={x["path"] for x in members}
 for row in members:assert pin(z.read(row["path"]))=={k:row[k] for k in ("bytes","sha256")} and stat.S_IMODE(z.getinfo(row["path"]).external_attr>>16)==row["mode"]
manifest=dict(status="PASS_COMPLETE_RAW_CAPTURE",files=len(members),original_bytes=sum(x["bytes"] for x in members),archive=dict(path=str(archive),**pin(read(archive))),members=members,all_CRC_SHA256_modes_verified=True)
save(ARCHIVES/(group+"-complete-originals.members.json"),manifest)
print(json.dumps(dict(summary=summary,archive={k:v for k,v in manifest.items() if k!="members"}),sort_keys=True),flush=True)
raise SystemExit(receipt["exit_code"])
