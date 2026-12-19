function composeBaselineCdfaReceiver(input,U) {
 const need=(x,m)=>{if(!x)throw Error("baseline source composition: "+m)};
 const id=s=>U.identity(s);const rows=[],files={...input.complete_fixed_files};
 const ns=input.namespace,oldNS="tools/public_dtype_child_failure_phase75_receive_v1";
 const contract=JSON.parse(JSON.stringify(input.contract));
 contract.complete_fixed_inputs=Object.fromEntries(Object.entries(files).map(([name,raw])=>[ns+"/"+name,id(raw)]));
 const contractRaw=JSON.stringify(contract,null,2)+"\n";
 files["contract.json"]=contractRaw;
 const parent=input.complete_parent_receiver;
 const fnNames=[...parent.matchAll(/^def (\w+)\(/gm)].map(x=>x[1]);
 function body(raw,name) {const m=new RegExp("^def "+name+"\\(","m").exec(raw);need(m,"missing whole function "+name);const rest=raw.slice(m.index);const n=/\n(?:def |if __name__ ==)/.exec(rest);return n?rest.slice(0,n.index+1):rest;}
 let source=parent;
 function replace(before,after,label) {
   const offset=source.indexOf(before);
   need(offset>=0&&source.indexOf(before,offset+1)<0,"exact unique edit "+label);
   const original=source;source=source.slice(0,offset)+after+source.slice(offset+before.length);
   need(source.slice(0,offset)+before+source.slice(offset+after.length)===original,"inverse "+label);
   rows.push({ordinal:rows.length,label,offset,before,after,before_identity:id(before),after_identity:id(after)});
 }
 replace('"""Receive fixed phase75 dtype failure bytes; original77 refusal and deferred journals remain."""',
         '"""Receive only the fixed cdfa baseline failure originals; execute no archived code."""',"scope docstring");
 replace("import sys\n","import sys\nimport tarfile\n","standard-library raw TAR preliminary selector");
 for(const name of ["selected_names","phase_scope","selected_phase_names","save_manifest_reference","historical_member","process_diagnostic"])
   replace(body(source,name),"","remove source-bound phase75-only "+name);
 const oldArchive=body(source,"receive_archive");
 replace(oldArchive,input.complete_new_functions+"\n","exact baseline full TAR and observation-derived selection");
 let official=body(source,"official");
 official=official.replace('prefix + "/jobs?filter=latest&per_page=100"','prefix + "/attempts/" + str(fixed["attempt"]) + "/jobs?per_page=100"');
 official=official.replace('"the original step28 process-owner refusal remains a failure"','"the original step44 baseline refusal remains a failure"');
 official=official.replace('need(artifacts["total_count"] == len(artifacts["artifacts"]) == 1,\n         "the complete original one-artifact list")\n    artifact = artifacts["artifacts"][0]',
   'need(artifacts["total_count"] == len(artifacts["artifacts"]) == 2\n         and [item["id"] for item in artifacts["artifacts"]] == fixed["complete_original_artifact_ids"],\n         "both complete original artifacts, including the excluded build-only artifact")\n    candidates = [item for item in artifacts["artifacts"] if item["id"] == contract["artifact_id"]]\n    need(len(candidates) == 1, "only the exact original dtype artifact contains this baseline")\n    artifact = candidates[0]');
 need(official.includes('need(artifacts["total_count"] == len(artifacts["artifacts"]) == 2') && official.includes('artifact = candidates[0]') && !official.includes('the complete original one-artifact list'),"actual generated official two-artifact population edit applied");
 official=official.replace('and job == frozen[1]["jobs"][0] and artifact == frozen[2]["artifacts"][0],',
   'and job == frozen[1]["jobs"][0] and artifacts == frozen[2],');
 official=official.replace('binding = dict(run={key: run[key] for key in keys}, complete_job=job, complete_artifact=artifact)',
   'binding = dict(run={key: run[key] for key in keys}, complete_job=job,\n                   complete_artifact=artifact, complete_original_artifact_population=artifacts)');
 replace(body(source,"official"),official,"exact original failed attempt and both actual artifacts");
 let exp=body(source,"export_complete");
 exp=exp.replace('    need(not (output / "original-manifest.json").exists(),\n         "the complete original manifest uses its fixed prior byte reference and separate fresh cache")\n',"");
 exp=exp.replaceAll('        phase_scope=phase_scope(contract),\n',"");
 exp=exp.replaceAll('"dtype-child/','"tensor-baseline/');
 exp=exp.replaceAll('"complete-public-dtype-original-and-receiver-bytes"','"complete-public-tensor-baseline-original-and-receiver-bytes"');
 exp=exp.replaceAll('"complete-public-dtype-child-inventory"','"complete-public-tensor-baseline-inventory"');
 exp=exp.replace('status="COMPLETE_PHASE75_FAILURE_BYTES_EXPORTED_ORIGINAL77_INCOMPLETE"','status="COMPLETE_ORIGINAL_BASELINE_FAILURE_BYTES_EXPORTED"');
 exp=exp.replaceAll("public_dtype_qualified=False","public_tensor_qualified=False");
 replace(body(source,"export_complete"),exp,"same bounded exporter plus complete first manifest");
 let run=body(source,"run");
 run=run.replace('diagnostic = process_diagnostic(D, contract, manifest, members, output)',
                 'diagnostic = baseline_diagnostic(D, contract, manifest, members, output)');
 run=run.replaceAll('            phase_scope=phase_scope(contract),\n',"").replaceAll('        phase_scope=phase_scope(contract),\n',"");
 run=run.replace('status="COMPLETE_PHASE75_BYTES_READY_FOR_BOUNDED_EXPORT_ORIGINAL77_INCOMPLETE"','status="COMPLETE_ORIGINAL_BASELINE_BYTES_READY_FOR_BOUNDED_EXPORT"');
 run=run.replace('diagnostic["complete_original_status"]','diagnostic["original_application_status"]');
 run=run.replaceAll("public_dtype_qualified=False","public_tensor_qualified=False");
 run=run.replace('status="PASS_EXACT_PHASE75_DTYPE_FAILURE_BYTE_RECEIPT_ONLY"','status="PASS_EXACT_C D F A_BASELINE_FAILURE_BYTE_RECEIPT_ONLY"'.replace("C D F A","CDFA"));
 replace(body(source,"run"),run,"receive original baseline without executing archived readers");
 for(const token of [...new Set(source.match(/heptatorch\.public\.dtype-child-failure(?:-phase75)?[a-zA-Z0-9.-]*/g)??[])]) {
   const next=token.replace("dtype-child-failure-phase75","tensor-baseline-cdfa").replace("dtype-child-failure","tensor-baseline-cdfa");
   if(next!==token){for(let at=source.indexOf(token);at>=0;at=source.indexOf(token)){const before=source;source=source.slice(0,at)+next+source.slice(at+token.length);rows.push({ordinal:rows.length,label:"independent diagnostic schema",offset:at,before:token,after:next,before_identity:id(token),after_identity:id(next)});need(source.slice(0,at)+token+source.slice(at+next.length)===before,"schema inverse");}}
 }
 while(source.includes(oldNS)) {
   const at=source.indexOf(oldNS),before=source;source=source.slice(0,at)+ns+source.slice(at+oldNS.length);
   rows.push({ordinal:rows.length,label:"isolated source namespace",offset:at,before:oldNS,after:ns,before_identity:id(oldNS),after_identity:id(ns)});
   need(source.slice(0,at)+oldNS+source.slice(at+ns.length)===before,"namespace inverse");
 }
 const oldPin=/^CONTRACT_SHA256 = "[a-f0-9]{64}"$/m.exec(source);need(oldPin,"whole old contract pin");
 replace(oldPin[0],'CONTRACT_SHA256 = "'+id(contractRaw).sha256+'"',"complete new fixed contract pin");
 let reverse=source;
 for(const row of [...rows].reverse()){need(reverse.slice(row.offset,row.offset+row.after.length)===row.after,"coordinate after "+row.ordinal);reverse=reverse.slice(0,row.offset)+row.before+reverse.slice(row.offset+row.after.length);}
 need(reverse===parent,"entire parent receiver recovered without any changed original helper");
 let forward=parent;
 for(const row of rows){need(forward.slice(row.offset,row.offset+row.before.length)===row.before,"coordinate before "+row.ordinal);forward=forward.slice(0,row.offset)+row.after+forward.slice(row.offset+row.before.length);}
 need(forward===source,"entire new receiver recreated");
 for(const name of ["identity","physical","stable","stable_digest","write_raw","save","frozen_module","main"])need(body(source,name)===body(parent,name),"complete unchanged helper "+name);
 need(!/phase_scope\(|selected_phase_names\(|process_diagnostic\(|save_manifest_reference\(/.test(source),"no old phase75-only calls");
 need(source.includes('maximum_encoded_characters')&&contract.limits.maximum_encoded_characters===4194304,"unchanged original inline cap");
 need(source.includes('original_failure_reclassified=False')&&contract.scope.original_runtime_or_session_modified===false,"failure and Runtime preserved");
 files["receive.py"]=source;
 return {schema:"heptatorch.public.tensor-baseline-cdfa.producer-composition.v1",status:"SOURCE_ONLY_COMPLETE_FIXED_SELECTOR",
   complete_files:files,complete_contract:contract,complete_edits:rows,parent_receiver:id(parent),new_receiver:id(source),
   complete_forward_equal:true,complete_coordinate_inverse_equal:true,
   unchanged_original_helpers:["identity","physical","stable","stable_digest","write_raw","save","frozen_module","main"],
   complete_original_D_Z_copied_unchanged:true,archived_code_executed:false,Python_executed:false,
   archive_received:false,original_native_reexecuted:false,qualification:"HOLD"};
}