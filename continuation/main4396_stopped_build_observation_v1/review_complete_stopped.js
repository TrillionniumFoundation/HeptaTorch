return async function reviewMain4396Stopped(IO,H){
 const PACK={"capture":{"path":"continuation/actual_collector_terminal_recovery_v1/activation-v1177/d9948c89934388300896e56295fbd7288f40305c/160012937862/capture.json","blob_sha":"2496a6424b59716b5ad1edacd12436d645d1aaf1","bytes":8261,"sha256":"69e47e7592f04dd4dc774bc5570957ed6ec74f624598412169247c884be2c5b3"},"decoder":{"blob_sha":"c68f14a0fbaecd5320ea9d30a325b64d85ce5265","bytes":4185,"path":"continuation/actual_collector_terminal_recovery_v1/whole-binary-frame-v1/decode.js","sha256":"6f8ed4009b8f6f57a17681369bafbfbbf29a74e8ea6eb9e1950740bef5dd43b8"},"strict":{"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"},"workflow_input":{"blob_sha":"0d2676793baf52641b349f267b972f58db6b6d90","bytes":225332,"path":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/workflow-input.json","sha256":"ccde2af41f62610a855e45c9fc90cf038d2606db97913fc8420c38e3e824f36e"}};
 let checks=0;const need=(v,m)=>{checks++;if(!v)throw Error(m);};
 const canon=v=>v===null||typeof v!=="object"?v:Array.isArray(v)?v.map(canon):Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])]));
 const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const reads=[];
 async function whole(p){const raw=await IO.read(p);need(same(H.identity(raw),id(p)),"whole fixed evidence "+p.path);reads.push(p);return raw;}
 const capture=JSON.parse(await whole(PACK.capture));
 need(capture.run===51760064148&&capture.job===160012937862&&capture.head==="d9948c89934388300896e56295fbd7288f40305c"&&capture.original_job_conclusion==="failure"&&capture.log_GET_count===1,"exact one captured failed job");
 const parts=capture.terminal.parts;need(parts.length===6,"six whole terminal parts");
 let terminal="",offset=0;
 for(let i=0;i<parts.length;i++){const r=parts[i];need(r.ordinal===i&&r.byte_offset===offset,"ordered terminal parts");terminal+=await whole(r.pin);offset+=r.pin.bytes;}
 need(same(H.identity(terminal),capture.terminal.identity)&&offset===2175772,"whole original terminal identity");
 const decode=Function(await whole(PACK.decoder)+";return decoderFactory")()(H).decode;
 const codec=Function(await whole(PACK.strict)+";return createStoppedDiagnosticSourceDecoder")()(H);
 const decoded=decode(terminal,"OWNED_LEAF"),by=new Map(decoded.rows.map(r=>[r.role,r])),binary=new Map(decoded.binary.map(r=>[r.role,r]));
 need(decoded.rows.length===145&&decoded.binary.length===15&&decoded.indexes.length===130&&decoded.missing.length===218,"complete fixed frame census");
 const index=[],missing=[],unsafe=[];
 for(const original of terminal.split("\n")){
  const line=original.replace(/\x1b\[[0-9;]*m/g,"").replace(/^\ufeff?\d{4}-\d\d-\d\dT\S+Z /,"");
  const m=/^OWNED_LEAF-(INDEX_ONLY|MISSING) (.*)$/.exec(line);if(!m)continue;
  const parsed=codec.parseBody(m[2]),row={raw_json:m[2],value:parsed.value,unsafe_integer_lexemes:parsed.unsafe_integer_lexemes};
  (m[1]==="INDEX_ONLY"?index:missing).push(row);
  if(parsed.unsafe_integer_lexemes.length)unsafe.push({kind:m[1],role:parsed.value.role,lexemes:parsed.unsafe_integer_lexemes});
 }
 need(index.length===130&&missing.length===218,"all unavailable-body metadata reparsed without integer rounding");
 const ix=new Map(index.map(r=>[r.value.role,r.value]));
 need(new Set([...by.keys(),...binary.keys(),...ix.keys(),...missing.map(r=>r.value.role)]).size===508,"all508 roles distinct");
 const FI=JSON.parse(await whole(PACK.workflow_input)),actualRoles=[...by.keys(),...binary.keys(),...ix.keys(),...missing.map(r=>r.value.role)];
 need(FI.role_count===508&&FI.emission_roles.length===508&&same(FI.emission_roles.map(r=>r.role).sort(),actualRoles.slice().sort()),"complete actual508 roles match fixed workflow roster");
 need(FI.console_bytes===2097152&&FI.required_success_whole_roles.length===23,"unchanged original console and23 success requirements");
 function json(role){const r=by.get(role);need(r,"whole original JSON role "+role);const p=codec.parseBody(r.raw);need(!p.unsafe_integer_lexemes.length,"selected JSON values exactly representable "+role);return p.value;}
 function actualIdentity(role){if(by.has(role))return {mode:"whole-UTF8",identity:by.get(role).identity};if(binary.has(role))return {mode:"whole-binary",identity:binary.get(role).identity};const r=ix.get(role);need(r&&r.fact&&r.fact.identity,"exact metadata-only role "+role);return {mode:"index-only-not-read",identity:r.fact.identity};}
 const B=json("cold-a-build-json"),M=json("cold-a-manifest-json"),F=json("failed-tool-retention-json"),W=json("workflow-report-json"),S=json("workflow-summary-json"),C=json("current-job-json");
 need(B.schema==="heptatorch.complete-runtime-build.v1"&&B.status==="FAIL"&&B.error==="native tool refused: link"&&B.error_type==="ValueError","original builder refusal");
 need(B.functions===4396&&B.complete_core_bodies_matched===4396&&B.blocks===44831&&B.instructions===208993&&B.units_planned===64,"actual fixed4396 count");
 need(M.units.length===64&&B.units.length===64&&B.processes.length===65,"whole manifest/64unit/65process inventories");
 need(B.manifest_sha256===by.get("cold-a-manifest-json").identity.sha256&&B.source_sha256===M.runtime.sha256,"entire original manifest/source binding");
 for(const k of ["functions","blocks","instructions"])need(B[k]===M.runtime[k],"actual manifest runtime "+k);
 for(const k of ["runtime_qualified","full_pytorch_rewrite_complete","result_executable_executed","historical_runtime_executed","torch_executed","objects_reused"])need(B[k]===false,"actual builder qualification boundary "+k);
 const units=[];
 for(let i=0;i<64;i++){
  const u=B.units[i],p=B.processes[i],m=M.units[i];
  need(u.name===p.name&&u.name===m.name,"whole original unit order");
  need(p.started===true&&p.exit_code===0&&p.stdout_EOF===true&&p.stderr_EOF===true&&!p.timed_out,"recorded compiler completed");
  need(u.compiler_exit===0&&u.compiler_stderr_bytes===0&&p.stderr_bytes===0,"all compiler stderr empty");
  need(p.input_sha256===u.source_sha256&&u.source_sha256===m.sha256&&p.stdout_sha256===u.object_sha256&&p.stdout_bytes===u.object_bytes,"complete recorded source/object correspondence");
  const err=by.get("cold-a-unit-"+u.name+"-stderr");need(err&&err.raw===""&&err.identity.sha256===p.stderr_sha256,"actual entire compiler stderr bytes");
  const object=actualIdentity("cold-a-unit-"+u.name+"-o"),source=actualIdentity("cold-a-unit-"+u.name+"-hepta");
  need(object.identity.bytes===p.stdout_bytes&&object.identity.sha256===p.stdout_sha256&&source.identity.bytes===p.input_bytes&&source.identity.sha256===p.input_sha256,"actual body or explicitly metadata-only identity correspondence");
  need(u.object_bytes<=B.limits.object_bytes&&p.input_bytes<=B.limits.source_bytes,"original per-object/source caps");
  units.push({name:u.name,compiler_process:p,unit_report:u,source,object});
 }
 const link=B.processes[64],lr=actualIdentity("cold-a-link-request-bin");
 need(link.name==="link"&&link.started===true&&link.exit_code===2&&link.stdout_EOF===true&&link.stderr_EOF===true&&!link.timed_out,"actual recorded link exit2 and completed streams");
 for(const stream of ["stdout","stderr"]){const r=by.get("cold-a-link-"+stream),retained=by.get("cold-a-failed-tool-"+stream);need(r&&retained&&r.raw===""&&retained.raw===""&&r.identity.bytes===link[stream+"_bytes"]&&r.identity.sha256===link[stream+"_sha256"],"whole failed link empty stream "+stream);}
 need(lr.mode==="index-only-not-read"&&lr.identity.bytes===link.input_bytes&&lr.identity.sha256===link.input_sha256,"link request metadata only exact");
 const objectBytes=B.units.reduce((s,u)=>s+u.object_bytes,0);
 need(link.input_bytes===36+8*64+objectBytes&&link.input_bytes===20702796&&link.input_bytes<B.limits.link_bytes&&B.limits.link_bytes===33554432,"recorded packet framing bytes below original32MiB bound");
 need(B.stack.maximum_path_bytes===475664&&B.stack.reserved_helper_and_startup_bytes===4096&&B.stack.required_stack_bytes===479760&&B.stack.sum_all_frames_bytes===9090592&&B.stack.maximum_path_bytes<=B.limits.stack_path_bytes,"recorded stack path and total frames remain distinct");
 need(F.original_failures_preserved===true&&F.numerical_qualification===false&&F.records.length===1&&same(F.records[0].last_failed_original_process,link)&&same(id(F.records[0].report),by.get("cold-a-build-json").identity),"entire failure-retention record matches build");
 need(W.status==="FAIL"&&S.status==="FAIL"&&W.linked_HIA_image_executed===false&&S.linked_HIA_image_executed===false&&W.numerical_qualification===false&&S.numerical_qualification===false,"outer failure retained");
 need(W.job_context.GITHUB_RUN_ID==="51760064148"&&W.job_context.GITHUB_SHA===capture.head&&W.job_context.GITHUB_RUN_ATTEMPT==="1","whole original job context matches capture");
 const runners=[];
 for(const row of decoded.rows.filter(r=>r.role.endsWith("runner-json"))){
  const p=json(row.role),streams={};
  need(p.started===true&&p.stdout_EOF===true&&p.stderr_EOF===true&&p.forced_cleanup===false&&p.cleanup_errors.length===0&&p.running_descendants_after_cleanup.length===0&&Number.isFinite(p.elapsed_seconds)&&p.elapsed_seconds<p.timeout_seconds,"original stopped runner and duration "+row.role);
  for(const stream of ["stdout","stderr"]){const role=row.role.slice(0,-4)+stream,a=actualIdentity(role);need(a.identity.bytes===p[stream+"_bytes"]&&a.identity.sha256===p[stream+"_sha256"],"whole or explicitly metadata-only original runner stream");streams[stream]=a;}
  const failed=["controller-parent-runner-json","phase-run-runner-json","build-cold-a-runner-json"].includes(row.role);
  need(p.exit_code===(failed?1:0),"original runner failure/success retained");
  runners.push({role:row.role,whole_receipt:row.identity,value:p,streams});
 }
 need(runners.length===17,"all17 emitted original runner receipts");
 const failure=json("cold-worker-failure");need(failure.phase==="cold-a"&&failure.status==="FAIL"&&failure.linked_HIA_image_executed===false,"stopped first cold preserved");
 need(missing.some(r=>r.value.role==="cold-b-build-json")&&missing.some(r=>r.value.role==="complete-cold-report"),"second cold and common success report unavailable");
 const wholeJsonRoles=decoded.rows.filter(r=>r.role.endsWith("json")).map(r=>({role:r.role,identity:r.identity}));
 return {schema:"heptatorch.main4396.root-complete-stopped-observation.v1",status:"ACTUAL64_COMPILER_RECORDS_PASS_LINK_EXIT2_NO_IMAGE_QUALIFICATION",checks,
  capture:PACK.capture,workflow_input:PACK.workflow_input,terminal:capture.terminal,decoder:PACK.decoder,strict_integer_codec:PACK.strict,whole_evidence_reads:reads,
  decoded:{whole_utf8:145,whole_binary:15,index_only:130,missing:218,role_count:508,full_original_terminal_verified:true,unsafe_unavailable_metadata_retained_exact:unsafe.length},
  whole_json_role_identities:wholeJsonRoles,build_report:by.get("cold-a-build-json").identity,manifest:by.get("cold-a-manifest-json").identity,
  observed_build:{functions:B.functions,blocks:B.blocks,instructions:B.instructions,units:64,processes:65,compiler_sha256:B.compiler_sha256,linker_sha256:B.linker_sha256,source_sha256:B.source_sha256,units,link,recorded_object_bytes_sum:objectBytes,link_input_bytes:link.input_bytes,link_input_limit:B.limits.link_bytes,stack:B.stack,limits:B.limits},
  complete_original_runner_receipts:runners,complete_original_failure:failure,complete_failed_tool_retention:F,
  unavailable:{index_only:index,missing,link_request_body_read:false,complete_object_bodies_read:15,object_bodies_unavailable:49,whole_current_SOURCE_reports_read:false,all64_object_layout_observed:false,linker_rejection_site_proved:false,image_size_computed:false},
  boundaries:{additional_log_or_artifact_GET:false,original_failures_preserved:true,all14_limits_unchanged:true,new_test_population:false,second_cold_pass_claimed:false,full_parent_source_semantics_replayed:false,successful_link_claimed:false,linked_image_executed:false,numerical_qualification:false,full_PyTorch_rewrite_complete:false}};
};