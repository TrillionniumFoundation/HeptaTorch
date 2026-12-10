#!/usr/bin/env python3
"""Lift all197 existing mutations to the corrected executing source; add exact phase ABI refusals."""
import argparse,importlib.util,json,re,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT_LOCAL=197
OWN_LOCAL=18
LOCAL_CONTROLS=PARENT_LOCAL+OWN_LOCAL
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def parent_controls(p):return load(p.base().HERE/"source_controls.py","prelu_abi_complete_parent1102_controls")
def lift_parent(p,parent,damaged,candidate):
 pm=p.base();controls=parent_controls(p);top=controls.global_mutant(pm,parent,damaged,candidate)
 if top is not None:return top
 old,new,actual=p.bodies(parent),p.bodies(damaged),p.bodies(candidate)
 removed=set(old)-set(new);changed={name for name in old.keys()&new.keys() if old[name]!=new[name]}
 p.need(not(new.keys()-old.keys()) and len(removed|changed)==1,"one entire original1102 mutation")
 name=next(iter(removed|changed));replacement=b"" if name in removed else new[name]
 p.need(p.replace(parent,old[name],replacement)==damaged,"all other original1102 source bytes unchanged")
 if name=="native_prelu_forward_phase":
  p.need(actual[name]==p.derivation().derive(old[name]),"whole executing ABI-corrected phase before mutation")
  if name not in removed:
   replacement=p.derivation().transform(replacement)
   inverse=replacement
   for before,after in reversed(p.derivation().REPLACEMENTS):inverse=p.derivation().replace(inverse,after.encode(),before.encode())
   p.need(inverse==new[name],"whole original damaged phase restored after exact ABI transformation")
 else:p.need(actual[name]==old[name],"entire original1102 function remains byte-identical")
 return p.replace(candidate,actual[name],replacement)
def own_variants(p,parent,candidate):
 before,body=p.patches(parent)["native_prelu_forward_phase"]
 changes=[
  ("rank-descriptor",b'  cr:u64 = call(cs,cp) {"function":"getw"}\n',b'  cr:u64 = call(cs,cx) {"function":"getw"}\n'),
  ("stride-offset",b'  co_stride_offset:u64 = const() {"value":128}\n',b'  co_stride_offset:u64 = const() {"value":120}\n'),
  ("output-strides",b'  co_output_strides:u64 = int.add.wrap(cp,co_stride_offset)\n',b'  co_output_strides:u64 = int.add.wrap(cx,co_stride_offset)\n'),
  ("input-strides",b'  co_input_strides:u64 = int.add.wrap(cx,co_stride_offset)\n',b'  co_input_strides:u64 = int.add.wrap(cp,co_stride_offset)\n'),
  ("axis-order-arguments",b'call(cs,cp,co_output_strides,co_input_strides) {"function":"native_gradient_mul_axis_order"}',
   b'call(cs,cp,co_input_strides,co_output_strides) {"function":"native_gradient_mul_axis_order"}'),
  ("rank-constant",b'  cr:u64 = call(cs,cp) {"function":"getw"}\n',b'  cr:u64 = const() {"value":4}\n'),
  ("order-constant",b'  co:u64 = call(cs,cp,co_output_strides,co_input_strides) {"function":"native_gradient_mul_axis_order"}\n',b'  co:u64 = const() {"value":0}\n'),
  ("missing-index",b'coalesce(ss,sp,sx,sw,si,sj,sn,sos,sxs,sws,spos,ssize,out_stride,in_stride,weight_stride,coordinate)',
   b'coalesce(ss,sp,sx,sw,sj,sn,sos,sxs,sws,spos,ssize,out_stride,in_stride,weight_stride,coordinate)'),
  ("stride-arguments",b'coalesce(ss,sp,sx,sw,si,sj,sn,sos,sxs,sws,spos,ssize,out_stride,in_stride,weight_stride,coordinate)',
   b'coalesce(ss,sp,sx,sw,si,sj,sn,sxs,sos,sws,spos,ssize,out_stride,in_stride,weight_stride,coordinate)'),
  ("output-coalescing",b'  expected_out:u64 = int.mul.wrap(cn,cos)\n',b'  expected_out:u64 = int.mul.wrap(cn,cxs)\n'),
  ("weight-coalescing",b'  expected_weight:u64 = int.mul.wrap(cn,cws)\n',b'  expected_weight:u64 = int.mul.wrap(cn,cos)\n'),
  ("position-order",b'  new_position:u64 = int.add.wrap(cpos,increment)\n',b'  new_position:u64 = int.add.wrap(increment,cpos)\n'),
  ("vector-prefix",b'  vector_position:bool = compare.lt(position,prefix)\n',b'  vector_position:bool = compare.le(position,prefix)\n'),
  ("vector-width",b'  width:u64 = const() {"value":16}\n',b'  width:u64 = const() {"value":8}\n'),
  ("missing-rank-read",b'  cr:u64 = call(cs,cp) {"function":"getw"}\n',b''),
  ("seventeen-parameter-header",b'block coalesce(cs:mutbuf,cp:u64,cx:u64,cw:u64,ci:u64,cj:u64,',
   b'block coalesce(cs:mutbuf,cp:u64,cx:u64,cw:u64,ci:u64,rank_unused:u64,cj:u64,'),
 ]
 rows=[("restore-original18-parameter-body",p.replace(candidate,body,before)),("delete-entire-phase",p.replace(candidate,body,b""))]
 for label,a,b in changes:rows.append((label,p.replace(candidate,body,p.replace(body,a,b))))
 p.need(len(rows)==OWN_LOCAL,"all18 exact phase-source corruption controls");return rows
