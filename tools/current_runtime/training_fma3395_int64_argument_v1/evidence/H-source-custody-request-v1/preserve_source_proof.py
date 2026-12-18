#!/usr/bin/env python3
"""Preserve the complete immutable I64 source-admission bytes; no producer or numerical execution."""
import gzip,hashlib,json,os,stat,sys
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-fma3395-int64-argument-source-custody-v1")
SOURCE=Path("/tmp/HeptaTorch-fma3395-int64-argument-source-v3/source/aggregate.hepta")
PROOF=SOURCE.with_name("source-admission.json")
SOURCE_PIN=dict(bytes=11118177,sha256="0e4a67dba2cbf163ac71139f55416422391246b6e2251418c3321308bfdcd2ad")
PROOF_PIN=dict(bytes=3418130,sha256="c4fc87b85d472b829b58debad75e26ed001cae5405103daa085fe19045fdffd0")
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise ValueError("I64 source custody: "+m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def physical(path):
 a=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"ordinary canonical single-link original")
 raw=path.read_bytes();b=path.lstat()
 need(all(getattr(a,k)==getattr(b,k) for k in FIELDS),"unchanged complete original")
 return raw,dict(path=str(path),content=pin(raw),physical={k:getattr(b,k) for k in FIELDS})
def save(path,raw):
 with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
 path.chmod(0o644);actual,row=physical(path);need(actual==raw,"whole output readback");return row
def audit(event,args):
 if event.startswith(("subprocess.","socket.")) or event in ("os.system","os.fork","os.posix_spawn","ctypes.dlopen"):raise ValueError("custody forbids producer/native/network")
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:2]==(3,12),"original isolated CPython3.12")
 sys.addaudithook(audit);os.umask(0o022)
 source,source_row=physical(SOURCE);raw,proof_row=physical(PROOF)
 need(pin(source)==SOURCE_PIN and pin(raw)==PROOF_PIN,"entire actual source and actual source-admission pins")
 proof=json.loads(raw)
 need(proof["status"]=="PASS_COMPLETE_TRAINING_FMA3395_INT64_ARGUMENT_SOURCE_ONLY"
      and proof["source"]==SOURCE_PIN and proof["functions"]==3395
      and proof["all_complete_inputs_unchanged"] and proof["all3395_function_SSA_checked"]
      and proof["actual_source_highest_SSA_slot"]==1504
      and not any(proof[k] for k in ("native_built","native_executed","Torch_executed","numerical_qualification_transferred","runtime_qualified")),"exact original source-only scope")
 packed=gzip.compress(raw,compresslevel=9,mtime=0)
 need(gzip.decompress(packed)==raw,"full gzip inverse")
 ROOT.mkdir(parents=True,exist_ok=False)
 archive_row=save(ROOT/"complete-source-admission.json.gz",packed)
 need(gzip.decompress(physical(ROOT/"complete-source-admission.json.gz")[0])==raw,"entire compressed artifact independently reread")
 need(physical(SOURCE)[1]==source_row and physical(PROOF)[1]==proof_row,"original complete source and proof physical identities unchanged")
 result=dict(schema="heptatorch.training-fma3395-int64-argument.complete-source-custody.v1",
  status="PASS_WHOLE_SOURCE_PROOF_COMPRESSION_AND_READBACK",source=source_row,original_proof=proof_row,archive=archive_row,
  complete_gzip_inverse=True,complete_gzip_file_independently_reread=True,all_original_physical_identities_unchanged=True,
  original_source_status=proof["status"],complete_source_functions=proof["functions"],
  complete_kernel_admission_rows=len(proof["complete_kernel_admission"]["kernel_admission_closure"]),
  original_helpers=len(proof["whole_kernel_helper_proof"]["whole_helper_definitions"]),
  complete_boundary={k:proof["complete_boundary"][k] for k in ("cases","leaves","unfinished_branches","discarded_branches")},
  behavior_controls=[{k:r[k] for k in ("name","status")} for r in proof["behavior_controls"]],
  static_controls=[{k:r[k] for k in ("name","status")} for r in proof["static_corruption_controls"]],
  original_source_only=True,native_built=False,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
 report=save(ROOT/"readback.json",(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
 print(json.dumps(dict(status=result["status"],archive=archive_row["content"],proof=PROOF_PIN,report=report["content"]),sort_keys=True),flush=True)
if __name__=="__main__":main()
