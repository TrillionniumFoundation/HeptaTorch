function createPrivateTraining3379Receiver(host, config, semantics) {
  "use strict";
  const identity=host.identity, need=(v,m)=>{if(!v)throw Error(m);},own=(v,k)=>Object.prototype.hasOwnProperty.call(v,k);
  function equal(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&equal(a[k],b[k]));}
  function same(a,b,m){need(equal(a,b),m);}
  function keys(value,names,message){need(value&&typeof value==="object"&&!Array.isArray(value)&&equal(Object.keys(value).sort(),[...names].sort()),message);}
  function integer(value,min,max,message){need(Number.isSafeInteger(value)&&value>=min&&value<=max,message);}
  function fact(value,message){keys(value,["bytes","sha256"],message);integer(value.bytes,0,Number.MAX_SAFE_INTEGER,message+" bytes");need(typeof value.sha256==="string"&&/^[0-9a-f]{64}$/.test(value.sha256),message+" SHA256");}
  function parse(raw){need(typeof raw==="string","one complete raw JSON text");const value=host.parseJSON(raw);need(value.stats.complete_parse&&value.stats.duplicate_keys_rejected,"complete duplicate-free lossless JSON");return value.value;}
  function one(rows,status){const out=rows.filter(row=>row.value.status===status);need(out.length===1,"one complete original record: "+status);return out[0];}
  function freeze(v){if(v&&typeof v==="object"){for(const item of Object.values(v))freeze(item);Object.freeze(v);}return v;}
  config=freeze(JSON.parse(JSON.stringify(config)));
  need(config.chunk_characters===16384&&config.maximum_total_encoded_characters===16777216
    &&config.stream_plan.length===11&&config.official_step_names.length===11
    &&config.phase_plan.length===11&&config.immutable_source_input_count===960,
    "unchanged complete original11-stream source profile");
  const streamIndex=Object.fromEntries(config.stream_plan.map((row,index)=>[row.member,index]));
  function metadata(input,completed=true){
    const run=parse(input.runRaw),jobs=parse(input.jobsRaw),artifacts=parse(input.artifactsRaw);
    need(run.id===config.run&&run.run_attempt===config.attempt&&run.head_sha===config.head
      &&run.head_branch===config.head_branch&&run.path===config.workflow&&run.workflow_id===config.workflow_id
      &&run.event===config.event&&run.repository?.full_name===config.repository
      &&run.head_repository?.full_name===config.repository,"fixed complete original source run");
    need(jobs.total_count===1&&Array.isArray(jobs.jobs)&&jobs.jobs.length===1,"complete one-job official listing");
    const job=jobs.jobs[0];
    need(job.id===config.job&&job.run_id===config.run&&job.run_attempt===config.attempt
      &&job.head_sha===config.head&&job.name===config.official_job_name,"fixed complete original source job");
    integer(artifacts.total_count,0,2,"entire bounded original artifact population");
    need(Array.isArray(artifacts.artifacts)&&artifacts.artifacts.length===artifacts.total_count,"complete original artifact listing through EOF");
    const artifactIds=new Set(),artifactNames=new Set();
    for(const artifact of artifacts.artifacts){
      integer(artifact.id,1,Number.MAX_SAFE_INTEGER,"official source artifact ID");
      integer(artifact.size_in_bytes,1,config.maximum_artifact_bytes,"original whole artifact bound");
      need(!artifactIds.has(artifact.id)&&!artifactNames.has(artifact.name),"distinct complete official artifact identities");
      artifactIds.add(artifact.id);artifactNames.add(artifact.name);
      need([config.artifact_name,config.artifact_name+"-retry"].includes(artifact.name)
        &&artifact.workflow_run?.id===config.run&&artifact.workflow_run?.head_sha===config.head
        &&artifact.expired===false&&typeof artifact.digest==="string"&&/^sha256:[0-9a-f]{64}$/.test(artifact.digest),
        "exact source artifact name, owner run, full digest and expiration");
    }
    if(!completed)return {run,job,artifacts,scope:"OFFICIAL_METADATA_ONLY",source_bytes_received:false};
    need(run.status==="completed"&&job.status==="completed"&&["success","failure"].includes(run.conclusion)
      &&run.conclusion===job.conclusion,"completed exact source run and job retain their actual conclusion");
    need(Array.isArray(job.steps)&&job.steps.length===11,"all seven YAML and four runner steps retained");
    for(let index=0;index<11;index++){const step=job.steps[index];integer(step.number,1,Number.MAX_SAFE_INTEGER,"positive exact official step number");need((index===0?step.number===1:step.number>job.steps[index-1].number)&&step.name===config.official_step_names[index]&&step.status==="completed","every original official step in exact order");}
    for(const index of [0,1,2,3,7,8,9,10])need(job.steps[index].conclusion==="success","required original source/bootstrap/finalization step "+index);
    const source=job.steps[config.source_step_index].conclusion,first=job.steps[config.first_upload_step_index].conclusion,retry=job.steps[config.retry_upload_step_index].conclusion;
    need(["success","failure"].includes(source)&&["success","failure"].includes(first)
      &&retry===(first==="success"?"skipped":"success"),"exact original source outcome and single upload retry semantics");
    need(job.conclusion===(source==="failure"||first==="failure"?"failure":"success"),"original failure is retained after evidence retry");
    return {run,job,artifacts,scope:"COMPLETE_OFFICIAL_SOURCE_METADATA_ONLY",source_outcome:source,
      chosen_artifact_name:config.artifact_name+(first==="success"?"":"-retry"),source_bytes_received:false};
  }
  function population(rows,beginLine,endLine){
    integer(beginLine,1,Number.MAX_SAFE_INTEGER,"complete parent validation line");
    integer(endLine,beginLine+1,Number.MAX_SAFE_INTEGER,"complete source evidence finalization line");
    const candidates=rows.filter(row=>row.value.status===config.chunk_status
      ||config.chunk_fields.slice(1).some(field=>own(row.value,field)));
    need(candidates.length>0,"complete nonempty source binary-like population");
    let previous=-1,encoded=0;const groups=[];
    for(const row of candidates){
      const value=row.value;need(value.status===config.chunk_status,"every binary-like record has the exact original chunk status");
      keys(value,config.chunk_fields,"all twelve original binary chunk fields, with no added or missing field");
      need(own(streamIndex,value.original_member),"no unknown complete source stream");
      const index=streamIndex[value.original_member],expected=config.stream_plan[index];
      need(value.role===expected.role&&value.encoding===config.encoding,"exact original source role and encoding");
      need(row.line>beginLine&&row.line<endLine,"all source chunks lie between parent validation and evidence finalization");
      need(index===previous||index===previous+1,"strict producer stream order without skipped or repeated members");
      if(index!==previous){groups.push({index,member:value.original_member,role:value.role,rows:[]});previous=index;}
      const group=groups[groups.length-1];need(value.chunk_index===group.rows.length,"strict original within-stream chunk order");
      integer(value.chunk_count,1,1024,"unchanged bounded complete chunk count");
      integer(value.text_offset,0,config.maximum_total_encoded_characters,"original source chunk offset");
      need(value.text_offset===value.chunk_index*16384&&typeof value.encoded==="string"
        &&value.encoded.length>0&&value.encoded.length<=16384,"original complete16KiB chunk interval");
      need(value.complete_zlib_EOF_and_byte_roundtrip===true&&typeof value.chunk_text_sha256==="string"
        &&value.chunk_text_sha256===identity(value.encoded).sha256,"complete original chunk hash and EOF roundtrip fields");
      fact(value.complete_identity,"complete declared source identity");fact(value.compressed_identity,"complete declared compressed identity");
      if(expected.expected)same(value.complete_identity,expected.expected,"fixed complete original parent identity in every chunk");
      if(expected.expected_bytes)need(value.complete_identity.bytes===expected.expected_bytes,"exact original candidate byte count");
      group.rows.push(row);encoded+=value.encoded.length;
      need(encoded<=config.maximum_total_encoded_characters,"all complete source streams share the original16MiB encoded bound");
    }
    return {groups,encoded,candidates};
  }
  function validateBinaryPopulation(logRaw,beginLine,endLine){
    const p=population(host.transport.records(logRaw),beginLine,endLine);
    return {scope:"SOURCE_POPULATION_ENVELOPE_ONLY",binary_records:p.candidates.length,
      members:p.groups.map(g=>g.member),encoded_characters:p.encoded,complete_source_payloads_decoded:false,
      actual_parent_source_bytes_received:false,actual_new_source_received:false};
  }
  function phases(rows){
    const found=rows.filter(row=>row.value.status==="COMPLETE_SOURCE_CONSTRUCTION_PHASE");
    need(found.length>=10&&found.length<=11,"all ten fixed-parent source phases precede any received parent bytes");
    for(let index=0;index<found.length;index++){
      const value=found[index].value,want=config.phase_plan[index];
      keys(value,["status","phase","source","functions","complete_report","native_executed","public_qualification"],"complete original source phase fields");
      need(value.phase===want.name&&value.functions===want.functions&&value.native_executed===false&&value.public_qualification==="HOLD","exact original source phase order and scope");
      fact(value.source,"complete phase source");fact(value.complete_report,"complete phase admission identity");
      if(want.source)same(value.source,want.source,"entire fixed original phase source");
      else need(value.source.bytes===want.expected_bytes,"entire new source phase extent");
      if(index)need(found[index-1].line<found[index].line,"strict original source phase line order");
    }
    return found;
  }
  function bootstrap(rows){
    const row=one(rows,"PASS_COMPLETE_PRIVATE_TRAINING3379_CURRENT_SOURCE_PINS_ONLY"),value=row.value;
    keys(value,["status","complete_sources","Python_compilation_only","original_parents_received","generated3379_HIA","native_executed","Torch_executed","public_qualification"],"entire bootstrap source report");
    need(value.Python_compilation_only===true&&value.original_parents_received===false&&value.generated3379_HIA===false
      &&value.native_executed===false&&value.Torch_executed===false&&value.public_qualification==="HOLD","unchanged original bootstrap-only scope");
    const expected={...config.producer_source_pins};delete expected[config.workflow];expected[config.original_transport.path]={bytes:config.original_transport.bytes,sha256:config.original_transport.sha256};
    same(Object.keys(value.complete_sources).sort(),Object.keys(expected).sort(),"all eight complete original bootstrap sources");
    const fields=["st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"];
    for(const [path,pin]of Object.entries(expected)){
      const record=value.complete_sources[path];keys(record,["identity","physical"],"complete source physical receipt");same(record.identity,pin,"every original complete source bootstrap pin");
      keys(record.physical,fields,"all seven original source physical fields");
      need(Object.values(record.physical).every(x=>typeof x==="string"&&/^[0-9]+$/.test(x))&&record.physical.st_nlink==="1"
        &&BigInt(record.physical.st_size)===BigInt(pin.bytes)&&(BigInt(record.physical.st_mode)&61440n)===32768n,"complete original ordinary-file physical receipt");
    }
    return row;
  }
  function finalized(rows,official){
    const row=one(rows,"COMPLETE_PRIVATE_TRAINING3379_SOURCE_UPLOAD_FINALIZED"),value=row.value;
    keys(value,["status","artifact_id","artifact_name","bytes","sha256","source_step_outcome","native_qualification_claimed","original_default_changed","full_pytorch_rewrite_complete","public_qualification"],"complete original ten-field artifact finalization");
    const artifact=official.artifacts.artifacts.find(x=>x.id===value.artifact_id);
    need(artifact&&value.artifact_name===artifact.name&&value.artifact_name===official.chosen_artifact_name
      &&value.bytes===artifact.size_in_bytes&&"sha256:"+value.sha256===artifact.digest
      &&value.source_step_outcome===official.source_outcome&&value.native_qualification_claimed===false
      &&value.original_default_changed===false&&value.full_pytorch_rewrite_complete===false&&value.public_qualification==="HOLD",
      "complete artifact receipt binds the same actual official upload and source outcome");
    return {row,artifact};
  }
  function decodeGroup(group){
    const expected=config.stream_plan[group.index],first=group.rows[0].value;
    need(group.rows.length===first.chunk_count,"all complete chunks for "+group.member);
    const pin=expected.expected||first.complete_identity;
    const decoded=host.transport.decodeChunks(group.rows,group.member,group.role,pin,
      {chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:pin.bytes,maximumEncodedCharacters:16777216});
    const raw=host.utf8.decode(decoded.bytes);same(identity(raw),pin,"entire decoded UTF8 source bytes");
    need(host.utf8.encode(raw).length===decoded.bytes.length,"strict full UTF8 byte roundtrip");
    return {raw,proof:decoded.proof,receipt:{member:group.member,role:group.role,complete_identity:pin,
      compressed_identity:first.compressed_identity,chunks:group.rows.length,
      encoded_characters:group.rows.reduce((n,row)=>n+row.value.encoded.length,0),all12_original_chunk_fields_preserved:true}};
  }
  function evidenceFault(message,parents,proof,original){
    const error=new Error(message);error.complete_verified_fixed_parents=parents;error.complete_verified_fixed_parent_proof=proof;
    error.original_source_failure_preserved=original?.job?.conclusion==="failure";error.candidate_qualified=false;return error;
  }
  async function receiveActual(input){
    need(input&&typeof input.logRaw==="string","one complete original source job log");
    const official=metadata(input,true),logBytes=host.utf8.encode(input.logRaw);
    need(host.utf8.decode(logBytes)===input.logRaw,"complete original official log UTF8 roundtrip");
    const rows=host.transport.records(input.logRaw),initial=bootstrap(rows),phase=phases(rows),final=finalized(rows,official);
    need(initial.line<phase[0].line&&phase[9].line<final.row.line,"complete original source producer record order");
    const p=population(rows,phase[9].line,final.row.line),parents={},proof={},decoded={},receipts=[];
    for(const group of p.groups){
      try{
        const value=decodeGroup(group);decoded[group.member]=value.raw;receipts.push(value.receipt);
        if(group.index<5){const spec=config.stream_plan[group.index];semantics.checkFixedParent(spec.parent,value.raw);parents[spec.parent]=value.raw;proof[spec.parent]=value.proof;}
      }catch(error){throw evidenceFault(String(error),parents,proof,official);}
    }
    need(Object.keys(parents).length===5,"all five whole immutable parent sources actually received");
    const parentEnd=p.groups[4].rows.at(-1).line;
    if(phase.length===11)need(parentEnd<phase[10].line,"all five parent sources were wholly exported before the new3379 source admission");
    const base={official_run:{id:config.run,attempt:config.attempt,head:config.head,conclusion:official.run.conclusion},
      official_job:{id:config.job,conclusion:official.job.conclusion,source_outcome:official.source_outcome,complete_steps:official.job.steps},
      complete_log:identity(logBytes),complete_run_metadata:identity(input.runRaw),complete_jobs_metadata:identity(input.jobsRaw),
      complete_artifacts_metadata:identity(input.artifactsRaw),complete_original_bootstrap:initial.value,
      complete_source_phase_records:phase.map(row=>row.value),complete_original_upload_finalization:final.row.value,
      artifact_metadata_only:final.artifact,artifact_archive_received:false,complete_parent_proofs:proof,
      complete_stream_receipts:receipts,complete_encoded_characters:p.encoded,all_other_complete_JSON_records:rows.filter(row=>!p.candidates.includes(row)),
      all_fixed_parent_source_bytes_received:true,all_fixed_parent_full_SHA256_verified:true,
      received_sources_not_executed:true,Python_executed_by_receiver:false,native_or_Torch_executed:false,
      numerical_qualification_transferred:false,full_pytorch_rewrite_complete:false,public_qualification:"HOLD"};
    if(p.groups.length<11){
      need(official.source_outcome==="failure","incomplete new candidate cannot accompany a successful source producer");
      return {parents,partial_candidate_sources:Object.fromEntries(Object.entries(decoded).filter(([name])=>!name.startsWith("parents/"))),
        proof:{...base,status:"PASS_COMPLETE_FIXED_FIVE_PARENT_SOURCE_BYTES_ONLY",
          original_job_failure_retained:true,complete_candidate_source_and_reports_received:false,
          current3379_source_admitted:false,new_candidate_validation:"INCOMPLETE_OR_FAILED",complete_exported_streams_received:p.groups.length}};
    }
    need(official.source_outcome==="success"&&phase.length===11,"complete candidate streams require actual new-source phase success");
    need(phase[10].line<p.groups[5].rows[0].line,"candidate source follows complete new source phase admission");
    const semantic=semantics.verifyCompleteCandidate(parents,decoded,receipts,phase.map(row=>row.value));
    const execution=one(rows,"PASS_COMPLETE_FIXED_PARENTS_AND_NEW3379_SOURCE_EXPORT_ONLY");
    need(p.groups[10].rows.at(-1).line<execution.line&&execution.line<final.row.line,"entire source-export success after every full stream and before artifact finalization");
    semantics.verifyExecution(execution.value,semantic,receipts,p.encoded);
    same(phase[10].value.source,identity(decoded["candidate3379/aggregate.hepta"]),"new phase identity equals whole candidate bytes");
    same(phase[10].value.complete_report,identity(decoded["candidate3379/source-admission.json"]),"new phase report identity equals whole source admission bytes");
    return {parents,candidate:decoded["candidate3379/aggregate.hepta"],complete_reports:semantic.reports,
      proof:{...base,status:"PASS_COMPLETE_FIXED_PARENTS_AND_NEW3379_SOURCE_BYTES_ONLY",complete_candidate_source_and_reports_received:true,
        current3379_source_admitted:true,complete_independent_candidate_source_checks:semantic.proof,
        original_job_failure_retained:official.job.conclusion==="failure",native_qualification_claimed:false}};
  }
  return Object.freeze({receiveActual,inspectOfficialStatus:input=>metadata(input,false),validateBinaryPopulation,
    source_profile:config,source_only:true});
}
