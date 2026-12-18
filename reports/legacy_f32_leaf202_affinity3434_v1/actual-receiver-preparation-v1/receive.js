function createAffinity3434ActualReceiver(approved,identity,parseJSON,utf8,transport,binaryPopulation,reviewSource,reviewAdmission,reviewNative){
 "use strict";
 const profile=approved.profile,format=profile.original_transport;
 const canonical=x=>Array.isArray(x)?"["+x.map(canonical).join(",")+"]":x&&typeof x==="object"?"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}":JSON.stringify(x);
 const eq=(a,b)=>canonical(a)===canonical(b),need=(v,m)=>{if(!v)throw Error("actual affinity3434 receipt: "+m);};
 const parse=raw=>{need(typeof raw==="string","complete raw JSON text");const r=parseJSON(raw);need(r.stats.complete_parse===true&&r.stats.duplicate_keys_rejected===true&&r.stats.all_unsafe_numeric_lexemes_preserved===true,"whole duplicate-free lossless JSON");return r.value;};
 const same=(a,b,m)=>need(eq(a,b),m),hash=(raw,pin,m)=>same(identity(raw),pin,m);
 const keys=(o,a,m)=>need(o&&typeof o==="object"&&!Array.isArray(o)&&eq(Object.keys(o).sort(),[...a].sort()),m);
 const int=(n,min,max,m)=>need(Number.isSafeInteger(n)&&n>=min&&n<=max,m);
 const fact=(x,max,m)=>{keys(x,["bytes","sha256"],m);int(x.bytes,0,max,m);need(/^[0-9a-f]{64}$/.test(x.sha256),m);};
 const CODEC_FIELDS=["original_member","role","complete_identity","compressed_identity","encoding","chunk_index","chunk_count","text_offset","chunk_text_sha256","complete_zlib_EOF_and_byte_roundtrip","encoded"];
 const isBinary=row=>row.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"||CODEC_FIELDS.some(k=>Object.prototype.hasOwnProperty.call(row.value,k));
 function official(input){
  const run=parse(input.runRaw),jobs=parse(input.jobsRaw),artifacts=parse(input.artifactsRaw);
  need(run.id===profile.run&&run.run_attempt===profile.attempt&&run.head_sha===profile.head&&run.workflow_id===profile.workflow_id&&run.path===profile.workflow_path&&run.event===profile.event&&run.head_branch===profile.branch&&run.repository.full_name===profile.repository,"complete official immutable run");
  need(run.status==="completed"&&typeof run.conclusion==="string","actual run is terminal");
  need(jobs.total_count===1&&Array.isArray(jobs.jobs)&&jobs.jobs.length===1,"complete official one-job population");
  const job=jobs.jobs[0];int(job.id,1,Number.MAX_SAFE_INTEGER,"actual official job id");
  need(job.run_id===profile.run&&job.head_sha===profile.head&&job.name===profile.job_name&&job.status==="completed"&&typeof job.conclusion==="string"&&job.conclusion===run.conclusion,"complete official terminal job and run agree");
  if(Object.hasOwn(job,"run_attempt"))need(job.run_attempt===profile.attempt,"job attempt");
  need(Array.isArray(job.steps)&&job.steps.every(s=>s.status==="completed"),"all recorded official steps are terminal");
  const seen=new Set();let previous=0,previousExpected=-1;
  for(const s of job.steps){int(s.number,1,Number.MAX_SAFE_INTEGER,"official step ordinal");need(s.number>previous&&!seen.has(s.name)&&profile.expected_success_step_names.includes(s.name),"unique allowed official step order");need(profile.expected_success_step_names.indexOf(s.name)>previousExpected,"original workflow step-name order");previousExpected=profile.expected_success_step_names.indexOf(s.name);seen.add(s.name);previous=s.number;need(typeof s.conclusion==="string","each actual step conclusion retained");}
  need(Array.isArray(artifacts.artifacts)&&artifacts.total_count===artifacts.artifacts.length&&artifacts.total_count<=1,"entire official original artifact population");
  for(const a of artifacts.artifacts){
   int(a.id,1,Number.MAX_SAFE_INTEGER,"artifact id");int(a.size_in_bytes,1,Number.MAX_SAFE_INTEGER,"whole artifact byte extent");
   need(a.name===profile.artifact_name&&a.expired===false&&/^sha256:[0-9a-f]{64}$/.test(a.digest)&&a.workflow_run.id===profile.run&&a.workflow_run.head_sha===profile.head,"official existing artifact bound to exact original run/head");
  }
  const capture=input.logCapture;
  need(capture&&capture.complete_download===true&&capture.job===job.id&&capture.run===profile.run&&capture.head===profile.head&&capture.endpoint==="https://api.github.com/repos/"+profile.repository+"/actions/jobs/"+job.id+"/logs","whole original official job-log retrieval custody");
  hash(input.logRaw,capture.identity,"complete captured original log identity");
  return{run,jobs,artifacts,job,complete_log_capture:capture,raw_metadata:{run:identity(input.runRaw),jobs:identity(input.jobsRaw),artifacts:identity(input.artifactsRaw)},log:identity(input.logRaw)};
 }
 function summary(D){
  const out={complete_reports:[],actual_phase_rows:[],unattempted_phases:[],native_sides:[],validation_issues:[],all_objects_or_image_bytes_received:false,actual_ELF_relocations_received:false};
  const J=p=>parse(D[p]),normal=["source","toolchain","linker32","linker16","cold","custody"];
  const check=(fn,label)=>{try{fn();}catch(e){out.validation_issues.push({subject:label,error:String(e.message||e)});}};
  for(const[path,raw]of Object.entries(D))out.complete_reports.push({path,identity:identity(raw)});
  if(Object.hasOwn(D,"run.json"))check(()=>{
   const r=J("run.json");need(eq(r.source,profile.source)&&r.context.GITHUB_SHA===profile.head&&r.context.GITHUB_RUN_ID===String(profile.run)&&r.context.GITHUB_RUN_ATTEMPT===String(profile.attempt)&&r.context.GITHUB_REPOSITORY===profile.repository,"actual registry immutable context");
   out.actual_registry_status=r.status;out.actual_phase_rows=r.phases;out.original_failed_phases=r.failed_phases;out.original_failure_conclusions_changed=r.earlier_failure_conclusions_changed;
   const phases=r.phases.map(p=>p.phase);need(new Set(phases).size===phases.length&&phases.every(p=>normal.includes(p)),"exact recorded phase names");
   out.unattempted_phases=normal.filter(p=>!phases.includes(p));
   for(const row of r.phases){
    const rp="processes/"+row.phase+"/runner.json";if(Object.hasOwn(D,rp))need(eq(row.process_receipt,J(rp)),"whole registry and standalone original receipt "+row.phase);
    if(row.process_receipt)for(const name of["stdout","stderr"]){const path="processes/"+row.phase+"/runner."+name;if(Object.hasOwn(D,path))hash(D[path],{bytes:row.process_receipt[name+"_bytes"],sha256:row.process_receipt[name+"_sha256"]},"every received original complete "+row.phase+"/"+name);}
    if(row.complete_producer_report&&Object.hasOwn(D,row.report_path))hash(D[row.report_path],row.complete_producer_report,"complete actual phase report "+row.phase);
   }
  },"complete run registry");
  for(const side of["a","b"]){
   const path="cold/"+side+"/native/build.json";if(!Object.hasOwn(D,path)){out.native_sides.push({side,complete_native_build_report_received:false,execution_or_success_inferred:false});continue;}
   const b=J(path),row={side,complete_report:identity(D[path]),original_status:b.status,original_error:b.error,original_error_type:b.error_type,complete_original_processes:b.processes||[],complete_original_units:b.units||[],planned_units_not_in_completed_unit_rows:[],metadata_validation_passed:false};
   out.native_sides.push(row);
   check(()=>{
    const C=approved.contract,P=approved.nativePlan,units=b.units||[],children=b.processes||[];
    need(b.source_sha256===C.candidate.sha256&&b.functions===3434&&b.complete_core_bodies_matched===3434&&b.units_planned===62&&b.profile===C.partition_name&&b.manifest_sha256===P.manifest_identity.sha256&&eq(b.limits,C.limits),"whole actual child source and original limits "+side);
    need(units.length<=62&&children.length<=63&&children.length>=units.length,"complete reported child population "+side);
    const cwd="/home/runner/work/_temp/hia-legacy3434-affinity-native/cold/"+side+"/native";
    for(let i=0;i<children.length;i++){
     const p=children[i],link=i===62,wanted=link?null:P.unit_roster[i],tool=link?C.linker:C.compiler;
     need(p.name===(link?"link":wanted.name)&&p.cwd===cwd&&eq(p.argv,[cwd+"/toolchain/"+(link?"stack-linker-session":"stack-module-compiler")])&&eq(p.environment,{PATH:""})&&p.timeout_seconds===120&&eq(p.tool_identity,tool),"each recorded original tool invocation "+side+"/"+i);
     if(!link)need(p.input_bytes===wanted.source.bytes&&p.input_sha256===wanted.source.sha256,"each exact compiler input "+side+"/"+i);
    }
    let objectBytes=0;
    for(let i=0;i<units.length;i++){
     const u=units[i],p=children[i],wanted=P.unit_roster[i];
     need(u.name===wanted.name&&u.source_sha256===wanted.source.sha256&&u.functions===wanted.functions&&u.blocks===wanted.blocks&&u.instructions===wanted.instructions,"whole planned completed unit metadata "+side+"/"+i);
     need(u.compiler_exit===0&&p.started===true&&p.exit_code===0&&p.stdout_EOF===true&&p.stderr_EOF===true&&u.compiler_stderr_bytes===0&&p.stderr_bytes===0&&p.stderr_sha256===identity("").sha256&&u.object_bytes===p.stdout_bytes&&u.object_sha256===p.stdout_sha256,"whole completed compiler receipt metadata "+side+"/"+i);
     need(u.object_bytes>0&&u.object_bytes<=C.limits.object_bytes&&wanted.source.bytes<=C.limits.source_bytes&&u.functions<=C.limits.functions&&u.blocks<=C.limits.blocks&&u.instructions<=C.limits.instructions,"all original reported object/source hard limits "+side+"/"+i);objectBytes+=u.object_bytes;
    }
    if(children.length===63){need(units.length===62&&children[62].input_bytes===objectBytes+36+62*8&&children[62].input_bytes<=C.limits.link_bytes,"exact whole link request size from all62 object extents "+side);}
    row.planned_units_not_in_completed_unit_rows=P.unit_roster.slice(units.length).map(r=>({name:r.name,source:r.source}));
    row.actual_completed_unit_rows=units.length;row.actual_recorded_native_children=children.length;row.actual_recorded_object_bytes=objectBytes;row.metadata_validation_passed=true;
   },path);
  }
  return out;
 }
 function receive(input){
  const receipt={schema:"heptatorch.current3434-affinity.actual-complete-native-receipt.v1",status:"INCOMPLETE_OR_REJECTED_ACTUAL_EVIDENCE",target:profile,issues:[],complete_exports:[],complete_source_review:null,complete_affinity_admission_review:null,complete_native_review:null,received_actual_metadata:null,transport_complete:false,native_receipts_qualified:false,compiler_or_native_executed_by_reader:false,HIA_executed_by_reader:false,Python_executed_by_reader:false,Torch_executed_by_reader:false,binary_artifact_ZIP_downloaded:false,application_qualified:false,full_pytorch_rewrite_complete:false,qualification:"HOLD"};
  const files=[],decoded={source:{},native:{}};
  const issue=(stage,e)=>receipt.issues.push({stage,error:String(e&&e.message||e)});
  let meta,rows;
  try{meta=official(input);receipt.received_actual_metadata=meta;}catch(e){issue("official-complete-input-custody",e);return{receipt,complete_files:files};}
  try{rows=transport.records(input.logRaw);}catch(e){issue("whole-original-log-JSON",e);return{receipt,complete_files:files};}
  receipt.complete_json_record_count=rows.length;receipt.complete_nonbinary_records=rows.filter(r=>!isBinary(r));
  const expected=[],terminals=[];
  for(const g of profile.groups){
   const subset=rows.filter(r=>r.value.status===g.terminal),report={group:g.name,terminal_status:g.terminal,terminal_record_received:subset.length===1,complete:false};receipt.complete_exports.push(report);
   try{
    need(subset.length===1,"one whole original "+g.terminal+" terminal");const t=subset[0],value=t.value;
    keys(value,["status","streams","complete_encoded_characters",...Object.keys(g.scope)],"exact original export terminal schema "+g.name);
    for(const[k,v]of Object.entries(g.scope))same(value[k],v,"original export scope "+g.name+"/"+k);
    need(Array.isArray(value.streams),"complete original terminal streams");
    let previous=-1,chars=0,chunks=0;const wanted=[];
    for(const stream of value.streams){
     keys(stream,["path","identity","compressed_identity","chunks","encoded_characters"],"complete original stream row schema");
     const ordinal=g.all_paths.indexOf(stream.path);need(ordinal>previous,"exact original writer file order with no duplicate/unknown member");previous=ordinal;
     fact(stream.identity,format.maximumPayloadBytes,"unchanged whole raw payload bound");fact(stream.compressed_identity,format.maximumEncodedCharacters,"whole compressed identity");
     int(stream.chunks,1,format.maximumEncodedCharacters/format.chunkCharacters,"original bounded chunks");int(stream.encoded_characters,4,format.maximumEncodedCharacters,"original bounded encoded stream");
     need(stream.compressed_identity.bytes>=6&&stream.encoded_characters===4*Math.ceil(stream.compressed_identity.bytes/3)&&stream.chunks===Math.ceil(stream.encoded_characters/format.chunkCharacters),"complete compressed extent/chunk count");
     wanted.push({member:g.prefix+stream.path,role:g.role,identity:stream.identity,stream,terminal_line:t.line});chars+=stream.encoded_characters;chunks+=stream.chunks;
    }
    int(chars,0,format.maximumEncodedCharacters,"unchanged complete original export4MiB bound");
    need(value.complete_encoded_characters===chars,"complete export encoded-byte census");
    expected.push(...wanted);terminals.push({name:g.name,line:t.line,wanted});
    const groupRows=rows.filter(r=>isBinary(r)&&typeof r.value.original_member==="string"&&r.value.original_member.startsWith(g.prefix));
    const population=binaryPopulation(groupRows,wanted,format.maximumEncodedCharacters);
    need(population.encoded===chars&&population.rows.length===chunks&&groupRows.every(r=>r.line<t.line),"full group chunks precede complete terminal and match total");
    for(const e of wanted){
     const value=transport.decodeChunks(rows,e.member,e.role,e.identity,format),content=utf8.decode(value.bytes);
     hash(content,e.identity,"entire exact UTF8 output report "+e.member);
     const group=g.name,path=e.stream.path;
     files.push({path:e.member,group,original_path:path,content,identity:e.identity,compressed_identity:e.stream.compressed_identity,complete_transport_proof:value.proof});
     decoded[group][path]=content;
    }
    report.complete=true;report.complete_original_terminal=t;report.streams=wanted.map(e=>({path:e.stream.path,identity:e.identity,compressed_identity:e.stream.compressed_identity,chunks:e.stream.chunks,encoded_characters:e.stream.encoded_characters}));report.complete_encoded_characters=chars;report.complete_chunk_count=chunks;
    report.whole_success_member_population=eq(value.streams.map(s=>s.path),g.success_paths);
   }catch(e){issue("complete-export-"+g.name,e);}
  }
  try{
   const population=binaryPopulation(rows,expected,profile.groups.length*format.maximumEncodedCharacters);
   need(terminals.length===profile.groups.length&&terminals[0].line<terminals[1].line,"both original exports present in producer order");
   for(let i=1;i<terminals.length;i++){const first=population.rows.find(r=>r.value.original_member===terminals[i].wanted[0]?.member);if(first)need(first.line>terminals[i-1].line,"later original export begins after earlier whole terminal");}
   need(receipt.complete_exports.every(r=>r.complete),"every complete export decoded");
   receipt.complete_binary_rows=population.rows.length;receipt.complete_encoded_characters=population.encoded;receipt.transport_complete=true;
  }catch(e){issue("all-original-binary-population",e);}
  try{
   const upload=rows.filter(r=>r.value.status===profile.artifact_status),archive=rows.filter(r=>r.value.status===profile.archive_status),artifacts=meta.artifacts.artifacts;
   need(upload.length===1&&archive.length===1&&artifacts.length===1,"one complete original archive result/upload and official artifact");
   const a=artifacts[0],v=upload[0].value;
   keys(v,["status","NATIVE_ARTIFACT_ID","NATIVE_ARTIFACT_DIGEST","NATIVE_ARTIFACT_URL"],"whole official artifact-id log schema");
   need(v.NATIVE_ARTIFACT_ID===String(a.id)&&"sha256:"+v.NATIVE_ARTIFACT_DIGEST===a.digest&&v.NATIVE_ARTIFACT_URL==="https://github.com/"+profile.repository+"/actions/runs/"+profile.run+"/artifacts/"+a.id,"complete official artifact log identity matches final metadata");
   fact(archive[0].value.archive,Number.MAX_SAFE_INTEGER,"whole producer archive identity");int(archive[0].value.complete_files,1,Number.MAX_SAFE_INTEGER,"whole archived file census");
   need(archive[0].value.application_executed===false&&archive[0].value.qualification==="HOLD"&&terminals.length===2&&archive[0].line>terminals[1].line&&upload[0].line>archive[0].line,"complete original archive/export/upload order");
   receipt.complete_archive_record=archive[0];receipt.complete_artifact_record=upload[0];receipt.artifact_metadata=a;
  }catch(e){issue("official-archive-metadata-binding",e);}
  try{receipt.available_original_reports=summary(decoded.native);}catch(e){issue("available-original-report-observation",e);}
  if(receipt.transport_complete&&receipt.complete_exports[0].whole_success_member_population){
   try{receipt.complete_source_review=reviewSource({decoded:decoded.source,config:approved.sourceConfig,plan:approved.baselinePlan,parseJSON},identity);}catch(e){issue("actual-original-source-review",e);}
  }
  const admissionMembers=["admission/result.json","admission/baseline-first-fit-result.json","admission/affinity62/manifest.json","admission/affinity62/partition.json","admission/affinity-independent/build.json",...["affinity-partition","affinity-independent"].flatMap(p=>["runner.json","runner.stdout","runner.stderr"].map(n=>"admission/processes/"+p+"/"+n))];
  if(receipt.complete_source_review&&receipt.transport_complete&&admissionMembers.every(p=>Object.hasOwn(decoded.native,p))){
   try{if(parse(decoded.native["admission/result.json"]).status==="PASS_CURRENT3434_AFFINITY_SOURCE_ADMISSION_ONLY")receipt.complete_affinity_admission_review=reviewAdmission({decoded:decoded.native,sourceDecoded:decoded.source,contract:approved.contract,contractRaw:approved.contractRaw,plan:approved.nativePlan,originalSourceReview:receipt.complete_source_review,parseJSON},identity);}catch(e){issue("actual-affinity-source-admission-review",e);}
  }
  if(receipt.complete_affinity_admission_review&&meta.job.conclusion==="success"){
   try{
    same(meta.job.steps.map(s=>s.name),profile.expected_success_step_names,"all original18 success step names");
    need(meta.job.steps.every(s=>s.conclusion==="success"),"all original18 step outcomes; actual positive unique increasing ordinals retained");
    receipt.complete_native_review=reviewNative({decoded:decoded.native,contract:approved.contract,contractRaw:approved.contractRaw,workflowRaw:approved.workflowRaw,plan:approved.nativePlan,sourceReview:receipt.complete_affinity_admission_review,parseJSON},identity);
   }catch(e){issue("actual-complete-native-review",e);}
  }
  if(receipt.transport_complete&&receipt.issues.length===0&&(receipt.available_original_reports?.validation_issues||[]).length===0){
   if(meta.job.conclusion==="success"&&receipt.complete_native_review){receipt.status="PASS_COMPLETE_ACTUAL3434_AFFINITY_NATIVE_BUILD_RECEIPTS";receipt.native_receipts_qualified=true;}
   else if(meta.job.conclusion!=="success")receipt.status="COMPLETE_ACTUAL_FAILED_OR_NONPASS_RUN_REPORTS_RECEIVED";
   else receipt.status="COMPLETE_TRANSPORT_NATIVE_QUALIFICATION_PENDING";
  }
  receipt.original_actual_run_conclusion=meta.run.conclusion;
  receipt.received_complete_files=files.map(({content,...row})=>row);
  receipt.received_complete_raw_bytes=files.reduce((n,f)=>n+f.identity.bytes,0);
  return{receipt,complete_files:files};
 }
 return Object.freeze({profile,receive});
}