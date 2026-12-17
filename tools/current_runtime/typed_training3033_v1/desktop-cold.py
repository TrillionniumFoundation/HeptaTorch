#!/usr/bin/env python3
import hashlib,importlib.util,json,sys
from pathlib import Path,PurePosixPath
R=Path("/data/heptatorch-root-typed3033-cold-v1")
ORIGINAL=Path("/data/heptatorch-root-typed3033-source-v1")
P=Path("/data/heptatorch-root26f138-r33-native2743/new2743/project")
A=Path("/data/heptatorch-root-layout2970-cold-v1/paired/composed/aggregate.hepta")
T=Path("/data/heptatorch-native-combined2806-retained160-candidate-v1/paired/native-first/toolchain")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):
 with p.open("x") as f:f.write(json.dumps(x,sort_keys=True,indent=2)+"\n")
def complete(r):
 return r.get("started") is True and r.get("exit_code")==0 and r.get("stdout_EOF") is True and r.get("stderr_EOF") is True and r.get("stderr_bytes")==0 and r.get("forced_cleanup") is False and not any(r.get(k) for k in ("timed_out","execution_error","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
raw=sys.stdin.buffer.read();assert pin(raw)==dict(bytes=37421,sha256="6478093525fe2e95b841bb6f52b1c51458c3f411e973620923a7f30e4b05a9ef")
original_packet=(ORIGINAL/"packet.json").read_bytes();assert pin(original_packet)==dict(bytes=622675,sha256="a88d92991656f721230f3cb91f333fe84f9b3f356ae745b49a8b7b4890a2797f")
source_only=(ORIGINAL/"emitted/aggregate.hepta").read_bytes();expected_source=dict(bytes=9933377,sha256="4d8699975dbb49f11f90109bdba7b9e36b031b49e179dad7809e2dfab36113e7");assert pin(source_only)==expected_source
old=json.loads(original_packet);payload=json.loads(raw);assert len(old["files"])==34 and len(payload["files"])==5
R.mkdir();S=R/"source";S.mkdir();(R/"build-packet.json").write_bytes(raw);inputs={};old_inputs={}
for origin,rows in (("original",old["files"]),("build",payload["files"])):
 for row in rows:
  name=row["name"];parts=PurePosixPath(name);assert not parts.is_absolute() and ".." not in parts.parts and "." not in parts.parts and str(parts)==name and name not in inputs
  b=row["text"].encode();assert pin(b)==dict(bytes=row["bytes"],sha256=row["sha256"])
  assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["blob"]
  if origin=="original":
   assert (ORIGINAL/"source"/name).read_bytes()==b;old_inputs[name]=pin(b)
  path=S/name;path.parent.mkdir(parents=True,exist_ok=True)
  with path.open("xb") as f:f.write(b)
  assert path.read_bytes()==b and path.stat().st_nlink==1
  if name.endswith(".py"):compile(b,str(path),"exec")
  inputs[name]=pin(b)
assert pin(A.read_bytes())==dict(bytes=9708168,sha256="f2f3aff34f2c672ead4c1addad55e99973ea55a7c62d7b8f2c8c562cc9136aa7")
deps=json.loads((S/"build-dependencies.json").read_bytes())
for name,want in deps["project_inputs"].items():assert pin((P/name).read_bytes())==want
for name,file in (("compiler","stack-module-compiler"),("linker_image16","stack-linker-session")):assert pin((T/file).read_bytes())==deps[name]
assert pin((S/"process.py").read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
sp=importlib.util.spec_from_file_location("typed3033_process",S/"process.py");process=importlib.util.module_from_spec(sp);sp.loader.exec_module(process)
d=R/"cold-process";d.mkdir()
argv=[sys.executable,"-I","-S","-B",str(S/"build.py"),"--project",str(P),"--parent",str(A),"--compiler",str(T/"stack-module-compiler"),"--linker-image16",str(T/"stack-linker-session"),"--output",str(R/"paired"),"--timeout","1800"]
save(R/"request.json",dict(argv=argv,build_packet=pin(raw),original_source_packet=pin(original_packet),all39_source_inputs=inputs,parent=pin(A.read_bytes()),expected_source=expected_source))
receipt=process.execute(argv,d,3600,cwd=R,mirror_stderr=True);save(R/"receipt.json",receipt);assert complete(receipt)
b=(R/"paired/report.json").read_bytes();report=json.loads(b)
assert report["status"]=="PASS_TYPED_MATMUL3033_PAIRED_COLD_BUILD_ONLY" and report["functions"]==3033 and report["source"]==expected_source and report["complete_products_identical"] and report["complete_parent_inverse"] and report["all_inputs_unchanged"]
assert (R/"paired/composed/aggregate.hepta").read_bytes()==source_only
for name,want in inputs.items():assert pin((S/name).read_bytes())==want
for name,want in old_inputs.items():assert pin((ORIGINAL/"source"/name).read_bytes())==want
assert (ORIGINAL/"packet.json").read_bytes()==original_packet and (ORIGINAL/"emitted/aggregate.hepta").read_bytes()==source_only
summary=dict(status="PASS_CURRENT3033_TWO_COLD_BUILDS",report=pin(b),source=report["source"],native_sha256=report["native_sha256"],products=report["paired_artifacts"],units=report["builds"]["native-first"]["units"],receipt=receipt,all_source_only_original_inputs_unchanged=True,runtime_qualified=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
save(R/"summary.json",summary);print(json.dumps({k:v for k,v in summary.items() if k!="receipt"}),flush=True)
