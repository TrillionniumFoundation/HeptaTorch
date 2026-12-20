async function prepareOriginal35ExecutionContinuation(input, readBlobRawString, original402QualificationPin) {
  "use strict";
  if(original402QualificationPin===undefined)original402QualificationPin=null;
  const need=(ok,label)=>{if(!ok)throw Error("original35 continuation loader: "+label);};
  need(input&&input.schema==="heptatorch.main3908.original35.continuation-loader-input.v1"&&
    input.original402_qualification===null&&typeof readBlobRawString==="function",
    "complete fixed pending input and explicit read-only reader");
  const cache=new Map(),reads=[];
  async function initial(pin,role){
    need(pin&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&
      pin.bytes>=0&&/^[0-9a-f]{64}$/.test(pin.sha256),"whole declared input "+role);
    if(cache.has(pin.blob_sha))return cache.get(pin.blob_sha);
    const raw=await readBlobRawString(pin.blob_sha);
    need(typeof raw==="string","whole raw Git text "+role);
    cache.set(pin.blob_sha,raw);reads.push({role,...pin});return raw;
  }
  const u=input.utilities;
  const ir=await initial(u.identity,"identity utility"),tr=await initial(u.utf8,"strict UTF8"),
    gr=await initial(u.git_identity,"Git identity"),jr=await initial(u.exact_json,"lossless JSON");
  const U=new Function(ir)(),T=new Function(tr+"\nreturn createStrictUtf8;")()(),
    G=new Function("return ("+gr+");")()(T),parseLossless=new Function(jr)(),
    git=raw=>G.gitBlob(T.encode(raw));
  function verify(raw,pin,label){
    const a=U.identity(raw);
    need(a.bytes===pin.bytes&&a.sha256===pin.sha256&&git(raw)===pin.blob_sha,
      label+" complete bytes/SHA/Git");
  }
  for(const [raw,pin,label]of [[ir,u.identity,"identity"],[tr,u.utf8,"UTF8"],
    [gr,u.git_identity,"Git identity"],[jr,u.exact_json,"lossless JSON"]])verify(raw,pin,label);
  async function read(pin,role){const raw=await initial(pin,role);verify(raw,pin,role);return {raw,pin:{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}};}
  const b={schema:"heptatorch.main3908.original35.source-continuation-input.v1",
    base_publication:input.base_publication,generators:{},original402:null};
  for(const [role,pin]of Object.entries(input.generators))b.generators[role]=await read(pin,"unchanged "+role+" generator");
  for(const name of ["complete_base_generation_input","complete_before_contract_generation",
    "complete_before_workflow_generation","complete_pending_activation_input",
    "complete_receipt_consumer_derivation"])b[name]=await read(input[name],name);
  const program=await read(input.complete_program,"complete continuation program");
  if(original402QualificationPin!==null){
    need(original402QualificationPin&&typeof original402QualificationPin.path==="string"&&
      original402QualificationPin.path.startsWith("reports/"),"actual published qualification locator");
    const qualification=await read(original402QualificationPin,"actual original402 qualification");
    const parsed=parseLossless(qualification.raw),q=parsed.value;
    need(parsed.stats.complete_parse===true&&parsed.stats.exact_unsafe_integer_tokens===0&&
      parsed.stats.exact_nonfinite_number_tokens===0&&
      q.schema==="heptatorch.main3908.original35.actual-source-receipt-input.v1"&&
      q.source_publication==="31e2b01c57b1965f75beb2e89fbe2c5c35129cee"&&
      q.run===50580806652&&q.job===156073327693&&q.workflow===461018680&&q.attempt===1&&
      /^[0-9a-f]{40}$/.test(q.publication)&&q.native_qualified===false,
      "a real complete fixed original402 source qualification");
    const bodies={};
    async function original(pin,role,maximum){
      need(pin&&typeof pin.path==="string"&&pin.path.startsWith("reports/")&&
        !pin.path.includes("\\")&&pin.path.split("/").every(x=>x&&x!=="."&&x!=="..")&&
        pin.bytes<=maximum,role+" published path and original bound");
      const row=await read(pin,role);bodies[pin.blob_sha]=row.raw;
    }
    await original(q.complete_parent_contract,"actual original parent contract",1048576);
    await original(q.semantic_ready,"actual complete semantic Ready",1048576);
    need(q.official_files&&Object.keys(q.official_files).sort().join("|")==="artifacts|jobs|run|whole_log",
      "all four official files");
    for(const [name,pin]of Object.entries(q.official_files))await original(pin,"actual official "+name,16*1048576);
    need(q.complete_report&&q.complete_report.identity&&q.complete_report.identity.bytes<=1048576&&
      Array.isArray(q.complete_report.parts)&&q.complete_report.parts.length,
      "whole original report and complete parts");
    let offset=0;
    for(let i=0;i<q.complete_report.parts.length;i++){
      const part=q.complete_report.parts[i];
      need(part.index===i&&part.byte_offset===offset&&
        (part.bytes>0||q.complete_report.parts.length===1&&q.complete_report.identity.bytes===0),
        "ordered positive original report part");
      offset+=part.bytes;need(offset<=q.complete_report.identity.bytes,"part ranges remain within original whole");
      await original(part,"actual original report part "+i,900000);
    }
    need(offset===q.complete_report.identity.bytes,"all original report bytes described");
    b.original402={qualification,complete_original_bytes:bodies};
  }
  const derive=new Function(program.raw+"\nreturn deriveOriginal35ExecutionContinuation;")();
  const result=derive(b,U,T,git,parseLossless),raw=JSON.stringify(result,null,2)+"\n";
  if(original402QualificationPin===null){
    const expected=await read(input.complete_expected_pending_result,"fixed complete HOLD result");
    need(result.status==="HOLD_COMPLETE_PUBLISHED_ORIGINAL402_SOURCE_RECEIPT_REQUIRED"&&
      result.complete_active_files===null&&raw===expected.raw,"complete HOLD output is byte-identical");
  }
  return {schema:"heptatorch.main3908.original35.continuation-preparation.v1",
    status:original402QualificationPin===null?"HOLD_COMPLETE_PUBLISHED_ORIGINAL402_SOURCE_RECEIPT_REQUIRED":
      "COMPLETE_ACTIVE_SOURCE_GENERATION_REQUIRES_ROOT_PUBLICATION_AND_RUNTIME",
    complete_source_result:result,complete_source_result_identity:U.identity(raw),
    complete_source_result_git_blob:git(raw),complete_source_read_identities:reads,
    unique_whole_blobs_read:cache.size,original402_qualification:original402QualificationPin,
    original402_success_fixture_created:false,original_archive_or_log_streams_decoded:false,
    Python_executed:false,native_executed:false,Torch_executed:false,
    refs_changed:false,workflow_dispatched:false};
}
