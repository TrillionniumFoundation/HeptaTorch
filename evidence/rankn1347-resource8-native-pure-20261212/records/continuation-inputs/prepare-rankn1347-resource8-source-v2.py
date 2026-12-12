#!/usr/bin/env python3
"""Install the independent resource8 adapter and run its actual source-only admission/controls."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,stat,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch"
Q=R/"tools/current_runtime/tensor_rankn_geometry_resources_v2"
O=B/"tensor-rankn-geometry-draft-v1/resource8-source-v2"
P=B/"continuation-inputs/rankn1347-resource8-complete-source-payload-v2.json"
PAYLOAD_SHA="2cfa339eb5d6533302b1ff79707c20bde64fc3922ea5cd168991bb8bcacfd07c"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def write(p,b):
 with p.open("xb")as f:f.write(b)
def dump(p,x):write(p,(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def deny(event,args):
 if event in("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty","resource.prlimit","resource.setrlimit"):raise RuntimeError("source-only preparation refuses execution and live pressure")
 if event=="import"and args and(args[0]=="torch"or args[0].startswith("torch.")):raise RuntimeError("source-only preparation refuses Torch")
def main(a):
 need(sha(Path(__file__).read_bytes())==a.expected_self_sha256,"whole preparation controller")
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__,"fixed isolated source interpreter")
 sys.addaudithook(deny);O.mkdir(parents=True,exist_ok=False);started=time.monotonic();stage="payload-and-complete-inverse"
 try:
  raw=P.read_bytes();need(sha(raw)==PAYLOAD_SHA,"entire fixed source payload");p=json.loads(raw)
  need(p["directory"]==str(Q)and len(p["files"])==15 and len({x["name"]for x in p["files"]})==15,"whole explicit new source census")
  for item in p["files"]:
   body=item["text"].encode();need(len(body)==item["bytes"]and sha(body)==item["sha256"],"each whole declared source")
   if item["name"].endswith(".py"):compile(body,str(Q/item["name"]),"exec",dont_inherit=True,optimize=0)
  deriv=json.loads(next(x["text"]for x in p["files"]if x["name"]=="framework-derivation.json"))
  for row in deriv["whole_module_derivations"]:
   original=Path(row["original"]["path"]).read_bytes();need(original==row["original"]["text"].encode()and sha(original)==row["original"]["sha256"]and len(original)==row["original"]["bytes"],"all seven entire predecessor modules")
   changed=next(x["text"].encode()for x in p["files"]if x["name"]==row["name"])
   for edit in reversed(row["edits"]):
    before=edit["before"].encode();after=edit["after"].encode();need(changed.count(after)==edit["count"],"whole exact inverse occurrence");changed=changed.replace(after,before,edit["count"])
   need(changed==original,"entire module inverse before source installation")
  failure=deriv["preserved_source_failure"]
  olddir=Path(failure["old_directory"])
  for name,row in failure["old_complete_census"].items():
   data=(olddir/name).read_bytes();need(len(data)==row["bytes"]and sha(data)==row["sha256"],"complete frozen failed v1 source unchanged")
  arow=failure["authority"];need(Path(arow["path"]).read_bytes()==arow["text"].encode()and sha(arow["text"].encode())==arow["sha256"],"original failed source full actual authority")
  need(not Q.exists(),"new independent source directory")
  Q.mkdir()
  for item in p["files"]:write(Q/item["name"],item["text"].encode())
  need({x.name for x in Q.iterdir()}=={x["name"]for x in p["files"]},"only frozen complete source payload")
  pin={x["name"]:x["sha256"]for x in p["files"]}
  raw=(Q/"support.py").read_bytes();spec=importlib.util.spec_from_file_location("rankn_resource8_source_support",Q/"support.py");s=importlib.util.module_from_spec(spec);sys.modules[spec.name]=s;exec(compile(raw,str(Q/"support.py"),"exec",dont_inherit=True,optimize=0),s.__dict__)
  common=s.load(s.COMMON_PATH,"rankn_resource8_source_capture",s.COMMON_SHA)
  bind,inputs=common.source_capture(O);bind(P,PAYLOAD_SHA);bind(Path(__file__),a.expected_self_sha256)
  for item in p["files"]:need(bind(Q/item["name"],item["sha256"])==item["text"].encode(),"actual installed whole source")
  stage="complete-own1347-source-cold-and-fixed-references"
  c,rows,proof=s.admit(pin["source-contract.json"],bind);state=s.helpers(bind)
  gate=s.load(Q/"gate.py","rankn_resource8_complete_gate",pin["gate.py"],bind)
  controls=s.load(Q/"source_controls.py","rankn_resource8_complete_controls",pin["source_controls.py"],bind)
  stage="all-eight-fixed-roles-and-corruption-controls"
  result=controls.check(s,c,gate,rows,state)
  dump(O/"source-proof.json",proof);dump(O/"source-controls.json",result)
  for path,raw in state["q"].witness.source_inventory([s,common,gate,controls,*state["ctx"]["modules"],*list(sys.modules.values())]).items():need(bind(path,sha(raw))==raw,"every actual imported source captured")
  dump(O/"source-input-manifest.json",inputs)
  for path,row in list(inputs.items()):need(len(s.read(Path(path),row["sha256"]))==row["bytes"]and stat.S_IMODE(Path(path).stat().st_mode)==row["mode"],"entire source/reference/authority inputs unchanged")
  report=dict(schema="heptatorch.rankn1347.resource8.source-only.v1",status="PASS_RESOURCE8_COMPLETE_SOURCE_AND_ALL_INTERFACES_ONLY",
   source_sha256=s.SOURCE_SHA,native_sha256=s.NATIVE_SHA,source_contract_sha256=pin["source-contract.json"],files=pin,
   source_inputs=len(inputs),source_input_manifest_sha256=sha((O/"source-input-manifest.json").read_bytes()),
   source_proof_sha256=sha((O/"source-proof.json").read_bytes()),source_controls_sha256=sha((O/"source-controls.json").read_bytes()),
   source_controls=result,complete_original_core_source_cold_and_parent_inverse=True,
   entire_seven_framework_module_inverses=True,complete_original_capture_function_preserved=True,
   all8_original_resource_roles=True,full64MiB_success_recovery_required=True,
   native_executed=False,Torch_executed=False,OS_pressure_executed=False,resource_qualification_claimed=False,
   Owner_capture_limit_bytes=268435456,wire_limit_bytes=1048576,pressure_requests_max=128,native_seconds=1800,pure_seconds=1800,
   all_inputs_unchanged=True,seconds=time.monotonic()-started)
  dump(O/"report.json",report)
  print(json.dumps(dict(status=report["status"],source_inputs=len(inputs),contract_sha256=pin["source-contract.json"],
   contract_refusals=len(result["contract_refusals"]),report_refusals=len(result["complete_report_interfaces"]["refusals"]),
   capacity_refusals=len(result["fixed_capacity_controls"]["refusals"]),report_sha256=sha((O/"report.json").read_bytes())),sort_keys=True),flush=True)
 except BaseException:
  dump(O/"failure.json",dict(status="FAIL",stage=stage,traceback=traceback.format_exc(),native_or_Torch_executed=False));raise
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--expected-self-sha256",required=True);main(p.parse_args())
