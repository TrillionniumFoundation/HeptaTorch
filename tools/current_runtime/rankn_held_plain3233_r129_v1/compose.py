#!/usr/bin/env python3
"""Guard dead descriptors before the unchanged held-plain selected scan on exact3232."""
import argparse,ast,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PREFIX="ranknheldplain3232_"
PARENT=dict(bytes=10648133,sha256="24e809918852cf2a3374bf31710e521aff52c25a77848782bfd782a729535111")
FIXED={
 "basis-hia-dsl.py":dict(bytes=50301,sha256="22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77"),
 "basis-source-checker.py":dict(bytes=9493,sha256="9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"),
 "basis-call-checker.py":dict(bytes=12760,sha256="2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"),
 "basis-build-portable.py":dict(bytes=18770,sha256="6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead")
}
WRAPPED=("ranknmmad3128_held_plain_input",)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):
 if isinstance(b,str):b=b.encode()
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary whole source");b=p.read_bytes();z=p.lstat()
 need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")) and len(b)==a.st_size,"stable whole source")
 return b
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def derive(old,dsl):
 tree=ast.parse(dsl);names={"need","args","Function","result","error"};nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
 need({n.name for n in nodes}==names and len(nodes)==5,"entire fixed DSL implementation")
 env=dict(json=json,PREFIX=PREFIX);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(HERE/"basis-hia-dsl.py"),"exec"),env)
 F,args,result=(env[n] for n in ("Function","args","result"))
 name="ranknmmad3128_held_plain_input";body=old[name]
 need(pin(body)==dict(bytes=2100,sha256="0cb756113a974b86371260ec14578cb6918adc3d5ab5d94846c2f36876840b97"),"whole exact original held-plain scanner")
 before='  v15:u64 = call(candidate_s,candidate_i) {"function":"ranknmmad3128_selected"}'
 after='  v15:u64 = call(candidate_s,candidate_i) {"function":"ranknheldplain3232_live_selected"}'
 need(body.count(before)==1 and "ranknheldplain3232_" not in body,"one exact original scanner callsite")
 replaced={name:body.replace(before,after,1)}
 need(replaced[name].replace(after,before,1)==body,"complete original scanner inverse")
 # The unchanged loop proves 0 < candidate_i < state[8]. A dead descriptor
 # must not enter rankn_previous_valid, which publishes terror(1).
 # Keep the original selected call for every nonzero live word, including
 # malformed nonzero words, so its complete old validation is not weakened.
 f=F("live_selected",args("s","node"));s,node=f.start;p=f.call("dptr",s,node)
 live=f.load(s,p,304);dead=f.op("compare.eq",live,f.const(0))
 f.branch(dead,"zero",[],"selected",[s,node])
 s,node=f.block("selected",args("s","node"));f.ret(f.call("ranknmmad3128_selected",s,node))
 result(f,"zero",0);helper=f.done();added={f.name:helper}
 need(f.name not in old and helper.count('"function":"ranknmmad3128_selected"')==1,"fresh helper and unchanged live selected callee")
 guard=helper.split("block selected(")[0];zero=helper.split("block zero()")[1]
 need(set(re.findall(r'"function":"([^"]+)"',guard))=={"dptr","getw"} and '"function"' not in zero
      and "buffer.store" not in zero and "owner.drop" not in zero,"dead branch cannot call or publish an error")
 inverses={name:dict(original=pin(body),derived=pin(replaced[name]),before=before,after=after,count=1,
                    complete_original_inverse=True,entire_original_scanner_loop_parent_and_edge_checks_unchanged=True)}
 return added,replaced,inverses
