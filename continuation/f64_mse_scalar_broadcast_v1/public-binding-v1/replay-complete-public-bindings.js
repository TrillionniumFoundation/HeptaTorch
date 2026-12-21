async function replayScalarPublicBindings(I,readWhole,capture,U,G){
"use strict";
const checks=[],need=(ok,label)=>{if(!ok)throw Error("scalar public replay: "+label);checks.push(label);};
const J=value=>JSON.stringify(value,null,2)+"\n",pin=p=>Object.fromEntries(["path","blob_sha","bytes","sha256"].map(k=>[k,p[k]]));
const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
const check=(raw,p,label)=>{need(typeof raw==="string",label+" whole UTF8 string");const got=identity(raw);need(got.blob_sha===p.blob_sha&&got.bytes===p.bytes&&got.sha256===p.sha256,label+" complete3 identity");return raw;};
need(I.schema==="heptatorch.mse-scalar-broadcast.public-replay-input.v1","fixed replay schema");
need(Array.isArray(I.phases)&&I.phases.map(p=>p.name).join(",")==="core,checker,contract","exact3 phases and order");
const cache=new Map(),reads=[];
async function whole(p,label){need(p&&typeof p.path==="string"&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),label+" complete physical descriptor");let raw;if(cache.has(p.blob_sha)){raw=cache.get(p.blob_sha);}else{raw=await readWhole(pin(p));check(raw,p,label);cache.set(p.blob_sha,raw);reads.push(pin(p));}return check(raw,p,label);}
async function expected(p){
 if(p.whole)return whole(p.whole,"expected return");
 const raw=await whole(p.parts_manifest,"expected parts manifest"),m=JSON.parse(raw);
 need(m.schema==="heptatorch.complete-UTF8-return.parts.v1"&&m.encoding==="utf-8"&&m.logical_GET_permitted===false,"physical UTF8-parts protocol");
 let full="",offset=0;
 for(let n=0;n<m.parts.length;n++){const part=m.parts[n];need(part.ordinal===n&&part.offset===offset,"part exact order and byte offset");const value=await whole(part,"expected part "+n);full+=value;offset+=part.bytes;}
 check(full,m.complete_return,"complete reconstructed return without logical GET");
 need(offset===m.complete_return.bytes,"all complete physical part bytes consumed");
 return full;
}
const outcomes=[],captures=[];
for(const phase of I.phases){
 const generator=await whole(phase.generator,phase.name+" generator");
 const descriptorRaw=await whole(phase.input,phase.name+" input"),input=JSON.parse(descriptorRaw);
 need(Array.isArray(input.inputs)&&input.inputs.length===phase.input_roles.length&&input.inputs.map(p=>p.role).join(",")===phase.input_roles.join(","),phase.name+" exact whole-input roles");
 for(const item of input.inputs){const raw=await whole(item,phase.name+" role "+item.role);if(Object.prototype.hasOwnProperty.call(item,"complete_utf8"))need(item.complete_utf8===raw,phase.name+" inline whole input matches actual source");item.complete_utf8=raw;}
 need(/^[A-Za-z_][A-Za-z0-9_]*$/.test(phase.entry),phase.name+" fixed JS entry");
 const fn=new Function(generator+";return "+phase.entry+";")();
 need(typeof fn==="function",phase.name+" callable full generator");
 const value=fn(input,U,G),returned=J(value);
 await capture(phase.name+"/complete-return.before-comparison.json",returned);
 captures.push({ordinal:captures.length,phase:phase.name,timing:"before_expected_return_read_and_comparison",complete_return:identity(returned)});
 const wanted=await expected(phase.expected);
 need(returned===wanted,phase.name+" entire raw return exactly equals original generation");
 need(value.checks===phase.original_checks&&Array.isArray(value.complete_checks)&&value.complete_checks.length===value.checks,phase.name+" complete original check population");
 const files=value.complete_files?value.complete_files.map(row=>({role:row.role,...row.after})):value.complete_output_files;
 need(Array.isArray(files)&&files.length===phase.output_count,phase.name+" full output population");
 const outputPins=[];
 for(const file of files){need(typeof file.complete_utf8==="string",phase.name+" complete output body "+file.role);const raw=await whole(file,phase.name+" output "+file.role);need(raw===file.complete_utf8,phase.name+" physical whole output byte equality "+file.role);outputPins.push({role:file.role,...pin(file)});}
 outcomes.push({name:phase.name,entry:phase.entry,original_checks:value.checks,complete_return:identity(returned),complete_output_files:outputPins});
}
const receipt={schema:"heptatorch.mse-scalar-broadcast.public-replay-result.v1",status:"PASS_ALL3_COMPLETE_GENERATIONS_AND_OUTPUT_BYTES",phases:outcomes,original_checks:outcomes.reduce((n,p)=>n+p.original_checks,0),checks:checks.length,complete_checks:checks,whole_callbacks:reads,complete_captures:captures,actual_CPython:false,actual_native:false,actual_Torch:false,old_qualification_transferred:false,canonical_paths_written:false};
await capture("complete-replay-receipt.after-comparisons.json",J(receipt));
return receipt;
}
