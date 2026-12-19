function replayWideAdam3870SourcePackage(packet,readBlobRawString,U,phase,onProgress){
"use strict";
return (async()=>{
const id=typeof U==="function"?U:U.identity,encode=x=>JSON.stringify(x,null,2)+"\n";
function need(ok,label){if(!ok)throw new Error("wide3870 replay: "+label);}
async function raw(pin){const text=await readBlobRawString(pin.blob_sha);need(typeof text==="string","whole raw UTF8 blob");const actual=id(text);need(actual.bytes===pin.bytes&&actual.sha256===pin.sha256,"complete immutable "+pin.blob_sha);return text;}
async function program(pin){return new Function("return ("+await raw(pin)+");")();}
async function sameResult(result,pin){const value=encode(result);need(value===await raw(pin),"complete expected result bytes");return id(value);}
const refs=packet.inputs,executed=[];
if(phase==="publication"){
 for(let i=0;i<packet.production.length;i++){await raw(packet.production[i]);if(onProgress&&(i+1)%16===0)await onProgress({phase,completed:i+1,total:packet.production.length});}
 const build=await program(refs.publication_generator),input=JSON.parse(await raw(refs.publication_input)),value=build(input,id);
 for(const [path,text]of Object.entries(value.files)){const row=packet.production.find(p=>p.path===packet.source_namespace+"/"+path);need(row&&text===await raw(row),"complete generated publication "+path);}
 const pub=await sameResult(value.report,refs.publication_report);
 const wg=await program(refs.workflow_generator),wi=JSON.parse(await raw(refs.workflow_input)),wv=wg(wi,id);
 need(wv.workflow===await raw(refs.workflow),"complete actual source workflow");
 need(encode(wv.derivation)===await raw(refs.workflow_derivation),"complete workflow inverse ledger");
 const wf=await sameResult(wv.report,refs.workflow_report);
 const ip=await program(refs.interface_program),ii=JSON.parse(await raw(refs.interface_input)),ir=ip(ii,id);
 const interfaces=await sameResult(ir,refs.interface_report);
 executed.push({phase,production:packet.production.length,publication:pub,workflow:wf,interfaces,interface_checks:ir.checks});
}else if(phase==="component"){
 const input=JSON.parse(await raw(refs.component_input)),facts=await raw(refs.parent_facts),generate=await program(refs.component_generator),out=generate(input,facts,id);
 need(encode(out.component)===await raw(refs.component),"complete component derivation output");
 executed.push({phase,component:id(encode(out.component)),report:await sameResult(out.report,refs.component_report),checks:out.report.counts.checks});
}else if(phase==="whole"){
 let source="",offset=0;
 for(const part of packet.source_parts){need(part.offset===offset,"ordered source range");const value=await raw(part);source+=value;offset+=id(value).bytes;}
 need(id(source).bytes===packet.source.bytes&&id(source).sha256===packet.source.sha256,"complete exact3870 source");
 const check=await program(refs.whole_reviewer);
 const report=check(source,await raw(refs.construction),await raw(refs.component),await raw(refs.parent_facts),await raw(refs.parser),await raw(refs.rng),await raw(refs.owners),id);
 let expected="",at=0;for(const part of packet.review_parts){need(part.offset===at,"ordered complete review range");const value=await raw(part);expected+=value;at+=id(value).bytes;}
 need(encode(report)===expected,"complete source CFG/SSA/Owner report exactly reproduced");
 executed.push({phase,source:packet.source,report:id(expected),checks:report.checks,functions:report.functions});
}else if(phase==="partition"){
 let source="";for(const part of packet.source_parts)source+=await raw(part);
 need(id(source).sha256===packet.source.sha256,"complete emitted source input");
 const emit=await program(refs.emitter);
 const inp={sourceRaw:source,factsRaw:await raw(refs.facts),planRaw:await raw(refs.grouping),plannerRaw:await raw(refs.planner),parserRaw:await raw(refs.parser),rngRaw:await raw(refs.rng),ownerRaw:await raw(refs.owners)};
 const saved=[];
 const result=await emit(inp,id,async(name,text,row)=>{
  const pin=packet.units.find(u=>u.name===name);need(pin&&row.path===pin.path,"unique current frozen unit");
  need(text===await raw(pin),"complete newly emitted unit and original saved bytes");
  const answer={blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256,whole_readback:true};saved.push(name);return answer;
 },async p=>{if(onProgress)await onProgress(p);});
 need(saved.length===63,"all63 complete source units re-emitted");
 executed.push({phase,result:await sameResult(result,refs.emission),units:saved.length,source:packet.source});
}else throw new Error("phase must be publication, component, whole, or partition");
return {schema:"heptatorch.current3870-wide-adam.phased-source-replay.v1",status:"PASS_REQUESTED_COMPLETE_SOURCE_REPLAY_PHASE",phase,complete_results:executed,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,native_image:null,qualification:"HOLD"};
})();
}