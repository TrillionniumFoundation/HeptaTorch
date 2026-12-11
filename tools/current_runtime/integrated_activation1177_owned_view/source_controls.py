#!/usr/bin/env python3
"""Reject complete ownership-source corruptions and retain every original774 source gate."""
import argparse,importlib.util,json,lzma,re,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
LOCAL_VARIANTS=33
SEMANTIC=[
 ("dview-loses-view-base-class","dview_construct_incoming",b'v570:u64 = const() {"value":3}',b'v570:u64 = const() {"value":2}'),
 ("view-class-bind-rejected","incoming_bind",b'v15:u64 = const() {"value":3}',b'v15:u64 = const() {"value":2}'),
 ("unknown-kind-four-admitted","incoming_bind",b'v15:u64 = const() {"value":3}',b'v15:u64 = const() {"value":4}'),
 ("alias-loses-view-class","incoming_describe_alias",b'owned_view_selected_kind:u64 = select(preserve_owned_view,owned_view_class,v17)',b'owned_view_selected_kind:u64 = select(preserve_owned_view,v17,v17)'),
 ("alias-replaces-original-TensorImpl","incoming_describe_alias",b'v41:u64 = call(v15,v40,v18)',b'v41:u64 = call(v15,v40,v17)'),
 ("alias-borrowed-upgraded","incoming_describe_alias",b'preserve_owned_view:bool = bool.and(source_is_owned_view,requested_owned)',b'preserve_owned_view:bool = bool.or(source_is_owned_view,requested_owned)'),
 ("fresh-view-steal-blocked","gradient_accumulate",b'v64:bool = bool.or(ordinary_owned,view_owned)',b'v64:bool = bool.and(ordinary_owned,view_owned)'),
 ("historical-view-steal-blocked","history_accumulate_source",b'v82:bool = bool.or(ordinary_owned,view_owned)',b'v82:bool = bool.and(ordinary_owned,view_owned)'),
 ("temporary-view-inplace-enabled","incoming_can_accumulate",b'v6:u64 = const() {"value":2}',b'v6:u64 = const() {"value":3}'),
 ("logical-reference-release-incremented","incoming_drop_value",b'v58:u64 = int.sub.wrap(v52,v57)',b'v58:u64 = int.add.wrap(v52,v57)')
]
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def save(path,value):
 with path.open("x") as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def rejected(call):
 try:call()
 except (ValueError,AssertionError,KeyError,TypeError):return True
 return False
def variants(p,candidate):
 rows=p.bodies(candidate)
 for name in sorted(p.CHANGED):
  body=rows[name]
  yield name+"/removed",candidate.replace(body,b"",1),False,False
  yield name+"/duplicate",candidate+body,True,False
  match=re.search(rb'const\(\) \{"value":([0-9]+)\}',body)
  p.need(match is not None,"actual complete native constant")
  old=match[0];new=old.replace(match[1],str(int(match[1])+1).encode(),1)
  yield name+"/constant",candidate.replace(body,body.replace(old,new,1),1),False,False
  match=re.search(rb'"function":"([^"]+)"',body);p.need(match is not None,"actual native call")
  damaged=body[:match.start(1)]+b"owned_view_missing_external"+body[match.end(1):]
  yield name+"/unknown-call",candidate.replace(body,damaged,1),True,False
 for label,name,before,after in SEMANTIC:
  p.need(rows[name].count(before)==1,"one exact tested semantic site")
  yield "semantics/"+label,candidate.replace(rows[name],rows[name].replace(before,after,1),1),False,True
 name="incoming_bind";body=rows[name]
 blocks=list(re.finditer(rb"(?m)^block (\w+)\(([^)]*)\)",body));p.need(len(blocks)>=2,"whole original block list")
 original=blocks[1][2].split(b",")[0].split(b":")[0]
 entry=blocks[0][2].split(b",")[0].split(b":")[0]
 p.need(original!=entry,"distinct original block-local binders")
 bad=re.sub(rb"\b"+re.escape(original)+rb"\b",entry,body)
 yield "scope/global-definition",candidate.replace(body,bad,1),True,False
 first_return=re.search(rb"(?m)^  ret\((\w+)\)",body)
 p.need(first_return is not None and first_return[1]!=entry,"nonentry return site")
 bad=body[:first_return.start(1)]+entry+body[first_return.end(1):]
 yield "scope/cross-block-free",candidate.replace(body,bad,1),True,False
 call=re.search(rb"call\(([^)]*,[^)]*)\) \{\"function\":\"[^\"]+\"\}",body)
 p.need(call is not None,"actual declared multiargument call")
 fewer=b",".join(call[1].split(b",")[:-1]);bad=body[:call.start(1)]+fewer+body[call.end(1):]
 yield "scope/actual-call-arity",candidate.replace(body,bad,1),True,False
