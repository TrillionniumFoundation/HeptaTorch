function createR8PermuteUnitRebase(U,T){
 const enc=x=>JSON.stringify(x,null,2)+"\n",cp=x=>JSON.parse(JSON.stringify(x));
 const same=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]),equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function run(I,read,capture){
  const checks=[],inputs=[],need=(v,m)=>{if(!v)throw Error("R8 permute rebase: "+m);checks.push(m);};
  function take(p,label){const raw=read(p);need(typeof raw==="string"&&same(U.identity(raw),p),"whole "+label);inputs.push({role:label,pin:p});return raw;}
  need(I.schema==="heptatorch.f64-permute-r8.unit-rebase-input.v1","fixed R8 rebase input");
  const sraw=take(I.source,"actual R8 SOURCE"),S=JSON.parse(sraw),araw=take(I.frozen_component,"frozen six-function component"),A=JSON.parse(araw);
  need(I.source_publication_commit==="5ed9b67544dba89ad9e84d7308ac5750a7c52e80"&&I.source.blob_sha==="3f590e93b667c47751d19983aad122422598276c","real R8 publication and source");
  const frozen=JSON.parse(take(I.frozen_return,"complete frozen R5 replay")),manifest=JSON.parse(take(I.frozen_manifest,"complete frozen physical manifest"));
  need(frozen.all19_whole_outputs_equal===true&&frozen.actual_native===false&&manifest.actual_native===false,"frozen candidate carries no actual native qualification");
  need(A.schema==="heptatorch.native-permute.complete-function-component.v1"&&A.source_only===true&&A.complete_additions.length===0&&A.moves.length===0&&A.public_opcode===116,"original bounded existing opcode/no new functions");
  const names=["f64permview_source_v1","f64permview_valid_v1","f64permview_relation_v1","f64permview_accumulate_v1","sd_permute_tensor","to_command"];
  need(equal(A.complete_replacements.map(x=>x.name),names),"exact six original function replacements");
  need(equal(I.units,S.complete_units)&&I.units.length===64,"all64 exact current R8 unit records");
  const allRaw={};for(const p of I.units)allRaw[p.name]=take(p,"current unit "+p.name);
  const homeNames=["main_callforward_3908_v1_41","main_callforward_3908_v1_54","main_callforward_3908_v1_55"],old={},parsed={},currentPins={};
  for(const name of homeNames){old[name]=allRaw[name];parsed[name]=T.parse(old[name]);currentPins[name]=I.units.find(p=>p.name===name);}
  const providerPin=I.units.find(p=>p.name==="main_callforward_3908_v1_08"),providerRaw=allRaw[providerPin.name],provider=T.parse(providerRaw);
  const P=JSON.parse(take(I.parameter_component,"complete Parameter component")),V=JSON.parse(take(I.audit_component,"complete R8 audit component"));
  need(same(I.parameter_component,S.parameter_reply_component)&&same(I.audit_component,S.view_audit_scratch_component),"exact preserved R7 and R8 components");
  const changed={},normalized=[],headers={};let callDelta=0,instructionDelta=0;
  for(const p of [...Object.values(parsed),provider])for(const r of p.rows){if(headers[r.name])need(equal(headers[r.name],r.ABI),"same complete ABI "+r.name);headers[r.name]=r.ABI;}
  for(const r of A.complete_replacements){
   const matches=homeNames.flatMap(home=>parsed[home].rows.filter(x=>!x.external&&x.name===r.name).map(row=>({home,row})));
   need(matches.length===1,"one current provider for authored function "+r.name);const {home,row}=matches[0],before=old[home].slice(row.offset,row.end);
   need(before===r.complete_before&&same(U.identity(before),r.before)&&same(U.identity(r.complete_after),r.after),"entire unchanged frozen before and exact after "+r.name);
   const q=T.parse("hia-asm.v1 hepta.hia.program.v8 permute_after\n"+r.complete_after,false).rows[0];
   need(q.name===r.name&&equal(q.ABI,row.ABI)&&q.header.trimEnd()===r.abi,"original exact function ABI "+r.name);
   let text=before;const edits=[];
   for(const e of r.unique_literal_edits){need(text.split(e.before).length===2,"unique authored literal "+r.name);const offset=text.indexOf(e.before);text=text.replace(e.before,e.after);edits.push({offset,before:e.before,after:e.after});}
   need(text===r.complete_after,"whole authored forward "+r.name);
   for(const e of edits.slice().reverse()){need(text.slice(e.offset,e.offset+e.after.length)===e.after,"exact inverse fragment "+r.name);text=text.slice(0,e.offset)+e.before+text.slice(e.offset+e.after.length);}
   need(text===before,"whole authored inverse "+r.name);changed[r.name]={original:r,home,before,after:r.complete_after,row,q,edits};
   normalized.push(...edits.map(e=>({name:r.name,...e})));callDelta+=q.calls.length-row.calls.length;instructionDelta+=q.instructions-row.instructions;
  }
  need(normalized.length===13,"exact thirteen authored semantic edits");
  const required=A.required_external_declarations;need(required.length===1&&required[0].function==="f64stridedview_unique_v1"&&required[0].previously_declared===false,"one existing helper import");
  const providerRow=provider.rows.find(r=>!r.external&&r.name===required[0].function);
  need(providerRow&&provider.exports.includes(providerRow.name)&&providerRaw.slice(providerRow.offset,providerRow.end)===required[0].complete_provider&&same(U.identity(required[0].complete_provider),required[0].provider_body),"entire existing helper provider");
  need(same(providerPin,required[0].provider_unit),"same current and frozen helper unit");
  const SSA=Function(take(I.SSA,"original full SSA reviewer")+";return createF64ViewCloneSSAReviewer")()(U),ssa=SSA.run(Object.fromEntries(names.map(n=>[n,changed[n].after])),headers);
  need(ssa.functions===6&&ssa.actual_native===false,"all six complete bodies typed and local SSA checked");
  capture("complete-six-function-SSA",enc(ssa));
  const outputs=[],inverse=[],functionRows=[],allAdded=[];
  for(const home of homeNames){
   const p=parsed[home],defs=p.rows.filter(r=>!r.external),oldOrder=defs.map(r=>r.name),local=new Set(oldOrder),imports=new Set(p.rows.filter(r=>r.external).map(r=>r.name)),bodyMap=Object.fromEntries(defs.map(r=>[r.name,changed[r.name]?.after||old[home].slice(r.offset,r.end)]));
   const calls=defs.flatMap(r=>(changed[r.name]?.q||r).calls),needed=[...new Set(calls)].filter(n=>!local.has(n)&&!imports.has(n)).sort(),added=[];
   for(const name of needed){need(home==="main_callforward_3908_v1_54"&&name===required[0].function,"only required helper is newly imported");const declaration=providerRow.header.replace(/entry\([^)]*\)\n$/,"external()\n");need(declaration.trimEnd()===required[0].abi,"exact helper declaration ABI");added.push(declaration);allAdded.push({consumer:home,provider:providerPin.name,name,declaration});}
   const busy=new Set(),done=new Set(),order=[];
   function visit(name){if(done.has(name))return;need(!busy.has(name),"acyclic current local body "+home+"/"+name);busy.add(name);for(const n of(changed[name]?.q||defs.find(r=>r.name===name)).calls)if(local.has(n))visit(n);busy.delete(name);done.add(name);order.push(name);}
   for(const name of oldOrder)visit(name);
   need(order.length===oldOrder.length&&new Set(order).size===oldOrder.length,"complete affected-unit topological order");
   const raw=old[home].slice(0,p.first_body_offset)+added.join("")+order.map(n=>bodyMap[n]).join(""),after=T.parse(raw);
   need(equal(after.exports,p.exports)&&after.rows.length<=256&&after.blocks<=2560&&after.instructions<=8192&&raw.length<=1048576,"all original exports and compiler hard caps "+home);
   const afterDefs=after.rows.filter(r=>!r.external),afterMap=Object.fromEntries(afterDefs.map(r=>[r.name,raw.slice(r.offset,r.end)]));
   for(const r of defs){const q=afterDefs.find(x=>x.name===r.name);need(q&&equal(q.ABI,r.ABI)&&afterMap[r.name]===bodyMap[r.name],"entire expected body and ABI "+home+"/"+r.name);functionRows.push({unit:home,name:r.name,before:r.identity,after:q.identity,classification:changed[r.name]?"EXACT_FROZEN_REPLACEMENT":"WHOLE_R8_BODY_UNCHANGED"});}
   for(const n of names)if(changed[n].home===home)afterMap[n]=changed[n].before;
   const restored=old[home].slice(0,p.first_body_offset)+oldOrder.map(n=>afterMap[n]).join("");
   need(restored===old[home],"entire actual R8 unit restored "+home);
   const candidate={name:home,path:I.output_prefix+"units/"+home+".hepta",...U.identity(raw)};
   const row={name:home,before:currentPins[home],candidate,canonical_target:"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/"+home+".hepta",definitions:afterDefs.length,signatures:after.rows.length,blocks:after.blocks,instructions:after.instructions,all_calls:after.calls,external_calls:after.external_calls};
   outputs.push({...row,raw});inverse.push({name:home,before:currentPins[home],after:candidate,old_complete_envelope:old[home].slice(0,p.first_body_offset),old_definition_order:oldOrder,new_definition_order:order,complete_added_declarations:added,whole_inverse_equal:true});
   capture("unit:"+home,raw);
  }
  need(allAdded.length===1,"one added external declaration overall");
  const parameter=P.complete_replacements[0],unit54=outputs.find(x=>x.name==="main_callforward_3908_v1_54"),old54=old[unit54.name];
  need(P.complete_replacements.length===1&&parameter.name==="leaf_requires_grad"&&old54.split(parameter.complete_after).length===2&&unit54.raw.split(parameter.complete_after).length===2,"entire R7 Parameter reply preserved once");
  const frozen54=take(I.frozen_unit54,"complete frozen permute unit54"),original54=take(I.original_unit54,"complete original unit54");
  need(original54.split(parameter.complete_before).length===2&&original54.replace(parameter.complete_before,parameter.complete_after)===old54,"entire R8 unit54 is exact original plus Parameter correction");
  need(frozen54.split(parameter.complete_before).length===2&&frozen54.replace(parameter.complete_before,parameter.complete_after)===unit54.raw,"whole unit54 commutes: Parameter then permute equals permute then Parameter");
  for(const output of outputs.filter(x=>x.name!==unit54.name)){
   const row=frozen.complete_current_R5_unit_inverse.find(x=>x.name===output.name);
   need(row&&same(U.identity(output.raw),row.after),"complete frozen unchanged-base afterimage "+output.name);
  }
  const auditUnit=I.units.find(x=>x.name==="main_callforward_3908_v1_53"),audit=V.complete_replacements[0];
  need(audit.name==="halfclone2806_global_dtype_audit"&&allRaw[auditUnit.name].split(audit.complete_after).length===2&&!outputs.some(x=>x.name===auditUnit.name),"entire R8 audit body/unit preserved");
  const rebased=cp(A);rebased.parent_source={role:"source",path:I.source.path,...U.identity(sraw)};rebased.parent_source_publication=I.source_publication_commit;
  for(const r of rebased.complete_replacements){const c=changed[r.name],pin=currentPins[c.home];for(const k of ["path","blob_sha","bytes","sha256"])r.placement[k]=pin[k];r.before.start=c.row.offset;r.before.end=c.row.end;}
  for(const r of rebased.required_external_declarations)for(const k of ["path","blob_sha","bytes","sha256"])r.consumer_unit[k]=currentPins[unit54.name][k];
  rebased.R8_rebase={schema:"heptatorch.native-permute.r8-source-rebase.v1",original_frozen_component:I.frozen_component,original_frozen_replay:I.frozen_return,parent_source:I.source,parent_source_publication:I.source_publication_commit,Parameter_component:I.parameter_component,audit_component:I.audit_component,whole_Parameter_function_preserved:true,whole_audit_unit_preserved:true,unit54_two_orders_whole_equal:true,semantic_after_bodies_and_literal_edits_unchanged:true};
  for(let i=0;i<names.length;i++){const a=A.complete_replacements[i],b=rebased.complete_replacements[i];need(a.complete_before===b.complete_before&&a.complete_after===b.complete_after&&equal(a.unique_literal_edits,b.unique_literal_edits)&&a.abi===b.abi,"all frozen semantics and ABI retained "+names[i]);}
  const componentRaw=enc(rebased);capture("rebased-component",componentRaw);capture("complete-unit-inverse",enc(inverse));capture("complete-affected-function-correspondence",enc(functionRows));capture("complete-normalized-edits",enc(normalized));
  const candidateUnits=S.complete_units.map(p=>{const o=outputs.find(x=>x.name===p.name);return o?{...p,path:o.candidate.path,blob_sha:o.candidate.blob_sha,bytes:o.candidate.bytes,sha256:o.candidate.sha256}:p;});
  need(candidateUnits.filter((p,i)=>!equal(p,S.complete_units[i])).length===3,"exact3 changed current unit records and61 preserved");
  return {schema:"heptatorch.f64-permute-r8.unit-rebase-result.v1",status:"PASS_COMPLETE_R8_UNIT_REBASE_SOURCE_ONLY",checks:checks.length,complete_checks:checks,complete_inputs:inputs,source_base:I.source,source_publication_commit:I.source_publication_commit,
   component:{path:I.output_prefix+"rebased-function-component.json",...U.identity(componentRaw)},changed_units:outputs.map(({raw,...rest})=>rest),candidate_unit_roster:candidateUnits,
   complete_unit_inverse:U.identity(enc(inverse)),complete_function_correspondence:U.identity(enc(functionRows)),complete_normalized_edits:U.identity(enc(normalized)),complete_six_function_SSA:U.identity(enc(ssa)),SSA_checks:ssa.checks,
   authored_replacements:6,authored_literal_edits:13,new_definitions:0,new_moves:0,added_external_declarations:allAdded,body_call_delta:callDelta,body_instruction_delta:instructionDelta,
   cumulative_inverse:{replacements:S.complete_inverse_layers.current_to4005_scalar.replacements+6,exact_edits:S.complete_inverse_layers.current_to4005_scalar.exact_edits+13,additions:0,moves:7},
   Parameter_preserved:true,Parameter_permute_unit54_orders_whole_equal:true,R8_audit_preserved:true,whole_units_preserved:61,
   full64_graph_rerun:false,new_SOURCE_contract_created:false,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,actual_ELF_qualification:false,refs_written:false};
 }
 return {run};
}
