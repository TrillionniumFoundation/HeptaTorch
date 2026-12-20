async function replayOriginal35FinalCompositionRepair(packet,readBlobRawString){
"use strict";
const cache=new Map(),reads=[];
function need(v,s){if(!v)throw Error("four-source SOURCE replay: "+s);}
async function initial(pin){const raw=await readBlobRawString(pin.blob_sha);need(typeof raw==="string","complete original source string");return raw;}
const identityRaw=await initial(packet.identity),utf8Raw=await initial(packet.utf8),gitRaw=await initial(packet.git_identity);
const U=new Function(identityRaw)(),T=new Function(utf8Raw+"\nreturn createStrictUtf8;")()(),G=new Function("return ("+gitRaw+");")()(T);
function id(raw){return{blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)};}
function equal(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function check(raw,pin){const p=id(raw);need(p.blob_sha===pin.blob_sha&&p.bytes===pin.bytes&&p.sha256===pin.sha256,"entire immutable source identity "+pin.blob_sha);return p;}
for(const [pin,raw] of [[packet.identity,identityRaw],[packet.utf8,utf8Raw],[packet.git_identity,gitRaw]]){cache.set(pin.blob_sha,raw);reads.push(check(raw,pin));}
async function get(pin){if(cache.has(pin.blob_sha)){const raw=cache.get(pin.blob_sha);check(raw,pin);return raw;}const raw=await initial(pin);const checked=check(raw,pin);cache.set(pin.blob_sha,raw);reads.push(checked);return raw;}
const manifest=JSON.parse(await get(packet.generators));
need(manifest.schema==="heptatorch.original35.four-source-source-generators.v1"&&manifest.source_only===true,"exact source generator manifest");
const stages={},inputs={};
for(const [label,entry]of [["stage1","generateOriginal35FourSourcePinLayer"],["stage2","generateOriginal35ReceiptShapeAlignment"],["stage3","generateOriginal35ReceiptConsumerSources"]]){
 const spec=manifest[label],source=await get(spec.program);need(spec.entry===entry,"fixed stage entry");
 const input=JSON.parse(await get(spec.input));inputs[label]=input;
 const out=new Function(source+";return "+entry+";")()(input,U,G,T),raw=JSON.stringify(out,null,2)+"\n";
 need(equal(U.identity(raw),manifest.expected_complete_outputs[label]),"entire deterministic source stage "+label);
 stages[label]=out;
}
need(JSON.stringify(inputs.stage2.pin_layer)===JSON.stringify(stages.stage1),"the second source layer consumes the complete exact first layer");
const before={};for(const [path,pin]of Object.entries(manifest.stage4.before))before[path]={raw:await get(pin),pin};
const proofRaw=JSON.stringify(stages.stage2.proof,null,2)+"\n";
need(proofRaw===await get(manifest.stage4.proof),"entire runtime source proof is the generated complete proof");
const input4={before,source_rows:[...stages.stage1.complete_derivations,stages.stage2.coordinator,...stages.stage3.complete_derivations],proof:{raw:proofRaw,pin:manifest.stage4.proof}};
check(JSON.stringify(input4,null,2)+"\n",manifest.stage4.complete_reconstructed_input);
const source4=await get(manifest.stage4.program);
stages.stage4=new Function(source4+";return generateOriginal35ReceiptConsumerClosure;")()(input4,U,G,T);
need(equal(U.identity(JSON.stringify(stages.stage4,null,2)+"\n"),manifest.expected_complete_outputs.stage4),"entire fourth-stage closure output");
const rows=[...stages.stage1.complete_derivations,stages.stage2.coordinator,...stages.stage3.complete_derivations,...stages.stage4.complete_derivations];
for(const row of rows){need(await get(row.before)===row.complete_before,"whole source beforeimage "+row.path);need(await get(row.after)===row.complete_after,"whole production afterimage "+row.path);}
need(rows.length===19&&await get(stages.stage4.new_support_file.pin)===stages.stage4.new_support_file.complete_raw,"all twenty entire production files");
const context={};for(const [name,pin]of Object.entries(packet.context))context[name]={raw:await get(pin),pin};
const current_before=JSON.parse(await get(packet.current_before));
const reviewer=await get(packet.reviewer);
const reviewed=new Function(reviewer+";return reviewOriginal35FinalCompositionRepair;")()(
 {manifest,stages,stage2_input:inputs.stage2,context,current_before},U,G,T);
const raw=JSON.stringify(reviewed,null,2)+"\n",expected=await get(packet.expected_review);
need(raw===expected,"whole finite source review exact replay");
return {schema:"heptatorch.original35.final-composition-complete-source-replay.v1",
status:"PASS_COMPLETE_SOURCE_REPAIR_REPLAY_ONLY",complete_source_review:reviewed,
complete_source_review_identity:U.identity(raw),complete_stage_output_identities:manifest.expected_complete_outputs,
complete_unique_whole_input_reads:reads,whole_input_count:reads.length,
whole_input_bytes:reads.reduce((n,p)=>n+p.bytes,0),production_files:20,
all_complete_before_after_and_review_bytes_equal:true,
Python_executed:false,native_executed:false,Torch_executed:false,
original_job_log_API_used:false,archive_decoded:false,refs_written:false};
}