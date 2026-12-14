function verify18772Source(input,helpers){
 const {h,bh,verifyH}=helpers,enc=bh.utf8,need=(v,m)=>{if(!v)throw Error(m);};
 function canonical(x){if(x===null||typeof x!=="object")return JSON.stringify(x);if(Array.isArray(x))return"["+x.map(canonical).join(",")+"]";return"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";}
 const same=(a,b)=>canonical(a)===canonical(b),keys=(o,w,m)=>need(same(Object.keys(o).sort(),w.slice().sort()),m),pin=t=>{const b=enc(t);return{bytes:b.length,sha256:h.sha256(b),git_blob_sha1:bh.gitBlob(b)};};
 const txt=s=>s.content.filter(x=>x.type==="text").map(x=>x.text).join("\n");
 function exactInteger(v){if(typeof v==="number"){need(Number.isSafeInteger(v)&&v>=0,"safe nonnegative metadata integer");return String(v);}keys(v,["__hepta_exact_integer_v1__"],"exact integer token");need(/^(0|[1-9][0-9]*)$/.test(v.__hepta_exact_integer_v1__),"exact nonnegative decimal");return v.__hepta_exact_integer_v1__;}
 function metadata(m){need(Array.isArray(m)&&m.length===7,"whole original seven-element producer metadata tuple");for(const x of m)exactInteger(x);need((m[3]&61440)===32768&&m[6]===1,"original regular single-link input");return[m[0],m[1],m[2],m[4],m[5]].map(exactInteger).join(":");}
 const decision=h.losslessJson(input.decisionText),H=h.losslessJson(input.authorityText),first=h.losslessJson(input.firstText),payload=h.losslessJson(input.payloadText),cfg=h.losslessJson(input.installConfigText);
 need(pin(input.decisionText).git_blob_sha1==="c0161f05ac609e44377500b64dc2121e7ee2f11a","ROOT exact SOURCE decision");
 need(pin(input.authorityText).git_blob_sha1==="efd79fd186defe9de8167da544edfe801bfcc0de"&&pin(input.firstText).git_blob_sha1==="f0a03e636487f8a9ac359f74c5a096affb5a8d90","complete original SOURCE H/FIRST");
 need(pin(input.payloadText).git_blob_sha1==="92d09a920f5d1021835f95fb877164fd32b6e3af"&&pin(input.installConfigText).git_blob_sha1==="33a749010ce51b7846f580b1329e4906ce0fc7a5","whole original frozen43 and configuration");
 const B=h.losslessJson(payload.files["bindings.json"].text),contract=h.losslessJson(payload.files["source-contract.json"].text);
 need(pin(payload.files["bindings.json"].text).sha256===contract.bindings_sha256&&pin(payload.files["source_controls.py"].text).sha256===cfg.files["source_controls.py"].sha256,"entire frozen binding/control code");
 need(H.job_id==="1a2743f64a0-10ced-18772"&&first.job_id===H.job_id&&same(first.original_FIRST_SDK,H.launch_raw),"unique original SOURCE identity");
 need(h.sha256(enc(canonical(H.request)))===decision.request_canonical_sha256&&decision.request_canonical_sha256==="81b13c1a0373e19cbd18a4f92f23a7338d476779773b56a08d7a1b5b78977d5a","entire original SOURCE request canonical identity");
 const actualH=verifyH(H,decision.exact_request,{h,bh});
 need(actualH.stream_pins.stdout.bytes===43722&&actualH.stream_pins.stderr.bytes===0&&actualH.original_pages===3&&actualH.progress_rows.length===0,"all3 pages43722/0 with one complete report");
 const nr=h.losslessJson(input.nativeReportText),catalog=h.losslessJson(input.nativeCatalogText);
 need(pin(input.nativeReportText).sha256===B.native.report.sha256&&pin(input.nativeReportText).bytes===B.native.report.bytes&&pin(input.nativeCatalogText).sha256===nr.records_sha256&&Object.keys(catalog.files).length===1480,"ROOT-closed native whole report/catalog dependency");
 const names=["report.json","complete-source-proof.json","fixed-reference-binding.json","fresh-source-inputs.json","finite-reference-scope.json","negative-controls.json","timing.json"],root=B.pure_source.output;
 keys(input.bodyTextMap,names,"all seven SOURCE output whole texts available");
 need(input.records.length===14,"all14 original physical SDKs");
 const infos={},pages={},errors=[];
 for(let ordinal=0;ordinal<input.records.length;ordinal++){
  const r=input.records[ordinal];need(names.includes(r.name)&&r.request.host==="ai395"&&r.request.path===root+"/"+r.name&&["file_info","binary_read"].includes(r.kind),"only exact original SOURCE output reads");
  if(r.sdk.isError===true){need(txt(r.sdk).includes("failed with 255"),"preserve exact observed SSH failure");errors.push({ordinal,name:r.name,kind:r.kind,original_text:txt(r.sdk)});continue;}
  need(!r.sdk.tool_exception&&!r.parse_error&&!r.verification_error,"no omitted verifier or tool exception");
  const v=h.losslessJson(txt(r.sdk));
  if(r.kind==="file_info"){need(!infos[r.name]&&v.path===r.request.path&&v.mode===384&&v.metadata.mode===384&&v.metadata.link_count===1&&v.size>0&&/^[0-9a-f]{64}$/.test(v.sha256),"whole independent single-link0600 file info");infos[r.name]={...v,ordinal};}
  else (pages[r.name]??=[]).push({ordinal,request:r.request,value:v});
 }
 keys(infos,names,"all seven independent whole file identities");need(errors.length===2,"both original SSH255 retained");
 const known={"complete-source-proof.json":"source-proof.json","fresh-source-inputs.json":"inputs-before.json"},bodyPins={};let HBytes=0,knownBytes=0;
 for(const name of names){
  const f=infos[name],p=pin(input.bodyTextMap[name]);need(p.bytes===f.size&&p.sha256===f.sha256,"complete source output text exact whole file identity "+name);
  if(known[name]){
   need(!pages[name],"do not claim new body transport for known full body");
   const prior=catalog.files[known[name]],origin=input.knownOriginPins[name];need(prior.bytes===f.size&&prior.sha256===f.sha256&&prior.mode===f.mode&&p.bytes===origin.bytes&&p.sha256===origin.sha256&&p.git_blob_sha1===origin.git,"entire old known raw body bound to independent new physical info");knownBytes+=f.size;
  }else{
   const rows=pages[name];need(rows?.length===1,"one full successful original page for each small body");const {request,value:v}=rows[0],b=h.b64(v.data_base64);
   need(request.offset===0&&request.limit===65536&&request.expected_version===f.version&&v.path===f.path&&v.version===f.version&&v.offset===0&&v.next_offset===f.size&&v.size===f.size&&v.eof===true&&b.length===f.size&&h.sha256(b)===v.chunk_sha256&&h.sha256(b)===f.sha256&&h.boundedUtf8Decode(b)===input.bodyTextMap[name],"complete same-version H small file "+name);HBytes+=f.size;
  }
  bodyPins[name]={path:f.path,...p,mode:f.mode,version:f.version,link_count:1,independent_info_ordinal:f.ordinal,body_acquisition:known[name]?"previous complete actual raw body plus current whole independent file_info":"current complete original H binary page"};
 }
 need(HBytes===136947&&knownBytes===3221067,"five original new pages and two exact known complete bodies");
 const report=h.losslessJson(input.bodyTextMap["report.json"]),negative=h.losslessJson(input.bodyTextMap["negative-controls.json"]),scope=h.losslessJson(input.bodyTextMap["finite-reference-scope.json"]),reference=h.losslessJson(input.bodyTextMap["fixed-reference-binding.json"]),ledger=h.losslessJson(input.bodyTextMap["fresh-source-inputs.json"]),timing=h.losslessJson(input.bodyTextMap["timing.json"]);
 need(same(report,actualH.report),"entire physical report JSON equals original complete H report");
 need(enc(input.bodyTextMap["report.json"]).length===51446&&input.bodyTextMap["report.json"]!==actualH.stdout_text,"51446 physical bytes versus43722 stdout are not conflated");
 need(Array.isArray(negative)&&negative.length===234&&same(negative.map(x=>x.name),B.negative_control_names)&&new Set(negative.map(x=>x.name)).size===234,"all234 named controls in exact frozen order");
 for(const n of negative){keys(n,["name","error","error_type"],"complete original negative record");need(typeof n.error==="string"&&["AssertionError","KeyError","ValueError","TypeError","IndexError"].includes(n.error_type),"original observed exception text/type retained");}
 need(bodyPins["complete-source-proof.json"].sha256===nr.source_proof_sha256&&bodyPins["fixed-reference-binding.json"].sha256===nr.reference_binding_sha256&&bodyPins["finite-reference-scope.json"].sha256===B.native.physical_scope.sha256,"entire original source/reference proof and scope bytes");
 need(Object.keys(ledger).length===3349,"all3349 fresh input rows");
 for(const [path,r]of Object.entries(ledger)){need(path.startsWith("/")&&!path.includes("/../"),"absolute frozen input");keys(r,["bytes","sha256","mode","physical_metadata"],"complete original input row");metadata(r.physical_metadata);need(r.physical_metadata[2]===r.bytes&&(r.physical_metadata[3]&4095)===r.mode&&/^[0-9a-f]{64}$/.test(r.sha256),"complete row bytes/permission-mode/full-st_mode metadata");}
 need(same(scope.plan,nr.scope_plan)&&same(scope.origins,nr.reference_origins)&&scope.entries.length===60&&scope.plan.reference_snapshot_count===2007&&scope.plan.original48_reference_snapshot_count===1587&&scope.plan.additional12_reference_snapshot_count===420&&scope.plan.planned_native_snapshot_comparisons===2469&&scope.plan.planned_counts_are_actual_results===false,"whole60 scope keeps reference/native denominators distinct");
 need(same(reference.scope_plan,scope.plan)&&reference.all48_original_rows_retained===true&&reference.all12_original_rows_retained===true&&reference.native_qualification_transferred===false&&reference.full_upstream_contract_qualified===false,"unchanged dual original reference provenance");
 keys(timing,["seconds"],"separate observed timing");need(typeof timing.seconds==="number"&&Number.isFinite(timing.seconds)&&timing.seconds>=0,"observed finite time");
 const expected={
  schema:"heptatorch.where1524.fixed60-pure-source-controls.v1",status:"PASS_FIXED60_WHOLE_SOURCE_AUTHORITY_AND_RECORD_FORMAT_ONLY",
  pure_contract_sha256:cfg.files["source-contract.json"].sha256,producer_contract_sha256:B.producer.contract.sha256,
  complete_parent_files:20,complete_producer_files:267,complete_pure_source_files:43,
  all_parent_source_bodies_and_modes_preserved:true,four_complete_decoders_unchanged:true,whole_module_forward_and_inverse_verified:true,historical_SOURCE_controls_reexecuted:0,
  new_negative_controls:234,negative_control_names:B.negative_control_names,negative_controls:negative,
  positive_actual_native_authority:{job_id:B.native.job_id,stdout_bytes:B.native.stdout_bytes,stdout_sha256:B.native.stdout_sha256,stderr_bytes:0,stderr_sha256:h.sha256(new Uint8Array()),exit_code:0,complete_durable_EOF:true,original_pages:B.native.output_pages,retained_running_polls:true},
  strict_original_record_boundary:{schema:"heptatorch.argextrema153.external-authority-boundary.v1",record_directory:B.native.record_directory,authority_path:B.native.authority.path,authority_is_native_record:false,native_record_files:1480,out_of_band_H_transport_entries:0},
  case_count:60,native_processes:60,numerical_cases_planned:57,broadcast_refusals_planned:2,reference_only_constructor_indices:[40],promotion_numerical_cases_planned:14,
  protocol_requests_planned:83,protocol_refusals_planned:82,protocol_acceptances_planned:1,late_failure_transactions_included:8,
  actual_reference_counts:B.reference_measured_counts,native_record_files:1480,declared_native_files_with_report_and_catalog:1482,original_process_metadata_projected:60,snapshot_fields:17,
  numerical_records_replayed:false,native_executed:false,Torch_executed:false,HIA_interpreter_used:false,subprocess_executed:false,native_qualification_transferred:false
 };
 need(same(report,expected),"whole SOURCE report reconstructed with every field and no extras");
 return{schema:"heptatorch.where1524.fixed60-pure-SOURCE18772-lossless-verification.v1",status:"PASS_COMPLETE_ACTUAL_SOURCE_ONLY",job_id:H.job_id,exit_code:0,whole_original_H_pages:3,stdout:actualH.stream_pins.stdout,stderr:actualH.stream_pins.stderr,full_report_JSON_equal:true,physical_report_bytes:51446,stdout_report_bytes:43722,physical_original_SDK_records:14,original_errors_preserved:errors,independent_physical_infos:7,current_H_full_body_files:5,current_H_full_body_bytes:HBytes,previous_complete_bodies_bound_by_current_full_info:2,previous_complete_body_bytes:knownBytes,complete_physical_files:bodyPins,source_files:43,complete_parent_files:20,producer_files:267,source_control_count:234,source_control_names_exact:true,complete_fresh_input_rows:3349,native_case_metadata_rows:60,reference_cases:60,reference_snapshot_count:2007,original48_reference_snapshot_count:1587,additional12_reference_snapshot_count:420,actual_native_snapshot_comparisons_remain:2469,source_replayed_records:false,source_executed_native:false,source_executed_Torch:false,pure_replay_still_pending:true};
}
