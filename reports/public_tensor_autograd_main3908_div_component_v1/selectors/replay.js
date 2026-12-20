async function replayDivBackwardSelectors(packet,readBlobRawString,onEvent){
"use strict";
if(typeof readBlobRawString!=="function")throw Error("whole source reader required");
const U=new Function(packet.complete_identity_source)(),checks=[],reads=[];
const need=(ok,label)=>{checks.push({label,pass:!!ok});if(!ok)throw Error(label);};
let T=null,G=null;
async function get(pin,label){
 const slot=reads.length;reads.push(null);
 const raw=await readBlobRawString(pin);
 need(typeof raw==="string",label+": complete text");
 const got=U.identity(raw);need(got.bytes===pin.bytes&&got.sha256===pin.sha256,label+": bytes/SHA256");
 if(G)need(G.gitBlob(T.encode(raw))===pin.blob_sha,label+": Git");
 reads[slot]={label,pin,actual:got};
 return raw;
}
need(packet.schema==="heptatorch.public.tensor-main3908.division-selector-replay-input.v1","fixed replay schema");
const uraw=await get(packet.helpers.identity,"identity");
need(uraw===packet.complete_identity_source,"identity complete source");
const traw=await get(packet.helpers.utf8,"strict UTF8"),graw=await get(packet.helpers.git,"Git identity");
T=new Function("return ("+traw+");")()();
G=new Function("return ("+graw+");")()(T);
for(const [index,raw] of [uraw,traw,graw].entries())need(G.gitBlob(T.encode(raw))===reads[index].pin.blob_sha,"bootstrap Git "+reads[index].label);
const raw=await get(packet.input,"selector map"),map=JSON.parse(raw);
const program=await get(packet.program,"selector program");
const expected=await get(packet.expected,"selector expected");
const failure=JSON.parse(await get(packet.history.failure,"first reader failure"));
const before=await get(packet.history.original,"first reader source");
const correction=JSON.parse(await get(packet.history.correction,"exact reader correction"));
need(failure.message==="fixed unchanged actual source population"&&failure.complete_program===before,"original reviewer failure preserved");
need(correction.complete_before===before&&correction.complete_after===program,"complete correction before/after");
let f=before;
for(const e of correction.complete_edits){need(f.split(e.before).length===2,"one exact forward edit");f=f.replace(e.before,e.after);}
need(f===program,"whole correction forward");
for(const e of [...correction.complete_edits].reverse()){need(f.split(e.after).length===2,"one exact reverse edit");f=f.replace(e.after,e.before);}
need(f===before,"whole correction reverse");
const input={fixed_input:map,complete_plan:await get(map.plan,"64-unit plan"),complete_current_ABI:await get(map.current_ABI,"current ABI"),complete_source_cut:await get(map.source_cut,"primary Div211 cut"),complete_modules:{}};
for(const p of map.modules)input.complete_modules[p.name]=await get(p,"module "+p.name);
const result=new Function("return ("+program+");")()(input,U,T,G);
const generated=JSON.stringify(result,null,2)+"\n";
if(onEvent){const returned=onEvent({type:"complete_selector_result_before_comparison",raw:generated});if(returned!==undefined)throw Error("capture callback must synchronously return undefined");}
need(generated===expected,"complete128 selector result exact");
return{schema:"heptatorch.public.tensor-main3908.division-selector-fresh-replay.v1",status:"PASS_SOURCE_REPLAY_ONLY",parent_publication:map.parent_publication,complete_read_roster:reads,generated:U.identity(generated),source_checks:result.complete_source_checks.length,complete_replay_checks:checks,scope:{source_only:true,primary_candidates_unchanged:true,no_native_execution:true,no_Torch_execution:true,no_actual_payload_read:true}};
}