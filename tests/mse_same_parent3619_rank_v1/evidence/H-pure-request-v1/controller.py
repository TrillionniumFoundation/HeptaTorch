from pathlib import Path
import base64,gzip,hashlib,importlib.util,json,stat,sys,traceback
ROOT=Path("/tmp/HeptaTorch-mse-same-parent63-rank-pure-H-v1")
REF=Path("/tmp/HeptaTorch-mse-same-parent63-reference-H-v2")
NATIVE=Path("/tmp/HeptaTorch-mse-same-parent63-rank-native-H-v1")
SUPERVISOR=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2/basis-process.py")
SUPERVISOR_PIN={"bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}
COMPARE={"bytes":15399,"sha256":"83be4a51ab22cbc5b153678bb3ea355d422543a1d9762b2d47f71d202e9be34d"}
ORIGINAL={"bytes":15390,"sha256":"61587d00d328376bf376555b95aa3a41fe805a799afab65bdf17e8f746623fdf"}
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete file")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole file");return b
def save(p,d):
 with p.open("x") as f:f.write(json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+"\n")
need(pin(read(SUPERVISOR))==SUPERVISOR_PIN,"complete original supervisor")
ROOT.mkdir(exist_ok=False);package=Path("/tmp/HeptaTorch-mse-same-parent63-rank-preparation-H-v2/binding/generated63/source/pure");pins={"basis-compare.py":{"bytes":15390,"sha256":"61587d00d328376bf376555b95aa3a41fe805a799afab65bdf17e8f746623fdf"},"comparator-inverse.json":{"bytes":1260,"sha256":"42fbbea9d743fe983da57e04ee23f62eebbe0ac5a3b09377b41702966c218f51"},"source-lock.json":{"bytes":680,"sha256":"9567705ea7a6cf92450efa006b3d43e6fd702d178a03967cf568a6e2acf74520"},"compare.py":{"bytes":15399,"sha256":"83be4a51ab22cbc5b153678bb3ea355d422543a1d9762b2d47f71d202e9be34d"}}
need(set(pins)=={"compare.py","basis-compare.py","comparator-inverse.json","source-lock.json"},"complete frozen comparer package")
for name,want in sorted(pins.items()):need(pin(read(package/name))==want,"whole original comparer source")
lock=json.loads(read(package/"source-lock.json"))
need(lock["files"]=={name:want for name,want in pins.items() if name!="source-lock.json"} and lock["original_numerical_policy_and_actual_same_parent_assertions_unchanged"],"whole actual comparer source lock")
need(pins["compare.py"]==COMPARE and pins["basis-compare.py"]==ORIGINAL,"whole original and adapted comparers")
rule=json.loads(read(package/"comparator-inverse.json"));need(rule["original"]==ORIGINAL and rule["derived"]==COMPARE,"whole inverse endpoints")
back=read(package/"compare.py").decode()
for e in reversed(rule["changes"]):
 need(back.count(e["after"])==e["count"],"exact full inverse substitution");back=back.replace(e["after"],e["before"])
need(back.encode()==read(package/"basis-compare.py"),"entire original numeric policy and traffic replay inverse")
save(ROOT/"source-admission.json",dict(status="PASS_WHOLE_ORIGINAL_COMPARER_INVERSE_ONLY",files=pins,original=ORIGINAL,derived=COMPARE,native_executed=False,Torch_executed=False))
sp=importlib.util.spec_from_file_location("mse_pure_original_process",SUPERVISOR);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
argv=[sys.executable,"-I","-S","-B",str(package/"compare.py"),"--reference-root",str(REF/"actual"),"--native-root",str(NATIVE/"sampled"),"--native-source","/tmp/HeptaTorch-mse-same-parent63-rank-preparation-H-v2/binding/generated63/source/native","--reference-source",str(REF/"package"),"--output",str(ROOT/"observed"),"--expected-reference-sha256","f849bda5f0cfbdf575239dbaf52095b4dfaf03febf006a1c0a8570864b1f1be9","--expected-native-report-sha256","44461500c9a778166bf7cb6a6b2681c89264c93c82ee1db34f7c256b4c96534f","--expected-self-sha256",COMPARE["sha256"]]
save(ROOT/"exact-request.json",dict(argv=argv,cwd=str(ROOT),timeout_seconds=1800))
result=dict(status="FAIL_RETAINED",native_executed=False,Torch_executed=False,full_PyTorch_rewrite_complete=False)
try:
 logs=ROOT/"process";logs.mkdir();t=P.execute(argv,logs,1800,cwd=ROOT,mirror_stderr=True);save(logs/"terminal.json",t);result["process"]=t
 for ch in ("stdout","stderr"):need(pin(read(logs/("runner."+ch)))==dict(bytes=t[ch+"_bytes"],sha256=t[ch+"_sha256"]),"full original child streams")
 need(t["started"] and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and not any(t.get(k) for k in BAD),"complete original comparison terminal")
 raw=read(ROOT/"observed/report.json");r=json.loads(raw)
 need(r["cases"]==63 and r["cycles"]==126 and r["frames"]==2646 and r["counts"]["snapshots"]==756 and r["counts"]["fields"]==9072 and r["complete_original_traffic_and_native_rows_replayed"] and r["all_inputs_unchanged"],"all original cases, fields and complete traffic")
 success=r["status"]=="PASS_MSE_SAME_PARENT63_COMPLETE_REPLAY_AND_NUMERICS" and r["difference_count"]==0
 need((success and t["exit_code"]==0) or (not success and t["exit_code"]==1 and r["status"]=="FAIL_MSE_SAME_PARENT63_EXACT_FIELDS" and r["difference_count"]>0),"actual strict numeric status and exit")
 for name,want in pins.items():need(pin(read(package/name))==want,"complete original comparer sources unchanged")
 result.update(status="PASS_MSE_SAME_PARENT63_COMPLETE_REPLAY_AND_NUMERICS" if success else "FAIL_MSE_SAME_PARENT63_EXACT_FIELDS",
  report=pin(raw),cases=63,cycles=126,frames=2646,counts=r["counts"],difference_count=r["difference_count"],source=r["source"],native=r["native"])
except BaseException:result["error"]=traceback.format_exc()
save(ROOT/"report.json",result);print(json.dumps({k:v for k,v in result.items() if k!="process"},sort_keys=True),flush=True)
raise SystemExit(result["status"]!="PASS_MSE_SAME_PARENT63_COMPLETE_REPLAY_AND_NUMERICS")
