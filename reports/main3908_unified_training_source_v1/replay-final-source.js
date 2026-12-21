function createUnifiedTrainingFinalSourceReplay(U) {
 "use strict";
 const same=(a,b)=>a&&b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const two=p=>({bytes:p.bytes,sha256:p.sha256});
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 async function replay(I,readSource,capture) {
  if(typeof readSource!=="function"||typeof capture!=="function")throw Error("complete source reader and before-equality capture required");
  const checks=[],reads=[],raws={};
  const need=(ok,label)=>{checks.push({label,pass:!!ok});if(!ok)throw Error(label);};
  async function read(pin,label) {
   const row={label,pin,completed:false};reads.push(row);
   const raw=await readSource(pin);need(typeof raw==="string","whole string "+label);
   row.observed=U.identity(raw);need(same(row.observed,pin),"complete SHA/Git/bytes "+label);
   row.completed=true;return raw;
  }
  try {
   need(I.schema==="heptatorch.unified3960.final-source-replay-input.v1","one final SOURCE input");
   for(const row of I.sources){need(!Object.hasOwn(raws,row.role),"unique fixed role "+row.role);raws[row.role]=await read(row.pin,row.role);}
   const J=role=>JSON.parse(raws[role]),pin=role=>I.sources.find(r=>r.role===role).pin;
   const reconstructions=[];
   function whole(row,label){need(typeof row.complete_text==="string"&&same(U.identity(row.complete_text),row),"whole inverse text "+label);return row.complete_text;}
   function literal(ledger,target,label) {
    let value=whole(ledger.before,label+"/before");const after=whole(ledger.after,label+"/after");
    for(const [i,e]of ledger.complete_edits.entries()){need(value.slice(e.offset,e.offset+e.before.length)===e.before,label+"/forward/"+i);value=value.slice(0,e.offset)+e.after+value.slice(e.offset+e.before.length);}
    need(value===after&&value===target,label+"/whole-forward");
    for(const [i,e]of ledger.complete_edits.slice().reverse().entries()){need(value.slice(e.offset,e.offset+e.after.length)===e.after,label+"/reverse/"+i);value=value.slice(0,e.offset)+e.before+value.slice(e.offset+e.after.length);}
    need(value===ledger.before.complete_text,label+"/whole-reverse");
    reconstructions.push({label,before:U.identity(value),after:U.identity(after),edits:ledger.complete_edits.length,whole_inverse:true});
   }
   const S=J("source_contract"),N=J("native_contract"),P=J("production_roster"),F=J("interface_map");
   need(S.schema==="heptatorch.unified-training3960.source-contract.v1"&&S.profile==="main3908-unified-training-headroom-v1","new SOURCE schema/profile");
   need(N.schema==="heptatorch.main3908.unified-training-native.v1"&&N.profile==="main3908-unified-training-v1","new native schema/profile");
   need(equal(S.source,N.candidate_source)&&equal(S.source,F.source),"one whole image source");
   need(S.source.bytes===13070319&&S.source.sha256==="611b4dbf98bfe91db3c6cf91607b2b8c25431b058cef689564eb57a293002dea","exact current3960 aggregate");
   need(S.native_execution_enabled===false&&S.native_image===null&&N.native_execution_enabled===false&&N.actual_source_qualification===null&&N.actual_native_image===null&&N.native_qualification===null,"source-only disabled/null boundary");
   need(equal(S.complete_counts,{core_functions:3960,native_definitions:3988,global_exports:3971,all_calls:44405,external_calls:31812,objects:64,changed_units:58,whole_unchanged_units:6}),"complete own3960 population");
   need(equal(S.qualification_only_counts,{core_functions:3960,native_definitions:3989,global_exports:3972,all_calls:44413,external_calls:31819,objects:64}),"separate complete probe population");
   need(equal(S.packing_strategy,N.packing_strategy)&&equal(N.packing_limits,{functions:256,blocks:2560,instructions:8192}),"new whole-function strategy at every consumer");
   need(equal(S.packing_strategy.legacy_heuristic,{functions:65,blocks:1000,instructions:3600,applies_to_this_strategy:false,legacy_profiles_unchanged:true}),"legacy heuristic preserved but inapplicable to new strategy");
   need(equal(S.limits,{strict_external_calls:32768,source_bytes:1048576,object_bytes:1048576,compiler_functions:256,compiler_signatures:256,compiler_blocks:2560,compiler_blocks_per_function:256,compiler_instructions:8192,parameters:16,results:3,objects:64,request_bytes:1048576,response_bytes:1048576,stack_path_bytes:8384512,stack_bytes:8388608,stack_reserve_bytes:4096}),"all real compiler/runtime hard limits unchanged");
   need(same(N.source_contract,pin("source_contract"))&&same(N.source_checker,pin("source_checker")),"native fixed SOURCE contract/checker");
   for(const [name,p]of Object.entries(N.local_inputs))need(same(p,pin("native/"+name)),"complete native local identity "+name);
   for(const [name,p]of Object.entries(N.reference_inputs)){const file=p.path.split("/").at(-1);need(p.path==="tools/current_runtime/main3908_unified_training_native_v1/"+file&&same(p,N.local_inputs[file]),"complete reference script/runner path "+name);}
   need(same(F.native_contract,pin("native_contract"))&&same(F.source_contract,pin("source_contract"))&&same(F.source_checker,pin("source_checker")),"frontend exact frozen interface");
   for(const row of F.native_files)need(same(row,pin(row.name==="contract.json"?"native_contract":"native/"+row.name)),"all frontend native files "+row.name);
   const NL=J("native_inverse");
   need(NL.complete_sources.length===14&&NL.total_literal_edits===67,"all14 complete native source inverses");
   for(const row of NL.complete_sources)literal(row,raws["native/"+row.name],"native/"+row.name);
   const NC=J("native_contract_inverse");
   whole(NC.before,"native contract before");whole(NC.after,"native contract after");
   need(NC.after.complete_text===raws.native_contract,"entire native contract after");
   let nc=JSON.parse(NC.before.complete_text);
   for(const e of NC.complete_field_edits){need(Object.hasOwn(nc,e.key)===e.had_before&&equal(nc[e.key]??null,e.before),"native contract field before "+e.key);nc[e.key]=e.after;}
   need(JSON.stringify(nc,null,2)+"\n"===raws.native_contract,"whole native contract forward");
   for(const e of NC.complete_field_edits.slice().reverse()){need(equal(nc[e.key],e.after),"native contract field after "+e.key);if(e.had_before)nc[e.key]=e.before;else delete nc[e.key];}
   need(JSON.stringify(nc,null,2)+"\n"===NC.before.complete_text,"whole native contract reverse");
   need(equal(N.regression_population,nc.regression_population)&&equal(N.tools,nc.tools)&&equal(N.original_source_object_stack_limits,nc.original_source_object_stack_limits)&&equal(N.explicit_existing_image16_profile,nc.explicit_existing_image16_profile),"all original regression/tool/compiler/object/image/stack controls");
   const SC=J("source_contract_inverse"),edit=SC.complete_literal_edit;
   whole(SC.before,"SOURCE contract before");whole(SC.after,"SOURCE contract after");
   need(edit.prefix+edit.before+edit.suffix===SC.before.complete_text&&edit.prefix+edit.after+edit.suffix===raws.source_contract&&SC.after.complete_text===raws.source_contract,"entire SOURCE contract exact forward/reverse");
   const SL=J("source_checker_inverse");literal({before:SL.before,after:SL.after,complete_edits:SL.edits},raws.source_checker,"whole SOURCE checker");
   const TL=J("typed_calls_inverse");let tv=TL.before;const te=TL.edits.map(e=>{const offset=tv.indexOf(e.before);need(offset>=0&&tv.indexOf(e.before,offset+e.before.length)<0,"unique typed-call edit");tv=tv.slice(0,offset)+e.after+tv.slice(offset+e.before.length);return {...e,offset};});literal({before:{...TL.before_pin,complete_text:TL.before},after:{...TL.after_pin,complete_text:TL.after},complete_edits:te},raws.typed_calls,"complete scoped typed calls");
   literal(J("workflow_inverse"),raws.workflow,"new SOURCE workflow");
   const PM=J("plan_manifest");let planRaw="",offset=0;
   need(PM.ordered_parts.length===6,"six bounded complete plan pieces");
   for(const [i,row]of PM.ordered_parts.entries()){const text=raws["plan/"+i];need(row.ordinal===i&&row.offset===offset&&same(row,pin("plan/"+i))&&row.bytes<=750000,"exact plan piece "+i);planRaw+=text;offset+=row.bytes;}
   need(same(U.identity(planRaw),PM.logical_output),"whole plan reconstructed without aggregate GET");
   const plan=JSON.parse(planRaw),manifest=J("manifest"),model=J("semantic_model");
   need(equal(plan.source,S.source)&&plan.complete_function_count===3960&&plan.total_native_defined_functions===3988&&plan.total_call_sites===44405&&plan.predicted_external_call_sites===31812&&plan.global_exports===3971,"complete plan population");
   need(plan.unit_roster.length===64&&plan.whole_original_aggregate_definition_order.length===3940&&plan.whole_current_aggregate_definition_order.length===3960&&plan.whole_current_topological_function_order.length===3960,"complete plan orders");
   need(equal(plan.strategy,S.packing_strategy)&&equal(plan.qualification_graph,{all_calls:44413,external_calls:31819,strict_limit:32768}),"complete plan independent strategy and probe");
   need(manifest.name===S.profile&&manifest.runtime.functions===3960&&manifest.runtime.sha256===S.source.sha256&&manifest.units.length===64,"exact builder manifest");
   const sums={functions:0,all_calls:0,external_calls:0},max={functions:0,signatures:0,blocks:0,instructions:0,source_bytes:0,function_blocks:0};
   for(let i=0;i<64;i++){const row=plan.unit_roster[i],unit=S.complete_units[i],entry=manifest.units[i];
    need(row.name===unit.name&&row.name===entry.name&&unit.path==="tools/current_runtime/main3908_unified_f64_headroom_v1/"+row.path&&entry.path===row.path&&entry.sha256===unit.sha256&&equal(row.source,two(unit)),"complete unit metadata association "+i);
    need(row.functions<=256&&row.signatures<=256&&row.blocks<=2560&&row.instructions<=8192&&row.maximum_function_blocks<=256&&unit.bytes<=1048576,"all unchanged real hard bounds "+i);
    need(row.complete_defined_function_order.length===row.functions&&Object.keys(row.imports).length+row.functions===row.signatures,"complete signature population "+i);
    sums.functions+=row.functions;sums.all_calls+=row.all_calls;sums.external_calls+=row.external_calls;
    for(const k of ["functions","signatures","blocks","instructions"])max[k]=Math.max(max[k],row[k]);
    max.source_bytes=Math.max(max.source_bytes,unit.bytes);max.function_blocks=Math.max(max.function_blocks,row.maximum_function_blocks);
   }
   need(equal(sums,{functions:3988,all_calls:44405,external_calls:31812}),"all64 plan census");
   need(equal(max,{functions:183,signatures:256,blocks:2185,instructions:8019,source_bytes:551647,function_blocks:256}),"actual new maxima explicitly exceed old heuristic but preserve true caps");
   need(Object.keys(plan.complete_provider_ABIs).length===3971&&Object.keys(plan.placements).length===3960,"whole provider and placement maps");
   need(equal(model.source,S.source)&&model.changed_original.length===25&&model.new_functions.length===20&&Object.keys(model.functions).length===45,"all25 semantic changes and20 additions");
   for(const [name,row]of Object.entries(model.functions)){
    need(equal(two(U.identity(row.body)),row.identity),"whole declared semantic body "+name);
    if(model.changed_original.includes(name)){const e=row.complete_literal_edit;need(equal(two(U.identity(row.complete_before)),row.before_identity)&&e.offset===e.prefix.length&&e.prefix+e.before+e.suffix===row.complete_before&&e.prefix+e.after+e.suffix===row.body,"complete semantic literal inverse "+name);}
    else need(model.new_functions.includes(name)&&row.complete_before===null,"declared new function "+name);
   }
   need(P.files===114&&P.rows.length===114&&new Set(P.rows.map(r=>r.path)).size===114,"114 unique physical production paths");
   const prod=new Map(P.rows.map(r=>[r.path,r])),oldPub=new Map(J("published_intent").complete_files.map(r=>[r.path,r]));
   let reused=0;
   for(const row of P.rows){need(/^[a-f0-9]{40}$/.test(row.blob_sha)&&row.bytes>0&&/^[a-f0-9]{64}$/.test(row.sha256),"complete production pin "+row.path);if(row.before){need(same(row,row.before)&&same(row,oldPub.get(row.path))&&row.already_published_identical_at==="d9b366b2e3e14c6db4710030c27ae385fefd6ceb","published exact SOURCE body "+row.path);reused++;}}
   need(reused===82&&P.new_expected_paths===32,"82 already-published/32 new production paths");
   for(const row of [...S.complete_units,...S.aggregate_parts])need(same(prod.get(row.path),row),"all HIA physical production entries "+row.path);
   for(const row of PM.ordered_parts)need(same(prod.get("tools/current_runtime/main3908_unified_f64_headroom_v1/"+row.path),row),"all physical plan entries "+row.ordinal);
   for(const row of I.sources)if(row.production_path)need(same(prod.get(row.production_path),row.pin),"all finite current consumer production entries "+row.role);
   const expectedEdits={"build.py":23,"cases.json":0,"common.py":4,"elf.py":0,"native_gate.py":4,"observer.py":1,"owned_entry.py":3,"portable.py":0,"prepare.py":27,"probe.hepta":0,"public.py":0,"run.py":2,"state_copy_join.py":2,"state_copy_reference.py":1};
   for(const row of NL.complete_sources)need(row.complete_edits.length===expectedEdits[row.name],"exact bounded native change scope "+row.name);
   for(const name of ["cases.json","elf.py","portable.py","probe.hepta","public.py"]){const row=NL.complete_sources.find(r=>r.name===name);need(row.before.complete_text===raws["native/"+name],"unchanged complete numeric/tool/Owner input "+name);}
   const source=raws.source_checker,prep=raws["native/prepare.py"],build=raws["native/build.py"],gate=raws["native/native_gate.py"];
   for(const text of ['"heptatorch.unified3960.actual-python-source.v1"','"PASS_COMPLETE3960_SOURCE_ONLY"'])need(source.includes(text)&&prep.includes(text)&&build.includes(text),"actual SOURCE report interface "+text);
   for(const text of ['"heptatorch.unified3960.native-source-preparation.v1"','"PASS_COMPLETE3960_NATIVE_SOURCE_PREPARATION_ONLY"'])need(prep.includes(text)&&build.includes(text),"actual preparation interface "+text);
   need(build.includes('"PASS_UNIFIED3960_TWO_COLD_AND_OWNED_ENTRY_PREPARATION"')&&gate.includes('"PASS_UNIFIED3960_TWO_COLD_AND_OWNED_ENTRY_PREPARATION"'),"whole build-to-gate status");
   need(gate.includes('"heptatorch.unified3960.lowlevel-actual-gate.v1"')&&gate.includes('"PASS_UNIFIED3960_LOWLEVEL_NATIVE_GATE_ONLY"'),"final same-image native report interface");
   need(source.includes('all_calls=44405,external_calls=31812')&&source.includes('all_calls=44413,external_calls=31819'),"SOURCE main/probe actual full graphs");
   need(prep.includes('spec["packing_limits"], 32768')&&prep.split('spec["packing_limits"], 32768').length===3,"both original Q gates receive exact new strategy");
   need(build.includes('== 31812 < 32768')&&build.includes('== 31819 < 32768')&&build.includes('== 65,')&&build.includes('actual_cold_processes=130'),"all actual ELF/strict call/two-cold process predicates");
   need(build.includes('<= 8384512')&&build.includes('<= 8388608')&&build.includes('== 4096')&&build.includes('<= 16777216'),"original actual stack and image16 bounds");
   need(gate.includes('== "PASS_STATE_COPY_NATIVE55_ONLY"')&&gate.includes('== "PASS_STATE_COPY_ORIGINAL_OWNED_ENTRY17_ONLY"')&&gate.includes('== "PASS_STATE_COPY_NATIVE_AND_PINNED_REFERENCE_SUBSET_ONLY"'),"all unchanged native and reference result populations");
   need(Object.keys(S.owners_probe).length===2&&equal(S.owners_probe,N.owners_probe)&&source.includes('identity(joint) == C["owners_probe"]')&&prep.includes('C.identity(joint) == spec["owners_probe"]'),"two-field whole identity versus full separate storage pin");
   const stale=[];
   for(const role of ["source_checker","native/common.py","native/prepare.py","native/build.py","native/native_gate.py"]){const raw=raws[role];for(const re of [/parsed\["functions"\]\s*<=\s*65/g,/parsed\["blocks"\]\s*<=\s*1000/g,/parsed\["instructions"\]\s*<=\s*3600/g])for(const m of raw.matchAll(re))stale.push({role,offset:m.index,text:m[0]});}
   need(stale.length===0,"no stale actual old packing guards in new consumption chain");
   const cc=raws.consumer_checker;
   need(cc.includes('compile(tree,str(NATIVE / name),"exec",dont_inherit=True,optimize=0)')&&cc.includes('inputs.module(NATIVE / name')&&cc.includes('len(rows) == 12'),"future actual12 CPython consumer compile/import gate");
   need(cc.includes('ast.Expression(selected[0].args[0])')&&cc.includes('len(controls) == 12 and len(rejected) == 4')&&cc.includes('reader.calls == 0')&&cc.includes('modules["build.py"].source_admission(value,output,reader)'),"future actual predicate12 and disabled-entry4 finite controls");
   const wf=raws.workflow;
   need((wf.match(/^      - name:/gm)||[]).length===3&&wf.includes("permissions:\n  contents: read")&&wf.includes("persist-credentials: false")&&wf.includes("if: always()"),"three read-only SOURCE steps and complete failure artifact");
   need(wf.includes("python3.12 -I -S -B tools/current_runtime/main3908_unified_f64_headroom_v1/check_source.py")&&wf.includes("python3.12 -I -S -B tools/current_runtime/main3908_unified_f64_headroom_v1/check_consumers.py")&&!wf.includes("native_gate.py"),"SOURCE CI invokes complete gates without actual native activation");
   need(Object.values(N.qualification).every(v=>v===false||v===null)&&Object.values(N.scope).every(v=>v===false),"no actual or public qualification in template");
   const result={schema:"heptatorch.unified3960.final-source-interface-review.v1",status:"PASS_COMPLETE_SOURCE_INTERFACE_ONLY",source:S.source,production_roster:pin("production_roster"),complete_source_reads:reads.slice(),complete_source_reconstructions:reconstructions,complete_main_counts:S.complete_counts,complete_probe_counts:S.qualification_only_counts,complete_actual_plan_maxima:max,packing_strategy:S.packing_strategy,whole_plan_identity:PM.logical_output,complete_native_interface:pin("interface_map"),original_regression_population:N.regression_population,source_checks:checks,checks:checks.length,scope:{own_SOURCE_and_native_consumer_interfaces:true,complete_literal_inverses:true,new_packing_strategy:true,full_HIA_graph_reexecuted_here:false,actual_CPython:false,actual_native:false,actual_Torch:false,actual_image:null,old_image_qualification_transferred:false}};
   const raw=JSON.stringify(result,null,2)+"\n";await capture("complete-source-result-before-equality",raw);
   let expected_whole_equal=null;
   if(I.expected_result){const expected=await read(I.expected_result,"expected complete result");expected_whole_equal=raw===expected;if(!expected_whole_equal)throw Error("complete generated source result differs");}
   return {complete_result_identity:U.identity(raw),complete_result_raw:raw,complete_read_roster:reads,expected_whole_equal};
  } catch(error) {
   await capture("complete-source-failure-before-rethrow",{complete_read_roster:reads,complete_checks:checks,original_error:error,error_type:error===null?"null":typeof error,name:error&&error.name,message:error&&error.message,stack:error&&error.stack});
   throw error;
  }
 }
 return {replay};
}
