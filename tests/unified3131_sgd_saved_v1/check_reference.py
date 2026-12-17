#!/usr/bin/env python3
"""Read/compile the full literal collector and whole-original inverse; never import Torch."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def need(ok,msg):
 if not ok:raise ValueError(msg)
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def identity(path):
 raw=Path(path).read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"isolated source-only check")
 a.output.mkdir(parents=True,exist_ok=False)
 pins=json.loads((HERE/"inputs-lock.json").read_bytes())
 before={str(HERE/name):identity(HERE/name) for name in ("cases.py","cases.json","reference.py","collect_reference.py","inputs-lock.json","reference-derivation.json","check_reference.py")}
 for name,digest in pins["inherited_sources"].items():
  pin=identity(ROOT/name);need(pin["sha256"]==digest,"every original full helper and new literal file");before[str(ROOT/name)]=pin
 cases=load(HERE/"cases.py","whole_sgd_saved_literal_cases");rows=cases.cases()
 need(cases.digest(rows)==pins["cases_sha256"] and identity(HERE/"cases.py")["sha256"]==pins["cases_source_sha256"],"whole actual source population identity")
 reference=load(HERE/"reference.py","whole_sgd_saved_reference_source")
 need(reference.DERIVATION["whole_original_reference_inverse"] and reference.scope["DERIVATION"]["entire_original_source_inverse"],"both entire reference inverse levels")
 for name in ("cases.py","reference.py","collect_reference.py","check_reference.py"):
  compile((HERE/name).read_bytes(),str(HERE/name),"exec",dont_inherit=True,optimize=0)
 after={path:identity(path) for path in before};need(before==after,"every full source unchanged")
 report=dict(schema="heptatorch.unified3131.sgd-saved.reference-source-check.v1",status="PASS_COMPLETE_REFERENCE_SOURCE_ONLY",counts=cases.COUNTS,inputs_before=before,inputs_after=after,whole_original_derivations=[reference.DERIVATION,reference.scope["DERIVATION"]],Torch_executed=False,native_executed=False,actual_reference_qualification=False)
 (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps(dict(status=report["status"],sources=len(before),cases=len(rows))),flush=True)
if __name__=="__main__":main()
