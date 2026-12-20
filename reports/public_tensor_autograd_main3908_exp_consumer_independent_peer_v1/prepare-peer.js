async function prepareExp42IndependentPeer(fixed,readRaw,U,T,G){
"use strict";
if(fixed.schema!=="heptatorch.exp42.independent-peer-fixed-source.v1"||fixed.actual_execution!==false)throw Error("fixed SOURCE scope");
const id=raw=>({blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)}),checks=[],reads=[],cache=new Map();
function need(v,label){checks.push({label,passed:!!v});if(!v)throw Error(label);}
async function read(pin,label){if(cache.has(pin.blob_sha)){const value=cache.get(pin.blob_sha);need(value.pin.bytes===pin.bytes&&value.pin.sha256===pin.sha256,"same cached exact SOURCE pin "+label);return value.raw;}
const raw=await readRaw(pin,label);need(typeof raw==="string","complete SOURCE string "+label);const got=id(raw);need(got.blob_sha===pin.blob_sha&&got.bytes===pin.bytes&&got.sha256===pin.sha256,"whole SOURCE identity "+label);reads.push({index:reads.length,label,expected:pin,actual:got});cache.set(pin.blob_sha,{pin:got,raw});return raw;}
async function full(pin,label){const mp=fixed.bounded_sources[pin.blob_sha];if(!mp)return read(pin,label);
const manifest=JSON.parse(await read(mp,label+" manifest")),parts=manifest.complete_parts??manifest.parts,whole=manifest.complete_identity??manifest.whole,rows=[];let byte=0,chars=0;
need(Array.isArray(parts)&&parts.length>0,"complete bounded SOURCE list "+label);
for(let i=0;i<parts.length;i++){const p=parts[i],index=p.index??p.ordinal,start=p.byte_offset??p.start;need(index===i&&start===byte&&p.bytes<=800000,"SOURCE part offset/size "+label+"/"+i);const raw=await read(p,label+" part "+i);need((p.character_offset===undefined||p.character_offset===chars)&&(p.character_end===undefined||p.character_end===chars+raw.length)&&(p.end===undefined||p.end===byte+p.bytes),"complete SOURCE part byte/character extent "+label+"/"+i);rows.push(raw);byte+=p.bytes;chars+=raw.length;}
const raw=rows.join(""),got=id(raw);need(got.blob_sha===pin.blob_sha&&got.bytes===pin.bytes&&got.sha256===pin.sha256&&whole.bytes===pin.bytes&&whole.sha256===pin.sha256&&byte===pin.bytes,"complete reconstructed SOURCE "+label);return raw;}
const rosterRaw=await read(fixed.production_roster,"42 production roster"),roster=JSON.parse(rosterRaw),I={schema:"heptatorch.exp42.independent-complete-peer-input.v1",roster,before:{},after:{},units:[]};
need(roster.complete_production.length===42,"fixed42 complete producer rows");
for(const row of roster.complete_production){if(row.before)I.before[row.path]=await full(row.before,"before "+row.path);I.after[row.path]=await full(row.after,"after "+row.path);}
const extension=JSON.parse(I.after["tools/public_tensor_autograd_main3908_frontend_v1/exp-extension.json"]);
for(const row of extension.complete_current_unit_bindings)I.units.push(await read({blob_sha:row.blob_sha,...row.identity},"native source unit "+row.ordinal+" "+row.name));
I.old_ABI=await read(fixed.old_ABI,"complete original public221 ABI");
const originalWorkflow=JSON.parse(await read(fixed.workflow_input,"complete workflow composition input"));
I.native_workflow=originalWorkflow.native_workflow;I.native_contract_identity=originalWorkflow.native_contract_identity;I.transport_contract_identity=originalWorkflow.transport_contract_identity;
const code=await read(fixed.program,"complete independent reviewer");
return {input:I,review:new Function(code+";return reviewExp42Consumers;")(),complete_read_roster:reads,complete_preparation_checks:checks,actual_execution:false};
}