#!/usr/bin/env python3
"""Reject PReLU complete-source corruption and retain every original735 source gate."""
import argparse,copy,importlib.util,json,lzma,re,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
LOCAL_VARIANTS=39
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
 for name in sorted(p.CHANGED|p.ADDED):
  body=rows[name]
  yield name+"/removed",candidate.replace(body,b"",1),False
  yield name+"/duplicate",candidate+body,True
  match=re.search(rb'const\(\) \{"value":([0-9]+)\}',body)
  p.need(match is not None,"actual complete native constant")
  old=match[0];new=old.replace(match[1],str(int(match[1])+1).encode(),1)
  yield name+"/constant",candidate.replace(body,body.replace(old,new,1),1),False
  match=re.search(rb'"function":"([^"]+)"',body);p.need(match is not None,"actual native call")
  damaged=body[:match.start(1)]+b"prelu_layout_missing_external"+body[match.end(1):]
  yield name+"/unknown-call",candidate.replace(body,damaged,1),True
 semantic=[
 ("weight-parent","native_prelu_backward_order",b'weight_offset:u64 = const() {"value":56}',b'weight_offset:u64 = const() {"value":48}'),
 ("three-operands","native_prelu_tensor_iterator_compare_axes",b'v14:u64 = const() {"value":3}',b'v14:u64 = const() {"value":2}'),
 ("input-priority","native_prelu_tensor_iterator_compare_axes",b'input_operand:bool = compare.eq(v22,zero_operand)',b'input_operand:bool = compare.ne(v22,zero_operand)'),
 ("weight-priority","native_prelu_tensor_iterator_compare_axes",b'weight_operand_index:u64 = const() {"value":1}',b'weight_operand_index:u64 = const() {"value":2}'),
 ("weight-stride-field","native_prelu_tensor_iterator_weight_stride",b'stride_offset:u64 = const() {"value":128}',b'stride_offset:u64 = const() {"value":136}'),
 ("real-broadcast","native_prelu_tensor_iterator_weight_stride",b'broadcast:bool = bool.and(singleton,expanded)',b'broadcast:bool = bool.or(singleton,expanded)'),
 ("singleton-stride","native_prelu_tensor_iterator_weight_stride",b'expanded:bool = compare.ne(size,one)',b'expanded:bool = compare.eq(size,one)'),
 ("empty-reshape","native_prelu_tensor_iterator_weight_stride",b'empty_reshape:bool = bool.and(reshaped,empty)',b'empty_reshape:bool = bool.or(reshaped,empty)'),
 ("outer-reshape","native_prelu_tensor_iterator_weight_stride",b'outer_axis:bool = compare.eq(va,zero_vector)',b'outer_axis:bool = compare.ne(va,zero_vector)'),
 ("channel-rank","native_prelu_tensor_iterator_weight_stride",b'has_channel:bool = compare.gt(rank,one)',b'has_channel:bool = compare.ge(rank,one)'),
 ("empty-base-stride","native_prelu_tensor_iterator_weight_stride",b'base_stride:u64 = select(empty_reshape,one_vector,original_stride)',b'base_stride:u64 = select(empty_reshape,original_stride,one_vector)'),
 ("same-shape-fast","native_prelu_tensor_iterator_fast_contiguous",b'same_shape:bool = compare.eq(size,weight_size)',b'same_shape:bool = compare.ne(size,weight_size)'),
 ("all-three-contiguous","native_prelu_tensor_iterator_fast_contiguous",b'all_ok:bool = bool.and(pair_ok,weight_ok)',b'all_ok:bool = bool.or(pair_ok,weight_ok)'),
 ("input-contiguous","native_prelu_tensor_iterator_fast_contiguous",b'input_ok:bool = compare.eq(input_stride,te)',b'input_ok:bool = compare.ne(input_stride,te)'),
 ("fast-setup-selected","native_prelu_tensor_iterator_axis_order",b'use_contiguous:bool = compare.ne(contiguous,zero_contiguous)',b'use_contiguous:bool = compare.eq(contiguous,zero_contiguous)'),
 ("correct-three-operand-call","native_prelu_tensor_iterator_axis_order",b'"function":"native_prelu_tensor_iterator_compare_axes"',b'"function":"native_gradient_mul_compare_axes"'),
 ]
 for label,name,before,after in semantic:
  p.need(rows[name].count(before)==1,"one complete tested semantic site")
  yield "semantics/"+label,candidate.replace(rows[name],rows[name].replace(before,after,1),1),False
 name="native_prelu_tensor_iterator_fast_contiguous";body=rows[name]
 yield "scope/global-definition",candidate.replace(body,body.replace(b"zero_l",b"rank"),1),True
 name="native_prelu_tensor_iterator_axis_order";body=rows[name]
 p.need(body.count(b"ret(v57)")==1,"complete original final block")
 yield "scope/cross-block-free",candidate.replace(body,body.replace(b"ret(v57)",b"ret(v4)",1),1),True
 name="native_prelu_tensor_iterator_weight_stride";body=rows[name]
 p.need(body.count(b'call(s,p) {"function":"getw"}')==1,"one original call signature")
 yield "scope/actual-call-arity",candidate.replace(body,body.replace(b'call(s,p) {"function":"getw"}',b'call(s) {"function":"getw"}',1),1),True
