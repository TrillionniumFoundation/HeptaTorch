#!/usr/bin/env python3
"""Pure whole-controller inverse and already-completed prerequisite admission; no new SOURCE or native."""
import ast,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs";T=B/"HeptaTorch/tools/current_runtime"
N=T/"softmax_axis36_qualification_exact1247_v1";Q=T/"softmin_f32_qualification_exact1247_v1"
O=B/"softmax-axis36-native-draft-v1/controller-preparation-v1"
P=C/"run-softmax-axis36-exact1247-native-and-pure-v1.py"
D=C/"run-softmax-axis36-exact1247-native-and-pure-v1-derivation.json"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def dump(path,obj):
 with path.open("x")as f:f.write(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
 O.mkdir(parents=True,exist_ok=False)
 try:
  need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure unchanged Python execution mode")
  need(sha(P)=="836b73d253d797b491ca775218daff7d6c25f622cd84af31ed667a9c16b435a9" and sha(D)=="5ca8cf89ed3ced474b4e456a7bfe6be30528a7d644d0b2a4443a06d38acc6859","whole frozen controller and inverse")
  proof=json.loads(D.read_bytes());original=Path(proof["origin_path"]).read_text();new=P.read_text()
  need(sha(Path(proof["origin_path"]))==proof["origin_sha256"]=="150ad2dd112c9dc87dcf412aab40385586b3f39e4a48272845020239d0b17051"
   and original==proof["original_complete_source"] and new==proof["derived_complete_source"],"full actual original and derived sources")
  reverse=new
  for edit in reversed(proof["edits"]):
   need(reverse.count(edit["after"])==edit["count"],"exact inverse literal count")
   reverse=reverse.replace(edit["after"],edit["before"],edit["count"])
  need(reverse==original and len(proof["edits"])==6,"entire original controller inverse")
  tree=ast.parse(new);compile(new,str(P),"exec",dont_inherit=True,optimize=0)
  calls=[n for n in ast.walk(tree)if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="stage"]
  need(len(calls)==2 and [n.args[-2].value for n in calls]==[10800,7200],"original two stage budgets unchanged")
  spec=importlib.util.spec_from_file_location("axis36_verified_controller",P);m=importlib.util.module_from_spec(spec)
  exec(compile(new,str(P),"exec",dont_inherit=True,optimize=0),m.__dict__)
  all_authorities=[]
  for root,tn,on,tp,op,job in(
   (B/"softmin1247-native-qualification-draft-v1/full800-source-v1","authoritative-terminal.json","authoritative-output.json",
    "0d8fe472d6fad61d185b141a272d8583e8d5670294805abaf37f3f1b0b723bac","72d0354ba73d7d08b6e43dbc92583e1324c88217d779b21d2e74b4f99914141a","1a265d927e6-10ced-9aca"),
   (B/"softmax-axis36-native-draft-v1/source-v1","authoritative-terminal.json","authoritative-output.json",
    "e4bf493f917bc5280e6261d81e5ffbc1b985c611a7dcdfd7d089ee20fcd54233","046007aaa68ccba9c337fa8a6eebf4c2b769e40aff2a1a3ae39471480f99563e","1a266a0cfdf-10ced-a75e"),
   (B/"softmax-exact1247-recovery-unique-cold-v2","root-actual-terminal-v1.json","root-actual-output-v1.json",
    "987a49bfb84599115a7c8fca46f1030b5bd05d55c51a5dc0746b9ae2ad0c0304","56974bd2c719cb5233a550773cba8eddbcef1e925cd83adca43db96f614d07ed","1a265c12fe6-10ced-9992")):
   m.actual_authority(root/tn,root/on,tp,op,job);all_authorities.append(dict(job_id=job,terminal_sha256=tp,output_sha256=op))
  need(sha(N/"source-contract.json")=="a66c3991791982de11d291d5afb031a5bd28e761456a7edff7c92cd9beca7e6e"
   and sha(Q/"source-contract.json")=="8bfad0829847cc58e0d2274faa1463fb728d317bcb6b3fe3756b9e21b0a58091","whole two independent contracts")
  own=json.loads((N/"source-contract.json").read_bytes());parent=json.loads((Q/"source-contract.json").read_bytes())
  need(len(own["local_inputs"])==16 and len(parent["local_inputs"])==17 and len(own["reference_inputs"])==58,"full fixed input counts")
  for root,contract in((N,own),(Q,parent)):
   for name,pin in contract["local_inputs"].items():
    need(sha(root/name)==pin,"whole unchanged source "+str(root/name))
    if name.endswith(".py"):compile((root/name).read_bytes(),str(root/name),"exec",dont_inherit=True,optimize=0)
  for spelling,row in own["reference_inputs"].items():
   path=Path(spelling);need(sha(path)==row["sha256"]and path.stat().st_size==row["bytes"]and (path.stat().st_mode&0o777)==row["mode"],"full original reference bytes/mode")
  cold=B/"softmax-exact1247-recovery-unique-cold-v2";chain=json.loads((cold/"chain.json").read_bytes());pair=json.loads((cold/"two-cold/report.json").read_bytes())
  need(sha(cold/"chain.json")=="ffed345fc4b824d3b5dc43c3a4a4e94c053285e8b80aed161932178054a7fe98"
   and sha(cold/"two-cold/report.json")=="2f3e7fc763202f228f52b1019de90bb35561d62ca49561a40502d283989dae22","entire original unique cold pair")
  need(pair["build_sha256"]==chain["build_sha256"]and pair["units"]==25 and pair["functions"]==1247,"actual unique cold identity")
  for i in(1,2):
   need(sha(cold/("two-cold/native-%d/build.json"%i))==pair["build_sha256"][i-1]
    and sha(cold/("two-cold/native-%d/heptatorch"%i))==chain["native_sha256"]=="f5a14acf6c0176af2a61c0bfa818e9d9664994180095facf8edb85c77eb8714b","both real complete cold products")
  args=["--build",str(cold/"two-cold/native-1"),"--second-build",str(cold/"two-cold/native-2"),
   "--pair-report",str(cold/"two-cold/report.json"),"--oracle-python",str(B/"native-activation-oracle-v1/oracle/bin/python"),
   "--oracle-lock",str(B/"native-activation-oracle-v1/strict-oracle.lock"),
   "--output",str(B/"softmax-axis36-exact1247-native-and-pure-v1"),
   "--expected-pair-report-sha256",sha(cold/"two-cold/report.json"),
   "--expected-native-sha256",chain["native_sha256"],
   "--expected-source-contract-sha256",sha(Q/"source-contract.json"),
   "--expected-supplement-contract-sha256",sha(N/"source-contract.json"),
   "--expected-runner-sha256",sha(P)]
  dump(O/"launch-intent.json",dict(argv=[str(B/"native-activation-oracle-v1/python-base/bin/python3.12"),"-I","-S","-B",str(P)]+args,
   cwd=str(B/"HeptaTorch"),shell="/bin/sh",env={},outer_timeout_seconds=21600,
   idempotency_key="heptatorch-96be4b2d-softmax-axis36-exact1247-native-and-pure-v1",
   native10800_pure7200_unchanged=True,source_job_not_repeated=True,cold_job_not_repeated=True))
  report=dict(status="PASS_AXIS36_CONTROLLER_PREREQUISITES_AND_WHOLE_INVERSE_ONLY",controller_sha256=sha(P),
   derivation_sha256=sha(D),whole_original_controller_inverse=True,edits=6,
   completed_authorities=all_authorities,own_local_inputs=16,parent_local_inputs=17,original_reference_files=58,
   actual_source_refusals=29,actual_pair_sha256=sha(cold/"two-cold/report.json"),source_sha256=chain["source_sha256"],
   native_sha256=chain["native_sha256"],native_executed=False,Torch_executed=False,source800_not_reexecuted=True,
   cold_not_reexecuted=True,launch_intent_sha256=sha(O/"launch-intent.json"))
  dump(O/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  dump(O/"failure.json",dict(status="FAIL_CONTROLLER_PREPARATION_ONLY",traceback=traceback.format_exc(),native_executed=False));raise
if __name__=="__main__":main()
