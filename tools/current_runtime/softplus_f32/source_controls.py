#!/usr/bin/env python3
"""Reject corrupt complete Softplus candidates before any native execution."""
import argparse,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ("parent-source","fixed858-source","output"):p.add_argument("--"+name,type=Path,required=True)
 args=p.parse_args()
 if not (sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize):raise ValueError("isolated unoptimized source controls")
 path=HERE/"project.py";spec=importlib.util.spec_from_file_location("softplus_source_controls",path)
 project=importlib.util.module_from_spec(spec);exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),project.__dict__)
 watched=project.verify_inputs();parent=project.read(args.parent_source.resolve(strict=True),project.PARENT)
 fixed=project.read(args.fixed858_source.resolve(strict=True),project.FIXED858)
 candidate=project.apply_extension(parent);proof=project.verify_complete(fixed,candidate)
 project.need(project.recover_parent(candidate)==parent,"every original1009 byte")
 bodies=project.bodies(candidate);old=project.bodies(parent)
 variants=[
  ("truncated-candidate",candidate[:-1]),("extra-candidate-byte",candidate+b"\n"),
  ("changed-envelope",candidate.replace(b"heptatorch_runtime",b"heptatorch_changed",1)),
  ("wrong-wire",candidate.replace(b'{"value":65549}',b'{"value":65550}',1)),
  ("wrong-graph",candidate.replace(b'  softplus_graph:u64 = const() {"value":70}',b'  softplus_graph:u64 = const() {"value":71}',1)),
  ("changed-original-exp",candidate.replace(old["expf"],old["expf"].replace(b'{"value":1119092736}',b'{"value":1119092737}',1),1)),
  ("retargeted-forward",candidate.replace(b'{"function":"native_f32_softplus_word"}',b'{"function":"sigmoidf"}',1)),
  ("retargeted-backward",candidate.replace(b'{"function":"native_f32_softplus_backward_word"}',b'{"function":"sigmoidf"}',1)),
  ("changed-log-series",candidate.replace(b'call(twice_t,sum1) {"function":"mul64"}',b'call(twice_t,sum1) {"function":"add64"}',1)),
  ("missing-original-wrapper",candidate.replace(bodies["softplus_previous_parameterized_unary"],b"",1)),
  ("missing-forward",candidate.replace(bodies["native_f32_softplus_word"],b"",1)),
  ("missing-backward",candidate.replace(bodies["native_f32_softplus_backward_word"],b"",1)),
  ("missing-log-helper",candidate.replace(bodies["native_softplus_log1p_nonnegative"],b"",1)),
  ("changed-backward-order",candidate.replace(b'call(gradient_n,exponential) {"function":"mulf"}',b'call(exponential,gradient_n) {"function":"mulf"}',1)),
 ]
 for name,before,operation,ending in project.HOOKS:
  variants.append(("removed-"+name+"-owned-hook",candidate.replace(project.addition(operation,ending),before,1)))
 for name,before,after in project.EXTRA_HOOKS:
  variants.append(("removed-"+name+"-layout-hook",candidate.replace(after,before,1)))
 rows=[]
 for name,damaged in variants:
  project.need(damaged!=candidate,"actual corruption: "+name)
  try:project.recover_parent(damaged)
  except (ValueError,KeyError):rows.append({"control":name,"rejected":True,"candidate_sha256":project.sha(damaged)})
  else:raise AssertionError("corrupt source admitted: "+name)
 project.need(len(rows)==19,"all19 complete source corruptions")
 project.need(all(project.read(p)==raw for p,raw in watched.items()),"all complete inputs reread")
 result={"schema":"heptatorch.softplus-f32.source-controls.v1","status":"PASS_SOURCE_CONTROLS_ONLY","source_proof":proof,"rejected":rows,"corrupted_candidates_rejected":len(rows),"original1009_functions_unchanged":1003,"complete_1009_byte_inverse":True,"all_inputs_unchanged":True,"native_runtime_executed":False,"Torch_executed":False,"numerical_qualification_transferred":False,"full_pytorch_rewrite_complete":False}
 args.output.parent.mkdir(parents=True,exist_ok=True)
 with args.output.open("x") as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
 print(json.dumps({"status":result["status"],"functions":project.FUNCTIONS,"rejected":len(rows)},sort_keys=True),flush=True)
if __name__=="__main__":main()
