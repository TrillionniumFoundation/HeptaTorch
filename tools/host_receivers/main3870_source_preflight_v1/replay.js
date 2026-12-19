async function receiveMain3870SourcePreflight(packet, readBlobRawString, mode) {
  "use strict";
  mode=mode||"prepare";
  if(!packet||packet.schema!=="heptatorch.main3870.complete-source-receipt-input.v1")throw Error("fixed complete source receipt input schema");
  if(!["prepare","receive"].includes(mode))throw Error("exact preparation or actual receive mode");
  if(mode==="receive"&&packet.actual===null)throw Error("PENDING_ACTUAL_MAIN3870_SOURCE_RECEIPT: no actual report/official qualification available");
  if(typeof readBlobRawString!=="function")throw Error("complete immutable Git raw reader required");
  const ledger=[],raws=Object.create(null);
  const orderedLedger=()=>ledger.slice().sort((a,b)=>a.name<b.name?-1:a.name>b.name?1:0);
  const first=packet.dependencies.identity;
  if(first.blob_sha!=="b941e0e007540b1c2e7e4badf2867f0d30449de3")throw Error("fixed original identity primitive");
  const firstRaw=await readBlobRawString(first.blob_sha);
  const U=new Function(firstRaw)();
  function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
  function wanted(loc){return {bytes:loc.bytes,sha256:loc.sha256};}
  if(!same(U.identity(firstRaw),wanted(first)))throw Error("entire original identity primitive");
  async function read(loc,name){
    if(!loc||!Number.isSafeInteger(loc.bytes)||!/^[0-9a-f]{64}$/.test(loc.sha256))throw Error("complete original locator "+name);
    let raw;
    if(loc.blob_sha){
      if(!/^[0-9a-f]{40}$/.test(loc.blob_sha))throw Error("immutable Git blob "+name);
      raw=await readBlobRawString(loc.blob_sha);
    }else{
      if(!Array.isArray(loc.parts)||!loc.parts.length)throw Error("complete contiguous whole-text parts "+name);
      const pieces=[];let offset=0;
      for(let i=0;i<loc.parts.length;i++){const part=loc.parts[i];if(part.index!==i||part.offset!==offset||part.bytes<=0||part.bytes>3000000)throw Error("ordered immutable complete part "+name);pieces.push(await read(part,name+" part "+i));offset+=part.bytes;}
      if(offset!==loc.bytes)throw Error("complete whole-text part extent "+name);raw=pieces.join("");
    }
    if(typeof raw!=="string"||!same(U.identity(raw),wanted(loc)))throw Error("entire raw identity "+name);
    ledger.push({name,locator:loc,whole_raw_identity_verified:true});return raw;
  }
  raws.identity=firstRaw;ledger.push({name:"identity",locator:first,whole_raw_identity_verified:true});
  const dependencyNames=Object.keys(packet.dependencies).filter(k=>k!=="identity");
  for(let at=0;at<dependencyNames.length;at+=3){
    const names=dependencyNames.slice(at,at+3);
    const results=await Promise.allSettled(names.map(name=>read(packet.dependencies[name],name)));
    for(let i=0;i<results.length;i++){const r=results[i];if(r.status!=="fulfilled")throw r.reason;raws[names[i]]=r.value;}
  }
  const parseJSON=new Function(raws.json)(),UTF8=new Function(raws.utf8+"\nreturn createStrictUtf8;")()(),codec=new Function(raws.codec)();
  const prepare=new Function("return ("+raws.preparation+");")(),factory=new Function("return ("+raws.transport+");")();
  const official=new Function("return ("+raws.official+");")(),semantic=new Function("return ("+raws.semantic+");")();
  const sources={},locations={};
  for(const [name,loc]of Object.entries(packet.sources)){locations[name]=loc;sources[name]=await read(loc,"source:"+name);}
  const E=prepare(sources,locations,U,parseJSON);
  const sourceReport={schema:"heptatorch.main3870.source-preflight.complete-receiver-preparation-report.v1",status:E.status,checks:E.checks,fixed:E.fixed,complete_dependency_identities:E.complete_dependency_identities,preparation_summary:E.preparation_summary,expected_full_scoped_call_rows_identity:U.identity(JSON.stringify(E.expected_scoped_rows)),expected_unit_rows:E.unit_rows,complete_source_report_caps:E.manifest.limits,actual_received:false,actual_CPython_source_execution_received:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
  const expected=await read(packet.expected_preparation_report,"expected complete preparation report");
  if(JSON.stringify(sourceReport,null,2)+"\n"!==expected)throw Error("entire preparation output not reproduced byte for byte");
  if(mode==="prepare")return {schema:"heptatorch.main3870.complete-source-receipt-loader-replay.v1",status:"PASS_COMPLETE_PREPARED_SOURCE_RECEIPT_REPLAY_ONLY",complete_preparation_report:sourceReport,complete_preparation_report_identity:U.identity(expected),complete_immutable_readback:orderedLedger(),readback_order:"dependency_name",actual_receive_invoked:false,actual_native_executed:false,qualification:"HOLD"};
  const actualRaws={};
  for(const name of ["run","jobs","artifacts","log"])actualRaws[name]=await read(packet.actual[name],"actual:"+name);
  const O=official(actualRaws,packet.actual,E,U,parseJSON),transport=factory(U,codec,UTF8,parseJSON);
  const T=transport.receive(actualRaws.log,wanted(packet.actual.log));
  const S=semantic(T,O,E,U,UTF8,parseJSON,transport);
  const files=T.decoded_files;delete T.decoded_files;
  return {schema:"heptatorch.main3870.complete-source-receipt.v1",status:S.status,complete_preparation_report:sourceReport,complete_official_custody:O,complete_transport:T,complete_semantic_review:S,complete_immutable_readback:orderedLedger(),readback_order:"dependency_name",complete_original_report_files:files,actual_archive_ZIP_received:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}