function buildMain3722NormalRetained(inputRaw,identity,P) {
 const checks=[],need=(ok,label,details)=>{checks.push({label,pass:!!ok,...(details===undefined?{}:{details})});if(!ok)throw Error("normal retained: "+label);};
 const eq=P.eq;
 need(eq(identity(inputRaw),{bytes:2302665,sha256:"b827965a7c79b772d0b7b4e648f330b9fffcdaec096a0b5f8c3bc21178554ef9"}),"complete fixed normal retained source input");
 const x=JSON.parse(inputRaw);
 need(eq(x.current_source,{bytes:11977298,sha256:"ebefba25924a7b1e169ff2e83b5d22778a869b2ee9fe19751ce658691095a0be"}),"published whole3722 identity");
 need(x.current_publication==="c1b79e14c6f7d4e82250e6ac0016d10f116294fb","published source identity");
 const original={},donors={};
 for(const [n,r]of Object.entries(x.complete_current_functions)){need(eq(identity(r.complete_body),r.identity),"complete current body "+n);original[n]=r.complete_body;}
 for(const [n,r]of Object.entries(x.complete_donor_functions)){need(eq(identity(r.complete_body),r.identity),"complete donor body "+n);donors[n]=r.complete_body;}
 need(Object.keys(original).length===599&&Object.keys(donors).length===23,"complete locked current/donor population");
 const items={},additions=[];
 const scope={node:"main3722retain_node",selected:"main3722retain_selected",any:"main3722retain_any",public_node:"main3722retain_public_node",grad_get:"main3722retain_grad_get"};
 function begin(name,body,kind,originName){
  need(!items[name],"unique derivation "+name);
  const r={name,kind,origin_name:originName??name,complete_original:body,original:identity(body),complete_derived:body,stages:[]};items[name]=r;
  if(kind==="addition")additions.push(name);return r;
 }
 function edit(r,before,after,label){
  need(before!==after&&P.count(r.complete_derived,before)===1,"one exact edit "+r.name+" / "+label);
  const prior=r.complete_derived,next=prior.replace(before,after);
  const stage={before,after,occurrences:1,positions:[prior.indexOf(before)],original:identity(prior),derived:identity(next)};
  need(P.stage(prior,stage)===next,"complete positive/global/coordinate inverse "+r.name+" / "+label);
  r.stages.push({...stage,label});r.complete_derived=next;
 }
 function call(r,oldName,newName){
  if(oldName!==newName)edit(r,'{"function":"'+oldName+'"}','{"function":"'+newName+'"}',"callee "+oldName+" -> "+newName);
 }
 function current(name){return items[name]??begin(name,original[name],"replacement");}
 function donorCopy(oldName,newName,mapping){
  need(typeof donors[oldName]==="string","complete donor addition "+oldName);
  need(!Object.hasOwn(original,newName),"no current-name collision "+newName);
  const r=begin(newName,donors[oldName],"addition",oldName);
  edit(r,"fn "+oldName+"(","fn "+newName+"(","declaration-only scoped name");
  for(const [a,b]of Object.entries(mapping))call(r,a,b);
  return r;
 }
 function donorChange(name,mapping){
  const r=current(name),from=r.complete_derived,to=donors[name];
  need(typeof from==="string"&&typeof to==="string","complete donor/current replacement "+name);
  const a=from.split("\n"),b=to.split("\n");let first=0,last=0;
  while(first<a.length&&first<b.length&&a[first]===b[first])first++;
  while(last<a.length-first&&last<b.length-first&&a[a.length-1-last]===b[b.length-1-last])last++;
  const before=a.slice(first,a.length-last).join("\n"),after=b.slice(first,b.length-last).join("\n");
  need(before.length>0&&after.length>0,"bounded nonempty donor interval "+name);
  edit(r,before,after,"fixed donor semantic interval");
  need(r.complete_derived===to,"complete donor equality before scoped calls "+name);
  r.donor_identity=identity(to);
  for(const [a,b]of Object.entries(mapping??{}))call(r,a,b);
  return r;
 }
 donorCopy("ranknmmad3128_node",scope.node,{"ranknf32dag_previous_node":"ranknmmad3128_node","ranknf32dag_graph":"main3692dag_ranknf32dag_graph"});
 donorCopy("ranknmmad3128_selected",scope.selected,{"ranknf32dag_previous_selected":"ranknmmad3128_selected","ranknf32dag_graph":"main3692dag_ranknf32dag_graph"});
 donorCopy("ranknmmad3128_node",scope.any,{"ranknf32dag_previous_node":"ranknmmad3128_any","ranknf32dag_graph":"main3692dag_ranknf32dag_graph"});
 donorCopy("ranknretain_v1_public_node",scope.public_node,{"ranknretain_v1_target":"main3692dag_ranknretain_v1_target"});
 donorCopy("ranknretain_v1_grad_get",scope.grad_get,{"ranknretain_v1_target":"main3692dag_ranknretain_v1_target"});
 for(const name of ["main3692dag_ranknretain_v1_target","main3692dag_ranknretain_v1_capture"])call(current(name),"ranknmmad3128_node",scope.node);
 for(const name of ["retained_enable","softmin_output_previous_retained_enable","retained_query"])call(current(name),"public_node",scope.public_node);
 donorChange("gradient_get_public",{"ranknmmad3128_selected":scope.selected,"ranknretain_v1_target":"main3692dag_ranknretain_v1_target","ranknretain_v1_grad_get":scope.grad_get});
 donorChange("ranknmmad3128_gradient_public",{"ranknmmad3128_selected":scope.selected,"ranknretain_v1_target":"main3692dag_ranknretain_v1_target"});
 call(current("gradient_assign"),"ranknmmad3128_selected",scope.selected);
 for(const name of ["ranknshared3230_binding_count","ranknmmad3128_audit_shape"])call(current(name),"ranknmmad3128_leaf","main3692dag_ranknretain_v1_target");
 const validators=["ranknf64suffix_matmul_held_body","ranknf64suffix_previous_ranknmmad3128_node","ranknf64double_inner_direct","ranknf64double_inner_held"];
 for(const name of validators)donorChange(name,{"ranknretain_v1_binding":"main3692dag_ranknretain_v1_binding"});
 const captures=["ranknf64prefix_matmul_backward_body","ranknf64prefix_previous_ranknmmad3128_backward","ranknf64double_outer_backward_body","ranknf64partial_apply"];
 for(const name of captures)donorChange(name,{"ranknretain_v1_capture":"main3692dag_ranknretain_v1_capture"});
 donorChange("ranknf64partial_retained_gate",{"ranknmmad3128_node":scope.node});
 const anyCallers=x.complete_affected_entry_callers.selected.ranknmmad3128_any.complete_direct_callers;
 need(anyCallers.length===10,"all ten exact main any callers");
 for(const row of anyCallers){need(eq(identity(original[row.name]),row.body),"complete fixed any caller "+row.name);call(current(row.name),"ranknmmad3128_any",scope.any);}
 call(current("ranknmmad3128_gc_selected"),"ranknmmad3128_selected",scope.selected);
 const audit=current("ua2019_dtype_original_gradient_audit");
 function interval(body,a,b){const first=body.indexOf("block "+a+"("),last=body.indexOf("block "+b+"(",first+1);need(first>=0&&last>first,"complete audit interval "+a);return body.slice(first,last);}
 const auditDonor=donors[audit.name];
 edit(audit,interval(audit.complete_derived,"b31","b32"),interval(auditDonor,"b31","b32"),"all binding and shared census before416");
 edit(audit,interval(audit.complete_derived,"b47","b50"),interval(auditDonor,"b47","b50"),"defer descriptor416 count");
 edit(audit,'  v392:u64 = call(v379,v391) {"function":"ranknshared3230_audit_load"}\n','  v392:u64 = call(v379,v391) {"function":"getw"}\n',"raw read after completed416 count");
 need(audit.complete_derived===auditDonor,"exact previously reviewed audit prerequisite");
 const replacements=Object.values(items).filter(r=>r.kind==="replacement");
 need(replacements.length===30&&additions.length===5,"exact30 replacements and5 additions");
 need(eq(replacements.map(r=>r.name).sort(),[...x.normal_replacement_names].sort()),"exact locked replacement roster");
 for(const name of x.protected_current_function_names)need(!items[name],"no replacement of protected current body "+name);
 const beforeClosure=Object.fromEntries(x.complete_current_closure_names.map(n=>[n,original[n]])),afterClosure={...beforeClosure};
 for(const row of Object.values(items)){
  let inverse=row.complete_derived;
  for(const stage of [...row.stages].reverse()){need(P.count(inverse,stage.after)===1,"unique reverse stage "+row.name);inverse=inverse.replace(stage.after,stage.before);}
  need(inverse===row.complete_original,"complete function inverse "+row.name);
  row.derived=identity(row.complete_derived);
  P.originalFunctionChecks(row.name,row.complete_derived);
  const parsed=P.strictSource("hia-asm.v1 hepta.hia.program.v8 normal_retained_one\n"+row.complete_derived);
  need(parsed.functions===1&&parsed.order[0]===row.name,"one complete derived definition "+row.name);
  row.ABI=parsed.signatures[row.name];
  const beforeParsed=P.strictSource("hia-asm.v1 hepta.hia.program.v8 normal_retained_one\n"+row.complete_original);
  need(eq(row.ABI,beforeParsed.signatures[row.origin_name]),"unchanged complete ABI "+row.name);
  if(row.kind==="replacement")need(Object.hasOwn(beforeClosure,row.name),"replacement belongs to complete current closure "+row.name);
  afterClosure[row.name]=row.complete_derived;
 }
 const graph=P.callGraph(beforeClosure,afterClosure);
 const header="hia-asm.v1 hepta.hia.program.v8 main3722_normal_retained_closure\n";
 const currentParsed=P.strictSource(header+Object.values(beforeClosure).join(""));
 const candidateParsed=P.strictSource(header+Object.values(afterClosure).join(""));
 need(currentParsed.functions===589&&candidateParsed.functions===594,"complete current and candidate function closure census");
 need(eq(identity(x.complete_original_rng03),x.rng03_identity),"complete original rng03");
 const exportMatch=/^hia-asm[^\n]+\nexports\(([^\n]*)\)\n/.exec(x.complete_original_rng03);
 need(!!exportMatch,"original rng export declaration");
 const exportNames=exportMatch[1].split(",");
 const rngNoExports=x.complete_original_rng03.replace("exports("+exportMatch[1]+")\n","");
 const rngParsed=P.strictSource(rngNoExports);
 const external={};for(const n of x.unchanged_external_names){need(exportNames.includes(n)&&Object.hasOwn(rngParsed.definitions,n),"actual rng exported provider "+n);external[n]=rngParsed.signatures[n];}
 const reachable=new Set(),externalSeen=new Set(),queue=[...replacements.map(x=>x.name),...additions];
 while(queue.length){const n=queue.pop();if(reachable.has(n))continue;reachable.add(n);
  if(!afterClosure[n]){need(Object.hasOwn(external,n),"no missing descendant "+n);externalSeen.add(n);continue;}
  for(const target of candidateParsed.calls[n])queue.push(target);
 }
 need(eq([...externalSeen].sort(),[...x.unchanged_external_names].sort()),"exact two unchanged external numeric exports");
 const completeCalls=[];
 const sigs={...candidateParsed.signatures,...external};
 function declarations(raw){
  if(!raw)return [];
  return raw.replace(/^\(/,"").replace(/\)$/,"").split(",").map(x=>{const m=/^([A-Za-z_][A-Za-z0-9_]*):([A-Za-z_][A-Za-z0-9_]*)$/.exec(x.trim());need(!!m,"complete typed declaration");return [m[1],m[2]];});
 }
 for(const row of Object.values(items)){
  const body=row.complete_derived,types={};
  const fn=/^fn [^(]+\(([^)]*)\)/.exec(body);for(const [n,t]of declarations(fn[1]))types[n]=t;
  for(const m of body.matchAll(/^block \w+\(([^)]*)\)/gm))for(const [n,t]of declarations(m[1]))types[n]=t;
  for(const line of body.split("\n"))if(line.startsWith("  ")&&line.includes(" = ")){const lhs=line.slice(2,line.indexOf(" = ")).trim();if(lhs!=="_")for(const [n,t]of declarations(lhs))types[n]=t;}
  for(const m of body.matchAll(/^  (.+?) = call\(([^)]*)\) \{"function":"([^"]+)"\}$/gm)){
   const target=m[3],sig=sigs[target];need(!!sig,"complete callee signature "+row.name+" -> "+target);
   const args=m[2]?m[2].split(","):[],argumentTypes=args.map(n=>types[n]);
   need(eq(argumentTypes,sig[0]),"all call argument types "+row.name+" -> "+target);
   const results=m[1]==="_"?null:declarations(m[1]).map(x=>x[1]);
   if(results)need(eq(results,sig[1]),"all call result types "+row.name+" -> "+target);
   completeCalls.push({function:row.name,target,arguments:args,argument_types:argumentTypes,result_types:results,ABI:sig});
  }
 }
 for(const n of validators){
  const b=items[n].complete_derived;
  need(b.includes('{"function":"main3692dag_ranknretain_v1_binding"}')&&b.includes("retained_original_state")&&b.includes("retained_binding_valid"),"binding replaces zero-only retained fields "+n);
 }
 for(const n of captures)need(items[n].complete_derived.includes('{"function":"main3692dag_ranknretain_v1_capture"}'),"capture at original guarded matmul boundary "+n);
 const gate=items.ranknf64partial_retained_gate.complete_derived;
 need(gate.includes("compare.eq(selected_flag,selected_one)")&&gate.includes('{"function":"'+scope.node+'"}'),"active row56 requires exact1 plus full compatible matmul");
 need(items.gradient_assign.complete_derived.slice(items.gradient_assign.complete_derived.indexOf("block start(s:mutbuf,node:u64,gradient:u64)"))===original.gradient_assign.slice(original.gradient_assign.indexOf("block start(s:mutbuf,node:u64,gradient:u64)")),"entire main owned-aware nonzero/fallback assignment tail");
 for(const n of ["retained_enable","softmin_output_previous_retained_enable","retained_query"])need(items[n].stages.length===1,"public setter/getter only exact lookup change "+n);
 need(items[scope.grad_get].complete_derived.includes('{"function":"native_softmin_protocol_public_count"}')&&items[scope.grad_get].complete_derived.includes('{"function":"native_softmin_protocol_public_acquire"}'),"original public count codec and actual acquire preserved");
 const newNames=additions.map(n=>items[n].name);
 need(!newNames.some(n=>n.startsWith("retainedfreed57_"))&&!Object.keys(items).some(n=>n==="state_header"),"error-commit helper and default-scalar header not installed or replaced");
 const bodyOrder=[...x.normal_replacement_names,...additions];
 const fragment="hia-asm.v1 hepta.hia.program.v8 main3722_normal_retained_fragment\n"+bodyOrder.map(n=>items[n].complete_derived).join("");
 const scopedFragment=P.strictSource(fragment);
 need(scopedFragment.functions===35,"complete35-function patch fragment");
 const report={
  schema:"heptatorch.main3722.normal-retained-source-review.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_WHOLE_AND_RUNTIME_PENDING",
  source:x.current_source,source_publication:x.current_publication,planned_source_function_count:3727,
  replacement_count:30,addition_count:5,complete_replacement_names:x.normal_replacement_names,complete_addition_names:additions,
  complete_derivations:bodyOrder.map(n=>items[n]),fragment:identity(fragment),
  original_closure_functions:589,candidate_closure_functions:594,complete_callee_graph:graph,
  complete_derived_call_ABI_records:completeCalls,exported_support:Object.fromEntries(Object.entries(external).map(([n,s])=>[n,{module:x.rng03_identity,ABI:s,complete_body_identity:identity(rngParsed.definitions[n])}])),
  protected_current_bodies:Object.fromEntries(x.protected_current_function_names.map(n=>[n,identity(original[n])])),
  complete_unchanged_closure_bodies:Object.fromEntries(Object.entries(beforeClosure).filter(([n])=>!items[n]).map(([n,b])=>[n,identity(b)])),
  scope:{
   normal_retained_routes:"Public93/94 lookup, public91 actual repeated acquire, public92 target/clear, typed binding/census, normal matmul capture and active retained gate, and all ten exact current any callers.",
   main_preservation:"Four owned-aware wrappers, original main node/selected, MSE gradient_direct and current default-scalar header/command remain complete unchanged bodies. Their declared caller changes are explicit, not a blanket behavioral equivalence claim.",
   partial142:"Original public142 and Owner error/retry routing is not replaced. The shared partial worker gains the fixed donor retained matmul capture/active gate; old non-retained and retained partial behavior requires direct regression.",
   errors:"Four freed-root helpers and 23247-byte Owner are not installed. Old exclusion-domain semantic binding is a separate required stage.",
   scratch:"Audit binding/shared census completes before416 accumulation. Compatible graph validation temporarily writes and clears416 on normal return; no read-only or trap-cleanup claim."
  },
  required_regression:[
   "Empty Owner public initialization, public60080 set4, explicit F32 graph; default4 unchanged through every successful, decline, real growth retry, and refused frame.",
   "Original public93/94/91/92 retained lifecycle; three backward generations, old held gradients, repeated acquire, shared binding census, all releases and final empty ownership.",
   "Full F32 single/double/extended and original F64 matmul capture, retained flag gates, seed2, Version6, released-Saved7/legacy10 and old partial142 transaction paths without injecting Owner.",
   "Original main owned optimizer/loss/MSE/default-scalar paths and actual callers of30 changed bodies; complete response and whole committed Owner comparisons."
  ],
  checks:checks.length,complete_checks:checks,whole_source_composed:false,HIA_VM_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"
 };
 return {complete_fragment:fragment,report};
}