def local_variants(p,parent,candidate):
 pm=p.base();controls=parent_controls(p);original1083=pm.recover_parent(parent)
 original_variants=controls.local_variants(pm,original1083,parent)
 p.need(len(original_variants)==PARENT_LOCAL,"all197 exact frozen1102 source mutations")
 result=[]
 for label,damaged,origin in original_variants:
  result.append(("parent1102/"+label,lift_parent(p,parent,damaged,candidate),
   dict(original1102_mutant_sha256=p.sha(damaged),original=origin,actual_executing_source_mutated=True)))
 for label,damaged in own_variants(p,parent,candidate):
  result.append(("phase-abi/"+label,damaged,dict(actual_executing_source_mutated=True)))
 p.need(len(result)==len({name for name,_,_ in result})==LOCAL_CONTROLS,"all215 distinct actual corrected-source mutants")
 return result
def run_local(p,parent,candidate):
 pm=p.base();controls=parent_controls(p);original1083=pm.recover_parent(parent);module1083=pm.base()
 original1063=module1083.recover_parent(original1083)
 refresh=module1083.component("refresh");guard=load(refresh.HERE/"guard_controls.py","prelu_abi_exact_refresh_guard")
 refresh_report=guard.observe(refresh,original1063,candidate)
 metadata=module1083.component("metadata");guard=load(metadata.HERE/"guard_controls.py","prelu_abi_exact_metadata_guard")
 metadata_report=guard.observe(metadata,original1063,candidate)
 memberships=controls.shared_semantics(pm,original1083,candidate)
 interfaces=load(pm.prelu_component().HERE/"check_source_abi.py","prelu_abi_original_full25_interfaces").observe(pm,candidate)
 parsed=p.generic_parse(candidate)
 rows=[]
 for name,damaged,origin in local_variants(p,parent,candidate):
  p.need(damaged!=candidate,"complete actual source is changed")
  refusals=0
  for admit in (lambda:p.recover_parent(damaged),lambda:p.verify_parent(parent,damaged)):
   try:admit()
   except (ValueError,KeyError):refusals+=1
   else:raise AssertionError("damaged actual corrected source admitted: "+name)
  rows.append(dict(name=name,sha256=p.sha(damaged),origin=origin,production_refusals=refusals))
 p.need(len(rows)==LOCAL_CONTROLS and all(r["production_refusals"]==2 for r in rows),"all215/430 strict producer/reader refusals")
 return dict(status="PASS_LOCAL_SOURCE_CONTROLS_ONLY",source_sha256=p.sha(candidate),functions=p.FUNCTIONS,
  corrupted_candidates=LOCAL_CONTROLS,production_refusals=2*LOCAL_CONTROLS,controls=rows,
  original197_mutations_lifted_without_dropping_any=True,phase_abi_mutations=OWN_LOCAL,
  original_generic_parser_passed=True,parsed_blocks=parsed["blocks"],refresh_guards=refresh_report,
  metadata_guards=metadata_report,shared_membership=memberships,static_interfaces=interfaces,
  native_execution_performed=False,numerical_qualification_transferred=False)
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 for name in ("parent-source","fixed858-source","output"):parser.add_argument("--"+name,required=True,type=Path)
 parser.add_argument("--local-only",action="store_true");args=parser.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.version_info[:2]==(3,12)):
  raise ValueError("fixed isolated unoptimized CPython3.12")
 p=load(HERE/"project.py","prelu_abi_actual_source_admission");watched=p.verify_inputs()
 parent=p.read(args.parent_source.resolve(strict=True),p.PARENT);p.read(args.fixed858_source.resolve(strict=True),p.FIXED858)
 candidate=p.apply_extension(parent);p.generic_parse(candidate)
 local=run_local(p,parent,candidate);inherited=None;process=None
 args.output.parent.mkdir(parents=True,exist_ok=True)
 if not args.local_only:
  pm=p.base();module1083=pm.base();module1063=module1083.base()
  original1083=pm.recover_parent(parent);original1063=module1083.recover_parent(original1083);original1056=module1063.recover_parent(original1063)
  directory=args.output.parent/"inherited-source-controls";directory.mkdir(parents=True,exist_ok=False)
  parent_path=directory/"original1056.hepta";parent_path.write_bytes(original1056);report=directory/"report.json"
  argv=[sys.executable,"-I","-S","-B",str(module1063.HERE/"source_controls.py"),
   "--parent-source",str(parent_path),"--fixed858-source",str(args.fixed858_source),"--output",str(report)]
  start=time.monotonic()
  with (directory/"stdout").open("xb") as stdout,(directory/"stderr").open("xb") as stderr:
   child=subprocess.run(argv,cwd=p.ROOT,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,timeout=7200,check=False)
  process=dict(argv=argv,exit_code=child.returncode,seconds=time.monotonic()-start,stdout_EOF=True,stderr_EOF=True,
   stdout_sha256=p.sha((directory/"stdout").read_bytes()),stderr_sha256=p.sha((directory/"stderr").read_bytes()))
  p.need(child.returncode==0,"all original111 controls execute exactly once")
  inherited=json.loads(p.read(report.resolve(strict=True)))
  p.need(inherited["status"]=="PASS_SOURCE_CONTROLS_ONLY" and inherited["source_sha256"]==module1063.source_sha256()
   and inherited["functions"]==1063 and inherited["corrupted_candidates"]==111 and
   inherited["production_refusals"]==222 and inherited["all_inputs_unchanged"] and parent_path.read_bytes()==original1056,"complete inherited111 gates and bytes")
 p.need(all(p.read(path)==raw for path,raw in watched.items()),"all complete source inputs unchanged")
 result=dict(schema="heptatorch.integrated-activation1102-abi.source-controls.v1",
  status="PASS_LOCAL_SOURCE_CONTROLS_ONLY" if args.local_only else "PASS_SOURCE_CONTROLS_ONLY",
  source_sha256=p.sha(candidate),functions=p.FUNCTIONS,local_controls=local,inherited_controls=inherited,
  inherited_process=process,inherited111_executions=0 if args.local_only else 1,
  corrupted_candidates=LOCAL_CONTROLS+(0 if args.local_only else 111),
  production_refusals=2*LOCAL_CONTROLS+(0 if args.local_only else 222),
  all_inputs_unchanged=True,native_execution_performed=False,numerical_qualification_transferred=False)
 with args.output.open("x") as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
 print(json.dumps({k:result[k] for k in ("status","source_sha256","functions","corrupted_candidates","production_refusals","inherited111_executions")}),flush=True)
if __name__=="__main__":main()
