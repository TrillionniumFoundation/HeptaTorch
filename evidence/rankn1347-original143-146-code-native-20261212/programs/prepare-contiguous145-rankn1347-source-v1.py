#!/usr/bin/env python3
"""Create a separate complete rankN145 qualification binding; source checks only."""
from pathlib import Path
import ast,copy,hashlib,importlib.util,json,os,stat,subprocess,sys,time
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs"
PAYLOAD=C/"prepare-contiguous145-rankn1347-source-v1-payload.json"
PIN="154a4d4a6335775362557d321d783874fda7db8140095af26272cb95e1ea43c9"
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,h=None):
 p=Path(p);a=p.lstat();b=p.read_bytes();z=p.lstat();sig=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(p.is_absolute()and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(b)==a.st_size and(h is None or sha(b)==h),"whole stable pinned source "+str(p))
 row=dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(a.st_mode));need(str(p)not in WATCH or WATCH[str(p)]==row,"all original physical bytes/mode unchanged");WATCH[str(p)]=row;return b
def write(p,b,mode=0o600):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(mode);need(read(p)==b,"whole written source")
def dump(p,v):write(p,enc(v))
def module(p,h,name):
 raw=read(p,h);sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sys.modules[name]=m;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def inverse(origin,derived,edits):
 trial=origin
 for e in edits:
  a=e["before"].encode();b=e["after"].encode();need(trial.count(a)==e["count"]==1,"one declared whole edit");trial=trial.replace(a,b,1)
 need(trial==derived,"whole forward source derivation")
 for e in reversed(edits):
  a=e["before"].encode();b=e["after"].encode();need(trial.count(b)==e["count"]==1,"one whole inverse edit");trial=trial.replace(b,a,1)
 need(trial==origin,"whole reverse source derivation")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"original isolated Python mode")
 start=time.monotonic();p=json.loads(read(PAYLOAD,PIN));old=Path(p["original_directory"]);Q=Path(p["new_directory"]);O=Path(p["output"])
 need(not Q.exists()and not O.exists(),"new independent source and output")
 oc_raw=read(old/"execution-contract.json",p["original_contract_sha256"]);oc=json.loads(oc_raw)
 originals={}
 for f in sorted(old.rglob("*")):
  if f.is_file():
   raw=read(f);originals[str(f.relative_to(old))]=(raw,stat.S_IMODE(f.stat().st_mode))
 for name,h in oc["local_inputs"].items():need(sha(originals[name][0])==h,"complete original frozen source contract")
 Q.mkdir();O.mkdir()
 for name,(raw,mode)in originals.items():
  if name not in p["files"]:write(Q/name,raw,mode)
 for name,text in p["files"].items():write(Q/name,text.encode(),originals.get(name,(None,0o600))[1])
 for path,text in p["external_files"].items():write(Path(path),text.encode())
 for name in("admit.py","execution-contract.json"):write(Q/"origin-rankn-parent"/name,originals[name][0],originals[name][1])
 deriv=json.loads(read(Q/"rankn-binding-derivation.json"));c=json.loads(read(Q/"execution-contract.json"))
 for name,h in c["local_inputs"].items():read(Q/name,h)
 for name,row in deriv["files"].items():inverse(read(Path(row["origin"]),row["original_sha256"]),read(Q/name,row["derived_sha256"]),row["edits"])
 for key in("model","framework"):
  row=deriv[key];original=read(Path(row["origin"]),row["original_sha256"]);derived=read(Path(row["derived_path"]),row["derived_sha256"]);inverse(original,derived,row["edits"]);write(Q/"origin-rankn-parent"/Path(row["origin"]).name,original)
 for name in("qualify.py","gate.py","owner_decoder.py","input-contract.json","derivation.json","bootstrap-derivation.json","binding-derivation.json"):
  need(read(Q/name)==originals[name][0],"whole original numeric/runtime/pure/input/inverse file unchanged "+name)
 before=copy.deepcopy(oc);after=copy.deepcopy(c)
 for obj in(before,after):
  obj.pop("candidate");obj.pop("model_controller_sha256");obj.pop("local_inputs")
 need(before==after,"all original scopes/budgets/counts/fields and reference declarations exact")
 for name in("admit.py","qualify.py","gate.py","owner_decoder.py"):compile(read(Q/name),str(Q/name),"exec",dont_inherit=True,optimize=0)
 framework=Path(deriv["framework"]["derived_path"]);fr=subprocess.run([sys.executable,"-I","-S","-B",str(framework)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1800,check=False)
 write(O/"framework.stdout",fr.stdout);write(O/"framework.stderr",fr.stderr);need(fr.returncode==0 and fr.stderr==b"","all original authority negative controls passed")
 qr=module(Q/"qualify.py",c["local_inputs"]["qualify.py"],"rankn145_source_qualifier");ad=module(Q/"admit.py",c["local_inputs"]["admit.py"],"rankn145_source_candidate")
 class Args:contract_sha256=sha(read(Q/"execution-contract.json"))
 sc=O/"source-preparation-v1";sc.mkdir();admitted=qr.admission(Args,sc)[-1]
 need(admitted["profile"]["source_sha256"]==c["candidate"]["source_sha256"]and admitted["profile"]["functions"]==1347 and admitted["profile"]["native_sha256"]==c["candidate"]["native_sha256"]and admitted["profile"]["previous1317_source_sha256"]=="f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79","whole actual new source/build admission and original reference")
 variants=[]
 for key,value in (("schema","wrong"),("model_qualification_transferred",True),("source_sha256","0"*64),("functions",1317),("functions",1346),("project_sha256","0"*64),("source_contract_sha256","0"*64),("units",25),("native_sha256","0"*64),("build_sha256","0"*64),("manifest_sha256","0"*64)):
  bad=copy.deepcopy(c["candidate"]);bad[key]=value;variants.append((key+"="+str(value),bad))
 bad=copy.deepcopy(c["candidate"]);bad["source_receipts"]=[];variants.append(("no-source-authority",bad))
 bad=copy.deepcopy(c["candidate"]);bad["source_receipts"][0]["job_id"]="wrong";variants.append(("wrong-source-job",bad))
 bad=copy.deepcopy(c["candidate"]);bad["cold_receipt"]["job_id"]="wrong";variants.append(("wrong-cold-job",bad))
 refused=[]
 for name,bad in variants:
  try:ad.admit(qr.read,qr.module,sc,bad)
  except Exception as ex:refused.append(dict(name=name,error_type=type(ex).__name__,message=str(ex)))
  else:raise AssertionError("bad new candidate accepted "+name)
 for path,row in qr.WATCH.items():read(Path(path),row["sha256"])
 for path,row in list(WATCH.items()):read(Path(path),row["sha256"])
 dump(sc/"input-inventory.json",WATCH)
 report=dict(status="PASS_RANKN1347_CONTIGUOUS145_COMPLETE_SOURCE_BINDING_ONLY",candidate=c["candidate"],execution_contract_sha256=Args.contract_sha256,all_original_local_files_complete=sorted(originals),full_original_admit_model_framework_inverse=True,all1428_reference_rows_and15_fields_unchanged=True,all_original_numeric_native_pure_predicates_unchanged=True,original_authority_controls=json.loads((O/"framework-source-controls-v1/report.json").read_bytes()),additional_candidate_refusals=refused,complete_input_files=len(WATCH),full_actual_source_cold_admission=admitted["profile"],native_executed=False,model_executed=False,Torch_executed=False,parent_qualification_transferred=False,seconds=time.monotonic()-start)
 dump(sc/"report.json",report);print(json.dumps(dict(status=report["status"],execution_contract_sha256=Args.contract_sha256,source_sha256=c["candidate"]["source_sha256"],native_sha256=c["candidate"]["native_sha256"],cases=1428,additional_candidate_refusals=len(refused),original_authority_refusals=report["original_authority_controls"]["actual_authority_refusals"],report_sha256=sha((sc/"report.json").read_bytes())),sort_keys=True),flush=True)
if __name__=="__main__":main()
