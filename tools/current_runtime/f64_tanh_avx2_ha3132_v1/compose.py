#!/usr/bin/env python3
"""Validate the complete tanh-compensated-avx2-table3132 source against the exact tanh-compensated-avx2-table3131."""
import argparse,ast,hashlib,importlib.util,json,os,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PARENT=dict(bytes=10233316,sha256="4885d3225ad799a300c9ae4480e7877c884cfd159909be60f8081c08090b5004")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary complete single-link input")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 return b
def module(p,n):
 b=read(p);s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);need(read(p)==b,"whole imported source unchanged");return m
def compose(parent_path):
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated full source gate")
 parent=read(parent_path);need(pin(parent)==PARENT,"whole exact tanh-compensated-avx2-table3131 parent")
 lock_raw=read(HERE/"inputs-lock.json");lock=json.loads(lock_raw)
 inputs={str(HERE/"inputs-lock.json"):pin(lock_raw),str(parent_path):PARENT}
 for rel,want in lock["files"].items():
  p=ROOT/rel;need(pin(read(p))==want,"complete frozen source "+rel);inputs[str(p)]=want
 g=module(HERE/"graft.py","tanh_compensated_avx2_table3132_whole_graft")
 text,inverse=g.compose(parent);source=text.encode();old={n:b.encode() for n,b in g.functions(parent.decode()).items()};after={n:b.encode() for n,b in g.functions(text).items()}
 need(len(old)==3131 and len(after)==3132 and inverse["whole_parent_inverse"] and inverse["unchanged_parent_functions"]==3130,"complete original inverse and population")
 c=module(ROOT/"tools/current_runtime/common2764_bool_bitwise_v1/compose.py","tanh_compensated_avx2_table_complete_structural")
 structure=c.structural(parent,source)
 checker=module(ROOT/c.CHECKER,"tanh_compensated_avx2_table_complete_SSA_checker")
 for n,b in after.items():checker.check_function(n,b)
 parser=module(ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py","tanh_compensated_avx2_table_production_parser")
 parsed=parser.parse_source(source);before_parsed=parser.parse_source(parent)
 need(parsed["definitions"]==after and before_parsed["definitions"]==old and not parsed["imports"] and not parsed["exports"] and not before_parsed["imports"] and not before_parsed["exports"],"whole strict production envelopes")
 calls=module(ROOT/"tools/current_runtime/rankn_matmul_current3082_v1/basis-call-checker.py","tanh_compensated_avx2_table_complete_calls")
 external=calls.check_calls({n:b.decode() for n,b in old.items()},{n:b.decode() for n,b in after.items()})
 closure,closure_external=c.closure(after,[g.TARGET,g.HELPER,g.ALIAS],checker.external(old))
 roots_source=read(ROOT/"tools/current_runtime/f64_elementary3089_v1/compose.py");tree=ast.parse(roots_source)
 declarations=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="READONLY_ROOTS" for t in n.targets)]
 need(len(declarations)==1,"one complete fixed readonly declaration")
 roots=list(ast.literal_eval(declarations[0].value))+["f64elementary3112_parent_geometry_valid","f64elementary3112_local_node_valid","f64elementary3112_input_valid","f64inplacead_node_valid","f64mixed3118_step_valid","f64mixed3118_chain_valid"]
 roots=list(dict.fromkeys(roots));need(len(roots)==22,"all22 inherited admission roots")
 forbidden=(b'"function":"putw"',b'"function":"terror"',b'"function":"typed_store"',b'"function":"so_put"',b"buffer.store(",b"buffer.store_bytes(",b"buffer.try_new(",b"owner.drop(")
 readonly={}
 for root in roots:
  before,oldext=c.closure(old,[root],set());reachable,ex=c.closure(after,[root],set())
  need(not oldext and not ex and before==reachable and all(not any(x in after[n] for x in forbidden) for n in reachable),"entire inherited readonly closure unchanged "+root)
  readonly[root]=reachable
 need(read(parent_path)==parent and read(HERE/"inputs-lock.json")==lock_raw and all(pin(read(p))==want for p,want in inputs.items()),"every complete input unchanged")
 report=dict(schema="heptatorch.f64-tanh-compensated-avx2-table3132.source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",parent=PARENT,source=pin(source),functions=3132,changed_functions=[g.TARGET],added_functions=[g.ALIAS],unchanged_parent_functions=3130,complete_parent_inverse=True,derivation=inverse,structure=structure,all_function_SSA_checked=True,strict_source_parser={k:parsed[k] for k in ("functions","blocks","instructions")},exact_external_calls=external,complete_dependency_closure=closure,complete_external_dependency_closure=closure_external,readonly_admission_closures=readonly,all_complete_inputs_unchanged=True,inputs=inputs,actual_pid=os.getpid(),actual_orig_argv=sys.orig_argv,native_executed=False,Torch_executed=False,runtime_qualified=False,previous_numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 return source,report
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 source,report=compose(a.parent);a.output.mkdir(parents=True,exist_ok=False)
 (a.output/"aggregate.hepta").write_bytes(source);(a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 g=module(HERE/"graft.py","tanh_compensated_avx2_table_complete_output");fs=g.functions(source.decode());(a.output/"complete-delta.hepta").write_text("".join(fs[n] for n in report["changed_functions"]+report["added_functions"]))
 print(json.dumps({k:report[k] for k in ("status","source","functions","changed_functions","added_functions","complete_parent_inverse")},sort_keys=True),flush=True)
if __name__=="__main__":main()
