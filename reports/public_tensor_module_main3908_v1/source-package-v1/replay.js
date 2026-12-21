"use strict";
async function replayModuleStateFinal(I, phase, readWhole, capture) {
 if(!["image","runtime","public"].includes(phase)||typeof readWhole!=="function"||typeof capture!=="function")throw Error("fixed SOURCE phase and explicit complete reader/capture required");
 const bootstrap={};for(const name of["identity","utf8","git"])bootstrap[name]=await readWhole(I.helpers[name]);
 const U=new Function(bootstrap.identity)(),T=new Function(bootstrap.utf8+";return createStrictUtf8;")()(),H=new Function(bootstrap.git+";return gitBlobSha;")(),G={gitBlob:b=>H(b,U)};
 const id=raw=>({blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)}),same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const reads=[],captures=[],checks=[];
 function need(ok,label){if(!ok)throw Error(label);checks.push({label,pass:true});}
 for(const name of["identity","utf8","git"]){need(same(id(bootstrap[name]),I.helpers[name]),"whole bootstrap "+name);reads.push({label:"bootstrap/"+name,...id(bootstrap[name])});}
 async function read(pin,label="source"){const raw=await readWhole(pin);need(typeof raw==="string"&&same(id(raw),{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}),"whole input "+label);reads.push({label,...id(raw)});return raw;}
 async function save(name,raw){await capture(phase+"/"+name,raw);captures.push({name,...id(raw)});}
 let summary;
 if(phase==="runtime"){
  const program=await read(I.runtime.program,"runtime/program"),input=await read(I.runtime.input,"runtime/input"),expected=await read(I.runtime.expected,"runtime/expected");
  const value=new Function(program+";return composeModuleRuntime;")()(JSON.parse(input),U);
  const actual=JSON.stringify({kind:"return",value},null,2)+"\n";
  await save("complete-runtime-composition.json",actual);
  need(actual===expected,"entire146 Runtime checks and full16-edit forward/reverse output byte-identical");
  const candidate=await read(I.runtime.candidate,"runtime/final-candidate");
  need(value.candidate.complete_text===candidate&&value.complete_inverse_equal===true&&value.checks.length===146,"final c770 Runtime and complete old inverse");
  summary={original_methods:83,source_checks:value.checks.length,complete_output:id(actual),candidate:id(candidate),CPython_executed:false};
 } else if(phase==="public"){
  const program=await read(I.public.program,"public/program"),input=await read(I.public.input,"public/input"),expected=await read(I.public.expected,"public/expected");
  const value=await new Function(program+";return reviewModuleStatePackage;")()(JSON.parse(input),read,save,U,T,G);
  const actual=JSON.stringify(value,null,2)+"\n";
  await save("complete-public-review-return.json",actual);
  need(actual===expected,"entire64-source package review result byte-identical");
  need(value.production_files===64&&value.complete_checks.length===950&&value.actual_image_qualified===false&&value.actual_Module_qualified===false,"full finite source scope and exact reviewer population");
  summary={source_checks:value.complete_checks.length,production_files:64,complete_output:id(actual),CPython_executed:false};
 } else {
  const program=await read(I.image.program,"image/program"),inputRaw=await read(I.image.input,"image/input"),checkpointRaw=await read(I.image.checkpoint,"image/checkpoint");
  const input=JSON.parse(inputRaw),checkpoint=JSON.parse(checkpointRaw);
  const sourceRaw=await read(input.helpers.source_tools,"image/source-tools"),shaRaw=await read(input.helpers.stream_sha,"image/stream-sha");
  const S=new Function(sourceRaw+";return createStateCopySourceTools;")()(U),SHA=new Function(shaRaw+";return createStreamingSHA256;")()();
  const expectedByName=new Map(checkpoint.outputs.map(x=>[x.name,x])),seen=new Set();
  async function complete(name,raw){
   await save(name,raw);
   need(expectedByName.has(name)&&!seen.has(name),"one exact complete image output "+name);seen.add(name);
   const expected=expectedByName.get(name);
   need(same(id(raw),expected.whole),"full image output identity "+name);
   const manifest=JSON.parse(await read(expected.manifest,"image/expected-manifest/"+name));
   need(same(manifest.whole,expected.whole)&&JSON.stringify(manifest.parts)===JSON.stringify(expected.parts),"complete immutable expected piece roster "+name);
   let at=0,index=0;
   for(const p of expected.parts){need(p.index===index++&&p.start===at&&p.end-p.start===p.bytes,"continuous original output part "+name);const piece=await read(p,"image/expected-part/"+name+"/"+p.index);need(raw.slice(p.start,p.end)===piece,"every original output byte "+name+"/"+p.index);at=p.end;}
   need(at===raw.length,"complete ASCII image output extent "+name);
  }
  const value=await new Function(program+";return composeModuleStateImage;")()(input,read,complete,U,T,G,S,SHA);
  need(seen.size===expectedByName.size,"all original composition callbacks received");
  need(value.report.complete_candidate_core_function_count===3919&&value.report.external_calls===32540&&value.report.objects===64&&value.report.unchanged_whole_units===57,"whole new graph uses original strict capacities");
  summary={source_checks:value.report.complete_checks.length,candidate_source:value.report.candidate_source,external_calls:value.report.external_calls,all_calls:value.report.all_calls,outputs:seen.size,actual_native_image:null};
 }
 const result={schema:"heptatorch.module-state.final-phased-source-replay.v1",status:"PASS_COMPLETE_SOURCE_PHASE_ONLY",phase,summary,complete_read_roster:reads,complete_capture_roster:captures,complete_checks:checks,actual_CPython_executed:false,actual_native_executed:false,Torch_executed:false,refs_written:false};
 const raw=JSON.stringify(result,null,2)+"\n";await capture(phase+"/complete-phase-result.json",raw);return result;
}
