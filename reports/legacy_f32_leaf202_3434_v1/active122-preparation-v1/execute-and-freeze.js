const packet=load("legacy202:active122-input"),source=load("legacy202:active122-complete-source"),U=new Function(packet.complete_identity_utility)();
if(load("legacy202:active122-actual-run-start"))throw Error("Existing execution record forbids duplicate HIA invocation");
const started=new Date().toISOString();store("legacy202:active122-actual-run-start",{started,input:load("legacy202:active122-input-locator"),source:U.identity(source),status:"EXECUTING_ORDINARY122_WITH12_READONLY_ACTIVE_BINDING_COMMANDS"});
let report;
try {
 const execute=new Function("return ("+packet.complete_executor+"\n)")();
 report=execute({packet,complete_source:source,onProgress:p=>{const row={...p,at:new Date().toISOString()};store("legacy202:active122-actual-progress",row);notify(row);}});
} catch(e) {
 report={schema:"heptatorch.legacy2023434.executor-exception.v1",status:"FAIL_ORIGINAL_EXECUTOR_EXCEPTION",input:load("legacy202:active122-input-locator"),source:U.identity(source),error:{name:e.name,message:e.message,stack:e.stack},HIA_execution_extent:"requires inspection of executor exception",new_native_executed:false};
}
const completed=new Date().toISOString();store("legacy202:active122-actual-report",report);store("legacy202:active122-actual-run-end",{started,completed,status:report.status});
const raw=JSON.stringify(report,null,2)+"\n",whole=U.identity(raw);store("legacy202:active122-actual-report-identity",whole);
notify({status:report.status,whole,stage:report.failed_stage,error:report.error,commands:report.public_source_histories?.length,entries:report.complete_original_entry_attempts?.length,states:Object.keys(report.complete_states||{}).length,captures:report.complete_tensor_observations?.length});
const parts=[];for(let start=0;start<raw.length;start+=2800000){
 const content=raw.slice(start,start+2800000),id=U.identity(content);
 const c=await tools.mcp__codex_apps__github_create_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",content,encoding:"utf-8"});const blob=c.structuredContent?.sha;if(!blob)throw Error("freeze actual report "+JSON.stringify(c));
 const r=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:blob});if(r.structuredContent?.content!==content)throw Error("whole actual report part readback");
 parts.push({part:parts.length,start,end:start+content.length,blob,...id,complete_readback:true});store("legacy202:active122-actual-report-parts",parts);
}
const index={schema:"heptatorch.legacy2023434.active122-actual-report-index.v1",status:report.status,started,completed,input:load("legacy202:active122-input-locator"),source:U.identity(source),source_index:{blob:"c93656438da858f44fb71cc407818cf5b6b782a1",bytes:2415,sha256:"b92803004e2f6c652584a658de80af3df4871b6dec8ef78c6579a121cd8b440f"},whole,parts,join:"part ordinal order without separator",counts:{public_commands:report.public_source_histories?.length??null,entry_trials:report.complete_original_entry_attempts?.length??null,complete_states:Object.keys(report.complete_states||{}).length,tensor_observations:report.complete_tensor_observations?.length??null},failed_stage:report.failed_stage??null,error:report.error??null,qualification:{original_ctor_and_normal_lifecycle_only:true,source_HIA_execution:report.scope?.actual_received_whole_HIA_source_model===true?"original full source case execution":"executor exception; extent requires inspection",native_executed:false,Torch_executed:false,original_failure_unchanged:true}};
const indexRaw=JSON.stringify(index,null,2)+"\n";
const c=await tools.mcp__codex_apps__github_create_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",content:indexRaw,encoding:"utf-8"});const blob=c.structuredContent?.sha;if(!blob)throw Error("freeze report index "+JSON.stringify(c));
const r=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:blob});if(r.structuredContent?.content!==indexRaw)throw Error("whole report index readback");
const locator={blob,...U.identity(indexRaw)};store("legacy202:active122-actual-report-index",index);store("legacy202:active122-actual-report-locator",locator);
store("legacy202:active122-complete-source",null);
text({index:locator,whole,status:report.status,counts:index.counts,failed_stage:index.failed_stage,error:index.error,parts,whole_source_released:true});