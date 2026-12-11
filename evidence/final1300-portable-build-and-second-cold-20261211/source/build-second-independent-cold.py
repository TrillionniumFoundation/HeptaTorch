#!/usr/bin/env python3
"""A second actual cold build of final1300; original tools, inputs and limits."""
import hashlib,json,os,stat,struct,sys,time,traceback,types
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch"
E=B/"integrated-retaintrue-math1300-draft-v1";FIRST=E/"native-build-v1";O=E/"native-build-v2"
PROFILE=B/"continuation-inputs/admit-integrated-retaintrue1300-full800-v3.py"
PROFILE_SHA="e59ffd9bb43b24b31750e00b199971a2bfcf84aaf643e4d6237ea8f5fbfa49b7"
WATCH={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise ValueError(m)
def bind(path,pin=None):
 path=Path(path);a=path.lstat();raw=path.read_bytes();z=path.lstat()
 sig=lambda q:(q.st_dev,q.st_ino,q.st_mode,q.st_nlink,q.st_size,q.st_mtime_ns,q.st_ctime_ns)
 need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"entire stable pinned cold input "+str(path))
 row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode))
 need(str(path)not in WATCH or WATCH[str(path)]==row,"unchanged complete cold input "+str(path));WATCH[str(path)]=row;return raw
def write(path,raw):
 with path.open("xb")as f:f.write(raw)
