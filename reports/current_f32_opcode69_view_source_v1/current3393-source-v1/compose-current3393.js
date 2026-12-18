return (function composeCurrentOwner69(parent, expectedParent, oldCommand, newCommand, helper, oldClosure, oldABI, structureCode, identity) {
 function need(x,m){if(!x)throw Error("current Owner69: "+m);}
 function equal(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 const H="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n";
 function signature(body){const m=body.match(/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)\n/);need(m,"whole function header");return {name:m[1],parameters:m[2]?m[2].split(",").map(x=>x.split(":")[1]):[],results:m[3]?m[3].split(","):[],effects:m[4]?m[4].split(","):[]};}
 function parse(raw,count){
  need(raw.startsWith(H)&&!/[\u0080-\uffff]/.test(raw),"exact ASCII header");
  const definitions={},records={},order=[];let at=H.length;
  for(const m of raw.matchAll(/^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n/gm)){
   need(m.index===at&&!Object.hasOwn(definitions,m[1]),"unique complete contiguous function "+m[1]);
   const calls=[...m[0].matchAll(/\bcall\(([^)\n]*)\) \{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}/g)].map(x=>({callee:x[2],arguments:x[1]?x[1].split(",").length:0}));
   need(calls.length===[...m[0].matchAll(/\bcall\(/g)].length,"every literal direct call consumed "+m[1]);
   definitions[m[1]]=m[0];records[m[1]]={offset:m.index,bytes:m[0].length,signature:signature(m[0]),calls};order.push(m[1]);at+=m[0].length;
  }
  need(at===raw.length&&order.length===count,"whole source EOF and exact function count");
  const external=new Set(),edges={};let edgeCount=0,callCount=0;
  for(const [name,r]of Object.entries(records)){
   edges[name]=[];
   for(const call of r.calls){callCount++;if(!Object.hasOwn(records,call.callee)){external.add(call.callee);continue;}
    need(call.arguments===records[call.callee].signature.parameters.length,"whole current call arity "+name+" -> "+call.callee);
    if(!edges[name].includes(call.callee)){edges[name].push(call.callee);edgeCount++;}
   }
  }
  const seen=new Set(),active=new Set();
  function walk(n){if(seen.has(n))return;need(!active.has(n),"whole current DAG "+n);active.add(n);for(const c of edges[n])walk(c);active.delete(n);seen.add(n);}
  for(const n of order)walk(n);
  return {definitions,records,order,edges,external:[...external].sort(),unique_edges:edgeCount,call_occurrences:callCount};
 }
 const parentIdentity=identity(parent);need(equal(parentIdentity,expectedParent),"exact full3392 source identity");
 const before=parse(parent,3392);
 need(before.definitions.rng_command===oldCommand&&identity(oldCommand).bytes===25158&&identity(oldCommand).sha256==="d99d606eadf6472643f49968319131dd488d9a687493033bfea5f6e6b78bfdaa","exact current whole old rng command");
 need(!before.definitions.owner69_f32_strided_view&&identity(helper).bytes===2792&&identity(helper).sha256==="198ae5254cd0991e52eed3467bf05c711893c47b777e3fa2b92f5073b34f3bfb","exact absent helper");
 need(parent.indexOf(oldCommand)===parent.lastIndexOf(oldCommand),"single whole command context");
 const position=before.records.rng_command.offset,intermediate=parent.slice(0,position)+newCommand+parent.slice(position+oldCommand.length),source=intermediate+helper;
 const transactions=[
  {kind:"replace",name:"rng_command",before:oldCommand,after:newCommand,position,input:parentIdentity,output:identity(intermediate)},
  {kind:"append",name:"owner69_f32_strided_view",body:helper,position:intermediate.length,input:identity(intermediate),output:identity(source)}
 ];
 let global=source,coordinate=source;
 for(const row of transactions.toReversed()){
  need(equal(identity(global),row.output)&&equal(identity(coordinate),row.output),"whole inverse output");
  if(row.kind==="append"){need(global.endsWith(row.body)&&coordinate.slice(row.position)===row.body,"whole suffix inverse");global=global.slice(0,-row.body.length);coordinate=coordinate.slice(0,row.position);}
  else {need(global.indexOf(row.after)===row.position&&global.lastIndexOf(row.after)===row.position&&coordinate.slice(row.position,row.position+row.after.length)===row.after,"whole replacement inverse");global=global.replace(row.after,row.before);coordinate=coordinate.slice(0,row.position)+row.before+coordinate.slice(row.position+row.after.length);}
  need(equal(identity(global),row.input)&&equal(identity(coordinate),row.input),"whole inverse input");
 }
 need(global===parent&&coordinate===parent,"both whole inverses recover current3392");
 const after=parse(source,3393);
 const changed=before.order.filter(n=>before.definitions[n]!==after.definitions[n]);
 need(equal(changed,["rng_command"])&&after.order.slice(0,-1).join("\n")===before.order.join("\n")&&after.order.at(-1)==="owner69_f32_strided_view","all3391 other whole functions and exact order unchanged");
 need(equal(after.external,before.external),"whole current external call set unchanged");
 const structure=new Function("return ("+structureCode+");")()(helper,after.definitions);
 const roots=[...new Set(["owner69_f32_strided_view",...oldClosure.roots])],reached=new Set(),todo=[...roots],closureExternal=new Set();
 while(todo.length){const n=todo.pop();if(reached.has(n))continue;need(after.definitions[n],"complete actual current closure root/callee "+n);reached.add(n);
  for(const c of after.records[n].calls){if(after.definitions[c.callee])todo.push(c.callee);else closureExternal.add(c.callee);}
 }
 const completeClosure={},changedClosure=[],missingOld=[];
 for(const n of [...reached].sort()){
  const body=after.definitions[n],old=oldClosure.complete_functions[n];
  const row={complete_source:body,identity:identity(body),offset_in_whole3393:after.records[n].offset,signature:after.records[n].signature,complete_callees:[...new Set(after.records[n].calls.map(c=>c.callee))].sort(),old3205_body_equal:old?body===old.complete_source:null};
  completeClosure[n]=row;
  if(old&&body!==old.complete_source)changedClosure.push({name:n,old_identity:old.identity,current_identity:row.identity,complete_old_body:old.complete_source,complete_current_body:body});
 }
 for(const n of Object.keys(oldClosure.complete_functions))if(!reached.has(n))missingOld.push({name:n,current_definition_exists:!!after.definitions[n],whole_old_body_retained:after.definitions[n]===oldClosure.complete_functions[n].complete_source});
 const abiComparisons={};
 for(const [n,body]of Object.entries(oldABI)){need(after.definitions[n],"all old reader ABI names exist in current");abiComparisons[n]={old_identity:identity(body),current_identity:identity(after.definitions[n]),complete_old_body:body,complete_current_body:after.definitions[n],whole_equal:body===after.definitions[n],signature_unchanged:equal(signature(body),after.records[n].signature)};}
 const directABIs={};
 for(const n of structure.unique_calls)directABIs[n]={current:after.records[n].signature,complete_current_body:after.definitions[n],identity:identity(after.definitions[n]),old_body_equal:oldClosure.complete_functions[n]?after.definitions[n]===oldClosure.complete_functions[n].complete_source:null};
 const dispatch={};
 for(const n of Object.keys(oldClosure.complete_dispatch_witnesses)){need(after.definitions[n],"current dispatcher "+n);dispatch[n]={identity:identity(after.definitions[n]),complete_source:after.definitions[n],signature:after.records[n].signature};}
 return {source,transactions,complete_current_closure:completeClosure,changed_from_old_closure:changedClosure,old_closure_not_reachable_from_current_roots:missingOld,complete_current_dispatch_witnesses:dispatch,current_reader_abi_comparisons:abiComparisons,current_direct_helper_abis:directABIs,
  report:{schema:"heptatorch.current3393.opcode69-view.whole-source-composition.v1",status:"PASS_WHOLE_CURRENT3392_TO3393_COMPOSITION_AND_CALL_ABI_SOURCE_ONLY",parent:parentIdentity,source:identity(source),parent_functions:3392,functions:3393,changed_functions:changed,added_functions:["owner69_f32_strided_view"],whole_other_functions_unchanged:3391,whole_function_order_preserved:true,original_current_graph147_and_shared_query_functions_preserved:true,whole_global_inverse:true,whole_coordinate_inverse:true,current_full_DAG:{functions:3393,unique_edges:after.unique_edges,call_occurrences:after.call_occurrences,external_calls:after.external},old_full_DAG:{functions:3392,unique_edges:before.unique_edges,call_occurrences:before.call_occurrences,external_calls:before.external},current_helper_structure:structure,current_closure_roots:roots,current_closure_functions:reached.size,current_closure_external_calls:[...closureExternal].sort(),current_closure_bytes:Object.values(completeClosure).reduce((n,r)=>n+r.identity.bytes,0),current_closure_changed_from_old_names:changedClosure.map(x=>x.name),old_closure_unreached_names:missingOld.map(x=>x.name),old_reader_abi_changed_names:Object.entries(abiComparisons).filter(([n,v])=>!v.whole_equal).map(([n])=>n),old_reader_abi_signature_changed_names:Object.entries(abiComparisons).filter(([n,v])=>!v.signature_unchanged).map(([n])=>n),old3206_closure_qualification_transferred:false,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"}
 };
});
