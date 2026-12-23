#!/usr/bin/env python3
"""Run the unchanged malformed-command population with the exact cumulative discovery word."""
import argparse,hashlib,json,pathlib,os,stat,subprocess,sys,time
HERE=pathlib.Path(__file__).resolve().parent
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 return{k:str(getattr(s,k))for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def put(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);b=v if isinstance(v,bytes)else enc(v)
 with p.open("xb")as f:f.write(b)
 assert p.read_bytes()==b;return{"path":str(p),**pin(b)}
def main():
 a=argparse.ArgumentParser();a.add_argument("--client",type=pathlib.Path,required=True);a.add_argument("--binary",type=pathlib.Path,required=True);a.add_argument("--expected-image-sha256",required=True);a.add_argument("--output",type=pathlib.Path,required=True);a.add_argument("--inputs-sha256",required=True);x=a.parse_args();O=x.output.absolute();assert not O.exists()
 ib=(HERE/"INPUTS.json").read_bytes();assert hashlib.sha256(ib).hexdigest()==x.inputs_sha256;idx=json.loads(ib);assert sorted(p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file())==sorted(["INPUTS.json"]+list(idx["files"]))
 before={}
 client_members=sorted(p for p in x.client.absolute().rglob("*")if p.is_file())
 paths=[HERE/n for n in idx["files"]]+[HERE/"INPUTS.json",x.binary.absolute()]+client_members
 for p in paths:
  a=physical(p);b=p.read_bytes();assert physical(p)==a;before[str(p)]={"physical":a,**pin(b)}
 for n,e in idx["files"].items():assert pin((HERE/n).read_bytes())==e
 image=before[str(x.binary.absolute())];assert image["sha256"]==x.expected_image_sha256
 original=(HERE/"original_worker.py").read_bytes();derived=(HERE/"worker.py").read_bytes();old=b"5211864546506969120";new=b"5211864546506979315";assert original.count(old)==1 and derived==original.replace(old,new,1)and derived.replace(new,old,1)==original
 cases=json.loads((HERE/"PLAN.json").read_bytes());assert len(cases)==16
 O.mkdir(parents=True);put(O/"INPUTS_BEFORE.json",before)
 q={"output":str(O/"actual"),"client":str(x.client.absolute()),"image":{"path":str(x.binary.absolute()),**{k:image[k]for k in("bytes","sha256")}},"cases":cases,"owner":{"path":str(HERE/"helpers/owner_observer.py"),**pin((HERE/"helpers/owner_observer.py").read_bytes())},"replay":{"path":str(HERE/"helpers/run.py"),**pin((HERE/"helpers/run.py").read_bytes())}}
 put(O/"REQUEST.json",q);argv=[sys.executable,"-I","-S","-B",str(HERE/"worker.py")];put(O/"INVOCATION.json",argv);t=time.monotonic()
 with(O/"stdout").open("xb")as so,(O/"stderr").open("xb")as se:p=subprocess.run(argv,input=enc(q),stdout=so,stderr=se,timeout=1200,env={"PATH":""})
 execution={"exit_code":p.returncode,"seconds":time.monotonic()-t,"stdout":pin((O/"stdout").read_bytes()),"stderr":pin((O/"stderr").read_bytes())};put(O/"PROCESS.json",execution)
 rr=json.loads((O/"actual/REPORT.json").read_bytes());ok=p.returncode==0 and rr["status"]=="PASS_PROTOCOL16_FULL_OWNER_AND_REPLAY"and all(rr[k]==16 for k in("cases","passed","life","replay","complete_owner_rollback"))and rr["failed"]==0 and all(r["discovery_feature_word"]==5211864546506979315 for r in rr["results"])
 for name,e in before.items():p=pathlib.Path(name);assert physical(p)==e["physical"]and pin(p.read_bytes())=={k:e[k]for k in("bytes","sha256")}
 assert sorted(p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file())==sorted(["INPUTS.json"]+list(idx["files"]))
 assert sorted(p for p in x.client.absolute().rglob("*")if p.is_file())==client_members
 result={"status":"PASS_PROTOCOL16_EXACT_CUMULATIVE_WORD_FULL_OWNER_AND_REPLAY"if ok else"FAIL_PRESERVED","image":q["image"],"cases":rr["cases"],"passed":rr["passed"],"failed":rr["failed"],"life":rr["life"],"replay":rr["replay"],"complete_owner_rollback":rr["complete_owner_rollback"],"feature_word":5211864546506979315,"feature_bits":14323,"original_worker_restored_exactly":True,"all_input_bytes_and_nine_fields_unchanged":True,"native_report":pin((O/"actual/REPORT.json").read_bytes()),"process":execution}
 rp=put(O/"REPORT.json",result);print(json.dumps({"report":rp,**result}),flush=True);return 0 if ok else 1
if __name__=="__main__":raise SystemExit(main())