def save(name,value):write(O/name,enc(value))
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"same isolated CPython")
 O.mkdir(exist_ok=False);started=time.monotonic();bind(Path(__file__).resolve())
 raw=bind(PROFILE,PROFILE_SHA);profile=types.ModuleType("root_final1300_second_cold_admission");profile.__file__=str(PROFILE);sys.modules[profile.__name__]=profile
 exec(compile(raw,str(PROFILE),"exec",dont_inherit=True,optimize=0),profile.__dict__)
 trace=profile.Inputs(bind)
 first,first_proof=profile.admit_cold(FIRST/"cold",trace)
 helper=profile.load(profile.ANCESTRY,profile.ANCESTRY_SHA,"second_cold_actual_source_helper",trace)
 source,source_proof=helper.admit(trace.bind)
 need(sha(source)==profile.SOURCE and source==trace.bind(FIRST/"cold/runtime.hepta",profile.SOURCE),"complete own source before independent cold")
 invocation=json.loads(trace.bind(FIRST/"invocation.json","f4e4b698db5a67b0f6ad2ee53a68a61e8eb3b1a57436627ff50ec62559a43398"))
 original_gate=json.loads(trace.bind(FIRST/"complete-source-admission.json","3a44ac8f8cc85987726723a4010cf5ae0a1b5785062c0403c9237315f29f98ab"))
 need(original_gate["required_available_bytes"]==16*(1<<30)and original_gate["outer_timeout_seconds"]==3600 and original_gate["per_native_tool_timeout_seconds"]==120,"original cold resource and timeout requirements")
 storage=os.statvfs(B);available=storage.f_bavail*storage.f_frsize
 need(available>=original_gate["required_available_bytes"],"original16GiB available-space gate")
 builder=profile.load(profile.S/"build.py",profile.BUILDER_SHA,"second_cold_unchanged_builder",trace)
 need(builder.LIMITS==invocation["original_limits"]==first["limits"]and invocation["per_native_tool_timeout_seconds"]==120 and invocation["objects_reused"]is False,"unchanged original tools and limits")
 argv=list(invocation["argv"]);need(len(argv)==10 and argv[-2:] ==["--output",str(FIRST/"cold")],"entire original argv")
 argv[-1]=str(O/"cold")
 need(argv[:-1]==invocation["argv"][:-1]and not(O/"cold").exists(),"only fresh output location changes")
 save("invocation.json",dict(original_invocation_sha256=sha(enc(invocation)),original_argv=invocation["argv"],argv=argv,source_sha256=profile.SOURCE,builder_sha256=profile.BUILDER_SHA,required_available_bytes=original_gate["required_available_bytes"],actual_available_bytes=available,outer_timeout_seconds=3600,per_native_tool_timeout_seconds=120,objects_reused=False,full800_reexecuted_here=False,runtime_execution_requested=False))
 print(json.dumps(dict(stage="second-independent-cold-build",functions=1300,units=26,source_sha256=profile.SOURCE,objects_reused=False)),flush=True)
 need(builder.main(argv)==0,"entire original compiler and linker build accepted")

 original=trace.bind(profile.READER,profile.READER_SHA)
 a=original.index(b"def admit_build(repo, directory):\n");z=original.index(b"\ndef ",a+4);body=original[a:z]
 need(sha(body)==profile.FINAL_CONFIG["original_admit_function_sha256"],"complete original cold physical verifier")
 before='builder = load("unified_build_checks", repo / "tools/current_runtime/build.py")'
 after='builder = load("unified_build_checks", S / "build.py")'
 text=body.decode();need(text.count(before)==1,"exact support-aware builder import")
 derived=text.replace(before,after,1);need(derived.count(after)==1 and derived.replace(after,before,1).encode()==body,"whole original build verifier inverse")
 def captured_load(name,path):
  pins={profile.S/"build.py":profile.BUILDER_SHA,profile.INSPECTOR:profile.INSPECTOR_SHA}
  need(path in pins,"exact original native build dependency");return profile.load(path,pins[path],name,trace)
 ns=dict(__name__="second_independent_cold_complete_physical_verifier",load=captured_load,S=profile.S,json=json,struct=struct,sha=sha)
 exec(compile(derived,str(profile.READER)+"#same-support-aware-builder","exec",dont_inherit=True,optimize=0),ns)
 second,physical=ns["admit_build"](R,O/"cold")
 for path,data in physical.items():need(trace.bind(path,sha(data))==data,"whole actual second cold physical input")
 need(second["source_sha256"]==profile.SOURCE and second["functions"]==1300 and len(second["units"])==26 and len(second["processes"])==27
      and second["objects_reused"]is False and second["runtime_qualified"]is False and second["result_executable_executed"]is False,"independent complete second26-object build only")
 need(second["native_sha256"]==first["native_sha256"]and second["stack"]==first["stack"]and second["limits"]==first["limits"],"exact same complete image and original stack limits")
 comparisons=[]
 for old,new in zip(first["units"],second["units"],strict=True):
  name=new["name"];need(old==new,"entire deterministic unit record")
  p=FIRST/"cold"/(name+".o");q=O/"cold"/(name+".o")
  b0=trace.bind(p,old["object_sha256"]);b1=trace.bind(q,new["object_sha256"])
  need(b0==b1 and p.stat().st_ino!=q.stat().st_ino,"independent actual objects with entire equal bytes")
  comparisons.append(dict(name=name,bytes=len(b1),sha256=sha(b1),independent_file_identity=True,complete_bytes_equal=True))
 for name in ("runtime.hepta","manifest.json","link.request.bin","heptatorch"):
  p=FIRST/"cold"/name;q=O/"cold"/name
  b0=trace.bind(p);b1=trace.bind(q)
  need(b0==b1 and p.stat().st_ino!=q.stat().st_ino,"entire independent equal source/link/image "+name)
 trace.recheck()
 save("complete-inputs.json",trace.files)
 save("complete-build-verifier-inverse.json",dict(original_module_sha256=sha(original),original_function_sha256=sha(body),derived_function_sha256=sha(derived.encode()),complete_function_inverse=True,edits=[dict(before=before,after=after,count=1)]))
 save("source-and-first-cold-admission.json",dict(source_proof=source_proof,first_cold=first_proof,full800_recomputed_here=False,source_sha256=profile.SOURCE,numerical_qualification_transferred=False))
 result=dict(status="PASS_FINAL1300_SECOND_INDEPENDENT_COLD_AND_COMPLETE_OBJECT_IMAGE_REPRODUCTION_ONLY",source_sha256=profile.SOURCE,native_sha256=second["native_sha256"],functions=1300,independent_cold_builds=2,second_cold_units=26,second_cold_processes=27,first_build_sha256=sha(bind(FIRST/"cold/build.json")),second_build_sha256=sha(bind(O/"cold/build.json")),native_bytes=second["native_bytes"],all26_complete_object_bytes_equal=True,entire_link_request_and_image_equal=True,independent_file_identities=True,objects_reused=False,original_outer_timeout_seconds=3600,original_per_tool_timeout_seconds=120,all_original_limits_preserved=True,all_inputs_unchanged=True,complete_object_comparisons=comparisons,native_runtime_executed=False,source_full800_recomputed_here=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False,seconds=time.monotonic()-started)
 save("report.json",result);print(json.dumps({k:result[k]for k in ("status","source_sha256","native_sha256","functions","independent_cold_builds","second_build_sha256","seconds")},sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists()and not(O/"failure.json").exists():save("failure.json",dict(status="FAIL_SECOND_COLD_ONLY",traceback=traceback.format_exc(),runtime_execution_requested=False))
  raise
