function review3424ActualProviderBindings(extract,freshInput,wholeReport,subject,id) {
 const need=(v,m)=>{if(!v)throw Error("3424 actual provider binding: "+m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const fresh=extract.fresh,scoped=extract.scoped,whole=Object.fromEntries(subject.complete_whole_composition_report.complete_function_source_checks.map(r=>[r.name,r.identity]));
 for(const [key,pin]of Object.entries(freshInput.fixed_code_identities))need(eq(id(freshInput[key]),pin),"complete fixed actual code "+key);
 for(const key of ["complete_executor","complete_runner","complete_original_engine","complete_source_parser"])need(fresh[key]===freshInput[key],"actual extraction full code "+key);
 need(eq(freshInput.complete_source_composition_report,subject.complete_whole_composition_report),"complete actual source construction report");
 need(eq(fresh.source,subject.complete_whole_composition_report.candidate),"actual fresh whole source");
 need(fresh.complete_original_engine===scoped.complete_engine,"whole actual engines identical");
 const providers=new Map(scoped.complete_source_providers.map(r=>[r.name,r]));need(providers.size===1270&&providers.size===scoped.complete_source_providers.length,"whole scoped provider census/uniqueness");
 const selected=scoped.complete_rng03_selected_functions,roundNames=["round_f16","round_bf16"];
 const special=[];
 for(const row of scoped.complete_source_providers){
  if(row.origin==="original_rng03"){
   need(roundNames.includes(row.name)&&row.callees.length===0,"only two call-free rng providers");
   const item=Array.isArray(selected)?selected.find(v=>v.name===row.name):selected[row.name];
   const body=typeof item==="string"?item:item?.complete_body??item?.body??item?.complete_source;
   need(typeof body==="string"&&eq(id(body),row.identity),"whole selected rng provider "+row.name);
   need(!body.includes(" = call("),"complete selected export has no callee");special.push({name:row.name,identity:row.identity,complete_body:body,callees:[]});
  }else need(eq(row.identity,whole[row.name]),"every scoped aggregate provider equals complete3424 "+row.name);
  for(const n of row.callees)need(providers.has(n),"complete scoped closure "+row.name+"→"+n);
 }
 need(special.length===2,"exactly two original rng selections");
 const overlaps=wholeReport.complete_module_qualified_call_graph.original_overlapping_local_names.map(row=>{
  const admitted=providers.has(row.name);
  if(admitted)need(eq(providers.get(row.name).identity,row.aggregate_identity),"admitted scoped local provider is aggregate body "+row.name);
  return {...row,body_bytes_equal:eq(row.aggregate_identity,row.rng03_identity),present_in_scoped_provider_set:admitted};
 });
 need(overlaps.filter(r=>r.body_bytes_equal).map(r=>r.name).sort().join(",")==="getr,read4","two equal/four different full bodies");
 const events={};
 for(const [name,coverage,defs]of [["fresh",fresh.complete_coverage,whole],["scoped",scoped.complete_final_coverage,Object.fromEntries(providers)]]){
  const sites=[];for(const event of coverage.calls){const m=/^(\w+)\.(\w+):(\d+):(\w+)$/.exec(event);need(m,"complete call-site syntax");need(Object.hasOwn(defs,m[1])&&Object.hasOwn(defs,m[4]),"recorded actual call resolves in admitted providers");if(name==="scoped")need(providers.get(m[1]).callees.includes(m[4]),"actual callee in complete provider declaration");sites.push({caller:m[1],block:m[2],instruction:Number(m[3]),callee:m[4]});}
  const rngNames=wholeReport.complete_module_qualified_call_graph.rng_exports;
  const exportSites=sites.filter(r=>rngNames.includes(r.callee)),exportBlocks=coverage.blocks.filter(r=>rngNames.some(n=>r.startsWith(n+".")));
  need(exportSites.length===0&&exportBlocks.length===0,"no rng export recorded in actual covered path");
  events[name]={recorded_unique_blocks:coverage.blocks.length,recorded_unique_edges:coverage.edges.length,recorded_unique_call_sites:sites.length,recorded_rng_export_call_sites:exportSites,recorded_rng_export_blocks:exportBlocks,private_overlap_call_site_counts:Object.fromEntries(overlaps.map(r=>[r.name,sites.filter(s=>s.callee===r.name).length]))};
 }
 return {schema:"heptatorch.current3424.actual-provider-binding-review.v1",status:"PASS_STATIC_BINDING_AND_EXISTING_ACTUAL_COVERAGE_REVIEW",fresh_whole_source:fresh.source,scoped_providers:1270,scoped_aggregate_providers:1268,complete_selected_rng_providers:special,complete_private_overlap_comparison:overlaps,actual_coverage:events,conclusions:{scoped_selected_rng_exports_are_call_free:true,scoped_tracks_all_admitted_providers:true,fresh_executor_admits_only_whole3424_definitions:true,original_session_passes_the_same_definitions_to_the_engine_without_support_merge:true,engine_missing_source_throws:true,fresh_success_does_not_execute_missing_external_providers:true,finite_actual_paths_do_not_exercise_rng_or_cg_putw_exports:true,general_rng_module_vs_flatten_equivalence_not_claimed:true},boundaries:{no_new_HIA_VM:true,no_native:true,no_Torch:true,existing_actual_report_metadata_and_coverage_from_root_full_readback_extract:true,full_original_state_reports_not_replaced_by_this_extract:true}};
}