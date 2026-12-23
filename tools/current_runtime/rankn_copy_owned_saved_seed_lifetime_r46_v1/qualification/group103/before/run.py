#!/usr/bin/env python3
"""Capture unchanged original group44/protocol43/protocol16 on a pinned client/image."""
import argparse, hashlib, json, os, stat, sys, types
from pathlib import Path
HERE=Path(__file__).resolve().parent
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise RuntimeError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 a=argparse.ArgumentParser()
 for n in ("repository","client","client-index","binary","output"):a.add_argument("--"+n,type=Path,required=True)
 a.add_argument("--expected-image-sha256",required=True)
 for n in("source","source-proof","source-contract"):a.add_argument("--"+n,type=Path,required=True)
 x=a.parse_args()
 for p in(x.repository,x.client,x.client_index,x.binary,x.output,x.source,x.source_proof,x.source_contract):need(p.is_absolute()and not any(z.is_symlink()for z in(p,*p.parents)),"absolute direct paths")
 need(not x.output.exists(),"fresh output");x.output.mkdir(parents=True);O=x.output;wat={}
 def put(p,b):
  p.parent.mkdir(parents=True,exist_ok=True);b=b if isinstance(b,bytes)else enc(b)
  with p.open("xb")as f:need(f.write(b)==len(b),"full write");f.flush();os.fsync(f.fileno())
  need(p.read_bytes()==b,"full readback");return {"path":str(p),**pin(b)}
 def read(p,expected=None):
  p=Path(p);need(p.is_absolute()and not any(z.is_symlink()for z in(p,*p.parents)),"direct input")
  with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
   s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"single regular input");ph={k:str(getattr(s,k))for k in FIELDS};b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in FIELDS},"opened identity stable")
  need(ph=={k:str(getattr(p.lstat(),k))for k in FIELDS},"path identity stable");v={**pin(b),"physical":ph}
  if expected:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"input pin "+str(p))
  need(str(p)not in wat or wat[str(p)]==v,"input unchanged "+str(p));wat[str(p)]=v;return b
 def loadmod(p,expected,name):
  raw=read(p,expected);m=types.ModuleType(name);m.__file__=str(p);exec(compile(raw,str(p),"exec"),m.__dict__);return m,raw
 frozen=HERE/"frozen-cca78";idx=json.loads(read(frozen/"GIT_SOURCE_INDEX.json"));need(idx["commit"]=="cca78ff709f7ee5f3d81a828a8fceb196956d8a5","fixed original commit");restored={}
 for n,e in idx["files"].items():
  raw=read(frozen/n,e if "bytes"in e else None);git=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest();need(git==e["git_blob_sha1"],"whole Git source "+n);restored[n]={**pin(raw),"git_blob_sha1":git}
 original_idx=json.loads(read(frozen/"QUALIFICATION_INPUTS.json"))
 for n,e in original_idx["files"].items():read(frozen/n,e)
 need(set(restored)==set(original_idx["files"])|{"QUALIFICATION_INPUTS.json","README.md"},"all original resources")
 original_resource_root=frozen;frozen=O/"original-resources";resource_copies={}
 for n in ["GIT_SOURCE_INDEX.json"]+list(restored):
  source=original_resource_root/n;raw=read(source);target=frozen/n;put(target,raw);target.chmod(stat.S_IMODE(source.stat().st_mode));read(target,pin(raw));need(target.read_bytes()==raw and stat.S_IMODE(target.stat().st_mode)==stat.S_IMODE(source.stat().st_mode),"original resource byte/mode copy");resource_copies[n]={"source":str(source),"target":str(target),**pin(raw)}
 put(O/"RESOURCE_COPY.json",{"status":"PASS","all_declared_original_files_exact":True,"scope":"execution tree contains original declared files only; transport lock sidecars remain untouched at source","files":resource_copies})
 client_idx=json.loads(read(x.client_index));need(len(client_idx)==14,"all14 client modules")
 if all(not n.startswith("heptatorch/")for n in client_idx):client_idx={"heptatorch/"+n:p for n,p in client_idx.items()}
 names=sorted(p.relative_to(x.client).as_posix()for p in(x.client/"heptatorch").rglob("*")if p.is_file())
 need(names==sorted(client_idx),"exact complete14 module tree")
 client=O/"client";copies={}
 for n,e in client_idx.items():
  source=x.client/n;raw=read(source,e);target=client/n;put(target,raw);mode=stat.S_IMODE(source.stat().st_mode);target.chmod(mode)
  need(target.read_bytes()==raw and stat.S_IMODE(target.stat().st_mode)==mode,"complete module byte/mode copy");read(target,e);copies[n]={"source":str(source),"target":str(target),**pin(raw),"mode":mode}
 put(O/"CLIENT_COPY.json",{"status":"PASS","complete14":copies})
 image={"path":str(x.binary),**pin(read(x.binary))};need(image["sha256"]==x.expected_image_sha256,"actual image identity")
 build=json.loads(read(x.binary.parent/"build.json"));need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and not build["objects_reused"]and build["native_sha256"]==image["sha256"]and build["native_bytes"]==image["bytes"],"image cold custody")
 need(build["functions"]==4066 and build["units_planned"]==43 and len(build["processes"])==44,"cumulative product population")
 for z in build["processes"]:need(z.get("started")and z.get("exit_code")==0 and z.get("stdout_EOF")and z.get("stderr_EOF")and z.get("stderr_bytes")==0,"actual complete cold process")
 read(x.binary.parent/"manifest.json");read(x.binary.parent/"runtime.hepta")
 adapter_path=x.repository/"tools/current_runtime/rankn_f64_entry_r41_v1/proc_supervisor_adapter.py"
 adapter,_=loadmod(adapter_path,{"bytes":17111,"sha256":"7a183f0651a53e02ffea888f372fb5eb01118e9daa336be623ac306ba8333cff"},"group103_adapter")
 supervisor_path=x.repository/"tools/current_runtime/grad_owned_f64_dag_r39_v1/process_supervisor.py";raw=read(supervisor_path,adapter.ORIGINAL);supervisor,metadata=adapter.prepare(supervisor_path,raw)
 read(Path(__file__));put(O/"original-resource-restoration.json",{"status":"PASS","commit":idx["commit"],"files":restored})
 put(O/"INPUTS_BEFORE.json",wat);controls=adapter.qualify(supervisor,O/"supervisor-controls")
 bootstrap=b'import os,runpy,sys\np=sys.argv[1];request=sys.argv[2];sys.argv=[p]+sys.argv[3:];fd=os.open(request,os.O_RDONLY);os.dup2(fd,0);os.close(fd);runpy.run_path(p,run_name="__main__")\n'
 put(O/"stdin_bootstrap.py",bootstrap)
 owner=frozen/"tests/protocol16/helpers/owner_observer.py";replay=frozen/"tests/protocol16/helpers/run.py";owner_client=frozen/"tests/protocol16/helpers/owner_client.py"
 def bound(p):return {"path":str(p),**pin(read(p))}
 def phase(name,controller,request,args=None):
  d=O/(name+"-process");d.mkdir();put(d/"controller.py",read(controller));put(d/"request.json",request)
  argv=[sys.executable,"-I","-S","-B",str(O/"stdin_bootstrap.py"),str(controller),str(d/"request.json")]+(args or [])
  put(d/"INVOCATION.json",{"argv":argv,"environment":{"PATH":""},"timeout_seconds":1500,"original_controller_bytes":pin(read(controller))})
  with(d/"stdout").open("xb")as so,(d/"stderr").open("xb")as se:
   receipt=supervisor.supervise(argv,so,se,1500);so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
  put(d/"PROCESS.json",receipt);adapter._verify_receipt(supervisor,receipt)
  out={"name":name,"exit_code":receipt.get("exit_code"),"supervisor_status":receipt["status"],"cleanup_complete":receipt["cleanup_complete"],"stdout":pin((d/"stdout").read_bytes()),"stderr":pin((d/"stderr").read_bytes()),"process":bound(d/"PROCESS.json")}
  rp=O/name/"REPORT.json"
  if rp.exists():
   rr=json.loads(read(rp));out.update(report=bound(rp),status=rr["status"],count=rr.get("count",rr.get("cases")),passed=rr.get("passed",rr.get("executed")),failed=rr.get("failed"))
  put(d/"SUMMARY.json",out);print(json.dumps(out,sort_keys=True),flush=True);return out
 def request(name,worker_name,plan_name,controller):
  w=frozen/worker_name
  req={"backend":"native","client":str(client),"client_pins":client_idx,"image":image,"owner":bound(owner),"replay":bound(replay),"worker":read(w).decode()}
  if name=="protocol43":req.update(owner_client=bound(owner_client),feature_word="5211864546506979315")
  return {"root":str(O/name),"request":req,"plans":json.loads(read(frozen/plan_name)),"python":[sys.executable,"-S"],"controller":read(controller).decode()}
 rows=[]
 for name,w,p,c in(("group44","tests/worker44.py","tests/PLAN44.json","tests/capture44.py"),("protocol43","tests/protocol43/worker.py","tests/protocol43/PLAN.json","tests/protocol43/capture.py")):
  cp=frozen/c;rows.append(phase(name,cp,request(name,w,p,cp)))
 cp=frozen/"tests/protocol16/run.py"
 rows.append(phase("protocol16",cp,{},["--client",str(client),"--binary",str(x.binary),"--expected-image-sha256",image["sha256"],"--output",str(O/"protocol16"),"--inputs-sha256","ef7a28d8efc46b08c666a30cc92b11fe7cf2216dba2a5261e1f520abfd489e02"]))
 qualifier=HERE/"qualify44.py";bound_raw=read(qualifier);original=read(frozen/"tests/qualify44.py");binding=json.loads(read(HERE/"QUALIFIER_BINDING.json"));inverse=bound_raw
 for e in reversed(binding["edits"]):
  a=e["after"].encode();b=e["before"].encode();need(inverse.count(a)==1,"unique whole qualifier inverse");inverse=inverse.replace(a,b,1)
 need(inverse==original,"all original qualifier bytes restored")
 contract=json.loads(read(x.source_contract))
 qr={"root":str(O/"qualification44"),"reports":{"reference":bound(frozen/"tests/reference44.json"),"baseline":bound(frozen/"tests/history/baseline44.json"),"candidate":bound(O/"group44/actual/REPORT.json")},"oracle":json.loads(read(frozen/"tests/reference44.json"))["torch"],"source_proof":bound(x.source_proof),"source_contract":bound(x.source_contract),"source_contract_value":contract,"candidate":str(x.source),"build":bound(x.binary.parent/"build.json"),"limits":build["limits"],"image":image,"client":str(client),"client14":client_idx,"controller":bound_raw.decode(),"external_calls_after":contract["after"]["external_calls"]}
 rows.append(phase("qualification44",qualifier,qr))
 complete=all(r["exit_code"]==0 for r in rows)and rows[-1].get("passed")==44 and rows[1].get("passed")==43 and rows[2].get("passed")==16
 for p,e in list(wat.items()):read(Path(p),e)
 need(sorted(p.relative_to(x.client).as_posix()for p in(x.client/"heptatorch").rglob("*")if p.is_file())==names,"client membership unchanged")
 put(O/"INPUTS_AFTER.json",wat)
 result={"status":"PASS_ORIGINAL_GROUP103"if complete else"FAILURES_PRESERVED","cases":103,"scope":"original44 exact Torch semantics/lifetime/query/wire plus original43 protocol and original16 boundary controls","image":image,"client":client_idx,"phases":rows,"all_inputs_unchanged":True,"original_controllers_unchanged":True,"supervisor_controls":controls["status"],"full_pytorch_rewrite_complete":False}
 put(O/"REPORT.json",result);print(json.dumps({k:v for k,v in result.items()if k!="client"},sort_keys=True),flush=True)
 return 0 if complete else 2
if __name__=="__main__":raise SystemExit(main())
