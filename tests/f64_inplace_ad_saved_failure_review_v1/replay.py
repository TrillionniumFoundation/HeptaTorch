#!/usr/bin/env python3
"""Reproduce every original failed or successful case using all original frames, without weakening a predicate."""
import argparse,gzip,hashlib,inspect,json,os,sys,time,traceback
from pathlib import Path
D=Path("/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch")
V2=D/"tests/f64_inplace_ad_saved_v2"
ROOT=Path("/tmp/HeptaTorch-f64-saved105-native-v2")
OUT=Path("/tmp/HeptaTorch-f64-saved105-failure-analysis-v1")
ARGUMENTS={"binary":"/tmp/HeptaTorch-f64-inplace-ad2805-native-v1/build/native/heptatorch","build_report":"/tmp/HeptaTorch-f64-inplace-ad2805-native-v1/build/native/build.json","previous_build_report":"/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2764-build/native/build.json","parent_source":"/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2712-build/aggregate.hepta","parent_build_report":"/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2712-build/native/build.json","seed_parent_source":"/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2711-build/aggregate.hepta","seed_parent_build_report":"/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2711-build/native/build.json","ancestor_source":"/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2699-build/aggregate.hepta","ancestor_build_report":"/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2699-build/native/build.json","base_build_report":"/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2678-build/native/build.json","common_build_report":"/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2671-build/native/build.json","donor_parent_source":"/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/donor2553/aggregate.hepta","layout_build_report":"/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2713-build/native/build.json","parent2778_build_report":"/tmp/HeptaTorch-common2778-native-v1/native/build.json","parent2784_build_report":"/tmp/HeptaTorch-inplace-not2784-native-v1/native/build.json","float_noad_build_report":"/tmp/HeptaTorch-inplace-logical-float2788-native-v1/native/build.json","float_grad_build_report":"/tmp/HeptaTorch-inplace-logical-float-grad2788-native-v2/native/build.json","float_lookup_build_report":"/tmp/HeptaTorch-inplace-logical-float-lookup2789-native-v2/native/build.json","candidate_kind":"f64"}
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(path):
 raw=Path(path).read_bytes();return dict(path=str(path),bytes=len(raw),sha256=sha(raw))
def save(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2)+chr(10)).encode()
 with Path(path).open("xb") as f:f.write(raw)
 return dict(bytes=len(raw),sha256=sha(raw))
def plain(value):
 if isinstance(value,bytes):return dict(bytes=len(value),hex=value.hex(),sha256=sha(value))
 if isinstance(value,(tuple,list)):return [plain(x) for x in value]
 if isinstance(value,dict):return {str(k):plain(v) for k,v in value.items()}
 return value
