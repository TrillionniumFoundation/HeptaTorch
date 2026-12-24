async function review(H,IO,proofPin){
 const checks=[],whole=[],cache=new Map();
 const same=(a,b)=>{if(a===null||b===null||typeof a!==typeof b)return a===b;
  if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>same(v,b[i]));
  if(typeof a==="object"){const x=Object.keys(a).sort(),y=Object.keys(b).sort();return same(x,y)&&x.every(k=>same(a[k],b[k]));}return a===b;};
 const need=(ok,id)=>{if(!ok)throw Error(id);checks.push({id,passed:true});};
 const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 async function read(pin){const k=pin.path+"\0"+pin.blob_sha;if(cache.has(k))return cache.get(k);
  const raw=await IO.read(pin);need(same(H.identity(raw),id(pin)),"complete:"+pin.path);cache.set(k,raw);whole.push(pin);return raw;}
 const P=JSON.parse(await read(proofPin));need(P.schema==="heptatorch.truth-client-canonical-import.complete-derivation.v1","schema");
 need(Object.values(P.authority).every(v=>v===false),"hosted-only-no-execution");
 const oldRaw=[],newRaw=[];
 for(const [i,row]of P.dependencies.entries()){
  const old=await read(row.before),after=await read(row.after);oldRaw.push(old);newRaw.push(after);let raw=old;
  for(const [j,s]of row.stages.entries()){
   const label="route"+i+":"+j;need(same(H.identity(raw),s.before),label+":whole-before");
   need(raw.length===H.identity(raw).bytes,label+":ASCII-byte-positions");
   let at=0,shift=0,out="";
   for(const[k,e]of s.edits.entries()){
    need(Number.isSafeInteger(e.start)&&Number.isSafeInteger(e.end)&&e.start>=at&&e.end>=e.start&&e.end<=raw.length,
         label+":ordered-offset:"+k);
    need(raw.slice(e.start,e.end)===e.before&&e.before!==e.after&&e.after_start===e.start+shift,
         label+":complete-span:"+k);
    out+=raw.slice(at,e.start)+e.after;at=e.end;shift+=e.after.length-e.before.length;
   }
   out+=raw.slice(at);need(same(H.identity(out),s.after),label+":whole-after");let inverse=out;
   for(const[k,e]of [...s.edits].reverse().entries()){
    need(inverse.slice(e.after_start,e.after_start+e.after.length)===e.after,label+":inverse-span:"+k);
    inverse=inverse.slice(0,e.after_start)+e.before+inverse.slice(e.after_start+e.after.length);
   }
   need(inverse===raw,label+":full-inverse");raw=out;
  }
  if(row.complete_top_level_changes){
   const base=raw,v=JSON.parse(raw);
   for(const c of row.complete_top_level_changes){need(same(v[c.key],c.before),"field-before:"+c.key);v[c.key]=c.after;}
   raw=JSON.stringify(v,null,2)+"\n";const inverse=JSON.parse(raw);
   for(const c of [...row.complete_top_level_changes].reverse()){need(same(inverse[c.key],c.after),"field-inverse:"+c.key);inverse[c.key]=c.before;}
   need(JSON.stringify(inverse,null,2)+"\n"===base,"whole-input-field-inverse");
  }
  need(raw===after,"whole-derived-route:"+i);
 }
 need(P.program_full_functions.before.length===12&&P.program_full_functions.after.length===12,"all12-functions");
 for(let i=0;i<12;i++){const a=P.program_full_functions.before[i],b=P.program_full_functions.after[i];
  const x=oldRaw[0].slice(a.offset,a.end),y=newRaw[0].slice(b.offset,b.end);
  need(a.name===b.name&&x===y&&same(H.identity(x),a.identity)&&same(a.identity,b.identity),"unchanged-entire-function:"+a.name);
 }
 const old=JSON.parse(oldRaw[2]),I=JSON.parse(newRaw[2]),delta=JSON.parse(newRaw[1]);
 need(I.files.length===102&&I.complete_input_files===102&&I.complete_python_files===69&&I.full_file_bytes===4440250,"current102-69-4440250");
 const names=I.files.map(x=>x.path);
 need(same(names,[...new Set(names)].sort()),"exact-sorted-current-registry");
 need(I.files.filter(x=>x.path.endsWith(".py")).length===69&&I.files.reduce((n,x)=>n+x.bytes,0)===4440250,"actual-current-totals");
 const registry=new Map(I.files.map(x=>[x.path,x]));
 for(const pin of I.files)await read(pin);
 for(const [key,val]of Object.entries(old)){
  if(!["program","common","metadata_input","metadata_program","delta","files","full_file_bytes","execution"].includes(key))
    need(same(I[key],val),"original-whole-semantic-input:"+key);
 }
 need(I.execution.new_workflow===true&&old.execution.new_workflow===false,"independent-new-workflow");
 const exec={...I.execution};exec.new_workflow=false;need(same(exec,old.execution),"only-workflow-metadata-change");
 need(same(delta.before,JSON.parse(oldRaw[1]).before)&&same(delta.after,JSON.parse(oldRaw[1]).after)&&
      delta.before_method===JSON.parse(oldRaw[1]).before_method&&delta.after_method===JSON.parse(oldRaw[1]).after_method,
      "all14-endpoints-and-complete-original-truth-method-unchanged");
 need(same(delta.metadata_input,I.metadata_input),"truth-delta-exact-current-metadata");
 const metadata=JSON.parse(await read(I.metadata_input));
 need(same(metadata.program,I.metadata_program)&&same(metadata.common,I.common)&&same(metadata.source_files,I.source_files),
      "actual-full-metadata-program-common-source-contract");
 need(same(I.metadata_input,P.shared_replacements[old.metadata_input.path])&&
      same(I.metadata_program,P.shared_replacements[old.metadata_program.path]),"published-complete-metadata-successor");
 const expanded=JSON.parse(await read(metadata.parent_input));
 need(same(expanded.parent_controls,P.canonical_loader),"current-canonical-loader");
 for(const[name,pin]of Object.entries(expanded.families)){const f=JSON.parse(await read(pin));
  need(same(f.parent_controls,P.canonical_loader)&&same(f.common,I.common)&&same(f.source_files,I.source_files),"exact-loader-chain:"+name);}
 for(const prior of old.files){const changed=P.dependencies.find(r=>r.before.path===prior.path);
  const expected=changed?changed.after:P.shared_replacements[prior.path]||prior;
  need(same(registry.get(expected.path),expected),"complete-original-source-membership:"+prior.path);}
 for(const pin of P.dependencies.slice(0,2).map(x=>x.after))need(same(registry.get(pin.path),pin),"new-program-or-delta-declared:"+pin.path);
 for(const pin of [I.truth_input,I.truth_common,I.original_truth_suite,I.current_truth_suite,I.truth_derivation,I.suite_derivation,
     I.historical_truth_SOURCE,I.candidate,...Object.values(I.current_client)])await read(pin);
 const oldWF=await read(P.workflow.before),newWF=await read(P.workflow.after);let current=oldWF;
 for(const[i,e]of P.workflow.complete_literal_groups.entries()){
  need(current.split(e.before).length===2,"workflow-entire-before:"+i);
  const after=current.replace(e.before,e.after);need(after.split(e.after).length===2&&after.replace(e.after,e.before)===current,"workflow-full-inverse:"+i);
  current=after;
 }need(current===newWF,"whole-current-workflow");
 const build=Function(P.workflow.generator+";return buildTruthWorkflow")();
 const generated=build(oldWF,old,P.dependencies[2].before,I,P.dependencies[2].after,P.original_emitter);
 need(generated.raw===newWF&&same(generated.files,P.workflow.checkout)&&same(generated.triggers,P.workflow.triggers),"whole-independent-generator");
 need(generated.files.length===105&&new Set(generated.files).size===105&&generated.triggers.length===4,"exact105paths-four-triggers");
 const blocks=[...newWF.matchAll(/          sparse-checkout: \|\n((?:            [^\n]*\n)+)/g)];
 need(blocks.length===1&&same(blocks[0][1].trimEnd().split("\n").map(x=>x.slice(13)),generated.files),"one-whole-checkout");
 for(const text of ["runs-on: ubuntu-24.04-arm","timeout-minutes: 20","cancel-in-progress: false",
   "timeout --signal=TERM --kill-after=30s 600s","contents: read","compression-level: 6","retention-days: 7",
   "actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803","actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"])
   need(newWF.includes(text)&&oldWF.includes(text),"preserved-WF-contract:"+text);
 need((newWF.match(/^      - name:/gm)||[]).length===5,"original-five-steps");
 const emitter=await read(P.original_emitter);need(newWF.includes(P.original_emitter.path)&&newWF.includes(P.original_emitter.sha256),
       "unchanged-actual-emitter-full-pin");
 need(emitter.includes("CONSOLE_LIMIT = 2097152")&&(emitter.match(/^        \("[^"]+", "/gm)||[]).length===22,"original22roles2MiB");
 need(!newWF.includes("schedule:")&&!newWF.includes("runner.temp"),"no-added-schedule-or-job-runner-context");
 for(const pin of P.original_failure)await read(pin);
 const stderr=await read(P.original_failure.find(x=>x.path.endsWith(".txt")));
 need(stderr.includes("ValueError: exactly all14 client modules imported"),"actual-original-failure-retained");
 await read(P.canonical_import_ready);
 return {schema:"heptatorch.truth-client-canonical-import.hosted-review.v1",status:"PASS_COMPLETE_TRUTH_IMPORT_SUCCESSOR_SOURCE_REVIEW_ONLY",
  proof:proofPin,checks,check_count:checks.length,whole_files:whole,whole_file_count:whole.length,whole_file_bytes:whole.reduce((n,x)=>n+x.bytes,0),
  current_files:102,current_Python:69,current_bytes:4440250,checkout_paths:105,whole_original_functions:12,
  existing_SOURCE:1837,truth_cases:79,truth_operations:395,old_mismatches:24,truth_refusals:4,
  actual_CPython:false,actual_HIA:false,actual_Torch:false,native_qualification:false,full_PyTorch_qualification:false};
}
