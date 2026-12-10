#!/usr/bin/env python3
"""Complete-source metadata negative controls, independently composable with new kernels."""
import argparse,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec);sys.modules[name]=value
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),value.__dict__);return value
def local_variants(p,parent,candidate):
 rows=p.bodies(candidate);original=p.bodies(parent);name="inspect_command";body=rows[name]
 p.need(body==p.forward_bodies()[name],"the exact changed metadata body inside any composed candidate")
 def damaged(before,after):return p.once(candidate,body,p.once(body,before,after))
 variants=[
  ("truncated-complete-source",candidate[:-1]),
  ("extra-source-byte",candidate+b"\n"),
  ("wrong-envelope",p.once(candidate,b"heptatorch_runtime\n",b"wrong_runtime\n")),
  ("restore-unwanted-history-refresh",p.once(candidate,body,original[name])),
  ("skip-original-public-node-validation",damaged(b'  v22:u64 = call(v10,v21) {"function":"public_node"}\n',b'  v22:u64 = const() {"value":1}\n')),
  ("skip-original-handle-resolution",damaged(b'  v21:u64 = call(v10,v20) {"function":"resolve_handle"}\n',b'  v21:u64 = const() {"value":0}\n')),
  ("reverse-metadata-opcode-selector",damaged(b"v7:bool = compare.eq(v5,v6)",b"v7:bool = compare.ne(v5,v6)")),
  ("wrong-metadata-opcode",damaged(b'v6:u64 = const() {"value":13}',b'v6:u64 = const() {"value":14}')),
  ("validate-unresolved-handle",damaged(b"call(v10,v21)",b"call(v10,v20)")),
  ("call-full-refresh-directly",damaged(b'{"function":"public_node"}',b'{"function":"to_view_refresh"}')),
  ("add-unrelated-global-view-scan",damaged(b"  jump b3(v8,v9,v10,v11,v12)\n",b'  unwanted:u64 = call(v10) {"function":"to_view_sync_requires"}\n  jump b3(v8,v9,v10,v11,v12)\n')),
  ("bypass-original-inspect-wrapper",damaged(b'{"function":"view_previous_inspect_command"}',b'{"function":"dtype_original_inspect_command"}')),
  ("wrong-original-output-position",damaged(b"call(v23,v24,v25,v26,v27)",b"call(v23,v24,v25,v26,v26)")),
 ]
 p.need(len(variants)==len({label for label,raw in variants}),"one complete source per negative control")
 return variants
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--parent-source",type=Path,required=True);parser.add_argument("--output",type=Path,required=True)
 args=parser.parse_args()
 if not(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site
  and sys.flags.dont_write_bytecode and not sys.flags.optimize):raise ValueError("isolated source-only CPython3.12")
 p=load(HERE/"project.py","inspect1063_actual_production_controls")
 watched=p.verify_inputs();parent=p.read(args.parent_source.resolve(strict=True),p.PARENT)
 candidate=p.apply_extension(parent);proof=p.verify_parent(parent,candidate)
 guard=load(HERE/"guard_controls.py","inspect1063_actual_dispatch_interpretation")
 guards=guard.observe(p,parent,candidate);results=[]
 for name,damaged in local_variants(p,parent,candidate):
  p.need(damaged!=candidate,"actual complete candidate corrupted")
  refused=0
  for reader in (lambda:p.recover_parent(damaged),lambda:p.verify_parent(parent,damaged)):
   try:reader()
   except (ValueError,KeyError):refused+=1
   else:raise AssertionError("production source reader admitted: "+name)
  results.append(dict(name=name,sha256=p.sha(damaged),rejected_by_production_readers=refused))
 p.need(all(row["rejected_by_production_readers"]==2 for row in results),"all damaged full sources refused")
 p.need(all(p.read(path)==raw for path,raw in watched.items()),"all complete owned and inherited inputs unchanged")
 report=dict(schema="heptatorch.integrated1063-inspect.source-controls.v1",status="PASS_SOURCE_CONTROLS_ONLY",
  functions=p.FUNCTIONS,source_sha256=p.sha(candidate),source_proof=proof,guard_interpretation=guards,
  integration_corrupted_candidates=len(results),corrupted_candidates=len(results),production_refusals=len(results)*2,
  controls=results,all_inputs_unchanged=True,inherited_controls_executed_here=False,
  inherited111_controls_required_once_in_final_integration=True,native_runtime_executed=False,Torch_executed=False,
  numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 args.output.parent.mkdir(parents=True,exist_ok=True)
 with args.output.open("x") as f:json.dump(report,f,sort_keys=True,indent=2);f.write("\n")
 print(json.dumps(dict(status=report["status"],source_sha256=report["source_sha256"],functions=p.FUNCTIONS,
  damaged_full_sources=len(results),production_refusals=2*len(results),guard_cases=guards["cases"])),flush=True)
if __name__=="__main__":main()
