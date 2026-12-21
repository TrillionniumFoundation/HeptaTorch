"use strict";
function createMseFinalIntegrationReplayer(U,G){
 const id=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const eq=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
 async function replay(packet,phase,readWhole,onCapture){
  if(packet.schema!=="heptatorch.mse3991.final-source-replay-input.v1"||packet.source_only!==true||typeof onCapture!=="function"||!packet.phase_order.includes(phase)||!Object.hasOwn(packet.phases,phase))throw Error("explicit fixed SOURCE phase and mandatory complete capture");
  const step=packet.phases[phase],reads=[],captures=[];
  async function read(p,label){
   if(!p||typeof p.path!=="string"||p.path.startsWith("/")||p.path.includes("\\")||p.path.split("/").some(x=>!x||x==="."||x==="..")||!/^[0-9a-f]{40}$/.test(p.blob_sha)||!Number.isSafeInteger(p.bytes)||p.bytes<0||!/^[0-9a-f]{64}$/.test(p.sha256))throw Error("complete fixed physical SOURCE pin");
   const raw=await readWhole(p,label);if(typeof raw!=="string"||!eq(id(raw),p))throw Error("whole exact SOURCE identity "+label);
   reads.push({label,pin:p});return raw;
  }
  async function expected(input){
   if(input.kind==="whole")return await read(input.pin,"complete original expected return");
   if(input.kind!=="parts")throw Error("explicit physical expected-return representation");
   const m=JSON.parse(await read(input.pin,"complete original expected parts manifest"));
   if(m.schema!=="heptatorch.Root72.complete-evidence-parts.v1"||m.logical_aggregate_GET_permitted!==false||m.encoding!=="ordered-utf8-concatenation"||!Array.isArray(m.complete_ordered_parts))throw Error("exact original whole-return manifest");
   let raw="",off=0;
   for(let i=0;i<m.complete_ordered_parts.length;i++){const p=m.complete_ordered_parts[i];if(p.ordinal!==i||p.start!==off||p.end_exclusive!==off+p.bytes||p.bytes<=0||p.bytes>675000)throw Error("bounded complete ordered physical SOURCE part");raw+=await read(p,"original complete return part "+i);off+=p.bytes;}
   if(off!==m.whole.bytes||!eq(id(raw),m.whole))throw Error("complete source result EOF and whole identity");return raw;
  }
  const source=await read(step.program,"exact original source generator");
  const fixed=JSON.parse(await read(step.fixed,"exact complete fixed generator input"));
  const wanted=await expected(step.expected);
  if(!/^createMse[A-Za-z0-9]+$/.test(step.factory))throw Error("fixed source factory name");
  const engine=new Function("U","G",source+";return "+step.factory+"(U,G);")(U,G);
  const raw=await engine.build(fixed,read,async(label,complete)=>{
   if(typeof complete!=="string")throw Error("complete exact-string generator capture");
   captures.push({label,identity:id(complete),complete});
   await onCapture(phase+"/original-generator/"+label,complete);
  });
  if(typeof raw!=="string")throw Error("complete original generator return string");
  await onCapture(phase+"/complete-return-before-comparison",raw);
  if(captures.length!==1||captures[0].complete!==raw)throw Error("original callback and return complete byte equality");
  if(raw!==wanted)throw Error("fresh SOURCE return differs from complete immutable original");
  const result={schema:"heptatorch.mse3991.final-source-phase-replay.v1",phase,status:"PASS_COMPLETE_ORIGINAL_SOURCE_RETURN_BYTE_EQUAL",program:step.program,fixed:step.fixed,complete_read_callbacks:reads,read_callbacks:reads.length,whole_read_bytes:reads.reduce((n,r)=>n+r.pin.bytes,0),complete_generator_capture:{label:captures[0].label,identity:captures[0].identity},complete_return:id(raw),exact_string_comparison:true,whole_return_captured_before_comparison:true,actual_CPython:false,actual_native:false,actual_Torch:false,refs_written:false};
  const out=JSON.stringify(result,null,2)+"\n";await onCapture(phase+"/comparison-receipt",out);return out;
 }
 return{replay};
}
