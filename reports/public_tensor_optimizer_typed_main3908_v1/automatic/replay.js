"use strict";
async function replayTypedAutomaticSource(fixed, phase, readWhole, capture, U, G){
 const row=fixed.phases.find(r=>r.name===phase);if(!row)throw Error("exact typed automatic SOURCE phase");
 const reads=[];async function read(p){const raw=await readWhole(p);if(typeof raw!=="string"||G(raw,U)!==p.blob_sha||U.identity(raw).bytes!==p.bytes||U.identity(raw).sha256!==p.sha256)throw Error("whole SOURCE identity "+p.path);reads.push(p);return raw;}
 const source=await read(row.program),input=JSON.parse(await read(row.input)),fun=new Function(source+"\nreturn "+row.entry+";")();
 let result;
 if(row.mode==="workflow")result=fun(input.before_pin.complete_utf8,input.before_pin,input.configuration,U,G);
 else if(row.mode==="review"){
  const sourceReads=[];async function readFixed(p){if(!Object.values(input).some(q=>q&&q.blob_sha===p.blob_sha&&q.bytes===p.bytes&&q.sha256===p.sha256))throw Error("bounded review SOURCE allowlist");sourceReads.push(p);return read(p);}
  result=await fun(input,readFixed,U,G);result={...result,complete_source_reads:sourceReads};
 }else result=fun(input,U,G);
 const raw=JSON.stringify(result,null,2)+"\n";await capture({phase,complete_result_utf8:raw,actual_CPython:false,actual_native:false,actual_Torch:false});
 const expected=await read(row.expected);
 if(raw!==expected)throw Error("complete typed automatic SOURCE byte equality "+phase);
 return {schema:"heptatorch.optimizer3924.typed-automatic-source-replay.v1",phase,status:"PASS_COMPLETE_SOURCE_BYTE_EQUAL",whole_result:{blob_sha:G(raw,U),...U.identity(raw)},complete_reads:reads,source_checks:result.checks,actual_CPython:false,actual_native:false,actual_Torch:false};
}
