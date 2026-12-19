"""Complete source and cold-build admission for unchanged legacy optimizer matrices."""
import hashlib,importlib.util,json,os,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module);return module
def closed(read):
 need(not any(p.is_symlink()for p in HERE.rglob("*")),"no package symlinks")
 lock=json.loads(read(HERE/"source-lock.json"));expected={r["path"]for r in lock["files"]}
 actual={p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}
 need(actual-{"publication-manifest.json"}==expected|{"source-lock.json"},"whole frozen consumer population")
 for r in lock["files"]:
  p=HERE/r["path"];need(not Path(r["path"]).is_absolute()and".."not in Path(r["path"]).parts,"relative source path")
  read(p,{k:r[k]for k in("bytes","sha256")});need(stat.S_IMODE(p.stat().st_mode)==0o644,"complete source0644")
 return lock
def admit(root,build_basis,parent,read):
 need(__debug__,"checked source admission");root=Path(root);build_basis=Path(build_basis);parent=Path(parent);modes={}
 def guarded(path,want=None):
  path=Path(path);st=path.lstat()
  need(stat.S_ISREG(st.st_mode)and not path.is_symlink()and st.st_nlink==1,"ordinary complete physical input "+str(path))
  mode=stat.S_IMODE(st.st_mode);key=str(path.resolve())
  if key in modes:need(modes[key]==mode,"same mode throughout")
  modes[key]=mode;raw=read(path,want);later=path.lstat()
  need(all(getattr(st,k)==getattr(later,k)for k in("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")),"stable physical input")
  return raw
 closed(guarded);config=json.loads(guarded(HERE/"candidate.json"))
 need(config["schema"]=="heptatorch.scalar67.legacy-regression-admission.v1","exact candidate schema")
 index_raw=guarded(root/"complete-native-archive-v1/archive-index.json",config["cold_index"]);index=json.loads(index_raw)
 need(index["schema"]=="heptatorch.complete-original-archive-index.v1"and index["file_count"]==len(index["files"])==config["cold_file_count"]==1225,"complete original cold index")
 need(index["materialized_bytes"]==sum(r["bytes"]for r in index["files"])==config["cold_materialized_bytes"],"whole cold byte census")
 mappings=[(Path(config["original_root"]),root),(Path(config["original_build_basis"]),build_basis),(Path(config["original_parent_root"]),parent.parent.parent)]
 def physical(original):
  original=Path(original);matches=[]
  for before,after in mappings:
   if original.is_relative_to(before):matches.append(after/original.relative_to(before))
  need(len(matches)==1 and".."not in original.parts,"explicit complete cold path binding "+str(original))
  return matches[0]
 cold_paths=set()
 for row in index["files"]:
  key=row["original_path"];need(key not in cold_paths,"unique whole cold input");cold_paths.add(key)
  p=physical(key);guarded(p,{k:row[k]for k in("bytes","sha256")});need(modes[str(p.resolve())]==row["mode"],"original cold input mode")
 parent_raw=guarded(parent,config["parent"]);source=guarded(root/"source-v3/aggregate.hepta",config["source"])
 M=load(root/"compose-v3.py","scalar67_frozen_complete_composer");candidate,old,new,inverse=M.build(parent_raw.decode())
 need(candidate.encode()==source,"whole 3825 source rederived from full3811 parent")
 proof_raw=guarded(root/"source-v3/source-proof.json");proof=json.loads(proof_raw)
 need(proof["source"]==config["source"]and proof["parent"]==config["parent"]and proof["functions"]==3825 and proof["parent_functions"]==3811 and proof["new_functions"]==14,"whole original source proof")
 need(proof["changed_original_functions"]==["entry","frame_valid"]and proof["entire_parent_reverse_equal"]and proof["old_064_065_066_protocol_contracts_preserved"],"original two dispatchers and old contracts")
 need(proof["whole_inverse"]==inverse==json.loads(guarded(root/"source-v3/function-inverses.json")),"whole source inverse record")
 need(proof["complete_parent_function_index"]==[dict(name=n,**pin(b.encode()))for n,b in old.items()],"every complete parent function indexed")
 need(proof["complete_new_function_index"]==[dict(name=n,**pin(b.encode()))for n,b in new.items()],"every complete new function indexed")
 parent_pair=json.loads(guarded(parent.parent.parent/"build-v2/paired.json",M.PAIR))
 need(parent_pair["source"]==M.PARENT and parent_pair["native"]==M.NATIVE and parent_pair["all_products_whole_bytes_and_modes_identical"],"exact frozen parent pair")
 need(proof["fixed_torch_semantics"]==M.fixed_semantics(root/"fixed-torch"),"unchanged fixed Torch source semantics only")
 current=M.functions(candidate)
 fnfiles=list((root/"source-v3/functions").glob("*.hepta"));basisfiles=list((root/"source-v3/basis-functions").glob("*.hepta"))
 need(len(fnfiles)==16 and{p.stem for p in fnfiles}==set(new)|{"entry","frame_valid"}and len(basisfiles)==19,"whole selected function population")
 for p in fnfiles:need(guarded(p)==current[p.stem].encode(),"complete derived selected function")
 for p in basisfiles:need(guarded(p)==old[p.stem].encode(),"complete original selected function")
 B=load(build_basis/"package/checkers/basis-dense-builder.py","scalar67_original_dense_checker")
 C=load(build_basis/"package/checkers/basis-source-checker.py","scalar67_original_source_checker")
 S=load(build_basis/"package/checkers/basis-ssa-slot-checker.py","scalar67_original_ssa_checker")
 definitions=B.parse_source(source)["definitions"]
 need(definitions=={n:b.encode()for n,b in current.items()},"full original grammar parser")
 for n,b in definitions.items():C.check_function(n,b)
 slots=S.inspect_source(source,B);arities={n:len(m[1].split(b","))if m[1]else 0 for n,b in definitions.items()for m in[re.match(rb"^fn \w+\(([^)]*)\)",b)]}
 calls={};call_count=0
 for n,b in definitions.items():
  calls[n]=[]
  for m in re.finditer(rb'call\(([^()]*)\) \{"function":"([^"]+)"\}',b):
   callee=m[2].decode();arity=len(m[1].split(b","))if m[1]else 0
   if callee in definitions:need(arity==arities[callee],"complete call ABI "+n);calls[n].append(callee)
   call_count+=1
 sys.setrecursionlimit(10000);grey=set();black=set()
 def visit(n):
  need(n not in grey,"complete call DAG")
  if n in black:return
  grey.add(n)
  for callee in calls[n]:visit(callee)
  grey.remove(n);black.add(n)
 for n in definitions:visit(n)
 pair_raw=guarded(root/"native-v2/build/paired.json",config["pair"]);pair=json.loads(pair_raw);build=root/"native-v2/build"
 need(pair["schema"]=="heptatorch.scalar67.paired-native.v1"and pair["status"]=="PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY","full paired build status")
 need(pair["source"]==config["source"]and pair["native"]==config["native"]and pair["all_inputs_unchanged"]and pair["unchanged_portable_builders"],"whole pinned source and native")
 need(pair["products_count"]==len(pair["products"])==66 and pair["all_products_whole_bytes_and_modes_identical"],"all66 paired products")
 need(pair["original_phase_timeout_seconds"]==1200 and pair["original_native_image_limit_bytes"]==16777216,"original build bounds")
 for original,want in pair["inputs"].items():guarded(physical(original),want)
 products=[]
 for row in pair["products"]:
  name=Path(row["path"]);need(len(name.parts)==1 and not name.is_absolute(),"simple product name")
  wanted={k:row[k]for k in("bytes","sha256")};left=build/"native-first"/name;right=build/"native-second"/name
  need(guarded(left,wanted)==guarded(right,wanted),"whole paired product equality")
  need(modes[str(left.resolve())]==modes[str(right.resolve())]==row["mode"],"original paired product modes")
  if name.name=="heptatorch":need(row["mode"]&0o111 and os.access(left,os.X_OK)and os.access(right,os.X_OK),"executable images")
  products.append(dict(path=str(name),mode=row["mode"]))
 need(len({r["path"]for r in products})==66,"unique paired products")
 projected=guarded(build/"reachable/aggregate.hepta",pair["projected_source"]);project_report=json.loads(guarded(build/"reachable/report.json"))
 need(project_report["source"]==config["source"]and project_report["projected"]==pin(projected),"complete projection receipts")
 need(all(project_report["proof"][k]for k in("full_original_inverse","all_named_calls_resolved","all_reachable_bodies_byte_identical","all_support_modules_unchanged")),"original projection predicates")
 projected_definitions=B.parse_source(projected)["definitions"];need(len(projected_definitions)==3620,"all3620 reachable functions")
 need(all(definitions[n]==b for n,b in projected_definitions.items()),"every reachable body unchanged")
 removed={}
 for n,want in project_report["removed"].items():
  raw=guarded(build/"reachable/removed"/(n+".hepta"),{k:want[k]for k in("bytes","sha256")});need(raw==definitions[n],"complete removed body");removed[n]=raw
 need(not(set(removed)&set(projected_definitions))and set(removed)|set(projected_definitions)==set(definitions),"whole projection population")
 need(project_report["original_order"]==list(definitions),"original full function order")
 restored=source[:source.index(b"fn ")]+b"".join(projected_definitions.get(n,removed.get(n))for n in project_report["original_order"])
 need(restored==source,"full unprojected source recovered from all actual bodies")
 partition=json.loads(guarded(build/"partition/partition.json"));capacity=partition["partition_capacity"]
 need(capacity["global_patch_capacity"]==32768 and capacity["external_call_sites"]==31355 and capacity["external_call_sites"]<=32768,"original global call capacity")
 need(all(capacity[k]for k in("all_original_unit_limits_preserved","all_complete_function_bodies_unchanged","original_topological_order_unchanged","complete_original_partition_source_inverse")),"complete original partition predicates")
 manifest_raw=guarded(build/"partition/manifest.json");manifest=json.loads(manifest_raw);need(len(manifest["units"])==31,"original31 units")
 need(guarded(build/"partition/runtime.hepta")==projected,"whole projected partition input")
 for unit in manifest["units"]:
  raw=guarded(build/"partition"/unit["path"]);need(pin(raw)["sha256"]==unit["sha256"],"complete actual partition unit")
 phases=json.loads(guarded(build/"phases-through-native-second.json"));need([p["name"]for p in phases]==["project","partition","native-first","native-second"],"all four original build phases")
 for phase in phases:
  folder=build/(phase["name"]+"-control");request=json.loads(guarded(folder/"request.json"));terminal=json.loads(guarded(folder/"terminal.json"))
  need(terminal==phase and phase["returncode"]==0 and phase["both_eof"]and phase["timeout_seconds"]==1200 and 0<=phase["seconds"]<=1200,"actual original bounded phase")
  need(request==dict(argv=phase["args"],timeout_seconds=1200,env={"PATH":""}),"complete original request and environment")
  guarded(folder/"stdout.bin",phase["stdout"]);guarded(folder/"stderr.bin",phase["stderr"]);need(phase["stderr"]["bytes"]==0,"original empty phase stderr")
 receipts=[]
 for side,descriptor in zip(("native-first","native-second"),pair["build_reports"]):
  need(descriptor["path"]==side+"/build.json","original receipt order")
  directory=build/side;raw=guarded(build/descriptor["path"],{k:descriptor[k]for k in("bytes","sha256")});receipt=json.loads(raw)
  need(receipt["status"]=="PASS_NATIVE_BUILD_ONLY"and receipt["link_exit"]==0 and receipt["all_inputs_unchanged"]and not receipt["objects_reused"],"complete fresh cold build")
  need(receipt["limits"]==config["original_limits"],"all14 original compiler/linker/stack limits")
  need(len(receipt["units"])==receipt["units_planned"]==31 and len(receipt["processes"])==32,"complete31 compiler and linker executions")
  need(receipt["native_bytes"]==config["native"]["bytes"]and receipt["native_sha256"]==config["native"]["sha256"],"exact image receipt")
  need(receipt["manifest_sha256"]==pin(manifest_raw)["sha256"]and receipt["source_sha256"]==pin(projected)["sha256"],"original full manifest/source linkage")
  need(receipt["complete_core_bodies_matched"]==receipt["functions"]==3620,"all reachable bodies actually compiled")
  for original,want in receipt["inputs"].items():guarded(physical(original),want)
  for proc in receipt["processes"]:
   need(proc["started"]and proc["exit_code"]==0 and proc["stdout_EOF"]and proc["stderr_EOF"]and proc["stderr_bytes"]==0 and 0<=proc["elapsed_seconds"]<=1200,"complete original compiler/linker terminal")
   need(not any(proc.get(k)for k in BAD),"no compiler/linker timeout or cleanup")
   if proc["name"]=="link":
    input_path=directory/"link.request.bin";stdout_path=directory/"heptatorch";stderr_path=directory/"link.stderr"
   else:
    input_path=directory/(proc["name"]+".hepta");stdout_path=directory/(proc["name"]+".o");stderr_path=directory/(proc["name"]+".stderr")
   guarded(input_path,dict(bytes=proc["input_bytes"],sha256=proc["input_sha256"]))
   guarded(stdout_path,dict(bytes=proc["stdout_bytes"],sha256=proc["stdout_sha256"]))
   guarded(stderr_path,dict(bytes=proc["stderr_bytes"],sha256=proc["stderr_sha256"]))
  receipts.append(dict(side=side,processes=32,units=31,report=pin(raw)))
 outer_raw=guarded(root/"native-v2/report.json",config["build_report"]);outer=json.loads(outer_raw)
 need(outer["schema"]=="heptatorch.scalar67.original-supervised-paired-build.v1"and outer["status"]=="PASS_COMPLETE_PAIRED_NATIVE_BUILD_ONLY","original outer build receipt")
 need(outer["source"]==config["source"]and outer["native"]==config["native"]and outer["paired_report"]==pin(pair_raw),"whole outer source/image linkage")
 need(outer["all_inputs_unchanged"]and outer["outer_timeout_seconds"]==3600 and outer["child_phase_timeout_seconds"]==1200,"original outer and child bounds")
 for original,want in outer["inputs"].items():guarded(physical(original),want)
 terminal=outer["process"];control=root/"native-v2/control"
 need(json.loads(guarded(control/"runner.json"))==terminal,"entire original supervisor receipt")
 intent=json.loads(guarded(control/"request-intent.json"))
 need(intent["argv"]==terminal["argv"]and intent["timeout_seconds"]==terminal["timeout_seconds"]==3600,"original explicit outer request")
 need(terminal["started"]and terminal["exit_code"]==0 and terminal["stdout_EOF"]and terminal["stderr_EOF"]and terminal["stderr_bytes"]==0,"actual successful original build terminal")
 need(0<=terminal["elapsed_seconds"]<=3600 and not any(terminal.get(k)for k in BAD),"no timeout/cancellation/forced cleanup")
 for channel in("stdout","stderr"):guarded(control/("runner."+channel),dict(bytes=terminal[channel+"_bytes"],sha256=terminal[channel+"_sha256"]))
 accepted=dict(status="PASS_COMPLETE_3825_SOURCE_AND_EXISTING_COLD_PAIRED_ADMISSION",source=config["source"],native=config["native"],cold_index=pin(index_raw),cold_files=len(index["files"]),cold_bytes=index["materialized_bytes"],source_proof=pin(proof_raw),whole_source_inverse=True,whole_source_grammar_SSA_and_call_DAG=True,highest_ssa_slot=max(r["highest_ssa_slot"]for r in slots),calls=call_count,whole_projection_inverse=True,unit_count=31,products=66,all_66_actual_product_modes_equal=True,native_executable_on_both_sides=True,receipts=receipts,product_modes=products,original_build_outer_timeout_seconds=3600,original_build_phase_timeout_seconds=1200,original_all14_limits=config["original_limits"],mode_snapshot=modes,physical_path_bindings=[dict(original=str(a),physical=str(b))for a,b in mappings],existing_build_recompiled=False,original_observers_readers_and_assertions_unchanged=True,new_protocol_qualification_inherited=False,original14_qualification_inherited=False,original35_qualified=False)
 recheck_modes(accepted);return accepted
def recheck_modes(accepted):
 for name,mode in accepted["mode_snapshot"].items():
  path=Path(name);need(path.is_file()and not path.is_symlink()and stat.S_IMODE(path.stat().st_mode)==mode,"all physical input modes unchanged")