def local(p,parent,candidate,output):
 p.need(p.recover_parent(candidate)==parent,"positive complete layout1177 inverse")
 p.generic_parse(candidate)
 model=load(HERE/"ownership_model.py","owned_view1177_actual_HIA_decision_model")
 positive=model.check(p,candidate)
 p.need(positive["cases"]==3519 and positive["counts"]=={
  "bind_and_release":144,"alias_provenance":9,"temporary_merge":3222,"gradient_accumulate":72,
  "history_accumulate_source":72},"all original source decision fixtures and exact denominator")
 p.need(positive["source_control_only"] and not positive["whole_Owner_allocator_executed"]
  and not positive["instantaneous_native_state_observed"],"explicit source-model boundaries")
 directory=output.parent/(output.stem+"-mutants");directory.mkdir(parents=True,exist_ok=False)
 rows=[];seen=set();names=set()
 for index,(name,raw,strict,semantic) in enumerate(variants(p,candidate)):
  p.need(name not in names and raw!=candidate and p.sha(raw) not in seen,"distinct complete damaged source")
  names.add(name);seen.add(p.sha(raw));packed=lzma.compress(raw,format=lzma.FORMAT_XZ,preset=0)
  p.need(lzma.decompress(packed)==raw,"whole damaged source preserved")
  path=directory/("%03d.xz"%index);path.write_bytes(packed)
  result=[rejected(lambda raw=raw:p.recover_parent(raw)),rejected(lambda raw=raw:p.verify_parent(parent,raw))]
  p.need(all(result),"both production source paths reject "+name)
  parse=None
  if strict:
   parse=rejected(lambda raw=raw:p.generic_parse(raw));p.need(parse,"original parser/SSA/support ABI rejects "+name)
  modeled=None
  if semantic:
   modeled=rejected(lambda raw=raw:model.check(p,raw));p.need(modeled,"actual ownership decisions reject semantic corruption "+name)
  rows.append(dict(name=name,source_sha256=p.sha(raw),bytes=len(raw),archive=str(path),
   archive_sha256=p.sha(packed),archive_bytes=len(packed),production_refusals=2,
   parser_or_global_SSA_refused=parse,source_decision_model_refused=modeled))
 p.need(len(rows)==LOCAL_VARIANTS and len(seen)==LOCAL_VARIANTS,"all33 complete distinct source corruptions")
 original_read=p.read;good=original_read(HERE/"source-contract.json");value=json.loads(good);contracts=[]
 def bad_contract(label,changed):
  raw=(json.dumps(changed,sort_keys=True,indent=2)+"\n").encode()
  def substitute(path,pin=None):
   if Path(path)==HERE/"source-contract.json":return raw
   return original_read(path,pin)
  p.read=substitute
  try:refused=rejected(p.contract)
  finally:p.read=original_read
  p.need(refused,"actual complete contract predicate: "+label)
  contracts.append(dict(label=label,sha256=p.sha(raw),refused=True))
 bad_contract("wrong-source",dict(value,source_sha256=p.PARENT))
 bad_contract("wrong-count",dict(value,functions=1173))
 bad_contract("unknown-field",dict(value,ignored_extension=True))
 absent=dict(value);del absent["parent_contract_sha256"];bad_contract("missing-parent-contract",absent)
 altered=dict(value);altered["incoming_kinds"]=dict(value["incoming_kinds"],owned_view=2)
 bad_contract("owned-view-erased",altered)
 p.need(original_read(HERE/"source-contract.json")==good,"sealed contract never changed")
 return dict(status="PASS_LOCAL_SOURCE_CONTROLS_ONLY",source_sha256=p.sha(candidate),functions=p.FUNCTIONS,
  corrupted_candidates=len(rows),production_refusals=2*len(rows),rows=rows,
  contract_refusal_controls=contracts,contract_refusals=len(contracts),source_decision_model=positive,
  semantic_model_refusals=sum(row["source_decision_model_refused"] is True for row in rows),
  native_runtime_executed=False,numerical_qualification_transferred=False)
