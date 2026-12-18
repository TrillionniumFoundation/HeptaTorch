function independentlyClose3394StrictU64(input) {
 const {old,current,small,fallback,heavyPeer,finalSubject,smallSubject}=input,id=new Function(old.complete_identity_utility)().identity;
 const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
 const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b)),need=(x,m)=>{if(!x)throw Error("independent3394 u64: "+m);};
 const unchanged=["parent","complete_generator","complete_composer","complete_identity_utility","complete_source_parser","complete_component","complete_report","complete_helper_call_closure","original_actual_failure","actual_diagnosis"];
 for(const k of unchanged)need(eq(old[k],current[k]),"unexpected source change "+k);
 const result=new Function("return ("+small.complete_program+");")()({identityCode:old.complete_identity_utility,packet:old,fallback,program:small.complete_program});
 need(eq(result,small),"entire strict review reproduction");
 need(result.complete_derived_reviewer===current.complete_typed_reviewer,"final reviewer equal");
 let source=current.complete_typed_reviewer_derivation.complete_original;const inverse=[];
 for(const e of current.complete_typed_reviewer_derivation.stages){
  need(source===e.complete_original,"stage exact input");need(source.split(e.before).length===2&&source.indexOf(e.before)===e.offset,"stage unique location");
  const next=source.replace(e.before,e.after);need(next===e.complete_derived,"stage exact output");need(next.replace(e.after,e.before)===source,"stage global inverse");
  need(next.slice(0,e.offset)+e.before+next.slice(e.offset+e.after.length)===source,"stage coordinate inverse");
  inverse.push({original:id(source),derived:id(next),global:true,coordinate:true});source=next;
 }
 need(source===current.complete_typed_reviewer,"entire final reviewer");
 const oldReviewer=old.complete_typed_reviewer_derivation.complete_original;
 const addition=' else if(op==="select"){need(Object.keys(attr).length===0&&eq(a,["bool","u64","u64"])&&t==="u64","typed u64 select");}\n';
 need(source.split(addition).length===2&&source.replace(addition,"")===oldReviewer,"all original opcode rules byte unchanged");
 return {schema:"heptatorch.current3394.independent-u64-select-closure.v1",status:"SOURCE_PASS_STRICT_U64_SELECT_SCOPE_CLOSED",prior_heavy_source_peer:heavyPeer,final_subject:finalSubject,strict_review_subject:smallSubject,unchanged_entire_fields:unchanged,source:current.complete_report.source,complete_report_unchanged:true,full_HIA_unchanged:true,reviewer:id(source),whole_reviewer_inverses:inverse,all_preexisting_opcode_branches_byte_identical:true,entire_author_small_review_reproduced:true,complete_actual_result:result.report,scope:{hosted_JS_static_review_only:true,HIA_executed:false,VM_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,finite_actual_source_reports_not_reexecuted:true}};
}
