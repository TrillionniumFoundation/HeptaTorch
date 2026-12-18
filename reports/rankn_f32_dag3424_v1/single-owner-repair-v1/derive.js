function deriveSingleOwnerRunRepair(packet, unitRaw, identity) {
 const need=(v,m)=>{if(!v)throw Error("single Owner HIA repair: "+m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 need(eq(identity(unitRaw),{bytes:205173,sha256:"0bc4c92e93924e4f80d36b052902a8aae838d64a0100b10f0e2612a68d15983b"}),"entire actual failed unit input");
 const additions=packet.complete_edits.at(-1).after;
 const get=(src,name)=>{const all=[...src.matchAll(/^fn (\w+)\([^\n]*\n[\s\S]*?^end\n/gm)].filter(m=>m[1]===name);need(all.length===1,"unique complete function "+name);return all[0][0];};
 const run=get(additions,"ranknf32dag_run"),execute=get(additions,"ranknf32dag_execute");
 need(get(unitRaw,"ranknf32dag_run")===run&&get(unitRaw,"ranknf32dag_execute")===execute,"complete original source and actual unit bodies identical");
 const blocks=[...run.matchAll(/^block (\w+)\(([^)]*)\)/gm)].map(m=>({name:m[1],params:m[2]?m[2].split(",").map(x=>x.split(":")):[]}));
 const removed=Object.fromEntries(blocks.filter(b=>b.params[1]?.[1]==="mutbuf").map(b=>{need(b.params[0][1]==="mutbuf"&&b.params[0][0].endsWith("_s")&&b.params[1][0].endsWith("_o"),"exact two-buffer block "+b.name);return [b.name,{owner:b.params[0][0],duplicate:b.params[1][0],old_params:b.params}];}));
 let current=null,removedEdges=0,reboundOperands=0;
 const newLines=run.split("\n").map(line=>{
   if(line.startsWith("fn ranknf32dag_run(")){need(line.includes("start_s:mutbuf,start_o:mutbuf,"),"exact function parameters");return line.replace("start_s:mutbuf,start_o:mutbuf,","start_s:mutbuf,");}
   const block=line.match(/^block (\w+)\(([^)]*)\)$/);
   if(block){current=removed[block[1]]||null;return current?line.replace(","+current.duplicate+":mutbuf",""):line;}
   if(!current)return line;
   if(/^\s+(branch |jump )/.test(line)){
     line=line.replace(/(\w+)\(([^)]*)\)/g,(whole,target,argumentsText)=>{
       if(!removed[target])return whole;
       const args=argumentsText?argumentsText.split(","):[];
       need(args.length===removed[target].old_params.length&&args[0]===current.owner&&args[1]===current.duplicate,"entire two-Owner CFG edge "+target);
       args.splice(1,1);removedEdges++;return target+"("+args.join(",")+")";
     });
   }else {
     const re=new RegExp("\\b"+current.duplicate+"\\b","g");const count=(line.match(re)||[]).length;reboundOperands+=count;line=line.replace(re,current.owner);
   }
   need(!(new RegExp("\\b"+current.duplicate+"\\b")).test(line),"no remaining second Owner value");
   return line;
 });
 const fixedRun=newLines.join("\n");
 const oldCall='  v65:u64 = call(run_s,run_s,run_stats,run_work,run_gradients,run_marks,run_root,run_retain,run_expected) {"function":"ranknf32dag_run"}';
 const newCall='  v65:u64 = call(run_s,run_stats,run_work,run_gradients,run_marks,run_root,run_retain,run_expected) {"function":"ranknf32dag_run"}';
 need(execute.split(oldCall).length===2,"one exact original aliased call");
 const fixedExecute=execute.replace(oldCall,newCall);
 const edits=[{name:"ranknf32dag_run",before:run,after:fixedRun,original:identity(run),derived:identity(fixedRun)},{name:"ranknf32dag_execute",before:execute,after:fixedExecute,original:identity(execute),derived:identity(fixedExecute)}];
 let fixedUnit=unitRaw,fixedAdditions=additions;
 for(const e of edits){need(fixedUnit.split(e.before).length===2&&fixedAdditions.split(e.before).length===2,"unique original complete body");fixedUnit=fixedUnit.replace(e.before,e.after);fixedAdditions=fixedAdditions.replace(e.before,e.after);}
 let inverseUnit=fixedUnit,inverseAdditions=fixedAdditions;
 for(const e of [...edits].reverse()){need(inverseUnit.split(e.after).length===2&&inverseAdditions.split(e.after).length===2,"unique derived complete body");inverseUnit=inverseUnit.replace(e.after,e.before);inverseAdditions=inverseAdditions.replace(e.after,e.before);}
 need(inverseUnit===unitRaw&&inverseAdditions===additions,"whole double body inverse");
 need(Object.keys(removed).length===9&&reboundOperands===3,"all exact nine duplicated block parameters and three buffer operands");
 return {schema:"heptatorch.current3424.single-owner-run-source-repair.v1",status:"SOURCE_DERIVED_NATIVE_EXECUTION_PENDING",complete_original_unit:identity(unitRaw),complete_derived_unit:identity(fixedUnit),complete_original_additions:identity(additions),complete_derived_additions:identity(fixedAdditions),complete_body_edits:edits,complete_removed_block_parameters:removed,removed_function_parameters:1,removed_block_parameters:Object.keys(removed).length,removed_CFG_edge_arguments:removedEdges,rebound_buffer_operands:reboundOperands,complete_original_aliased_call:oldCall,complete_single_owner_call:newCall,complete_candidate_unit:fixedUnit,complete_candidate_additions:fixedAdditions,whole_unit_inverse:true,whole_additions_inverse:true,original3394_functions_changed:0,compiler_verifier_changed:false,qualification:"HOLD_PENDING_ACTUAL_NATIVE_AND_REBOUND_SOURCE_CASES"};
}