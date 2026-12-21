"use strict";
async function replayTypedOptimizerPublicSource(fixed, phase, readWhole, capture, U, G) {
 const row=fixed.phases.find(r=>r.name===phase);
 if(!row||typeof readWhole!=="function"||typeof capture!=="function")throw Error("one exact SOURCE phase");
 const reads=[];
 const allowed=[row.program,row.input,...(row.expected_parts||[row.expected]),...(row.read_dependencies||[])];
 async function read(pin){
  const matches=allowed.filter(p=>p.blob_sha===pin.blob_sha&&p.bytes===pin.bytes&&p.sha256===pin.sha256);
  if(!matches.length)throw Error("only complete fixed SOURCE inputs");
  const raw=await readWhole(pin);
  if(typeof raw!=="string"||G(raw,U)!==pin.blob_sha||U.identity(raw).bytes!==pin.bytes||U.identity(raw).sha256!==pin.sha256)throw Error("whole SOURCE input "+pin.path);
  reads.push({path:pin.path,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});
  return raw;
 }
 const program=await read(row.program),input=JSON.parse(await read(row.input));
 const fun=new Function(program+"\nreturn "+row.entry+";")();
 const result=await(row.read_dependencies?fun(input,read,U,G):fun(input,U,G));
 const actual=JSON.stringify(result,null,2)+"\n";
 await capture({phase,complete_result_utf8:actual,scope:"SOURCE_ONLY",actual_CPython:false,actual_native:false,actual_Torch:false});
 let expected="";
 if(row.expected_parts){let offset=0;for(let i=0;i<row.expected_parts.length;i++){const p=row.expected_parts[i];if(p.ordinal!==i||p.offset!==offset)throw Error("complete part order");const raw=await read(p);expected+=raw;offset+=p.bytes;}}
 else expected=await read(row.expected);
 const pin=row.expected;
 if(expected!==actual||G(actual,U)!==pin.blob_sha||U.identity(actual).bytes!==pin.bytes||U.identity(actual).sha256!==pin.sha256)throw Error("complete deterministic SOURCE result");
 return {schema:"heptatorch.optimizer3924.typed-public-source-replay.v1",phase,status:"PASS_COMPLETE_SOURCE_RESULT_BYTE_EQUAL",
 complete_result:{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256},complete_reads:reads,
 source_checks:result.checks??result.complete_checks?.length??null,
 coordinate_edits:result.complete_edits?.length??null,actual_CPython:false,actual_native:false,actual_Torch:false,old_image_qualification_transferred:false};
}
