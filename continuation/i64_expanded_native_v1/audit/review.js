async function reviewExpandedNative(I, IO, H, G) {
 const checks=[], whole=[], bodies=new Map();
 const stable=v=>Array.isArray(v)?"["+v.map(stable).join(",")+"]":v&&typeof v==="object"?"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+stable(v[k])).join(",")+"}":JSON.stringify(v);
 const same=(a,b)=>stable(a)===stable(b), id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const need=(ok,name,evidence=null)=>{checks.push({name,pass:ok===true,evidence});if(ok!==true)throw Error(name);};
 const read=async p=>{
  need(typeof p.path==="string"&&!p.path.startsWith("/")&&!p.path.split("/").some(x=>x===".."||!x)&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),"typed exact immutable pin "+p.path);
  if(bodies.has(p.path)){need(same(H.identity(bodies.get(p.path)),id(p)),"one full identity per path "+p.path);return bodies.get(p.path);}
  let raw,physical_parts=null;
  if(same(p,I.original_wheel_anchor.logical)){let offset=0;const v=[];for(const q of I.original_wheel_anchor.parts){need(q.offset_bytes===offset,"wheel contiguous complete offset "+q.offset_bytes);const r=await read(q.pin);v.push(r);offset+=H.utf8(r).length;}raw=v.join("");need(offset===p.bytes,"all six physical parts reconstruct complete wheel anchor");physical_parts=I.original_wheel_anchor.parts;}else raw=await IO.read(p);
  need(same(H.identity(raw),id(p)),"whole bytecount Git SHA and SHA256 "+p.path,id(p));bodies.set(p.path,raw);whole.push({pin:p,physical_parts});return raw;
 };
 const json=async p=>JSON.parse(await read(p));
 const def=(raw,name)=>{const marker="def "+name+"(",start=raw.indexOf(marker);need(start>=0&&(start===0||raw[start-1]==="\n"),"actual Python definition "+name);const rest=raw.slice(start),m=/\n(?=(?:def |class |if __name__))/.exec(rest);return rest.slice(0,m?m.index+1:rest.length).replace(/\n+$/,"")+"\n";};
 const params=(raw,name)=>{const body=def(raw,name),end=body.indexOf("):\n");need(end>0,"entire actual signature "+name);return body.slice(body.indexOf("(")+1,end).split(",").map(x=>x.trim()).filter(Boolean);};
 const contains=(raw,value,name)=>need(raw.includes(value),name,value);
 const W=await json(I.workflow_input),old=await json(I.original_workflow_input);
 need(W.schema==="heptatorch.i64-expanded-native.workflow-input.v1","explicit new workflow schema");
 need(same(W.family_order,["arithmetic","unary","scalar","comparison"])&&same(W.families,I.expected_families),"exact entire four-family ordered table");
 need(same(W.client_source,I.expected_client_source),"whole fixed final1837 SOURCE producer input contract");
 need(W.file_count===166&&W.python_count===103&&W.full_file_bytes===8645490,"166 entire inputs103 Python8645490 bytes");
 need(W.files.length===166&&new Set(W.files.map(p=>p.path)).size===166,"unique current source paths");
 need(same(W.files.map(p=>p.path),W.files.map(p=>p.path).slice().sort()),"entire source registry canonical order");
 need(W.files.filter(p=>p.path.endsWith(".py")).length===103&&W.files.reduce((n,p)=>n+p.bytes,0)===W.full_file_bytes,"independent actual suffix and byte totals");
 const byPath=new Map(W.files.map(p=>[p.path,p]));
 const fixed=p=>need(byPath.has(p.path)&&same(id(byPath.get(p.path)),id(p)),"whole required runtime input "+p.path);
 for(let i=0;i<W.files.length;i+=8){const r=await Promise.allSettled(W.files.slice(i,i+8).map(read));for(const v of r)if(v.status!=="fulfilled")throw v.reason;}
 for(const k of ["repair_input","repair_programs","repair_fixed_dependencies","recovery_input","recovery_programs","recovery_program_files","retained_commit","retained_tree","retained_files","reference_fixed_dependencies","public_context_fields","source_semantics_commit","actual_oracle_build_commit"])need(same(W[k],old[k]),"unchanged complete original contract "+k);
 for(const k of ["outer","prepare_reference","original_emitter"])need(same(W.programs[k],old.programs[k]),"unchanged original process program "+k);
 for(const p of Object.values(W.programs).concat(Object.values(W.repair_programs),W.repair_fixed_dependencies,Object.values(W.reference_fixed_dependencies)))fixed(p);
 const repair=await json(W.repair_input),recovery=await json(W.recovery_input);
 need(same(repair.programs,W.repair_programs)&&same(repair.fixed_dependencies,W.repair_fixed_dependencies),"actual unchanged source composition and two-cold input");
 need(same(recovery.files,W.recovery_program_files)&&same(recovery.retained_files,W.retained_files),"original complete recovery producer and68 carrier contract");
 need(W.retained_files.length===68,"complete fixed retained carrier population");
 for(let i=0;i<W.retained_files.length;i+=8){const r=await Promise.allSettled(W.retained_files.slice(i,i+8).map(read));for(const v of r)if(v.status!=="fulfilled")throw v.reason;}
 const D=await json(I.derivation);
 need(D.routes.length===4,"four complete whole-program derivations");
 for(const r of D.routes){const before=await read(r.before),after=await read(r.after);let x=before;
  for(const e of r.full_edits){need(e.count===1&&x.split(e.before).length-1===1,"exact full before region "+r.name);x=x.replace(e.before,e.after);}need(x===after,"full forward transformation "+r.name);
  for(const e of r.full_edits.slice().reverse()){need(x.split(e.after).length-1===1,"exact full after region "+r.name);x=x.replace(e.after,e.before);}need(x===before,"full inverse transformation "+r.name);
  for(const f of r.whole_original_functions_preserved){const a=def(before,f.name),b=def(after,f.name);need(a===b&&a===f.body&&same(H.identity(a),f.identity),"whole original helper "+r.name+"."+f.name);need(H.utf8(before.slice(0,before.indexOf(a))).length===f.before_offset_bytes&&H.utf8(after.slice(0,after.indexOf(b))).length===f.after_offset_bytes,"whole exact helper offsets "+r.name+"."+f.name);}
 }
 need(D.routes.reduce((n,r)=>n+r.whole_original_functions_preserved.length,0)===13,"all13 complete original helper bodies");
 need(same(D.exact_families,W.families),"full family contracts in program derivation");
 for(const p of D.unchanged_runtime_programs){fixed(p);await read(p);}fixed(D.unchanged_original_BASE3_supervisor);
 const storage=D.whole_native_return_file_storage_repair;
 for(const [name,r] of Object.entries(storage).filter(([k,v])=>v&&typeof v==="object"&&Array.isArray(v.edits))){let x=r.before;for(const e of r.edits){need(x.split(e.before).length-1===e.count,"native storage exact original region "+name);x=x.replace(e.before,e.after);}need(x===r.after,"complete native storage forward "+name);for(const e of r.edits.slice().reverse()){need(x.split(e.after).length-1===e.count,"native storage exact successor region "+name);x=x.replace(e.after,e.before);}need(x===r.before,"complete native storage inverse "+name);}
 const runner=await read(W.programs.runner),reader=await read(W.programs.read_outputs),bridge=await read(W.programs.native_bridge),emitter=await read(W.programs.emit);
 const familyRows=[];

 const count={arithmetic:33,unary:76,scalar:462,comparison:504}, pop={arithmetic:[49,34,15],unary:[98,77,21],scalar:[483,465,18],comparison:[21,8,13]};
 for(const f of W.family_order){const c=W.families[f];for(const p of [c.native_input,c.reference.input,c.reference.program,c.native.worker])fixed(p);
  const N=await json(c.native_input),R=await json(c.reference.input),nr=await read(c.native.worker),rr=await read(c.reference.program),declared=N.files||N.fixed_checkout_files||N.fixed_dependencies;
  need(Array.isArray(declared)&&declared.length>0,"whole native declared input population "+f);for(const p of declared)fixed(p);
  need(R.dependencies&&typeof R.dependencies==="object"&&!Array.isArray(R.dependencies),"whole original private reference dependency role table "+f);for(const p of Object.values(R.dependencies))fixed(p);
  need(c.reference.complete_Torch_observations===count[f]&&c.reference.private_children===1&&c.reference.private_child_deadline_seconds===600,"independent one original600 private child "+f);
  need(same([c.native.source_expectation.total,c.native.source_expectation.positive,c.native.source_expectation.negative],pop[f]),"exact native SOURCE controls "+f);
  need(c.native.result_style==="readback"&&c.native.report_relative==="REPORT.json"&&c.native.native_parent_deadline_seconds===600,"full original report readback and native600 "+f);
  for(const status of [c.native.worker_status,c.native.reader_status,c.native.source_expectation.status])contains(nr,status,"actual native exact status "+f+" "+status);
  const rp=params(nr,c.native.run_function),sp=params(nr,c.native.read_function);
  need(f==="comparison"?c.native.argument_style==="admission-reference-file"&&rp.length===9&&sp.length===8:c.native.argument_style==="admission-reference-pins"&&rp.length===10&&sp.length===10,"actual declared argument contract "+f);
  for(const s of [c.reference.reader_status,c.reference.family_filename,c.reference.family_status,c.reference.source_expectation.schema,c.reference.source_expectation.status])contains(rr,s,"actual reference fixed field "+f+" "+s);
  need(params(rr,"read_complete_reference").join(",")==="repository,input_path,input_sha256,output","actual complete stopped reference four args "+f);
  const main=def(rr,"main");
  if(f==="arithmetic"){need(same(Object.keys(c.reference.source_expectation).sort(),["complete_original_action_count","complete_original_case_count","schema","status"]),"arithmetic exact four expected stdout keys");need(!main.includes("selected_cases=")&&!main.includes("actual_planned_actions="),"arithmetic actual main has no scalar-only fields");}
  if(f==="scalar"){need(c.reference.source_expectation.selected_cases===77&&c.reference.source_expectation.actual_planned_actions===462,"scalar exact extra77/462 stdout fields");contains(main,"selected_cases=77","actual scalar stdout selected77");contains(main,"actual_planned_actions=462","actual scalar stdout planned462");}
  contains(rr,'"-I", "-B"',"original private child isolation "+f);contains(rr,"P.read(","original complete private custody reader "+f);contains(rr,"private.read(","independent complete stopped original custody "+f);
  familyRows.push({family:f,native_input:c.native_input,reference_input:c.reference.input,run_parameters:rp,read_parameters:sp,complete_reference_observations:count[f],native_source_population:c.native.source_expectation,reference_source_expectation:c.reference.source_expectation});
 }
 need(Object.values(W.families).reduce((n,c)=>n+c.reference.complete_Torch_observations,0)===1075,"all1075 independent actual reference observations required");
 need(!runner.includes('"divrem-batch"')&&!runner.includes('"shift-batch"')&&!runner.includes("6900")&&!runner.includes("run_joint.py"),"new runner does not invoke old8op parent or divrem boundary");
 for(const [s,n]of [
 ['actual_Torch_reference=False',"reference execution starts false"],
 ['children = value.get("child_execution_evidence")',"original actual child evidence controls failure execution flag"],
 ['original_parent_execution_flag=parent_flag',"original parent execution evidence retained without reinterpretation"],
 ['else None if not observed or any(flag is None for flag in observed) else False',"explicit unknown incomplete child execution"],
 ['original.execute(argv, directory, seconds, cwd=root, mirror_stderr=False)',"original BASE3 actual supervised process"],
 ['parent-mirror.stdout',"complete original mirrored streams retained"],
 ['2040, shell=True',"original fixed-wheel preparation parent2040"],
 ['report["complete_native_" + family] = A.put(',"each complete native review saved separately"],
 ['schema="heptatorch.i64-expanded-native.complete-readback-index.v1"',"whole readback index with exact original files"],
 ['custody.read(Path(pin["path"]), pin, 64 << 20)',"every indexed whole original body read again"]
 ])contains(runner,s,n);
 need(runner.split('pin = W["programs"]["prepare_reference"]').length-1===1,"one whole original fixed private wheel preparation");
 for(const [s,n]of [
 ['returned = A.decode(A.encode(returned))',"freeze actual native return before any new read"],
 ['A.put(area / "native-return.json", A.encode(returned))',"retain complete original native return exactly once"],
 ['A.need(A.same(returned, complete_native_readback)',"full original return equals full independent reader"],
 ['report["complete_native_readback"] = dict(report["complete_original_return"])',"bridge report references same whole return file"],
 ['A.same(after, admission)',"all original same-job admission rechecked after native"]
 ])contains(bridge,s,n);
 for(const [s,n]of [
 ['value = F.read_complete_reference(',"call complete original independent reference reader"],
 ['derive_metadata_client(',"actually recompute entire fixed current metadata source"],
 ['1837',"retain complete current client1837 evidence"],
 ['returned_file = read_json(A, custody, area / "native-return.json", 64 << 20)',"parent reads complete actual original return file"],
 ['A.same(reread, returned)',"parent fully compares fresh stopped native readback"],
 ['original_bridge=saved["fact"]',"parent stores complete bridge file identity without body duplication"],
 ['complete_original_report=original["fact"]',"parent stores exact original worker report identity"],
 ['whole_original_value_retained_in_file=True',"full original readback remains in exact retained file"],
 ['all_referenced_original_files_whole_read=True',"parent records complete original readbacks rather than summary substitution"]
 ])contains(reader,s,n);
 need(W.deadlines_seconds.each_reference_parent===2040&&W.deadlines_seconds.each_original_private_child===600&&W.deadlines_seconds.each_native_worker===600&&W.deadlines_seconds.original_restore===600&&W.deadlines_seconds.original_builder===330&&W.deadlines_seconds.original_tool===120,"all unchanged real inner deadlines and explicit four-family outer2040");
 need(same(W.execution_scope,{same_job_source_required_independently_for_both_jobs:true,original_HIA_modified_function_count:5,original_source_unit_count:52,all_function_count:4211,source_external_callsites:22155,actual_physical_relocations_required:true,unchanged_original_object_count:50,cold_processes_each:53,complete_cold_products_each:56,original_limits_retained:14,private_reference_preparations:1,independent_reference_families:4,actual_Torch_observations_required:1075,complete_reference_observation_files_required:2150,arithmetic_public_primary_calls:33,unary_public_primary_calls:76,scalar_public_primary_calls:462,comparison_reference_operations:504,comparison_public_primary_calls:1512,scalar_malformed_and_recovery_frames_additional:4,all4_use_same_final_client14:true,original_eight_operation_native_pipeline_unchanged:true,old_divrem183_reference_parent_not_executed:true,source_target_and_actual_oracle_versions_separate:true,target_version_equivalence_qualification:false,full_PyTorch_qualification:false}),"complete precise current finite scope remains separate from original8op and full qualification");

 const wf=await read(I.workflow),builder=await read(I.builder);
 need(Function(builder+";return buildExpandedWorkflow;")()(W,I.workflow_input)===wf,"whole exact workflow reconstructed from frozen input");
 const sparse=[],lines=wf.split("\n");
 for(let i=0;i<lines.length;i++)if(lines[i]==="          sparse-checkout: |"){const a=[];for(i++;i<lines.length&&lines[i].startsWith("            /");i++)a.push(lines[i].slice(13));i--;sparse.push(a);}
 const current=W.files.map(p=>p.path).concat([I.workflow_input.path,I.workflow.path]),retained=W.retained_files.map(p=>p.path);
 need(sparse.length===4&&same(sparse[0],current)&&same(sparse[1],retained)&&same(sparse[2],current)&&same(sparse[3],retained),"four exact sparse checkouts168/68/168/68");
 need(sparse.every(a=>new Set(a).size===a.length),"all sparse paths unique with no directory expansion");
 need(!wf.includes("runner.temp")&&!wf.includes("\n    env:")&&!wf.includes("\n    needs:"),"legal step contexts and independent per-job SOURCE");
 need(wf.split(I.workflow_input.sha256).length-1===4&&(wf.match(/--input-sha256 /g)||[]).length===4,"all four actual command input SHA arguments");
 need((wf.match(/\/usr\/bin\/python3\.12 -I -S -B/g)||[]).length===4,"four full actual isolated system interpreter commands");
 need(wf.includes("runs-on: ubuntu-24.04-arm")&&wf.includes("runs-on: ubuntu-24.04"),"declared ARM SOURCE and x86 native runners");
 const runBodies=wf.split("        run: |\n").slice(1).map(x=>x.split("\n      -")[0]);
 need(runBodies.length===6&&runBodies.every(x=>x.length<=21000),"all six real shell bodies bounded",runBodies.map(x=>x.length));
 need(wf.includes("timeout-minutes: 125")&&wf.includes("timeout-minutes: 350")&&wf.includes("timeout-minutes: 360"),"entire source and native parent budgets allow all original inner phases");
 const event=wf.slice(wf.indexOf("    paths:"),wf.indexOf("  workflow_dispatch:"));
 need(event.includes(I.workflow.path)&&event.includes("i64_expanded_native_v1/workflow-input.json")&&!event.includes("i64_incremental_native_v1"),"single new workflow isolated from frozen8op trigger");
 for(const mode of ["source","native"]){const rows=W.console.roles[mode];need(rows.length===(mode==="source"?40:137)&&new Set(rows.map(x=>x[0])).size===rows.length&&new Set(rows.map(x=>x[1])).size===rows.length,"complete unique original output roles "+mode);for(const row of rows)need(row.length===2&&row.every(x=>typeof x==="string")&&!row[1].startsWith("/")&&!row[1].split("/").includes(".."),"canonical fixed complete output role "+row[0],row);}
 for(const f of W.family_order)need(W.console.roles.native.some(r=>r[1]==="workers/"+f+"/native-return.json"),"entire original native return selected for bounded emission "+f);
 need(W.console.one_shared_budget_bytes===2097152,"unchanged original2MiB shared console budget");
 contains(emitter,"E.LIMIT == 2 * 1024 * 1024","fixed original total console limit");
 contains(emitter,"E.emit_complete_or_index(scope, tuple(roles), captured)","original complete-or-index console protocol");
 need(wf.includes("always() && steps.scope.outcome == 'success'")&&wf.includes(".expanded-i64-current/build")&&wf.includes("include-hidden-files: true"),"always archive complete scope and full current private build");
 const closure=await json(I.closure);
 need(same(closure.complete_current_files,W.files)&&same(closure.complete_retained_files,W.retained_files),"entire source closure and whole retained entries");
 need(same(closure.baseline,I.baseline),"entire original baseline facts bound");
 need(closure.declared_pins_outside_current_registry.length===91,"explicit retained71 and provenance20 pin roles");
 need(byPath.has("tests/rankn_i64_compare/reference.py"),"actual legacy source-reference dependency closed");
 const paths=[];
 for(const row of I.baseline.complete_current_path_readbacks.concat(I.baseline.new_input_and_workflow_readbacks)){
  const actual=await G.readPath(I.baseline.tree,row.pin.path);need(same(actual,row.entry),"actual original current tree entry "+row.pin.path);
  const own=row.pin.path.startsWith("continuation/i64_expanded_native_v1/")||row.pin.path===I.workflow.path;
  need(own?actual===null:!!actual&&actual.type==="blob"&&actual.mode==="100644"&&actual.sha===row.pin.blob_sha,"exact existing or fresh publication path "+row.pin.path);
  paths.push({pin:row.pin,entry:actual});
 }
 for(const row of I.baseline.complete_retained_path_readbacks){const actual=await G.readPath(W.retained_tree,row.pin.path);need(same(actual,row.entry)&&actual.sha===row.pin.blob_sha,"actual fixed retained tree entry "+row.pin.path);}
 need(paths.length===168&&paths.filter(x=>x.entry===null).length===6,"all168 current entries162existing6new");
 const manifest=await read(I.original_wheel_anchor.manifest);
 for(const p of [I.original_wheel_anchor.logical,...I.original_wheel_anchor.parts.map(r=>r.pin)])need(manifest.includes(p.blob_sha)&&manifest.includes(p.sha256),"whole physical wheel manifest binds exact input "+p.path);
 checks.sort((a,b)=>stable(a).localeCompare(stable(b)));whole.sort((a,b)=>a.pin.path.localeCompare(b.pin.path));
 return {schema:"heptatorch.i64-expanded-native.hosted-review.v1",status:"PASS_COMPLETE_EXPANDED_NATIVE_WORKFLOW_SOURCE_REVIEW_ONLY",check_count:checks.length,checks,complete_whole_inputs:whole,whole_input_count:whole.length,whole_input_bytes:whole.reduce((n,r)=>n+r.pin.bytes,0),current_source_population:{files:W.file_count,Python:W.python_count,bytes:W.full_file_bytes},complete_family_interfaces:familyRows,exact_sparse_checkout_populations:sparse.map(a=>a.length),complete_source_path_readback:paths,original_function_regions:13,complete_program_forward_inverse_routes:4,whole_original_native_return_file_retained:true,all_caps_unchanged:true,standalone_workflow_created:true,old_eight_operation_workflow_unchanged:true,actual_CPython:false,actual_Torch:false,actual_HIA:false,native_numeric_qualification:false,full_PyTorch_qualification:false};
}
