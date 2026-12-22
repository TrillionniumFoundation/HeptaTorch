#!/usr/bin/env python3
"""Run the original 992 finite F64 cases with an isolated fixed client/product pair."""
import hashlib,importlib.util,json,sys,time
from pathlib import Path
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
root=Path(sys.argv[1]);basis=root/"binary-basis";out=basis/"controller-v1";out.mkdir(exist_ok=False)
helper_path=root/"gradmode-controller.py";raw=helper_path.read_bytes()
if len(raw)!=6879 or hashlib.sha256(raw).hexdigest()!="a997d825fbf72ed313beb65172a3702b3ac6cce8a8a173619d67b2fceafcf1b5":raise ValueError("fixed acceptance helper differs")
h=load("fixed_domain_acceptance",helper_path);h.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated unoptimized execution")
watched={};trees={};h.watch(helper_path,watched);h.watch(Path(__file__),watched)
stage=json.loads(h.watch(basis/"restoration-v1/report.json",watched));config=json.loads(h.watch(root/"request.json",watched))
for record in stage["selected_original_members"].values():h.watch(Path(record["path"]),watched,record)
for record in config["products"].values():h.watch(Path(record["path"]),watched,record)
h.watch(Path(config["build_report"]["path"]),watched,config["build_report"])
for name,p in config["module_pins"].items():h.watch(root/"client/heptatorch"/name,watched,p)
source=basis/"tests/f64_scalar_binary_vjp_v2"
for p in sorted(source.rglob("*")):
 if p.is_file():h.watch(p,watched)
for p in sorted((basis/"driver").rglob("*")):
 if p.is_file():h.watch(p,watched)
sup=h.load_module("fixed_owned_phase_supervisor",root/"source/process_supervisor.py",watched,{"bytes":29904,"sha256":"6ac8543ead72b7271e0212ea3663fd27b2ee817d541e43062749219b4d300d39"})
reader=h.load_module("fixed_frame_reader",root/"source/records.py",watched,config["source_pins"]["records.py"])
h.save(out/"inputs-before.json",watched)
driver=stage["driver"];adapter=stage["adapter"];request=stage["request"]
argv=[sys.executable,"-I","-S","-B",adapter["path"],driver["path"],request["path"],driver["sha256"]]
h.save(out/"request.json",{"argv":argv,"timeout_seconds":900,"automatic_retry":False,"new_Torch_execution_requested":False,"original_driver_literal_changes":1,"original_driver_inverse":True,"new_native":config["products"],"frontend":config["module_pins"]})
start=time.monotonic()
with (out/"stdout.bin").open("xb") as stdout,(out/"stderr.bin").open("xb") as stderr:terminal=sup.supervise(argv,stdout,stderr,900)
terminal["stdout"]=h.pin((out/"stdout.bin").read_bytes());terminal["stderr"]=h.pin((out/"stderr.bin").read_bytes());h.save(out/"terminal.json",terminal)
for name in ("request.json","stdout.bin","stderr.bin","terminal.json"):h.watch(out/name,watched)
h.need(terminal["started"] and not terminal["timed_out"] and not terminal["interrupted"] and terminal["supervisor_reaped"] and terminal["all_owned_children_reaped"] and terminal["cleanup_complete"] and terminal["remaining"]==[],"unclean actual phase")
h.need(terminal["exit_code"] in (0,1) and terminal["stderr"]["bytes"]==0,"actual driver failure")
actual=basis/"actual992-v1";h.accept_tree(actual,watched,trees)
report=json.loads(h.watch(actual/"report.json",watched));h.need(report["distinct_cases"]==992 and report["client_variant"]==config["module_pins"],"actual population/client differs")
obs=h.load_module("frozen_binary_comparer",source/"run.py",watched,{"bytes":14172,"sha256":"198820008d36b71521289b43f9109e31a318f75fff0ed4d712645cd34dfab4b0"})
groups=[];totals={"sessions":0,"frames":0,"commands":0};cleanup=[]
for label,rpath,count in [("original976",basis/"reference-v1/results.json",976),("zero_axis16",basis/"zero-axis-controls-v1-results/reference/results.json",16)]:
 reference=json.loads(h.watch(rpath,watched));native=json.loads(h.watch(actual/label/"capture/results.json",watched));comparison=json.loads(h.watch(actual/label/"comparison/report.json",watched))
 h.need(len(reference["results"])==len(native["results"])==count,"complete case set")
 rows=[]
 for i,(ref,got) in enumerate(zip(reference["results"],native["results"],strict=True)):
  h.need(ref["id"]==got["id"],"case order changed");ds=obs.differences(ref,got,ref["dtype"]);rows.append({"id":ref["id"],"passed":not ds,"differences":ds})
  h.need(json.loads(h.watch(actual/label/"capture/cases"/("%04d.json"%i),watched))==got,"case aggregate changed")
  if got.get("cleanup_error") is not None:cleanup.append({"population":label,"id":got["id"],"error":got["cleanup_error"]})
  trace=actual/label/"capture/traces"/("%04d"%i)
  records={p.name:h.watch(p,watched) for p in trace.iterdir() if p.is_file()}
  info=reader.verify_trace(records,{k:config["products"]["heptatorch"][k] for k in ("bytes","sha256")})
  for key in totals:totals[key]+=info[key]
 h.need(rows==comparison["rows"] and sum(r["passed"] for r in rows)==comparison["passed"],"frozen complete field comparison changed")
 h.need(comparison["reference"]==h.pin(rpath.read_bytes()),"original real reference changed")
 groups.append({"population":label,"cases":count,"passed":comparison["passed"],"comparison":h.pin((actual/label/"comparison/report.json").read_bytes()),"case_order_and_all_original_fields_verified":True})
h.need(totals["sessions"]==992,"all native sessions required")
for p,s in list(watched.items()):h.watch(Path(p),watched,s)
for p,ns in trees.items():h.need(h.names(Path(p))==ns,"accepted output membership changed")
passed=all(g["passed"]==g["cases"] for g in groups) and not cleanup
h.need(report["passed"]==passed and terminal["exit_code"]==int(not passed),"exit and exact comparator mismatch")
h.save(out/"inputs-and-results-after.json",watched);h.save(out/"accepted-output-trees.json",trees)
final={"schema":"heptatorch.merged35.frozen-f64-992.r39.v1","status":"PASS" if passed else "FAIL_COMPATIBILITY_PRESERVED","groups":groups,"distinct_cases":992,"wire":totals,"cleanup_errors":cleanup,"products":config["products"],"frontend":config["module_pins"],"original_comparer_observer_matrices_references_unchanged":True,"original_driver_only_TASK_path_relocated":True,"original_driver_full_inverse":True,"all_input_accepted_output_bytes_nine_fields_and_membership_unchanged":True,"accepted_files":len(watched),"actual_native_executed":True,"actual_Torch_executed":False,"native_qualification_transferred_from_other_image":False,"all17_full_rewrite_gates":"HOLD","full_pytorch_rewrite_complete":False,"seconds":time.monotonic()-start}
h.save(out/"report.json",final)
print(json.dumps({"status":final["status"],"groups":groups,"wire":totals,"report":{"path":str(out/"report.json"),**h.pin((out/"report.json").read_bytes())}},sort_keys=True),flush=True)
raise SystemExit(0 if passed else 1)
