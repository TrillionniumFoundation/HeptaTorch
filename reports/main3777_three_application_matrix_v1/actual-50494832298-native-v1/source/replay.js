async function replayCurrent3777MatrixActualNativeReceipt(packet,readBlob){
 "use strict";
 if(packet.schema!=="heptatorch.current3777.matrix.actual-native.complete-replay-inputs.v1"||typeof readBlob!=="function")throw Error("exact replay packet and whole raw reader required");
 const repo=packet.repository_full_name,cache=new Map(),audit=new Map(),counts={full_identities:0,whole_report_equalities:0};
 const ip=packet.dependencies.identity,identityRaw=await readBlob(ip.blob_sha,ip.repository_full_name||repo);
 if(typeof identityRaw!=="string")throw Error("whole identity source missing");
 const U=new Function(identityRaw)(),id=U.identity;
 function need(ok,msg){if(!ok)throw Error(msg);}
 function equalPin(raw,p){const q=id(raw);need(q.bytes===p.bytes&&q.sha256===p.sha256,"whole bytes/SHA mismatch "+p.blob_sha);counts.full_identities++;}
 equalPin(identityRaw,ip);
 const firstKey=(ip.repository_full_name||repo)+"/"+ip.blob_sha;cache.set(firstKey,Promise.resolve(identityRaw));audit.set(firstKey,{repository_full_name:ip.repository_full_name||repo,blob_sha:ip.blob_sha,bytes:ip.bytes,sha256:ip.sha256});
 async function get(p){
  need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),"complete immutable locator");
  const repository=p.repository_full_name||repo,key=repository+"/"+p.blob_sha;
  if(!cache.has(key))cache.set(key,(async()=>{const raw=await readBlob(p.blob_sha,repository);need(typeof raw==="string","full UTF8 blob required");return raw;})());
  const raw=await cache.get(key);equalPin(raw,p);
  const row={repository_full_name:repository,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};
  if(audit.has(key))need(JSON.stringify(audit.get(key))===JSON.stringify(row),"conflicting same blob identity");
  audit.set(key,row);return raw;
 }
 async function mapRows(rows){
  const out=new Array(rows.length);
  for(let i=0;i<rows.length;i+=4){
   const results=await Promise.allSettled(rows.slice(i,i+4).map(get));
   const failures=[];for(let j=0;j<results.length;j++){if(results[j].status==="fulfilled")out[i+j]=results[j].value;else failures.push(rows[i+j].blob_sha+": "+String(results[j].reason||""));}need(failures.length===0,"whole reads failed: "+failures.join("; "));
  }return out;
 }
 const dkeys=Object.keys(packet.dependencies),draw=await mapRows(dkeys.map(k=>packet.dependencies[k])),dep=Object.fromEntries(dkeys.map((k,i)=>[k,draw[i]]));
 const parse=new Function(dep.strict_json)(),cp=JSON.parse(dep.codec_package);
 equalPin(cp.codec.source,{blob_sha:"fixed-original-codec-body",bytes:5115,sha256:"4bed8fdda28f8d8074e85250f163c7965f56c335330a6997bfa66169793827fe"});
 const codec=new Function(cp.codec.source)(),stream=new Function("return ("+dep.streaming_sha256+");")()(),utf8=new Function("return ("+dep.utf8+");")()();
 const transport=new Function("return ("+dep.transport+");")()(id,codec,parse,stream);
 const okeys=["run","jobs","artifacts","whole_log"],oraws=await mapRows(okeys.map(k=>packet.official[k])),official=Object.fromEntries(okeys.map((k,i)=>[k,oraws[i]]));
 const receive=new Function("return ("+dep.receive+");")(),got=receive(official,id,transport,parse,utf8);
 const expectedTransport=await get(packet.expected.transport_receipt),expectedPlan=await get(packet.expected.export_plan);
 need(JSON.stringify(got.receipt,null,2)+"\n"===expectedTransport,"complete1768-check current-matrix transport receipt must reproduce byte for byte");
 need(got.planRaw===expectedPlan,"entire original export index must reproduce byte for byte");
 need(packet.original_reports.length===81&&Object.keys(got.files).length===81,"exact81 complete original reports");
 need(new Set(packet.original_reports.map(r=>r.path)).size===81,"unique original report names");
 const originals=await mapRows(packet.original_reports);
 for(let i=0;i<packet.original_reports.length;i++){
  const r=packet.original_reports[i];need(Object.hasOwn(got.files,r.path)&&got.files[r.path]===originals[i],"complete original report bytes differ "+r.path);counts.whole_report_equalities++;
 }
 const sraw=await mapRows(packet.current_source_files),sources=Object.fromEntries(packet.current_source_files.map((r,i)=>[r.path,sraw[i]]));
 const fkeys=Object.keys(packet.fixed),fraw=await mapRows(fkeys.map(k=>packet.fixed[k])),fixed=Object.fromEntries(fkeys.map((k,i)=>[k,fraw[i]]));
 const review=new Function("return ("+dep.review+");")();
 const result=review({files:got.files,sources,fixed,current_source_roster:packet.current_source_files},id,parse);
 const expectedResult=await get(packet.expected.semantic_receipt);
 need(JSON.stringify(result,null,2)+"\n"===expectedResult,"complete172594-check current-matrix semantic receipt must reproduce byte for byte");
 const whole_reads=[...audit.entries()].sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0).map(x=>x[1]);
 return{schema:"heptatorch.current3777.matrix.actual-native.entire-replay.v1",status:"PASS_COMPLETE_ORIGINAL_REPORT_TRANSPORT_AND_SEMANTIC_REPLAY",counts,unique_complete_blob_reads:whole_reads.length,complete_readback_identities:whole_reads,transport_receipt:id(expectedTransport),semantic_receipt:id(expectedResult),transport_checks:got.receipt.checks,semantic_checks:result.checks,complete_transport_receipt:got.receipt,complete_semantic_receipt:result,qualification:"CURRENT3777_NATIVE_BUILD_ONLY",application_executed:false,application_complete_archives_received:false,application_qualification_performed:false,Torch_executed:false,native_executed_here:false,Python_executed_here:false,HIA_VM_executed_here:false,whole_archive_received:false,raw_ELF_objects_received:false,actual_ELF_relocation_rows_received:false,original_failures_reclassified:false};
}