#!/usr/bin/env python3
"""Preserve current typed training while propagating ownership and arrival order in F64 input DAGs."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=9680608,sha256="4836bfe73403e3cbd3e46d7f0310d54a0ccf8853095d59b5b79a25421d329441")
INPUTS={"kernels.hepta":{"bytes":8427,"sha256":"48f17a4ae16efe6c40979995b7895e621ff83b920d2ebe144c0c3a6d4b3a8afc"},"basis-donor-kernels.hepta":{"bytes":8415,"sha256":"23c2e705781980635c8a8e8ff105e22385a5156f948485add33e9eadc99d7843"},"basis-input-backward2962.hepta":{"bytes":4746,"sha256":"616537f38ca3e65379de0209fe82154a58b80158f72d5952e7672edc48a2b611"},"kernel-inverse.json":{"bytes":934,"sha256":"9763e078aed3082a1b20d12293d9857e76389ed316376703967050eaa6978415"},"dependency-pins.json":{"bytes":2423,"sha256":"975e310c0ac99cd6328aa447e45d699468b0687d636e3c8991f400cceba31f37"},"basis-source-checker.py":{"bytes":9493,"sha256":"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"}}
FUNCTION=re.compile(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(r'call\(([^\n]*)\) \{"function":"([^"]+)"\}')
TARGET="f64mmad2806_input_backward"
ALIAS="trainingf64_owned_previous_input_backward"
OWNED="trainingf64_owned_shared_sum"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):
 if isinstance(b,str):b=b.encode("ascii")
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary source")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable entire input")
 return b
def functions(t,count):
 matches=list(FUNCTION.finditer(t));f={m[1]:m[0] for m in matches}
 need(len(matches)==len(f)==len(re.findall(r"^fn ",t,re.M))==count,"complete function population")
 return f
def rename(body,old,new):
 before="fn "+old+"(";after="fn "+new+"("
 need(body.startswith(before) and body.count(before)==1 and after not in body,"entire declaration rename")
 return body.replace(before,after,1)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source admission")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 raw=read(a.parent);need(pin(raw)==PARENT,"whole current2962 parent")
 inputs={}
 for name,want in INPUTS.items():
  b=read(HERE/name);need(pin(b)==want,"whole frozen source "+name);inputs[name]=b
 parent=raw.decode("ascii");old=functions(parent,2962);kernels=inputs["kernels.hepta"].decode("ascii");new=functions(kernels,2)
 need(set(new)=={TARGET,OWNED} and OWNED not in old and ALIAS not in old,"exact fresh integration scope")
 need(old[TARGET].encode()==inputs["basis-input-backward2962.hepta"],"whole current backward preserved")
 inverse=json.loads(inputs["kernel-inverse.json"]);need(pin(kernels)=={k:inverse["derived"][k] for k in ("bytes","sha256")},"whole emitted donor body")
 recovered=kernels
 for edit in reversed(inverse["edits"]):
  need(recovered.count(edit["after"])==edit["count"],"whole kernel inverse count")
  recovered=recovered.replace(edit["after"],edit["before"])
 need(recovered.encode()==inputs["basis-donor-kernels.hepta"] and pin(recovered)=={k:inverse["original"][k] for k in ("bytes","sha256")},"entire two donor functions recovered")
 dependency=json.loads(inputs["dependency-pins.json"])
 direct={callee for _,callee in CALL.findall(kernels)}-{OWNED}
 need(direct==set(dependency),"all direct helper dependencies explicitly accounted")
 for name,item in dependency.items():
  need(item["equal"] is True and item["donor_sha256"]==item["parent_sha256"]==pin(old[name])["sha256"],"whole original direct helper "+name)
 alias=rename(old[TARGET],TARGET,ALIAS);suffix=new[OWNED]+alias
 need(parent.count(old[TARGET])==1,"unique complete original function")
 source=parent.replace(old[TARGET],new[TARGET],1)+suffix;current=functions(source,2964)
 backward=source[:-len(suffix)]
 need(backward.count(new[TARGET])==1 and rename(current[ALIAS],ALIAS,TARGET)==old[TARGET],"whole preserved original alias")
 backward=backward.replace(new[TARGET],rename(current[ALIAS],ALIAS,TARGET),1)
 need(backward.encode()==raw,"every current2962 source byte recovered")
 need(all(current[n]==body for n,body in old.items() if n!=TARGET),"all2961 other functions unchanged")
 need(FUNCTION.sub("",source)==FUNCTION.sub("",parent),"all nonfunction bytes unchanged")
 spec=importlib.util.spec_from_file_location("owned2964_original_checker",HERE/"basis-source-checker.py");checker=importlib.util.module_from_spec(spec);sys.modules[spec.name]=checker;spec.loader.exec_module(checker)
 arities={m[1]:len(m[2].split(",")) if m[2] else 0 for m in FUNCTION.finditer(source)}
 external={"cg_putw":3,"rng_next":1,"rng_next64":1,"rng_restore":3,"rng_seed":2,"rng_unit32":1,"rng_unit64":1,"round_bf16":1,"round_f16":1}
 arities.update(external);edges={};calls=0
 for name,body in current.items():
  checker.check_function(name,body.encode("ascii"));edges[name]=set()
  for args,callee in CALL.findall(body):
   need(callee in arities and arities[callee]==(len(args.split(",")) if args else 0),"complete call arity "+name+" -> "+callee)
   edges[name].add(callee);calls+=1
 need(set().union(*edges.values())-current.keys()==set(external),"unchanged complete external call set")
 active=set();done=set()
 def visit(name):
  need(name not in active,"complete acyclic native graph")
  if name in done:return
  active.add(name)
  for callee in sorted(edges[name]&current.keys()):visit(callee)
  active.remove(name);done.add(name)
 for name in current:visit(name)
 for name in (TARGET,OWNED):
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
 for name,b in inputs.items():need(read(HERE/name)==b,"all input source bytes unchanged")
 need(read(a.parent)==raw,"whole current parent unchanged")
 report=dict(schema="heptatorch.f64-input-owned2964.source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",parent=PARENT,source=pin(source),functions=2964,parent_functions=2962,changed_functions=[TARGET],added_functions=[OWNED,ALIAS],original_unchanged_functions=2961,complete_parent_inverse=True,whole_parent_inverse=True,whole_donor_function_inverse=True,all_11_direct_helper_bodies_unchanged=True,all_current_half_view_layout_version_functions_unchanged=True,all_original_f64_seed_bodies_unchanged=True,native_call_arity_checked=True,native_call_DAG_checked=True,all_function_SSA_and_block_arities_checked=True,all_new_blocks_reachable=True,native_calls_checked=calls,inputs={str(HERE/k):pin(v) for k,v in inputs.items()},native_executed=False,runtime_qualified=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(source.encode("ascii"));(a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 (a.output/"complete-delta.hepta").write_text(new[TARGET]+suffix)
 print(json.dumps({k:report[k] for k in ("status","source","functions","changed_functions","added_functions","complete_parent_inverse")}),flush=True)
if __name__=="__main__":main()
