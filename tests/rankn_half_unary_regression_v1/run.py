#!/usr/bin/env python3
"""Run fixed original float-family contracts on complete1660."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("half_unary_regression_adapter",HERE/"adapters.py")
a=importlib.util.module_from_spec(spec)
exec(compile((HERE/"adapters.py").read_bytes(),str(HERE/"adapters.py"),"exec"),a.__dict__)
CORE=("f32_binary","f64_binary","f32_div","f64_div","unary")
NEW=("copysign","half_compare","half_classify")
def selection(family,mode):
 if family in CORE:
  return "core","tests/rankn_float_complete_v1/"+("compare_reference.py" if mode=="reference" else "qualify.py"),["--family",family]
 if family=="comparison":
  return "core","tests/rankn_float_complete_v1/comparison.py",[]
 if family=="classification":
  return "classify","tests/rankn_float_half_regression_v1/classification.py",[]
 if family in NEW:
  return "half","tests/rankn_float_half_complete_v1/matrix.py",["--family",family]
 if family=="core-controls":
  return "core","tests/rankn_float_complete_v1/controls.py",["--unary-reference",a.config()["references"]["unary"]["directory"]]
 if family=="comparison-controls":
  return "core","tests/rankn_float_complete_v1/comparison_controls.py",[]
 if family=="classification-controls":
  return "classify","tests/rankn_float_half_regression_v1/controls.py",[]
 if family.endswith("-controls") and family.removesuffix("-controls") in NEW:
  return "half","tests/rankn_float_half_complete_v1/controls.py",["--family",family.removesuffix("-controls")]
 raise AssertionError("unknown exact family")
def semantic(value):
 if isinstance(value,dict):return {k:semantic(v) for k,v in value.items() if k!="limits_sha256"}
 if isinstance(value,list):return [semantic(x) for x in value]
 return value
def check_result(family,mode,value):
 a.need(value["status"].startswith("PASS"),"original controller actually passed")
 if family.endswith("-controls"):
  expected=a.config()["controls"][family]
  frames=value.get("frames",sum(s["frames"] for s in value.get("sessions",[])))
  owners=value.get("owner_observations",sum(s["owner_observations"] for s in value.get("sessions",[])))
  a.need((frames,owners)==(expected["frames"],expected["owner_observations"]),"all original control frames and Owners")
  a.need(semantic(value["results"])==semantic(expected["results"]),"all original numeric, resource and lifetime control results")
  if mode=="native":a.need(len(value["sessions"])==expected["native_children"],"all original native children")
  else:a.need(value["all_original_frames_and_owners_consumed"],"complete original control replay")
 else:
  expected=a.config()["families"][family]
  a.need(value["cases"]==expected["cases"] and value["calls"]==expected["calls"],"entire original population")
  if mode!="reference":
   a.need(value["frames"]==expected["frames"] and value["owner_observations"]==expected["owner_observations"],"all original matrix frames and Owners")
   if mode=="native":a.need(len(value["sessions"])==expected["native_children"],"all original native matrix children")
  else:
   a.need(value["logical_words"]==expected["logical_words"],"all original actual Torch result values")
 return True
def save(path,value):
 with path.open("x") as stream:stream.write(json.dumps(value,sort_keys=True,indent=2)+"\n")

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--family",required=True,choices=tuple(a.config()["families"])+tuple(a.config()["controls"]))
 parser.add_argument("--mode",required=True,choices=("native","replay","reference"))
 parser.add_argument("--build-report",required=True,type=Path)
 parser.add_argument("--binary",type=Path)
 parser.add_argument("--execution",type=Path)
 parser.add_argument("--wheel",type=Path)
 parser.add_argument("--output",required=True,type=Path)
 args=parser.parse_args()
 a.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B with assertions")
 a.need((args.mode=="native")==bool(args.binary) and (args.mode!="native")==bool(args.execution),"one original execution or fresh native run")
 a.need(args.mode!="reference" or (args.family in CORE and args.wheel is not None),"reference join only for original five core families")
 args.build_report=args.build_report.resolve(strict=True)
 binary=args.binary.resolve(strict=True) if args.binary else args.build_report.parent/"heptatorch"
 args.output=args.output.resolve()
 a.need(not args.output.exists(),"fresh output; no prior evidence overwritten")
 args.output.parent.mkdir(parents=True,exist_ok=True)
 before=a.inventory();reference=a.references(args.family)
 bound=a.binding(a.PROFILE).bind_build(args.build_report,binary)
 kind,relative,extra=selection(args.family,args.mode)
 wrapper,delegation=a.controller(kind,relative)
 if args.mode!="native":
  args.execution=args.execution.resolve(strict=True)
  prior=json.loads(a.read(args.execution/"successor1660.json"))
  a.need(prior["status"]=="PASS_ORIGINAL_FLOAT_CONTRACT_ON_1660" and prior["mode"]=="native"
         and prior["family"]==args.family and prior["build"]==bound,"exact original native successor execution")
  a.need(prior["sources"]==before and prior["reference"]==reference,"same original producers and actual references")
  a.need(prior["original_output"]==a.record(args.execution/"report.json"),"unchanged actual native report")
 argv=[str(a.ROOT/relative),"--profile",a.PROFILE,"--build-report",str(args.build_report),"--output",str(args.output),*extra]
 if args.mode=="reference":
  a.need(a.sha(a.read(args.wheel))=="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3","fixed whole official wheel")
  argv+=["--execution",str(args.execution),"--reference",reference["directory"],"--wheel",str(args.wheel)]
 else:
  argv+=["--binary",str(binary)] if args.mode=="native" else ["--replay",str(args.execution)]
  if not args.family.endswith("-controls") and args.family not in CORE:
   argv+=["--reference",reference["directory"]]
 receipt=dict(schema="heptatorch.half-unary-regression.execution.v1",status="PREPARED_NOT_EXECUTED",
  family=args.family,mode=args.mode,build=bound,reference=reference,sources=before,delegation=delegation,
  original_argv=argv,standalone_profile=a.PROFILE,profile_registered=False,
  legacy_stdout_profile_label_is_not_registry_registration=True,
  original_numerical_resource_owner_and_replay_predicates_unchanged=True,
  parent_native_acceptance_inherited=False,full_pytorch_rewrite_complete=False)
 previous=sys.argv;sys.argv=argv
 try:
  wrapper.main()
  result_path=args.output/"report.json" if args.mode=="native" else args.output
  result=json.loads(a.read(result_path));check_result(args.family,args.mode,result)
  a.need(before==a.inventory() and reference==a.references(args.family),"all frozen bytes unchanged")
  a.need(bound==a.binding(a.PROFILE).bind_build(args.build_report,binary),"exact complete native source and build unchanged")
  receipt.update(status="PASS_ORIGINAL_FLOAT_CONTRACT_ON_1660",original_status=result["status"],
   original_output=a.record(result_path),native_executed_here=args.mode=="native",torch_executed_here=False)
 except BaseException:
  receipt.update(status="FAIL_ORIGINAL_FLOAT_CONTRACT_ON_1660",traceback=traceback.format_exc())
  raise
 finally:
  sys.argv=previous
  destination=args.output/"successor1660.json" if args.output.is_dir() else args.output.with_name(args.output.name+".successor1660.json")
  save(destination,receipt)
 print(json.dumps(dict(status=receipt["status"],family=args.family,mode=args.mode,standalone_profile=a.PROFILE),sort_keys=True),flush=True)
if __name__=="__main__":main()