def differences(actual,expected,path=""):
 if isinstance(actual,dict) and isinstance(expected,dict):
  result=[]
  for key in sorted(set(actual)|set(expected),key=str):
   if key not in actual or key not in expected:result.append(dict(path=path+"/"+str(key),actual=plain(actual.get(key)),expected=plain(expected.get(key))))
   else:result.extend(differences(actual[key],expected[key],path+"/"+str(key)))
  return result
 if isinstance(actual,(tuple,list)) and isinstance(expected,(tuple,list)) and len(actual)==len(expected):
  result=[]
  for i,(left,right) in enumerate(zip(actual,expected)):result.extend(differences(left,right,path+"/"+str(i)))
  return result
 return [] if actual==expected else [dict(path=path,actual=plain(actual),expected=plain(expected))]
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"isolated unchanged predicates")
 OUT.mkdir(exist_ok=False);started=time.monotonic()
 raw_source=Path(__file__).read_bytes();save(OUT/"source-identity.json",pin(__file__))
 original_report_path=ROOT/"execution/report.json";raw_report=original_report_path.read_bytes();original=json.loads(raw_report)
 need(len(raw_report)==39475162 and sha(raw_report)=="468c7465b0f8b8225a1decfee84cc3c0402957312f4ad386ef1f6ce4d462024e","actual final39MB original105 report identity")
 need(original["status"]=="FAIL_105_NATIVE_F64_SAVED_CASES_RETAINED" and original["cases"]==original["sessions"]==105 and original["failed_cases"]==47,"complete original actual105 final report")
 need(original["native_executed_here"] is True and original["Torch_executed_here"] is False and original["source_reference_and_cold_inputs_unchanged"] is True,"original actual native evidence")
 outer_raw=(ROOT/"report.json").read_bytes();outer=json.loads(outer_raw)
 need(outer["status"]=="FAIL_COMPLETE_F64_SAVED_GATE_RETAINED","original outer failure retained")
 with (OUT/"original-native-report.json.gz").open("xb") as f:
  with gzip.GzipFile(fileobj=f,mode="wb",mtime=0) as g:g.write(raw_report)
 with (OUT/"original-outer-report.json").open("xb") as f:f.write(outer_raw)
 current_resources=dict(available_disk_bytes=os.statvfs(OUT).f_bavail*os.statvfs(OUT).f_frsize)
 current_resources["MemAvailable_bytes"]=int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))*1024
 need(current_resources["available_disk_bytes"]>=2<<30 and current_resources["MemAvailable_bytes"]>=2<<30,"separate full raw analysis resource startup")
 sys.path.insert(0,str(V2))
 import adapter
 installed=adapter.install();run=adapter.native();b=run.binding
 args=argparse.Namespace(**{k:(v if k=="candidate_kind" else Path(v)) for k,v in ARGUMENTS.items()})
 args.reference=Path("/tmp/HeptaTorch-f64-saved105-reference-v1/reference")
 b.configure(args)
 run.check_sources(ROOT/"execution",original["source_files"])
 before={str(p):b.identity(p) for p in b.source_paths()}
 rows,observed,reference=run.reader.read_reference(args.reference)
 need(reference==original["reference"],"all original reference/physical identity predicates and final original proof")
 native,wire=b.native_modules();Live,Replay=run.transport(native)
 all_results=[];all_differences=[];matched_passes=matched_failures=0
 current={"events":[]}
 original_need=b.need
 def capture_context(frame):
  result={}
  while frame:
   loc=frame.f_locals
   if frame.f_code.co_name in ("register","observe") and isinstance(loc.get("self"),run.model.Model):
    state=loc["self"];memory=loc.get("m")
    result=dict(function=frame.f_code.co_name,name=loc.get("name"),label=loc.get("label"),known=plain(state.known),
     bindings=plain(state.bindings),edges=plain(state.edges),saved=plain(state.saved),freed=sorted(state.freed))
    if memory is not None:
     result["Owner"]=dict(bytes=len(memory.raw),sha256=sha(memory.raw))
     result["live_rows"]={str(k):plain(run.model.live_rows(memory,k)) for k in range(1,9)}
    if "node" in loc:result["node84"]=list(loc["node"])
    if frame.f_code.co_name=="register" and memory is not None and "node" in loc:
     result["actual_geometry"]=run.model.geometry(memory,loc["node"]);result["expected_geometry"]=loc["expected"]["snapshot"]
     result["differences"]=differences(result["actual_geometry"],result["expected_geometry"])
    return result
   frame=frame.f_back
  return result
 def observed_need(ok,message):
  if not ok:current["events"].append(dict(predicate_kind="binding.need",label=message,context=capture_context(inspect.currentframe().f_back)))
  return original_need(ok,message)
 b.need=observed_need
 class TraceObserver(native.Observer):
  def check(self,label,actual,expected):
   if actual!=expected:
    current["events"].append(dict(predicate_kind="original Observer.check",label=label,actual=plain(actual),expected=plain(expected),
     differences=differences(actual,expected),context=capture_context(inspect.currentframe().f_back)))
   return super().check(label,actual,expected)
 for index,(sample,actual) in enumerate(zip(rows,observed)):
  path=ROOT/"execution"/("result-%03d.json"%index);raw=path.read_bytes();prior=json.loads(raw)
  need(prior==original["results"][index],"entire original case result and transport equals final native report")
  session=Replay(args.binary,wire,ROOT/"execution"/("case-%03d"%index),b.read)
  n=TraceObserver(session,wire,{})
  current["events"]=[]
  try:
   result=run.engine.execute(n,native,sample,actual)
   need(result==prior["result"],"entire original successful native result reconstructed")
   matched_passes+=1;status="ORIGINAL_SUCCESS_REPRODUCED"
  except BaseException as exc:
   need(prior["result"]["status"]=="FAIL_NATIVE_F64_SAVED_CASE" and type(exc).__name__==prior["result"]["error_type"] and str(exc)==prior["result"]["error"],"exact original failure type and predicate reproduced")
   matched_failures+=1;status="ORIGINAL_FAILURE_REPRODUCED"
   result=dict(error_type=type(exc).__name__,error=str(exc),traceback=traceback.format_exc())
  finally:transport=session.finish()
  need(transport==prior["transport"],"every original frame fullOwner endpoint mapping EOF and finish consumed")
  record=dict(index=index,id=sample["id"],status=status,case_pin=pin(path),transport=transport,
   unchanged_original_failure=prior["result"] if status=="ORIGINAL_FAILURE_REPRODUCED" else None,
   reproduced_result=result,observed_predicate_failures=current["events"])
  save(OUT/("case-%03d.json"%index),record)
  small={k:record[k] for k in ("index","id","status","case_pin","transport","observed_predicate_failures")}
  all_results.append(small)
  if current["events"]:all_differences.append(small)
  need(path.read_bytes()==raw,"original case bytes unchanged")
  need(os.statvfs(OUT).f_bavail*os.statvfs(OUT).f_frsize>=2<<30,"analysis unchanged2GiB disk reserve")
  need(int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))*1024>=2<<30,"analysis2GiB memory reserve")
  need(sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())<=128<<20,"separate complete analysis128MiB output cap")
 b.need=original_need
 run.check_sources(ROOT/"execution",original["source_files"])
 need({str(p):b.identity(p) for p in b.source_paths()}==before and Path(__file__).read_bytes()==raw_source and original_report_path.read_bytes()==raw_report and (ROOT/"report.json").read_bytes()==outer_raw,"all complete frozen producer and original actual report bytes unchanged")
 need((matched_passes,matched_failures)==(58,47),"full105 original success/failure population reproduced")
 summary=dict(schema="heptatorch.f64-saved105.failure-analysis.v1",status="PASS_REPRODUCTION_OF_ORIGINAL_58_SUCCESSES_AND_47_FAILURES",
  native_qualification=False,native_executed=False,Torch_executed=False,original_gate_still_failed=True,
  predicate_relaxations=0,actual_source=pin(__file__),original_native_report=pin(original_report_path),original_outer_report=pin(ROOT/"report.json"),
  actual_native_source=original["source_sha256"],actual_native_ELF=original["native_sha256"],
  cases=105,reproduced_successes=matched_passes,reproduced_failures=matched_failures,
  frames=sum(x["transport"]["frames"] for x in all_results),owners=sum(x["transport"]["owner_reads"] for x in all_results),
  maps=sum(x["transport"]["mapping_reads"] for x in all_results),results=all_results,initial_resource=current_resources,
  all_original_raw_frames_Owner_and_mapping_bytes_consumed=True,all_original_full_case_results_compared=True,
  complete_actual_reference_reverified=True,all_original_source_bytes_unchanged=True,elapsed_seconds=time.monotonic()-started)
 save(OUT/"report.json",summary);save(OUT/"failure-details.json",all_differences)
 print(json.dumps({k:summary[k] for k in ("status","cases","reproduced_successes","reproduced_failures","frames","owners","elapsed_seconds")}),flush=True)
if __name__=="__main__":main()
