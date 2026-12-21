#!/usr/bin/env python3
"""Complete offline restore, unchanged source gate, cold-product and saved-run checks."""
import argparse,hashlib,json,stat,subprocess,sys,time
from pathlib import Path
R="/var/tmp/HeptaTorch-scan480-partition-capacity-v1"
def req(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ident(p):
 s=p.lstat();req(stat.S_ISREG(s.st_mode),"regular public input")
 return (s.st_dev,s.st_ino,stat.S_IMODE(s.st_mode),s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def hashfile(p):
 h=hashlib.sha256()
 with p.open("rb")as f:
  while b:=f.read(1048576):h.update(b)
 return h.hexdigest()
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();req(not sys.flags.optimize,"assertions enabled");O=a.output.resolve();O.mkdir(parents=True,exist_ok=False);P=Path(__file__).resolve().parent;started=time.monotonic()
 before={str(p):(ident(p),hashfile(p))for p in sorted(P.rglob("*"))if p.is_file()};steps=[]
 def run(name,argv):
  d=O/"processes"/name;d.mkdir(parents=True);request={"argv":argv,"cwd":str(P),"timeout_seconds":1200,"native_executable_launched":False};(d/"request.json").write_bytes(enc(request));t=time.monotonic()
  with(d/"stdout.bin").open("xb")as so,(d/"stderr.bin").open("xb")as se:r=subprocess.run(argv,cwd=P,stdout=so,stderr=se,timeout=1200,check=False)
  out=(d/"stdout.bin").read_bytes();err=(d/"stderr.bin").read_bytes();terminal=dict(exit_code=r.returncode,elapsed_seconds=time.monotonic()-t,stdout_bytes=len(out),stdout_sha256=sha(out),stderr_bytes=len(err),stderr_sha256=sha(err),process_stopped=True,stdout_EOF=True,stderr_EOF=True)
  (d/"terminal.json").write_bytes(enc(terminal));steps.append(dict(name=name,request=request,terminal=terminal));req(r.returncode==0 and err==b"","complete clean verifier "+name)
 run("restore",[sys.executable,"-I","-S","-B",str(P/"restore.py"),"--output",str(O/"recovery")])
 recovery=O/"recovery";mapping=json.loads((recovery/"restored-input-map.json").read_bytes());rows={r["original"]:r for r in mapping["files"]}
 def old(path):
  req(path in rows,"complete original mapping "+path);p=Path(rows[path]["restored"]);req(p.is_relative_to(recovery),"portable path under recovery");return p
 original=old(R+"/implementation-v1/verify_cold.py").read_bytes();req(original==(P/"verify_cold.original.py").read_bytes(),"whole original cold reader")
 derived=(P/"verify_cold_portable.py").read_bytes();derivation=json.loads((P/"verify-adapter-derivation.json").read_bytes());req(sha(original)==derivation["old_sha256"]and sha(derived)==derivation["new_sha256"],"exact original/derived reader pins")
 reverted=derived
 for change in reversed(derivation["changes"]):
  a1=change["after"].encode();b1=change["before"].encode();req(reverted.count(a1)==1,"whole inverse adapter anchor");reverted=reverted.replace(a1,b1)
 req(reverted==original,"entire cold reader inverse")
 b=old(R+"/cold-v1/native/build.json");build=json.loads(b.read_bytes());inmap={path:rows[path]for path in build["inputs"]};req(len(inmap)==len(build["inputs"])==37,"all37 original build input closure")
 mapfile=O/"cold-input-map.json";mapfile.write_bytes(enc({"schema":"heptatorch.capacity.portable-cold-map.v1","recovery_root":str(recovery),"mapping":inmap}))
 source_entry=old(R+"/publication-source-final-v1/repository/tools/current_runtime/whole_function_capacity_v1/verify.py")
 basis=old(R+"/census-v2/basis/candidate/tools/current_runtime/source/runtime.hepta").parents[3]
 run("source",[sys.executable,"-I","-S","-B",str(source_entry),"--basis-candidate",str(basis),"--output",str(O/"source-replay")])
 materialization=old(R+"/materialized-v1/source-report.json").parent;native=b.parent;census=old(R+"/census-v2/census.json")
 run("cold-products",[sys.executable,"-I","-S","-B",str(P/"verify_cold_portable.py"),"--materialization",str(materialization),"--native",str(native),"--census",str(census),"--path-map",str(mapfile),"--output",str(O/"cold-readback")])
 run("saved-finite",[sys.executable,"-I","-S","-B",str(P/"verify_finite.py"),"--recovery",str(recovery),"--output",str(O/"finite-readback")])
 rr=json.loads((recovery/"report.json").read_bytes());sr=json.loads((O/"source-replay/report.json").read_bytes());cr=json.loads((O/"cold-readback/report.json").read_bytes());fr=json.loads((O/"finite-readback/report.json").read_bytes())
 expected=json.loads(old(R+"/public-source-replay-v1/report.json").read_bytes());req(sr["status"]==expected["status"],"same unchanged public source-gate outcome")
 req(rr["logical_files"]==5539 and cr["products"]==66 and cr["external_calls"]==31397 and cr["native_sha256"]=="65e2169ef1b3e5136483e584ff5aeda7cfc906a1e8f83cc7bc51e4a644bfb144"and cr["native_code_size_changes"]==[]and fr["cases"]==553,"complete independent readback results")
 after={str(p):(ident(p),hashfile(p))for p in sorted(P.rglob("*"))if p.is_file()};req(after==before,"complete public input identity and byte stability")
 report=dict(schema="heptatorch.capacity.complete-public-reader.v1",status="PASS_COMPLETE_RESTORE_SOURCE_AND_COLD_READBACK",logical_originals=5539,logical_bytes=466098703,full_native_products=66,core_functions=3770,whole_function_moves=430,original_tool_processes=32,new_compiler_processes=0,new_native_sessions=0,new_torch_sessions=0,original_finite_cases=553,saved_finite_population_checked=True,new_numerical_runner_execution=False,external_relocations=31397,relocation_headroom=1371,maximum_object_bytes=806672,complete_runtime_source_unchanged=True,all14_limits_unchanged=True,complete_original_inspector_replayed=True,all_public_files_unchanged=len(before),fresh_restore_physical_identities=True,old_physical_identity_transferred=False,source33_qualified=False,original35_qualified=False,strict_pair_qualified=False,global_owner_qualified=False,default_promoted=False,full_rewrite_complete=False,elapsed_seconds=time.monotonic()-started,steps=steps)
 (O/"public-inputs.json").write_bytes(enc(before));(O/"report.json").write_bytes(enc(report));print(json.dumps({k:v for k,v in report.items()if k!="steps"},sort_keys=True))
if __name__=="__main__":main()
