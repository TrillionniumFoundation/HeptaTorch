function verifyFixed60PureActual(input,helpers){
 const {h,bh,verifyH}=helpers,need=(v,m)=>{if(!v)throw Error(m);},utf8=bh.utf8;
 function canonical(x){if(x===null||typeof x!=="object")return JSON.stringify(x);if(Array.isArray(x))return"["+x.map(canonical).join(",")+"]";return"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";}
 const same=(a,b)=>canonical(a)===canonical(b),keys=(a,b,m)=>need(same(Object.keys(a).sort(),b.slice().sort()),m);
 const txt=s=>s.content.filter(c=>c.type==="text").map(c=>c.text).join("\n");
 const pin=t=>{const b=utf8(t);return{bytes:b.length,sha256:h.sha256(b),git_blob_sha1:bh.gitBlob(b)};};
 const parse=h.losslessJson;
 const whole=(text,p,m)=>{const got=pin(text);need(got.bytes===p.bytes&&got.sha256===p.sha256&&(p.git===undefined||got.git_blob_sha1===p.git),m);return got;};
 function exactInteger(v){if(typeof v==="number"){need(Number.isSafeInteger(v)&&v>=0,"safe nonnegative integer");return String(v);}keys(v,["__hepta_exact_integer_v1__"],"lossless integer token");need(/^(0|[1-9][0-9]*)$/.test(v.__hepta_exact_integer_v1__),"lossless decimal integer");return v.__hepta_exact_integer_v1__;}
 function file3(r){keys(r,["bytes","sha256","mode"],"exact unchanged evidence three-field schema");need(Number.isSafeInteger(r.bytes)&&r.bytes>=0&&Number.isInteger(r.mode)&&r.mode>=0&&r.mode<=4095&&/^[0-9a-f]{64}$/.test(r.sha256),"complete file byte/hash/mode identity");}
 function file4(r){keys(r,["bytes","sha256","mode","physical_metadata"],"complete fresh input row");file3({bytes:r.bytes,sha256:r.sha256,mode:r.mode});const m=r.physical_metadata;need(Array.isArray(m)&&m.length===7,"full seven-member physical identity");m.forEach(exactInteger);need(m[2]===r.bytes&&(m[3]&61440)===32768&&(m[3]&4095)===r.mode&&m[6]===1,"regular single-link input and exact physical size/mode");}
 const packageValue=parse(input.payloadText),B=parse(packageValue.files["bindings.json"].text),contract=parse(packageValue.files["source-contract.json"].text);
 whole(input.payloadText,{git:"92d09a920f5d1021835f95fb877164fd32b6e3af",bytes:2007465,sha256:"0d09ee67fad6a688b607dbf94086459c08661e6a52c0f7c3774bdcab939bef08"},"entire frozen43 package");
 need(pin(packageValue.files["source-contract.json"].text).sha256==="5089903923d3ba559dc16f4902584774ecd7746f06b2235aff7e1341945b4359"&&pin(packageValue.files["bindings.json"].text).sha256===contract.bindings_sha256,"fixed contract and whole static binding");
 const req=input.exactRequest;
 need(h.sha256(utf8(canonical(req)))==="a8feb0a0c6fb2ad0ae063da11ebc4c580450bcb3ce6f6c5effe330b6ba82cd87","complete unchanged actual-bound pure request");
 need(req.args[19]==="a7ae94896cf61684a4ea35e6e659ac2b389859149739b5579c59d23f514f7e14"&&req.timeout_seconds===7200&&req.cpu_quota_percent===100&&req.memory_max_bytes===8589934592,"actual SOURCE authority SHA and original outer budget");
 const nativeReport=parse(input.nativeReportText),nativeCatalog=parse(input.nativeCatalogText),nativeH=parse(packageValue.files["native-original-H.json"].text);
 whole(input.nativeReportText,B.native.report,"entire original native report");
 need(pin(input.nativeCatalogText).sha256===nativeReport.records_sha256&&Object.keys(nativeCatalog.files).length===1480,"whole original1480 census");
 whole(packageValue.files["native-original-H.json"].text,B.native.authority,"entire unchanged native authority source file");
 const nativeVerified=verifyH(nativeH,B.native.request,{h,bh});
 need(nativeVerified.job_id===B.native.job_id&&nativeVerified.stream_pins.stdout.bytes===29269&&nativeVerified.stream_pins.stderr.bytes===0&&same(nativeVerified.report,nativeReport),"closed original17813 complete H/report");
 const sourceH=parse(input.sourceAuthorityText),sourceReport=parse(input.sourceReportText);
 need(pin(input.sourceAuthorityText).sha256===req.args[19]&&sourceH.job_id==="1a2743f64a0-10ced-18772","actual original pure SOURCE authority");
 const sourceRequest={...B.pure_source.request_template,args:["-I","-S","-B",B.pure_directory+"/source_controls.py","--expected-contract-sha256",req.args[9],"--output",B.pure_source.output]};
 const sourceVerified=verifyH(sourceH,sourceRequest,{h,bh});
 need(sourceVerified.stream_pins.stdout.bytes===43722&&sourceVerified.stream_pins.stderr.bytes===0&&same(sourceVerified.report,sourceReport)&&pin(input.sourceReportText).sha256==="de2d7cf7af496fc9abde52a2ae88fa8c2c0e0c8f1c1f02073699027f37209a3b","whole ROOT-closed18772 report");
 const H=parse(input.authorityText),first=parse(input.firstText),originalFirst=first.original_first_response??first.original_FIRST_SDK;
 need(same(originalFirst,H.launch_raw)&&same(first.exact_request??first.request,req)&&first.job_id===H.job_id,"whole original first SDK and exact approved request");
 const hv=verifyH(H,req,{h,bh});need(hv.stream_pins.stderr.bytes===0&&hv.progress_rows.length===59,"entire successful pure H and all59 progress rows");
 const nativeProgress=nativeVerified.progress_rows;
 need(nativeProgress.length===59,"closed original59 native progress rows");
 for(let i=0;i<59;i++){const original=nativeProgress[i];need(original.unsupported_promotion_refusals===0,"original progress explicitly records zero unsupported promotion refusals");const row={...original,stage:"pure_fixed60"};delete row.unsupported_promotion_refusals;const restored={...row,stage:"finite_where162",unsupported_promotion_refusals:0};need(same(restored,original)&&same(hv.progress_rows[i],row),"entire retained pure progress and reversible one-field projection at "+i);}
 const names=["report.json","source-proof.json","reference-binding.json","native-authority-verification.json","pure-SOURCE-authority-verification.json","exact-reviewed-native-request.json","bound-H-authority-location.json","reconstructed-native-report.json","complete-evidence-files.json","fresh-input-census.json","timing.json"];
 keys(input.bodyTextMap,names,"eleven complete actual pure output texts");
 const infos={},pages={},errors=[];
 for(let i=0;i<input.records.length;i++){
  const r=input.records[i];need(names.includes(r.name)&&r.request.host==="ai395"&&r.request.path===B.pure_output+"/"+r.name&&["file_info","binary_read"].includes(r.kind),"only explicit original pure output reads");
  if(r.sdk.isError===true||r.sdk.tool_exception){errors.push({ordinal:i,kind:r.kind,name:r.name,original_sdk:r.sdk});continue;}
  need(!r.parse_error&&!r.verification_error,"no hidden local read parsing error");
  const v=parse(txt(r.sdk));
  if(r.kind==="file_info"){need(v.path===r.request.path&&v.metadata.mode===v.mode&&v.metadata.link_count===1&&Number.isSafeInteger(v.size)&&v.size>=0,"original regular single-link physical output info");if(infos[r.name])need(same(v,infos[r.name].value),"repeated whole info has identical complete identity");else infos[r.name]={value:v,ordinal:i};}
  else (pages[r.name]??=[]).push({request:r.request,value:v,ordinal:i});
 }
 const operations=input.operations||[];
 need(operations.length===1,"one exact original durable readonly info operation");
 for(const op of operations){
  need(op.name==="reference-binding.json"&&op.start_request.idempotency_key==="runtime-validation-fixed60-pure18ec1-reference-binding-info-v1"&&op.start_request.operation.tool==="file_info"&&same(op.start_request.operation.arguments,op.request)&&op.request.path===B.pure_output+"/reference-binding.json","one fixed original readonly operation request");
  need(op.records.length===3&&same(op.records.map(r=>r.kind),["operation_start","operation_status","operation_result"]),"all three original operation transport SDKs");
  for(const r of op.records)need(!r.sdk.isError&&!r.sdk.tool_exception,"original operation transport completed");
  const start=parse(txt(op.records[0].sdk)),status=parse(txt(op.records[1].sdk)),result=parse(txt(op.records[2].sdk));
  need(start.operation_id===op.operation_id&&start.reused===false&&start.automatic_retry===false&&same(op.records[0].request,op.start_request),"original readonly operation admission");
  need(status.operation_id===op.operation_id&&status.async_state==="completed"&&status.payload_available===true&&status.owned_future_active===false,"original completed readonly operation metadata");
  need(same(op.records[1].request,{operation_id:op.operation_id})&&same(op.records[2].request,{operation_id:op.operation_id,offset:0,limit:16384}),"exact original operation status/result requests");
  const raw=h.b64(result.data_base64),originalSDK=parse(h.boundedUtf8Decode(raw));
  need(result.operation_id===op.operation_id&&result.offset===0&&result.next_offset===raw.length&&result.total_bytes===raw.length&&result.eof===true&&result.immutable_snapshot===true&&result.payload_kind==="native_result"&&h.sha256(raw)===result.result_sha256,"complete immutable original native SDK payload");
  const matching=input.records.filter(r=>r.obtained_via_original_read_operation?.operation_id===op.operation_id);
  need(matching.length===1&&matching[0].kind==="file_info"&&same(matching[0].request,op.request)&&same(matching[0].sdk,originalSDK)&&matching[0].obtained_via_original_read_operation.payload_bytes===raw.length&&matching[0].obtained_via_original_read_operation.payload_sha256===result.result_sha256,"exact restored original SDK and physical info record");
 }
 keys(infos,names,"eleven independent whole physical file identities");
 const bodyPins={};let readBytes=0,knownBytes=0,pageCount=0;
 for(const name of names){
  const f=infos[name].value,p=pin(input.bodyTextMap[name]);need(f.size===p.bytes&&f.sha256===p.sha256,"complete output body size/SHA "+name);
  const origin=input.knownBodyPins?.[name];
  if(origin){need(!pages[name]||pages[name].length===0,"known-body binding does not claim duplicate transport");whole(input.bodyTextMap[name],origin,"entire previously retrieved body binding");knownBytes+=p.bytes;}
  else{
   const pp=pages[name];need(Array.isArray(pp)&&pp.length>0,"whole current body transport "+name);let offset=0,joined=[];
   for(const {request:r,value:v}of pp){const b=h.b64(v.data_base64);need(r.offset===offset&&r.limit>0&&r.limit<=65536&&r.expected_version===f.version&&v.path===f.path&&v.version===f.version&&v.size===f.size&&v.offset===offset&&v.next_offset===offset+b.length&&v.next_offset<=f.size&&v.eof===(v.next_offset===f.size)&&h.sha256(b)===v.chunk_sha256,"contiguous exact same-version original page "+name);joined.push(b);offset+=b.length;pageCount++;}
   need(offset===f.size&&pp[pp.length-1].value.eof===true,"complete original output through EOF "+name);const raw=new Uint8Array(offset);let o=0;for(const b of joined){raw.set(b,o);o+=b.length;}
   need(h.sha256(raw)===f.sha256&&h.boundedUtf8Decode(raw)===input.bodyTextMap[name],"every original output byte exact "+name);readBytes+=offset;
  }
  bodyPins[name]={path:f.path,...p,mode:f.mode,version:f.version,link_count:f.metadata.link_count,independent_info_ordinal:infos[name].ordinal,body_acquisition:origin?"previous complete raw body plus fresh independent whole info":"current complete original binary pages"};
 }
 const outputs=Object.fromEntries(names.map(n=>[n,parse(input.bodyTextMap[n])]));
 const expectedNativeAuthority={job_id:B.native.job_id,stdout_bytes:B.native.stdout_bytes,stdout_sha256:B.native.stdout_sha256,stderr_bytes:0,stderr_sha256:h.sha256(new Uint8Array()),exit_code:0,complete_durable_EOF:true,original_pages:B.native.output_pages,retained_running_polls:true};
 const expectedSourceAuthority={job_id:sourceH.job_id,authority_sha256:req.args[19],pure_contract_sha256:req.args[9],report_sha256:pin(input.sourceReportText).sha256,stdout_bytes:sourceVerified.stream_pins.stdout.bytes,stdout_sha256:sourceVerified.stream_pins.stdout.sha256,stderr_bytes:0,complete_durable_EOF:true};
 const expectedBoundary={schema:"heptatorch.argextrema153.external-authority-boundary.v1",record_directory:B.native.record_directory,authority_path:B.native.authority.path,authority_is_native_record:false,native_record_files:1480,out_of_band_H_transport_entries:0};
 need(same(outputs["native-authority-verification.json"],expectedNativeAuthority),"whole actual native H proof output");
 need(same(outputs["pure-SOURCE-authority-verification.json"],expectedSourceAuthority),"whole separate actual pure SOURCE H proof output");
 need(same(outputs["bound-H-authority-location.json"],expectedBoundary),"entire external authority boundary");
 const exactNativeRequest={schema:"heptatorch.where1524.fixed60-pure-exact-native-request.v1",job_id:B.native.job_id,reviewed_intent_sha256:B.native.intent.sha256,entire_actual_request_equals_reviewed_intent:true,request:B.native.request};
 need(same(outputs["exact-reviewed-native-request.json"],exactNativeRequest),"entire original reviewed native request reconstructed");
 need(same(outputs["reconstructed-native-report.json"],nativeReport),"whole original native report including every counter reconstructed");
 need(same(outputs["source-proof.json"],parse(input.nativeSourceProofText))&&pin(input.nativeSourceProofText).sha256===nativeReport.source_proof_sha256,"whole original SOURCE/build proof remains exact");
 need(same(outputs["reference-binding.json"],parse(input.nativeReferenceText))&&pin(input.nativeReferenceText).sha256===nativeReport.reference_binding_sha256,"whole fixed dual-reference provenance remains exact");
 const oldLedger=parse(input.nativeInputsText),fresh=outputs["fresh-input-census.json"];
 need(Object.keys(oldLedger).length===3349&&same(Object.keys(fresh).sort(),Object.keys(oldLedger).sort()),"all3349 original input paths without additions or omissions");
 for(const p of Object.keys(fresh)){file4(fresh[p]);file4(oldLedger[p]);for(const k of["bytes","sha256","mode"])need(fresh[p][k]===oldLedger[p][k],"exact original input content/mode "+p); }
 const evidence=outputs["complete-evidence-files.json"],nativeRoot=B.native.record_directory+"/";
 for(const [p,r]of Object.entries(evidence)){need(p.startsWith("/")&&!p.split("/").includes(".."),"absolute complete evidence path");file3(r);}
 const nativeNames=Object.keys(evidence).filter(p=>p.startsWith(nativeRoot)).map(p=>p.slice(nativeRoot.length)).sort();
 const exactNativeNames=[...Object.keys(nativeCatalog.files),"report.json","records.json"].sort();
 need(nativeNames.length===1482&&same(nativeNames,exactNativeNames),"complete1482 native file census projected from entire evidence index");
 for(const [name,r]of Object.entries(nativeCatalog.files)){file4(r);need(same(evidence[nativeRoot+name],{bytes:r.bytes,sha256:r.sha256,mode:r.mode}),"each original native member retained whole "+name);}
 need(evidence[nativeRoot+"report.json"].bytes===B.native.report.bytes&&evidence[nativeRoot+"report.json"].sha256===B.native.report.sha256,"original whole native report bytes/SHA; evidence mode is captured without inventing an absent historical mode field");need(evidence[nativeRoot+"records.json"].bytes===pin(input.nativeCatalogText).bytes&&evidence[nativeRoot+"records.json"].sha256===pin(input.nativeCatalogText).sha256,"entire original catalog bytes/SHA");
 const evidenceExtras=Object.keys(evidence).filter(p=>!p.startsWith(nativeRoot)).sort();
 need(same(evidenceExtras,[B.native.authority.path,req.args[17],B.pure_source.output+"/report.json"].sort())&&Object.keys(evidence).length===1485,"exact three external authority/report evidence records and1482 native members");
 need(same(evidence[B.native.authority.path],{bytes:B.native.authority.bytes,sha256:B.native.authority.sha256,mode:packageValue.files["native-original-H.json"].mode}),"original external native H exact frozen package mode and evidence identity");
 need(evidence[req.args[17]].bytes===pin(input.sourceAuthorityText).bytes&&evidence[req.args[17]].sha256===req.args[19]&&evidence[req.args[17]].mode===384,"actual external SOURCE authority exact0600");
 need(same(evidence[B.pure_source.output+"/report.json"],{bytes:51446,sha256:pin(input.sourceReportText).sha256,mode:384}),"actual SOURCE physical report evidence identity");
 const expected={schema:"heptatorch.where1524.fixed60-independent-pure.v1",status:"PASS_COMPLETE60_FIXED_REFERENCE_AND_ALL_ORIGINAL_NATIVE_RECORDS",pure_contract_sha256:req.args[9],producer_contract_sha256:B.producer.contract.sha256,source_sha256:nativeReport.source_sha256,functions:nativeReport.functions,build_sha256:nativeReport.build_sha256,native_sha256:nativeReport.native_sha256,actual_native_job_id:B.native.job_id,actual_native_report_sha256:B.native.report.sha256,actual_authority_sha256:B.native.authority.sha256,actual_pure_SOURCE:expectedSourceAuthority,counts:nativeReport.counts,scope_plan:nativeReport.scope_plan,reference_origins:nativeReport.reference_origins,reference_only_indices:[40],promotion_numerical_indices:[46,47,...Array.from({length:12},(_,i)=>48+i)],reference_observations_sha256:nativeReport.reference_observations_sha256,conversion_reference_observations_sha256:nativeReport.conversion_reference_observations_sha256,native_processes:60,frames:1888,owner_observations:5389,owner_objects:1111,rollback_bytes:nativeReport.rollback_bytes,readonly_bytes:nativeReport.readonly_bytes,record_files:1480,declared_native_files:1482,external_H_authority_binding:expectedBoundary,all_complete_requests_responses_owners_consumed:true,whole_original_report_reconstructed:true,entire_actual_request_equals_reviewed_intent:true,reviewed_native_intent_sha256:B.native.intent.sha256,parent_source_files:20,producer_source_files:267,four_complete_decoders_unchanged:true,all_source_and_record_bytes_modes_unchanged:true,native_executed_here:false,subprocess_executed_here:false,Torch_executed_here:false,HIA_interpreter_used:false,original_failed16d87_preserved:true,all48_upstream_compatible:false,all60_upstream_compatible:false,OOM_qualified:false,full_upstream_contract_qualified:false};
 need(same(outputs["report.json"],expected)&&same(hv.report,expected),"every field of original pure physical and terminal report reconstructed");
 const timing=outputs["timing.json"];keys(timing,["seconds"],"separate observed timing");need(typeof timing.seconds==="number"&&Number.isFinite(timing.seconds)&&timing.seconds>=0,"actual finite elapsed timing");
 return{schema:"heptatorch.where1524.fixed60-complete-pure-actual-verification.v1",status:"PASS_COMPLETE_ACTUAL_PURE_REPORTS_AND_EVIDENCE_INDEX",job_id:H.job_id,exit_code:0,stdout:hv.stream_pins.stdout,stderr:hv.stream_pins.stderr,original_H_pages:hv.original_pages,progress_rows:59,original_native_read_result_records:input.records.length,original_read_operation_transport_SDK_records:operations.reduce((n,o)=>n+o.records.length,0),original_direct_read_SDK_records:input.records.length-operations.length,original_errors_preserved:errors,whole_physical_outputs:bodyPins,current_binary_pages:pageCount,current_binary_bytes:readBytes,previous_complete_body_bytes_bound_by_fresh_info:knownBytes,exact_native_files:1482,native_catalog_members:1480,all_evidence_files:1485,fresh_original_inputs:3349,reference_cases:60,numerical_successes:57,broadcast_refusals:2,reference_only_indices:[40],native_children_replayed:60,frames:1888,owner_observations:5389,owner_objects:1111,native_snapshot_comparisons:2469,reference_snapshot_count:2007,whole_counts_dictionary:expected.counts,whole_original_report_reconstructed:true,new_native_Torch_subprocess_or_HIA_execution:false,original_failed16d87_preserved:true};
}