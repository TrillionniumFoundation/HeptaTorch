from pathlib import Path
import base64,gzip,hashlib,importlib.util,json,stat,sys,traceback
ROOT=Path('/tmp/HeptaTorch-common3700-mse-public192-pure-H-v3')
REF=Path("/tmp/HeptaTorch-mse-loss3608-public192-reference-H-v1")
NATIVE=Path('/tmp/HeptaTorch-common3700-mse-public192-native-H-v1')
SUPERVISOR=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2/basis-process.py")
SUPERVISOR_PIN={"bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}
COMPARE={'bytes': 14836, 'sha256': '1108415f3701fc56204575ed4a3c92fd597be43836ee91e4fd59304e3ceb7abc'}
ORIGINAL={"bytes":14817,"sha256":"e58a107717398efe2ae63f98403c728e1f061f874433b063b26f61b84e69120d"}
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
payload=json.loads(gzip.decompress(base64.b64decode("__PAYLOAD__",validate=True)))
need(set(payload)=={"compare.py","basis-compare.py","inverse.json"},"complete comparer source package")
ROOT.mkdir(exist_ok=False);package=ROOT/"package";package.mkdir();pins={}
for name,row in sorted(payload.items()):
 b=base64.b64decode(row["base64"],validate=True);need(pin(b)==row["pin"],"full source payload")
 p=package/name
 with p.open("xb") as f:f.write(b)
 p.chmod(0o644);need(read(p)==b,"whole source readback");pins[name]=row["pin"]
need(pins["compare.py"]==COMPARE and pins["basis-compare.py"]==ORIGINAL,"whole original and adapted comparers")
rule=json.loads(read(package/"inverse.json"));need(rule["original"]==ORIGINAL and rule["derived"]==COMPARE,"whole inverse endpoints")
back=read(package/"compare.py").decode()
for e in reversed(rule["changes"]):
 need(back.count(e["after"])==e["count"],"exact full inverse substitution");back=back.replace(e["after"],e["before"])
need(back.encode()==read(package/"basis-compare.py"),"entire original numeric policy and traffic replay inverse")
save(ROOT/"source-admission.json",dict(status="PASS_WHOLE_ORIGINAL_COMPARER_INVERSE_ONLY",files=pins,original=ORIGINAL,derived=COMPARE,native_executed=False,Torch_executed=False))
sp=importlib.util.spec_from_file_location("mse_pure_original_process",SUPERVISOR);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
argv=[sys.executable,"-I","-S","-B",str(package/"compare.py"),"--reference-root",str(REF/"actual"),"--native-root",str(NATIVE/"sampled"),"--native-source",str(NATIVE/"package"),"--reference-source",str(REF/"package"),"--output",str(ROOT/"observed"),"--expected-reference-sha256","ca4cdf54838a44e8717e51ab585a886443f119dad526eb9ed3385256d60f7819","--expected-native-report-sha256","d36c8c95f5f8cda7cdf30d2916d0b7c1ecc684d5e7debf8a108d083948b897e0","--expected-self-sha256",COMPARE["sha256"]]
save(ROOT/"exact-request.json",dict(argv=argv,cwd=str(ROOT),timeout_seconds=1800))
result=dict(status="FAIL_RETAINED",native_executed=False,Torch_executed=False,full_PyTorch_rewrite_complete=False)
try:
 logs=ROOT/"process";logs.mkdir();t=P.execute(argv,logs,1800,cwd=ROOT,mirror_stderr=True);save(logs/"terminal.json",t);result["process"]=t
 for ch in ("stdout","stderr"):need(pin(read(logs/("runner."+ch)))==dict(bytes=t[ch+"_bytes"],sha256=t[ch+"_sha256"]),"full original child streams")
 need(t["started"] and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and not any(t.get(k) for k in BAD),"complete original comparison terminal")
 raw=read(ROOT/"observed/report.json");r=json.loads(raw)
 need(r["cases"]==192 and r["cycles"]==288 and r["frames"]==6624 and r["counts"]["snapshots"]==1680 and r["counts"]["fields"]==20160 and r["complete_original_traffic_and_native_rows_replayed"] and r["all_inputs_unchanged"],"all original cases, fields and complete traffic")
 success=r["status"]=="PASS_MSE_PUBLIC192_COMPLETE_REPLAY_AND_NUMERICS" and r["difference_count"]==0
 need((success and t["exit_code"]==0) or (not success and t["exit_code"]==1 and r["status"]=="FAIL_MSE_PUBLIC192_EXACT_FIELDS" and r["difference_count"]>0),"actual strict numeric status and exit")
 for name,want in pins.items():need(pin(read(package/name))==want,"complete original comparer sources unchanged")
 result.update(status="PASS_MSE_PUBLIC192_COMPLETE_REPLAY_AND_NUMERICS" if success else "FAIL_MSE_PUBLIC192_EXACT_FIELDS",
  report=pin(raw),cases=192,cycles=288,frames=6624,counts=r["counts"],difference_count=r["difference_count"],source=r["source"],native=r["native"])
except BaseException:result["error"]=traceback.format_exc()
save(ROOT/"report.json",result);print(json.dumps({k:v for k,v in result.items() if k!="process"},sort_keys=True),flush=True)
raise SystemExit(result["status"]!="PASS_MSE_PUBLIC192_COMPLETE_REPLAY_AND_NUMERICS")
