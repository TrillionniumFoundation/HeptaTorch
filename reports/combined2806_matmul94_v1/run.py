#!/usr/bin/env python3
import ast,hashlib,importlib.util,json,sys
from pathlib import Path
R=Path("/tmp/heptatorch-root-combined2806-matmul94-v1");P=R/"source-packet.json"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def save(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2)+"\n")
raw=P.read_bytes();need(hashlib.sha256(raw).hexdigest()=="75cb035e69958ee970063d0fde890e5a1ec204f377464629fe4fff795b1fe89f","whole original94 source packet")
packet=json.loads(raw);source=R/"source";source.mkdir();need(len(packet["files"])==13,"all13 exact observer source files")
for name,row in packet["files"].items():
 b=row["text"].encode();need(pin(b)=={k:row[k] for k in ("bytes","sha256")} and Path(name).name==name,"whole original observer bytes")
 if name.endswith(".py"):ast.parse(b,filename=name)
 with (source/name).open("xb") as f:f.write(b)
proof=json.loads((source/"combined-build-identity-inverse.json").read_bytes());body=(source/"probe.py").read_text()
for e in reversed(proof["edits"]):
 need(body.count(e["after"])==e["count"],"whole observer inverse occurrence");body=body.replace(e["after"],e["before"])
need(body.encode()==(source/"basis-probe2789.py").read_bytes(),"whole original94 observer restored")
sup=Path("/tmp/heptatorch-root-combined2806-v1/source/leaf/process.py")
need(pin(sup.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original supervisor")
spec=importlib.util.spec_from_file_location("root_combined94_process",sup);process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
(R/"process").mkdir()
argv=[sys.executable,"-I","-S","-B",str(source/"probe.py"),"--build-directory","/tmp/heptatorch-root-combined2806-v1/paired-v1/native-first","--expected-source-sha256","5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e","--output",str(R/"native94")]
save(R/"request.json",dict(argv=argv,source_packet=pin(raw),whole_observer_inverse=True))
receipt=process.execute(argv,R/"process",1800,cwd=R,mirror_stderr=True);save(R/"receipt.json",receipt)
raw=(R/"native94/report.json").read_bytes();j=json.loads(raw)
summary=dict(status="PASS_ACTUAL_COMBINED2806_NORMAL94" if receipt.get("exit_code")==0 and not j["failed_cases"] else "FAIL_ACTUAL_COMBINED2806_NORMAL94",source=j["source"],native=j["native"],cases=j["cases"],failed_cases=j["failed_cases"],frames=j["frames"],whole_Owner_endpoints=j["complete_Owner_endpoints"],native_report=pin(raw),receipt=receipt,numeric_qualification=False,full_pytorch_rewrite_complete=False)
save(R/"summary.json",summary);print(json.dumps({k:v for k,v in summary.items() if k!="receipt"}),flush=True)
need(receipt.get("started") is True and receipt.get("exit_code")==0 and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True and receipt.get("stderr_bytes")==0 and receipt.get("forced_cleanup") is False and not any(receipt.get(k) for k in ("timed_out","execution_error","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"actual original94 success")
need(j["cases"]==94 and j["failed_cases"]==[] and j["status"]=="PASS_ALL_NORMAL_CASES_AND_COMPLETE_SELECTED_OWNER","all original94 cases")
