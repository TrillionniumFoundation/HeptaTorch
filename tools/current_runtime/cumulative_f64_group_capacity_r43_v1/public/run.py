#!/usr/bin/env python3
"""Restore the complete cumulative source/client, cold-build43, and execute the original grouped103 controls."""
import argparse,hashlib,json,os,pathlib,subprocess,sys,time
P=pathlib.Path;HERE=P(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def put(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);b=v if isinstance(v,bytes)else enc(v)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument("--repository",type=P,required=True);a.add_argument("--output",type=P,required=True);a.add_argument("--inputs-sha256");x=a.parse_args()
 O=x.output.absolute();assert not O.exists();O.mkdir(parents=True);ib=(HERE/"INPUTS.json").read_bytes();idx=json.loads(ib)
 if x.inputs_sha256:assert pin(ib)["sha256"]==x.inputs_sha256
 assert sorted(p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file())==sorted(["INPUTS.json"]+list(idx["files"]))
 for name,e in idx["files"].items():assert pin((HERE/name).read_bytes())=={k:e[k]for k in("bytes","sha256")}
 put(O/"INVOCATION.json",dict(argv=sys.argv,entry_inputs=pin(ib),automatic_retry=False));results=[]
 jobs=[("source-cold43",[sys.executable,"-I","-S","-B",str(HERE/"build.py"),"--repository",str(x.repository.absolute()),"--output",str(O/"build"),"--inputs-sha256",pin(ib)["sha256"]]),("group103",[sys.executable,"-I","-S","-B",str(HERE/"tests/run.py"),"--cold",str(O/"build"),"--output",str(O/"qualification"),"--inputs-sha256",pin((HERE/"QUALIFICATION_INPUTS.json").read_bytes())["sha256"]])]
 for name,argv in jobs:
  d=O/"phases"/name;d.mkdir(parents=True);put(d/"request.json",dict(argv=argv,timeout_seconds=1800,automatic_retry=False));start=time.monotonic()
  with(d/"stdout").open("xb")as so,(d/"stderr").open("xb")as se:p=subprocess.run(argv,stdout=so,stderr=se,timeout=1800,env={"PATH":""})
  pr=dict(name=name,exit_code=p.returncode,seconds=time.monotonic()-start,stdout=pin((d/"stdout").read_bytes()),stderr=pin((d/"stderr").read_bytes()));put(d/"process.json",pr);results.append(pr);print(json.dumps(pr),flush=True)
  assert p.returncode==0,name
 b=json.loads((O/"build/REPORT.json").read_bytes());r=json.loads((O/"qualification/REPORT.json").read_bytes());art=json.loads((O/"build/ARTIFACTS.json").read_bytes())
 assert b["status"]=="PASS_SOURCE60_CLIENT14_AUTOMATIC_TOOLS_COLD43"and b["native_processes"]==43 and b["all42_objects_and_complete_products_byte_identical"]and b["functions"]==4009 and b["external_calls"]==30974
 assert r["status"]=="PASS_F64_GROUP_PUBLIC103"and r["count"]==r["passed"]==103 and r["actual_atomic_rejection_checks"]==94 and r["all_actual_103_lifetime_and_independent_wire_owner_replay"]
 assert r["native"]["path"]==art["binary"]and {k:r["native"][k]for k in("bytes","sha256")}==art["binary_identity"]
 report=dict(status="PASS_PUBLIC_CUMULATIVE_SOURCE60_CLIENT14_COLD43_GROUP103",native=art["binary_identity"],binary=art["binary"],client=art["client"],source=art["source"],source_files=60,client_modules=14,functions=4009,units=42,external_calls=30974,external_headroom=1794,native_processes=43,all42_objects_byte_identical=True,group_cases=103,group_passed=103,atomic_rejected_frames=94,all_lifetime_and_full_owner_raw_replay=True,all_original44_semantic_dicts_equal=True,source_build_report=dict(path=str(O/"build/REPORT.json"),**pin((O/"build/REPORT.json").read_bytes())),qualification_report=dict(path=str(O/"qualification/REPORT.json"),**pin((O/"qualification/REPORT.json").read_bytes())),phases=results,default_runtime_promoted=False,full_pytorch_rewrite_complete=False)
 rp=put(O/"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=rp,native=report["native"])),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
