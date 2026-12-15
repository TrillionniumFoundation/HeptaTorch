return function verify2073(h, sdkCapsuleText, originalLog, frozen) {
  const need=(ok,rule)=>{if(!ok)throw Error(rule)};
  const canonical=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(canonical).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";
  const eq=(a,b,r)=>need(canonical(a)===canonical(b),r);
  const pin=text=>{const raw=h.utf8(text);return {bytes:raw.length,sha256:h.sha256(raw),git_blob_sha1:h.gitBlob(raw)}};
  const smallPin=text=>{const p=pin(text);return {bytes:p.bytes,sha256:p.sha256}};
  const hash=x=>typeof x==="string"&&/^[0-9a-f]{64}$/.test(x);
  function endpoint(row,want,rule){need(typeof row.text==="string",rule+" whole text");const p=pin(row.text);for(const[k,v]of Object.entries(want))need(p[k]===v,rule+" "+k);return p;}
  const repo="TrillionniumFoundation/HeptaTorch",head="0c6f082dd24806ed340b8b5716f997bc52aa2f04",runID=49444718663,jobID=152202778669;
  const workflowPath=".github/workflows/typed-chain2073-source-cold.yml";
  const workflowPin=endpoint(frozen.workflow,{bytes:15612,sha256:"d1e7c7faa694b3641751289879bf3d050e5026a36af83631f74c79daeb048dd4",git_blob_sha1:"f47aaa869924f3c1b1b527c4ed40ddb362a9b971"},"published exact workflow");
  endpoint(frozen.expected_partition,{bytes:30538,sha256:"8336cbd9cad5b464aa035d12e2cf9555db1b58983737bfe43b92f9c527840307",git_blob_sha1:"5fa5c3782b55c8f84776bf18407937f8beefb25d"},"complete frozen38-unit prediction");
  endpoint(frozen.source_contract,{bytes:12410,sha256:"9d288f1056da42daf4d6079be87106b41d336f7bd1a67bfd94ac1925ea414667"},"whole2073 product contract");
  endpoint(frozen.original_reader,{bytes:9857,sha256:"4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58",git_blob_sha1:"30f02306a24beff1b8a9219f9baa1801bb0d6924"},"whole original36-unit reader");
  endpoint(frozen.reader_adapter,{bytes:3991,sha256:"dc3d2fdaf73ab44ee233301bd7855963f7c95b29b2fef80702b2dbbd938c5514",git_blob_sha1:"f99e39a4b9464dd43616a275bfb99e5f7a0f57eb"},"whole38-unit reader adapter");
  const expected=JSON.parse(frozen.expected_partition.text),contract=JSON.parse(frozen.source_contract.text);
  const SRC={bytes:6508671,sha256:"1f25e2e588c9d136295ef92b8051f201d18e145d171c9d0596e6c45286fdd00c",git_blob_sha1:"09b4e734accbd53d363ff9a9a31dcb9a4dc51ad9"};
  const PAR={bytes:6413558,sha256:"7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a",git_blob_sha1:"932e2c1da47df1707e1fc9b56612204fa9a395a7"};
  eq(expected.source,SRC,"frozen source");eq(contract.candidate,SRC,"candidate contract");eq(contract.parent,PAR,"parent contract");
  const capsule=JSON.parse(sdkCapsuleText);
  need(capsule.schema==="heptatorch.typed-chain2073-original-actions-sdk.v1"&&capsule.run_id===runID&&capsule.job_id===jobID&&capsule.head===head,"original API capsule identity");
  need(Array.isArray(capsule.original)&&capsule.original.length===4,"all four original API replies");
  const raw={};
  for(const item of capsule.original){need(item.status==="fulfilled","all original API calls completed");const x=item.value;need(!raw[x.role]&&!x.sdk.isError,"one successful original role");raw[x.role]=x;}
  eq(Object.keys(raw).sort(),["artifacts","jobs","log","run"],"four exact API roles");
  need(raw.run.tool==="mcp__codex_apps__github_fetch"&&raw.run.request.url.startsWith("https://api.github.com/repos/"+repo+"/actions/runs/"+runID+"?readback="),"same original run GET");
  for(const role of ["jobs","artifacts"])need(raw[role].request.repo_full_name===repo&&raw[role].request.run_id===runID,"exact selected run API");
  need(raw.jobs.tool==="mcp__codex_apps__github_fetch_workflow_run_jobs"&&raw.artifacts.tool==="mcp__codex_apps__github_fetch_workflow_run_artifacts","dedicated original APIs");
  need(raw.log.tool==="mcp__codex_apps__github_fetch_workflow_job_logs"&&raw.log.request.job_id===jobID&&raw.log.request.repo_full_name===repo,"exact original job log API");
  need(raw.log.sdk.structuredContent.content===originalLog,"complete exact original log string");
  const run=JSON.parse(raw.run.sdk.structuredContent.content);
  need(run.id===runID&&run.run_attempt===1&&run.head_sha===head&&run.path===workflowPath&&run.event==="push"&&run.head_branch==="codex/hia-native-20261210-closure"&&run.status==="completed"&&run.conclusion==="success"&&run.repository.full_name===repo,"exact one successful push identity");
  const jobs=raw.jobs.sdk.structuredContent.jobs;
  need(jobs.length===1,"only declared one job");
  const job=jobs[0];
  need(job.id===jobID&&job.run_id===runID&&job.name==="source-and-two-cold-builds"&&job.status==="completed"&&job.conclusion==="success","actual sole terminal job");
  const workflowStepNames=[...frozen.workflow.text.matchAll(/^      - name: (.+)$/gm)].map(m=>m[1]);
  need(workflowStepNames.length===11,"all11 declared workflow steps");
  const declared=job.steps.filter(s=>s.number>=2&&s.number<=12);
  eq(declared.map(s=>s.name),workflowStepNames,"all exact executed step names/order");
  for(const s of job.steps)need(s.status==="completed"&&s.conclusion===(s.number===11?"skipped":"success"),"successful complete stage or exact unused upload retry");
  eq(job.steps.map(s=>s.number),[1,2,3,4,5,6,7,8,9,10,11,12,24,25],"all original complete lifecycle steps");
  const logs=originalLog.split("\n"),jsonRows=[];
  for(let i=0;i<logs.length;i++){
    const m=/^([0-9]{4}-[0-9T:.\-]+Z) (.*)$/.exec(logs[i]);if(!m||!m[2].startsWith("{"))continue;
    need(m[2].endsWith("}"),"whole original JSON log record");
    const value=h.losslessJson(m[2]);jsonRows.push({line:i+1,timestamp:m[1],text:m[2],value});
  }
  const statuses=["PASS_RUNTIME_DISCOVERY_ISOLATION_AND_EXIT_PROPAGATION","PASS_COMPLETE_SOURCE_PINS_AND_PYTHON_AST","SOURCE_CHECKED_NATIVE_NOT_RUN","PASS_FORMAL_SOURCE_ONLY","SOURCE_CHECKED_NATIVE_NOT_RUN","PASS_NATIVE_BUILD_ONLY","PASS_PINNED_TOOLCHAIN_COLD_DISCOVERY_ONLY","SOURCE_CHECKED_NATIVE_NOT_RUN","PASS_NATIVE_BUILD_ONLY","PASS_PINNED_TOOLCHAIN_COLD_DISCOVERY_ONLY","PASS_FORMAL_SOURCE_AND_TWO_COMPLETE_COLD_BUILDS_ONLY","EVIDENCE_ARCHIVED"];
  eq(jsonRows.map(x=>x.value.status),statuses,"every complete original result row in exact stage order");
  need(jsonRows[0].value.cases===3,"actual process-isolation controls");
  const pre=jsonRows[1].value;
  const tableMatch=/\n          expected = (\{[^\n]+\})\n/.exec(frozen.workflow.text);
  need(tableMatch,"whole published preflight input table");
  const table=JSON.parse(tableMatch[1]),tablePins={};
  for(const[p,row]of Object.entries(table)){need(Array.isArray(row)&&row.length===2,"exact preflight pin tuple");tablePins[p]={bytes:row[0],sha256:row[1]};}
  eq(Object.keys(tablePins).sort(),Object.keys(frozen.expected_input_pins).sort(),"full declared input population");
  for(const[p,row]of Object.entries(tablePins))eq(row,{bytes:frozen.expected_input_pins[p].bytes,sha256:frozen.expected_input_pins[p].sha256},"frozen input table linkage");
  eq(pre.files,tablePins,"all28 actual whole input pin results");
  need(Object.keys(pre.files).length===28&&pre.Python_modules===13&&Object.keys(pre.files).filter(p=>p.endsWith(".py")).length===13&&pre.candidate_executed===false,"all13 actual Python parse checks, no product run");
  for(const i of [2,4,7])eq(jsonRows[i].value,{status:"SOURCE_CHECKED_NATIVE_NOT_RUN",source_sha256:SRC.sha256,functions:2073,units_planned:38,original_unit_pins_reproduced:false},"three actual formal-source substeps");
  eq(jsonRows[3].value,{blocks:22659,compiler_executed:false,core_units:36,formal_original_python_parser_executed:true,formal_original_python_partition_executed:true,functions:2073,instructions:88990,predicted_units_fully_matched:true,runtime_qualified:false,source:SRC,status:"PASS_FORMAL_SOURCE_ONLY",units:38},"actual full formal SOURCE result");
  const native={bytes:jsonRows[6].value.native_bytes,sha256:jsonRows[6].value.native_sha256};
  need(Number.isSafeInteger(native.bytes)&&native.bytes>0&&native.bytes<=8*1024*1024&&hash(native.sha256),"new actual ELF within unchanged image bound");
  for(const i of [5,8])eq(jsonRows[i].value,{status:"PASS_NATIVE_BUILD_ONLY",source_sha256:SRC.sha256,functions:2073,units_planned:38,native_sha256:native.sha256,runtime_qualified:false},"both actual compiler/link result records");
  for(const i of [6,9])eq(jsonRows[i].value,{native_bytes:native.bytes,native_sha256:native.sha256,result_executable_executed:false,source_bytes:SRC.bytes,source_sha256:SRC.sha256,status:"PASS_PINNED_TOOLCHAIN_COLD_DISCOVERY_ONLY",tool_processes:39,toolchain_bootstrapped:false,units:38},"both fresh38-object+link stages");
  const pair=jsonRows[10].value, original=pair.original_complete_pair_result;
  need(pair.schema==="heptatorch.typed-chain2073.formal-source-and-cold-pair.v1"&&pair.functions===2073&&pair.blocks===22659&&pair.instructions===88990&&pair.units_per_build===38&&pair.compile_link_processes===78&&pair.equal_complete_artifacts===120&&pair.unchanged_functions===2040,"full actual pair counts");
  eq(pair.source,SRC,"pair exactsource");eq(pair.parent,PAR,"pair complete parent");eq(pair.native,native,"same newly observed image");
  const changed=["command","tensor_row_release","u1542_rankn_adview_descriptor_valid","u1542_rankn_adview_public_state_valid"];
  eq(pair.changed_functions,changed,"all4 declared fullbody changes");
  eq(pair.added_functions,Object.keys(contract.functions_full_identity).filter(n=>!changed.includes(n)),"all29 exact added functions");
  need(pair.added_functions.length===29&&contract.changes===4&&contract.added_functions===29&&contract.unchanged_functions===2040,"no source domain truncation");
  for(const k of ["candidate_executed","Torch_executed","runtime_qualified","toolchain_bootstrapped"])need(pair[k]===false,"explicit limited qualification "+k);
  need(pair.actual_elf_discovered_from_complete_bytes===true&&pair.complete_external_build_input_custody_rechecked===true,"actual whole bytes discovery and full external custody at wrapper");
  need(original.schema==="heptatorch.native-extensions.cold-pair.v3"&&original.status==="PASS_COMPLETE_NATIVE_ARTIFACT_BYTE_IDENTITY"&&original.functions===2073&&original.units===38&&original.compared_files===120&&original.source_sha256===SRC.sha256&&original.native_sha256===native.sha256,"complete unchanged original comparison result");
  for(const k of ["actual_artifacts_compared_byte_for_byte","receipts_independently_bound","shared_artifact_inodes_rejected"])need(original[k]===true,"original full physical predicate "+k);
  for(const k of ["complete_external_build_input_custody_rechecked","json_receipts_compared_for_reproducibility","native_executed","runtime_qualified","full_pytorch_rewrite_complete"])need(original[k]===false,"preserve explicit original reader boundary "+k);
  const artifacts=original.compared_artifacts;
  const expectedNames=["runtime.hepta","link.request.bin","heptatorch","link.stderr","toolchain/stack-module-compiler","toolchain/stack-linker-session"];
  need(expected.units.length===38,"full expected38 generated sources");
  for(const row of expected.units)for(const suffix of [".hepta",".o",".stderr"])expectedNames.push(row.name+suffix);
  eq(Object.keys(artifacts).sort(),expectedNames.sort(),"all120 exact artifact names");
  const empty={bytes:0,sha256:"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"};
  for(const[p,row]of Object.entries(artifacts)){eq(Object.keys(row).sort(),["bytes","sha256"],"original artifact pin schema");need(Number.isSafeInteger(row.bytes)&&row.bytes>=0&&hash(row.sha256),"valid complete artifact pin "+p);}
  let objectBytes=0;
  for(const row of expected.units){
    eq(artifacts[row.name+".hepta"],{bytes:row.bytes,sha256:row.sha256},"every actual generated source matches frozen formal partition");
    const obj=artifacts[row.name+".o"];need(obj.bytes>0&&obj.bytes<=1048576,"whole nonempty bounded object "+row.name);objectBytes+=obj.bytes;
    eq(artifacts[row.name+".stderr"],empty,"all38 empty actual compiler stderr");
  }
  eq(artifacts["runtime.hepta"],{bytes:SRC.bytes,sha256:SRC.sha256},"entire actual aggregate");
  eq(artifacts.heptatorch,native,"actual full executable");
  eq(artifacts["link.stderr"],empty,"whole actual linker stderr");
  eq(artifacts["toolchain/stack-module-compiler"],{bytes:729088,sha256:"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"},"exact original compiler");
  eq(artifacts["toolchain/stack-linker-session"],{bytes:450560,sha256:"8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"},"exact original linker");
  need(artifacts["link.request.bin"].bytes===36+38*8+objectBytes&&artifacts["link.request.bin"].bytes<=32*1024*1024,"entire38-object packet length under original32MiB bound");
  const edits=[
    {before:'report["units_planned"] == 36',after:'report["units_planned"] == 38',count:1},
    {before:'"complete fresh declared-profile, 36-unit native build receipt"',after:'"complete fresh declared-profile, 38-unit native build receipt"',count:1},
    {before:"range(34)",after:"range(36)",count:1},
    {before:'len(report["processes"]) == 37',after:'len(report["processes"]) == 39',count:1},
    {before:'struct.pack("<3Q", 36, 4, 0)',after:'struct.pack("<3Q", 38, 4, 0)',count:1},
    {before:"units=36",after:"units=38",count:2}
  ];
  let derived=frozen.original_reader.text;
  for(const e of edits){need(derived.split(e.before).length-1===e.count,"original full reader forward occurrence");derived=derived.split(e.before).join(e.after);}
  let back=derived;
  for(const e of [...edits].reverse()){need(back.split(e.after).length-1===e.count,"original full reader inverse occurrence");back=back.split(e.after).join(e.before);}
  need(back===frozen.original_reader.text,"complete original reader inverse");
  eq(pair.original_reader_inverse,{schema:"heptatorch.typed-chain2073.native-artifact-reader-inverse.v1",original:smallPin(frozen.original_reader.text),derived:smallPin(derived),complete_original_reader_inverse:true,original_file_unchanged:true,original_total_units:36,current_total_units:38,current_core_units:36,current_compile_and_link_processes:39,current_artifacts:120,edits,all_original_stream_object_tool_inode_and_byte_comparison_predicates_preserved:true,native_executed:false,runtime_qualified:false},"entire actual inverse report reconstructed");
  const base="/home/runner/work/_temp/typed-chain2073-source-cold-ci";
  function reportIdentity(row,path){
    eq(Object.keys(row).sort(),["bytes","git_blob_sha1","mode","path","physical","sha256"],"complete original report identity fields");
    need(row.path===path&&row.bytes>0&&Number.isSafeInteger(row.bytes)&&hash(row.sha256)&&/^[0-9a-f]{40}$/.test(row.git_blob_sha1)&&row.mode===384,"whole original report metadata");
    const a=row.physical;need(Array.isArray(a)&&a.length===7,"full original physical tuple");
    need(a[0]>0&&a[1]>0&&a[2]===row.bytes&&a[3]===33152&&a[6]===1,"ordinary0600 single-link report");
    const ns=x=>{if(Number.isSafeInteger(x))return String(x);need(x&&Object.keys(x).length===1&&/^[0-9]+$/.test(x.__hepta_exact_integer_v1__),"exact raw nanoseconds");return x.__hepta_exact_integer_v1__;};
    const mt=ns(a[4]),ct=ns(a[5]);need(BigInt(mt)>0n&&BigInt(ct)>0n,"positive exact timestamp");
    return {path,bytes:row.bytes,sha256:row.sha256,git_blob_sha1:row.git_blob_sha1,mode:row.mode,device:a[0],inode:a[1],mtime_ns_decimal:mt,ctime_ns_decimal:ct,nlink:1};
  }
  const reports=[reportIdentity(pair.formal_source_report,base+"/source/report.json")];
  need(pair.original_reports.length===2,"both entire cold report identities");
  for(let i=0;i<2;i++)reports.push(reportIdentity(pair.original_reports[i],base+"/"+["first","second"][i]+"/report.json"));
  need(new Set(reports.map(r=>r.device+":"+r.inode)).size===3,"three distinct report physical identities");
  for(const name of ["first","second"]){
    const row=original[name];need(row.directory===base+"/"+name+"/native","separate original native output directory");
    for(const k of ["build_report","manifest"]){eq(Object.keys(row[k]).sort(),["bytes","sha256"],"complete original nested report pin");need(row[k].bytes>0&&Number.isSafeInteger(row[k].bytes)&&hash(row[k].sha256),"whole nested report identity");}
  }
  eq(original.first.manifest,original.second.manifest,"full same generated manifest");
  const archived=jsonRows[11].value;
  need(archived.status==="EVIDENCE_ARCHIVED"&&archived.qualification==="transport-only"&&archived.members===578&&hash(archived.archive_sha256),"complete final original archive receipt");eq(archived.missing_inputs,[],"no missing selected evidence");
  const uploaded=raw.artifacts.sdk.structuredContent.artifacts;
  need(uploaded.length===1,"one original finalized artifact");
  const artifact=uploaded[0];
  need(artifact.id===16834674974&&artifact.name==="typed-chain2073-source-cold-49444718663-1"&&artifact.size_in_bytes===37019683&&artifact.digest==="sha256:1098e8d8e07b80c5dd4d09ccbd055f2913dc1f8f5578cfb2876ea2acc6a70184"&&artifact.expired===false,"exact original immutable artifact metadata");
  need(artifact.workflow_run.id===runID&&artifact.workflow_run.head_sha===head&&artifact.workflow_run.head_branch===run.head_branch,"artifact exact execution binding");
  need(originalLog.includes("SHA256 digest of uploaded artifact zip is "+artifact.digest.slice(7))&&originalLog.includes("Final size is "+artifact.size_in_bytes+" bytes. Artifact ID is "+artifact.id),"complete final log agrees with independent artifact API");
  const commandGroups=logs.map(s=>s.replace(/^[0-9]{4}-[0-9T:.\-]+Z /,"")).filter(s=>s.startsWith("##[group]Run python3.12 -I -S -B ")&&/typed_chain2073_cold_v1\/(?:source|build|pair)\.py/.test(s));
  eq(commandGroups,[
    '##[group]Run python3.12 -I -S -B "$GITHUB_WORKSPACE/tools/ci/typed_chain2073_cold_v1/source.py" \\',
    '##[group]Run python3.12 -I -S -B "$GITHUB_WORKSPACE/tools/ci/typed_chain2073_cold_v1/build.py" \\',
    '##[group]Run python3.12 -I -S -B "$GITHUB_WORKSPACE/tools/ci/typed_chain2073_cold_v1/build.py" \\',
    '##[group]Run python3.12 -I -S -B "$GITHUB_WORKSPACE/tools/ci/typed_chain2073_cold_v1/pair.py" \\'
  ],"one source, two independent cold, one fullpair actual commands");
  return {
    schema:"heptatorch.typed-chain2073-original-actions-receiver.v1",
    status:"PASS_EXACT_ORIGINAL_RUN_LOG_AND_FULL_PAIR_REPORT",
    identity:{repository:repo,head,workflow:workflowPath,run_id:runID,job_id:jobID,attempt:1,event:"push",conclusion:"success"},
    original_API_capsule:pin(sdkCapsuleText),original_log:pin(originalLog),workflow:workflowPin,
    all_declared_step_outcomes:job.steps,original_JSON_records:jsonRows.map(r=>({line:r.line,timestamp:r.timestamp,status:r.value.status,body:pin(r.text+"\n")})),
    source:SRC,parent:PAR,native,functions:2073,blocks:22659,instructions:88990,unchanged_functions:2040,changed_functions:pair.changed_functions,added_functions:pair.added_functions,
    actual_Python_AST_modules:13,whole_source_input_pins:pre.files,actual_formal_original_parser_partition:true,all38_actual_generated_source_pins_match_frozen_prediction:true,
    objects_per_build:38,compile_link_processes_per_build:39,compile_link_processes_total:78,
    complete_compared_artifacts:artifacts,complete_compared_artifact_count:120,object_bytes_per_build:objectBytes,link_packet_bytes:artifacts["link.request.bin"].bytes,
    original_reader_inverse:pair.original_reader_inverse,actual_original_report_identities_lossless:reports,
    actual_native_receipts:{first:original.first,second:original.second},actual_pair_original_text:pin(jsonRows[10].text+"\n"),
    original_archive_receipt:archived,original_artifact_metadata:artifact,
    boundaries:{
      result_executable_executed:false,Tensor_executed:false,Torch_executed:false,runtime_qualified:false,
      artifact_ZIP_downloaded:false,artifact_ZIP_body_locally_rehashed:false,
      raw_per_tool_process_receipts_locally_transported:false,raw_output_binaries_locally_transported:false,
      formal_SOURCE_and_two_cold_report_bodies_locally_transported:false,
      report_metadata_nanoseconds_preserved_exactly:true,
      scope:"Receives exact original API and whole log, validates the complete120-entry pair result and all original38-unit reader inverses. The frozen executed pair implementation validated78 actual compiler/link processes and complete physical outputs on its runner. This receiver does not substitute log summaries for local binary/process-receipt transportation."
    }
  };
};