def local(p,parent,candidate,output):
 p.need(p.recover_parent(candidate)==parent,"positive complete1173 inverse")
 p.generic_parse(candidate)
 directory=output.parent/(output.stem+"-mutants");directory.mkdir(parents=True,exist_ok=False)
 rows=[];seen=set();names=set()
 for index,(name,raw,strict) in enumerate(variants(p,candidate)):
  p.need(name not in names and raw!=candidate and p.sha(raw) not in seen,"distinct full-source variant")
  names.add(name);seen.add(p.sha(raw))
  packed=lzma.compress(raw,format=lzma.FORMAT_XZ,preset=0)
  p.need(lzma.decompress(packed)==raw,"whole damaged source preserved")
  path=directory/("%03d.xz"%index);path.write_bytes(packed)
  result=[rejected(lambda raw=raw:p.recover_parent(raw)),rejected(lambda raw=raw:p.verify_parent(parent,raw))]
  p.need(all(result),"both production source paths reject "+name)
  parse=None
  if strict:
   parse=rejected(lambda raw=raw:p.generic_parse(raw));p.need(parse,"unchanged parser/SSA/support ABI rejects "+name)
  rows.append(dict(name=name,source_sha256=p.sha(raw),bytes=len(raw),archive=str(path),
   archive_sha256=p.sha(packed),archive_bytes=len(packed),production_refusals=2,parser_or_global_SSA_refused=parse))
 p.need(len(rows)==LOCAL_VARIANTS and len(seen)==LOCAL_VARIANTS,"all39 complete distinct source corruptions")
 # Invoke the actual contract predicate with only its input read redirected.
 original_read=p.read;good=original_read(HERE/"source-contract.json");value=json.loads(good);contracts=[]
 def bad_contract(label,changed):
  raw=(json.dumps(changed,sort_keys=True,indent=2)+"\n").encode()
  def substitute(path,pin=None):
   if Path(path)==HERE/"source-contract.json":return raw
   return original_read(path,pin)
  p.read=substitute
  try:refused=rejected(p.contract)
  finally:p.read=original_read
  p.need(refused,"actual production whole-contract predicate: "+label)
  contracts.append(dict(label=label,sha256=p.sha(raw),refused=True))
 bad_contract("wrong-source",dict(value,source_sha256=p.PARENT))
 bad_contract("wrong-count",dict(value,functions=1173))
 bad_contract("unknown-field",dict(value,ignored_extension=True))
 absent=dict(value);del absent["parent_contract_sha256"];bad_contract("missing-parent-contract",absent)
 p.need(original_read(HERE/"source-contract.json")==good,"sealed contract never changed")
 return dict(status="PASS_LOCAL_SOURCE_CONTROLS_ONLY",source_sha256=p.sha(candidate),functions=p.FUNCTIONS,
  corrupted_candidates=len(rows),production_refusals=2*len(rows),rows=rows,
  contract_refusal_controls=contracts,contract_refusals=len(contracts),
  helper_inverse=p.verify_helper_derivation(parent),native_runtime_executed=False,numerical_qualification_transferred=False)
def main():
 a=argparse.ArgumentParser(description=__doc__)
 for n in ("parent-source","fixed858-source","output"):a.add_argument("--"+n,type=Path,required=True)
 a.add_argument("--local-only",action="store_true");args=a.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.version_info[:2]==(3,12)):
  raise ValueError("fixed isolated unoptimized CPython3.12")
 p=load(HERE/"project.py","prelu1177_complete_source_controls");watched=p.verify_inputs()
 parent=p.read(args.parent_source.resolve(strict=True),p.PARENT);p.read(args.fixed858_source.resolve(strict=True),p.FIXED858)
 candidate=p.apply_extension(parent);proof=p.verify_parent(parent,candidate)
 args.output.parent.mkdir(parents=True,exist_ok=True);current=local(p,parent,candidate,args.output)
 save(args.output.with_suffix(".local.json"),current)
 print(json.dumps(dict(stage="prelu1177-local-controls",status=current["status"],
  corrupted_candidates=LOCAL_VARIANTS,production_refusals=2*LOCAL_VARIANTS)),flush=True)
 inherited=None;process=None
 if not args.local_only:
  old=p.base();prior_parent=old.recover_parent(parent)
  directory=args.output.parent/(args.output.stem+"-inherited1173");directory.mkdir(parents=True,exist_ok=False)
  source=directory/"parent1154.hepta";source.write_bytes(prior_parent)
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
  p.need(child.returncode==0 and source.read_bytes()==prior_parent,"actual complete original735 controls")
  inherited=json.loads((directory/"report.json").read_bytes())
  p.need(inherited["status"]=="PASS_SOURCE_CONTROLS_ONLY" and inherited["source_sha256"]==p.PARENT
   and inherited["corrupted_candidates"]==735 and inherited["production_refusals"]==1470
   and inherited["inherited111_executions"]==1 and inherited["all_inputs_unchanged"],
   "all735 source variants; original111 executes exactly once")
 p.need(all(p.read(path)==raw for path,raw in watched.items()),"all whole source inputs unchanged")
 result=dict(schema="heptatorch.prelu1177.source-controls.v1",
  status="PASS_LOCAL_SOURCE_CONTROLS_ONLY" if args.local_only else "PASS_SOURCE_CONTROLS_ONLY",
  source_sha256=p.sha(candidate),functions=p.FUNCTIONS,source_proof=proof,
  local_controls=current,inherited_controls=inherited,inherited_process=process,
  inherited111_executions=0 if args.local_only else 1,
  corrupted_candidates=LOCAL_VARIANTS+(0 if args.local_only else 735),
  production_refusals=2*LOCAL_VARIANTS+(0 if args.local_only else 1470),
  all_inputs_unchanged=True,native_runtime_executed=False,numerical_qualification_transferred=False,
  full_pytorch_rewrite_complete=False)
 save(args.output,result);print(json.dumps({k:result[k] for k in ("status","functions","corrupted_candidates",
  "production_refusals","inherited111_executions")},sort_keys=True),flush=True)
if __name__=="__main__":main()
