#!/usr/bin/env python3
"""Reexecute the full FMA parent, then prove a complete I64 argument successor."""
import argparse,ast,hashlib,importlib.util,json,re,stat,sys,textwrap,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=11117679,sha256="b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9")
PARENT_PROOF=dict(bytes=723660,sha256="b5bf27f164385b150312df15da1a3298622ab8c08650f7ef3649e70797dfac2e")
PARENT_COMPOSER=dict(bytes=8824,sha256="bee1e04edca6be3569ccf5422a71b37dc72c0e8310c5ae50101feb44351af1ed")
CAPTURE={}
AUDIT=dict(process_attempts=0,network_attempts=0)
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp"):
  AUDIT["process_attempts"]+=1;raise RuntimeError("source proof has no child execution")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("source proof has no network")
sys.addaudithook(audit)
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);a=p.lstat()
 need(p.is_absolute() and stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"absolute complete regular source input "+str(p))
 raw=p.read_bytes();b=p.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole source input "+str(p))
 identity=pin(raw);need(CAPTURE.setdefault(str(p),identity)==identity,"unchanged reread "+str(p));return raw
def module(path,name):
 path=Path(path);raw=read(path);spec=importlib.util.spec_from_file_location(name,path)
 mod=importlib.util.module_from_spec(spec);sys.modules[name]=mod
 spec.loader.exec_module(mod);need(read(path)==raw,"complete loaded module unchanged "+name);return mod
def save(path,value):
 with Path(path).open("x") as stream:stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def original_kernel_helpers():
 path=HERE/"basis-r150-compose.py";raw=read(path);tree=ast.parse(raw)
 names=("need","pin","callees","closure","operation_names","blocks","dominance")
 selected=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name in names]
 need(tuple(node.name for node in selected)==names,"all seven exact original kernel-proof helper functions")
 scope=dict(hashlib=hashlib,re=re,json=json)
 exec(compile(ast.Module(body=selected,type_ignores=[]),str(path),"exec",dont_inherit=True,optimize=0),scope)
 whole={node.name:pin((ast.get_source_segment(raw.decode(),node)+"\n").encode()) for node in selected}
 text=raw.decode();start=text.index('    kernel_review = json.loads((HERE / "kernel-review.json").read_bytes())\n')
 end=text.index('    gates = {"all_original_SSA_function_checks":',start)
 section=text[start:end]
 need(section.count('kernel_review =')==1 and 'need(putw_callers == ["terror"]' in section and '"complete actual rank-reader closure is read-only"' in section,"entire original kernel admission and dominance proof block")
 return scope,textwrap.dedent(section),dict(complete_basis=pin(raw),whole_helper_definitions=whole,whole_kernel_proof_block=pin(section.encode()),execution="all original seven helper definitions and complete contiguous kernel proof block; no historical driver execution")
