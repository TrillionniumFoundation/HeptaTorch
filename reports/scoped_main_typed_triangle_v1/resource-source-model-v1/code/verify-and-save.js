async function verify_and_save_resource_case(key) {
 const identity=new Function(load("fast"))().identity;
 if(typeof load("resource12Case:"+key)!=="string")await eval("("+load("resource12RestoreCase")+")")(key);
 const raw=load("resource12Case:"+key),r=JSON.parse(raw),index=JSON.parse(load("resource12Recipes")).findIndex(x=>x.index===r.recipe.index);
 const base=eval("("+load("resource12FiniteCaseVerifier")+")")(r,JSON.parse(load("resource12Recipes"))[index],identity);
 const phase=eval("("+load("resource12PhaseWireVerifier")+")")(r,base,identity);
 const report={schema:"heptatorch.scoped-main-typed-triangle.complete-resource-case-readback.v1",status:"PASS_COMPLETE_SAVED_SOURCE_CASE_READBACK_ONLY",source_report_manifest:{blob:load("resource12CaseManifestBlob:"+key),...identity(load("resource12CaseManifest:"+key))},source_report:identity(raw),verifiers:{complete_raw_state_wire:{blob:load("resource12FiniteCaseVerifierBlob"),...identity(load("resource12FiniteCaseVerifier"))},complete_phase_wire:{blob:load("resource12PhaseWireVerifierBlob"),...identity(load("resource12PhaseWireVerifier"))}},complete_raw_state_wire_result:base,complete_phase_wire_result:phase,scope:{source_record_readback_only:true,native:false,Torch:false,actual_RLIMIT:false}};
 const text=JSON.stringify(report)+"\n",made=await tools.mcp__codex_apps__github_create_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",content:text,encoding:"utf-8"}),blob=made.structuredContent?.sha;
 if(!blob)throw Error("case readback create");
 const back=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:blob});
 if(back.structuredContent?.content!==text)throw Error("case readback entire read failed");
 store("resource12FiniteCase:"+key,JSON.stringify(base));store("resource12PhaseWire:"+key,JSON.stringify(phase));store("resource12CaseReadback:"+key,text);store("resource12CaseReadbackBlob:"+key,blob);
 const summary={key,blob,...identity(text),source_report:report.source_report,frames:base.frames_including_initialize,counts:base.counts,complete_owner_accounting:base.complete_owner_accounting,status:report.status};notify(summary);return summary;
}