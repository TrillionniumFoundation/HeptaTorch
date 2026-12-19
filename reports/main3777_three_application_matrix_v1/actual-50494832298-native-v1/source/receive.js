function receiveCurrent3777MatrixNativeReports(input, identity, transport, parseJSON, utf8) {
  "use strict";
  const assertions = [];
  function need(ok, label) { if (!ok) throw new Error(label); assertions.push(label); }
  function equal(a,b) {
    if(a===b)return true;
    if(a===null||b===null||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;
    const x=Object.keys(a).sort(),y=Object.keys(b).sort();
    return x.length===y.length&&x.every((k,i)=>k===y[i]&&equal(a[k],b[k]));
  }
  const same=(a,b,label)=>need(equal(a,b),label);
  const pin=(value,maximum,label)=>{
    need(value&&Object.keys(value).sort().join(",")==="bytes,sha256",label+" exact identity keys");
    need(Number.isSafeInteger(value.bytes)&&value.bytes>=0&&value.bytes<=maximum&&/^[0-9a-f]{64}$/.test(value.sha256),label+" bounded whole identity");return value;
  };
  const parse=(raw,label)=>{const p=parseJSON(raw);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected,label+" lossless complete JSON");return p;};
  const expected = {"run":{"bytes":13773,"sha256":"2583808ad83697b32c3bef5ae251acab9d43d8f9bc02fc4a097a719ce76fd30c"},"jobs":{"bytes":11011,"sha256":"33822ea4c5d87812a2d8ef4316a081ab1441e0b1fb05ec2b5c060d603a7ddc02"},"artifacts":{"bytes":3053,"sha256":"38e2888f8c053b195126c46e11f1379530198a331d7fda0e303abd2ebd5a8a36"},"whole_log":{"bytes":2278825,"sha256":"4b41ff8879977dd6f2c43ddc052442a2cb14f56f77c8fb8eff0f2155216d187c"}};
  for(const [key,wanted] of Object.entries(expected))same(identity(input[key]),wanted,"complete fixed official input "+key);
  const run=parse(input.run,"run").value,jobs=parse(input.jobs,"jobs").value,artifacts=parse(input.artifacts,"artifacts").value;
  const head="0f6e99e3e84aac4d6c0eb3dfcb1734cfe68cc237",runID=50494832298,jobID=155805203695;
  need(run.id===runID&&run.run_attempt===1&&run.head_sha===head&&run.workflow_id===460214570&&run.status==="completed"&&run.conclusion==="success","exact terminal run and immutable execution head");
  need(run.path===".github/workflows/hia-main3777-three-application-matrix.yml"&&run.head_branch==="hia/continuation-20261215"&&run.event==="push","exact original push workflow and branch");
  need(run.repository.full_name==="TrillionniumFoundation/HeptaTorch","original public repository");
  need(jobs.total_count===1&&jobs.jobs.length===1,"complete one-job official census");
  const job=jobs.jobs[0];
  need(job.id===jobID&&job.run_id===runID&&job.run_attempt===1&&job.head_sha===head&&job.name==="native"&&job.status==="completed"&&job.conclusion==="success","complete selected official job");
  const steps=["Set up job","Check out exact main3777 source, historical qualification and complete controller","Check out exact18f historical Bool25 source inputs without modifying current repairs","Check out the fixed original toolchain and all215 inputs","Check out the fixed upstream HIA compiler source","Checkout complete immutable original94 suite and all41 original files","Checkout complete historical92 reports, fixed sources and all43 custody parts","Checkout all17 original pinned reference and Owner transport inputs once","Admit every main3777 body, all63 modules, exact21-import Owner and complete source checks","Bind complete actual historical linker evidence and admit current streamed source","Rebuild the original compiler and complete fixed toolchain once","Cold-build qualified streamed linker A with all four original children","Independently cold-build qualified streamed linker B with all four original children","Require both fresh tools to equal the actual qualified image and every whole product","Compile and link both complete63-object main3777 images with all128 original child receipts","Run complete original and current original94 source gates","Bind exact current3777 paired images and recover full fixed92 reference","Execute original94 native/pure/fixed92 on cold image a","Execute original94 native/pure/fixed92 on cold image b","Join both whole original94 native/Owner replays and unchanged14field reference comparisons","Stage entire bool25 and the original17 fixed reference inputs","Run complete original and current bool25 source gates","Run all bool25 original native and fixed Torch trajectories on the same current3777 pair","Stage entire saved6_22 and the original17 fixed reference inputs","Run complete original and current saved6_22 source gates","Run all saved6_22 original native and fixed Torch trajectories on the same current3777 pair","Preserve every original attempted tool input without changing failures","Archive every complete attempted byte and export bounded whole report parts","Upload complete main3777 streamed-linker native evidence","Retry only this failed evidence upload once","Require a finalized complete artifact identity without changing prior failures","Always archive all complete original94 evidence and failures","Upload entire current3777 original94 evidence","Record official complete current3777 original94 artifact identity","Always archive all complete bool25 evidence and failures","Upload entire current3777 bool25 evidence","Record official complete current3777 bool25 artifact identity","Always archive all complete saved6_22 evidence and failures","Upload entire current3777 saved6_22 evidence","Record official complete current3777 saved6_22 artifact identity","Post Checkout all17 original pinned reference and Owner transport inputs once","Post Checkout complete historical92 reports, fixed sources and all43 custody parts","Post Checkout complete immutable original94 suite and all41 original files","Post Check out the fixed upstream HIA compiler source","Post Check out the fixed original toolchain and all215 inputs","Post Check out exact18f historical Bool25 source inputs without modifying current repairs","Post Check out exact main3777 source, historical qualification and complete controller","Complete job"];
  same(job.steps.map(s=>s.name),steps,"all48 current matrix official steps and exact order");
  same(job.steps.map(s=>s.number),[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,74,75,76,77,78,79,80,81],"actual sparse original step ordinals");
  for(const step of job.steps)need(step.status==="completed"&&step.conclusion===(step.number===30?"skipped":"success"),"unchanged actual outcome step"+step.number);
  need(artifacts.total_count===4&&artifacts.artifacts.length===4,"entire official four-artifact census");
  const allArtifactPins=[{"id":17314211049,"name":"hia-main3777-bool25-50494832298-1","bytes":706673976,"digest":"sha256:8e43eb14727b003afca82933363b4d02c613c97ccf24a6df05044af66b094cbe","expired":false},{"id":17313909382,"name":"hia-main3777-saved6_22-50494832298-1","bytes":714035094,"digest":"sha256:94d0364f3eb66a139916dba52929435c816f92cec8080cc6c9ab3f0b6963d1ad","expired":false},{"id":17313776420,"name":"hia-main3777-matrix-native-50494832298-1","bytes":122371456,"digest":"sha256:842669f36ae95165f9a7ddd6014424aae2d3d758a3313e99c6c8fb7006e0aa7d","expired":false},{"id":17312899511,"name":"hia-main3777-original94-50494832298-1","bytes":122361608,"digest":"sha256:c51a01987b4bb104fed34b4a86b990a4b27ecece67b7120e07f2a27456c95ee7","expired":false}];
  same(artifacts.artifacts.map(a=>({id:a.id,name:a.name,bytes:a.size_in_bytes,digest:a.digest,expired:a.expired})),allArtifactPins,"all four complete current official artifact identities and order");
  for(const a of artifacts.artifacts)need(a.workflow_run.id===runID&&a.workflow_run.head_sha===head&&a.workflow_run.head_branch==="hia/continuation-20261215"&&a.expired===false,"every official archive belongs to this run/head "+a.id);
  const selectedArtifacts=artifacts.artifacts.filter(a=>a.id===17313776420);
  need(selectedArtifacts.length===1,"one exact original native artifact");
  const artifact=selectedArtifacts[0];
  need(artifact.name==="hia-main3777-matrix-native-50494832298-1"&&artifact.size_in_bytes===122371456&&artifact.digest==="sha256:842669f36ae95165f9a7ddd6014424aae2d3d758a3313e99c6c8fb7006e0aa7d"&&artifact.expired===false,"exact finalized official native ZIP identity");
  const rows=transport.records(input.whole_log);
  const one=status=>{const xs=rows.filter(r=>r.value.status===status);need(xs.length===1,"one complete "+status+" record");return xs[0];};
  const exportRecord=one("PASS_COMPLETE_MAIN3777_STREAMED_LINKER_REPORT_EXPORT");
  const finalRecord=one("COMPLETE_MAIN3777_STREAMED_LINKER_EVIDENCE_UPLOAD_FINALIZED");
  const allArchiveRecords=rows.filter(r=>r.value.status==="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE");
  need(allArchiveRecords.length===2,"retain both actual native and application archive summaries");
  const nativeArchiveRecords=allArchiveRecords.filter(r=>r.value.application_executed===false);
  need(nativeArchiveRecords.length===1,"one exact native archive summary, separate from application archiver");
  const archiveRecord=nativeArchiveRecords[0];
  same([exportRecord.line,archiveRecord.line,finalRecord.line],[4419,4420,4480],"exact native export/archive/finalizer source lines");
  need(exportRecord.line<archiveRecord.line&&archiveRecord.line<finalRecord.line,"native archive is bounded by its own export and upload finalizer");
  same(archiveRecord.value,{"application_executed":false,"archive":{"bytes":124030385,"sha256":"536cbcb4e83843a0cecb1748261ec1f93c81e9ac7baab135e97261d472db2443"},"complete_files":7705,"qualification":"HOLD","status":"PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"},"complete exact native archive record");
  const exportRow=exportRecord.value,archiveRow=archiveRecord.value,final=finalRecord.value;
  need(final.artifact_id===artifact.id&&final.digest===artifact.digest.slice(7)&&final.url==="https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/"+runID+"/artifacts/"+artifact.id&&final.earlier_failure_conclusions_changed===false,"exact upload finalizer joined to official metadata");
  need(exportRow.complete_files===81&&exportRow.streams===87&&exportRow.encoded_characters===1710804&&exportRow.whole_selected_bytes===8877767&&exportRow.earlier_failures_unchanged===true&&exportRow.qualification==="TRANSPORT_ONLY","complete actual export census and bounded receiving scope");
  pin(exportRow.plan,1048576,"index");
  same(exportRow.plan,{"bytes":94277,"sha256":"f8323098047d054a12195b02f527c5c71145e4c670b81f35cb0f911f1847aeb4"},"exact current complete native export index identity");
  const format={chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304};
  const indexName="main3777-streamed-linker-complete-export-plan.json",indexRole="main3777-streamed-linker-complete-report-index";
  const decodedIndex=transport.decodeChunks(rows,indexName,indexRole,exportRow.plan,format);
  const planRaw=utf8.decode(decodedIndex.bytes),planParse=parse(planRaw,"complete export index"),plan=planParse.value;
  need(equal(identity(utf8.encode(planRaw)),identity(decodedIndex.bytes)),"exact UTF8 index roundtrip");
  need(plan.schema==="heptatorch.main3777.streamed-linker.complete-report-export-plan.v1"&&plan.qualification==="TRANSPORT_ONLY"&&plan.raw_part_bytes===900000&&plan.original_raw_stream_cap===1048576&&plan.original_global_encoded_character_cap===4194304&&plan.original_chunk_characters===16384,"all unchanged original export limits");
  need(plan.all_whole_file_bytes_retained===true&&plan.no_native_execution_in_export===true&&plan.no_qualification_promoted===true,"complete original transport-only claims");
  need(Array.isArray(plan.complete_files)&&plan.complete_files.length===81&&Array.isArray(plan.missing_intended_reports),"whole files and explicit missing intended list");
  const allChunks=rows.filter(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK");
  const files=Object.create(null),fileProof=[],orderedStreams=[decodedIndex],seenMembers=new Set([indexName]),names=[];
  let totalRaw=0,partCount=0;
  for(const row of plan.complete_files){
    const name=row.path;need(typeof name==="string"&&name.length>0&&!name.startsWith("/")&&!name.includes("\\")&&name.split("/").every(x=>x&&x!=="."&&x!==".."),"canonical original report path "+name);
    need(!Object.hasOwn(files,name),"unique complete report "+name);names.push(name);
    pin(row.complete_identity,16777216,"whole "+name);totalRaw+=row.complete_identity.bytes;need(totalRaw<=67108864,"unchanged64MiB whole selected limit");
    need(row.complete_original_physical&&typeof row.complete_original_physical==="object"&&!Array.isArray(row.complete_original_physical),"complete original physical record retained "+name);
    need(Array.isArray(row.complete_parts)&&row.complete_parts.length>0,"complete contiguous part list "+name);
    let offset=0,raw="";const proofs=[];
    for(let i=0;i<row.complete_parts.length;i++){
      const part=row.complete_parts[i],member="reports/"+name+".part-"+String(i).padStart(4,"0")+".utf8";
      need(part.member===member&&part.role==="main3777-streamed-linker-complete-report-part"&&part.part_index===i&&part.start===offset,"exact original part path/index/start "+member);
      pin(part.complete_identity,900000,"part "+member);pin(part.compressed_identity,4194304,"compressed "+member);
      need(part.end_exclusive===offset+part.complete_identity.bytes&&part.end_exclusive<=row.complete_identity.bytes,"exact original part extent "+member);
      need(part.complete_identity.bytes>0||(row.complete_identity.bytes===0&&i===0&&row.complete_parts.length===1),"the original empty file is one complete nonempty compressed stream");
      need(!seenMembers.has(member),"unique original compressed stream "+member);seenMembers.add(member);
      const decoded=transport.decodeChunks(rows,member,part.role,part.complete_identity,format);
      same(decoded.proof.compressed_identity,part.compressed_identity,"index compressed identity "+member);
      const chars=decoded.chunks.reduce((n,c)=>n+c.value.encoded.length,0);
      need(chars===part.encoded_characters,"all original encoded characters "+member);
      const text=utf8.decode(decoded.bytes);same(identity(utf8.encode(text)),part.complete_identity,"strict complete UTF8 range "+member);
      raw+=text;offset=part.end_exclusive;partCount++;orderedStreams.push(decoded);proofs.push(decoded.proof);
    }
    need(offset===row.complete_identity.bytes,"entire original file extent "+name);
    same(identity(raw),row.complete_identity,"whole reconstructed original file SHA256 "+name);
    files[name]=raw;fileProof.push({path:name,complete_identity:row.complete_identity,complete_original_physical:row.complete_original_physical,complete_parts:row.complete_parts,complete_transport_proofs:proofs});
  }
  same(names,[...names].sort(),"original sorted file order");
  need(totalRaw===plan.whole_selected_bytes&&totalRaw===exportRow.whole_selected_bytes&&partCount===plan.complete_part_streams&&partCount+1===exportRow.streams,"whole stream/file/raw-byte census");
  const chunkRows=orderedStreams.flatMap(x=>x.chunks);
  same(chunkRows.map(x=>x.line),allChunks.map(x=>x.line),"every original chunk exactly once in complete stream order");
  const encoded=allChunks.reduce((n,r)=>n+r.value.encoded.length,0);
  need(encoded===exportRow.encoded_characters&&encoded<=4194304,"unchanged4MiB global encoded gate including index");
  need(archiveRow.application_executed===false&&archiveRow.qualification==="HOLD"&&archiveRow.complete_files===7705,"full original native archive producer scope and all7705 members");
  same(archiveRow.archive,{"bytes":124030385,"sha256":"536cbcb4e83843a0cecb1748261ec1f93c81e9ac7baab135e97261d472db2443"},"complete archive original producer identity");
  return {
    files,planRaw,
    receipt:{
      schema:"heptatorch.main3777.matrix.actual-native-complete-log-receipt.v1",status:"PASS_COMPLETE_ORIGINAL_MAIN3777_NATIVE_REPORT_TRANSPORT",
      official:{run_id:runID,job_id:jobID,attempt:1,head_sha:head,workflow_id:460214570,run:expected.run,jobs:expected.jobs,artifacts:expected.artifacts,whole_log:expected.whole_log},
      official_artifact:artifact,all_official_artifacts:artifacts.artifacts,all_same_status_archive_records:allArchiveRecords,complete_archive_producer_record:archiveRow,export_record:exportRow,index:{identity:exportRow.plan,proof:decodedIndex.proof,lossless_json:planParse.stats},
      complete_files:fileProof,missing_intended_reports:plan.missing_intended_reports,complete_log_JSON_objects:rows.length,complete_binary_chunks:allChunks.length,
      complete_streams:orderedStreams.length,complete_raw_bytes:totalRaw,complete_encoded_characters:encoded,
      all12_original_chunk_fields_verified:true,original_limits_unchanged:true,full_original_file_bytes_retained:true,
      complete_ZIP_payload_received:false,complete_archive_payload_received:false,artifact_identity_source:"official final artifact metadata and exact original upload finalizer",
      native_semantic_qualification_performed_by_this_transport:false,native_executed_here:false,Torch_executed_here:false,application_archive_payloads_received:false,application_qualification_performed:false,qualification:"TRANSPORT_ONLY",
      assertions,checks:assertions.length
    }
  };
}