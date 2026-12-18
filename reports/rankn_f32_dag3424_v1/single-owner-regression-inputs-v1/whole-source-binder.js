function deriveSingleOwnerCompleteSource(input){
 "use strict";
 const U=new Function(input.complete_identity_utility)(),rawId=U.identity,memo=new Map(),id=v=>{if(typeof v!=="string")return rawId(v);if(memo.has(v))return memo.get(v);const p=rawId(v);memo.set(v,p);return p;};
 const need=(v,m)=>{if(!v)throw Error("single-Owner complete-source bind: "+m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const indexPin={bytes:33013,sha256:"9a0c66affe483f9e3021899bd73327ec1c2d417a8d975a2a06508cdfc10c30b9"};
 need(same(id(input.complete_index_raw),indexPin),"whole root source index");
 const index=JSON.parse(input.complete_index_raw),old=input.complete_original_source;
 need(same(id(old),index.original)&&old.length===index.original.bytes,"whole original ASCII HIA source");
 need(same(index.original,{bytes:11231760,sha256:"fe13b79194639806fbb6c2cb005ea4ce9ab0db8cbb1577215d4c718963f9d11e"}),"fixed original3424");
 need(same(index.source,{bytes:11231517,sha256:"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"}),"fixed single-Owner3424");
 need(same(index.changed_functions,["ranknf32dag_run","ranknf32dag_execute"])&&index.function_count===3424,"exact two current helpers");
 let current=old;const transactions=[];
 for(const row of index.whole_source_position_transactions){
  need(same(id(row.before),row.original)&&same(id(row.after),row.derived),"complete old/new HIA function pins");
  need(current.split(row.before).length===2&&current.indexOf(row.before)===row.offset,"unique complete old function and exact sequential offset");
  need(row.before.startsWith("fn "+row.name+"(")&&row.after.startsWith("fn "+row.name+"(")&&row.before.endsWith("\nend\n")&&row.after.endsWith("\nend\n"),"whole exact function bounds");
  const next=current.slice(0,row.offset)+row.after+current.slice(row.offset+row.before.length);
  need(next.split(row.after).length===2&&next.replace(row.after,row.before)===current,"whole global inverse");
  need(next.slice(0,row.offset)+row.before+next.slice(row.offset+row.after.length)===current,"whole coordinate inverse");
  transactions.push({name:row.name,offset:row.offset,whole_original:id(current),whole_derived:id(next),original_body:row.original,derived_body:row.derived,complete_global_inverse:true,complete_coordinate_inverse:true});
  current=next;
 }
 need(same(id(current),index.source),"entire new source after exactly two replacements");
 let global=current,position=current;
 for(const row of [...index.whole_source_position_transactions].reverse()){
  need(global.split(row.after).length===2,"final whole unique inverse body");global=global.replace(row.after,row.before);
  need(position.slice(row.offset,row.offset+row.after.length)===row.after,"reverse sequential complete coordinate body");
  position=position.slice(0,row.offset)+row.before+position.slice(row.offset+row.after.length);
 }
 need(global===old&&position===old,"entire final-to-parent inverse under both methods");
 const parts=[];let at=0;
 for(let i=0;i<index.parts.length;i++){const row=index.parts[i],piece=current.slice(at,at+row.bytes);need(same(id(piece),{bytes:row.bytes,sha256:row.sha256}),"complete published part "+i);if(i<3)need(piece===old.slice(at,at+row.bytes),"original first three parts unchanged");else need(piece===input.complete_new_last_part,"whole newly received last part");parts.push({...row,complete_received_bytes_equal:true});at+=row.bytes;}
 need(at===current.length,"entire ordered source consumed");
 need((old.match(/^fn /gm)||[]).length===3424&&(current.match(/^fn /gm)||[]).length===3424,"complete before/after function census");
 const originalReport=input.complete_original_composition_report;
 need(originalReport.status==="PASS_EXACT_HIA_WHOLE_SOURCE_ONLY"&&same(originalReport.candidate,index.original),"fixed whole parent composition report names actual original source");
 return{complete_source:current,report:{schema:"heptatorch3424.single-owner-source-composition-binding.v1",status:"PASS_EXACT_HIA_WHOLE_SOURCE_ONLY",parent:originalReport.parent,candidate:index.source,direct_parent:index.original,complete_original_composition_report_identity:id(JSON.stringify(originalReport)),original_composition_scope:"Previous frozen original3394-to3424 composition report is preserved whole; this execution verifies only the exact two-function3424-to3424 source step.",complete_index:indexPin,whole_source_transactions:transactions,complete_published_parts:parts,functions:3424,changed:["ranknf32dag_run","ranknf32dag_execute"],unchanged_existing_function_bodies:3422,whole_global_inverse:true,whole_coordinate_inverse:true,all_outside_replacement_bytes_equal:true,original3394_ABI_affected:false,source_model_execution_transferred:false,HIA_VM_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"SOURCE_ONLY_NEW_EXECUTION_PENDING"}};
}