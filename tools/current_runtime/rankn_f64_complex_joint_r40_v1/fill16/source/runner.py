"""Collect fixed fill16, including real native failures and complete transport evidence."""
import argparse,importlib,json,os,sys,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import common,fixture_data,observer,transport
def main():
 common.guard()
 p=argparse.ArgumentParser();p.add_argument("--profile",type=Path,required=True);p.add_argument("--profile-sha256",required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--mode",choices=("native","replay"),default="native");p.add_argument("--replay",type=Path);a=p.parse_args()
 raw,pp=common.read(a.profile);common.need(common.sha(raw)==a.profile_sha256,"exact profile");profile=json.loads(raw);watch={pp["path"]:pp}
 common.need(profile["schema"]=="heptatorch.complex-fill16.profile.r40.v1","profile schema")
 ib,ip=common.read(profile["fixture"]["path"],profile["fixture"]);watch[ip["path"]]=ip;idx=json.loads(ib);root=Path(ip["path"]).parent
 for name,pin in idx["files"].items():
  _,r=common.read(root/name,pin);watch[r["path"]]=r
 cases=json.loads((root/"plan.json").read_bytes());common.need(cases==fixture_data.generate_plan()and len(cases)==16,"fixed16 population")
 for pin in profile["products"].values():
  _,r=common.read(pin["path"],pin);watch[r["path"]]=r
 common.need(len(profile["modules"])==13 and set(profile["products"])=={"image","runtime","manifest","build"},"all native inputs")
 bindings=Path(profile["bindings"])
 for name,pin in profile["modules"].items():
  _,r=common.read(bindings/name,pin);watch[r["path"]]=r
 sys.path.insert(0,str(bindings.parent));api=importlib.import_module("heptatorch");common.need(Path(api.__file__).resolve()==bindings/"__init__.py","pinned Python package")
 common.need("torch"not in sys.modules,"native observer imports no Torch")
 if a.mode=="replay":
  common.need(a.replay is not None,"saved original trace root");transport.make_replay(api,a.replay)
 a.output.mkdir(parents=True,exist_ok=False);common.put(a.output/"inputs-before.json",common.js(watch));rows=[];metrics=[];all_lifetime=True
 image=profile["products"]["image"]
 with(a.output/"case-results.jsonl").open("xb")as f:
  for c in cases:
   trace=a.output/"traces"/c["id"];row=None;session_error=None
   try:
    with api.TensorSession(image["path"],expected_sha256=image["sha256"],trace_directory=trace)as session:
     row=observer.observe(api,session,c)
   except Exception as exc:
    session_error={"class":type(exc).__name__,"message":str(exc),"traceback":traceback.format_exc()}
   if row is None:row={"case_id":c["id"],"semantic":{"status":"RAISED","stage":"session","error":session_error},"native_checks":[],"cleanup":[]}
   row["session_error"]=session_error
   original=trace if a.mode=="native"else a.replay/"traces"/c["id"];metric={"case_id":c["id"],"files":{},"protocol_complete":False}
   if original.is_dir():
    for path in sorted(original.iterdir()):
     if path.is_file():metric["files"][path.name]=common.read(path)[1]
    if(original/"transport.json").is_file():metric["terminal"]=json.loads((original/"transport.json").read_bytes())
    try:metric["protocol"]=transport.protocol(original);metric["protocol_complete"]=True
    except Exception as exc:metric["protocol_error"]=type(exc).__name__+": "+str(exc)
   row_lifetime=session_error is None and metric["protocol_complete"]
   for check in row["native_checks"]:
    if check["stage"]=="released_handle":ok=check.get("status")=="REJECTED"and check.get("native_status")==1
    elif check["stage"]=="shared_version_identity":ok=check.get("shared")is True
    else:ok=check.get("audit")is True
    row_lifetime=row_lifetime and ok
   row_lifetime=row_lifetime and bool(row["cleanup"])and all(x["status"]=="RELEASED"for x in row["cleanup"])
   row["lifetime_pass"]=row_lifetime;all_lifetime=all_lifetime and row_lifetime
   f.write(common.line(row));f.flush();rows.append(row);metrics.append(metric)
   print(json.dumps({"case":c["id"],"status":row["semantic"]["status"],"lifetime":row_lifetime,"exit_code":metric.get("terminal",{}).get("exit_code")}),flush=True)
  os.fsync(f.fileno())
 common.put(a.output/"inputs-after.json",common.js(common.unchanged(watch)));common.put(a.output/"transport-census.json",common.js(metrics))
 same=None
 if a.mode=="replay":
  same=(a.output/"case-results.jsonl").read_bytes()==(a.replay/"case-results.jsonl").read_bytes();common.need(same,"complete saved-wire observation bytes identical")
 passed=sum(x["semantic"]["status"]=="CAPTURED"for x in rows);good=passed==16 and all_lifetime and all(x["protocol_complete"]for x in metrics)
 report={"schema":"heptatorch.complex-fill16.native-observations.r40.v1","status":"PASS_NATIVE_OBSERVATIONS"if good else"COMPLETE_WITH_FAILED_CONTRACTS",
  "mode":a.mode,"cases":16,"captured":passed,"raised":16-passed,"lifetime_pass":all_lifetime,"lifetime_pass_count":sum(x["lifetime_pass"]for x in rows),
  "all_inputs_bytes_and_nine_fields_unchanged":True,"full_saved_wire_observation_bytes_equal":same,"native_processes":16 if a.mode=="native"else 0,
  "complete_protocol_sessions":sum(x["protocol_complete"]for x in metrics),"all_native_failures_preserved":True,"actual_torch_comparison_pending":True,
  "expected_values_computed":False,"Torch_executed":False,"full_pytorch_rewrite_complete":False,
  "case_results":common.read(a.output/"case-results.jsonl")[1],"transport_census":common.read(a.output/"transport-census.json")[1]}
 common.put(a.output/"report.json",common.js(report));print(json.dumps(report),flush=True)
 if not good:sys.exit(2)
if __name__=="__main__":main()
