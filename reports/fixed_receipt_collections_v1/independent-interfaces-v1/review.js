function reviewFixedCollectionSourceInterfaces(input,U){
"use strict";
const checks=[],profiles=[];
const need=(x,label)=>{checks.push({label,pass:x===true});if(x!==true)throw Error("collection peer: "+label);};
const norm=x=>x&&typeof x==="object"?Array.isArray(x)?x.map(norm):Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])])):x;
const eq=(a,b,label)=>need(JSON.stringify(norm(a))===JSON.stringify(norm(b)),label);
const pin=(raw,p,label)=>eq(U.identity(raw),{bytes:p.bytes,sha256:p.sha256},label+" whole bytes/SHA");
const has=(raw,x,label)=>need(raw.includes(x),label);
function body(raw,name){const m=new RegExp("^def "+name+"\\(","m").exec(raw);need(!!m,"full Python function "+name);const tail=raw.slice(m.index),next=/\n(?=def |if __name__ ==)/.exec(tail);return next?tail.slice(0,next.index+1):tail;}
function kwargs(raw,marker){
 need(raw.split(marker).length===2,"one exact source dict "+marker);
 let p=raw.indexOf(marker)+marker.length,start=p,quote="",escape=false,depth=0,parts=[];
 for(;p<raw.length;p++){const c=raw[p];
  if(quote){if(escape)escape=false;else if(c==="\\")escape=true;else if(c===quote)quote="";continue;}
  if(c==='"'||c==="'"){quote=c;continue;}
  if(c==="("||c==="["||c==="{"){depth++;continue;}
  if(c===")"||c==="]"||c==="}"){if(c===")"&&depth===0){parts.push(raw.slice(start,p));break;}depth--;need(depth>=0,"balanced full dict delimiters");continue;}
  if(c===","&&depth===0){parts.push(raw.slice(start,p));start=p+1;}
 }
 need(p<raw.length&&!quote&&depth===0,"complete source dictionary consumed");
 const out={};for(const rawPart of parts){const s=rawPart.trim();if(!s)continue;const m=/^([A-Za-z_]\w*)\s*=\s*([\s\S]+)$/.exec(s);need(!!m&&!Object.hasOwn(out,m[1]),"unique whole keyword entry "+s.slice(0,55));out[m[1]]=m[2].trim();}
 return out;
}
function fixed(expr,C,S){
 if(expr==="True")return true;if(expr==="False")return false;if(expr==="None")return null;
 if(/^(?:0|[1-9][0-9]*)$/.test(expr))return Number(expr);
 if(/^"(?:[^"\\]|\\.)*"$/.test(expr))return JSON.parse(expr);
 if(expr.startsWith("SCHEMA+"))return S+fixed(expr.slice(7),C,S);
 if(expr.startsWith("contract")){let p=8,v=C;const re=/\[(?:"([^"]+)"|([0-9]+))\]/g;re.lastIndex=p;while(p<expr.length){const m=re.exec(expr);if(!m||m.index!==p)throw Error("nonconstant source path "+expr);v=v[m[1]===undefined?Number(m[2]):m[1]];p=re.lastIndex;}return v;}
 throw Error("unhandled fixed source expression "+expr);
}
function bindConstantDict(source,marker,expected,dynamic,C,S,label){
 const map=kwargs(source,marker);eq(Object.keys(map).sort(),[...Object.keys(expected),...dynamic].sort(),label+" complete writer/host exact keys");
 for(const[k,v]of Object.entries(expected))eq(fixed(map[k],C,S),v,label+" fixed writer value "+k);
 return map;
}
const I=input.complete_intake,O=input.complete_official;
pin(I,input.origins.intake,"complete collection intake");pin(O,input.origins.official,"complete official reader");
for(const x of [
'fields(collectionOrigin,["blob_sha","bytes","sha256"]',
'collectionOrigin.bytes<=C.limits.maximum_index_bytes',
'exact(collectionRaw,{bytes:collectionOrigin.bytes,sha256:collectionOrigin.sha256},collectionOrigin.blob_sha',
'fields(admission,["relay_run","relay_attempt","relay_head","relay_job_key","source_lock","workflow"]',
'Git.gitBlob(bytes)===blob',
'F.complete_transport_indexes.length===2',
'complete_collection_index_bytes:t===1?collectionOrigin.bytes:0',
'const amount=total+rec.identity.bytes+(t===1?collectionOrigin.bytes:0)',
'amount<=C.limits.maximum_total_payload_text_bytes',
'copied===W.zip.bytes&&same(id(zip),W.zip)',
'r.index===expected.index&&r.start===expected.start&&r.end===expected.end',
'bytes.length===4*Math.ceil(part.raw_identity.bytes/3)',
'codec.decodeBase64(raw)',
'same(id(decoded),part.raw_identity)',
'original_member_physical_is_historical_only===true',
'original_single32MiB_transport_passed:false',
'original_receipt_failure_reclassified:false',
'qualification:"HOLD_INDEPENDENT_ZIP_AND_APPLICATION_ADMISSION"'
])has(I,x,"intake exact bounded gate "+x);
for(const x of [
'run.id===C.receipt_run&&run.run_attempt===1&&run.head_sha===C.receipt_head',
'run.head_branch===C.receipt_branch&&run.workflow_id===C.receipt_workflow_id',
'run.repository.id===C.repository_id&&run.repository.full_name===C.repository',
'run.status==="completed"&&run.conclusion===C.receipt_run_conclusion',
'list.total_count===list[key].length&&list.total_count<=C.limits.maximum_official_rows',
'new Set(list[key].map(x=>x.id)).size===list[key].length',
'same(job,W.complete_fixed_job)&&same(artifact,W.complete_fixed_artifact)',
'artifact.expired===false&&artifact.size_in_bytes===W.zip.bytes&&artifact.digest==="sha256:"+W.zip.sha256',
'same(observations.before,observations.after)',
'same(custody,expected)'
])has(O,x,"official full metadata binding "+x);
for(const name of ["window2","bool0"]){
 const e=input.profiles[name];pin(e.complete_profile,e.profile_origin,"entire fixed profile "+name);
 const P=JSON.parse(e.complete_profile),C=JSON.parse(e.complete_sources["relay-contract.json"]),L=JSON.parse(e.complete_sources["source-lock.json"]),D=e.complete_sources["relay.py"],W=e.complete_sources["workflow.yml"],R=C.windows[0];
 need(P.profile_id===name&&P.schema==="heptatorch.fixed-receipt-collection.host-profile.v1","one fixed profile "+name);
 eq(C,P.complete_relay_contract,"whole original relay contract "+name);eq(L,P.complete_relay_source_lock,"whole original relay lock "+name);
 for(const[k,raw]of Object.entries(e.complete_sources))pin(raw,P.source_pins[k],"whole fixed writer file "+name+"/"+k);
 need(C.windows.length===1&&C.transport_partitions.length===2,"one exact receipt/two independent transports "+name);
 eq(P.whole_ZIP,R.zip,"whole original binary fixed pin "+name);
 eq(C.limits,{maximum_receipt_member_bytes:67108864,maximum_combined_expanded_bytes:402653184,maximum_total_payload_text_bytes:33554432,raw_zip_part_bytes:675000,maximum_base64_part_characters:900000,maximum_index_bytes:900000,maximum_official_json_bytes:33554432,maximum_official_rows:100},"all source transport limits unchanged "+name);
 const n=name==="window2"?52:46,each=name==="window2"?26:23,members=name==="window2"?789:209;
 need(P.complete_raw_ZIP_parts.length===n&&P.complete_expected_paths.length===members,"complete fixed parts and all members "+name);
 need(new Set(P.complete_expected_paths).size===members&&P.complete_expected_paths.every(p=>typeof p==="string"&&p.length&&!p.startsWith("/")&&!p.split("/").includes("..")&&!p.includes("\\")),"unique complete safe member paths "+name);
 let at=0,chars=0;const partNames=[];
 for(let k=0;k<n;k++){const p=P.complete_raw_ZIP_parts[k],end=Math.min(at+675000,R.zip.bytes);
  eq(p,{index:k,start:at,end,payload:"window-"+R.index+"/zip-part-"+String(k).padStart(4,"0")+".b64",base64_bytes:4*Math.ceil((end-at)/3)},"entire source-derived part geometry "+name+"/"+k);
  need(p.base64_bytes<=900000,"bounded canonical text "+name+"/"+k);at=end;chars+=p.base64_bytes;partNames.push(p.payload);
 }
 need(at===R.zip.bytes,"all ZIP bytes exactly once "+name);
 eq(P.complete_collection_constant_fields.complete_original_ZIP_base64_characters,chars,"whole ZIP encoded text census "+name);
 need(chars>33554432&&P.complete_collection_constant_fields.original_single32MiB_transport_passed===false,"no inherited single32MiB pass "+name);
 const allNames=[];
 for(let t=0;t<2;t++){const q=P.complete_partition_payload_plans[t],spec=C.transport_partitions[t],parts=P.complete_raw_ZIP_parts.slice(t*each,(t+1)*each);
  eq(q.spec,spec,"whole partition specification "+name+"/"+t);
  eq(q.raw_part_ordinals,parts.map(x=>x.index),"whole partition raw ordinals "+name+"/"+t);
  eq(q.payload_names,(t===0?P.complete_metadata_payload_order:[]).concat(parts.map(x=>x.payload)),"all source metadata and parts exact order "+name+"/"+t);
  need(spec.index===t&&spec.first_raw_zip_part===t*each&&spec.end_raw_zip_part===(t+1)*each&&spec.raw_start===parts[0].start&&spec.raw_end===parts.at(-1).end&&spec.base64_zip_characters===parts.reduce((s,p)=>s+p.base64_bytes,0),"fixed disjoint partition geometry "+name+"/"+t);
  need(spec.includes_final_collection_index===(t===1)&&spec.includes_complete_original_inventory_and_diagnostic===(t===0),"all indexes explicitly budgeted "+name+"/"+t);allNames.push(...q.payload_names);
 }
 need(new Set(allNames).size===allNames.length&&allNames.length===n+P.complete_metadata_payload_order.length,"no missing or duplicated full payload "+name);
 const publish=body(D,"publish_payloads"),receive=body(D,"receive_fixed_receipts"),source=body(D,"source_admission"),official=body(D,"official");
 bindConstantDict(publish,"index=dict(",P.complete_partition_constant_fields,["current_context","complete_executing_source_lock","complete_executing_workflow","transport_partition","complete_receipt","complete_payloads","complete_payload_count","complete_receipt_expanded_bytes","payload_text_bytes_excluding_indexes"],C,P.source_schema,"complete partition source schema "+name);
 bindConstantDict(publish,"collection=dict(",P.complete_collection_constant_fields,["complete_executing_source_lock","complete_executing_workflow","current_context","complete_transport_indexes","complete_combined_receipt_expanded_bytes"],C,P.source_schema,"complete collection source schema "+name);
 const receipt=kwargs(receive,"receipt=dict(");
 const special=name==="bool0"?["original_global_export_failure_preserved","original_window1_received"]:["original_receipt_failure_preserved"];
 const receiptKeys=["window_index","artifact_id","job_id","whole_ZIP","original_download_physical_before","original_download_physical_after","complete_parts","complete_member_count","complete_expanded_bytes","complete_original_metadata","original_inventory_proof","original_member_physical_is_historical_only","qualification",...special];
 eq(Object.keys(receipt).sort(),receiptKeys.sort(),"complete receipt fields equal host exact schema "+name);
 eq(fixed(receipt.window_index,C,P.source_schema),R.index,"receipt index source "+name);
 eq(fixed(receipt.complete_member_count,C,P.source_schema),members,"all complete members source "+name);
 need(receipt.original_download_physical_before==="physical"&&receipt.original_download_physical_after==="physical"&&receipt.original_inventory_proof==="proof"&&receipt.complete_original_metadata==="refs","whole physical/inventory original objects passed "+name);
 const payload=kwargs(body(D,"prepare_payload"),"return dict(");
 eq(Object.keys(payload).sort(),["name","blob_sha","identity","encoding","meaning","current_payload_physical"].sort(),"complete payload source/host fields "+name);
 const sourceMap=kwargs(source,"proof=dict(");
 eq(Object.keys(sourceMap).sort(),["schema","status","complete_sources","source_lock","complete_current_workflow","actual_context","original_ZIP_reader_unchanged","original_downloader_unchanged","archived_code_executed","native_executed","Torch_executed","qualification"].sort(),"complete source-admission fields "+name);
 for(const [key,val]of [["schema",P.source_schema+".source-admission.v1"],["status","PASS_COMPLETE_RELAY_SOURCE_ONLY"],["original_ZIP_reader_unchanged",true],["original_downloader_unchanged",true],["archived_code_executed",false],["native_executed",false],["Torch_executed",false],["qualification","HOLD"]])eq(fixed(sourceMap[key],C,P.source_schema),val,"source-admission value "+name+"/"+key);
 for(const needle of ['fact={k:str(getattr(a,k)) for k in PHYSICAL}','len(raw)==a.st_size','if expected is not None:'])has(body(D,"stable"),needle,"writer actual decimal physical "+name);
 for(const needle of ['"identity","physical"','BigInt(p.st_size)===BigInt(bytes)','p.st_nlink==="1"','(BigInt(p.st_mode)&61440n)===32768n'])has(I,needle,"consumer original physical representation "+name);
 for(const needle of ['amount=p["index"]["payload_text_bytes_excluding_indexes"]+len(p["raw"])+(len(collection_raw) if number==1 else 0)','amount<=contract["limits"]["maximum_total_payload_text_bytes"]','source_finish(contract,source_records,extra)','whole original ZIP remains unchanged after both payload/index readbacks and before final collection','return collection,final,budget_rows'])has(publish,needle,"writer complete payload/index custody "+name);
 for(const needle of ['before=official(D,contract,token,output/"official/before")','after=official(D,contract,token,output/"official/after")','need(before==after','original_member_physical_is_historical_only=True'])has(receive,needle,"original before-after record retained "+name);
 for(const needle of ['job==window["complete_fixed_job"] and artifact==window["complete_fixed_artifact"]','selected[str(window["index"])]=dict(job=job,artifact=artifact)','("id","run_attempt","head_sha","head_branch","workflow_id","path","event")'])has(official,needle,"writer complete selected objects/run keys "+name);
 const custody=kwargs(receive,"custody=dict(");
 const commonCustody=["schema","before","after","selected_complete_objects_unchanged","whole_before_after_run_jobs_artifacts_preserved"];
 const extra=name==="window2"?["original_failed_window2_job_preserved","original_failed_parent_run_preserved","original_successful_application_run_not_reclassified"]:["original_successful_Bool0_job_preserved","original_successful_parent_run_preserved","original_global_export_failure_reclassified","original_dedicated_job_log_received"];
 eq(Object.keys(custody).sort(),commonCustody.concat(extra).sort(),"whole original custody exact schema "+name);
 for(const key of extra){has(O,key+":","official host binds writer custody "+name+"/"+key);}
 if(name==="window2"){need(R.complete_fixed_job.conclusion==="failure"&&C.receipt_run_conclusion==="failure","fixed original parent/window2 failures retained");eq(R.complete_fixed_job.steps.filter(x=>x.conclusion==="failure").map(x=>x.number),[4],"real failed original ordinal4");}
 else{need(R.complete_fixed_job.conclusion==="success"&&C.receipt_run_conclusion==="success","fixed original Bool0 success distinct from earlier export failure");need(P.complete_collection_constant_fields.original_window1_received===false,"Bool window1 not included");}
 need(R.complete_fixed_artifact.id===R.artifact_id&&R.complete_fixed_artifact.size_in_bytes===R.zip.bytes&&R.complete_fixed_artifact.digest==="sha256:"+R.zip.sha256,"complete immutable original artifact identity "+name);
 has(W,"--source-lock-sha256 "+P.source_pins["source-lock.json"].sha256,"actual workflow invokes exact source lock "+name);
 profiles.push({name,profile:e.profile_origin,original_run:C.receipt_run,original_head:C.receipt_head,original_job:R.job_id,original_artifact:R.artifact_id,whole_ZIP:R.zip,whole_member_count:members,raw_parts:n,raw_part_bytes:675000,metadata_payloads:P.complete_metadata_payload_order.length,payloads:allNames.length,partitions:P.complete_partition_payload_plans.map(q=>({spec:q.spec,payload_count:q.payload_names.length})),original_single32MiB_pass:false,source_pins:P.source_pins});
}
return{schema:"heptatorch.fixed-receipt-collection.finite-interface-peer.v1",status:"PASS_FINITE_COLLECTION_AND_OFFICIAL_SOURCE_INTERFACES",checks:checks.length,complete_checks:checks,complete_profiles:profiles,complete_subject_origins:input.origins,subject_publication:input.subject_publication,boundaries:{actual_collection_received:false,actual_ZIP_decoded:false,Python_or_native_or_archive_code_executed:false,old_generic_controls_reexecuted:false,original_failure_conclusions_preserved:true,intake_requires_independently_admitted_current_relay_context:true,official_reader_scope:"Complete original receipt run/job/artifact before/after records, not a substitute for current relay-run admission",ZIP_structure_member_bodies_and_application_semantics_remain_separate:true,qualification:"SOURCE_ONLY_PENDING_ACTUAL_COLLECTION"}};
}