#!/usr/bin/env python3
"""Compile all fixed F64 reference producers and prove their original lifecycle inverses."""
import argparse,hashlib,importlib.util,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def need(ok,msg):
 if not ok:raise ValueError(msg)
def identity(p):
 raw=p.read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,"isolated source preflight")
 a.output.mkdir(parents=True,exist_ok=False)
 lock=json.loads((HERE/"inputs-lock.json").read_bytes())
 paths={ROOT/rel for rel in lock["inherited_sources"]}|{HERE/name for name in ("cases.py","cases.json","reference.py","collect_reference.py","inputs-lock.json","reference_stage.py","reference_preflight.py")}
 before={str(path):identity(path) for path in sorted(paths)}
 for rel,sha in lock["inherited_sources"].items():need(before[str(ROOT/rel)]["sha256"]==sha,"whole original fixed helper")
 for path in paths:
  if path.suffix==".py":compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0)
 cases=load(HERE/"cases.py","new_F64_actual_literal_cases");reference=load(HERE/"reference.py","new_F64_actual_reference");collect=load(HERE/"collect_reference.py","new_F64_original_collector")
 rows=cases.cases();need(cases.digest(rows)==lock["cases_sha256"] and len(rows)==96,"whole fixed literal population")
 need(sum(len(x["actions"]) for x in rows)==294 and sum(sum(y.startswith("backward") for y in x["actions"]) for x in rows)==270 and sum(x["error_events"] for x in rows)==12,"whole real-event denominators")
 need(reference.DERIVATION["entire_original_source_inverse"] and reference.DERIVATION["original_process_library_and_EOF_predicates_unchanged"] and reference.DERIVATION["lock_changed_only_to_nonblocking"],"complete original actual lifecycle inverse")
 need("torch" not in sys.modules and "numpy" not in sys.modules,"no numeric work during source proof")
 helps=[]
 for name in ("reference.py","collect_reference.py","reference_stage.py"):
  argv=[sys.executable,"-I","-S","-B",str(HERE/name),"--help"];r=subprocess.run(argv,capture_output=True,timeout=30)
  need(r.returncode==0 and not r.stderr and b"--output" in r.stdout,"complete actual help invocation")
  (a.output/(name+".stdout")).write_bytes(r.stdout);(a.output/(name+".stderr")).write_bytes(r.stderr)
  helps.append(dict(argv=argv,exit_code=r.returncode,stdout_bytes=len(r.stdout),stdout_sha256=hashlib.sha256(r.stdout).hexdigest(),stderr_bytes=len(r.stderr)))
 after={str(path):identity(path) for path in sorted(paths)};need(after==before,"complete source byte preservation")
 report=dict(schema="heptatorch.f64-binary-ad-reference-source-preflight.v1",status="PASS_SOURCE_ONLY",sources=before,all_inputs_unchanged=True,cases=96,events=294,backwards=270,planned_genuine_errors=12,full_original_reference_inverse=reference.DERIVATION,actual_helps=helps,native_executed=False,Torch_executed=False)
 (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+chr(10));print(json.dumps(dict(status=report["status"],sources=len(before),actual_helps=len(helps),cases=len(rows))),flush=True)
if __name__=="__main__":main()
