#!/usr/bin/env python3
"""Preserve temporary gradient layouts and apply the leaf layout contract at accumulation."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=9689050,sha256="b3beaa625a88f32364c4496b100c8afb6539e36ae4dba8b55cb620c7f9e471d9")
INPUTS={"kernels.hepta":{"bytes":19070,"sha256":"24fafb95d05ad3574fa1f38b8bc129032848e2a3969bea0bcae3af6e4807cb64"},"basis-parent-kernels.hepta":{"bytes":9980,"sha256":"448f01b5145c423eb1b836d62ea5394d80636a24545d2336a86bb65b3bab3768"},"basis-unary-step.hepta":{"bytes":2148,"sha256":"28a25c9150c28e8c477107a98950db132df8ba5fafcd852bfbef59bcb3c053ee"},"kernel-inverse.json":{"bytes":2737,"sha256":"26f6aec26366de4716d03e0500188897d70b6780a2240b38a6c8be1dd69b7f3a"},"basis-source-checker.py":{"bytes":9493,"sha256":"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"}}
FUNCTION=re.compile(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(r'call\(([^\n]*)\) \{"function":"([^"]+)"\}')
TARGETS=("f64mmad2806_right_contract","f64mmad2806_leaf_accumulate","f64mmad2806_input_backward")
HELPERS=("trainingf64_right_gradient_layout","trainingf64_input_layout_matches","trainingf64_input_layout_step")
ALIASES={name:"trainingf64_layout_previous_"+name.removeprefix("f64mmad2806_") for name in TARGETS}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):
 if isinstance(b,str):b=b.encode("ascii")
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"regular complete source")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"unchanged complete source");return b
def functions(t,count):
 matches=list(FUNCTION.finditer(t));f={m[1]:m[0] for m in matches}
 need(len(matches)==len(f)==len(re.findall(r"^fn ",t,re.M))==count,"whole unique function population");return f
def rename(body,old,new):
 before="fn "+old+"(";after="fn "+new+"("
 need(body.startswith(before) and body.count(before)==1 and after not in body,"entire declaration rename");return body.replace(before,after,1)
def undo(body,edits):
 for edit in reversed(edits):
  need(body.count(edit["after"])==edit["count"],"exact complete inverse site");body=body.replace(edit["after"],edit["before"])
 return body
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated source gate")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 raw=read(a.parent);need(pin(raw)==PARENT,"whole owned2964 source")
 inp={}
 for name,want in INPUTS.items():
  b=read(HERE/name);need(pin(b)==want,"complete fixed source "+name);inp[name]=b
 parent=raw.decode("ascii");old=functions(parent,2964);new=functions(inp["kernels.hepta"].decode("ascii"),6);basis=functions(inp["basis-parent-kernels.hepta"].decode("ascii"),3)
 need(set(new)==set(TARGETS+HELPERS) and set(basis)==set(TARGETS),"exact whole replacement/addition populations")
 need(not (set(HELPERS)|set(ALIASES.values()))&old.keys(),"fresh isolated helper namespace")
 for name in TARGETS:need(basis[name]==old[name],"entire original affected function "+name)
 proof=json.loads(inp["kernel-inverse.json"])
 need(undo(new[TARGETS[0]],proof["right"])==old[TARGETS[0]],"whole right-gradient function inverse")
 need(undo(new[TARGETS[2]],proof["input"])==old[TARGETS[2]],"whole input traversal inverse")
 need(undo(new[HELPERS[2]],proof["step"]).encode()==inp["basis-unary-step.hepta"]==old["f64ad_step"].encode(),"entire original unary VJP retained")
 source=parent
 for name in TARGETS:
  need(source.count(old[name])==1,"single complete base function");source=source.replace(old[name],new[name],1)
 suffix="".join(new[name] for name in HELPERS)+"".join(rename(old[name],name,ALIASES[name]) for name in TARGETS)
 source+=suffix;current=functions(source,2970);recovered=source[:-len(suffix)]
 for name in reversed(TARGETS):
  previous=rename(current[ALIASES[name]],ALIASES[name],name);need(previous==old[name] and recovered.count(new[name])==1,"whole preserved original alias")
  recovered=recovered.replace(new[name],previous,1)
 need(recovered.encode()==raw,"every original source byte recovered")
 need(all(current[n]==body for n,body in old.items() if n not in TARGETS),"all2961 unaffected functions unchanged")
 need(FUNCTION.sub("",source)==FUNCTION.sub("",parent),"all original nonfunction bytes unchanged")
 spec=importlib.util.spec_from_file_location("layout2970_original_checker",HERE/"basis-source-checker.py");checker=importlib.util.module_from_spec(spec);sys.modules[spec.name]=checker;spec.loader.exec_module(checker)
 arities={m[1]:len(m[2].split(",")) if m[2] else 0 for m in FUNCTION.finditer(source)}
 external={"cg_putw":3,"rng_next":1,"rng_next64":1,"rng_restore":3,"rng_seed":2,"rng_unit32":1,"rng_unit64":1,"round_bf16":1,"round_f16":1}
 arities.update(external);edges={};calls=0
 for name,body in current.items():
  checker.check_function(name,body.encode("ascii"));edges[name]=set()
  for args,callee in CALL.findall(body):
   need(callee in arities and arities[callee]==(len(args.split(",")) if args else 0),"whole native call arity "+name+" -> "+callee);edges[name].add(callee);calls+=1
 need(set().union(*edges.values())-current.keys()==set(external),"whole unchanged external call set")
 active=set();done=set()
 def visit(name):
  need(name not in active,"whole native acyclic graph")
  if name in done:return
  active.add(name)
  for callee in sorted(edges[name]&current.keys()):visit(callee)
  active.remove(name);done.add(name)
 for name in current:visit(name)
 for name in TARGETS+HELPERS:
  body=current[name];labels=re.findall(r"^block (\w+)\(",body,re.M);entry=re.search(r" entry\((\w+)\)",body)[1];blocks=re.split(r"(?=^block )",body,flags=re.M)[1:];graph={}
  for block in blocks:
   label=re.match(r"block (\w+)\(",block)[1]
   graph[label]=set(re.findall(r"(?:jump |branch \w+ )(\w+)\(",block))|set(re.findall(r"^  branch \w+ \w+\([^\n]*\) (\w+)\(",block,re.M))
  reachable=set();todo=[entry]
  while todo:
   n=todo.pop()
   if n in reachable:continue
   reachable.add(n);todo.extend(graph[n]-reachable)
  need(reachable==set(labels),"all new basic blocks reachable")
 for name,b in inp.items():need(read(HERE/name)==b,"every original source input unchanged")
 need(read(a.parent)==raw,"complete parent unchanged")
 report=dict(schema="heptatorch.f64-input-layout2970.source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",parent=PARENT,source=pin(source),functions=2970,parent_functions=2964,changed_functions=list(TARGETS),added_functions=list(HELPERS)+list(ALIASES.values()),original_unchanged_functions=2961,complete_parent_inverse=True,whole_parent_inverse=True,all_native_call_arities_checked=True,native_call_arity_checked=True,native_call_DAG_checked=True,all_function_SSA_and_block_arities_checked=True,all_new_blocks_reachable=True,all_original_f64_seed_and_half_view_layout_functions_unchanged=True,retained_gradient_functions_unchanged=True,native_calls_checked=calls,inputs={str(HERE/k):pin(v) for k,v in inp.items()},mathematical_vjp_word_unchanged=True,case_specific_version_adjustments=False,native_executed=False,runtime_qualified=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(source.encode());(a.output/"complete-delta.hepta").write_text("".join(new[n] for n in TARGETS)+suffix);(a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k] for k in ("status","source","functions","changed_functions","added_functions","complete_parent_inverse")}),flush=True)
if __name__=="__main__":main()
