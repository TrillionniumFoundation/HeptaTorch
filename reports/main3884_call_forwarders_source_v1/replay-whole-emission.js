async function replayMain3884CallForwarderWholeEmission(ready,readBlobRawString,U){
"use strict";const N=(v,m)=>{if(!v)throw Error(m);},received=[];
async function get(p){const raw=await readBlobRawString(p);N(typeof raw==="string","complete raw input");const id=U.identity(raw);N(id.bytes===p.bytes&&id.sha256===p.sha256,"complete immutable blob "+(p.blob||p.blob_sha));received.push({blob:p.blob||p.blob_sha,...id});return raw;}
const spec=JSON.parse(await get(ready.dependencies.emission_replay_input)),program=await get(spec.program),input={};
for(const [name,p] of Object.entries(spec.dependencies))input[name]=await get(p);
const parts=[];let offset=0;
for(let i=0;i<spec.parent_parts.length;i++){const p=spec.parent_parts[i];N(p.ordinal===i&&p.offset===offset,"complete contiguous parent source");const raw=await get({...p,blob:p.blob_sha});N(/^[\x00-\x7f]*$/.test(raw),"whole ASCII HIA part");parts.push(raw);offset+=p.bytes;}
input.parent=parts.join("");N(U.identity(input.parent).bytes===spec.parent.bytes&&U.identity(input.parent).sha256===spec.parent.sha256,"whole parent before emission");
let ordinal=0;
const actual=await new Function("return ("+program+");")()(input,U,async row=>{
const p=spec.expected_complete_result.files[ordinal];N(p&&p.path===row.path&&p.kind===row.kind&&p.bytes===row.identity.bytes&&p.sha256===row.identity.sha256,"exact actual emitted file "+row.path);
N(await get(p)===row.raw,"complete emitted file equals whole immutable stored bytes");ordinal++;
return{blob:p.blob,bytes:p.bytes,sha256:p.sha256,whole_readback:true};
});
N(ordinal===74&&JSON.stringify(actual)===JSON.stringify(spec.expected_complete_result),"complete final emission receipt equal");
return{schema:"heptatorch.main3884-call-forwarders.fresh-whole-source-replay.v1",status:"PASS_COMPLETE_SOURCE_ONLY",complete_result:actual,complete_received_inputs:received,Python_executed:false,HIA_executed:false,native_executed:false,qualification:"HOLD"};
}
