"""Run one explicitly bound pair successor against the unchanged 640+48 matrix."""
import argparse,hashlib,json,os,signal,stat,subprocess,sys,time
from pathlib import Path
ROOT=Path("/var/tmp/HeptaTorch-numeric-complex-pair-tests-v1")
def fields(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink(),str(p)
 b=p.read_bytes();assert fields(s)==fields(p.lstat())
 return b,dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),physical=fields(s))
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:os.chmod(p,mode);f.write(b);f.flush();os.fsync(f.fileno())
 return read(p)[1]
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 ap.add_argument("--producer-json",type=Path,required=True);ap.add_argument("--producer-sha256",required=True)
 args=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 raw,rid=read(args.producer_json);assert rid["sha256"]==args.producer_sha256
 request=json.loads(raw);assert request["schema"]=="heptatorch.complex-pair.successor-producer.v1"
 control=ROOT/"operator/native-candidate-v3-control";control.mkdir(exist_ok=False)
 save(control/"producer-request.json",raw);save(control/"executed-controller.py",read(Path(__file__).resolve())[0])
 save(control/"argv.json",enc(dict(argv=sys.argv,python=sys.executable,cwd=os.getcwd())))
 producer_before={str(args.producer_json):rid};pinned={}
 for name in ("image","source","manifest","build"):
  declared=request[name];p=Path(declared["path"]);content,identity=read(p)
  assert {k:identity[k] for k in ("bytes","sha256")}=={k:declared[k] for k in ("bytes","sha256")},name
  producer_before[str(p)]=identity;pinned[name]=identity
  if name in ("manifest","build"):save(ROOT/("inputs/candidate-v3-"+name+".json"),content)
 assert request["image"]["sha256"]!="df29de9dffd9726b7f71978d24b17e8d74ad62d38e4300df63f211c881131943"
 decl_path=ROOT/"inputs/candidate-v2-bindings.json";decl_raw,decl_id=read(decl_path)
 assert {k:decl_id[k] for k in ("bytes","sha256")}==dict(bytes=1462,sha256="9e9c0646b8f5f0df2729413d55a29c91026bd3ebbe4af7e44a6c96cfd5a62aa5")
 bindings=json.loads(decl_raw);assert len(bindings["files"])==10
 producer_before[str(decl_path)]=decl_id
 receipt_path=ROOT/"operator/candidate-v2-bindings-control/terminal.json";receipt_raw,receipt_id=read(receipt_path)
 receipt=json.loads(receipt_raw);assert receipt["status"]=="PASS_INDEPENDENT_BINDING_COPY_ONLY"
 producer_before[str(receipt_path)]=receipt_id
 for row in receipt["transfers"]:
  for name,key in (("source","source_identity"),("target","copy_identity")):
   p=Path(row[name]);_,identity=read(p);assert identity==row[key],str(p);producer_before[str(p)]=identity
 plan_path=ROOT/"frozen-v1/frozen-plan.json";plan_raw,plan_id=read(plan_path)
 assert plan_id["sha256"]=="85cf3f11267a19b2a96b3de7a1df4cba60f1098e381485a23a573fbbdaed0121"
 plan=json.loads(plan_raw);producer_before[str(plan_path)]=plan_id
 for name,expected in plan["source_files"].items():
  p=ROOT/"source"/name;_,identity=read(p);assert {k:identity[k] for k in ("bytes","sha256")}==expected
  producer_before[str(p)]=identity
 p=ROOT/"frozen-v1/cases-v1.json";_,identity=read(p)
 assert {k:identity[k] for k in ("bytes","sha256")}==plan["fixture"];producer_before[str(p)]=identity
 verifier=ROOT/"source/verify_conditional_routing_v2.py";_,identity=read(verifier)
 assert {k:identity[k] for k in ("bytes","sha256")}==dict(bytes=22459,sha256="ebd0387079dbbb7b65e813259af4679d311fbb2f751dd6168e673f717471ef1a")
 producer_before[str(verifier)]=identity
 profile=dict(schema="heptatorch.complex-pair.native-profile.v1",image=request["image"],source_sha256=request["source"]["sha256"],
  producer_manifest={k:pinned["manifest"][k] for k in ("bytes","sha256")},
  producer_build={k:pinned["build"][k] for k in ("bytes","sha256")},bindings=bindings,
  tensor_kind_bias=256,real_tensor_kind_bias=0,role="combined corrected pair candidate; no prior numeric qualification transferred",
  source33_qualified=False,original35_qualified=False,default_promoted=False)
 profile_path=ROOT/"inputs/candidate-v3-profile.json";profile_id=save(profile_path,enc(profile))
 producer_before[str(profile_path)]=profile_id
 save(control/"inputs-before.json",enc(producer_before))
 def run(label,argv,limit):
  d=control/label;d.mkdir()
  save(d/"request.json",enc(dict(argv=argv,cwd=str(ROOT),timeout_seconds=limit,stdin_bytes=0)))
  start=time.monotonic();timed_out=False
  with (d/"stdout.bin").open("xb") as so,(d/"stderr.bin").open("xb") as se:
   child=subprocess.Popen(argv,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=so,stderr=se,start_new_session=True)
   try:rc=child.wait(timeout=limit)
   except subprocess.TimeoutExpired:timed_out=True;os.killpg(child.pid,signal.SIGKILL);rc=child.wait()
   so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
  result=dict(exit_code=rc,timed_out=timed_out,elapsed_seconds=time.monotonic()-start,
   stdout=read(d/"stdout.bin")[1],stderr=read(d/"stderr.bin")[1])
  save(d/"terminal.json",enc(result));return result
 common=["--frozen",str(ROOT/"frozen-v1"),"--plan-sha256",plan_id["sha256"]]
 capture=run("capture",[sys.executable,"-I","-S","-B",str(ROOT/"source/capture.py"),"--backend","native",*common,
  "--profile",str(profile_path),"--profile-sha256",profile_id["sha256"],"--output",str(ROOT/"native-candidate-v3")],900)
 comparison=run("comparison",[sys.executable,"-I","-S","-B",str(verifier),*common,"--torch",str(ROOT/"torch-v1"),
  "--native",str(ROOT/"native-candidate-v3"),"--output",str(ROOT/"candidate-comparison-v3")],300)
 producer_after={p:read(Path(p))[1] for p in producer_before};save(control/"inputs-after.json",enc(producer_after))
 assert producer_before==producer_after
 reports={}
 for folder in ("native-candidate-v3","candidate-comparison-v3"):
  p=ROOT/folder/"report.json";reports[folder]=read(p)[1] if p.exists() else None
 passed=capture["exit_code"]==comparison["exit_code"]==0 and capture["stderr"]["bytes"]==comparison["stderr"]["bytes"]==0
 result=dict(status="PASS_SUCCESSOR_CAPTURE_AND_COMPARISON" if passed else "FAIL_SUCCESSOR_CAPTURE_OR_COMPARISON",
  capture=capture,comparison=comparison,reports=reports,profile=profile_id,all_inputs_physically_unchanged=True,
  old_failed_runs_retained=True,fixture_changed=False,torch_reexecuted=False,
  original35_qualified=False,source33_qualified=False,default_promoted=False)
 save(control/"terminal.json",enc(result));print(json.dumps(result,sort_keys=True),flush=True)
 return int(not passed)
if __name__=="__main__":raise SystemExit(main())