def closure(functions,roots):
 found=set();todo=list(roots);external=set()
 while todo:
  name=todo.pop()
  if name in found:continue
  if name not in functions:external.add(name);continue
  found.add(name);todo.extend(re.findall(r'"function":"([^"]+)"',functions[name]))
 return sorted(found),sorted(external)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated unoptimized source producer")
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--parent",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 inputs={};raw=read(a.parent);need(pin(raw)==PARENT,"exact complete3232 parent");inputs[str(a.parent.absolute())]=PARENT
 for name,want in FIXED.items():need(pin(read(HERE/name))==want,"complete original source dependency");inputs[str(HERE/name)]=want
 inputs[str(Path(__file__).resolve())]=pin(read(__file__))
 S=module(HERE/"basis-source-checker.py","rankndetach_complete_source_checks");C=module(HERE/"basis-call-checker.py","rankndetach_complete_call_checks");P=module(HERE/"basis-build-portable.py","rankndetach_complete_parser")
 before_bytes=S.functions(raw);before={n:b.decode() for n,b in before_bytes.items()};need(len(before)==3232 and PREFIX not in raw.decode(),"complete parent census/fresh prefix")
 added,replaced,inverses=derive(before,read(HERE/"basis-hia-dsl.py"));source=raw.decode()
 for name,body in replaced.items():need(source.count(before[name])==1,"one complete replacement");source=source.replace(before[name],body,1)
 suffix="".join(added[n] for n in sorted(added));source+=suffix;restored=source[:-len(suffix)]
 for name in reversed(WRAPPED):need(restored.count(replaced[name])==1,"one complete inverse replacement");restored=restored.replace(replaced[name],before[name],1)
 need(restored.encode()==raw,"whole current3232 parent inverse")
 after_bytes=S.functions(source.encode());after={n:b.decode() for n,b in after_bytes.items()}
 need(len(after)==3233 and set(after)==set(before)|set(added),"complete3233 census")
 need(all(after[n]==body for n,body in before.items() if n not in WRAPPED),"all3231 other complete bodies unchanged")
 for name,body in after_bytes.items():S.check_function(name,body)
 parsed=P.parse_source(source.encode());need(parsed["definitions"]==after_bytes and not parsed["imports"] and not parsed["exports"],"complete original strict production envelopes")
 external=C.check_calls(before,after);pure,px=closure(after,["dptr","getw"])
 forbidden=('"function":"putw"','"function":"terror"','"function":"typed_store"','"function":"so_put"','buffer.store(','buffer.store_bytes(','buffer.try_new(','owner.drop(')
 need(not px and all(not any(t in after[n] for t in forbidden) for n in pure),"complete guard primitive closure is read-only/no error publication/no allocation")
 needed,ex=closure(after,[*WRAPPED,*added])
 need(all(pin(read(p))==w for p,w in inputs.items()),"all complete source inputs unchanged")
 report=dict(schema="heptatorch.rankn-held-plain-live-guard.complete-source.r128.v1",status="PASS_COMPLETE_SOURCE_INVERSE",parent=PARENT,source=pin(source),parent_functions=3232,functions=3233,changed_functions=list(WRAPPED),added_functions=sorted(added),unchanged_parent_functions=3231,whole_parent_inverse=True,complete_parent_inverse=True,whole_function_inverses=inverses,all_function_SSA_checked=True,native_call_arity_checked=True,native_call_DAG_checked=True,exact_external_calls=external,strict_source_parser={k:parsed[k] for k in ("functions","blocks","instructions")},readonly_guard_primitive_closure=pure,complete_dependency_closure=needed,complete_external_dependency_closure=ex,original_bodies={n:before[n] for n in WRAPPED},inputs=inputs,all_complete_inputs_unchanged=True,guard_only_dead_304_zero=True,all_nonzero_304_use_original_selected=True,original_loop_bounds_parent_and_edge_checks_unchanged=True,selected_and_valid_bodies_unchanged=True,previous_error_not_cleared=True,other_GC_audit_backward_gradient_assignment_bodies_unchanged=True,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(source.encode());(a.output/"complete-delta.hepta").write_text("".join(replaced.values())+suffix);(a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k] for k in ("status","source","functions","changed_functions","added_functions")}),flush=True)
if __name__=="__main__":main()
