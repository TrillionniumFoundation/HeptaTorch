"""Read complete original candidate assembly and identify exact missing current35 fixture paths."""
from pathlib import Path
import ast,hashlib,json,os,stat,sys,time,types
BASE=Path("/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v3/candidate")
PRIOR=Path("/tmp/HeptaTorch-original35-ai395-f64-grad-factory-integration-source-v1/actual-v1/integrated/report.json")
OUT=Path("/var/tmp/HeptaTorch-current35-assembly-inspection-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644)
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 need(__debug__ and sys.version_info[:3]==(3,12,16)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"exact original source-only interpreter")
 OUT.mkdir(parents=True,exist_ok=False);payload=json.load(sys.stdin)
 need(set(payload)=={"basis_integrate"},"one exact complete producer source")
 raw=payload["basis_integrate"].encode();need(pin(raw)==dict(bytes=14559,sha256="1094dd8fe0f2b4f638917905145e40602d62322b8dd926afdb4a4e0dde1953a3"),"whole prior actual producer")
 save(OUT/"basis-integrate.py",raw)
 audit=dict(process_attempts=0,Torch_import_attempts=0)
 def hook(event,args):
  if event in("subprocess.Popen","os.system","os.posix_spawn","os.exec","os.spawn"):
   audit["process_attempts"]+=1;raise ValueError("source inspection launches no child")
  if event=="import"and str(args[0]).split(".")[0]=="torch":
   audit["Torch_import_attempts"]+=1;raise ValueError("source inspection imports no Torch")
 sys.addaudithook(hook)
 old=types.ModuleType("exact_original_candidate_assembler");old.__file__=str(OUT/"basis-integrate.py");sys.modules[old.__name__]=old
 exec(compile(raw,old.__file__,"exec",dont_inherit=True,optimize=0),old.__dict__)
 r=PRIOR.read_bytes();need(pin(r)==dict(bytes=19164209,sha256="ea0892e600781e31704b3aa2d7fd7357ba7200fcdac924903a18276187ee5f66"),"whole original18837 assembly report")
 prior=json.loads(r);registered=prior["derived_files"];need(len(registered)==18837 and prior["candidate"]==str(BASE),"same complete candidate population")
 actual=old.catalog(BASE);need(set(registered)<=set(actual),"all original registered files remain")
 for rel,want in registered.items():need(actual[rel]==want,"entire registered bytes/mode: "+rel)
 known={"tests/tensor_object_oracle/bridge.py":"c2888687f8876ad3505f0e13c9aecddc45695eff22bfdd9fa16d760f9aa3dac5",
 "tests/tensor_object_oracle/lifecycle.py":"4a195d07772123342ac3a33aa878aab1663ce0d0d1dbd8ea5ddb110438fd278c",
 "tests/tensor_object_oracle/pytorch_tensor_objects_oracle.py":"149b41c455444edeb8d25d0ad98045e29683e780f37f7e210e7985242d359597",
 "tests/owned_tensor_oracle/pytorch_owned_tensor_oracle.py":"ee3cf72154ac9dfa31055557b3facab8fdd3e14aad03ef6000ced55ccd75ed88",
 "tests/pytorch_session_oracle.py":"35fa5fa3e1b740f901c11d46dca484079b77805004586c03ae42b35be2265577",
 "tests/pytorch_oracle.py":"ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"}
 missing=[];present={}
 for rel,digest in known.items():
  if rel in actual:need(actual[rel]["sha256"]==digest,"fixed six source mismatch");present[rel]=actual[rel]
  else:missing.append(rel)
 extra={rel:actual[rel]for rel in sorted(set(actual)-set(registered))}
 need(PRIOR.read_bytes()==r and audit==dict(process_attempts=0,Torch_import_attempts=0),"prior report unchanged and pure inspection")
 result=dict(schema="heptatorch.current35.complete-assembly-inspection.v1",status="PASS_COMPLETE_PRIOR18837_AND_EXACT_DEPENDENCY_INSPECTION",
  base=str(BASE),prior_report=pin(r),registered_files=len(registered),actual_files=len(actual),registered_original_bytes=sum(x["bytes"]for x in registered.values()),
  complete_candidate_catalog=pin(enc(actual)),all_original_registered_bytes_and_modes_equal=True,extra_files=extra,exact_six_sources_present=present,exact_six_sources_missing=missing,
  audit=audit,native_executed=False,Torch_executed=False,source_only=True)
 save(OUT/"candidate-catalog.json",enc(actual));save(OUT/"report.json",enc(result))
 print(json.dumps(dict(status=result["status"],files=len(actual),missing=missing,extras=list(extra),report=pin(enc(result))),sort_keys=True),flush=True)
if __name__=="__main__":main()
