import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-joint3836-retain800-native-H-v1");SOURCE_ROOT=Path("/tmp/HeptaTorch-joint-scalar67-ad3836-source-H-v1/source");BASE=Path("/tmp/HeptaTorch-primary-offline-recovery-v1/shared/build-basis")
PROJECTION=Path("/tmp/HeptaTorch-original35-projection-retain800-H-v1/source-package");CANONICAL=Path("/tmp/HeptaTorch-original35-common3700-full-profile-H-v3/repository/tools/current_runtime/source/runtime.hepta")
BUNDLE={"bytes":110243,"sha256":"0bdcf79f50571fac21d330ae814725721ea9d3b33871d4f812f0f37272573b21"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,"whole create-only frozen file")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated execution")
os.umask(0o022);raw=sys.stdin.buffer.read();need(pin(raw)==BUNDLE,"entire frozen controller bundle")
obj=json.loads(raw);need(obj["schema"]=="heptatorch.joint3836.retain800-native-controller-bundle.v1"and len(obj["files"])==17,"closed17 native controller files")
need(not ROOT.exists()and not ROOT.is_symlink(),"new native namespace")
ROOT.mkdir();package=ROOT/"package";package.mkdir()
for row in obj["files"]:
 p=Path(row["path"]);need(len(p.parts)==1 and p.as_posix()==row["path"]and not p.is_absolute(),"complete fixed controller member")
 b=row["content"].encode();need(pin(b)=={k:row[k]for k in("bytes","sha256")},"whole controller source");save(package/p,b)
for name,older,record in [(n,"basis-"+n+".py",n+"-inverse.json")for n in("build","preflight","guard")]+[(n,"previous-"+n+"-v1.py",n+"-v1-to-v2-inverse.json")for n in("build","preflight","guard")]:
 before=(package/older).read_bytes();after=(package/(name+".py")).read_bytes();d=json.loads((package/record).read_bytes())
 need(pin(before)==d["original"]and pin(after)==d["derived"],"entire inverse pins")
 current=before
 for e in d["changes"]:
  a=e["before"].encode();b=e["after"].encode();need(current.count(a)==e["count"],"complete forward edit count");current=current.replace(a,b)
 need(current==after,"whole native controller forward")
 for e in reversed(d["changes"]):
  a=e["before"].encode();b=e["after"].encode();need(current.count(b)==e["count"],"complete reverse edit count");current=current.replace(b,a)
 need(current==before,"whole original native controller retained")
process=package/"basis-process.py";need(pin(process.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"original full supervisor")
spec=importlib.util.spec_from_file_location("joint3836_original_preflight_supervisor",process);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
control=ROOT/"preflight-control";control.mkdir()
argv=[sys.executable,"-I","-S","-B",str(package/"preflight.py"),"--source",str(SOURCE_ROOT/"aggregate.hepta"),"--base",str(BASE),"--output",str(ROOT/"preflight"),"--projection-package",str(PROJECTION),"--canonical-source",str(CANONICAL)]
save(control/"request-intent.json",(json.dumps(dict(argv=argv,cwd=str(ROOT),timeout_seconds=1200),sort_keys=True,indent=2)+"\n").encode())
receipt=P.execute(argv,control,1200,cwd=ROOT,mirror_stderr=False)
clean=bool(receipt["started"]and receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]and receipt["stderr_bytes"]==0 and not any(receipt.get(k)for k in("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")))
raw_report=(ROOT/"preflight/report.json").read_bytes()if(ROOT/"preflight/report.json").is_file()else None
report=json.loads(raw_report)if raw_report is not None else None
parts=json.loads((ROOT/"preflight/partition/partition.json").read_bytes())if(ROOT/"preflight/partition/partition.json").is_file()else None
capacity=parts["partition_capacity"]if parts else None
passed=bool(clean and report and report["status"]=="PASS_UNCHANGED_PROJECT_AND_PARTITION"and report["schema"]=="heptatorch.joint3836-retain800.actual-plan-preflight.v1"and report["projected_source"]==dict(bytes=11423800,sha256="8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2")and report["units"]==31 and capacity["global_patch_capacity"]==32768 and capacity["external_call_sites"]==31533 and capacity["external_call_sites"]<=32768 and capacity["conservative_instruction_ceiling"]==7000)
for row in obj["files"]:
 p=package/row["path"];s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and pin(p.read_bytes())=={k:row[k]for k in("bytes","sha256")},"all native source bytes and modes unchanged")
out=dict(schema="heptatorch.joint3836-retain800.complete-native-preflight.v1",status="PASS_ORIGINAL_PROJECT_PARTITION_AND31_UNITS"if passed else"FAIL_ORIGINAL_PROJECT_PARTITION",process=receipt,package=[{k:r[k]for k in("path","bytes","sha256")}for r in obj["files"]],source=report["source"]if report else None,projected_source=report["projected_source"]if report else None,preflight_report=pin(raw_report)if raw_report is not None else None,units=report["units"]if report else None,external_call_sites=capacity["external_call_sites"]if capacity else None,original_patch_capacity=32768,original_phase_timeout_seconds=1200,outer_timeout_seconds=1800,all_original_controllers_whole_reverse_equal=True,compiler_executed=False,Torch_executed=False,numerical_qualification_granted=False)
save(ROOT/"preflight-supervision.json",(json.dumps(out,sort_keys=True,indent=2)+"\n").encode());print(json.dumps({k:out[k]for k in("status","source","projected_source","units","external_call_sites")}),flush=True)
raise SystemExit(int(not passed))
