#!/usr/bin/env python3
"""Join original training55 with the complete admitted3353 runtime; source checks only."""
import sys
AUDIT={"process_attempts":0,"network_attempts":0}
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
  AUDIT["process_attempts"]+=1;raise RuntimeError("source-only composition prohibits child processes")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("source-only composition prohibits networking")
sys.addaudithook(audit)
import argparse,base64,gzip,hashlib,importlib.util,json,re,stat,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION=re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
CAPTURE={}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitpin(b):return dict(**pin(b),blob=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest())
def read(p,want=None):
 p=Path(p);a=p.lstat();need(p.is_absolute() and stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete input "+str(p))
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input "+str(p))
 actual=pin(b)
 if want is not None:need(actual==want,"frozen whole input "+str(p))
 need(CAPTURE.setdefault(str(p),actual)==actual,"unchanged complete input "+str(p));return b
def write(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 need(p.read_bytes()==b,"all written bytes read back")
 return dict(path=str(p),**gitpin(b))
def save(p,v):return write(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def functions(raw,count):
 rows=list(FUNCTION.finditer(raw));m={x[1].decode():x[0] for x in rows}
 need(len(rows)==len(m)==len(re.findall(rb"^fn ",raw,re.M))==count,"complete unique function population")
 need(HEADER+b"".join(m.values())==raw,"every original header, body, separator and order");return m
def module(path,name):
 raw=read(path);sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sys.modules[name]=m;sp.loader.exec_module(m);need(read(path)==raw,"complete checker unchanged");return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated source checks")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--config",type=Path,required=True);a=p.parse_args()
 config_raw=read(a.config);C=json.loads(config_raw);OUT=Path(C["output_root"]);OUT.mkdir(parents=True,exist_ok=False)
 result=dict(schema="heptatorch.combined-training-owner3397.source.r148.v1",status="FAIL_COMPLETE_SOURCE_RETAINED",native_built=False,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,default_runtime_promoted=False,full_pytorch_rewrite_complete=False)
 try:
  lock_raw=read(HERE/"inputs-lock.json");lock=json.loads(lock_raw)
  for rel,want in lock["files"].items():
   path=Path(rel);need(not path.is_absolute() and ".." not in path.parts,"contained exact source input");read(ROOT/path,want)
  actual={p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file()}
  need(actual==set(lock["files"])|{(HERE/"inputs-lock.json").relative_to(ROOT).as_posix()},"whole staged source package census")
  raw={};maps={}
  for label,spec in C["parents"].items():raw[label]=read(spec["path"],spec["pin"]);maps[label]=functions(raw[label],spec["functions"])
  base=maps["baseline3335"];qualified=maps["qualified3353"];training=maps["training3395"];training_fma=maps["training_fma3395"]
  proof_raw={label:read(spec["path"],spec["pin"]) for label,spec in C["source_proofs"].items()};proofs={n:json.loads(b) for n,b in proof_raw.items()}
  tp,fp,qp=(proofs[n] for n in ("training","training_fma","qualified"))
  need(tp["status"]=="PASS_COMPLETE_TRAINING_JOINT3395_SOURCE_ONLY" and tp["source"]==pin(raw["training3395"]) and tp["functions"]==3395 and tp["all3395_function_SSA_checked"] and tp["all_complete_inputs_unchanged"],"whole original training admission")
  for key in ("joint_parent_complete_inverse","training_parent_complete_ordered_projection","complete_3392_parent_inverse","complete_3348_math_parent_inverse","complete_training_source_reproduced"):need(tp["graft"][key],"original training inverse "+key)
  need(tp["graft"]["conflicts"]==[] and tp["graft"]["added_name_collisions"]==[],"original disjoint training provenance")
  need(fp["status"]=="PASS_COMPLETE_F32_TANH_VJP_FMA_SOURCE_ONLY" and fp["source"]==pin(raw["training_fma3395"]) and fp["parent_report"]==tp and fp["parent_source_admission"]==pin(proof_raw["training"]) and fp["all_complete_inputs_unchanged"],"whole original FMA training admission")
  need(len(fp["corruption_controls"])==8 and all(x["status"]=="PASS_EXPECTED_REJECTION" for x in fp["corruption_controls"]),"all original FMA controls retained")
  need(qp["status"]=="PASS_COMPLETE_SOURCE_INVERSE" and qp["source"]==pin(raw["qualified3353"]) and qp["functions"]==3353 and qp["all3353_function_SSA_checked"] and qp["whole_call_arities_and_DAG_checked"] and qp["complete_parent_inverse"] and qp["all3351_other_function_bodies_unchanged"] and qp["all_inputs_unchanged"],"whole original3353 admission")
  for proof in (tp,fp):
   for collection in ("inputs","parents"):
    for path,want in proof.get(collection,{}).items():read(path,{key:want[key] for key in ("bytes","sha256")})
  order=json.loads(read(HERE/"training-order.json"));delta_raw=read(HERE/"training-delta.hepta")
  need(pin(delta_raw)==order["source"]==C["training_delta_pin"],"whole original training delta")
  delta=functions(HEADER+delta_raw,55);changed=order["changed"];added=order["added"]
  need(len(changed)==11 and len(added)==44 and list(delta)==changed+added and b"".join(delta.values())==delta_raw,"original55 full bodies and exact order")
  need(all(training[n]==training_fma[n]==delta[n] for n in delta),"all55 training function bytes")
  need([n for n in training if n not in qualified]==added and [n for n in qualified if n not in training]==C["owner_helper_order"],"exclusive44 training and two Owner helpers")
  need(all(qualified[n]==base[n] for n in changed),"all11 original training targets unchanged on qualified side")
  need(sorted(n for n in set(training)&set(qualified) if training[n]!=qualified[n])==C["expected_common_differences"],"whole inspected17-body intersection")
  current=dict(qualified);source=raw["qualified3353"];replacements={}
  for name in changed:
   need(source.count(qualified[name])==1,"one whole training target")
   replacements[name]=dict(original=qualified[name].decode(),replacement=delta[name].decode(),original_identity=pin(qualified[name]),replacement_identity=pin(delta[name]))
   source=source.replace(qualified[name],delta[name],1);current[name]=delta[name]
  suffix=b"".join(delta[n] for n in added)
  for name in added:need(name not in current,"fresh complete training declaration");current[name]=delta[name]
  source+=suffix
  need(len(source)==C["expected_source_bytes"] and functions(source,3397)==current,"entire exact3397 source population")
  inverse=source[:-len(suffix)]
  for name in reversed(changed):need(inverse.count(delta[name])==1,"one whole training inverse");inverse=inverse.replace(delta[name],qualified[name],1)
  need(inverse==raw["qualified3353"],"every qualified3353 byte recovered")
  keep=C["runtime_preserved"];need(set(n for n in training if current[n]!=training[n])==set(keep),"exact six runtime-side bodies retained")
  projections={}
  for label in ("baseline3335","training3395","training_fma3395"):
   parent=maps[label];names=[n for n in parent if current[n]!=parent[n]]
   need(set(names)==set(C["projection_changes"][label]),"whole frozen projection delta "+label)
   projected=HEADER+b"".join(parent[n] if n in names else current[n] for n in parent)
   need(projected==raw[label],"all parent bytes and original order recovered "+label)
   projections[label]=dict(parent=pin(raw[label]),parent_order=list(parent),removed_functions=[n for n in current if n not in parent],replacements={n:dict(original=parent[n].decode(),replacement=current[n].decode(),original_identity=pin(parent[n]),replacement_identity=pin(current[n])) for n in names},whole_parent_inverse=True)
  need(all(current[n]==qualified[n] for n in qualified if n not in changed),"all3342 unrelated qualified functions unchanged")
  need(all(current[n]==training[n] for n in training if n not in keep),"all3389 unrelated training functions unchanged")
  double_changes=json.loads(read(HERE/"double-whole-changes.json"))
  need(set(double_changes)=={"ranknf64double_inner","ranknf64double_inner_node"},"exact two double admission changes")
  before_double=raw["qualified3353"]
  for name,row in double_changes.items():
   old,new=row["original"].encode(),row["replacement"].encode()
   need(pin(old)==row["original_identity"] and pin(new)==row["replacement_identity"] and base[name]==training[name]==old and qualified[name]==current[name]==new,"complete original/replacement double body")
   edit=row["edit"];need(edit["count"]==1 and old.count(edit["before"].encode())==1 and old.replace(edit["before"].encode(),edit["after"].encode(),1)==new and new.replace(edit["after"].encode(),edit["before"].encode(),1)==old,"exact original dtype-only forward/inverse")
   need(before_double.count(new)==1,"whole double inverse cardinality");before_double=before_double.replace(new,old,1)
  need(pin(before_double)==qp["parent"],"every pre-double3353 byte independently recovered")
  typed_math=json.loads(read(HERE/"unchanged-double-math.json"));scalar_math=json.loads(read(HERE/"unchanged-f32-math.json"))
  need(len(typed_math)==21 and pin(read(HERE/"unchanged-double-math.json"))==qp["selected21_typed_math_allocator_layout_bodies_unchanged"],"all21 frozen typed math bodies")
  for name,body in {**typed_math,**scalar_math}.items():need(all(mapping[name]==body.encode() for mapping in (qualified,training,training_fma,current)),"complete unchanged typed/scalar body "+name)
  vjp_name="ranknf32nonleafmath_vjp_word";change=json.loads(read(HERE/"qualified-fma-whole-change.json"))
  need(training[vjp_name]==change["whole_before"].encode() and qualified[vjp_name]==current[vjp_name]==change["whole_after"].encode(),"exact qualified original FMA variant")
  inline=b'  tanh_sign:u64 = const() {"value":2147483648}\n  tanh_negative:u64 = bit.xor(tanh_saved_output,tanh_sign)\n'
  called=b'  tanh_negative:u64 = call(tanh_saved_output) {"function":"negf"}\n'
  need(training_fma[vjp_name].count(inline)==1 and training_fma[vjp_name].replace(inline,called,1)==qualified[vjp_name],"all FMA variant bytes differ only by inline versus negf expression")
  need(scalar_math["negf"]=='fn negf(v0:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:u64)\n  v1:u64 = const() {"value":2147483648}\n  v2:u64 = bit.xor(v0,v1)\n  v3:u64 = const() {"value":4294967295}\n  v4:u64 = bit.and(v2,v3)\n  ret(v4)\nend\n',"whole exact scalar negation")
  need(scalar_math["fmaf"].startswith('fn fmaf(v0:u64,v1:u64,v2:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:u64,v1:u64,v2:u64)\n  v3:u64 = const() {"value":4294967295}\n  v4:u64 = bit.and(v0,v3)\n  v5:u64 = bit.and(v1,v3)\n  v6:u64 = bit.and(v2,v3)\n'),"original FMA masks every input before use")
  fma_equivalence=dict(kept_variant=pin(qualified[vjp_name]),other_variant=pin(training_fma[vjp_name]),whole_variant_substitution_checked=True,reason="negf(y)=(y XOR 0x80000000) AND 0xffffffff; fmaf masks every input to0xffffffff, so mask idempotence gives identical effective operands for all u64 words. All other VJP bytes are equal.",all_scalar_dependency_bodies_unchanged=True)
  G=module(ROOT/"tools/current_runtime/rankn_f32_tanh_vjp_fma_v1/graft.py","combined3397_original_fma_inverse")
  original_fma=G.validate(raw["training3395"],raw["training_fma3395"])
  need(original_fma["whole_parent_inverse"] and original_fma["whole_original_vjp_inverse"],"original unchanged3395 FMA inverse gate executed")
  owner_raw=read(HERE/"owner.hepta",C["owner_pin"])
  owner_helpers=functions(HEADER+read(HERE/"owner-selectors.hepta"),2)
  need(list(owner_helpers)==C["owner_helper_order"] and all(current[n]==b==qualified[n] for n,b in owner_helpers.items()),"both complete original Owner helpers unchanged")
  owner_closure=json.loads(read(HERE/"owner-readonly-closure.json"))
  for name,row in owner_closure["functions"].items():need(current[name]==row["body"].encode() and pin(current[name])=={k:row[k] for k in ("bytes","sha256")},"entire actual merged Owner reader callee "+name)
  ancestor_inverses={}
  for label,spec in C["ancestors"].items():
   paths=[p for p,want in CAPTURE.items() if want==spec["pin"]]
   need(paths,"complete existing ancestor present "+label)
   ancestor=read(paths[0],spec["pin"]);before=functions(ancestor,spec["functions"])
   need(set(before)<=set(current),"all original ancestor functions survive "+label)
   names=[n for n in before if before[n]!=current[n]]
   recovered=HEADER+b"".join(before[n] if n in names else current[n] for n in before)
   need(recovered==ancestor,"every complete ancestor byte and original order recovered "+label)
   ancestor_inverses[label]=dict(parent=pin(ancestor),paths=paths,parent_order=list(before),removed_functions=[n for n in current if n not in before],replacements={n:dict(original=before[n].decode(),replacement_identity=pin(current[n]),original_identity=pin(before[n])) for n in names},whole_parent_inverse=True)
  S=module(HERE/"basis-source-checker.py","combined3397_original_ssa")
  A=module(HERE/"basis-call-checker.py","combined3397_original_call_abi")
  V=module(HERE/"basis-ssa-slot-checker.py","combined3397_original_slot_bound")
  P=module(HERE/"basis-dense-parser.py","combined3397_original_dense_parser")
  structure=module(ROOT/"tools/current_runtime/f64_training_joint3368_v2/structure.py","combined3397_original_structural_gates")
  highest=0
  for name,body in current.items():
   S.check_function(name,body);top=V.highest_slot(body);need(top<=2047,"original native SSA ceiling "+name);highest=max(highest,top)
  parsed=P.parse_source(source)
  need(parsed["definitions"]==current and not parsed["imports"] and not parsed["exports"],"whole strict standalone native parse")
  call_gates={};structural_gates={}
  for label in ("qualified3353","training3395","training_fma3395"):
   call_gates[label]=A.check_calls({n:b.decode() for n,b in maps[label].items()},{n:b.decode() for n,b in current.items()})
   structural_gates[label]=structure.structural(raw[label],source)
  forbidden=(b'"function":"putw"',b'"function":"put4"',b'"function":"terror"',b'"function":"typed_store"',b'"function":"so_put"',b"buffer.store(",b"buffer.store_bytes(",b"buffer.try_new(",b"owner.drop(")
  readonly={}
  for name in C["readonly_roots"]:
   closure,external=structure.closure(current,[name],set())
   need(not external and all(not any(token in current[n] for token in forbidden) for n in closure),"entire unchanged readonly purity gate "+name)
   readonly[name]=closure
  scalar_closure,scalar_external=structure.closure(current,["fmaf","negf"],set())
  need(not scalar_external,"complete closed existing scalar math")
  for name in scalar_closure:
   body=current[name];need(body==qualified[name]==training[name]==training_fma[name],"unchanged whole scalar callee "+name)
   signature=re.match(rb"^fn \w+\(([^)]*)\)",body)[1]
   need(all(x.split(b":")[1]==b"u64" for x in signature.split(b",") if x),"scalar-only math arguments")
   instructions=b"\n".join(line for line in body.splitlines() if line.startswith(b"  "))
   need(not any(t in instructions for t in (b"buffer.",b"owner.",b"region.",b"memory.",b"trace.",b'"function":"terror"')),"no Owner or memory operation in scalar math")
  inspection_raw=read(C["inspection"]["path"],C["inspection"]["pin"]);inspection=json.loads(inspection_raw)
  need(len(inspection["function_population"])==3397,"entire original intersection evidence")
  for row in inspection["function_population"]:
   for label,mapping in maps.items():
    if row["name"] in mapping:need(row[label]==pin(mapping[row["name"]]),"every original parent-function provenance entry")
  inverse_proof=dict(schema="heptatorch.combined3397.complete-ancestor-inverses.r148.v1",source=pin(source),functions=3397,
   qualified3353=dict(parent=pin(raw["qualified3353"]),source=pin(source),replacements=replacements,append_order=added,appended=pin(suffix),whole_parent_inverse=True),
   immediate_parent_projections=projections,complete_ancestor_projections=ancestor_inverses,
   pre_double3353=dict(parent=pin(before_double),source=pin(raw["qualified3353"]),whole_changes=double_changes,whole_parent_inverse=True),
   original_training_source_admission=pin(proof_raw["training"]),original_fma_source_admission=pin(proof_raw["training_fma"]),original_qualified_source_admission=pin(proof_raw["qualified"]),
   original_fma_inverse_gate=original_fma,fma_effective_operand_equivalence=fma_equivalence,
   original_training_all55_bodies=pin(delta_raw),exact_qualified_six_runtime_bodies={n:pin(current[n]) for n in keep},
   all_original_training_inverse_predicates_preserved=True,all_original_parent_reports_unchanged=True,semantic_checks_removed=0)
  inverse_row=save(OUT/"whole-parent-inverses.json",inverse_proof)
  provenance=[]
  for name,body in current.items():
   kind="original-training-replacement" if name in changed else "original-training-addition" if name in added else "unchanged-qualified3353"
   provenance.append(dict(function=name,identity=pin(body),origin=kind))
  provenance_row=save(OUT/"function-provenance.json",dict(source=pin(source),functions=provenance))
  gates=dict(original_SSA_functions_checked=3397,highest_SSA_slot=highest,original_limit=2047,
   original_complete_call_ABI_and_DAG=call_gates,original_structural_gates=structural_gates,
   readonly_selection_closures=readonly,complete_existing_scalar_closure=scalar_closure,
   strict_parser={k:parsed[k] for k in ("functions","blocks","instructions")},current_merged_owner_reader_closure_exact=True)
  gates_row=save(OUT/"source-gates.json",gates)
  source_row=write(OUT/"aggregate.hepta",source)
  for path,want in tuple(CAPTURE.items()):read(path,want)
  need(AUDIT=={"process_attempts":0,"network_attempts":0},"zero child process or network attempts")
  result.update(status="PASS_COMPLETE_COMBINED_TRAINING_OWNER3397_SOURCE_ONLY",source=pin(source),functions=3397,
   changed_qualified_functions=changed,added_training_functions=added,qualified_runtime_functions_preserved=3342,training_functions_preserved=3389,
   kept_runtime_bodies={n:pin(current[n]) for n in keep},owner=pin(owner_raw),owner_helpers={n:pin(current[n]) for n in C["owner_helper_order"]},
   complete_immediate_and_ancestor_inverses=True,whole_qualified3353_inverse=True,whole_training3395_inverse=True,whole_training_fma3395_inverse=True,
   all3397_function_SSA_checked=True,actual_source_highest_SSA_slot=highest,original_native_highest_SSA_slot_limit=2047,
   original_complete_call_ABI_DAG_routes_readonly_gates_executed=True,original_semantic_checks_removed=0,
   full_four_parent_intersection=pin(inspection_raw),whole_parent_inverses=pin(Path(inverse_row["path"]).read_bytes()),source_gates=pin(Path(gates_row["path"]).read_bytes()),function_provenance=pin(Path(provenance_row["path"]).read_bytes()),
   inputs=CAPTURE,inputs_lock=pin(lock_raw),all_complete_inputs_unchanged=True,audit=AUDIT)
 except BaseException:result["error"]=traceback.format_exc()
 admission_row=save(OUT/"source-admission.json",result)
 if result["status"]=="PASS_COMPLETE_COMBINED_TRAINING_OWNER3397_SOURCE_ONLY":
  packet=dict(schema="heptatorch.combined3397.complete-source-output-packet.r148.v1",files=[],source=result["source"],functions=3397)
  for filename in ("aggregate.hepta","source-admission.json","whole-parent-inverses.json","source-gates.json","function-provenance.json"):
   data=(OUT/filename).read_bytes();compressed=gzip.compress(data,compresslevel=9,mtime=0)
   need(gzip.decompress(compressed)==data,"whole source artifact compression inverse")
   gzip_row=write(OUT/"transport"/(filename+".gz"),compressed);parts=[]
   for index,start in enumerate(range(0,len(compressed),45000)):
    chunk=compressed[start:start+45000];row=write(OUT/"transport"/(filename+".part-%04d.b64"%index),base64.b64encode(chunk)+b"\n");row["raw"]=gitpin(chunk);parts.append(row)
   packet["files"].append(dict(path=filename,original=gitpin(data),gzip=gzip_row,parts=parts))
  packet_row=save(OUT/"source-output-packet.json",packet)
  print(json.dumps(dict(status=result["status"],source=result["source"],functions=3397,admission=admission_row,packet=packet_row),sort_keys=True),flush=True)
 else:print(json.dumps(dict(status=result["status"],admission=admission_row,error=result.get("error")),sort_keys=True),flush=True)
 return int(result["status"]!="PASS_COMPLETE_COMBINED_TRAINING_OWNER3397_SOURCE_ONLY")
if __name__=="__main__":raise SystemExit(main())
