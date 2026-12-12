#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,stat,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
Q=B/"HeptaTorch/tools/current_runtime/tensor_memory_format_contiguous_qualification_v2"
O=B/"tensor-contiguous-memory-format-draft-v1/composed1313-execution-preparation-v2"
WATCH={}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def read(p,h=None):
 p=Path(p);a=p.lstat();b=p.read_bytes();z=p.lstat()
 ident=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(p.is_absolute()and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and ident(a)==ident(z)and len(b)==a.st_size,"stable whole physical input")
 need(h is None or sha(b)==h,"exact full input "+str(p))
 row=dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(a.st_mode))
 need(str(p)not in WATCH or WATCH[str(p)]==row,"unchanged full input")
 WATCH[str(p)]=row;return b
def inverse(original,derived,edits):
 forward=original
 for e in edits:
  before=e["before"].encode();after=e["after"].encode();n=e["count"]
  need(forward.count(before)==n,"each exact forward edit")
  forward=forward.replace(before,after,n)
 need(forward==derived,"entire forward result")
 reverse=derived
 for e in reversed(edits):
  before=e["before"].encode();after=e["after"].encode();n=e["count"]
  need(reverse.count(after)==n,"each exact inverse edit")
  reverse=reverse.replace(after,before,n)
 need(reverse==original,"entire byte inverse")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"original isolated pure interpreter")
 O.mkdir(parents=True,exist_ok=False)
 raw=read(Q/"execution-contract.json","a20ff4ccb3586b5c08a443e055fbd32b9ab0ee6fac1410c37a6132f4ba7fecb7");c=json.loads(raw)
 need(c["schema"]=="heptatorch.contiguous145.composed-native-execution.v2"and c["cases"]==1428 and c["captured_fields"]==15 and c["children"]*c["child_cases"]==1428,"all original scope")
 need(c["counts"]==dict(success=749,rejected=679,backward=214,identity=490,copies=259),"all original fixed reference outcomes")
 need(c["budgets"]==dict(native_outer_seconds=7200,pure_outer_seconds=7200,model_outer_seconds=7200,original_session_seconds=120),"original unchanged execution budgets")
 need(c["model_qualification_transferred"]is False and c["full800_or_two_cold_claimed"]is False,"no borrowed runtime or two-cold credit")
 for name,h in c["local_inputs"].items():
  b=read(Q/name,h)
  if name.endswith(".py"):compile(b,str(Q/name),"exec",dont_inherit=True,optimize=0)
 ic=json.loads(read(Q/"input-contract.json",c["local_inputs"]["input-contract.json"]))
 for name,h in ic["local_inputs"].items():read(Q/name,h)
 d=json.loads(read(Q/"derivation.json",c["local_inputs"]["derivation.json"]))
 for name,row in d["files"].items():
  original=read(Path(row["origin"]),row["original_sha256"]);derived=read(Q/name,row["derived_sha256"])
  need(read(Q/"original"/name,row["original_sha256"])==original,"exact local original copy")
  inverse(original,derived,row["edits"])
 mp=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/model-contiguous-composed-fixed1428-entry15-v2.py");mdp=mp.with_name(mp.stem+"-derivation.json")
 md=json.loads(read(mdp,"cb6b9bc6f7d16210daeb296c77210cf4fa9df887839ff4fd61233ba7f16d2375"))
 derived=read(mp,c["model_controller_sha256"]);compile(derived,str(mp),"exec",dont_inherit=True,optimize=0)
 original=read(Path(md["original_path"]),md["original_sha256"])
 need(md["derived_path"]==str(mp)and md["derived_sha256"]==sha(derived)and len(md["edits"])==8,"complete original observer provenance")
 inverse(original,derived,md["edits"])
 candidate=c["candidate"];S=Path(candidate["source_directory"])
 need(candidate["functions"]==1313 and candidate["units"]==26 and candidate["source_sha256"]=="95b74ae1bf719b74bbfd4255ce4801382589382a7d447cf5bac48647d40d9cce","fixed actual composed source")
 read(S/"aggregate.hepta",candidate["source_sha256"])
 read(S/"project.py",candidate["project_sha256"])
 read(S/"source-contract.json",candidate["source_contract_sha256"])
 read(Path(candidate["cold_directory"])/"build.json",candidate["build_sha256"])
 for receipt in candidate["source_receipts"]+[candidate["cold_receipt"]]:
  read(Path(receipt["raw_authority_path"]),receipt["raw_authority_sha256"])
  read(Path(receipt["report_path"]),receipt["report_sha256"])
 for p,r in list(WATCH.items()):read(Path(p),r["sha256"])
 report=dict(status="PASS_CONTIGUOUS145_COMPOSED1313_EXECUTION_SOURCE_PREPARATION_ONLY",execution_contract_sha256=sha(raw),
  source_sha256=candidate["source_sha256"],native_sha256=candidate["native_sha256"],functions=1313,
  all_original_gate_and_decoder_full_byte_inverses=True,whole_original_model_observer_inverse_edits=8,
  fixed_cases=1428,captured_fields=15,original_counts=c["counts"],original_budgets=c["budgets"],
  all_inputs_unchanged=True,source_inputs=WATCH,native_executed=False,Torch_executed=False,
  full_candidate_admission_must_execute_in_each_actual_model_and_pure=True)
 (O/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps(dict(status=report["status"],contract_sha256=sha(raw),source_sha256=candidate["source_sha256"],
  report_sha256=sha((O/"report.json").read_bytes()),inputs=len(WATCH)),sort_keys=True),flush=True)
if __name__=="__main__":main()
