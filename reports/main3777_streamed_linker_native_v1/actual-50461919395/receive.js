function receiveCurrent3777NativeReports(input, identity, transport, parseJSON, utf8) {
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
  const expected = {
    run:{bytes:13788,sha256:"b6c3ddf10f0ba341f38c0518f621d0492c3f060e38bfb34d2b74949cc4f2370d"},
    jobs:{bytes:5161,sha256:"1c233c4c1e27c41184fd771b308628eff1ca8ac75eb831a706a802e1e1dc20a6"},
    artifacts:{bytes:795,sha256:"a40c9a1b31d89a927a73189ed5e413859e15ea8c66416f1f1d6234f229be4f1e"},
    whole_log:{bytes:1965178,sha256:"c2b85e7d5a3fdd2a4990dedb5a42c78afba541fc83f4f811021b10702432a02c"}
  };
  for(const [key,wanted] of Object.entries(expected))same(identity(input[key]),wanted,"complete fixed official input "+key);
  const run=parse(input.run,"run").value,jobs=parse(input.jobs,"jobs").value,artifacts=parse(input.artifacts,"artifacts").value;
  const head="060b3dfc11da2e080508d7a435a65191207e0097",runID=50461919395,jobID=155703222548;
  need(run.id===runID&&run.run_attempt===1&&run.head_sha===head&&run.workflow_id===460157265&&run.status==="completed"&&run.conclusion==="success","exact terminal run and immutable execution head");
  need(run.path===".github/workflows/hia-main3777-qualified-streamed-linker-native.yml"&&run.head_branch==="hia/continuation-20261215"&&run.event==="push","exact original push workflow and branch");
  need(run.repository.full_name==="TrillionniumFoundation/HeptaTorch","original public repository");
  need(jobs.total_count===1&&jobs.jobs.length===1,"complete one-job official census");
  const job=jobs.jobs[0];
  need(job.id===jobID&&job.run_id===runID&&job.run_attempt===1&&job.head_sha===head&&job.name==="native"&&job.status==="completed"&&job.conclusion==="success","complete selected official job");
  const steps=[
    "Set up job",
    "Check out exact main3777 source, historical qualification and complete controller",
    "Check out the fixed original toolchain and all215 inputs",
    "Check out the fixed upstream HIA compiler source",
    "Admit every main3777 body, all63 modules, exact21-import Owner and complete source checks",
    "Bind complete actual historical linker evidence and admit current streamed source",
    "Rebuild the original compiler and complete fixed toolchain once",
    "Cold-build qualified streamed linker A with all four original children",
    "Independently cold-build qualified streamed linker B with all four original children",
    "Require both fresh tools to equal the actual qualified image and every whole product",
    "Compile and link both complete63-object main3777 images with all128 original child receipts",
    "Preserve every original attempted tool input without changing failures",
    "Archive every complete attempted byte and export bounded whole report parts",
    "Upload complete main3777 streamed-linker native evidence",
    "Retry only this failed evidence upload once",
    "Require a finalized complete artifact identity without changing prior failures",
    "Post Check out the fixed upstream HIA compiler source",
    "Post Check out the fixed original toolchain and all215 inputs",
    "Post Check out exact main3777 source, historical qualification and complete controller",
    "Complete job"
  ];
  same(job.steps.map(s=>s.name),steps,"all20 original official steps and exact order");
  same(job.steps.map(s=>s.number),[...Array.from({length:16},(_,i)=>i+1),30,31,32,33],"actual sparse original step ordinals");
  for(const step of job.steps)need(step.status==="completed"&&step.conclusion===(step.number===15?"skipped":"success"),"unchanged actual outcome step"+step.number);
  need(artifacts.total_count===1&&artifacts.artifacts.length===1,"entire official artifact census");
  const artifact=artifacts.artifacts[0];
  need(artifact.id===17300012340&&artifact.name==="hia-main3777-qualified-streamed-50461919395-1"&&artifact.size_in_bytes===110293923&&artifact.digest==="sha256:d14654a724bd58284c87fba2911db3fbdc77691ee2208b16d986c2258b9615d7"&&artifact.expired===false,"exact finalized official ZIP identity");
  need(artifact.workflow_run.id===runID&&artifact.workflow_run.head_sha===head,"official archive belongs to this run and head");
  const rows=transport.records(input.whole_log);
  const one=status=>{const xs=rows.filter(r=>r.value.status===status);need(xs.length===1,"one complete "+status+" record");return xs[0];};
  const exportRow=one("PASS_COMPLETE_MAIN3777_STREAMED_LINKER_REPORT_EXPORT").value;
  const archiveRow=one("PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE").value;
  const final=one("COMPLETE_MAIN3777_STREAMED_LINKER_EVIDENCE_UPLOAD_FINALIZED").value;
  need(final.artifact_id===artifact.id&&final.digest===artifact.digest.slice(7)&&final.url==="https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/"+runID+"/artifacts/"+artifact.id&&final.earlier_failure_conclusions_changed===false,"exact upload finalizer joined to official metadata");
  need(exportRow.complete_files===81&&exportRow.streams===87&&exportRow.encoded_characters===1710280&&exportRow.whole_selected_bytes===8889214&&exportRow.earlier_failures_unchanged===true&&exportRow.qualification==="TRANSPORT_ONLY","complete actual export census and bounded receiving scope");
  pin(exportRow.plan,1048576,"index");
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
  need(archiveRow.application_executed===false&&archiveRow.qualification==="HOLD"&&archiveRow.complete_files===3322,"full original archive producer scope and all3322 members");
  same(archiveRow.archive,{bytes:111355940,sha256:"1f49f47113345f224681beb7e34341488ec1ba1f15f4774ff6109b66846311a2"},"complete archive original producer identity");
  return {
    files,planRaw,
    receipt:{
      schema:"heptatorch.main3777.actual-native-complete-log-receipt.v1",status:"PASS_COMPLETE_ORIGINAL_MAIN3777_NATIVE_REPORT_TRANSPORT",
      official:{run_id:runID,job_id:jobID,attempt:1,head_sha:head,workflow_id:460157265,run:expected.run,jobs:expected.jobs,artifacts:expected.artifacts,whole_log:expected.whole_log},
      official_artifact:artifact,complete_archive_producer_record:archiveRow,export_record:exportRow,index:{identity:exportRow.plan,proof:decodedIndex.proof,lossless_json:planParse.stats},
      complete_files:fileProof,missing_intended_reports:plan.missing_intended_reports,complete_log_JSON_objects:rows.length,complete_binary_chunks:allChunks.length,
      complete_streams:orderedStreams.length,complete_raw_bytes:totalRaw,complete_encoded_characters:encoded,
      all12_original_chunk_fields_verified:true,original_limits_unchanged:true,full_original_file_bytes_retained:true,
      complete_ZIP_payload_received:false,complete_archive_payload_received:false,artifact_identity_source:"official final artifact metadata and exact original upload finalizer",
      native_semantic_qualification_performed_by_this_transport:false,native_executed_here:false,Torch_executed_here:false,qualification:"TRANSPORT_ONLY",
      assertions,checks:assertions.length
    }
  };
}