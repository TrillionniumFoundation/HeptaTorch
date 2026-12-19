async function replayBool116SubclassCorrection(pins,io) {
 "use strict";
 if(pins.schema!=="heptatorch.bool25-original116.subclass-correction-replay-inputs.v2"||!io||typeof io.fetchBlob!=="function")throw Error("exact correction replay input/API");
 const identity=await io.fetchBlob(pins.identity.blob_sha),U=new Function(identity)();
 const records=[];
 async function read(pin,label,already){const raw=already===undefined?await io.fetchBlob(pin.blob_sha):already,x=U.identity(raw);if(typeof raw!=="string"||x.bytes!==pin.bytes||x.sha256!==pin.sha256)throw Error("whole correction replay identity "+label);records.push({label,blob_sha:pin.blob_sha,identity:x});return raw;}
 await read(pins.identity,"identity",identity);
 const program=await read(pins.program,"program"),rawInput=await read(pins.input,"complete-input"),expected=await read(pins.expected,"complete-expected-output");
 const result=new Function(program+";return diagnoseBool116RuntimeErrorSubclass;")()(JSON.parse(rawInput),U),raw=JSON.stringify(result,null,2)+"\n";
 if(raw!==expected)throw Error("entire original field diagnosis and one-expression inverse output differ");
 return {schema:"heptatorch.bool25-original116.subclass-correction-replay.v2",status:"PASS_COMPLETE_ORIGINAL_FIELD_DIAGNOSIS_AND_SOURCE_INVERSES_ONLY",complete_reads:records,result_identity:U.identity(raw),checks:result.checks,isolated_predicate_controls:result.complete_isolated_predicate_controls.length,full_semantic_reader_executed:false,ZIP_decoder_executed:false,original_failure_reclassified:false};
}
