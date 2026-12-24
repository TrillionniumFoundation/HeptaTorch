async function runManifestDecoderSOURCE(H, decoderRaw, request, requestPin) {
  const module=Function(decoderRaw+";return {decode:decodeCanonicalHeldArtifactManifest,read:readCanonicalHeldOriginalReports};")();
  const rows=[], yes=(v,m)=>{if(!v)throw Error(m);};
  const clone=v=>JSON.parse(JSON.stringify(v));
  const req=clone(request), fakeParts=new Map();
  const fixtureBodies=req.targets.map((t,i)=>{
    const start='{"SOURCE_fixture":"'+t.role+':', end='"}\n';
    return start+"x".repeat(t.identity.bytes-start.length-end.length)+end;
  });
  req.targets.forEach((t,i)=>t.identity=H.identity(fixtureBodies[i]));
  const archive={blob_sha:"a".repeat(40),bytes:req.artifact.archive_bytes,sha256:req.artifact.archive_sha256};
  const reports=[], receipts=[], selected=[], headers=[];
  for(let i=0;i<1;i++){
    const t=req.targets[i], raw=fixtureBodies[i], parts=[];
    let at=0;
    for(let j=0;at<raw.length;j++){
      const body=raw.slice(at,at+req.limits.blob_part_bytes), identity=H.identity(body);
      const pin={path:req.retained_parts_prefix+t.role+"/part-"+String(j).padStart(3,"0")+".txt",...identity};
      parts.push({ordinal:j,offset:at,pin});
      receipts.push({role:t.role,ordinal:j,offset:at,pin,identity,POST_status:201,GET_status:200,
        complete_GET_readback:true,complete_UTF8_roundtrip:true,original_bytes_not_JSON_reserialized:true,
        fixed_repository:req.repository,immutable_blob_only:true,refs_or_trees_or_commits_written:false});
      fakeParts.set(pin.path,body);at+=identity.bytes;
    }
    reports.push({role:t.role,member:t.member,identity:t.identity,part_count:parts.length,parts});
    selected.push({role:t.role,name:t.member,identity:t.identity,CRC32:100+i,complete_EOF:true});
    headers.push({name:t.member,bytes:t.identity.bytes,compressed_bytes:t.identity.bytes,compression:0,
      CRC32:100+i,mode:33152,flags:0,header_offset:i*3000000});
  }
  const manifest={schema:"heptatorch.canonical-held.original-report-immutable-parts.v1",
    status:"PASS_WHOLE_FIXED_ARCHIVE_ONE_ORIGINAL_REPORT_AND_ALL_IMMUTABLE_PARTS",
    session_id:req.session_id,repository:req.repository,request:requestPin,
    source_run_id:req.source_run_id,source_job_id:req.source_job_id,source_head:req.source_head,
    artifact:req.artifact,archive_identity:archive,exact_target_members:selected,
    complete_ZIP_member_count:headers.length,complete_ZIP_member_headers:headers,
    reports,original_report_bytes:1578694,original_reports_JSON_reserialized:false,
    blob_part_bytes:400000,blob_part_count:4,immutable_blob_only:true,refs_or_trees_or_commits_written:false,
    old_archives_or_logs_reopened:false,actual_native:false,actual_Torch:false,numerical_qualification:false,
    API_requests:1,storage_requests:1,blob_POSTs:4,blob_GETs:4,retries:0,
    all_parts_complete_GET_verified:true,part_receipts:receipts};
  const context={session_id:req.session_id,source_run_id:req.source_run_id,source_job_id:req.source_job_id,
    source_head:req.source_head,artifact_id:req.artifact.id,archive_identity:archive,ZIP_member_count:headers.length,
    exact_member_names:req.targets.map(t=>t.member),exact_target_identities:req.targets.map(t=>t.identity),
    API_requests:1,storage_requests:1,blob_POSTs:4,blob_GETs:4,whole_ZIP_verified:true,
    exactly_one_member_decompressed:true,all_original_part_blobs_complete_GET_verified:true,
    no_numerical_qualification_claim:true};
  const programPin={"path":"continuation/actual_collector_terminal_recovery_v1/logical-canonical-held-artifact-reader-v1/read_exact_artifact.py","blob_sha":"2c68dfdf8ccf77aaa53a88f67581332b4a0bf5a1","bytes":84789,"sha256":"1e1e2f8d6b660d2bfce5484d5299c5661e3f8fd0b21132b7d1699c12fe58b7f9"}, oldNames=["whole-valid-single-target-zip","duplicate-member-refused","parent-traversal-refused","absolute-member-refused","backslash-member-refused","symlink-member-refused","missing-target-refused","two-target-suffixes-refused","oversized-target-refused","whole-archive-identity-mismatch-refused","whole-target-identity-mismatch-refused","target-CRC-corruption-refused","invalid-UTF8-target-refused","JSON-escaped-UTF8-parts-reconstruct-exact-bytes","console-overflow-refused-before-any-part","redirect-Authorization-absent-and-host-closed","automatic-redirects-disabled","existing-session-output-refused"], newNames=["one-exact-target-and-unrelated-member-never-decompressed","suffix-lookalike-cannot-substitute-exact-member","duplicate-exact-target-refused","unsafe-unrelated-member-headers-refused","exact-target-and-current-archive-size-bounds","exact-target-CRC-corruption-refused","exact-target-whole-identity-refused","exact-target-invalid-UTF8-refused","four-parts-reconstruct-complete-original-body-at-exact-current-cap","UTF8-codepoint-boundaries-preserved","immutable-blob-POST-and-complete-GET-readback","blob-POST-identity-mismatch-refused","blob-GET-full-content-mismatch-refused","blob-GET-size-mismatch-refused","blob-GET-invalid-base64-refused","blob-HTTP-redirect-refused-without-following","blob-response-byte-bound-refused","token-and-signed-URL-not-retained","per-part-request-budgets-stop-before-retry","manifest-overflow-refused-before-any-frame","complete-manifest-and-frame-reconstruction","fixed-blob-endpoint-and-wall-deadline-refused"];
  const oldSource={schema:"heptatorch.fixed-artifact.reader-source.v1",
    status:"PASS_18_OFFLINE_READER_SOURCE_CONTROLS",request:requestPin,program_identity:programPin,
    checks:oldNames.map(name=>({name,status:"PASS"})),actual_CPython:true,actual_network:false,
    actual_archive_session:false,API_requests:0,storage_requests:0,SOURCE_fixture_only:true};
  const oldSourceRaw=JSON.stringify(oldSource)+"\n";
  const combined={schema:"heptatorch.canonical-held.fixed-artifact.reader-source.v1",
    status:"PASS_18_PLUS_22_OFFLINE_READER_SOURCE_CONTROLS",request:requestPin,program_identity:programPin,
    original18:{identity:H.identity(oldSourceRaw),physical:{st_mtime_ns:"PRESERVE_RAW_19_DIGIT_NS"}},
    original18_names:oldNames,checks:newNames.map(name=>({name,status:"PASS"})),
    original18_count:18,new_control_count:22,total_control_count:40,
    actual_CPython:true,actual_network:false,actual_archive_session:false,API_requests:0,storage_requests:0,
    blob_POSTs:0,blob_GETs:0,SOURCE_fixture_only:true,
    legacy_SOURCE18:{archive_bytes:3580346,member_bytes:2097152,production_capture_uses_legacy_helper:false},
    production_contract:{archive_bytes:1630694,original_report_bytes:1578694,exact_targets:1,immutable_parts:4}};
  const combinedRaw=(JSON.stringify(combined)+"\n").replace('"PRESERVE_RAW_19_DIGIT_NS"',"1798062964540896123");
  manifest.reader_SOURCE={program_identity:programPin,total_control_count:40,
    combined40:{identity:H.identity(combinedRaw),utf8:combinedRaw},
    original18:{identity:H.identity(oldSourceRaw),utf8:oldSourceRaw},
    complete_original_UTF8_report_bytes:true,source_report_JSON_reserialized:false,
    all_source_controls_before_archive_API:true};
  const marker="LOGICAL-CANONICAL-HELD-ARTIFACT-MANIFEST ", role="immutable-report-parts-manifest";
  function frames(value=manifest,ctx=context){
    const raw=JSON.stringify(value)+"\n", identity=H.identity(raw), parts=[];
    let at=0;
    for(let i=0;at<raw.length;i++){
      const body=raw.slice(at,at+req.limits.part_bytes), id=H.identity(body);
      parts.push({kind:"part",role,ordinal:i,offset:at,identity:id,utf8:body});at+=id.bytes;
    }
    return [{kind:"begin",role,identity,part_count:parts.length,context:ctx},...parts,
      {kind:"end",role,identity,part_count:parts.length,complete_EOF:true}];
  }
  function terminal(packets){return packets.map(p=>"2026-12-15T00:00:00.0000000Z "+marker+JSON.stringify(p)).join("\n")+"\n";}
  function reject(action){
    try{action();}catch(e){yes(e.name==="Error","Unexpected exception class is not a guard refusal: "+e.name);return {refused:true,error_type:e.name,error_code:e.message};}
    throw Error("Expected decoder refusal absent");
  }
  async function check(name,action){
    const result=await action();rows.push({name,status:"PASS",details:result});
  }
  let decoded;
  await check("complete-one-report-manifest-and-four-original-pin-plan",()=>{
    decoded=module.decode(terminal(frames()),H,req);
    yes(decoded.originalPartPins.length===4 && decoded.original_reports_whole_read_by_root===false &&
      decoded.reader_SOURCE_reports_whole_verified===true &&
      decoded.manifest.reader_SOURCE.combined40.utf8.includes("1798062964540896123"),
        "Manifest cannot alone admit original reports");
    return {complete_manifest_identity:decoded.identity,parts:4,original_reports_whole_read:false};
  });
  await check("all-four-complete-local-IO-fixture-reads-reconstruct-1578694-original-bytes",async()=>{
    const calls=[];
    const IO={read:async pin=>{calls.push(pin.path);yes(fakeParts.has(pin.path),"Unexpected part path");return fakeParts.get(pin.path);}};
    const originals=await module.read(decoded,H,IO,req);
    yes(calls.length===4 && new Set(calls).size===4 && originals.length===1 &&
      originals.every((r,i)=>r.raw===fixtureBodies[i] && r.whole_original_bytes_read_by_root),
      "Whole root reconstruction mismatch");
    return {IO_fixture_reads:calls.length,total_bytes:originals.reduce((n,r)=>n+r.identity.bytes,0),
      originals:originals.map(r=>({role:r.role,identity:r.identity,parts:r.complete_parts.length})),
      network:false};
  });
  await check("missing-manifest-frame-refused",()=>{const p=frames();p.splice(1,1);return reject(()=>module.decode(terminal(p),H,req));});
  await check("duplicate-manifest-frame-refused",()=>{const p=frames();p.splice(2,0,p[1]);return reject(()=>module.decode(terminal(p),H,req));});
  await check("manifest-part-byte-identity-refused",()=>{const p=frames();p[1].utf8+="x";return reject(()=>module.decode(terminal(p),H,req));});
  await check("wrong-source-head-refused",()=>{const c=clone(context);c.source_head="0".repeat(40);return reject(()=>module.decode(terminal(frames(manifest,c)),H,req));});
  await check("zero-storage-request-refused",()=>{const c=clone(context);c.storage_requests=0;return reject(()=>module.decode(terminal(frames(manifest,c)),H,req));});
  await check("wrong-exact-ZIP-member-refused",()=>{const m=clone(manifest);m.reports[0].member="shadow/"+m.reports[0].member;return reject(()=>module.decode(terminal(frames(m)),H,req));});
  await check("original-part-offset-refused",()=>{const m=clone(manifest);m.reports[0].parts[1].offset++;return reject(()=>module.decode(terminal(frames(m)),H,req));});
  await check("original-part-path-refused",()=>{const m=clone(manifest);m.reports[0].parts[0].pin.path="../escape";return reject(()=>module.decode(terminal(frames(m)),H,req));});
  await check("incomplete-original-part-GET-receipt-refused",()=>{const m=clone(manifest);m.part_receipts[3].complete_GET_readback=false;return reject(()=>module.decode(terminal(frames(m)),H,req));});
  await check("wrong-immutable-request-pin-refused",()=>{const m=clone(manifest);m.request.blob_sha="0".repeat(40);return reject(()=>module.decode(terminal(frames(m)),H,req));});
  await check("failure-frame-refuses-complete-report-admission",()=>reject(()=>module.decode(terminal([{kind:"failure"}]),H,req)));
  await check("tampered-full-original-part-body-refused-by-root-IO",async()=>{
    let error=null;
    try{await module.read(decoded,H,{read:async pin=>fakeParts.get(pin.path)+"x"},req);}catch(e){error=e;}
    yes(error && error.message==="Whole immutable original part readback mismatch","Expected part refusal");
    return {refused:true,error_code:error.message};
  });
  await check("consistent-part-replacement-still-refused-by-whole-original-identity",async()=>{
    const fake=clone(decoded), wanted=fake.manifest.reports[0].parts[0].pin;
    const changed="Y"+fakeParts.get(wanted.path).slice(1);
    Object.assign(wanted,H.identity(changed));
    let error=null;
    try{await module.read(fake,H,{read:async pin=>pin.path===wanted.path?changed:fakeParts.get(pin.path)},req);}catch(e){error=e;}
    yes(error && error.message==="Whole original report reconstruction mismatch","Expected whole original refusal");
    return {refused:true,error_code:error.message};
  });
  await check("complete-manifest-console-budget-refused",()=>{
    const m=clone(manifest);m.fixture_extra="x".repeat(req.limits.console_rendered_bytes);
    return reject(()=>module.decode(terminal(frames(m)),H,req));
  });
  await check("missing-complete-original-SOURCE-report-refused",()=>{
    const m=clone(manifest);delete m.reader_SOURCE.original18;
    return reject(()=>module.decode(terminal(frames(m)),H,req));
  });
  await check("tampered-complete-SOURCE-raw-bytes-refused",()=>{
    const m=clone(manifest);m.reader_SOURCE.combined40.utf8+=" ";
    return reject(()=>module.decode(terminal(frames(m)),H,req));
  });
  await check("single-original-report-omission-refused",()=>req.targets.map((t,i)=>{
    const m=clone(manifest);m.reports.splice(i,1);
    return {role:t.role,...reject(()=>module.decode(terminal(frames(m)),H,req))};
  }));
  await check("single-exact-selected-member-role-name-duplicate-and-omission-refused",()=>[
    ["wrong-role",m=>{m.exact_target_members[0].role="not-canonical";}],
    ["wrong-name",m=>{m.exact_target_members[0].name="shadow/source-report.json";}],
    ["duplicate",m=>{m.exact_target_members.push(clone(m.exact_target_members[0]));}],
    ["omitted",m=>{m.exact_target_members=[];}]
  ].map(([mutation,change])=>{
    const m=clone(manifest);change(m);
    return {role:req.targets[0].role,mutation,...reject(()=>module.decode(terminal(frames(m)),H,req))};
  }));
  await check("single-target-three-identities-refused",()=>req.targets.flatMap((t,i)=>
    ["blob_sha","bytes","sha256"].map(key=>{
      const m=clone(manifest), id=m.reports[i].identity;
      id[key]=key==="bytes"?id[key]+1:"0".repeat(id[key].length);
      return {role:t.role,key,...reject(()=>module.decode(terminal(frames(m)),H,req))};
  })));
  await check("single-original-tail-part-omission-refused",()=>req.targets.map((t,i)=>{
    const m=clone(manifest);m.reports[i].parts.pop();
    return {role:t.role,...reject(()=>module.decode(terminal(frames(m)),H,req))};
  }));
  await check("single-original-tail-GET-receipt-refused",()=>req.targets.map((t,i)=>{
    const m=clone(manifest), ordinal=req.targets.slice(0,i+1).reduce((n,x)=>n+x.expected_parts,0)-1;
    m.part_receipts[ordinal].complete_GET_readback=false;
    return {role:t.role,ordinal,...reject(()=>module.decode(terminal(frames(m)),H,req))};
  }));
  await check("exact-four-POST-GET-counters-refuse-under-and-over",()=>
    ["blob_POSTs","blob_GETs"].flatMap(key=>[3,5].map(value=>{
      const m=clone(manifest);m[key]=value;
      return {key,value,...reject(()=>module.decode(terminal(frames(m)),H,req))};
  })));
  await check("one-API-one-storage-no-retry-contract-refused",()=>
    [["API_requests",2],["storage_requests",2],["retries",1]].map(([key,value])=>{
      const m=clone(manifest);m[key]=value;
      return {key,value,...reject(()=>module.decode(terminal(frames(m)),H,req))};
  }));
  await check("single-original-role-and-no-extra-original-required",()=>[
    ["wrong-role",m=>{m.reports[0].role="not-canonical";}],
    ["extra-report",m=>{m.reports.push(clone(m.reports[0]));}]
  ].map(([mutation,change])=>{
    const m=clone(manifest);change(m);
    return {role:req.targets[0].role,mutation,...reject(()=>module.decode(terminal(frames(m)),H,req))};
  }));
  function mutateCombined(m,change){
    const raw=m.reader_SOURCE.combined40.utf8;
    const value=JSON.parse(raw);change(value);
    const updated=JSON.stringify(value)+"\n";
    m.reader_SOURCE.combined40={identity:H.identity(updated),utf8:updated};
  }
  await check("legacy-SOURCE18-bound-cannot-replace-production-current-archive-bound",()=>[
    ["production-archive",v=>{v.production_contract.archive_bytes=3580346;}],
    ["legacy-archive",v=>{v.legacy_SOURCE18.archive_bytes=1630694;}],
    ["legacy-helper-in-production",v=>{v.legacy_SOURCE18.production_capture_uses_legacy_helper=true;}],
    ["production-part-budget",v=>{v.production_contract.immutable_parts=29;}]
  ].map(([mutation,change])=>{
    const m=clone(manifest);mutateCombined(m,change);
    return {mutation,...reject(()=>module.decode(terminal(frames(m)),H,req))};
  }));
  await check("all-original18-and-current22-SOURCE-controls-required",()=>[
    ["missing-current22",v=>{v.checks.pop();}],
    ["current22-failure",v=>{v.checks[4].status="FAIL";}],
    ["wrong-current-size-control",v=>{v.checks[4].name="legacy-size-bound";}],
    ["missing-scope",v=>{delete v.production_contract;}]
  ].map(([mutation,change])=>{
    const m=clone(manifest);mutateCombined(m,change);
    return {mutation,...reject(()=>module.decode(terminal(frames(m)),H,req))};
  }));
  yes(rows.length===28 && rows.every(r=>r.status==="PASS"),"All hosted decoder SOURCE controls required");
  return {schema:"heptatorch.canonical-held.manifest-decoder.hosted-SOURCE.v1",status:"PASS_28_HOSTED_DECODER_SOURCE_CONTROLS",
    checks:rows,actual_CPython:false,actual_artifact_or_log_GETs:0,production_report_bytes_read:0,
    fixtures_only:true,hosted_JS_executed:true,CI_triggered:false,ref_mutations:0};
}
