(async function runOneDurablePowerStage(tools,H,previousCheckpointPin,onSeal) {
"use strict";
const INPUT={"path":"continuation/power_complete_evidence_reader_v1/durable-stages-v1/input.json","blob_sha":"e5b47711e82c013f601f16274a5678538dbe519c","bytes":6279,"sha256":"9522c2d8d6cec2d7640124f0f8d82a866b11a497e4b82502f56f1157327c8612"},EXACT={"path":"continuation/power_complete_evidence_reader_v1/exact_json.js","blob_sha":"19fac67eb051e4b50eea991c0c2c22311304e4fd","bytes":3101,"sha256":"f9d15316859f8269784e44566acd62f715cc5d748ae3ff3f2d004075444be641"};
function need(ok,label){if(!ok)throw new Error("Power staged entry: "+label);}
async function small(pin){
 const n=typeof pin.bytes==="bigint"?Number(pin.bytes):pin.bytes;
 need(Number.isSafeInteger(n)&&n>=0&&n<=200000,"bounded fixed small source");
 const result=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:pin.blob_sha});
 need(!result.isError&&typeof result.structuredContent?.content==="string","whole fixed source response");
 const raw=result.structuredContent.content,p=H.identity(raw);
 need(p.blob_sha===pin.blob_sha&&p.bytes===n&&p.sha256===pin.sha256,"complete fixed small source identity");return raw;
}
need(typeof onSeal==="function","root supplies immediate small durable-pin notification callback");
const loaded=await Promise.allSettled([small(INPUT),small(EXACT)]);
for(const row of loaded)if(row.status!=="fulfilled")throw row.reason;
const Exact=Function("return ("+loaded[1].value+"\n)")()(H),S=Exact.parse(loaded[0].value).value;
const sourcePins=[S.bounded_io,S.program,S.original_input,S.helpers.core,S.helpers.owner_gzip,S.helpers.decoder];
const results=await Promise.allSettled(sourcePins.map(small));
for(const row of results)if(row.status!=="fulfilled")throw row.reason;
const texts=results.map(row=>row.value),I=Exact.parse(texts[2]).value;
const K=Function("return ("+texts[3]+"\n)")()(H),Gzip=Function("return ("+texts[4]+"\n)")()(H),
 Decoder=Function(texts[5]+";return createFixedPowerRecoveryDecoder")()(H),
 createIO=Function("return ("+texts[0]+"\n)")(),
 createReader=Function("return ("+texts[1]+"\n)")();
K.equal(S.helpers,I.helpers,"entire unchanged original Exact/Gzip/Memory/transport/decoder identities");
K.equal(S.helpers.exact_json,{...EXACT,bytes:BigInt(EXACT.bytes)},"fixed exact integer helper");
K.equal(S.original_coordinator_source,I.program,"unchanged original c9f source authority; its factory is never called");
need(S.receipt_field==="receipt"&&S.entry_contract.one_stage_per_exec===true&&S.entry_contract.no_automatic_stage_loop===true,"fixed one-stage receipt contract");
const io=createIO(tools,H,Exact);
try{return await createReader(H,S,I,Exact,Gzip,K,Decoder).step(io,{...INPUT,bytes:BigInt(INPUT.bytes)},previousCheckpointPin??null,onSeal);}
finally{io.close();texts.length=0;results.length=0;loaded.length=0;}
})
