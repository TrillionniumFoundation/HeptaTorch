import argparse,base64,decimal,gzip,hashlib,json,sys
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def bad_constant(x):raise ValueError("nonfinite JSON constant "+x)
def parse(raw):return json.loads(raw,parse_int=int,parse_float=decimal.Decimal,parse_constant=bad_constant)
def large(v):
 if type(v) is int:return int(abs(v)>2**53)
 if isinstance(v,list):return sum(map(large,v))
 if isinstance(v,dict):return sum(large(x) for x in v.values())
 return 0
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--directory",type=Path,required=True);a=p.parse_args();R=a.directory
 C=parse((R/"replay-config.json").read_bytes());decoded={};inputs={}
 for spec in C["records"]:
  path=R/(spec["name"]+".gz.b64");encoded=path.read_bytes();need(pin(encoded)==spec["archive"],"whole encoded record")
  need(encoded.endswith(b"\n") and b"\n" not in encoded[:-1],"canonical archive")
  compressed=base64.b64decode(encoded[:-1],validate=True);need(pin(compressed)==spec["gzip"],"whole gzip identity")
  raw=gzip.decompress(compressed);need(pin(raw)==spec["original"],"whole original record")
  decoded[spec["name"]]=parse(raw) if spec["name"].endswith(".json") else raw
  inputs[str(path)]=pin(encoded)
 good=decoded["owner28-v2-report.json"];failed=decoded["owner28-v1-failed-report.json"];cases=C["case_config"]["cases"]
 need(good["status"]=="PASS_COMPLETE_EXCLUDED_OWNER_CONTROLS" and good["cases"]==len(cases)==28 and good["failed_cases"]==[] and good["all_inputs_unchanged"],"all28 complete actual cases")
 need(good["host_expected_numeric_values_computed"] is False and good["default_runtime_promoted"] is False and good["global_registry_counts_changed"] is False,"exact scoped native observation")
 need(len(good["rows"])==28,"whole case census");pids=set();frames=0;ends=0;comparison_fields=("events","snapshots","initial_lifetime","final_lifetime","frames","complete_Owner_endpoints")
 for row,case in zip(good["rows"],cases):
  need(row["name"]==case["name"] and row["status"]=="PASS_WHOLE_PAIRED_CONTROL" and row["differences"]==[],"original case identity and all original comparisons")
  pair=row["observations"];need(set(pair)=={"original","current"},"whole paired native census")
  for name,obs in pair.items():
   need(obs["spec"]==case and obs["status"]=="PASS_COMPLETE_ORIGINAL_OBSERVER" and obs["native_exit_code"]==0 and obs["error"] is None and not obs.get("finish_error") and not obs.get("cleanup_errors"),"whole original native observer and lifetime gates")
   need(obs["complete_Owner_endpoints"]==2*obs["frames"],"complete Owner endpoint census")
   pids.add(obs["actual_pid"]);frames+=obs["frames"];ends+=obs["complete_Owner_endpoints"]
  for key in comparison_fields:need(pair["original"][key]==pair["current"][key],"exact full integer/decimal comparison "+key)
 need(len(pids)==56 and frames==good["frames"]==1848 and ends==good["complete_Owner_endpoints"]==3696,"all56 sessions,1848 frames and3696 endpoints")
 for item in C["case_config"]["builds"].values():
  for filename,want in item["pins"].items():need(good["inputs"][item["path"]+"/"+filename]==want,"exact complete runtime/source/build identity")
 need(failed["status"]=="FAIL" and failed["cases"]==28 and len(failed["failed_cases"])==28 and len(failed["rows"])==28,"whole failed first attempt retained")
 for row in failed["rows"]:
  need(row["status"]=="FAIL" and row["differences"]==["original assertions or lifecycle"],"failed observer selection never qualifies")
  for obs in row["observations"].values():need("snapshot('forward',root)" in obs["error"] and "one successful actual public request" in obs["error"] and obs["events"]==[],"all prior failures occur before the intended lifecycle branch")
 for filename,label in (("owner28-v2-complete.stdout","PASS_COMPLETE_EXCLUDED_OWNER_CONTROLS"),("owner28-v1-failed-complete.stdout","FAIL")):
  lines=decoded[filename].decode().splitlines();need(len(lines)==29 and parse(lines[-1])["status"]==label,"entire29-line native result stream")
 need(all(pin(Path(p).read_bytes())==v for p,v in inputs.items()),"all full archives reread unchanged")
 result=dict(schema="heptatorch.combined3397.owner28.independent-python-replay.r148.v1",status="PASS_COMPLETE_OWNER28_DATA_REPLAY",cases=28,native_sessions=56,frames=frames,complete_Owner_endpoints=ends,exact_comparison_fields=list(comparison_fields),integer_values_above_2pow53_preserved=large(good)+large(failed),floats_parsed_as_exact_decimal=True,first_failed_cases_preserved=28,all_inputs_unchanged=True,inputs=inputs,native_or_Torch_executed_by_this_replay=False,default_runtime_promoted=False,global_registry_counts_changed=False)
 print(json.dumps(result,sort_keys=True,indent=2),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
