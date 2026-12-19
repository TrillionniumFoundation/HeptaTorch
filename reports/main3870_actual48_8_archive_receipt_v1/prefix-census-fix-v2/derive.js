function deriveMain3870Original840PrefixFix(oldExecutionRaw,oldExecutorRaw,diagnosticRaw,originalEntryRaw,U,Git){
 "use strict";
 function need(ok,label){if(!ok)throw Error("fixed840 exact BOM source derivation: "+label);}
 function json(x){return JSON.stringify(x,null,2)+"\n";}
 function canon(x){if(x===null||typeof x!=="object")return JSON.stringify(x);if(Array.isArray(x))return "["+x.map(canon).join(",")+"]";return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";}
 function pin(raw){return {blob_sha:Git.gitBlob(U.utf8(raw)),...U.identity(raw)};}
 function bound(raw,bytes,sha,label){const got=U.identity(raw);need(typeof raw==="string"&&got.bytes===bytes&&got.sha256===sha,"whole immutable "+label);}
 function edit(raw,before,after,label){const at=raw.indexOf(before);need(at>=0&&raw.indexOf(before,at+before.length)<0,"unique complete beforeimage "+label);const next=raw.slice(0,at)+after+raw.slice(at+before.length);need(next.slice(at,at+after.length)===after&&next.slice(0,at)+before+next.slice(at+after.length)===raw,"coordinate reverse "+label);need(next.split(after).length===2&&next.replace(after,before)===raw,"global reverse "+label);return {raw:next,ledger:{label,character_offset:at,before,after,complete_before_source:raw,complete_after_source:next,before_identity:pin(raw),after_identity:pin(next)}};}
 bound(oldExecutionRaw,1014363,"60d10a15f43c53c2bf685541c2dcb729cad374e1dce7928aaf0050cff9c4134f","old execution inputs");
 bound(oldExecutorRaw,20804,"e8cadf6bc2bd16d14eee461ebfccf171fd10087ce1f6ea7bd8bcdbdd9d3857ef","old executor");
 bound(diagnosticRaw,18703,"9cdd658e7535728d45c049994a027868d1a4b2fb17937c1c2d273be81a10b7b9","complete actual prefix diagnostic");
 bound(originalEntryRaw,1048,"1b7c928cf63cb63e4ff2f222bd44b0fcc0589ebcde15a8466f43e3718d3cf309","unchanged actual entry");
 const oldInput=JSON.parse(oldExecutionRaw),oldBundle=JSON.parse(oldInput.complete_source_bundle.raw),oldProfile=oldBundle.complete_profile,diag=JSON.parse(diagnosticRaw);
 need(json(oldInput)===oldExecutionRaw&&json(oldBundle)===oldInput.complete_source_bundle.raw,"original full JSON serialization preserved");
 need(diag.status==="PASS_EXACT_ORIGINAL_NINE_LOG_PREFIX_MAPPING_ONLY"&&diag.complete_nine_log_census.length===9&&diag.original_compressed_stream_decoder_calls===0,"fixed actual pre-inflate refusal boundary");
 need(canon(diag.complete_old_payload_BOM_rows)===canon(oldProfile.exact_BOM_prefix_rows),"both original payload BOM records unchanged");
 need(oldProfile.exact_initial_BOM_prefix_rows===undefined,"parent has no initial-line census");
 const initial=diag.complete_nine_log_census.map((row,i)=>{
  const log=oldProfile.logs[i];need(row.job_name===log.job_name&&row.job_id===log.job_id&&canon(row.whole_log)===canon(log.whole_log),"each full original log tuple");
  const first=row.actual[0];need(first.line===1&&first.length===63&&first.character_offset===0&&first.ends_with_CR===false,"exact leading line and character extent");
  need(row.complete_original_first_line.startsWith(first.prefix)&&row.complete_original_first_line.length===first.length&&canon(U.identity(row.complete_original_first_line))===canon(row.first_line_UTF8_identity),"complete original first-line body");
  need(row.actual.length===(row.job_name==="window (0)"?3:1),"all and only actual original BOM rows");
  return {job_name:row.job_name,job_id:row.job_id,whole_log:row.whole_log,line:first.line,prefix:first.prefix,length:first.length};
 });
 const profile={...oldProfile,exact_initial_BOM_prefix_rows:initial};
 const restoredProfile={...profile};delete restoredProfile.exact_initial_BOM_prefix_rows;
 need(canon(restoredProfile)===canon(oldProfile),"complete original profile reverse by removing only new exact table");
 const before='  const expected=row.job_name==="window (0)"?fixed.exact_BOM_prefix_rows.map(x=>({line:x.line,prefix:x.prefix,length:x.length})):[];';
 const after='  const initial=fixed.exact_initial_BOM_prefix_rows.filter(x=>x.job_name===row.job_name&&x.job_id===row.job_id);\n  need(initial.length===1,"one exact original first-line BOM row for this fixed job");equal(initial[0].whole_log,row.whole_log,"first-line BOM row binds the entire original log");\n  const expected=[...initial.map(x=>({line:x.line,prefix:x.prefix,length:x.length})),...(row.job_name==="window (0)"?fixed.exact_BOM_prefix_rows.map(x=>({line:x.line,prefix:x.prefix,length:x.length})):[])];';
 const support=edit(oldInput.complete_sources.support.raw,before,after,"one exact expected-prefix census expression");
 const exec=edit(oldExecutorRaw,' const NS="reports/main3870_actual48_8_archive_receipt_v1/actual-50504367476-host-v1",KEY="wide3870-original840-v1:"+NS+"/";',' const NS="reports/main3870_actual48_8_archive_receipt_v1/actual-50504367476-host-v2",KEY="wide3870-original840-v2:"+NS+"/";',"separate explicit attempt2 output and session namespaces");
 const bundle={...oldBundle,complete_profile:profile},bundleRaw=json(bundle);
 const inputs={...oldInput,output_namespace:"reports/main3870_actual48_8_archive_receipt_v1/actual-50504367476-host-v2",complete_sources:{...oldInput.complete_sources,support:{...oldInput.complete_sources.support,pin:pin(support.raw),raw:support.raw}},complete_source_bundle:{...oldInput.complete_source_bundle,pin:pin(bundleRaw),raw:bundleRaw}};
 const restoredBundle={...bundle,complete_profile:oldProfile};need(json(restoredBundle)===oldInput.complete_source_bundle.raw,"whole embedded source-bundle reverse");
 const restoredInputs={...inputs,output_namespace:oldInput.output_namespace,complete_sources:oldInput.complete_sources,complete_source_bundle:oldInput.complete_source_bundle};need(json(restoredInputs)===oldExecutionRaw,"whole execution input reverse");
 for(const row of diag.complete_nine_log_census){const expected=[...initial.filter(x=>x.job_id===row.job_id).map(({line,prefix,length})=>({line,prefix,length})),...(row.job_name==="window (0)"?oldProfile.exact_BOM_prefix_rows.map(({line,prefix,length})=>({line,prefix,length})):[])];need(canon(expected)===canon(row.actual.map(({line,prefix,length})=>({line,prefix,length}))),"corrected exact observed census "+row.job_name);}
 const files={"profile.json":json(profile),"source-inputs.json":bundleRaw,"source-support.js":support.raw,"receive.js":oldInput.complete_sources.receiver.raw,"read-original-file.js":oldInput.complete_sources.stored_reader.raw,"execute.js":exec.raw,"execution-inputs.json":json(inputs),"execute-actual.js":originalEntryRaw};
 const lock={schema:"heptatorch.main3870.original840.prefix-corrected-source-lock.v1",namespace:"tools/main3870_original840_host_v2",files:Object.fromEntries(Object.entries(files).map(([name,raw])=>[name,pin(raw)])),original_failure:diag.actual_failure,original_receiving_run_failure_preserved:true,actual_second_attempt_executed:false};
 files["source-lock.json"]=json(lock);
 const proof={schema:"heptatorch.main3870.original840.complete-prefix-source-derivation.v1",status:"PASS_EXACT_PREFIX_SOURCE_AND_ATTEMPT_NAMESPACE_DERIVATION_ONLY",complete_code_edits:[support.ledger,exec.ledger],complete_added_initial_prefix_table:initial,complete_original_payload_prefix_table:oldProfile.exact_BOM_prefix_rows,complete_before_profile:oldProfile,complete_after_profile:profile,complete_profile_removal_reverse:true,complete_source_bundle_reverse:true,complete_execution_input_reverse:true,complete_unmodified_source_raws:{receiver:oldInput.complete_sources.receiver.raw,stored_reader:oldInput.complete_sources.stored_reader.raw,actual_entry:originalEntryRaw},complete_unchanged_dependency_pins:oldProfile.dependencies,complete_unchanged_limits:oldProfile.unchanged_limits,complete_unchanged_original_log_pins:oldProfile.logs,original_runtime_failure:diag.actual_failure,original_receiver_calls:1,original_callbacks:1,original_compressed_stream_decodes:0,actual_second_attempt_executed:false,optional_controls_executed:0,all_original_payloads_unchanged:true,all_original_application_failure_records_unchanged:true};
 return {files,proof};
}
