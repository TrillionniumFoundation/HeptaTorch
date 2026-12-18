function createCompactFiveParentRestoration(finalSource,parents,identity,H){
 "use strict";const{need,same,functions}=H,final=functions(finalSource),order=Object.keys(final),offsets=[];let cursor=H.HEADER.length;
 for(const n of order){offsets.push(cursor);need(finalSource.slice(cursor,cursor+final[n].length)===final[n],"complete fixed final source position");cursor+=final[n].length;}need(cursor===finalSource.length,"complete final EOF");
 const out={};for(const[parentName,parentSource]of Object.entries(parents)){
  const parent=functions(parentSource),parentOrder=Object.keys(parent);
  need(parentOrder.every(n=>Object.hasOwn(final,n)),"entire parent is a function-name subset");
  same(order.filter(n=>Object.hasOwn(parent,n)),parentOrder,"entire parent original order is preserved");
  const changed=order.map(n=>!Object.hasOwn(parent,n)||parent[n]!==final[n]),groups=[];
  for(let i=0;i<order.length;){if(!changed[i]){i++;continue;}const start=i;while(i<order.length&&changed[i])i++;let a=start,b=i-1;
   if(!order.slice(a,b+1).some(n=>Object.hasOwn(parent,n))){if(b+1<order.length)b++;else{need(a>0,"nonempty original parent anchor");a--;}}
   if(groups.length&&a<=groups[groups.length-1][1])groups[groups.length-1][1]=Math.max(groups[groups.length-1][1],b);else groups.push([a,b]);
  }
  const records=[];let shift=0;
  for(const[a,b]of groups){
   const at=offsets[a],end=offsets[b]+final[order[b]].length,before=finalSource.slice(at,end),after=order.slice(a,b+1).filter(n=>Object.hasOwn(parent,n)).map(n=>parent[n]).join("");
   need(before&&after&&before!==after&&finalSource.split(before).length===2,"one complete anchored restoration span");
   records.push({original_offset:at,original_bytes:before.length,original_identity:identity(before),restored_offset:at+shift,restored_identity:identity(after),complete_original_parent_span:after,complete_final_function_names:order.slice(a,b+1),complete_restored_parent_function_names:order.slice(a,b+1).filter(n=>Object.hasOwn(parent,n))});shift+=after.length-before.length;
  }
  let global=finalSource,positional="",at=0;
  for(const r of records){const before=finalSource.slice(r.original_offset,r.original_offset+r.original_bytes);need(global.split(before).length===2,"whole unique global forward");global=global.replace(before,r.complete_original_parent_span);positional+=finalSource.slice(at,r.original_offset)+r.complete_original_parent_span;at=r.original_offset+r.original_bytes;}positional+=finalSource.slice(at);
  need(global===parentSource&&positional===parentSource,"both whole compact restorations reproduce every fixed parent byte");
  let inv=parentSource,coord=parentSource;
  for(const r of [...records].reverse()){const after=r.complete_original_parent_span,before=finalSource.slice(r.original_offset,r.original_offset+r.original_bytes);need(inv.split(after).length===2&&coord.slice(r.restored_offset,r.restored_offset+after.length)===after,"whole exact global and coordinate inverse intervals");inv=inv.replace(after,before);coord=coord.slice(0,r.restored_offset)+before+coord.slice(r.restored_offset+after.length);}
  need(inv===finalSource&&coord===finalSource,"both complete inverse reconstructions restore every final3379 byte");
  out[parentName]={parent:identity(parentSource),functions:parentOrder.length,records,whole_global_forward:true,whole_coordinate_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true};
 }
 return{schema:"heptatorch.private-training3379.single-final-source-five-complete-parent-restorations.v1",source:identity(finalSource),functions:order.length,parents:out,original_source_spans_reference_only_complete_final_source:true,complete_original_parent_replacement_spans_embedded:true,no_intermediate_source_parts_required_for_reconstruction:true};
}
function replayCompactFiveParentRestoration(finalSource,capsule,identity,H){
 "use strict";const{need,same,functions}=H;same(identity(finalSource),capsule.source,"whole immutable final3379 input");need(Object.keys(functions(finalSource)).length===capsule.functions,"complete final source function census");
 const out={};for(const[name,entry]of Object.entries(capsule.parents)){
  let at=0,shift=0,raw="",global=finalSource;
  for(const r of entry.records){need(Number.isSafeInteger(r.original_offset)&&Number.isSafeInteger(r.original_bytes)&&r.original_bytes>0&&r.original_offset>=at&&r.original_offset+r.original_bytes<=finalSource.length,"whole nonoverlapping immutable span");const before=finalSource.slice(r.original_offset,r.original_offset+r.original_bytes),after=r.complete_original_parent_span;same(identity(before),r.original_identity,"whole original final source span");same(identity(after),r.restored_identity,"whole embedded complete parent span");need(after&&r.restored_offset===r.original_offset+shift,"whole restored coordinates");need(global.split(before).length===2,"one entire global replacement");global=global.replace(before,after);raw+=finalSource.slice(at,r.original_offset)+after;at=r.original_offset+r.original_bytes;shift+=after.length-before.length;}
  raw+=finalSource.slice(at);need(raw===global,"two entire parent forward reconstructions");same(identity(raw),entry.parent,"whole original fixed parent identity");need(Object.keys(functions(raw)).length===entry.functions,"entire original parent function census");
  let inv=raw,coordinate=raw;
  for(const r of [...entry.records].reverse()){const before=finalSource.slice(r.original_offset,r.original_offset+r.original_bytes),after=r.complete_original_parent_span;need(inv.split(after).length===2&&coordinate.slice(r.restored_offset,r.restored_offset+after.length)===after,"whole unique inverse span");inv=inv.replace(after,before);coordinate=coordinate.slice(0,r.restored_offset)+before+coordinate.slice(r.restored_offset+after.length);}
  need(inv===finalSource&&coordinate===finalSource,"both whole source inverse reconstructions");out[name]=raw;
 }
 return out;
}