def main():
 a=argparse.ArgumentParser(description=__doc__)
 for n in ("parent-source","fixed858-source","output"):a.add_argument("--"+n,type=Path,required=True)
 a.add_argument("--local-only",action="store_true");args=a.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.version_info[:2]==(3,12)):
  raise ValueError("fixed isolated unoptimized CPython3.12")
 p=load(HERE/"project.py","owned_view1177_complete_source_controls");watched=p.verify_inputs()
 parent=p.read(args.parent_source.resolve(strict=True),p.PARENT);p.read(args.fixed858_source.resolve(strict=True),p.FIXED858)
 candidate=p.apply_extension(parent);proof=p.verify_parent(parent,candidate)
 args.output.parent.mkdir(parents=True,exist_ok=True);current=local(p,parent,candidate,args.output)
 save(args.output.with_suffix(".local.json"),current)
 print(json.dumps(dict(stage="owned-view1177-local-controls",status=current["status"],
  corrupted_candidates=LOCAL_VARIANTS,production_refusals=2*LOCAL_VARIANTS)),flush=True)
 inherited=None;process=None
 if not args.local_only:
  old=p.base();prior_parent=old.recover_parent(parent)
  directory=args.output.parent/(args.output.stem+"-inherited-layout1177");directory.mkdir(parents=True,exist_ok=False)
  source=directory/"parent1173.hepta";source.write_bytes(prior_parent)
  argv=[sys.executable,"-I","-S","-B",str(old.HERE/"source_controls.py"),"--parent-source",str(source),
   "--fixed858-source",str(args.fixed858_source.resolve(strict=True)),"--output",str(directory/"report.json")]
  start=time.monotonic();stdout=directory/"stdout";stderr=directory/"stderr"
  with stdout.open("xb") as out,stderr.open("xb") as err:
   child=subprocess.run(argv,cwd=p.ROOT,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=7200,check=False)
  process=dict(argv=argv,cwd=str(p.ROOT),exit_code=child.returncode,seconds=time.monotonic()-start,
   timeout_seconds=7200,timed_out=False,stdout_EOF=True,stderr_EOF=True,
   stdout_bytes=stdout.stat().st_size,stdout_sha256=p.sha(stdout.read_bytes()),
   stderr_bytes=stderr.stat().st_size,stderr_sha256=p.sha(stderr.read_bytes()))
  save(directory/"process.json",process)
  p.need(child.returncode==0 and source.read_bytes()==prior_parent,"all actual inherited774 controls")
  inherited=json.loads((directory/"report.json").read_bytes())
  p.need(inherited["status"]=="PASS_SOURCE_CONTROLS_ONLY" and inherited["source_sha256"]==p.PARENT
   and inherited["corrupted_candidates"]==774 and inherited["production_refusals"]==1548
   and inherited["inherited111_executions"]==1 and inherited["all_inputs_unchanged"],
   "all774 variants; original111 executes exactly once")
 p.need(all(p.read(path)==raw for path,raw in watched.items()),"all complete source inputs unchanged")
 result=dict(schema="heptatorch.owned-view1177.source-controls.v1",
  status="PASS_LOCAL_SOURCE_CONTROLS_ONLY" if args.local_only else "PASS_SOURCE_CONTROLS_ONLY",
  source_sha256=p.sha(candidate),functions=p.FUNCTIONS,source_proof=proof,
  local_controls=current,inherited_controls=inherited,inherited_process=process,
  inherited111_executions=0 if args.local_only else 1,
  corrupted_candidates=LOCAL_VARIANTS+(0 if args.local_only else 774),
  production_refusals=2*LOCAL_VARIANTS+(0 if args.local_only else 1548),
  all_inputs_unchanged=True,native_runtime_executed=False,numerical_qualification_transferred=False,
  full_pytorch_rewrite_complete=False)
 save(args.output,result);print(json.dumps({k:result[k] for k in ("status","functions","corrupted_candidates",
  "production_refusals","inherited111_executions")},sort_keys=True),flush=True)
if __name__=="__main__":main()
