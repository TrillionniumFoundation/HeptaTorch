#!/usr/bin/env python3
"""Verify or execute the byte-identical original 72 controls on the corrected native image."""
import argparse,json,subprocess,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from portable import WATCH,archive,encoded,need,pin,put,read,source_inputs,stable,tree
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--mode",choices=("verify","original72"),required=True)
for n in("inputs-sha256","reconstructed","native","output"):p.add_argument("--"+n,required=True)
a=p.parse_args();P=Path(__file__).resolve().parent;I,C=source_inputs(P,a.inputs_sha256);R=Path(a.reconstructed).absolute();tree(R/"candidate",C["after_source62"]);tree(R/"original57-client14",C["original57_client14"]);N=Path(a.native).absolute();read(N,C["native"])
O=Path(a.output).absolute();need(not O.exists(),"fresh control output");O.mkdir(parents=True);data=archive(read(P/"original72-controls.tar.xz"),C["original72_controls"])
for n,b in data.items():put(O/"controls"/n,b)
need(tree(O/"controls",C["original72_controls"])==data,"all original control bytes");report={"schema":"heptatorch.f64-highrank.portable-original72.r46.v1","mode":a.mode,"original_all_controls_and_predicates_unchanged":True,"native":C["native"],"source_files":62,"original57_client_files":14,"controls":len(data),"full_pytorch_rewrite_complete":False}
if a.mode=="original72":
 argv=[sys.executable,"-I","-B","-S",str(O/"controls/run.py"),"--client",str(R/"original57-client14"),"--binary",str(N),"--expected-image-sha256",C["native"]["sha256"],"--inputs-sha256",C["original72_controls"]["INPUTS.json"]["sha256"],"--output",str(O/"actual")]
 started=time.monotonic();p=subprocess.run(argv,capture_output=True,timeout=1800,env={"PATH":""});report["process"]={"argv":argv,"exit_code":p.returncode,"stdout":put(O/"stdout.bin",p.stdout),"stderr":put(O/"stderr.bin",p.stderr),"stdout_EOF":True,"stderr_EOF":True,"seconds":time.monotonic()-started};actual=json.loads(read(O/"actual/REPORT.json"));need(p.returncode==0 and actual["status"]=="PASS_ALL72_EXACT_CLIENT14_ADMISSION"and actual["cases"]==actual["passed"]==actual["life"]==actual["wire"]==72,"all original72 owner/numeric/replay predicates");report.update(status="PASS_ORIGINAL72_ACTUAL_EXECUTION",cases=72,passed=72,life=72,wire=72,report={"path":str(O/"actual/REPORT.json"),**pin(read(O/"actual/REPORT.json"))})
else:report.update(status="PASS_ORIGINAL72_PACKET_VERIFIED_NATIVE_NOT_RUN",behavior_executed=False)
stable();report["all_bound_bytes_and_nine_fields_unchanged"]=True;report["inputs"]=WATCH;rp=put(O/"REPORT.json",encoded(report));print(json.dumps({"status":report["status"],"report":rp}),flush=True)
