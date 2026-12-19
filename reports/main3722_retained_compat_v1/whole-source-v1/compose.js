function composeMain3722NormalRetained(parentRaw,files,identity,P,checkpoint) {
 const checks=[],need=(ok,label,details)=>{checks.push({label,pass:!!ok,...(details===undefined?{}:{details})});if(!ok)throw Error("normal retained whole: "+label);};
 const progress=(stage,details)=>{if(typeof checkpoint==="function")checkpoint({stage,...details});};
 const pins={
  "input.json":{bytes:2302665,sha256:"b827965a7c79b772d0b7b4e648f330b9fffcdaec096a0b5f8c3bc21178554ef9"},
  "fragment.hepta":{bytes:103637,sha256:"eaea988649cb182b0782c74a434bc4a1eda65a6e6f98d7c8b9d844ba78175e8c"},
  "source-review.json":{bytes:1085941,sha256:"90b7652cae678f1b314cb6b5feb2072e29af8274ab987e670ac7faa6d87b8136"}
 };
 for(const [name,pin]of Object.entries(pins))need(typeof files[name]==="string"&&P.eq(identity(files[name]),pin),"complete fixed "+name);
 const input=JSON.parse(files["input.json"]),review=JSON.parse(files["source-review.json"]);
 const parentID={bytes:11977298,sha256:"ebefba25924a7b1e169ff2e83b5d22778a869b2ee9fe19751ce658691095a0be"};
 need(P.eq(identity(parentRaw),parentID),"complete fixed whole3722 parent");
 need(review.status==="PASS_COMPLETE_SOURCE_DERIVATION_WHOLE_AND_RUNTIME_PENDING"&&review.checks===5318&&review.qualification==="HOLD","exact pre-reviewed source stage");
 need(review.replacement_count===30&&review.addition_count===5&&review.complete_derivations.length===35,"fixed30 replacement5 addition census");
 progress("parent-and-source-stage-bound",{parent:parentID});
 const old=P.strictSource(parentRaw),fragment=P.strictSource(files["fragment.hepta"]);
 need(old.functions===3722&&fragment.functions===35,"strict complete3722 parent and35 function fragment");
 const originals=input.complete_current_functions,rows=review.complete_derivations,byName={};
 for(const row of rows){
  need(!Object.hasOwn(byName,row.name),"unique patch target "+row.name);byName[row.name]=row;
  need(fragment.definitions[row.name]===row.complete_derived,"complete fragment body "+row.name);
  need(P.eq(identity(row.complete_original),row.original)&&P.eq(identity(row.complete_derived),row.derived),"complete function edit identities "+row.name);
  let body=row.complete_original;
  for(const stage of row.stages){
   const clean={before:stage.before,after:stage.after,occurrences:stage.occurrences,positions:stage.positions,original:stage.original,derived:stage.derived};
   body=P.stage(body,clean);
  }
  need(body===row.complete_derived,"exact per-function forward and both inverses "+row.name);
  if(row.kind==="replacement")need(old.definitions[row.name]===row.complete_original,"exact original whole-source replacement "+row.name);
  else need(row.kind==="addition"&&!Object.hasOwn(old.definitions,row.name),"no current definition for addition "+row.name);
 }
 for(const [name,entry]of Object.entries(originals)){
  need(old.definitions[name]===entry.complete_body&&P.eq(identity(entry.complete_body),entry.identity),"all599 complete current inputs match whole parent "+name);
 }
 need(P.eq(rows.filter(r=>r.kind==="replacement").map(r=>r.name).sort(),[...input.normal_replacement_names].sort()),"exact locked30 replacement names");
 need(P.eq(rows.filter(r=>r.kind==="addition").map(r=>r.name),review.complete_addition_names),"exact ordered5 additions");
 const header=parentRaw.slice(0,parentRaw.indexOf("\n")+1),appended=review.complete_addition_names.map(n=>byName[n].complete_derived).join("");
 need(parentRaw===header+old.order.map(n=>old.definitions[n]).join(""),"whole original parsed coverage has no ignored bytes");
 const ranges=[];let originalAt=header.length,candidateAt=header.length;
 for(const name of old.order){
  const before=old.definitions[name],row=byName[name],after=row?row.complete_derived:before;
  need(parentRaw.slice(originalAt,originalAt+before.length)===before,"complete original function boundary "+name);
  if(row)ranges.push({kind:"replacement",name,original_offset:originalAt,candidate_offset:candidateAt,original:row.original,derived:row.derived,before,after});
  originalAt+=before.length;candidateAt+=after.length;
 }
 need(originalAt===parentRaw.length,"parent physical EOF");
 ranges.push({kind:"append",name:null,original_offset:originalAt,candidate_offset:candidateAt,original:identity(""),derived:identity(appended),before:"",after:appended});
 const proposed=header+old.order.map(n=>byName[n]?.complete_derived??old.definitions[n]).join("")+appended;
 let forward=parentRaw;
 for(const range of [...ranges].reverse()){
  need(forward.slice(range.original_offset,range.original_offset+range.before.length)===range.before,"atomic complete forward interval "+range.name);
  forward=forward.slice(0,range.original_offset)+range.after+forward.slice(range.original_offset+range.before.length);
 }
 need(forward===proposed,"independent complete coordinate forward equals ordered body composition");
 forward=null;
 let inverseCoordinates=proposed;
 for(const range of [...ranges].reverse()){
  need(inverseCoordinates.slice(range.candidate_offset,range.candidate_offset+range.after.length)===range.after,"atomic complete inverse interval "+range.name);
  inverseCoordinates=inverseCoordinates.slice(0,range.candidate_offset)+range.before+inverseCoordinates.slice(range.candidate_offset+range.after.length);
 }
 need(inverseCoordinates===parentRaw,"complete coordinate inverse recovers exact whole3722");
 inverseCoordinates=null;
 need(proposed.endsWith(appended)&&P.count(proposed,appended)===1,"exact complete appended suffix");
 let inverseGlobal=proposed.slice(0,-appended.length);
 for(const range of ranges.filter(r=>r.kind==="replacement")){
  need(P.count(inverseGlobal,range.after)===1,"one complete global inverse occurrence "+range.name);
  inverseGlobal=inverseGlobal.replace(range.after,range.before);
 }
 need(inverseGlobal===parentRaw,"complete global inverse recovers exact whole3722");
 inverseGlobal=null;
 progress("whole-forward-and-two-inverses-complete",{original_functions:3722,replacements:30,additions:5});
 const next=P.strictSource(proposed);
 need(next.functions===3727,"strict whole3727 function census");
 need(P.eq(next.order,[...old.order,...review.complete_addition_names]),"every original function order preserved and exact append order");
 const census=[],unchanged=[],slots=[];let offset=header.length;
 for(const name of next.order){
  const body=next.definitions[name],row=byName[name],limits=P.originalFunctionChecks(name,body),bodyID=identity(body);
  if(Object.hasOwn(old.definitions,name)){
   need(P.eq(next.signatures[name],old.signatures[name]),"all original ABI preserved "+name);
   if(!row){need(body===old.definitions[name],"complete unchanged function "+name);unchanged.push(name);}
   else need(body===row.complete_derived&&P.eq(bodyID,row.derived),"exact derived original function "+name);
  }else need(row?.kind==="addition"&&body===row.complete_derived,"only declared new function "+name);
  need(P.eq(next.signatures[name],row?row.ABI:old.signatures[name]),"exact final signature "+name);
  census.push({name,offset,...bodyID,ABI:next.signatures[name],blocks:limits.blocks,highest_slot:limits.highest_slot,callees:next.calls[name]});
  slots.push(limits.highest_slot);offset+=body.length;
 }
 need(unchanged.length===3692,"exact3692 unchanged original functions");
 need(offset===proposed.length,"candidate physical EOF and complete body coverage");
 for(const [name,id]of Object.entries(review.protected_current_bodies)){
  need(next.definitions[name]===old.definitions[name]&&P.eq(identity(next.definitions[name]),id),"complete main protected body "+name);
 }
 for(const name of input.complete_current_closure_names){
  const expect=byName[name]?.complete_derived??originals[name].complete_body;
  need(next.definitions[name]===expect,"whole source equals complete reviewed closure "+name);
 }
 const graph=P.callGraph(old.definitions,next.definitions);
 need(graph.functions===3727&&graph.acyclic===true,"complete native call DAG");
 const reverseClosure=(parsed,roots)=>{
  const reversed=Object.fromEntries(parsed.order.map(n=>[n,[]]));
  for(const name of parsed.order)for(const target of parsed.calls[name])if(reversed[target])reversed[target].push(name);
  const seen=new Set(),todo=[...roots];
  while(todo.length){const name=todo.pop();if(seen.has(name))continue;seen.add(name);for(const caller of reversed[name]??[])todo.push(caller);}
  return parsed.order.filter(n=>seen.has(n)).map(name=>({name,body:identity(parsed.definitions[name]),direct_callers:reversed[name]}));
 };
 const priorCallers=reverseClosure(old,input.normal_replacement_names);
 const currentCallers=reverseClosure(next,rows.map(r=>r.name));
 const sourceID=identity(proposed);
 progress("whole3727-structure-ABI-DAG-complete",{source:sourceID,functions:next.functions,blocks:next.blocks,instructions:next.instructions,checks:checks.length});
 const report={
  schema:"heptatorch.main3722.normal-retained-whole-composition.v1",
  status:"PASS_EXACT_SOURCE_COMPOSITION_RUNTIME_UNQUALIFIED",
  parent_publication:"c1b79e14c6f7d4e82250e6ac0016d10f116294fb",parent:parentID,source:sourceID,
  source_stage:{input:pins["input.json"],fragment:pins["fragment.hepta"],complete_review:pins["source-review.json"],checks:5318},
  functions:next.functions,blocks:next.blocks,instructions:next.instructions,
  complete_order:next.order,complete_function_census:census,
  replacements:30,additions:5,unchanged_original_functions:3692,
  complete_unchanged_names:unchanged,maximum_function_highest_slot:Math.max(...slots),
  complete_whole_transaction:ranges.map(({before,after,...range})=>range),
  transaction_body_source:"Every before/after string is in the fixed source-stage derivation; the append is the exact ordered five complete derived bodies.",
  whole_forward_independently_equal:true,whole_coordinate_inverse_equal:true,whole_global_inverse_equal:true,
  complete_call_graph:graph,complete_original_reverse_callers:priorCallers,complete_candidate_reverse_callers:currentCallers,
  protected_current_bodies:review.protected_current_bodies,scope:review.scope,required_regression:review.required_regression,
  checks:checks.length,complete_checks:checks,
  Owner_file_not_modified_or_installed_by_composer:true,new_Owner_installed:false,error_commit_helpers_installed:false,
  HIA_VM_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"
 };
 return {complete_source:proposed,report};
}
