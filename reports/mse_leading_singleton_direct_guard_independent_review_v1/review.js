function review(facts, official){
 const need=(ok,message)=>{if(!ok)throw Error(message);};
 const p=facts.gradient_prepare.body,g=facts.incoming_gadd.body,d=facts.gradient_direct.body,b=facts.final_mse_backward.body;
 need(p.includes('v103:u64 = call(v80,v84,v101,v102) {"function":"memory_fill"}')&&p.includes('v102:u64 = const() {"value":0}')&&p.includes('v106:u64 = call(v80,v81,v87) {"function":"gradient_direct"}'),'whole captured zero baseline and direct choice');
 need(g.includes('block b13(')&&g.includes('v169:u64 = call(v144,v152,v148) {"function":"put4"}'),'first direct write copies incoming word');
 need(g.includes('v181:u64 = call(v180,v174) {"function":"addf"}'),'reduction path adds to current initialized buffer');
 need(d.includes('mh32:bool = compare.eq(mh31,mh27)')&&!d.includes('compare.eq(count_rank'),'current complete direct guard only compares numel');
 need(b.includes('call(element_s,element_a,m25,m37) {"function":"incoming_gadd_first"}')&&b.includes('call(element_s,element_b,m26,m38) {"function":"incoming_gadd_second"}'),'final complete MSE keeps both distinct ordered edges');
 need(official.includes('const int64_t leading_dims = sizes.size() - shape.size();')&&official.includes('reduce_dims.push_back(i);')&&official.includes('tensor = tensor.sum(reduce_dims, /*keepdim=*/true);'),'fixed official leading dimension reduction');
 const shapes=[[]];for(let r=1;r<=4;r++){const extend=(v)=>{if(v.length===r)shapes.push(v);else for(let n=1;n<=3;n++)extend([...v,n]);};extend([]);}
 const prod=x=>x.reduce((a,b)=>a*b,1),eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y);
 const broadcast=(a,b)=>{const z=[];for(let i=0;i<Math.max(a.length,b.length);i++){let x=a[a.length-1-i]??1,y=b[b.length-1-i]??1;if(x!==y&&x!==1&&y!==1)return null;z.unshift(x===1?y:y===1?x:x);}return z;};
 let valid=0,sameRankNumel=0,leadingOneRejected=0,realBroadcastRejected=0,sameParentUnchanged=0;
 for(const a of shapes)for(const b of shapes){const out=broadcast(a,b);if(!out)continue;valid++;
  for(const parent of [a,b]){
   const old=prod(parent)===prod(out),next=old&&parent.length===out.length;
   if(next){need(eq(parent,out),'positive broadcast equal rank/count means equal shape');sameRankNumel++;}
   if(old&&parent.length<out.length){need(!next,'leading dimensions must not use direct path');leadingOneRejected++;}
   if(prod(parent)<prod(out)){need(!old&&!next,'true nonempty broadcast retains reduction');realBroadcastRejected++;}
   if(eq(a,b)){need(old&&next,'same-parent same-shape direct eligibility unchanged');sameParentUnchanged++;}
  }
 }
 need(Object.is(-0,-0)&&Object.is(0+(-0),0)&&!Object.is(0+(-0),-0),'IEEE signed zero direct versus initialized addition');
 return {schema:'heptatorch.mse-leading-dimension-direct-guard-independent-review.v1',status:'PASS_READONLY_SOURCE_MECHANISM_AND_FINITE_GEOMETRY_CHECK',valid_broadcast_pairs:valid,positive_same_rank_count_shape_checks:sameRankNumel,leading_singleton_reduction_checks:leadingOneRejected,true_broadcast_reduction_checks:realBroadcastRejected,same_parent_edge_eligibility_checks:sameParentUnchanged,proposed_guard:'MSE parent.rank == bshape.rank AND every existing numel/non-overlap condition',fixed_source_reason:'sum_to enumerates all leading axes including extent one before view; direct first-write and add-to-positive-zero have different signed-zero results',scope:{HIA_executed:false,Torch_executed:false,native_executed:false,process_memory_accessed:false,full_candidate_numeric_qualification:false,new_rank_guard_body_reviewed:false,scalar_and_empty_existing_contracts_not_proven_by_positive_shape_theorem:true},nonempty_reason:'Every aligned broadcast extent is >= its parent extent; equal positive products and equal ranks force every extent equal. Rank equality excludes removed leading singleton dimensions.',same_parent_reason:'The final captured backward preserves separate first and second edge contributions. The proposed predicate changes neither edge identity nor their order for identical parents.',remaining:['Review the exact new complete gradient_direct body once published.','Execute all original192 strict fields unchanged; do not alter signed-zero expectations.','Retain all prior scalar/empty/layout checks; the finite positive-shape check is not a new runtime guard.']};
}
