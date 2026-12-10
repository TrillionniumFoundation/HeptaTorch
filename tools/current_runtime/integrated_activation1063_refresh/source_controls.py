#!/usr/bin/env python3
"""Reject complete-source refresh corruptions without rerunning inherited controls."""
import argparse,importlib.util,json,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec)
 sys.modules[name]=value;exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
 return value
def local_variants(p,parent,candidate):
 rows=p.bodies(candidate);original=p.bodies(parent)
 def changed(function,before,after):
  return p.once(candidate,rows[function],p.once(rows[function],before,after))
 variants=[("truncated-source",candidate[:-1]),("extra-source-byte",candidate+b"\n"),
  ("wrong-envelope",p.once(candidate,b"heptatorch_runtime\n",b"incorrect_runtime\n"))]
 for name in sorted(p.CHANGED):
  body=rows[name]
  variants.append(("missing-all-early-refresh-"+name,p.once(candidate,body,original[name])))
  calls=list(re.finditer(rb'(?m)^  (\w+):u64 = call\((.*?)\) \{"function":"to_view_refresh"\}\n',body))
  p.need(calls and len(calls)==(2 if name=="softmax" else 1),"each complete real refresh site")
  for item in calls:
   result=item.group(1);line=item.group()
   variants.append(("skip-real-refresh-"+name+"-"+result.decode(),
    changed(name,line,b"  "+result+b':u64 = const() {"value":1}\n')))
   condition=re.search(rb'(?m)^  (\w+):bool = compare.eq\('+result+rb',(\w+)\)\n',body)
   p.need(condition is not None,"explicit result/zero failure guard")
   variants.append(("reverse-refresh-error-"+name+"-"+result.decode(),
    changed(name,condition.group(),condition.group().replace(b"compare.eq(",b"compare.ne(",1))))
  if name=="softmax":
   for variable in (b"ready_scalar_descriptor",b"ready_rank_descriptor"):
    site=re.search(rb"(?m)^  "+variable+rb':u64 = call\(.*?\) \{"function":"dptr"\}\n',body)
    p.need(site is not None,"descriptor refreshed after history mutation")
    variants.append(("invalid-post-refresh-descriptor-"+variable.decode(),
     changed(name,site.group(),b"  "+variable+b':u64 = const() {"value":0}\n')))
  else:
   route=re.search(rb"(?m)^  branch (\w+) (start\([^\n]*?\)) (early_refresh\([^\n]*?\))\n",body)
   if route:
    damaged=b"  branch "+route.group(1)+b" "+route.group(3)+b" "+route.group(2)+b"\n"
    variants.append(("reverse-invalid-parameter-original-path-"+name,changed(name,route.group(),damaged)))
 variants.append(("remove-hardtanh-single-NaN-bypass",
  changed("native_parameterized_hardtanh",
   b"early_either_nan:bool = bool.or(early_lower_nan,early_upper_nan)",
   b"early_either_nan:bool = bool.and(early_lower_nan,early_upper_nan)")))
 p.need(len(variants)==len({name for name,raw in variants}),"unique complete corrupted candidates")
 return variants
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--parent-source",type=Path,required=True)
 parser.add_argument("--fixed858-source",type=Path)
 parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
 if not(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12) and sys.flags.isolated
        and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize):
  raise ValueError("isolated unoptimized source-only CPython3.12")
 p=load(HERE/"project.py","refresh1063_production_source_controls")
 watched=p.verify_inputs();parent=p.read(args.parent_source.resolve(strict=True),p.PARENT)
 if args.fixed858_source is not None:p.read(args.fixed858_source.resolve(strict=True),p.FIXED858)
 candidate=p.apply_extension(parent);proof=p.verify_parent(parent,candidate)
 guard=load(HERE/"guard_controls.py","refresh1063_actual_source_guard_interpretation")
 guard_report=guard.observe(p,parent,candidate)
 results=[]
 for name,damaged in local_variants(p,parent,candidate):
  p.need(damaged!=candidate,"actual entire native candidate corrupted")
  refused=0
  for reader in (lambda:p.recover_parent(damaged),lambda:p.verify_parent(parent,damaged)):
   try:reader()
   except (ValueError,KeyError):refused+=1
   else:raise AssertionError("production reader admitted source corruption: "+name)
  results.append(dict(name=name,sha256=p.sha(damaged),rejected_by_production_readers=refused))
 p.need(all(row["rejected_by_production_readers"]==2 for row in results),"all exact production refusals")
 p.need(all(p.read(path)==raw for path,raw in watched.items()),"all inherited and owned source bytes unchanged")
 report=dict(schema="heptatorch.integrated1063-refresh.source-controls.v1",status="PASS_SOURCE_CONTROLS_ONLY",
  functions=p.FUNCTIONS,source_sha256=p.sha(candidate),source_proof=proof,guard_interpretation=guard_report,
  integration_corrupted_candidates=len(results),corrupted_candidates=len(results),production_refusals=2*len(results),
  controls=results,all_inputs_unchanged=True,inherited_controls_executed_here=False,
  inherited111_controls_required_once_in_final_integration=True,native_runtime_executed=False,Torch_executed=False,
  numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 args.output.parent.mkdir(parents=True,exist_ok=True)
 with args.output.open("x") as stream:json.dump(report,stream,sort_keys=True,indent=2);stream.write("\n")
 print(json.dumps(dict(status=report["status"],source_sha256=report["source_sha256"],functions=p.FUNCTIONS,
  damaged_full_sources=len(results),production_refusals=2*len(results),guard_cases=guard_report["cases"])),flush=True)
if __name__=="__main__":main()
