const packetRaw=load("legacyTableVM:inputRaw"),U=new Function(load("identityCode"))(),id=U.identity;
const requiredInput={bytes:268011,sha256:"c7ef172894765dbc6a9fe008b685d08645c88e707d7ee1c97a5af8bcbf110882"};
const require=(v,m)=>{if(!v)throw Error("normal99 actual driver: "+m);};
require(JSON.stringify(id(packetRaw))===JSON.stringify(requiredInput),"entire frozen execution input");
require(!load("legacyTableVM:actualStarted"),"single normal99 invocation; preserve any earlier start or failure");
const packet=JSON.parse(packetRaw),source=load("legacyTableVM:completeSource");
require(JSON.stringify(id(source))===JSON.stringify(packet.complete_source_index.source),"entire frozen3434 source");
const started=new Date().toISOString(),start={schema:"heptatorch.legacy202-variable-parent3434.normal99-start.v1",status:"STARTING_UNIQUE_NORMAL_PUBLIC_SOURCE_EXECUTION",started,execution_input:load("legacyTableVM:inputLocator"),source:id(source),driver:load("legacyTableVM:driverLocator"),expected_public_events:99,expected_boundaries:9,native_executed:false,Torch_executed:false};
store("legacyTableVM:actualStarted",start);
async function freeze(name,raw){
 const created=await tools.mcp__codex_apps__github_create_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",content:raw,encoding:"utf-8"}),blob=created.structuredContent?.sha;
 require(typeof blob==="string","freeze "+name);
 const read=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:blob});
 require(read.structuredContent?.content===raw,"complete readback "+name);
 return{name,blob,...id(raw),complete_remote_readback:true};
}
const startLocator=await freeze("normal99-start.json",JSON.stringify(start,null,2)+"\n");
store("legacyTableVM:actualStartLocator",startLocator);notify({status:start.status,marker:startLocator});
let report;
try{
 const execute=new Function("return ("+packet.complete_executor+");")();
 report=execute({packet,complete_source:source,onProgress:p=>{const item={...p,at:new Date().toISOString()};store("legacyTableVM:actualProgress",item);notify(item);}});
}catch(e){report={schema:"heptatorch.legacy202-variable-parent3434.normal99-outer-exception.v1",status:"FAIL_ORIGINAL_EXECUTOR_EXCEPTION",error:{name:e.name,message:e.message,stack:e.stack},last_progress:load("legacyTableVM:actualProgress")??null,execution_extent:"Complete executor did not return; inspect preserved outer exception and progress before any retry.",source:packet.complete_source_index.source,execution_input:load("legacyTableVM:inputLocator"),native_executed:false,Torch_executed:false};}
const completed=new Date().toISOString(),raw=JSON.stringify(report,null,2)+"\n",whole=id(raw);
store("legacyTableVM:actualReport",report);store("legacyTableVM:actualReportRaw",raw);store("legacyTableVM:actualCompleted",{started,completed,status:report.status,whole});
notify({status:report.status,whole,counts:report.counts??null,failed_stage:report.failed_stage??null,error:report.error??null});
const parts=[];
for(let at=0;at<raw.length;at+=2400000){const text=raw.slice(at,at+2400000),part=await freeze("normal99-report.part-"+parts.length+".json.txt",text);parts.push({part:parts.length,start:at,end:at+text.length,...part});store("legacyTableVM:actualReportParts",parts);}
const index={schema:"heptatorch.legacy202-variable-parent3434.normal99-actual-report-index.v1",status:report.status,started,completed,execution_input:load("legacyTableVM:inputLocator"),driver:load("legacyTableVM:driverLocator"),start_marker:startLocator,source:packet.complete_source_index.source,source_index:packet.source_index,whole,parts,join:"part ordinal order with no separator",counts:report.counts??null,failed_stage:report.failed_stage??null,error:report.error??null,qualification:{source_HIA_execution_only:true,no_new_HIA_source:true,normal_public99_fixture_only:true,native_executed:false,Torch_executed:false,original_failures_preserved:true}};
const indexLocator=await freeze("normal99-report-index.json",JSON.stringify(index,null,2)+"\n");
store("legacyTableVM:actualIndex",index);store("legacyTableVM:actualIndexLocator",indexLocator);
store("legacyTableVM:completeSource",null);
text({index:indexLocator,whole,status:report.status,counts:index.counts,failed_stage:index.failed_stage,error:index.error,parts,complete_source_released:true});