#!/usr/bin/env python3
"""Complete original AD48 word/geometry/identity replay; no new Torch or native process."""
import argparse,gzip,hashlib,importlib.util,json,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
MODEL_SHA="7cfed00195d0a120f6276dd6bb759e6047956172c6e28738a91d96125caa85d7"
RAW=dict(bytes=129336,sha256="2e627d2e54b8ce77a19ef480c0ea0fbacf7f6e30fac82c3637ffa5f79032fa12")
REPORT=dict(bytes=47031,sha256="06cd4b2d660d44959da096cc74a6fc5966bb2450dd4ba2513d470ff297d64214")
def need(v,m):
 if not v:raise ValueError(m)
def pin(p):
 p=Path(p);a=p.lstat();need(p.is_file() and not p.is_symlink() and a.st_nlink==1,"whole single-link input")
 with p.open("rb") as f:d=hashlib.file_digest(f,"sha256").hexdigest()
 b=p.lstat();need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"entire input unchanged")
 return dict(bytes=b.st_size,sha256=d)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"real isolated -I -S -B pure reader")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--reference",type=Path,required=True);p.add_argument("--reference-report",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(not a.output.exists(),"new pure result")
 forbidden=[]
 def audit(event,args):
  blocked=event in ("subprocess.Popen","os.system","os.posix_spawn","os.fork","os.forkpty","os.exec","pty.spawn") or event.startswith(("socket.","ctypes."))
  blocked=blocked or (event=="import" and str(args[0]).split(".")[0]=="torch")
  if blocked:forbidden.append(event);raise RuntimeError("pure reader forbids "+event)
 sys.addaudithook(audit)
 inputs={str(x):pin(x) for x in (Path(__file__),HERE/"basis-model.py",a.reference,a.reference_report)}
 need(inputs[str(HERE/"basis-model.py")]["sha256"]==MODEL_SHA,"entire unchanged independent model")
 need(inputs[str(a.reference)]==RAW and inputs[str(a.reference_report)]==REPORT,"exact original actual48 physical files")
 spec=importlib.util.spec_from_file_location("original48_complete_model",HERE/"basis-model.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 report=m.parse(a.reference_report.read_bytes())
 need(report["cases"]==48 and report["outputs"]["observations.jsonl.gz"]==RAW,"complete original actual report binds all rows")
 with gzip.open(a.reference,"rb") as f:
  raw=f.read();need(f.read(1)==b"","complete gzip EOF")
 lines=raw.splitlines();need(len(lines)==48 and raw.endswith(b"\n"),"all original48 complete JSON lines")
 cases=m.recipes();rows=[m.parse(x) for x in lines];results=[m.check_row(row,case) for row,case in zip(rows,cases,strict=True)]
 totals={key:sum(r["counts"][key] for r in results) for key in results[0]["counts"]}
 need(totals["graphs"]==288 and totals["backwards"]==384 and totals["backward_success"]==288 and totals["backward_errors"]==96,"whole original finite AD population")
 need(not forbidden and all(pin(Path(x))==q for x,q in inputs.items()),"zero forbidden events and every complete input unchanged")
 result=dict(schema="heptatorch.original48.exact-old-capture.pure-model.v1",status="PASS_ORIGINAL48_COMPLETE_NUMERIC_IDENTITY_MODEL_ONLY",cases=48,counts=totals,rows=results,inputs=inputs,decoded=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),actual_argv=sys.orig_argv,actual_pid=os.getpid(),actual_Torch_executed=False,native_processes_started=0,process_events=0,Torch_import_events=0,complete_original_reference_environment_custody_replayed=False,unmodified_basis_check_row_called_for_all48=True,fresh2429_reference_qualification_transferred=False,runtime_qualified=False)
 a.output.parent.mkdir(parents=True,exist_ok=True)
 with a.output.open("x") as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
 print(json.dumps({k:v for k,v in result.items() if k not in ("inputs","rows","actual_argv")},sort_keys=True))
if __name__=="__main__":main()
