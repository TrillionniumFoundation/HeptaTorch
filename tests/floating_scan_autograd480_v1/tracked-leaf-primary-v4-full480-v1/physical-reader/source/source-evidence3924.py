"""Complete unchanged native/projection readers and exact repaired capacity reexecution."""
import ast,contextlib,hashlib,io,json,re,stat,struct,sys,textwrap,time,types
from collections import Counter,defaultdict
from pathlib import Path
CANONICAL=dict(bytes=2664217,sha256="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
LINKER_DERIVATION={"all_original_compiler_object_module_stack_abi_and_process_predicates_preserved":True,"complete_original_source_inverse":True,"derived_sha256":"f0511f74fb857c0485cd30de6a97bc0218629177191c5ea4cce324f864f5281e","new_image_size_check_tightens_old_outer_input_size_check":True,"original_sha256":"1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e","schema":"heptatorch.linker-image16.portable-derivation.v1","selected_image_bytes":16777216,"selected_linker_sha256":"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68","unchanged_input_bytes":33554432,"unchanged_stack_bytes":8388608}
COMPOSER=dict(bytes=15823,sha256="c7a6bd1987cbe86df4c37e7ce496498f7b72c960b1ced9cf8e8702fb493f6375")
BASIS_LOCK=dict(bytes=18272,sha256="4477e4713ad03130216bf253cf2a51e093073f1d8bba8d11b198608fc136fb65")
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
SOURCE=dict(bytes=12608599,sha256="7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb")
ORIGINAL_PROJECTED=dict(bytes=11460236,sha256="fe1a7f30cb1e52b3dc6f0aefb12f58ec026c6fc49ee6cb93415c8988a13e5683")
PROJECTED=dict(bytes=11467620,sha256="985e92519d736ec0b3519a9c7e3e26178583fbfafa6753c7f4b5594309c3378a")
PROJECTION_LOCK=dict(bytes=2889,sha256="f90344839957ea35e7a81bc6b07ae9f77b27617ce4b8aa27cf2223f0a28d640d")
NATIVE=dict(bytes=13639680,sha256="c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())

def projection_records(R,module,source_root,build_root,basis,projection_root,canonical_path,candidate,D,original_adapter_controls):
 adapter_lock=json.loads(R(projection_root/"source-lock.json",PROJECTION_LOCK))
 need(len(adapter_lock["files"])==13 and {p.relative_to(projection_root).as_posix()for p in projection_root.rglob("*")if p.is_file()}=={r["path"]for r in adapter_lock["files"]}|{"source-lock.json"} and not any(p.is_symlink()for p in projection_root.rglob("*")),"closed14 retained projection package")
 for row in adapter_lock["files"]:R(projection_root/row["path"],row)
 canonical=R(canonical_path,CANONICAL)
 adapter=module(projection_root/"project.py","admit3836_retained_original800")
 need(adapter.check_package(PROJECTION_LOCK["sha256"])==PROJECTION_LOCK,"complete unchanged retained-projection source gate")
 policy=json.loads(R(projection_root/"policy.json"))
 frozen=basis/"package/capacity/frozen-builder/tools/current_runtime";support=frozen/"integrated_is_set_to1317_v1"
 rng=R(support/"rng03.hepta");owners=R(support/"owners.hepta");project=module(basis/"package/project.py","admit3836_original_project")
 need(R(projection_root/"basis-project.py")==R(basis/"package/project.py"),"whole preserved original projector")
 reachable=build_root/"reachable";old_root=reachable/"original-project"
 original_projected=R(old_root/"aggregate.hepta",ORIGINAL_PROJECTED);old_report=json.loads(R(old_root/"report.json"))
 removed={name:R(old_root/"removed"/(name+".hepta"),w)for name,w in old_report["removed"].items()}
 need({p.name for p in(old_root/"removed").iterdir()}=={n+".hepta"for n in removed},"all original206 removed complete bodies")
 projection=project.verify(D,candidate,original_projected,owners,rng,removed)
 need(old_report["source"]==SOURCE and old_report["projected"]==ORIGINAL_PROJECTED and old_report["proof"]==projection and old_report["negative_controls"]==["remove-publicly-reachable-body","discard-missing-original","alter-retained-body","reinsert-unreachable-body","mutate-removal-body"],"entire unchanged original projection and all five refusals")
 projected=R(reachable/"aggregate.hepta",PROJECTED);project_report=json.loads(R(reachable/"report.json"));inverse_raw=R(reachable/"inverse.json",project_report["inverse"]);inverse=json.loads(inverse_raw)
 added={name:R(reachable/"added"/(name+".hepta"),row)for name,row in inverse["added"].items()}
 need(set(added)=={"conv_no_grad_forward","conv_term_forward"}and {p.name for p in(reachable/"added").iterdir()}=={n+".hepta"for n in added},"exact two original800 retained definitions")
 retained=adapter.verify(project,D,candidate,original_projected,projected,owners,rng,removed,canonical,policy["additional_roots"],added)
 core=D.parse_source(candidate)["definitions"];expected_inverse=dict(schema="heptatorch.original800.two-layer-projection-inverse.v1",parent=SOURCE,original_projection=ORIGINAL_PROJECTED,candidate=PROJECTED,original_order=list(core),candidate_order=list(D.parse_source(projected)["definitions"]),added={n:dict(**pin(b),body=b.decode("ascii"))for n,b in added.items()},original_removed={n:pin(b)for n,b in removed.items()},original_removed_files_directory="original-project/removed",original_projection_file="original-project/aggregate.hepta",first_whole_inverse=True,second_whole_inverse=True,proof=retained)
 need(inverse==expected_inverse,"entire recorded two-layer projection inverse and all original bodies")
 need(retained["original800_functions"]==800 and retained["original800_missing"]==[]and retained["candidate_functions"]==3640 and retained["original_projector_reinsertion_refusal"]=="retain exactly the complete reachable core closure","original800 membership plus unchanged original reinsertion refusal")
 retained_controls=original_adapter_controls(adapter,R(projection_root/"project.py").decode(),project,D,candidate,original_projected,projected,owners,rng,removed,canonical,policy["additional_roots"],added)
 need(project_report["schema"]=="heptatorch.original800.explicit-retained-projection.v1"and project_report["status"]=="PASS_ORIGINAL_PROJECT_AND_EXPLICIT800_CLOSURE_SOURCE_ONLY"and project_report["source"]==SOURCE and project_report["original_projection"]==ORIGINAL_PROJECTED and project_report["projected"]==PROJECTED and project_report["source_lock"]==PROJECTION_LOCK and project_report["policy"]==pin(R(projection_root/"policy.json"))and project_report["proof"]==retained,"complete actual retained original800 source report")
 need(project_report["original_project_report"]==pin(R(old_root/"report.json"))and project_report["original_negative_controls"]==old_report["negative_controls"]and project_report["adapter_negative_controls"]==retained_controls["controls"]and len(retained_controls["controls"])==6,"whole original5 and exact adapter6 controls")
 execution=project_report["original_project_execution"]
 need(execution==dict(mode="complete_original_main_in_same_checked_process",argv=[str(projection_root/"basis-project.py"),"--source",str(source_root/"aggregate.hepta"),"--source-sha256",SOURCE["sha256"],"--output",str(old_root),"--builder",str(support/"build_portable.py")],exit_code=0,stdout=pin(R(reachable/"original-project.stdout")),stderr=pin(R(reachable/"original-project.stderr")),original_source_rewritten=False,original_globals_patched=False)and execution["stderr"]["bytes"]==0,"entire unchanged original main invocation and complete streams")
 named_inputs=dict(source=source_root/"aggregate.hepta",builder=support/"build_portable.py",canonical=canonical_path,project=projection_root/"basis-project.py",policy=projection_root/"policy.json",owners=support/"owners.hepta",rng03=support/"rng03.hepta")
 need(project_report["inputs"]=={n:dict(path=str(p),**pin(R(p)))for n,p in named_inputs.items()},"every whole explicitly bound adapter input")
 return dict(original_projection=projection,retained=retained,retained_controls=retained_controls,original_report=old_report,project_report=project_report,inverse=pin(inverse_raw))

def native_products(R,module,projected,build_root,partition_root,manifest_raw,manifest,pair,compiler,linker,basis,frozen):
 P=module(frozen/"linker_input32_v1/portable.py","admit3836_original_portable_source")
 runtime,units,summary=P.check_sources(manifest,partition_root,R)
 need(runtime==projected and summary["units_planned"]==31 and summary["complete_core_bodies_matched"]==3720,"complete original runtime/unit/ABI/DAG checks")
 I=module(basis/"package/capacity/frozen-builder/tools/stack_budget/inspect_stack.py","admit3836_original_stack")
 expected_products={"runtime.hepta","heptatorch","link.request.bin","manifest.json"}|{entry["name"]+ext for entry,_,_ in units for ext in(".hepta",".o")}
 product_rows={r["path"]:r for r in pair["products"]};need(set(product_rows)==expected_products and len(expected_products)==66,"closed all66 native products")
 for name,row in product_rows.items():
  mode=0o500 if name=="heptatorch"else 0o644;need(row["mode"]==mode,"original executable and data product modes")
  first=R(build_root/"native-first"/name,row,mode);second=R(build_root/"native-second"/name,row,mode)
  need(first==second,"whole paired native product bytes")
 need({r["path"]for r in pair["build_reports"]}=={"native-first/build.json","native-second/build.json"}and len(pair["build_reports"])==2,"two complete build reports")
 sides=[]
 for side in("native-first","native-second"):
  directory=build_root/side;build_raw=R(directory/"build.json");report=json.loads(build_raw)
  actual_names={p.relative_to(directory).as_posix()for p in directory.rglob("*")if p.is_file()}
  expected_names=expected_products|{"build.json","link.stderr","toolchain/stack-module-compiler","toolchain/stack-linker-session"}|{entry["name"]+".stderr"for entry,_,_ in units}
  need(actual_names==expected_names and len(actual_names)==101 and not any(p.is_symlink()for p in directory.rglob("*")),"all101 original native files and no extra members")
  need(R(directory/"runtime.hepta")==projected and R(directory/"manifest.json")==manifest_raw,"entire native copies of original source and manifest")
  expected_inputs={partition_root/"manifest.json",partition_root/"runtime.hepta",compiler,linker,frozen/"linker_image16_v1/native-lock.json",frozen/"linker_image16_v1/portable.py",frozen/"linker_input32_v1/portable.py",basis/"package/capacity/frozen-builder/tools/stack_budget/inspect_stack.py"}|{partition_root/entry["path"]for entry,_,_ in units}
  need(set(report["inputs"])==set(map(str,expected_inputs))and len(expected_inputs)==39 and report["manifest_sha256"]==pin(manifest_raw)["sha256"],"complete39 original build inputs")
  need(report["status"]=="PASS_NATIVE_BUILD_ONLY"and report["link_exit"]==0 and report["all_inputs_unchanged"]and report["objects_reused"]is False and report["limits"]==LIMITS,"all14 exact original build limits")
  need(report["units_planned"]==len(report["units"])==31 and len(report["processes"])==32 and dict(bytes=report["native_bytes"],sha256=report["native_sha256"])==NATIVE and report["native_bytes"]<=LIMITS["image_bytes"],"all compiler/linker process and image counts")
  for name,value in summary.items():need(report[name]==value,"complete original source summary field "+name)
  objects=[];views=[]
  for (entry,unit,parsed),observed,proc in zip(units,report["units"],report["processes"][:-1],strict=True):
   name=entry["name"];obj=R(directory/(name+".o"),dict(bytes=observed["object_bytes"],sha256=observed["object_sha256"]))
   need(len(obj)<=LIMITS["object_bytes"]and len(obj)>=64 and obj[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",obj,16)[0]==1 and struct.unpack_from("<H",obj,18)[0]==62,"whole original x86-64 object limits")
   need(R(directory/(name+".hepta"))==unit,"whole compiled unit input")
   need(observed==dict(name=name,source_sha256=pin(unit)["sha256"],object_sha256=pin(obj)["sha256"],object_bytes=len(obj),functions=parsed["functions"],blocks=parsed["blocks"],instructions=parsed["instructions"],compiler_exit=0,compiler_stderr_bytes=0),"whole compiled unit receipt")
   need(proc["name"]==name and proc["started"]and proc["exit_code"]==0 and proc["stdout_EOF"]and proc["stderr_EOF"]and proc["stderr_bytes"]==0 and proc["stderr_sha256"]==hashlib.sha256(b"").hexdigest()and not proc.get("timed_out")and proc["input_bytes"]==len(unit)and proc["input_sha256"]==pin(unit)["sha256"]and proc["stdout_bytes"]==len(obj)and proc["stdout_sha256"]==pin(obj)["sha256"],"complete actual compiler terminal")
   need(R(directory/(name+".stderr"),dict(bytes=0,sha256=hashlib.sha256(b"").hexdigest()))==b"","complete empty compiler stderr")
   objects.append(obj);views.append(I.inspect(unit,obj))
  budget=I.longest(views);need(report["stack"]=={k:v for k,v in budget.items()if k!="per_function_path_bytes"}and budget["maximum_path_bytes"]<=LIMITS["stack_path_bytes"]and budget["required_stack_bytes"]<=LIMITS["stack_bytes"]and budget["reserved_helper_and_startup_bytes"]==4096,"whole original object-derived stack budget")
  link_request=b"HIACGS01"+struct.pack("<3Q",31,4,0)+b"step"+b"".join(struct.pack("<Q",len(obj))+obj for obj in objects)
  need(len(link_request)<=LIMITS["link_bytes"]and R(directory/"link.request.bin")==link_request,"whole original linker frame and every original object")
  image=R(directory/"heptatorch",pair["native"],0o500);need(image[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",image,16)[0]==2 and struct.unpack_from("<H",image,18)[0]==62 and len(image)<=LIMITS["image_bytes"],"whole executable and original image limit")
  proc=report["processes"][-1];need(proc["name"]=="link"and proc["started"]and proc["exit_code"]==0 and proc["stdout_EOF"]and proc["stderr_EOF"]and proc["stderr_bytes"]==0 and proc["stderr_sha256"]==hashlib.sha256(b"").hexdigest()and not proc.get("timed_out")and proc["input_bytes"]==len(link_request)and proc["input_sha256"]==pin(link_request)["sha256"]and proc["stdout_bytes"]==len(image)and proc["stdout_sha256"]==pin(image)["sha256"],"complete actual link terminal")
  need(R(directory/"link.stderr")==b"","whole empty link stderr")
  for tool in("stack-module-compiler","stack-linker-session"):need(R(directory/"toolchain"/tool,mode=0o500)==R(basis/"inputs/toolchain"/tool,mode=0o500),"entire copied native tool identity and mode")
  for name,want in report["inputs"].items():R(Path(name),want,0o500 if Path(name)in(compiler,linker)else 0o644)
  need(report["compiler_sha256"]==pin(R(compiler,mode=0o500))["sha256"]and report["linker_sha256"]==pin(R(linker,mode=0o500))["sha256"],"fixed original tool receipt pins")
  need(report["linker_image16_derivation"]==LINKER_DERIVATION and report["stack_inspector_sha256"]=="71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92","entire original linker image16 derivation and stack inspector")
  need(any(r["path"]==side+"/build.json"and {k:r[k]for k in("bytes","sha256")}==pin(build_raw)for r in pair["build_reports"]),"whole build report joined to pair")
  sides.append(dict(side=side,units=31,products=66,processes=32,stack=report["stack"],native=pin(image),report=pin(build_raw)))
 return dict(sides=sides,source_summary=summary,products=sorted(expected_products),units=len(units))

def repair_records(R,module,build_root,basis,projected,D,grammar,ssa):
 original_root=build_root/'original-partition';refined_root=build_root/'repaired/refined32';final_root=build_root/'repaired/partition'
 original_raw=R(original_root/'partition.json');original=json.loads(original_raw)
 original_manifest_raw=R(original_root/'manifest.json');original_manifest=json.loads(original_manifest_raw)
 runtime,original_units,original_summary=D.check_sources(original_manifest,original_root,R)
 need(runtime==projected and len(original_units)==32,'complete actual original32 source population')
 need(all(original[k]==v for k,v in original_summary.items()),'whole original32 source summary')
 for path,sha in original['inputs'].items():R(Path(path),sha)
 capacity=module(basis/'package/capacity/partition.py','cumprod_original_capacity')
 support=basis/'package/capacity/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1'
 partition=module(support/'partition_portable.py','cumprod_original_partition')
 _,inverse=capacity.derive(R(support/'partition_portable.py'))
 need(inverse==json.loads(R(basis/'package/capacity/partition-inverse.json')),'entire original partition derivation')
 old_units=[(entry['name'],raw)for entry,raw,_ in original_units]
 prefix=old_units[1][0].rsplit('_',1)[0]
 reproduced,baseline=capacity.pack(projected,old_units[0][1],old_units[-1][1],prefix,D,partition.partition)
 baseline['complete_original_partition_source_inverse']=True;baseline['partition_derivation']=inverse
 need(reproduced==old_units and D.json_bytes(baseline)==D.json_bytes(original['partition_capacity']),
      'every whole original32 unit and complete original capacity report reexecuted')
 need(baseline['external_call_sites']==31551 and baseline['global_patch_capacity']==32768
      and baseline['conservative_instruction_ceiling']==7000 and baseline['units']==32,'original unchanged limits and observed32 boundary')
 refined_manifest_raw=R(refined_root/'manifest.json');refined_manifest=json.loads(refined_manifest_raw)
 refined_runtime,refined_units,refined_summary=D.check_sources(refined_manifest,refined_root,R)
 refined_raw=R(refined_root/'report.json');refined=json.loads(refined_raw)
 need(refined_runtime==projected and len(refined_units)==32 and refined['source_check']==refined_summary,
      'complete original source/ABI/DAG gates on all refined32 units')
 algorithm_raw=R(Path(__file__).with_name('runtime')/'repair-package/refine_partition_v3.py')
 need(pin(algorithm_raw)==dict(bytes=11339,sha256='b505de30d00bc9e7ff7df386a86fa1dd3c8aaaacf129e7101de4c905c1b2d009'),
      'entire original complete refinement algorithm')
 text=algorithm_raw.decode();start=text.index(' names=[r["name"]for r in records[1:-1]];');stop=text.index(' out=a.output;manifest=',start)
 block=text[start:stop];nodes=ast.parse(textwrap.dedent(block))
 # Execute the whole original search block in an explicit input environment. It performs no file writes.
 env=dict(B=D,runtime=projected,core=D.parse_source(projected)['definitions'],raw=dict(old_units),
          records=baseline['source_units'],baseline=baseline,Counter=Counter,defaultdict=defaultdict,
          re=re,pin=pin,time=time,json=json,a=types.SimpleNamespace(max_moves=512))
 trace=io.StringIO()
 with contextlib.redirect_stdout(trace):exec(compile(nodes,'<whole-original-refinement-search-block>','exec'),env)
 need(env['moves']==refined['moves'] and env['stop_reason']==refined['search_stop'],
      'every original greedy selection, move, body identity and stopping rule reproduced')
 expected_refined={old_units[0][0]:old_units[0][1],old_units[-1][0]:old_units[-1][1]}
 total=env['fixed']
 for i,group in enumerate(env['groups']):
  valid,cost,values,raw=env['details'](i,group,True);need(valid,'all original refined unit limits')
  expected_refined[env['names'][i]]=raw;total+=cost
 need(total==refined['external_calls']==30804 and env['original_cost']==31551
      and total==31551-sum(m['external_calls_saved']for m in env['moves']),
      'every original refined external call and whole objective delta')
 need([(entry['name'],raw)for entry,raw,_ in refined_units]==[(name,expected_refined[name])for name,_ in old_units],
      'every complete refined unit reproduced by the original algorithm')
 need(R(refined_root/'original-partition-report.json')==original_raw and R(refined_root/'original-manifest.json')==original_manifest_raw,
      'entire original32 records retained')
 core=env['core'];decl=env['decl'];original_inverse={}
 for name,raw in old_units[1:-1]:
  parsed=D.parse_source(raw,unit=True);names=list(parsed['definitions']);imports=set(parsed['imports'])
  recovered=f"hia-asm.v1 hepta.hia.program.v8 {name}\nexports({','.join(names)})\n".encode()+b''.join(decl[t]for t in sorted(imports))+b''.join(core[t]for t in names)
  need(recovered==raw,'whole original32 unit inverse')
  original_inverse[name]=dict(before=pin(raw),after=pin(expected_refined[name]),original_order=names,
      current_order=sorted(env['groups'][env['names'].index(name)],key=env['position'].__getitem__),entire_original_unit_inverse=True)
 need(refined['whole_original_unit_inverse']==original_inverse and refined['source']==pin(projected)
      and refined['source_check']==refined_summary and refined['original_limits']==D.LIMITS
      and refined['additional_instruction_limit']==7000 and refined['global_patch_capacity']==32768,
      'entire recorded refined inverse and unchanged resource predicates')
 before=[(entry['name'],raw)for entry,raw,_ in refined_units]
 def exact_refined_input(runtime,rng,owners,wanted_prefix):
  need(runtime==projected and rng==before[0][1] and owners==before[-1][1] and wanted_prefix==prefix,
       'entire original capacity algorithm refined input')
  return before
 final_units,final_capacity=capacity.pack(projected,before[0][1],before[-1][1],prefix,D,exact_refined_input)
 manifest_raw=R(final_root/'manifest.json');manifest=json.loads(manifest_raw)
 final_runtime,actual_units,summary=D.check_sources(manifest,final_root,R)
 need(final_runtime==projected and len(actual_units)==31 and [(e['name'],raw)for e,raw,_ in actual_units]==final_units,
      'all final31 complete units regenerated by the unchanged original capacity algorithm')
 final_capacity_raw=R(final_root/'unchanged-capacity-algorithm-report.json')
 need(final_capacity_raw==D.json_bytes(final_capacity) and final_capacity['external_call_sites']==30931
      and final_capacity['global_patch_capacity']==32768 and final_capacity['conservative_instruction_ceiling']==7000,
      'complete original dynamic-programming result and final call capacity')
 final_raw=R(final_root/'report.json');final=json.loads(final_raw)
 need(final['source_check']==summary and final['source']==pin(projected) and final['units']==31 and final['functions']==3640
      and final['external_calls']==30931 and final['original_limits']==D.LIMITS
      and final['original_algorithm_report']==pin(final_capacity_raw)
      and R(final_root/'input-manifest.json')==refined_manifest_raw,'whole final source/ABI/DAG report and original refined input')
 final_inverse={}
 for name,raw in before[1:-1]:
  parsed=D.parse_source(raw,unit=True);names=list(parsed['definitions']);imports=sorted(parsed['imports'])
  recovered=f"hia-asm.v1 hepta.hia.program.v8 {name}\nexports({','.join(names)})\n".encode()+b''.join(decl[t]for t in imports)+b''.join(core[t]for t in names)
  need(recovered==raw,'whole refined32-to-final31 inverse')
  final_inverse[name]=dict(original=pin(raw),original_complete_function_order=names,whole_original_unit_inverse=True)
 need(final['whole_input_unit_inverse']==final_inverse,'every whole recorded final inverse')
 for report in(original,refined,final):
  for path,want in report['inputs'].items():R(Path(path),want)
 for entry,raw,parsed in actual_units:
  for name,body in parsed['definitions'].items():grammar.check_function(name,body)
  slots=ssa.inspect_source(raw,D,unit=True)
  need(max(row['highest_ssa_slot']for row in slots)<=2047 and parsed['instructions']<=7000,
       'every original per-unit grammar/SSA/instruction predicate after complete repair')
 return dict(status='PASS_COMPLETE_ORIGINAL_PARTITION_REFINEMENT_AND_REPACK_REEXECUTION',
     original_units=32,refined_units=32,final_units=31,external_calls=30931,source=pin(projected),
     original_report=pin(original_raw),refinement_report=pin(refined_raw),repack_report=pin(final_raw),
     original_search_AST_block=pin(block.encode()),whole_original_refinement_search_reexecuted=True,
     refinement_trace=trace.getvalue(),whole_original_capacity_reexecuted_twice=True,
     original32_whole_inverse=original_inverse,refined32_whole_inverse=final_inverse,
     manifest=pin(manifest_raw),source_summary=summary)

def original_physical_inputs(R,records):
 for name,row in records.items():
  path=Path(name);raw=R(path,row,row['mode']);s=path.lstat()
  expected=[s.st_dev,s.st_ino,s.st_size,stat.S_IMODE(s.st_mode),s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
  need(row['physical_identity']==expected,'every original production identity including exact integer nanoseconds')
