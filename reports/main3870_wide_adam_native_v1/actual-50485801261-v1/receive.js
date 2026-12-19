async function receiveMain3870ActualInline(input, identity, savePart, onProgress) {
  "use strict";
  const fixed={
  "codecPackRaw": {
    "bytes": 11642,
    "sha256": "88197775b17eb7910bb0636e9810b1ba33ae2a25f0d9f5fa5d77494b5c19761f"
  },
  "chunkReceiverRaw": {
    "bytes": 54859,
    "sha256": "338aaaa42d552d2c99731463aec55b98e652c1c3d1f959a0dac9d6a4b427bb76"
  },
  "utf8Raw": {
    "bytes": 2921,
    "sha256": "8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb"
  },
  "strictJSONRaw": {
    "bytes": 2852,
    "sha256": "92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"
  },
  "streamSHARaw": {
    "bytes": 2750,
    "sha256": "8885be89988acbe99a1cc0fd6d19b9bcf53e1c4eaa8e867e7756414a2d1a7934"
  },
  "archiveSourceRaw": {
    "bytes": 13476,
    "sha256": "42fda6c8057b4c8af0871e97ad895b18881d706adec5b8c28101b03568c767fc"
  },
  "nativeContractRaw": {
    "bytes": 107674,
    "sha256": "213776f06510e7955ac78d087c19025e322bf985821a386d51041d3e0b74664f"
  },
  "applicationContractRaw": {
    "bytes": 49296,
    "sha256": "b232e4a7d44904330d6725a03b6da175697616db7362ba17bb1a81819dbf960a"
  },
  "workflowRaw": {
    "bytes": 66203,
    "sha256": "817b32d3637d0003c5696d0727d674460752d44bf12e9e67057102fb555f26a3"
  },
  "officialRunRaw": {
    "bytes": 13755,
    "sha256": "25349ac96438e84b50e62dbf5c3562bf47b96472b0ae9d9ba383d19fe905add4"
  },
  "officialJobsRaw": {
    "bytes": 5972,
    "sha256": "075c452631889c131e48c3b29656bb4d969273d22c95befad09517438b47860d"
  },
  "officialArtifactsRaw": {
    "bytes": 786,
    "sha256": "f72b6a565f2eccf4a03e57cb48ef5f6d3fded9e2304b45ded306537472679225"
  },
  "logRaw": {
    "bytes": 2833327,
    "sha256": "2a26eacbb3ee467adc059745172090755e6683c830c9b5ffe4cd173a5e8208e0"
  }
};

  const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
  const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b)),checks=[];
  const need=(ok,label)=>{checks.push({check:label,pass:!!ok});if(!ok)throw Error("actual3870 original inline receipt: "+label);};
  const freeze=x=>{if(x&&typeof x==="object"){for(const v of Object.values(x))freeze(v);Object.freeze(x);}return x;};
  const copy=x=>JSON.parse(JSON.stringify(x));
  for(const[name,pin]of Object.entries(fixed))need(typeof input[name]==="string"&&same(identity(input[name]),pin),"whole fixed original input "+name);
  need(typeof savePart==="function","explicit complete-byte preservation callback");
  const capsule=JSON.parse(input.codecPackRaw),codec=new Function(capsule.codec.source)();
  const parse=new Function(input.strictJSONRaw)(),utf8=new Function("return ("+input.utf8Raw+");")()();
  const hashes=new Function("return ("+input.streamSHARaw+");")()();
  const chunkReceiver=new Function("return ("+input.chunkReceiverRaw+");")()(identity,codec,parse,hashes);
  const document=raw=>{const out=parse(raw);need(out.stats.complete_parse&&out.stats.duplicate_keys_rejected,"whole strict duplicate-free JSON");return out.value;};
  const run=document(input.officialRunRaw),jobs=document(input.officialJobsRaw),artifacts=document(input.officialArtifactsRaw);
  const HEAD="c6da90ef5a264c324a63b80be136e3e5e0e9a58c",RUN=50485801261,JOB=155777459816;
  need(run.id===RUN&&run.head_sha===HEAD&&run.run_attempt===1&&run.workflow_id===460294093
    &&run.path===".github/workflows/hia-main3870-wide-adam-native.yml"&&run.event==="push"
    &&run.status==="completed"&&run.conclusion==="success","exact actual completed producing run identity");
  need(run.repository.full_name==="TrillionniumFoundation/HeptaTorch"&&run.head_repository.full_name===run.repository.full_name,"exact actual source repository");
  need(jobs.total_count===1&&jobs.jobs.length===1,"whole official one-job response");
  const job=jobs.jobs[0];
  need(job.id===JOB&&job.run_id===RUN&&job.head_sha===HEAD&&job.run_attempt===1&&job.name==="native"
    &&job.status==="completed"&&job.conclusion==="success","exact actual completed producing job identity");
  const names=[...input.workflowRaw.matchAll(/^        name: (".*")$/gm)].map(m=>JSON.parse(m[1]));
  need(names.length===18&&new Set(names).size===18,"complete actual eighteen-step source workflow");
  const setup=job.steps.filter(s=>s.name==="Set up job"),done=job.steps.filter(s=>s.name==="Complete job");
  need(setup.length===1&&done.length===1,"complete actual job setup and EOF");
  for(const s of[...setup,...done])need(s.status==="completed"&&s.conclusion==="success","actual setup/EOF completed "+s.name);
  for(let i=0;i<names.length;i++){
    const hits=job.steps.filter(s=>s.name===names[i]);
    need(hits.length===1&&hits[0].number===i+2&&hits[0].status==="completed","exact actual source step ordinal "+i);
    need(hits[0].conclusion===(i===16?"skipped":"success"),"actual first upload success and original retry skip "+i);
  }
  const posts=job.steps.filter(s=>s.name.startsWith("Post "));
  need(posts.length===4&&posts.every(s=>s.status==="completed"&&s.conclusion==="success")
    &&same(posts.map(s=>s.name),names.slice(0,4).reverse().map(n=>"Post "+n)),"complete original four checkout post-steps");
  need(job.steps.length===24,"no undeclared actual job step");
  need(artifacts.total_count===1&&artifacts.artifacts.length===1,"complete official artifact list");
  const artifact=artifacts.artifacts[0];
  need(artifact.id===17311350463&&artifact.name==="hia-main3870-wide-adam-50485801261-1"
    &&artifact.size_in_bytes===127450064&&artifact.digest==="sha256:d471b7e14845fd77a30c247f917c88c62f5d75c032c23d584ebc897e120114f0"
    &&artifact.expired===false&&artifact.workflow_run.id===RUN&&artifact.workflow_run.head_sha===HEAD,"exact actual artifact metadata, ZIP bytes not claimed received");
  const native=document(input.nativeContractRaw),app=document(input.applicationContractRaw);
  need(native.native_execution_enabled===true&&native.functions===3870&&native.units===63
    &&native.expected_application_compiler_linker_children===128
    &&app.execution_enabled===true&&same(app.source,native.candidate),"actual activated current3870 source contracts");
  need(same(native.candidate,{bytes:12638503,sha256:"a7f0b9c2bb670dd1cf950f880b58a8c6c8d1d1b0df16637b41a1f19a6289635d"})
    &&same(native.Owner_source,{bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}),"exact current core and independent21-import Owner lineage");
  need(same(native.local_inputs["archive.py"],fixed.archiveSourceRaw),"original archive producer locked by actual native contract");
  const records=[];
  for(const[lineIndex,line]of input.logRaw.split(/\r?\n/).entries()){
    const m=/^\uFEFF?(\d{4}-\d\d-\d\dT[\d:.]+Z) (\{.*\})$/.exec(line);if(!m)continue;
    const parsed=parse(m[2]);need(parsed.stats.complete_parse&&parsed.stats.duplicate_keys_rejected,"complete actual JSON log record "+(lineIndex+1));
    records.push({line:lineIndex+1,timestamp:m[1],raw:m[2],value:parsed.value});
  }
  const singleton=status=>{const out=records.filter(r=>r.value.status===status);need(out.length===1,"one complete actual "+status);return out[0];};
  const exportRecord=singleton("PASS_COMPLETE_MAIN3870_STREAMED_LINKER_REPORT_EXPORT");
  const finalized=singleton("COMPLETE_MAIN3870_WIDE_ADAM_EVIDENCE_UPLOAD_FINALIZED");
  need(finalized.value.artifact_id===artifact.id&&"sha256:"+finalized.value.digest===artifact.digest
    &&finalized.value.earlier_failure_conclusions_changed===false,"final actual artifact identity equals complete official metadata");
  const format={chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304};
  const planMember="main3870-streamed-linker-complete-export-plan.json",planRole="main3870-streamed-linker-complete-report-index";
  const decodedPlan=chunkReceiver.decodeChunks(records,planMember,planRole,exportRecord.value.plan,format);
  const planRaw=utf8.decode(decodedPlan.bytes),plan=document(planRaw);
  need(plan.schema==="heptatorch.main3870.streamed-linker.complete-report-export-plan.v1"&&plan.qualification==="TRANSPORT_ONLY"
    &&plan.raw_part_bytes===900000&&plan.original_raw_stream_cap===1048576
    &&plan.original_global_encoded_character_cap===4194304&&plan.original_chunk_characters===16384
    &&plan.all_whole_file_bytes_retained===true&&plan.no_native_execution_in_export===true
    &&plan.no_qualification_promoted===true,"all original complete export bounds and scope retained");
  const intended=["run.json","admission/result.json","admission/source-processes.json",
    "admission/wide-source/result.json","admission/wide-source/input-custody-before.json","admission/wide-source/input-custody-after.json",
    "admission/wide-source/prepared/report.json","admission/wide-source/prepared/source/source-admission.json",
    "admission/wide-source/prepared/source/composition.json","admission/wide-source/prepared/partition/partition.json",
    "admission/wide-source/prepared/partition/manifest.json","admission/wide-source/prepared/independent-check-only/build.json",
    "admission/wide-source/prepared/source/source.failure.json","admission/wide-source/prepared/failure.json",
    "linker-source/result.json","linker-bind/result.json","cold/result.json","custody/result.json",
    "streamed-linker/source/result.json","streamed-linker/toolchain/build.json"];
  for(const side of["a","b"]){
    for(const leaf of["build.json","source-admission.json","driver-result.json","stream-build-derivation.json"])intended.push("streamed-linker/cold-"+side+"/"+leaf);
    for(const leaf of["build.json","complete-native-argument-derivation.json"])intended.push("cold/"+side+"/native/"+leaf);
    for(const leaf of["manifest.json","partition.json"])intended.push("cold/"+side+"/source/"+leaf);
  }
  const files=plan.complete_files,paths=files.map(f=>f.path),wantedMembers=[planMember];
  need(files.length===79&&new Set(paths).size===files.length&&same(paths,[...paths].sort()),"all79 complete actual reports in original sorted order");
  need(same(plan.missing_intended_reports,intended.filter(p=>!paths.includes(p))),"exact missing intended list retained without fabricating failure");
  need(same(plan.missing_intended_reports,["admission/wide-source/prepared/source/source.failure.json","admission/wide-source/prepared/failure.json"]),"actual success-path failure documents absent");
  let declaredRaw=0,partCount=0,encoded=4*Math.ceil(decodedPlan.proof.compressed_identity.bytes/3);
  for(const f of files){
    need(typeof f.path==="string"&&!f.path.startsWith("/")&&!f.path.split("/").some(p=>p===""||p==="."||p===".."),"contained original report path");
    need(intended.includes(f.path)||f.path.endsWith("-failure.json")||f.path.endsWith("/failure.txt")||f.path.endsWith("/controller-failure.txt")
      ||/^(?:processes|admission\/processes|cold\/processes|streamed-linker\/processes)\/.+\/runner\.(?:json|stdout|stderr)$/.test(f.path),"original exporter selected-file rule "+f.path);
    need(Number.isSafeInteger(f.complete_identity.bytes)&&f.complete_identity.bytes>=0&&f.complete_identity.bytes<=16777216
      &&/^[a-f0-9]{64}$/.test(f.complete_identity.sha256),"unchanged16MiB whole report bound");
    const physical=f.complete_original_physical;
    need(same(Object.keys(physical).sort(),["st_ctime_ns","st_dev","st_ino","st_mode","st_mtime_ns","st_nlink","st_size"].sort())
      &&physical.st_size===f.complete_identity.bytes&&(physical.st_mode&61440)===32768&&physical.st_nlink===1,"complete original physical row "+f.path);
    declaredRaw+=f.complete_identity.bytes;need(declaredRaw<=67108864,"unchanged64MiB complete selected bytes");
    let at=0;need(Array.isArray(f.complete_parts)&&f.complete_parts.length>0,"nonempty complete part list");
    for(let i=0;i<f.complete_parts.length;i++){
      const p=f.complete_parts[i];
      need(p.part_index===i&&p.start===at&&p.end_exclusive-p.start===p.complete_identity.bytes
        &&p.complete_identity.bytes>=0&&p.complete_identity.bytes<=900000
        &&(p.complete_identity.bytes>0||f.complete_parts.length===1&&f.complete_identity.bytes===0),"contiguous original report UTF8 byte range");
      need(p.member==="reports/"+f.path+".part-"+String(i).padStart(4,"0")+".utf8"
        &&p.role==="main3870-streamed-linker-complete-report-part","exact original report part member and role");
      need(p.encoded_characters===4*Math.ceil(p.compressed_identity.bytes/3),"complete declared compressed extent");
      wantedMembers.push(p.member);partCount++;encoded+=p.encoded_characters;at=p.end_exclusive;
    }
    need(at===f.complete_identity.bytes,"complete original report EOF");
  }
  need(new Set(wantedMembers).size===wantedMembers.length,"one unique stream per complete original report part");
  const binaries=records.filter(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"||Object.hasOwn(r.value,"encoded")||Object.hasOwn(r.value,"original_member"));
  need(binaries.every(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"&&wantedMembers.includes(r.value.original_member))
    &&new Set(binaries.map(r=>r.value.original_member)).size===wantedMembers.length,"no malformed or undeclared binary record discarded");
  need(partCount===plan.complete_part_streams&&partCount===89&&wantedMembers.length===exportRecord.value.streams
    &&exportRecord.value.streams===90&&binaries.length===223,"complete actual223 chunks/90 streams census");
  need(declaredRaw===plan.whole_selected_bytes&&declaredRaw===exportRecord.value.whole_selected_bytes&&declaredRaw===13101164
    &&encoded===exportRecord.value.encoded_characters&&encoded===2468348&&encoded<=4194304
    &&exportRecord.value.complete_files===79&&exportRecord.value.qualification==="TRANSPORT_ONLY"
    &&exportRecord.value.earlier_failures_unchanged===true,"actual complete original whole totals and unchanged4MiB inline bound");
  const persisted=[];
  async function preserve(member,raw,pin){
    const expected=Object.freeze({bytes:pin.bytes,sha256:pin.sha256}),before=identity(raw);
    need(same(before,expected),"entire original part before external persistence");
    const receipt=await savePart(member,raw,expected);
    need(receipt&&/^[a-f0-9]{40}$/.test(receipt.blob_sha||"")&&receipt.whole_readback===true
      &&receipt.bytes===expected.bytes&&receipt.sha256===expected.sha256&&same(identity(raw),expected),"entire persisted part readback and immutable post-callback bytes");
    const result=freeze({member,blob_sha:receipt.blob_sha,bytes:expected.bytes,sha256:expected.sha256,whole_readback:true});
    persisted.push(result);return result;
  }
  const planReceipt=await preserve(planMember,planRaw,exportRecord.value.plan);
  const wholeFiles=[];
  for(let ordinal=0;ordinal<files.length;ordinal++){
    const f=files[ordinal],hash=hashes.create(),parts=[];
    for(const p of f.complete_parts){
      const decoded=chunkReceiver.decodeChunks(records,p.member,p.role,p.complete_identity,format);
      need(same(decoded.proof.compressed_identity,p.compressed_identity),"entire compressed part also matches complete export plan");
      hash.update(decoded.bytes);
      const raw=utf8.decode(decoded.bytes);
      need(same(identity(raw),p.complete_identity),"lossless strict UTF8 byte reconstruction");
      const stored=await preserve(p.member,raw,p.complete_identity);
      parts.push({...stored,ordinal:p.part_index,offset:p.start,complete_transport_proof:decoded.proof});
    }
    need(same(hash.finish(),f.complete_identity),"incremental entire original report SHA and EOF "+f.path);
    const file=freeze({path:f.path,bytes:f.complete_identity.bytes,sha256:f.complete_identity.sha256,
      complete_original_physical:copy(f.complete_original_physical),parts,all_original_bytes_received:true});
    wholeFiles.push(file);
    if(typeof onProgress==="function")await onProgress(freeze({phase:"complete_original_file",completed:wholeFiles.length,total:79,file:copy(file),complete_saved_parts:copy(persisted)}));
  }
  const applicationSummaries=records.filter(r=>["PASS_COMPLETE_PUBLIC48_NATIVE_OBSERVATIONS","PASS_COMPLETE_PUBLIC8_NATIVE_OBSERVATIONS",
    "PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY","PASS_EXACT_FROZEN_PUBLIC12_FIELDS",
    "PASS_CURRENT3870_COMPLETE_SOURCE_TOOL_AND_DOUBLE_COLD_BINDING_ONLY","PASS_CURRENT3870_ORIGINAL48_AND8_ON_BOTH_COLD_IMAGES"].includes(r.value.status));
  const actualCaseLines=records.filter(r=>r.value.status==="PASS_PUBLIC_NATIVE_OBSERVATION");
  need(actualCaseLines.length===112,"complete actual112 application stdout observations retained separately");
  return{
    schema:"heptatorch.main3870.actual50485801261.complete-original-inline-receipt.v1",
    status:"PASS_COMPLETE_79_ORIGINAL_EXPORTED_REPORT_FILES_TRANSPORT_ONLY",
    fixed_producing_identity:{repository:run.repository.full_name,run:RUN,job:JOB,head:HEAD,attempt:1,workflow_id:460294093},
    complete_input_identities:fixed,complete_official_run:run,complete_official_jobs:jobs,complete_official_artifact_list:artifacts,
    complete_log_identity:fixed.logRaw,complete_export_record:copy(exportRecord),complete_plan_identity:exportRecord.value.plan,
    complete_plan_blob:planReceipt,complete_export_plan:plan,complete_plan_decode:decodedPlan.proof,
    complete_original_files:wholeFiles,complete_part_storage_receipts:persisted,
    complete_actual_application_stdout_records:applicationSummaries,complete112_actual_case_stdout_records:actualCaseLines,
    complete_missing_intended_reports:plan.missing_intended_reports,
    complete_checks:checks,check_count:checks.length,received_original_file_count:79,
    received_original_file_bytes:13101164,received_stream_count:90,received_chunk_count:223,
    ZIP_received:false,complete_archive_member_count_from_stdout:4385,full_archive_received:false,
    application_full_reports_received:false,application_stdout_is_full_qualification:false,
    native_semantic_admission_pending:true,original_ELF_bytes_received:false,original_stack_bytes_received:false,
    new_native_execution:false,new_Torch_execution:false,qualification:"TRANSPORT_ONLY",
    scope:"All original bounded native/source inline report bytes received. Application stdout and artifact identity are retained as observations; complete application/archive evidence and semantic admission remain separate."
  };
}
