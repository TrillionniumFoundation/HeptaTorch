#!/usr/bin/env python3
"""Damaged complete-source controls for bounded Softmin mode/reference semantics."""
import argparse,hashlib,importlib.util,json,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load():
 spec=importlib.util.spec_from_file_location("softmin_protocol_source_control_project",HERE/"project.py");p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
 exec(compile((HERE/"project.py").read_bytes(),str(HERE/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__);return p
def local_variants(p,parent,candidate):
 rows=p.bodies(candidate);d=p.derivation()
 for name in sorted(p.CHANGED):
  old=p.read(HERE/d["changed"][name]["before"])
  yield "restore-old-"+name,p.once(candidate,rows[name],old)
 for name in sorted(p.ADDED):
  yield "missing-"+name,p.once(candidate,rows[name],b"\n")
 for name in sorted(p.CHANGED|p.ADDED):
  body=rows[name];needle=("fn "+name+"(").encode()
  yield "renamed-"+name,p.once(candidate,body,p.once(body,needle,("fn corrupted_"+name+"(").encode()))
 yield "extra-complete-function",candidate+b'\nfn protocol_corrupt_extra(c0:u64) -> (u64) effects() entry(c)\nblock c(c0:u64)\n  ret(c0)\nend\n'
 yield "truncated-final-byte",candidate[:-1]
def variants(p,candidate):return local_variants(p,p.recover_parent(candidate),candidate)
def local(p,parent,candidate,output_path):
 p.contract();p.need(p.construct(parent)==candidate and p.recover_parent(candidate)==parent,"full valid source positive")
 p.generic_parse(candidate);records=[]
 for name,bad in local_variants(p,parent,candidate):
  rejected=[]
  for label,fn in (("recover_parent",lambda:p.recover_parent(bad)),("verify_parent",lambda:p.verify_parent(parent,bad))):
   try:fn()
   except (AssertionError,ValueError) as e:rejected.append(dict(entry=label,error_type=type(e).__name__,message=str(e)))
   else:raise AssertionError("damaged whole source accepted "+name+"/"+label)
  records.append(dict(name=name,source_sha256=p.sha(bad),production_refusals=rejected))
 report=dict(status="PASS_LOCAL_COMPLETE_SOURCE_REFUSALS_ONLY",source_sha256=p.SOURCE,functions=p.FUNCTIONS,corrupted_candidates=len(records),production_refusals=2*len(records),controls=records,complete_source_inverse_positive=True,original_parser_and_global_SSA_positive=True,native_executed=False,compiler_executed=False,reference_or_model_rewritten=False)
 output_path=Path(output_path)
 with output_path.open("x") as f:json.dump(report,f,sort_keys=True,indent=2);f.write("\n")
 return report
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--parent-source",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();p=load()
 parent=p.read(a.parent_source.resolve(strict=True),p.PARENT);candidate=p.construct(parent)
 a.output.mkdir(parents=True,exist_ok=False);r=local(p,parent,candidate,a.output/"report.json")
 print(json.dumps({k:v for k,v in r.items()if k!="controls"},sort_keys=True),flush=True)
if __name__=="__main__":main()
