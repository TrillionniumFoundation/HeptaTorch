"""Verify the immutable failed-cold record package only. No source/compiler/native execution."""
import argparse,hashlib,json,pathlib,sys
P=pathlib.Path
INDEX={"bytes":28817,"sha256":"b514b98dad162df4256d4b12b62eb4e07ea4f8fa6b735156ee99b52b573354e0"}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--root",type=P,default=P(__file__).absolute().parent);a=ap.parse_args()
 root=a.root.absolute();raw=(root/"RECORDS_INDEX.json").read_bytes();need(pin(raw)==INDEX,"fixed complete index")
 ix=json.loads(raw);need(ix["files_count"]==75 and len(ix["files"])==75,"all75 originals")
 bodies={};original={}
 for e in ix["files"]:
  n=e["path"];p=P(n);need(not p.is_absolute()and ".."not in p.parts and str(p)==n and n not in bodies,"unique normalized member")
  b=(root/p).read_bytes();need(pin(b)==ident(e),"whole member "+n)
  need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==e["git_blob_sha"],"Git object "+n)
  bodies[n]=b
  path=e["original_path"]
  if path in original:need(original[path]==b,"same original path content")
  original[path]=b
 need(sum(len(b)for b in bodies.values())==ix["total_bytes"],"complete byte count")
 def J(n):return json.loads(bodies[n])
 def lookup(e):
  b=original[e["path"]];need(pin(b)==ident(e),"complete recorded original");return b
 r=J("records/original-cold-v1/REPORT.json");build=J("records/original-cold-v1/cold/build.json")
 I=J("source/STATIC_SOURCE_INDEX.json");need(pin(bodies["source/STATIC_SOURCE_INDEX.json"])==ident(r["source_index"]),"same complete new source")
 need(r["status"]=="FAIL_CUMULATIVE_SOURCE_ORIGINAL64_COLD"and r["native_executed"]is False and r["compiler_executed"]is True,"preserved actual failure")
 need(build["status"]=="FAIL"and build["error"]=="native tool refused: f64_normalization_low_r46_v1","precise original compiler refusal")
 need(len(build["processes"])==len(r["children"])==46 and len(build["units"])==45 and build["units_planned"]==64,"complete started population")
 need(build["limits"]==r["all14limits"]==I["limits"]and len(build["limits"])==14,"unchanged fourteen limits")
 proof=J("records/failed-complete-readback-v1/COMPLETE46_ORIGINAL_INVOCATIONS.json");physical=J("records/failed-complete-readback-v1/ALL_ORIGINAL_PHYSICAL_FILES.json")
 need(proof["all_input_output_bytes_checked"]is True and len(proof["invocations"])==46,"whole original invocation index")
 need(physical["files_count"]==len(physical["files"])==244 and physical["total_bytes"]==77617916,"all original physical records")
 need(sum(e["bytes"]for e in physical["files"].values())==physical["total_bytes"],"physical byte sum")
 for i,(p,c,row)in enumerate(zip(build["processes"],r["children"],proof["invocations"])):
  need(row["position"]==i+1 and row["original_process"]==p and row["original_child"]==c,"original process mapping")
  need(p["started"]and p["stdout_EOF"]and p["stderr_EOF"]and not p.get("timed_out",False),"complete process streams")
  need(p["stderr_bytes"]==0,"original empty compiler diagnostic")
  for key in("source","stdout","stderr"):
   e=row[key];need(ident(physical["files"][e["path"]])==ident(e),"complete raw-product physical identity")
  need(ident(row["source"])==dict(bytes=p["input_bytes"],sha256=p["input_sha256"]),"whole compiler request")
  need(ident(row["stdout"])==dict(bytes=p["stdout_bytes"],sha256=p["stdout_sha256"]),"whole compiler output")
  if i<45:
   unit=build["units"][i];need(p["exit_code"]==0 and unit["name"]==p["name"]and unit["source_sha256"]==p["input_sha256"],"successful original unit")
   need(unit["object_bytes"]==p["stdout_bytes"]and unit["object_sha256"]==p["stdout_sha256"],"successful original object")
  else:need(p["name"]=="f64_normalization_low_r46_v1"and p["exit_code"]==2 and p["stdout_bytes"]==0,"preserved failed unit")
 need(pin(bodies["records/original-cold-v1/cold/f64_normalization_low_r46_v1.hepta"])==ident(proof["invocations"][-1]["source"]),"complete rejected source unit")
 need(bodies["records/original-cold-v1/cold/f64_normalization_low_r46_v1.o"]==b""and bodies["records/original-cold-v1/cold/f64_normalization_low_r46_v1.stderr"]==b"","exact empty native streams")
 ar=J("records/operator-cold-v1/RECEIPT.json");q=json.loads(lookup(ar["request"]));obs=json.loads(lookup(ar["observed_cgroup"]))
 need(ar["exit_code"]==1 and ar["output_complete"]and ar["observation_check"]and not ar["supervisor_timeout"]and ar["error"]is None,"genuine failed actual receipt")
 need(ar["timeout_seconds"]==q["timeout_seconds"]==obs["runtime_max_seconds"]==600 and ar["memory_max_bytes"]==q["memory_max_bytes"]==4294967296 and obs["memory_max"]=="4294967296","actual original cgroup limits")
 need(q["command"]==ar["command"]==obs["actual_command"]and q["cwd"]==ar["cwd"]==obs["cwd"]and q["env"]=={},"whole command/cwd/environment")
 need(obs["request"]==pin(lookup(ar["request"])),"observed complete request")
 for k in("request","launch","observed_cgroup","unit_before","unit_after","stdout","stderr","stdin"):lookup(ar[k])
 original_op=J("records/operator-cold-v1/ALL_ARTIFACTS.json")
 need(len(original_op["files"])==15,"all original supervisor artifacts")
 for e in original_op["files"].values():lookup(e)
 need(json.loads(lookup(ar["stdout"]).splitlines()[-1])["report"]==J("records/original-cold-v1/HANDOFF.json")["report"],"terminal original report")
 need(lookup(J("records/original-cold-v1/HANDOFF.json")["report"])==bodies["records/original-cold-v1/REPORT.json"],"whole original terminal report bytes")
 need(lookup(ar["stdin"])==bodies["controls/controls-v1/REQUEST.json"]==bodies["records/original-cold-v1/REQUEST.raw.json"],"whole original stdin")
 rr=J("records/failed-complete-readback-v1/REPORT.json");actual=J("records/readback-supervisor-v1/ACTUAL.json")
 need(rr["status"]=="PASS_COMPLETE_FAILED_COLD_RECORD_READBACK_ONLY"and rr["compiler_executed"]is False and rr["native_executed"]is False and rr["link_started"]is False and rr["native_product_present"]is False,"record-only host readback")
 need(actual["exit_code"]==0 and actual["output_complete"]and not actual["supervisor_timeout"]and actual["error"]is None,"actual readonly collector completion")
 need(rr["successful_compilations"]==45 and rr["failed_compilations"]==1 and rr["invocations"]==46,"record counts remain failed")
 for k in("request","stdout","stderr"):lookup(actual[k])
 need(J("preparation/materialize-actual-v1/ACTUAL.json")["exit_code"]==1 and J("preparation/materialize-actual-v2/ACTUAL.json")["exit_code"]==0,"both metadata-control attempts preserved")
 need(J("records/preflight-supervisor-v1/ACTUAL.json")["exit_code"]==0 and J("records/readonly-preflight-v1/REPORT.json")["status"]=="PASS_READONLY_LATEST7F_PUBLIC_BRIDGE_COLD_BINDING","preceding readonly prefix actual")
 result=dict(status="PASS_IMMUTABLE_FAILED_RECORDS_ONLY",files=75,total_bytes=ix["total_bytes"],original_physical_files=244,original_physical_bytes=77617916,original_cold_result="FAIL",successful_compile_processes=45,failed_compile_processes=1,link_started=False,native_executed=False,raw_objects_reexecuted_or_refetched=False,source_predicates_reexecuted=False,qualification_inherited=False)
 print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
