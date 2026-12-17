#!/usr/bin/env python3
import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path,PurePosixPath
R=Path("/data/heptatorch-root-typed3033-source-v1")
P=Path("/data/heptatorch-root-layout2970-cold-v1/paired/composed/aggregate.hepta")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):
 with p.open("x") as f:f.write(json.dumps(x,sort_keys=True,indent=2)+"\n")
def complete(r):
 return r.get("started") is True and r.get("exit_code")==0 and r.get("stdout_EOF") is True and r.get("stderr_EOF") is True and r.get("stderr_bytes")==0 and r.get("forced_cleanup") is False and not any(r.get(k) for k in ("timed_out","execution_error","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
raw=sys.stdin.buffer.read();assert pin(raw)==dict(bytes=622675,sha256="a88d92991656f721230f3cb91f333fe84f9b3f356ae745b49a8b7b4890a2797f")
payload=json.loads(raw);R.mkdir();S=R/"source";S.mkdir();(R/"packet.json").write_bytes(raw);inputs={}
for row in payload["files"]:
 name=row["name"];parts=PurePosixPath(name);assert not parts.is_absolute() and ".." not in parts.parts and "." not in parts.parts and str(parts)==name and name not in inputs
 b=row["text"].encode();assert pin(b)==dict(bytes=row["bytes"],sha256=row["sha256"])
 assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["blob"]
 path=S/name;path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(b)
 assert path.read_bytes()==b and path.stat().st_nlink==1
 if name.endswith(".py"):compile(b,str(path),"exec")
 inputs[name]=pin(b)
assert pin(P.read_bytes())==dict(bytes=9708168,sha256="f2f3aff34f2c672ead4c1addad55e99973ea55a7c62d7b8f2c8c562cc9136aa7")
assert pin((S/"process.py").read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
spec=importlib.util.spec_from_file_location("typed3033_process",S/"process.py");process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
D=R/"source-process";D.mkdir();argv=[sys.executable,"-I","-S","-B",str(S/"compose.py"),"--parent",str(P),"--output",str(R/"emitted")]
save(R/"request.json",dict(argv=argv,packet=pin(raw),inputs=inputs,parent=pin(P.read_bytes())))
receipt=process.execute(argv,D,300,cwd=R,mirror_stderr=True);save(R/"receipt.json",receipt);assert complete(receipt)
report=json.loads((R/"emitted/source-admission.json").read_bytes());assert report["status"]=="PASS_COMPLETE_SOURCE_INVERSE" and report["functions"]==3033 and report["whole_parent_inverse"] and report["complete_parent_inverse"]
assert pin((R/"emitted/aggregate.hepta").read_bytes())==report["source"]
for name,want in inputs.items():assert pin((S/name).read_bytes())==want
summary=dict(status="PASS_TYPED3033_COMPLETE_ORDERED_SOURCE",source=report["source"],source_report=pin((R/"emitted/source-admission.json").read_bytes()),receipt=receipt,native_executed=False,runtime_qualified=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
save(R/"summary.json",summary);print(json.dumps({k:v for k,v in summary.items() if k!="receipt"}),flush=True)
