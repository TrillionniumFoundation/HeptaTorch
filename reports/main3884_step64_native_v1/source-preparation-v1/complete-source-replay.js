async function replayMain3884NativeSourcePackage(packet, readBlobRawString) {
  const need=(v,m)=>{if(!v)throw Error("main3884 native source replay: "+m);};
  need(packet&&packet.schema==="heptatorch.main3884.native-source.complete-packet.v1","packet schema");
  need(typeof readBlobRawString==="function","whole immutable blob reader");
  const cache=new Map(), reads=[];
  const identityPin=packet.evidence.find(x=>x.name==="identity.js");
  need(identityPin&&identityPin.bytes===2494&&identityPin.sha256==="df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565","original identity module");
  const identityRaw=await readBlobRawString(identityPin.blob_sha);
  need(typeof identityRaw==="string","whole identity raw");
  const U=new Function(identityRaw)();
  const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b), json=x=>JSON.stringify(x,null,2)+"\n";
  const pinOK=(raw,pin)=>equal(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256});
  need(pinOK(identityRaw,identityPin),"identity bytes and SHA");
  cache.set(identityPin.blob_sha,identityRaw); reads.push({blob_sha:identityPin.blob_sha,...U.identity(identityRaw)});
  async function read(pin){
    const sha=pin.blob_sha||pin.blob;
    need(/^[0-9a-f]{40}$/.test(sha||""),"exact blob locator");
    let raw=cache.get(sha);
    if(raw===undefined){raw=await readBlobRawString(sha);need(typeof raw==="string","raw string "+sha);cache.set(sha,raw);reads.push({blob_sha:sha,...U.identity(raw)});}
    need(pinOK(raw,pin),"whole immutable identity "+(pin.path||pin.name||sha));return raw;
  }
  const E=Object.fromEntries(packet.evidence.map(r=>[r.name,r]));
  need(Object.keys(E).length===packet.evidence.length,"unique evidence names");
  const raw={},parsed={};
  for(const name of ["core-input.json","core-generator.js","core-derivation.json","controller-input.json","controller-generator.js","controller-derivation.json","workflow-input.json","workflow-generator.js","workflow-derivation.json","source-review.js","source-review.json","review-input-index.json"]){
    need(E[name],"complete evidence "+name);raw[name]=await read(E[name]);if(name.endsWith(".json"))parsed[name]=JSON.parse(raw[name]);
  }
  const make=source=>new Function("return ("+source+"\n);")();
  const core=make(raw["core-generator.js"])(parsed["core-input.json"],U);
  need(json(core)===raw["core-derivation.json"],"complete core forward and inverse result");
  need(equal(parsed["controller-input.json"].core,core),"controller exact generated core");
  const controller=make(raw["controller-generator.js"])(parsed["controller-input.json"],U);
  need(json(controller)===raw["controller-derivation.json"],"complete controller and contract result");
  need(equal(parsed["workflow-input.json"].controller,controller),"workflow exact generated controller");
  const workflow=make(raw["workflow-generator.js"])(parsed["workflow-input.json"],U);
  need(json(workflow)===raw["workflow-derivation.json"],"complete workflow forward/inverse result");
  const expectedFiles={...Object.fromEntries(Object.entries(controller.files).map(([n,r])=>[controller.namespace+"/"+n,r])),[workflow.workflow_path]:workflow.complete_current_workflow};
  need(Object.keys(expectedFiles).length===19&&packet.production.length===19,"complete nineteen production files");
  const seen=new Set();
  for(const row of packet.production){need(!seen.has(row.path)&&expectedFiles[row.path]!==undefined,"unique expected production path");seen.add(row.path);need(await read(row)===expectedFiles[row.path],"complete generated production "+row.path);}
  const index=parsed["review-input-index.json"], reports={}, evidence={};
  const byPath=Object.fromEntries(index.complete_original_report_roster.map(r=>[r.path,r]));
  need(Object.keys(byPath).length===13&&index.actual_report_order.length===13,"thirteen complete original actual reports");
  let total=0;
  for(const path of index.actual_report_order){
    const row=byPath[path];need(row,"exact original report path "+path);
    let rawReport="",offset=0;
    for(let i=0;i<row.complete_parts.length;i++){
      const p=row.complete_parts[i];
      need(p.index===i&&p.start===offset&&p.end-p.start===p.identity.bytes&&p.identity.bytes<=900000,"ordered complete UTF8 part "+path);
      const piece=await read(p.storage);need(pinOK(piece,p.identity),"part own identity "+path);rawReport+=piece;offset=p.end;
    }
    need(offset===row.identity.bytes&&pinOK(rawReport,row.identity),"complete original whole report "+path);
    reports[path]=rawReport;total+=offset;
  }
  need(total===3503615,"complete original thirteen report byte total");
  const byRole=Object.fromEntries(index.complete_actual_evidence.map(r=>[r.role,r]));
  need(Object.keys(byRole).length===7&&index.actual_evidence_order.length===7,"complete seven official and receipt evidence documents");
  for(const role of index.actual_evidence_order){need(byRole[role],"exact evidence role");evidence[role]=await read(byRole[role]);}
  const reviewInput={schema:index.review_input_schema,core,controller,parent_contract:parsed["controller-input.json"].parent_contract,parent_files:parsed["core-input.json"].parent,original_verifier:parsed["controller-input.json"].preflight_verifier,component:parsed["controller-input.json"].component,actual_reports:reports,actual_evidence:evidence,workflow,parent_steps:parsed["workflow-input.json"].parent_steps};
  need(pinOK(json(reviewInput),index.whole_review_input),"complete reconstructed review input exact bytes");
  const report=make(raw["source-review.js"])(reviewInput,U);
  need(json(report)===raw["source-review.json"],"complete 583-check source result byte equality");
  need(report.checks===583&&report.status==="PASS_COMPLETE_SOURCE_INTERFACES_AND_ORIGINAL_RECEIPT_SHAPES_ONLY","source-only result");
  for(const row of packet.evidence)await read(row);
  return {schema:"heptatorch.main3884.native-source.complete-replay.v1",status:"PASS_COMPLETE_NATIVE_SOURCE_GENERATION_AND_ORIGINAL_SOURCE_RECEIPT_BINDINGS_ONLY",complete_source_review:report,whole_source_review:U.identity(json(report)),complete_production:packet.production,complete_received_unique_blobs:reads,received_unique_blobs:reads.length,complete_original_report_files:13,complete_original_report_bytes:3503615,core_generator_replayed:true,controller_generator_replayed:true,workflow_generator_replayed:true,complete_generated_production_files:19,Python_executed:false,native_executed:false,Torch_executed:false,application_executed:false,workflow_dispatched:false,current_native_image:null,qualification:"SOURCE_REPLAY_ONLY_3884_NATIVE_AND_APPLICATION_PENDING"};
}