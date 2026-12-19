function createMain3908MetadataReceiver(U,utf8,parseJSON,codec,transportFactory,streamSHA,intakeFactory){
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),need=(x,m)=>{if(!x)throw Error("main3908 actual metadata: "+m);};
 const intake=intakeFactory(U,utf8,parseJSON,codec,transportFactory,streamSHA);
 async function receive(input,io){
  const checks=[];const check=(x,m)=>{need(x,m);checks.push(m);};
  check(input.schema==="heptatorch.main3908.metadata-actual-input.v1","exact metadata input schema");
  const parsed=(raw)=>parseJSON(raw).value;
  for(const[name,raw]of Object.entries(input.complete_originals))check(eq(U.identity(raw),input.original_identities[name]),"entire fixed original "+name);
  const run=parsed(input.complete_originals.run),jobs=parsed(input.complete_originals.jobs),artifacts=parsed(input.complete_originals.artifacts),log=input.complete_originals.log;
  check(run.id===50543842989&&run.head_sha==="fb6f9ebf474100f63eb84d85da2ce608e2e55833"&&run.run_attempt===1&&run.workflow_id===460791665&&run.event==="push"&&run.status==="completed"&&run.conclusion==="success"&&run.path===".github/workflows/hia-main3908-native-report-metadata-receive.yml","exact completed metadata receiver run");
  check(jobs.total_count===1&&jobs.jobs.length===1,"complete metadata job population");
  const job=jobs.jobs[0];
  check(job.id===155957469108&&job.run_id===run.id&&job.run_attempt===1&&job.head_sha===run.head_sha&&job.status==="completed"&&job.conclusion==="success","exact original metadata job");
  check(eq(job.steps.map(s=>s.number),[1,2,3,4,5,6,12,13])&&job.steps.every(s=>s.status==="completed"&&s.conclusion==="success"),"all eight actual metadata job steps and terminal outcomes");
  check(artifacts.total_count===1&&artifacts.artifacts.length===1,"whole metadata artifact population");
  const artifact=artifacts.artifacts[0];
  check(artifact.id===17331558879&&artifact.name==="hia-main3908-native-report-metadata-50543842989-1"&&artifact.size_in_bytes===137162808&&artifact.expired===false&&artifact.workflow_run.id===run.id&&artifact.workflow_run.head_sha===run.head_sha,"exact actual metadata artifact provenance");
  const records=[],terminals=[];let offset=0;
  for(const line of log.split("\n")){
   const m=/^\d{4}-\d\d-\d\dT[\d:.]+Z (\{.*\})\r?$/.exec(line);
   if(m){const result=parseJSON(m[1]),v=result.value;
    if(v.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK")records.push({value:v,complete_original_json:m[1],log_utf16_offset:offset,JSON_stats:result.stats});
    if(v.schema==="heptatorch.public.tensor-baseline-cdfa-export-complete.v1")terminals.push(v);
   }
   offset+=line.length+1;
  }
  check(records.length===40&&terminals.length===1,"all forty complete original chunks and one terminal");
  const invPin={bytes:12116,sha256:"2b65192112be36a0de31b2843ef45c45a577e40cd9c9ceb7589c2619e0bc5f28"};
  const d=intake.transport.decodeChunks(records,"tensor-baseline/complete-inventory.json","complete-public-tensor-baseline-inventory",invPin,{chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304});
  const invRaw=utf8.decode(d.bytes),admission=intake.validate(invRaw,d.proof,records,terminals[0]);
  check(eq(terminals[0].inventory,invPin),"terminal binds entire original inventory");
  const invLoc=await io.publish(invRaw,"complete-original-inventory.json"),files=[];
  for(const f of admission.inventory.files){
   const received=await intake.receiveFile(records,f,io),rawParts=[];
   for(const p of received.complete_parts){
    const encoded=io.readCapturedPart(f.path,p.index),part=codec.decodeBase64(encoded);
    check(eq(U.identity(part),p.raw_identity),"same fully received original part "+f.path+"/"+p.index);rawParts.push(part);
   }
   const bytes=new Uint8Array(f.complete_identity.bytes);let at=0;for(const b of rawParts){bytes.set(b,at);at+=b.length;}
   check(at===bytes.length&&eq(U.identity(bytes),f.complete_identity),"whole file independent reassembly "+f.path);
   const raw=utf8.decode(bytes);check(eq(U.identity(raw),f.complete_identity),"whole original UTF-8 metadata "+f.path);
   const whole=await io.publish(raw,"original-metadata/"+f.path);
   io.captureWhole(f.path,raw,received,whole);files.push({...received,whole_original_UTF8_blob:whole});
  }
  const byPath=Object.fromEntries(files.map(f=>[f.path,f])),get=name=>parsed(io.readCapturedWhole(name));
  const receiverResult=get("result.json"),manifest=get("original-complete-archive.json"),plan=get("original-complete-export-plan.json");
  const sourceBefore=get("source-before.json"),sourceAfter=get("source-after.json"),context=get("workflow-context.json");
  const c=parsed(input.complete_receiver_contract),lock=parsed(input.complete_source_lock);
  check(receiverResult.status==="PASS_COMPLETE_ORIGINAL_ZIP_AND_REPORT_METADATA_ONLY"&&receiverResult.original_failure_reclassified===false&&receiverResult.actual_TAR_payload_reports_received===false&&receiverResult.actual_ELF_stack_or_behavior_recomputed===false&&receiverResult.archived_code_executed===false&&receiverResult.native_reexecuted===false&&receiverResult.Torch_reexecuted===false&&receiverResult.runtime_qualified===false,"actual metadata success retains original failure and all application boundaries");
  check(eq(receiverResult.complete_ZIP,c.zip)&&eq(receiverResult.complete_original_archive_manifest,byPath["original-complete-archive.json"].complete_original_identity)&&eq(receiverResult.complete_original_export_plan,byPath["original-complete-export-plan.json"].complete_original_identity)&&eq(receiverResult.complete_original_archive,manifest.archive),"complete original ZIP, manifest, plan and gzip identities");
  check(eq(sourceBefore.complete_sources,sourceAfter.complete_sources)&&eq(sourceBefore.complete_source_lock,U.identity(input.complete_source_lock))&&eq(sourceAfter.complete_source_lock,sourceBefore.complete_source_lock)&&sourceAfter.complete_source_bytes_unchanged===true,"complete original receiver source and physical before-after identity");
  check(eq(Object.keys(sourceBefore.complete_sources).sort(),Object.keys(lock.files).sort()),"whole fixed receiver source census");
  for(const[name,pin]of Object.entries(lock.files))check(eq(sourceBefore.complete_sources[name].identity,pin),"complete actual fixed source input "+name);
  check(context.GITHUB_REPOSITORY==="TrillionniumFoundation/HeptaTorch"&&context.GITHUB_SHA===run.head_sha&&context.GITHUB_RUN_ID===String(run.id)&&context.GITHUB_RUN_ATTEMPT==="1"&&context.GITHUB_REF==="refs/heads/hia/continuation-20261215"&&context.GITHUB_JOB==="receive","actual metadata workflow context");
  const beforeBinding=get("before-binding.json"),afterBinding=get("after-binding.json");
  check(eq(beforeBinding,afterBinding)&&beforeBinding.run.id===50541854499&&beforeBinding.run.conclusion==="failure","complete original failed native provenance retained before and after");
  const paths=new Set();let parts=0,rawBytes=0,encoded=0;
  const archiveFiles=new Map(manifest.complete_files.map(r=>[r.path,r]));
  check(archiveFiles.size===manifest.complete_files.length&&manifest.independent_every_payload_readback===true&&manifest.runtime_qualified===false,"complete original archive inventory and scope");
  for(const file of plan.complete_files){
   check(!paths.has(file.path)&&archiveFiles.has(file.path),"unique selected report in whole original manifest");paths.add(file.path);
   const original=archiveFiles.get(file.path);
   check(eq(file.complete_identity,original.identity)&&eq(file.complete_original_physical,original.physical),"complete report original identity and physical metadata "+file.path);
   let at=0;
   for(let i=0;i<file.complete_parts.length;i++){
    const p=file.complete_parts[i];check(p.part_index===i&&p.start===at&&p.end_exclusive===at+p.complete_identity.bytes&&p.complete_identity.bytes<=900000,"entire original report interval "+file.path+"/"+i);
    at=p.end_exclusive;parts++;encoded+=p.encoded_characters;
   }
   check(at===file.complete_identity.bytes&&at<=16777216,"whole original report EOF and original member bound "+file.path);rawBytes+=at;
  }
  check(rawBytes===plan.whole_selected_bytes&&rawBytes<=67108864&&parts===plan.complete_part_streams&&paths.size===receiverResult.proposed_report_files&&parts===receiverResult.proposed_report_parts&&rawBytes===receiverResult.proposed_report_raw_bytes&&encoded===receiverResult.proposed_report_encoded_characters_without_plan,"complete actual selected plan census");
  const result={schema:"heptatorch.main3908.hosted-complete-metadata-receipt.v1",status:"PASS_COMPLETE_SIXTEEN_ORIGINAL_METADATA_FILES_ONLY",
   complete_fixed_official_identities:input.original_identities,metadata_run:run.id,metadata_job:job.id,
   complete_original_inventory:invLoc,complete_original_terminal:terminals[0],complete_inventory_admission:admission.proof,
   complete_files:files,checks:checks.length,complete_checks:checks,
   plan_summary:{archive_roster_files:manifest.complete_files.length,selected_reports:paths.size,selected_report_parts:parts,selected_raw_bytes:rawBytes,selected_encoded_characters_without_plan:encoded,original_encoded_cap:4194304,original_raw_member_cap:16777216,original_total_selected_cap:67108864,complete_gzip_identity:manifest.archive},
   original_native_run_failure_preserved:true,actual_TAR_payload_reports_received:false,whole_ZIP_received_in_this_host:false,
   original_metadata_CI_whole_ZIP_check_received:true,native_or_Torch_reexecuted:false,archived_code_executed:false,native_qualification:false};
  io.captureFinal(result);return result;
 }
 return{receive};
}
return createMain3908MetadataReceiver;
