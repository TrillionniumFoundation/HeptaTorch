async function reviewExp6FinalBinding(I,read,U,T,G,capture){
 const checks=[],reads=[];function need(v,label){checks.push({label,pass:!!v});if(!v){capture("failure",JSON.stringify({label,checks,reads},null,2)+"\n");throw Error(label);}}
 const stable=v=>Array.isArray(v)?v.map(stable):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,stable(v[k])])):v;
 const eq=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b));
 async function R(p,label){const raw=await read(p,label);need(typeof raw==="string"&&eq(U.identity(raw),{bytes:p.bytes,sha256:p.sha256})&&G.gitBlob(T.encode(raw))===p.blob_sha,"whole "+label);reads.push({label,...p});return raw;}
 function verifyRaw(raw,p,label){need(eq(U.identity(raw),{bytes:p.bytes,sha256:p.sha256})&&G.gitBlob(T.encode(raw))===p.blob_sha,"entire contained body "+label);}
 const author=JSON.parse(await R(I.author_ready,"author Ready")),ledger=JSON.parse(await R(I.author_ledger,"complete four-file and workflow transaction")),source=JSON.parse(await R(I.interface_input,"independent input")),roster=JSON.parse(await R(source.complete_production_roster,"whole103 roster"));
 need(eq(author.production_delta.complete_roster.blob_sha,source.complete_production_roster.blob_sha)&&author.production_delta.paths===103&&author.production_delta.bytes===39440648,"exact final103 production parent");
 const counts={};const transactions=[];
 for(const f of ledger.text_files){
  verifyRaw(f.complete_before,f.before,f.name+" before");verifyRaw(f.complete_after,f.after,f.name+" after");
  const afterKey=f.name==="preflight/verify.py"?"verify.py":f.name,pin=source.files[afterKey];need(pin.blob_sha===f.after.blob_sha&&pin.bytes===f.after.bytes&&pin.sha256===f.after.sha256,"final reviewed source unchanged "+f.name);
  let forward=f.complete_before;
  for(const[i,e]of f.complete_edits.entries()){need(e.ordinal===i&&Number.isSafeInteger(e.offset)&&e.offset>=0&&forward.slice(e.offset,e.offset+e.before.length)===e.before,"exact staged coordinate before "+f.name+" "+i);forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);}
  need(forward===f.complete_after,"whole forward "+f.name);
  let reverse=f.complete_after;for(const e of [...f.complete_edits].reverse()){need(reverse.slice(e.offset,e.offset+e.after.length)===e.after,"exact staged inverse "+f.name+" "+e.ordinal);reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);}
  need(reverse===f.complete_before,"whole reverse "+f.name);
  counts[f.name]=f.complete_edits.length;transactions.push({name:f.name,before:f.before,after:f.after,edits:f.complete_edits.length,whole_forward:true,whole_reverse:true});
 }
 need(eq(counts,{"compose.py":29,"prepare.py":11,"partition.py":7,"preflight/verify.py":23}),"all70 staged text-coordinate edits preserved");
 const w=ledger.workflow,b=JSON.parse(w.complete_before),a=JSON.parse(w.complete_after),edits=w.complete_value_edits;
 need(edits.length===15&&G.gitBlob(T.encode(w.complete_before))===source.original.workflow.blob_sha&&G.gitBlob(T.encode(w.complete_after))===source.files["workflow.yml"].blob_sha,"whole exact workflow before/after");
 const apply=(base,reverse)=>{const x=JSON.parse(JSON.stringify(base));for(const e of reverse?[...edits].reverse():edits){let p=x;for(const k of e.path.slice(0,-1))p=p[k];const k=e.path.at(-1),want=reverse?e.after:e.before;need(eq(p[k],want),"exact WF "+(reverse?"inverse ":"forward ")+e.path.join("."));p[k]=reverse?e.before:e.after;}return JSON.stringify(x,null,2)+"\n";};
 need(apply(b,false)===w.complete_after&&apply(a,true)===w.complete_before,"entire WF both directions");
 need(a.jobs.source_preflight.steps.length===7&&b.jobs.source_preflight.steps.length===7,"whole seven actual steps");
 const results={};for(const[name,p]of Object.entries(I.final_results)){const raw=await R(p,"independent result "+name);results[name]={pin:p,value:JSON.parse(raw)};}
 need(results.metadata.value.checks===682&&results.interfaces.value.checks===177&&results.source_parts.value.checks===57&&results.delta.value.checks===621,"all current independent result populations");
 for(const[name,r]of Object.entries(results))need(r.value.qualification==="HOLD","independent "+name+" retains HOLD");
 need(results.source_parts.value.whole_source.bytes===author.source.candidate.bytes&&results.source_parts.value.whole_source.sha256===author.source.candidate.sha256,"all17 source copies match independently reconstructed aggregate");
 need(results.interfaces.value.complete_partition_transaction.edits.length===8&&transactions.find(r=>r.name==="partition.py").edits===7,"independent eight literal edits and author seven combined coordinate edits both exact; no count conflation");
 need(results.metadata.value.source_inputs.total===307&&author.current_executable_source_entry.complete_fixed_inputs===307,"all actual fixed source inputs");
 need(author.source.all_calls===43561&&author.source.external_calls===32729&&author.source.objects===64&&author.source.imports===6085,"fixed whole graph census");
 const result={schema:"heptatorch.main3908-exp.independent-final-source-binding.v1",status:"PASS_COMPLETE_SOURCE_BINDINGS_ONLY",author_ready:I.author_ready,complete_original_ledger:I.author_ledger,production_roster:source.complete_production_roster,complete_text_transactions:transactions,whole_workflow_transaction:{edits:15,steps:7,forward:true,reverse:true},complete_prior_results:Object.fromEntries(Object.entries(results).map(([k,v])=>[k,v.pin])),checks:checks.length,complete_checks:checks,complete_reads:reads,execution:{Python:false,native:false,payload:false,log:false,refs:false},actual_CPython_or_native_receipt:null,qualification:"HOLD"};
 const raw=JSON.stringify(result,null,2)+"\n";capture("result",raw);return raw;
}
