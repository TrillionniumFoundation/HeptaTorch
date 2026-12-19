function reviewWholeMain3727(files,normalFiles,priorFacts,I,P){
 const checks=[],need=(ok,label,details)=>{if(!ok)throw Error("whole3727 root: "+label);checks.push({label,passed:true,...(details===undefined?{}:{details})});},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const index=JSON.parse(files["source-index.json"]),reportIndex=JSON.parse(files["complete-composition-index.json"]),normal=JSON.parse(normalFiles["source-review.json"]);
 function joinParts(rows,name,pin){
  let offset=0;const pieces=[];
  for(let i=0;i<rows.length;i++){
   const r=rows[i],raw=files[name(i)];need(r.ordinal===i&&r.offset===offset&&typeof raw==="string"&&eq(I.identity(raw),{bytes:r.bytes,sha256:r.sha256}),"whole part "+name(i));
   offset+=r.bytes;pieces.push(raw);
  }
  const raw=pieces.join("");need(eq(I.identity(raw),pin)&&offset===pin.bytes,"entire joined "+name(0));return raw;
 }
 const source=joinParts(index.parts,n=>"aggregate.part-"+n+".hepta",index.source),reportRaw=joinParts(reportIndex.parts,n=>"complete-composition.part-"+n+".json.txt",reportIndex.complete),composition=JSON.parse(reportRaw);
 need(eq(index.source,{bytes:11992049,sha256:"98d165ad55f57230f8c56617aca23fde128e73682375fbddfc945ba818d36836"}),"fixed complete new source");
 need(eq(index.parent,priorFacts.source)&&eq(composition.source,index.source)&&eq(composition.parent,index.parent),"whole parent and child report bindings");
 const current=P.strictSource(source),changes=new Map(normal.complete_derivations.map(r=>[r.name,r])),oldOrder=priorFacts.core.map(r=>r.name),added=normal.complete_addition_names;
 need(current.functions===3727&&current.blocks===39639&&current.instructions===168497,"full actual census",{functions:current.functions,blocks:current.blocks,instructions:current.instructions});
 need(eq(current.order,[...oldOrder,...added]),"complete old function order and five exact additions");
 const before=[],after=[],pins={},protectedNames=Object.keys(normal.protected_current_bodies);let unchanged=0,changed=0;
 for(const fact of priorFacts.core){
  const name=fact.name,body=current.definitions[name],row=changes.get(name);
  need(typeof body==="string"&&eq(current.signatures[name],fact.ABI),"complete old function ABI "+name);
  const pin=I.identity(body);pins[name]=pin;
  if(row){need(row.kind==="replacement"&&body===row.complete_derived&&eq(I.identity(row.complete_original),fact.body),"exact changed original and full derived body "+name);before.push(row.complete_original);changed++;}
  else{need(eq(pin,fact.body),"entire unchanged main body "+name);before.push(body);unchanged++;}
  after.push(body);
 }
 need(changed===30&&unchanged===3692&&changes.size===35,"all replacement/addition counts");
 for(const name of added){const r=changes.get(name),body=current.definitions[name];need(r?.kind==="addition"&&body===r.complete_derived,"complete exact addition "+name);pins[name]=I.identity(body);}
 for(const name of protectedNames)need(eq(pins[name],normal.protected_current_bodies[name]),"protected full main body "+name);
 const header=source.slice(0,source.indexOf("\n")+1),parent=header+before.join("");
 need(eq(I.identity(parent),index.parent),"full parent independently reconstructed from actual child and exact original bodies");
 const old=P.strictSource(parent),graph=P.callGraph(old.definitions,current.definitions);
 need(eq(graph,composition.complete_call_graph)&&eq(graph,index.actual_current_whole_callees),"entire actual call graph and original external signatures");
 let global=source,coordinate=source;
 const transactions=[];
 for(const name of normal.complete_replacement_names){const r=changes.get(name),start=source.indexOf(r.complete_derived);need(start>=0&&source.split(r.complete_derived).length===2,"one exact whole child body location "+name);transactions.push({name,start,after:r.complete_derived,before:r.complete_original});}
 const append=added.map(n=>current.definitions[n]).join("");need(source.endsWith(append),"whole five-body append is exact final suffix");
 transactions.push({name:"complete-five-function-append",start:source.length-append.length,after:append,before:""});
 transactions.sort((a,b)=>a.start-b.start);
 for(let i=1;i<transactions.length;i++)need(transactions[i-1].start+transactions[i-1].after.length<=transactions[i].start,"complete inverse intervals do not overlap "+i);
 for(const t of [...transactions].reverse()){
  need(coordinate.slice(t.start,t.start+t.after.length)===t.after,"whole coordinate inverse context "+t.name);
  coordinate=coordinate.slice(0,t.start)+t.before+coordinate.slice(t.start+t.after.length);
  need(global.split(t.after).length===2,"whole global inverse unique context "+t.name);global=global.replace(t.after,t.before);
 }
 need(global===parent&&coordinate===parent,"both complete independent inverses restore exact whole parent");
 let forward=parent;
 for(const name of normal.complete_replacement_names){const r=changes.get(name);need(forward.split(r.complete_original).length===2,"complete independent forward context "+name);forward=forward.replace(r.complete_original,r.complete_derived);}
 forward+=append;need(forward===source,"independent full original-to-current forward equal");
 const structure=[];for(const name of current.order){const r=P.originalFunctionChecks(name,current.definitions[name]);structure.push({name,...r});}
 need(structure.length===3727,"all complete original per-function block, SSA and control arity checks");
 const reverse=(parsed,roots)=>{
  const incoming=new Map(parsed.order.map(n=>[n,[]]));for(const n of parsed.order)for(const t of parsed.calls[n])if(incoming.has(t))incoming.get(t).push(n);
  const seen=new Set(),todo=[...roots];while(todo.length){const n=todo.pop();if(seen.has(n))continue;seen.add(n);for(const c of incoming.get(n)||[])todo.push(c);}
  return parsed.order.filter(n=>seen.has(n)).map(name=>({name,body:I.identity(parsed.definitions[name]),direct_callers:incoming.get(name)}));
 };
 const previousCallers=reverse(old,normal.complete_replacement_names),currentCallers=reverse(current,[...normal.complete_replacement_names,...added]);
 need(eq(previousCallers,composition.complete_original_reverse_callers),"entire original reverse-call closure");
 need(eq(currentCallers,composition.complete_candidate_reverse_callers),"entire new reverse-call closure");
 need(composition.new_Owner_installed===false&&composition.error_commit_helpers_installed===false&&composition.qualification==="HOLD","exact retained scope");
 return{schema:"heptatorch.main3727.independent-whole-source-root-review.v1",status:"PASS_EXACT_WHOLE_SOURCE_ONLY",source:index.source,parent:index.parent,checks:checks.length,complete_checks:checks,functions:current.functions,blocks:current.blocks,instructions:current.instructions,replacements:changed,additions:added.length,unchanged_original_bodies:unchanged,complete_call_graph:graph,original_reverse_caller_count:previousCallers.length,current_reverse_caller_count:currentCallers.length,whole_forward_equal:true,whole_global_inverse_equal:true,whole_coordinate_inverse_equal:true,complete_source_function_checks:structure,all_original_body_hashes_compared:true,all_original_ABIs_compared:true,author_complete_report:reportIndex.complete,author_check_count:composition.checks,source_stage_check_count:normal.checks,scope:normal.scope,required_regression:normal.required_regression,new_Owner_installed:false,error_commit_helpers_installed:false,Python_executed:false,HIA_VM_executed:false,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