def compose(parent_path,parent_proof_path):
 lock_raw=read(HERE/"source-lock.json");lock=json.loads(lock_raw)
 need(lock["schema"]=="heptatorch.training-fma3395-int64-argument.complete-inputs.v1","complete own source lock")
 for name,want in lock["files"].items():
  rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts,"contained own source")
  need(pin(read(HERE/rel))==want,"whole own source "+name)
 original=read(parent_path);proof_raw=read(parent_proof_path)
 need(pin(original)==PARENT and pin(proof_raw)==PARENT_PROOF,"complete actual parent and original full source admission")
 proof=json.loads(proof_raw)
 need(proof["status"]=="PASS_COMPLETE_F32_TANH_VJP_FMA_SOURCE_ONLY" and proof["functions"]==3395 and proof["source"]==PARENT and proof["all_complete_inputs_unchanged"] and proof["all3395_function_SSA_checked"],"entire actual parent source predicates")
 for collection in ("inputs","parents"):
  for p,want in proof[collection].items():need(pin(read(p))==want,"whole actual parent producer and input "+p)
 matches=[p for p in proof["inputs"] if p.endswith("/tools/current_runtime/rankn_f32_tanh_vjp_fma_v1/compose.py")]
 need(len(matches)==1 and pin(read(matches[0]))==PARENT_COMPOSER,"one full actual FMA producer at its captured absolute path")
 F=module(Path(matches[0]),"current_fma3395_int64_entire_parent_composer")
 regenerated,regeneration=F.compose(Path(proof["parent_source_path"]),Path(proof["parent_source_report_path"]))
 need(regenerated==original and regeneration["status"]==proof["status"] and regeneration["source"]==PARENT and regeneration["all_complete_inputs_unchanged"] and regeneration["all3395_function_SSA_checked"],"full actual FMA producer reexecuted on all original physical inputs")
 for p,want in F.CAPTURE.items():need(pin(read(p))==want,"every actual reexecuted parent input")
 G=module(HERE/"graft.py","current_fma3395_int64_complete_graft")
 candidate,graft=G.generate(original);before,after=G.functions(original),G.functions(candidate)
 S=F.module(F.HERE/"basis-source-checker.py","current_fma3395_int64_original_ssa")
 C=F.module(F.HERE/"basis-call-checker.py","current_fma3395_int64_original_abi")
 V=F.module(F.HERE/"basis-ssa-slot-checker.py","current_fma3395_int64_original_slots")
 structure=F.module(F.OLD_ROOT/"tools/current_runtime/f64_training_joint3368_v2/structure.py","current_fma3395_int64_original_structure")
 P=F.module(F.OLD_ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py","current_fma3395_int64_original_parser")
 highest=0;provenance=[]
 for name,body in after.items():
  S.check_function(name,body);slot=V.highest_slot(body);need(slot<=2047,"original native SSA slot ceiling "+name);highest=max(highest,slot)
  provenance.append(dict(function=name,before=pin(before[name]),after=pin(body),changed=before[name]!=body,highest_ssa_slot=slot))
 parsed=P.parse_source(candidate)
 need(parsed["definitions"]==after and not parsed["imports"] and not parsed["exports"],"whole unchanged strict standalone parser")
 abi=C.check_calls({n:b.decode() for n,b in before.items()},{n:b.decode() for n,b in after.items()})
 structural=structure.structural(original,candidate)
 forbidden=(b'"function":"putw"',b'"function":"put4"',b'"function":"terror"',b'"function":"typed_store"',b'"function":"so_put"',b"buffer.store(",b"buffer.store_bytes(",b"buffer.try_new(",b"owner.drop(")
 readonly={}
 for name in F.READONLY:
  old_closure,old_ext=structure.closure(before,[name],set());closure,ext=structure.closure(after,[name],set())
  need(not ext and not old_ext and old_closure==closure,"whole inherited readonly selector closure unchanged "+name)
  need(all(not any(token in after[n] for token in forbidden) for n in closure),"original readonly purity "+name);readonly[name]=closure
 scope,section,helper_proof=original_kernel_helpers()
 scope.update(HERE=HERE,old=before,current=after)
 exec(compile(section,str(HERE/"basis-r150-compose.py")+"::complete-kernel-proof","exec",dont_inherit=True,optimize=0),scope)
 reader_pins={n:pin(after[n]) for n in sorted(scope["reader_closure"])}
 kernel=dict(actual_kernel=pin(scope["kernel"]),kernel_admission_closure=scope["kernel_review"]["rows"],kernel_allocation_dominators=sorted(scope["dom"]["allocate"]),kernel_prelude_closure={n:pin(after[n]) for n in sorted(scope["prelude_closure"])},kernel_prelude_stores=scope["stores"],kernel_prelude_putw_callers=scope["putw_callers"],unchanged_rank_reader_closure=reader_pins)
 boundary=module(HERE/"boundary_domain.py","current_fma3395_int64_complete_boundary")
 partition=module(HERE/"fe_partition.py","current_fma3395_int64_original_partition")
 boundary_proof=boundary.prove(after,before,partition,reader_pins)
 need(boundary_proof["cases"]==14 and boundary_proof["leaves"]==22 and boundary_proof["unfinished_branches"]==0 and boundary_proof["discarded_branches"]==0,"complete original unsigned boundary population")
 target=G.NAME;body=after[target];controls=[]
 mutations=[
  ("rank3-threshold",b'original_rank_four:u64 = const() {"value":4}',b'original_rank_four:u64 = const() {"value":3}'),
  ("rank5-threshold",b'original_rank_four:u64 = const() {"value":4}',b'original_rank_four:u64 = const() {"value":5}'),
  ("inclusive-high-rank",b"compare.gt(original_rank,original_rank_four)",b"compare.ge(original_rank,original_rank_four)"),
  ("wrong-dtype",b'v13:u64 = const() {"value":2}',b'v13:u64 = const() {"value":3}'),
  ("inverted-lookup-failure",b"v11:bool = compare.eq(v9,v10)",b"v11:bool = compare.ne(v9,v10)")]
 for label,old,new in mutations:
  need(body.count(old)==1,"one complete behavior mutation");damaged=body.replace(old,new,1)
  need(damaged.replace(new,old,1)==body,"whole behavior mutation inverse")
  bad=dict(after);bad[target]=damaged
  try:boundary.prove(bad,before,partition,reader_pins)
  except ValueError as error:controls.append(dict(name=label,status="PASS_EXPECTED_BEHAVIOR_REJECTION",error=str(error),mutated=pin(damaged),before=old.decode(),after=new.decode()))
  else:raise ValueError("behavior corruption accepted "+label)
 bad=dict(after);bad[target]=before[target]
 try:boundary.prove(bad,before,partition,reader_pins)
 except ValueError as error:controls.append(dict(name="original-premature-lowrank-descriptor",status="PASS_EXPECTED_BEHAVIOR_REJECTION",error=str(error),mutated=pin(bad[target])))
 else:raise ValueError("original premature descriptor incorrectly accepted")
 need(len(controls)==6,"all six original full boundary behavior controls")
 static_controls=[]
 def reject(label,callback):
  try:callback()
  except (ValueError,KeyError,AssertionError) as error:static_controls.append(dict(name=label,status="PASS_EXPECTED_REJECTION",error=str(error)))
  else:raise ValueError("static corruption accepted "+label)
 wrong=body.replace(b'call(rank_s,rank_node) {"function":"dptr"}',b'call(rank_s) {"function":"dptr"}',1)
 bad=dict(after);bad[target]=wrong
 reject("complete-original-call-ABI",lambda:C.check_calls({n:b.decode() for n,b in before.items()},{n:b.decode() for n,b in bad.items()}))
 wrong=body.replace(b"  original_rank:u64 =",b"  original_rank_pointer:u64 =",1)
 reject("complete-original-SSA-definition",lambda:S.check_function(target,wrong))
 damaged=candidate.replace(after["int64mm_v1_admit"],b"",1)
 reject("remove-entire-original-kernel-admission",lambda:G.validate(original,damaged))
 need(len(static_controls)==3,"all new static corruption controls")
 for p,want in F.CAPTURE.items():need(pin(read(p))==want,"all parent source checker inputs")
 for p,want in tuple(CAPTURE.items()):need(pin(read(p))==want,"all full inputs unchanged after checks")
 need(AUDIT==dict(process_attempts=0,network_attempts=0) and not any(n=="torch" or n.startswith("torch.") for n in sys.modules),"source proof has no native, Torch, child or network")
 return candidate,dict(schema="heptatorch.training-fma3395-int64-argument.source.v1",status="PASS_COMPLETE_TRAINING_FMA3395_INT64_ARGUMENT_SOURCE_ONLY",source=pin(candidate),parent=PARENT,functions=3395,graft=graft,parent_source_admission=pin(proof_raw),parent_source_path=str(parent_path),parent_source_report_path=str(parent_proof_path),parent_report=proof,parent_producer_reexecuted=True,parent_reexecution=regeneration,all_complete_inputs_unchanged=True,all3395_function_SSA_checked=True,actual_source_highest_SSA_slot=highest,original_native_highest_SSA_slot_limit=2047,complete_internal_call_ABI_and_DAG=abi,strict_parser={k:parsed[k] for k in ("functions","blocks","instructions")},structure=structural,readonly_selection_closures=readonly,whole_kernel_helper_proof=helper_proof,complete_kernel_admission=kernel,complete_boundary=boundary_proof,behavior_controls=controls,static_corruption_controls=static_controls,whole_function_provenance=provenance,inputs=dict(CAPTURE),parents={str(parent_path):PARENT},audit=AUDIT,native_built=False,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,runtime_qualified=False,semantic_scope="Low-rank dtype2 op32 delegates to the entire original argument tail. The unchanged kernel validates both full descriptors, ranks, contraction and output rank before allocation. Mixed-invalid operands retain the kernel's dtype/geometry error priority; no equivalence to the old premature error9 is claimed. Wrapper proof alone does not establish the original complete tensor/Owner domain.")
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False)
 parser.add_argument("--parent",type=Path,required=True);parser.add_argument("--parent-proof",type=Path,required=True);parser.add_argument("--output",type=Path,required=True)
 a=parser.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated no-bytecode source execution")
 a.output.mkdir(parents=True,exist_ok=False)
 try:
  source,report=compose(a.parent,a.parent_proof)
  with (a.output/"aggregate.hepta").open("xb") as stream:stream.write(source)
  save(a.output/"source-admission.json",report)
  print(json.dumps({k:report[k] for k in ("status","source","functions","actual_source_highest_SSA_slot")}),flush=True)
  return 0
 except BaseException:
  save(a.output/"source-failure.json",dict(status="FAIL_SOURCE_RETAINED",error=traceback.format_exc(),inputs=CAPTURE,audit=AUDIT));raise
if __name__=="__main__":raise SystemExit(main())
