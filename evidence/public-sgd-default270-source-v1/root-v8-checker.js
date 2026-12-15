function checkInverse(row,H){const need=(x,m)=>{if(!x)throw Error(m)},pin=t=>({bytes:H.utf8(t).length,sha256:H.sha256(H.utf8(t)),git_blob_sha1:H.gitBlob(H.utf8(t))});if(row.before_pin)for(const side of ["before","after"]){const p=pin(row[side]);need(Object.keys(p).every(k=>p[k]===row[side+"_pin"][k]),"whole "+side+" pin");}const spans=row.edits[0]?.before_range;if(spans){let a=row.before.match(/[^\n]*\n|[^\n]+$/g)||[],b=row.after.match(/[^\n]*\n|[^\n]+$/g)||[];for(const e of [...row.edits].reverse()){let[i,j]=e.before_range;need(a.slice(i,j).join("")===e.before,"full before span");a.splice(i,j-i,...(e.after.match(/[^\n]*\n|[^\n]+$/g)||[]));[i,j]=e.after_range;need(b.slice(i,j).join("")===e.after,"full after span");b.splice(i,j-i,...(e.before.match(/[^\n]*\n|[^\n]+$/g)||[]));}need(a.join("")===row.after&&b.join("")===row.before,"whole two-way span");}else{let t=row.before;for(const e of row.edits){need(t.split(e.before).length-1===e.count,"exact forward count");t=t.split(e.before).join(e.after);}need(t===row.after,"whole forward");for(const e of [...row.edits].reverse()){need(t.split(e.after).length-1===e.count,"exact reverse count");t=t.split(e.after).join(e.before);}need(t===row.before,"whole reverse");}return row.edits.length;}

function reproduceDefault270NarrowPeer(R,H,inverse){
 const need=(v,m)=>{if(!v)throw Error(m)};
 const pin=t=>{need(typeof t==="string","whole UTF8 text");const b=H.utf8(t);return {bytes:b.length,sha256:H.sha256(b),git_blob_sha1:H.gitBlob(b)}};
 const canon=x=>JSON.stringify(x,function(k,v){return v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.keys(v).sort().map(k=>[k,v[k]])):v});
 const same=(a,b,m)=>need(canon(a)===canon(b),m);
 const record=(f,n)=>{const p=pin(f.text);for(const k of Object.keys(p))need(p[k]===f[k],n+" "+k);return p};
 const files={};for(const [n,f]of Object.entries(R.files))files[n]=record(f,n);need(Object.keys(files).length===8,"eight complete final files");
 const adapter={};for(const f of R.fixed_adapter16){need(!(f.path in adapter),"unique adapter path");adapter[f.path]=record(f,f.path)}need(Object.keys(adapter).length===16,"sixteen complete fixed adapter inputs");
 const ancestors={};for(const f of R.full_ancestor_configs)ancestors[f.path]=record(f,f.path);need(Object.keys(ancestors).length===7,"seven complete ancestors");
 const d=(x,n)=>{const before=typeof x.before==="string"?x.before:x.before.text,after=typeof x.after==="string"?x.after:x.after.text;if(typeof x.before!=="string")record(x.before,n+" before");if(typeof x.after!=="string")record(x.after,n+" after");return inverse({before,after,edits:x.edits},H)};
 const counts={original_workflow:d(R.whole_workflow_derivation,"workflow"),core_population:d(R.core_population_delta,"core"),final_supervisor:d(R.final_safety_derivation.supervise,"supervisor"),final_workflow:d(R.final_safety_derivation.workflow,"final workflow")};
 need(counts.original_workflow===19&&counts.core_population===1&&counts.final_supervisor===4&&counts.final_workflow===1,"complete declared edit populations");
 need(R.whole_workflow_derivation.after.text===R.final_safety_derivation.workflow.before.text,"whole workflow chain");
 need(R.final_safety_derivation.workflow.after.text===R.files["workflow.yml"].text&&R.final_safety_derivation.supervise.after.text===R.files["supervise.py"].text&&R.core_population_delta.after===R.files["core.py"].text,"current executed endpoints");
 const cb=R.final_safety_derivation.config.before,ca=R.final_safety_derivation.config.after;record(cb,"config before");record(ca,"config after");need(ca.text===R.files["config.json"].text,"complete config endpoint");const bc=JSON.parse(cb.text),ac=JSON.parse(ca.text);bc.files["supervise.py"]=ac.files["supervise.py"];same(bc,ac,"only files.supervise.py changes");
 for(const [n,p]of Object.entries(ac.files))same(p,files[n],"whole outer file binding "+n);
 need(Object.keys(ac.repository_inputs).length===162&&Object.keys(ac.files).length===6&&ac.complete_fixed_input_count===170,"noncircular finite170 complete input union");
 for(const [n,p]of Object.entries(adapter))same(ac.repository_inputs["tools/ci/public_sgd_default270_v1/"+n],p,"unchanged sixteen source binding "+n);
 const at=JSON.parse(R.fixed_adapter16.find(f=>f.path==="source-contract.json").text);same(ac.adapter_contract,adapter["source-contract.json"],"whole adapter contract");
 for(const [n,p]of Object.entries(at.files))same(p,adapter[n],"original exact adapter local body "+n);
 need(ac.actual_new_native===null&&ac.actual_new_Torch===null&&ac.actual_new_qualification===null,"no actual run prefill");
 same(ac.formal,{functions:2090,units:38,per_cold_processes:39,dual_cold_processes:78,artifacts:120},"actual finite source/cold gate");
 same(ac.scope,{original_cases:270,unchanged_consumers:267,migrated_SGD_consumers:3,original_steps_each:6,original_refusals:14,legacy_frames:281,original_SGD_queries:21,original_SGD_values:63,Version_exceptions_allowed:0},"unchanged explicit migration denominator");
 need(ac.process_timeout_seconds===1800&&ac.minimum_free_bytes===(512*1024*1024),"unchanged process and capture bound");
 const w=R.files["workflow.yml"].text;
 need(w.split(ca.sha256).length-1===9,"all nine final config bindings");
 need(w.includes('--phase execute')&&w.includes('--phase reread --replay-output'),'two separate actual and pure workflow phases');
 const s=R.files["supervise.py"].text;
 for(const t of ['process.execute(wanted, process_directory, 1800, cwd=repository)','bound.bind(torch_python.resolve(strict=True))','physical == original["physical_readback"]','core.stable(output / "qualification.json") == (original_raw, original_record)'])need(s.includes(t),"full supervisor predicate "+t);
 need(adapter["stream_inputs.py"].git_blob_sha1==="1f475d5b7cfcd1a564f3b4c8dfc7372736bbf50b","strict v4 trailing-comma guards unchanged");
 return {schema:"heptatorch.runtime-validation.default270-final8-narrow-peer-reproduction.v1",status:"PASS_STATIC_WHOLE_SOURCE_AND_INVERSE_ONLY",files,adapter,ancestors,edit_counts:counts,complete_fixed_input_count:170,derived_parent_members:[10,45],original_parent_source_counts:[87,172],scope:ac.scope,actual_product:null,actual_Torch:null,old64866_replayed:false,no_native_Torch_SOURCE_cold_or_CI_execution:true};
}
