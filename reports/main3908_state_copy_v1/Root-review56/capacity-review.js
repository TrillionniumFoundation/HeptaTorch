function reviewStateCopySourceCapacity53(core,plan,U,G,oldPin,newPin){
function need(x,m){if(!x)throw Error("Root state-copy capacity: "+m);}
function once(raw,a,b){need(typeof a==="string"&&a.length>0&&raw.split(a).length===2,"one exact inverse span");return raw.replace(a,b);}
need(core.complete_inverse===true,"author inverse flag is explicit boolean");
need(U.identity(core.before).bytes===core.old_identity.bytes&&U.identity(core.before).sha256===core.old_identity.sha256&&G(core.before)===oldPin.blob_sha,"whole original unit bytes and pinned Git identity");
need(U.identity(core.after).bytes===core.new_identity.bytes&&U.identity(core.after).sha256===core.new_identity.sha256&&G(core.after)===newPin.blob_sha,"whole new unit bytes and pinned Git identity");
let back=once(core.after,core.kernels+core.previous_command,"");
back=once(back,core.router,core.old_command);back=once(back,core.new_exports,core.old_exports);back=once(back,core.added_import_declarations,"");
need(back===core.before,"independently executed exact full inverse");
function metric(raw){
 const decl=[...raw.matchAll(/^fn ([^(]+)\([^\n]*$/gm)],local=new Set(decl.filter(x=>!x[0].includes(" external()")).map(x=>x[1]));
 const calls=[...raw.matchAll(/\bcall\([^\n]*?\)\s+\{"function":"([^"]+)"\}/g)],outside=calls.filter(x=>!local.has(x[1])),grouped={};
 for(const x of outside)grouped[x[1]]=(grouped[x[1]]||0)+1;
 return{local_functions:local.size,declarations:decl.length,all_calls:calls.length,external_calls:outside.length,external_targets:Object.entries(grouped).sort((a,b)=>b[1]-a[1]).map(([target,calls])=>({target,calls})),bytes:U.identity(raw).bytes,blob_sha:G(raw)};
}
const before=metric(core.before),after=metric(core.after),base=plan.complete_unit_call_metrics.find(x=>x.name==="main_callforward_3908_v1_60");
need(before.all_calls===base.all_call_sites&&before.external_calls===base.predicted_external_call_sites,"independent parser agrees with original complete call metrics");
const totalCalls=plan.total_call_sites-before.all_calls+after.all_calls,totalExternal=plan.predicted_external_call_sites-before.external_calls+after.external_calls,limit=plan.source_call_prediction.original_strict_threshold;
need(totalCalls===43647&&totalExternal===32756&&totalExternal<limit,"complete existing plus changed-unit candidate prediction");
need(after.local_functions<=plan.unchanged_original_packing_limits.functions,"original local packing limit retained");
return{schema:"heptatorch.state-copy60200.Root-relocation-capacity.v1",status:"PASS_COMPLETE_UNIT_INVERSE_AND_CURRENT_SOURCE_CENSUS",before,after,baseline_calls:plan.total_call_sites,baseline_external:plan.predicted_external_call_sites,candidate_calls:totalCalls,candidate_external:totalExternal,strict_external_limit:limit,remaining_until_limit:limit-totalExternal,additional_entries_preserving_strict_below:limit-totalExternal-1,compiler_functions_per_object:plan.unchanged_original_builder_limits.functions,packing_functions_per_object:plan.unchanged_original_packing_limits.functions,remaining_local_packing_functions:plan.unchanged_original_packing_limits.functions-after.local_functions,original_unit_inverse_byte_equal:true,actual_ELF_relocations_verified:false,native_executed:false};
}
