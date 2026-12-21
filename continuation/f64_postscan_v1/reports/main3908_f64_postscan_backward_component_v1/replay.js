"use strict";
function createPostScanBackwardReplay(U) {
 let last=null;
 const same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 async function run(I,read,phase="all"){
  last={schema:"heptatorch.f64-postscan.source-replay.v1",status:"RUNNING_SOURCE_ONLY",phase,checks:[],complete_reads:[],complete_generated_returns:[],primary_error_raw:null,actual_native:false,actual_CPython:false,actual_Torch:false};
  const need=(ok,label)=>{last.checks.push({label,pass:!!ok});if(!ok)throw Error(label);},cache=new Map();
  async function whole(pin,label){if(cache.has(pin.blob_sha)){const v=cache.get(pin.blob_sha);need(same(U.identity(v),pin),"same complete pin for cached "+label);return v;}const at=last.complete_reads.length;last.complete_reads.push({ordinal:at,label,expected:pin,status:"READ_ENTERED"});const raw=await read(pin.blob_sha);last.complete_reads[at].complete_original_raw=raw;need(typeof raw==="string","complete text callback "+label);const actual=U.identity(raw);last.complete_reads[at].actual=actual;need(same(actual,pin),"whole immutable source identity "+label);last.complete_reads[at].status="VERIFIED";delete last.complete_reads[at].complete_original_raw;cache.set(pin.blob_sha,raw);return raw;}
  async function stored(entry,label){if(!entry.manifest)return whole(entry,label);const m=JSON.parse(await whole(entry.manifest,label+" manifest"));need(m.schema==="heptatorch.complete-ASCII-artifact-parts.v1"&&m.logical_blob_not_CREATED_or_GET===true,"explicit physical-parts storage "+label);let raw="";for(let i=0;i<m.pieces.length;i++){const p=m.pieces[i];need(p.index===i&&p.start===raw.length&&p.end-p.start===p.bytes&&p.bytes<=m.maximum_piece_bytes,"exact bounded piece ordering "+label+"/"+i);const part=await whole(p,label+" part "+i);need(!/[^\x00-\x7f]/.test(part),"exact ASCII/UTF8 piece offsets "+label);raw+=part;}need(same(U.identity(raw),m.logical_identity),"whole reconstructed expected output "+label);return raw;}
  function generated(name,value){const raw=JSON.stringify(value,null,2)+"\n";const row={phase:name,raw,identity:U.identity(raw)};last.complete_generated_returns.push(row);return row;}
  try{
   need(I.schema==="heptatorch.f64-postscan.source-replay-input.v1","exact fixed replay schema");need(["all","core","SSA","NON_NATIVE"].includes(phase),"explicit finite phase only");
   const component=JSON.parse(await whole(I.component,"fixed function component")),cut=JSON.parse(await whole(I.source_cut,"whole source cut")),toolCode=await whole(I.source_tools,"unchanged source parser");
   const T=new Function(toolCode+";return createStateCopySourceTools;")()(U),p49=component.replacements[0].before_location.unit,p53=component.moves[0].original_location.unit,raw49=await whole(p49,"whole original unit49"),raw53=await whole(p53,"whole original unit53");
   const before=raw49.slice(component.replacements[0].before_location.start,component.replacements[0].before_location.end);
   need(before===component.replacements[0].before,"exact full original loop");
   const bodyMap={};
   for(const f of cut.complete_functions){const u=await whole(f.unit,"source body provider "+f.name);need(u.slice(f.start,f.end)===f.body&&same(U.identity(f.body),f.identity),"complete body range "+f.name);bodyMap[f.name]=f.body;}
   const runtime=await whole(cut.complete_Runtime.pin,"whole Runtime");
   for(const m of cut.complete_Runtime.methods)need(runtime.slice(m.character_start,m.character_end)===m.body&&same(U.identity(m.body),m.identity),"complete public method "+m.name);
   for(const p of component.provisional_units){const actual=await whole(p.after,"whole provisional "+p.original.name);need(actual.startsWith("hia-asm.v1 hepta.hia.program.v8 "+p.original.name+"\n"),"exact provisional source unit header");}
   if(phase==="all"||phase==="core"){
    const code=await whole(I.deriver,"complete fixed deriver"),D=new Function(code+";return createPostScanBackwardDeriver;")()(U,T);
    const out=generated("core",D.run(component,raw49,raw53));
    const expected=await stored(I.expected.core,"expected complete derivation");
    need(out.raw===expected,"complete core return captured before byte equality");
   }
   if(phase==="all"||phase==="SSA"){
    const code=await whole(I.SSA,"unchanged complete SSA reviewer"),S=new Function(code+";return createF64ViewCloneSSAReviewer;")()(U),headers={};
    for(const p of[T.parse(raw49),T.parse(raw53)])for(const r of p.rows){const n=r.name,abi={parameters:r.ABI.parameters,results:r.ABI.results};if(headers[n])need(JSON.stringify(headers[n])===JSON.stringify(abi),"same declared original ABI "+n);else headers[n]=abi;}
    const out=generated("SSA",S.run({f64clonejoin_previous_backward:component.replacements[0].after,cumsumad_f64_v1_pullback:component.moves[0].complete_body},headers)),expected=await stored(I.expected.SSA,"expected complete SSA");
    need(out.raw===expected,"complete SSA return captured before byte equality");
   }
   if(phase==="all"||phase==="NON_NATIVE"){
    const code=await whole(I.controls,"finite NON_NATIVE controls"),F=new Function(code+";return runPostScanBackwardSourceModels;")();
    const modelInput={before:component.replacements[0].before,after:component.replacements[0].after,unchanged_bodies:Object.fromEntries(cut.model_function_names.map(n=>[n,bodyMap[n]]))};
    const out=generated("NON_NATIVE",F(modelInput,U)),expected=await stored(I.expected.NON_NATIVE,"expected complete finite model result");
    need(out.raw===expected,"complete NON_NATIVE return captured before byte equality");
   }
   last.status="PASS_FINITE_SOURCE_REPLAY_ONLY";last.actual_native=false;return last;
  }catch(e){last.status="FAILED_SOURCE_REPLAY";last.primary_error_raw=e;last.primary_error_record=e instanceof Error?{type:"Error",name:e.name,message:e.message,stack:e.stack}:e===undefined?{type:"undefined"}:e===null?{type:"null"}:{type:typeof e,value:e};throw e;}
 }
 return{run,snapshot:()=>last};
}
