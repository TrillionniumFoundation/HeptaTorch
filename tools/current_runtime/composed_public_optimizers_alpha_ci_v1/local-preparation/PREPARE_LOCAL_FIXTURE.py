import hashlib,json,os,subprocess,sys,time
from pathlib import Path
B=Path("/workspace/library-files/heptatorch-execution-cp175")
D=B/"precision/composed-alpha-full65-ci-v1"
R=D/"local-checkout-v1"
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
rows=json.loads((D/"CHECKOUT_INPUTS.json").read_bytes())["files"]
R.mkdir(exist_ok=False);before=time.monotonic();observed=[]
for row in rows:
 name=row["path"]
 if name.startswith("tools/current_runtime/adam_lowp96c6_native65_machine64_v1/"):
  src=B/"source/adam-lowp96c6-native65-machine64-v1"/name.split("adam_lowp96c6_native65_machine64_v1/",1)[1]
 elif name.startswith("tools/current_runtime/composed_public_optimizers_v1/"):
  src=B/"root-optimizer-composition-v1"/name.split("composed_public_optimizers_v1/",1)[1]
 else:src=D/name.split("composed_public_optimizers_alpha_ci_v1/",1)[1]
 b=src.read_bytes();assert pin(b)=={k:row[k]for k in("bytes","sha256","git_blob_sha")},name
 dest=R/name;dest.parent.mkdir(parents=True,exist_ok=True)
 with dest.open("xb")as f:f.write(b)
 assert dest.read_bytes()==b;observed.append({"input":str(src),"output":str(dest),**pin(b)})
for name,src in(("tools/current_runtime/composed_public_optimizers_alpha_ci_v1/CHECKOUT_INPUTS.json",D/"CHECKOUT_INPUTS.json"),(".github/workflows/heptatorch-composed-public-optimizers-alpha-full65-once-v1.yml",D/"WORKFLOW.final.yml")):
 d=R/name;d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(src.read_bytes());assert d.read_bytes()==src.read_bytes()
commands=[["git","init","-q"],["git","add","."],["git","-c","user.name=HeptaTorch immutable fixture","-c","user.email=fixture@invalid","commit","-q","-m","Local complete frozen controls fixture; no remote"]]
for cmd in commands:
 q=subprocess.run(cmd,cwd=R,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=15);assert q.returncode==0 and not q.stderr,(cmd,q.stdout,q.stderr)
head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=R,text=True).strip()
result={"status":"PASS_EXACT164_SOURCE_INPUT_COPIES_ONLY","head":head,"repository":str(R),"files":observed,"seconds":time.monotonic()-before,"native_executed":False,"originals_changed":False,"remote_ref_changed":False}
(D/"LOCAL_FIXTURE_REPORT.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps({"status":result["status"],"head":head,"seconds":result["seconds"],"files":len(rows)}))
