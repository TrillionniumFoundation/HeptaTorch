function createOptimizer3924AutomaticReplayer(U,G){
 return async function replayOptimizer3924AutomaticSource(fixed,readWhole,onCapture){
  const checks=[],reads=[],cache=new Map(),pending=new Map();
  const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
  const equalPin=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
  function need(ok,label){if(!ok)throw new Error("own3924 automatic replay: "+label);checks.push({label,passed:true});}
  function reserve(label){const index=checks.length;checks.push({label,passed:null});return ok=>{if(!ok)throw new Error("own3924 automatic replay: "+label);checks[index]={label,passed:true};};}
  need(fixed.schema==="heptatorch.optimizer3924.automatic-fresh-source-input.v1"&&fixed.actual_native===false&&fixed.refs_written===false,"fixed SOURCE-only fresh input");
  async function get(pin,role){
   need(pin&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&/^[0-9a-f]{64}$/.test(pin.sha256)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&pin.bytes<=900000,"bounded whole pin "+role);
   if(cache.has(pin.blob_sha)){const cached=cache.get(pin.blob_sha);need(equalPin(cached.pin,pin),"exact full cache pin "+role);return cached.raw;}
   if(pending.has(pin.blob_sha)){const verify=reserve("exact concurrent cache pin "+role);const saved=await pending.get(pin.blob_sha);verify(equalPin(saved.pin,pin));return saved.raw;}
   const at=reads.length;reads.push({role,pin,status:"PENDING"});
   const verifyWhole=reserve("whole SOURCE read "+role);
   const operation=(async()=>{
     const raw=await readWhole(pin);
     verifyWhole(typeof raw==="string"&&equalPin(identity(raw),pin));
     const saved={pin,raw};cache.set(pin.blob_sha,saved);
     reads[at]={role,pin,status:"PASS_ENTIRE_SOURCE_IDENTITY"};
     return saved;
   })();
   pending.set(pin.blob_sha,operation);
   const saved=await operation;pending.delete(pin.blob_sha);return saved.raw;
  }
  async function batch(rows){
   const results=await Promise.allSettled(rows.map(row=>get(row.pin,row.role)));
   for(let i=0;i<results.length;i++)if(results[i].status!=="fulfilled")throw results[i].reason;
   return results.map(row=>row.value);
  }
  const initial=await batch([{role:"fixed-review-input",pin:fixed.review_input},{role:"whole-reviewer",pin:fixed.reviewer},{role:"whole-expected-result",pin:fixed.expected},{role:"production-roster",pin:fixed.production_roster}]);
  const input=JSON.parse(initial[0]),program=initial[1],expected=initial[2],production=JSON.parse(initial[3]),source={};
  need(input.schema==="heptatorch.optimizer3924.automatic-fixed-source-input.v1"&&Array.isArray(input.roles),"complete review input");
  for(let at=0;at<input.roles.length;at+=4){
    const group=input.roles.slice(at,at+4),values=await batch(group);
    for(let i=0;i<group.length;i++)source[group[i].role]=values[i];
  }
  const documents={};
  for(const row of fixed.complete_documents){
    const manifest=JSON.parse(await get(row.manifest,"document-index-"+row.role));
    need(manifest.schema==="heptatorch.complete-ordered-UTF8-document.v1"&&manifest.logical_aggregate_created===false&&manifest.encoding==="ordered-whole-UTF8-parts"&&equalPin(manifest.logical_whole,row.whole),"complete bounded document "+row.role);
    let whole="",offset=0;
    for(const part of manifest.parts){
      need(part.ordinal===manifest.parts.indexOf(part)&&part.byte_offset===offset,"ordered complete document interval "+row.role+"/"+part.ordinal);
      const text=await get(part,"document-part-"+row.role+"/"+part.ordinal);
      need(part.byte_end===offset+part.bytes,"complete document byte end "+row.role+"/"+part.ordinal);
      whole+=text;offset+=part.bytes;
    }
    need(offset===row.whole.bytes&&equalPin(identity(whole),row.whole),"whole document exact "+row.role);
    documents[row.role]=identity(whole);
  }
  const review=new Function("return ("+program+");")(),result=review(input,source,U,G),text=JSON.stringify(result,null,2)+"\n";
  need(text===expected&&equalPin(identity(text),fixed.expected),"entire743-check author result byte equal");
  need(equalPin(result.complete_reference_derivation,documents.reference)&&equalPin(result.complete_workflow_derivation,documents.workflow),"generated full derivations equal every saved source document");
  need(production.count===16&&production.changed_existing===6&&production.new_paths===10&&production.files.length===16,"exact16 production successor");
  for(const row of production.files){
    const match=input.roles.find(r=>r.pin.path===row.path&&equalPin(r.pin,row.after));
    need(!!match,"production afterimage is a whole checked SOURCE "+row.path);
    if(row.before!==null)need(input.roles.some(r=>r.pin.path===row.path&&equalPin(r.pin,row.before)),"production beforeimage is exact "+row.path);
    else need(row.publication_condition==="REQUIRE_PATH_ABSENT","new production path must be absent "+row.path);
  }
  const final={schema:"heptatorch.optimizer3924.automatic-fresh-source-replay.v1",status:"PASS_FULL_SOURCE_REPLAY_BYTE_EQUAL",
    complete_source_review:result,complete_read_roster:reads,whole_reads:reads.length,
    whole_read_bytes:reads.reduce((n,row)=>n+row.pin.bytes,0),complete_document_identities:documents,
    complete_replay_checks:checks,replay_checks:checks.length,complete_expected_result:fixed.expected,
    actual_CPython:false,actual_native:false,actual_Torch:false,actual_member_or_joblog_reads:0,
    actual_refs_written:0,native_image:null,qualification_granted:false};
  if(onCapture)await onCapture(JSON.stringify(final,null,2)+"\n");
  return final;
 };
}
