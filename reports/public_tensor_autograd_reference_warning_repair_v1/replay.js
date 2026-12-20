async function replayReferenceWarningRepair(packet, readBlobRawString) {
  "use strict";
  const checks=[], reads=[], cache=new Map();
  function need(ok,label){if(!ok)throw new Error(label);checks.push(label);}
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  need(packet.schema==="heptatorch.public.reference-warning-source-replay-input.v1"
       &&packet.actual_execution_allowed===false,"fixed SOURCE-only replay input");
  const initial=[];
  for(const role of ["identity","utf8","git"]){
    const pin=packet[role],raw=await readBlobRawString(pin.blob_sha);
    need(typeof raw==="string","complete bootstrap text "+role);
    initial.push({role,pin,raw});
  }
  const U=new Function(initial[0].raw)();
  const T=new Function(initial[1].raw+";return createStrictUtf8;")()();
  const G=new Function("return ("+initial[2].raw+");")()(T);
  function check(raw,pin,label){
    const actual=U.identity(raw);
    need(actual.bytes===pin.bytes&&actual.sha256===pin.sha256
         &&G.gitBlob(T.encode(raw))===pin.blob_sha,"whole bytes/SHA256/Git "+label);
  }
  for(const row of initial){
    check(row.raw,row.pin,row.role);cache.set(row.pin.blob_sha,row.raw);
    reads.push({ordinal:reads.length,role:row.role,blob_sha:row.pin.blob_sha,bytes:row.pin.bytes,sha256:row.pin.sha256});
  }
  async function get(pin,role){
    need(pin&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0
         &&/^[0-9a-f]{64}$/.test(pin.sha256),"complete immutable locator "+role);
    let raw=cache.get(pin.blob_sha);
    if(raw===undefined){
      raw=await readBlobRawString(pin.blob_sha);
      need(typeof raw==="string","complete returned text "+role);check(raw,pin,role);
      cache.set(pin.blob_sha,raw);
      reads.push({ordinal:reads.length,role,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});
    }else check(raw,pin,role+" cached");
    return raw;
  }
  const mapping=JSON.parse(await get(packet.generation_input,"generation-input"));
  const auditMap=JSON.parse(await get(packet.audit_input,"audit-input"));
  need(mapping.schema==="heptatorch.public.reference-warning-generation-input-map.v1"
       &&auditMap.schema==="heptatorch.public.reference-warning-audit-input-map.v1"
       &&mapping.required_current_before_publication===packet.required_current_before_publication,
       "exact current parent and full source maps");
  const input={schema:mapping.generation_input_schema,complete_sources:{},source_identities:{},
    complete_policy:mapping.complete_policy,source_control_workflow_path:mapping.source_control_workflow_path};
  for(const row of mapping.source_inputs){
    need(!Object.hasOwn(input.complete_sources,row.role),"unique construction source "+row.role);
    input.complete_sources[row.role]=await get(row,"generation-source:"+row.role);
    input.source_identities[row.role]={bytes:row.bytes,sha256:row.sha256};
  }
  const audit={complete_sources:{},identities:{}};
  for(const row of auditMap.inputs){
    need(!Object.hasOwn(audit.complete_sources,row.role),"unique audit source "+row.role);
    audit.complete_sources[row.role]=await get(row,"audit-source:"+row.role);
    audit.identities[row.role]={bytes:row.bytes,sha256:row.sha256};
  }
  const generator=await get(packet.generator,"complete-generator");
  const reviewer=await get(packet.reviewer,"complete-reviewer");
  const result=new Function("return ("+generator+");")()(input,U);
  need(result.check_count===packet.expected_checks.generation,"all original construction checks");
  const report={...result,complete_production_files:undefined,
    complete_production_file_identities:Object.fromEntries(
      Object.entries(result.complete_production_files).map(([path,raw])=>[path,U.identity(raw)]))};
  const generatedRaw=JSON.stringify(report,null,2)+"\n";
  const expectedGeneration=await get(packet.expected_generation,"expected-complete-generation");
  need(generatedRaw===expectedGeneration,"entire source generation and all inverse edits byte-equal");
  const reviewed=new Function("return ("+reviewer+");")()(input,result,audit,U);
  need(reviewed.check_count===packet.expected_checks.source_review,"all independent source/interface checks");
  const reviewRaw=JSON.stringify(reviewed,null,2)+"\n";
  need(reviewRaw===await get(packet.expected_review,"expected-complete-review"),"entire independent review byte-equal");
  const roster=JSON.parse(await get(packet.production_roster,"full-production-roster"));
  need(roster.schema==="heptatorch.public.reference-local-gradient-warning-production-roster.v1"
       &&roster.required_current_before_publication===packet.required_current_before_publication
       &&roster.source_only===true&&roster.Python_executed===false&&roster.Torch_executed===false
       &&roster.native_executed===false&&roster.actual_reference_qualified===false,
       "whole exact production scope and pending actual execution");
  need(roster.files.length===15&&new Set(roster.files.map(x=>x.path)).size===15
       &&same(Object.keys(result.complete_production_files).sort(),roster.files.map(x=>x.path).sort()),
       "all and only15 production files");
  const finalRows=[];
  for(const row of roster.files){
    const actual=await get(row,"current-production:"+row.path);
    need(actual===result.complete_production_files[row.path],"whole frozen generated production "+row.path);
    const edit=result.complete_transforms.find(item=>item.path===row.path);
    need(edit&&same(edit.after,{bytes:row.bytes,sha256:row.sha256}),"whole inverse receipt output "+row.path);
    if(row.before!==null){
      let before=actual;
      for(const e of [...edit.complete_edits].reverse()){
        need(before.slice(e.offset,e.offset+e.after.length)===e.after,"replay coordinate "+row.path);
        before=before.slice(0,e.offset)+e.before+before.slice(e.offset+e.after.length);
      }
      check(before,row.before,"complete actual-parent inverse "+row.path);
    }else need(edit.before===null,"explicit newly added source "+row.path);
    finalRows.push(row);
  }
  return {schema:"heptatorch.public.reference-local-gradient-warning-fresh-source-replay.v1",
    status:"PASS_FULL_SOURCE_REPLAY_ONLY",
    required_current_before_publication:packet.required_current_before_publication,
    checks,check_count:checks.length,generation_checks:result.check_count,source_interface_checks:reviewed.check_count,
    complete_read_roster:reads,total_unique_source_blobs:reads.length,
    complete_source_bytes:reads.reduce((n,row)=>n+row.bytes,0),
    complete_generation_output:U.identity(generatedRaw),complete_source_review_output:U.identity(reviewRaw),
    complete_frozen_production_files:finalRows,
    original_failure_preserved:true,original_numeric_fixtures_changed:false,
    original_HIA_Owner_or_custodian_changed:false,
    controls_executed:false,Python_executed:false,Torch_executed:false,native_executed:false,
    actual_reference_qualification:null};
}
