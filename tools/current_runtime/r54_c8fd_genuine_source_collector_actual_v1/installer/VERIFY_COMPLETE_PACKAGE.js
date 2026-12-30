function reviewGenuinePackage(bundleRaw,ledgerRaw,originalMachine,priorSource,B,E) {
 const need=(x,m)=>{if(!x)throw Error(m);}, eq=(a,b)=>E(a)===E(b), p=x=>({bytes:x.bytes,sha256:x.sha256});
 const bundle=JSON.parse(bundleRaw),ledger=JSON.parse(ledgerRaw),files={},rows={};
 need(bundle.files.length===24&&bundle.complete_file_count===24&&bundle.complete_file_bytes===920921&&bundle.python_file_count===6,"24 files and complete size");
 for(const r of ledger.files){need(!rows[r.path],"unique ledger path");rows[r.path]=r;}
 let total=0,py=0;const inputRows=[];
 for(const r of bundle.files){need(rows[r.path]&&!files[r.path],"closed unique file path");const z=rows[r.path],raw=r.whole_utf8;need(eq(B.pin(raw),p(r))&&eq(p(r),p(z))&&B.gitsha(raw)===z.git_blob_sha,"complete file bytes and Git identity");files[r.path]=raw;total+=r.bytes;py+=r.path.endsWith(".py");inputRows.push({path:r.path,...B.pin(raw),git_blob:z.git_blob_sha});}
 need(total===920921&&py===6&&Object.keys(files).length===Object.keys(rows).length,"entire bundle closure");
 const get=n=>{const a=Object.entries(files).filter(([path])=>path.endsWith("/"+n));need(a.length===1,"unique basename "+n);return a[0][1];};
 function indexByte(s,n){let bytes=0,chars=0;for(const ch of s){if(bytes===n)return chars;bytes+=B.utf8(ch).length;chars+=ch.length;need(bytes<=n,"UTF8 boundary");}need(bytes===n,"UTF8 final offset");return chars;}
 function splice(s,offset,from,to){const i=indexByte(s,offset);need(s.slice(i,i+from.length)===from,"exact offset source span");return s.slice(0,i)+to+s.slice(i+from.length);}
 const sourceResults=[];
 const specs=[
 ["SOURCE_BINDING_WHOLE_INVERSE.json","SOURCE_COLD_BINDING.py",null],
 ["SOURCE_BINDING_FINAL_DATA_INVERSE.json","SOURCE_COLD_BINDING.py",priorSource],
 ["OPERATOR_SOURCE_CPU_WEIGHT_WHOLE_INVERSE.json","OPERATOR_SOURCE_CPU_WEIGHT.py",null],
 ["COLLECTOR_WHOLE_INVERSE.json","COLLECT_ACTUAL_SOURCE_BINDING.py",null],
 ["DRIVER_WHOLE_INVERSE.json","RUN_GENUINE_COLLECTOR.py",null],
 ["DRIVER_V5_TO_CURRENT_WHOLE_INVERSE.json","RUN_GENUINE_COLLECTOR.py",null],
 ["READONLY_BINDING_INVERSE.json","CURRENT_READONLY_MACHINE_BINDING.py",originalMachine]
 ];
 for(const [inverseName,target,beforeRaw] of specs){
  const inv=JSON.parse(get(inverseName));const before=beforeRaw??inv.before.whole_utf8,after=get(target);
  need(typeof before==="string"&&eq(B.pin(before),p(inv.before))&&eq(B.pin(after),p(inv.after)),"whole endpoints "+inverseName);
  if(inv.after.whole_utf8!==undefined)need(inv.after.whole_utf8===after,"whole after source");
  let current=before;
  const edits=inv.edits.map(x=>({offset:x.offset??x.offset_utf8,before:x.before??x.before_utf8,after:x.after??x.after_utf8,input:x.whole_before??x.input,output:x.whole_after??x.output}));
  for(const x of edits){need(eq(B.pin(current),p(x.input)),"entire forward input");current=splice(current,x.offset,x.before,x.after);need(eq(B.pin(current),p(x.output)),"entire forward output");}
  need(current===after,"entire source forward");
  for(const x of edits.slice().reverse()){need(eq(B.pin(current),p(x.output)),"entire reverse input");current=splice(current,x.offset,x.after,x.before);need(eq(B.pin(current),p(x.input)),"entire reverse output");}
  need(current===before,"entire source reverse");
  sourceResults.push({inverse:inverseName,target,edits:edits.length,before:B.pin(before),after:B.pin(after),whole_forward:true,whole_reverse:true,exact_offsets:true});
 }
 const metadataResults=[];
 for(const [inverseName,target] of [
 ["TEMPLATES_WHOLE_INVERSE.json","SOURCE_BINDING_UNBOUND_TEMPLATES.json"],
 ["HELPER_CUSTODY_WHOLE_INVERSE.json","COMPLETE_HELPER_CUSTODY.json"],
 ["COLLECTION_INPUTS_WHOLE_INVERSE.json","COLLECTION_INPUTS.json"],
 ["CALLER_REQUEST_WHOLE_INVERSE.json","CALLER_REQUEST.json"],
 ["LAUNCH_WHOLE_INVERSE.json","LAUNCH.json"]]){
  const inv=JSON.parse(get(inverseName)),before=inv.before.whole_utf8,after=get(target);
  need(eq(B.pin(before),p(inv.before))&&eq(B.pin(after),p(inv.after))&&inv.after.whole_utf8===after,"whole metadata endpoints");
  let obj=JSON.parse(before);
  function apply(x,reverse){let parent=obj;need(x.path.length>0,"nonempty leaf path");for(const k of x.path.slice(0,-1)){need(parent&&typeof parent==="object"&&Object.hasOwn(parent,k),"complete leaf parent");parent=parent[k];}
   const k=x.path.at(-1),from=reverse?"after":"before",to=reverse?"before":"after";
   need(Object.hasOwn(parent,k)===x[from+"_present"],"leaf prior presence");
   if(x[from+"_present"])need(eq(parent[k],x[from]),"entire prior leaf");
   if(x[to+"_present"])parent[k]=JSON.parse(JSON.stringify(x[to]));else delete parent[k];
  }
  inv.complete_leaf_edits.forEach(x=>apply(x,false));need(eq(obj,JSON.parse(after)),"complete metadata forward object");
  inv.complete_leaf_edits.slice().reverse().forEach(x=>apply(x,true));need(eq(obj,JSON.parse(before)),"complete metadata inverse object");
  metadataResults.push({inverse:inverseName,target,edits:inv.complete_leaf_edits.length,before:B.pin(before),after:B.pin(after),whole_forward_object:true,whole_reverse_object:true,raw_before_and_after_preserved:true,paths:inv.complete_leaf_edits.map(x=>x.path)});
 }
 const custody=JSON.parse(get("COMPLETE_HELPER_CUSTODY.json")),driver=get("RUN_GENUINE_COLLECTOR.py"),guard=get("ORIGINAL_NO_EFFECTS.py");
 for(const n of ["original_caller","original_executor","unchanged_collector","current_collector","standalone_guard"]){const r=custody[n];need(eq(B.pin(r.whole_utf8),p(r)),"whole custody source "+n);if(r.git_blob)need(B.gitsha(r.whole_utf8)===r.git_blob,"custody source Git");}
 need(custody.current_collector.whole_utf8===get("COLLECT_ACTUAL_SOURCE_BINDING.py")&&custody.standalone_guard.whole_utf8===guard,"whole current code custody");
 need(eq(custody.collector_whole_inverse,JSON.parse(get("COLLECTOR_WHOLE_INVERSE.json"))),"whole collector inverse custody");
 const helperResults=[];
 for(const r of custody.complete_helper_spans){const origin=custody[r.origin==="caller"?"original_caller":"original_executor"].whole_utf8,destination=r.destination==="driver"?driver:guard;
  need(eq(B.pin(r.whole_utf8),p(r))&&origin.includes(r.whole_utf8)&&destination.includes(r.whole_utf8),"complete unchanged helper");
  const i=indexByte(origin,r.offset);need(origin.slice(i,i+r.whole_utf8.length)===r.whole_utf8,"original helper exact offset");
  helperResults.push({origin:r.origin,destination:r.destination,offset:r.offset,...p(r),original_exact:true,current_exact:true});
 }
 const request=JSON.parse(get("CALLER_REQUEST.json")),collection=JSON.parse(get("COLLECTION_INPUTS.json")),launch=JSON.parse(get("LAUNCH.json")),templates=JSON.parse(get("SOURCE_BINDING_UNBOUND_TEMPLATES.json"));
 for(const r of [request.driver,request.collection_request,request.helper_custody,request.whole_inverse,request.guard,collection.binding,collection.templates,templates.source_contract_template.machine_binding,templates.source_contract_template.operator_records]){
  need(Object.hasOwn(files,r.path)&&eq(B.pin(files[r.path]),p(r)),"installed exact reference "+r.path);
 }
 need(launch.stdin===get("CALLER_REQUEST.json")&&eq(launch.args,["-I","-S","-B",request.driver.path]),"exact whole launch stdin and argv");
 need(eq(request.resource,{cpu_seconds:15,alarm_seconds:30,timeout_seconds:35,memory_max_bytes:536870912})&&launch.timeout_seconds===35&&launch.memory_max_bytes===536870912&&launch.nice===19&&!Object.hasOwn(launch,"cpu_quota_percent"),"original collector limits");
 need(templates.request_template.ready===false&&templates.request_template.source_contract===null&&templates.source_contract_template.ready===false,"no invented positive contract");
 need(eq(templates.source_contract_template.machine_request,JSON.parse(get("READONLY_REQUEST.ready.json"))),"complete machine request equality");
 return {schema:"r54.c8fd.genuine-collection-independent-whole-package-review.v1",status:"PASS_COMPLETE_BYTES_INVERSES_REFERENCES_PREPARED_ONLY",input_bundle:B.pin(bundleRaw),input_ledger:B.pin(ledgerRaw),files:inputRows,complete_files:24,complete_bytes:total,python_files:py,source_inverses:sourceResults,metadata_inverses:metadataResults,unchanged_helpers:helperResults,collector_budget:request.resource,create_only_install_pending:true,python_AST_executed:false,genuine_request_generated:false,full_binding_executed:false,original32_executed:false,H_process_started:false};
}
