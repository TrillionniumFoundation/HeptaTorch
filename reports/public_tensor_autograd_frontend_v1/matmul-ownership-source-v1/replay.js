async function replayMatmulPublic32Source(readBlob,U){
 return (async()=>{
 const manifestPin={"blob_sha":"543875e2d8dd6a951c8d86a53b5c72b0b28f605b","bytes":1669,"sha256":"c0740d5793cdd272786d23b6341601c4358092dc56a314ed03965d0b6eeaa978"};
 const received=new Map();
 async function get(pin){const old=received.get(pin.blob_sha);if(old!==undefined)return old;const raw=await readBlob(pin);if(typeof raw!=="string")throw Error("readBlob must return complete UTF8 string "+pin.blob_sha);const id=U.identity(raw);if(id.bytes!==pin.bytes||id.sha256!==pin.sha256)throw Error("whole source input identity "+pin.blob_sha);received.set(pin.blob_sha,raw);return raw;}
 const M=JSON.parse(await get(manifestPin));
 if(M.schema!=="heptatorch.public-tensor-matmul.source-replay-inputs.v1"||M.parent_publication!=="a0f0cbabe63c2bfc780357e76cf6e8eac4d91b3c")throw Error("fixed complete parent/replay schema");
 async function joined(indexPin){const index=JSON.parse(await get(indexPin));let raw="",at=0;for(let k=0;k<index.parts.length;k++){const p=index.parts[k];if(p.ordinal!==k||p.start!==at||p.end-p.start!==p.bytes||p.bytes>800000)throw Error("complete source part order/bound");raw+=await get(p);at=p.end;}const id=U.identity(raw);if(at!==index.identity.bytes||id.bytes!==index.identity.bytes||id.sha256!==index.identity.sha256)throw Error("whole reassembled source identity");return raw;}
 const raw=await joined(M.input_index),I=JSON.parse(raw),g=await get(M.assembly_generator),q=await get(M.reviewer);
 const R=new Function("return ("+g+");")()(I,U);
 const review=new Function("return ("+q+");")()(I,R,U);
 const roster=JSON.parse(await get(M.production_roster));
 if(roster.production.length!==33||roster.changed_count!==19||roster.unchanged_count!==14)throw Error("whole exact production population");
 for(const row of roster.production){const prod=await get(row);if(R.complete_files[row.path]!==prod)throw Error("entire generated and published source differ "+row.path);}
 if(Object.keys(R.complete_files).length!==roster.production.length)throw Error("undeclared source file");
 const derivedLedger=JSON.stringify({schema:"heptatorch.public-tensor-matmul.complete-final-production-changes.v1",parent_publication:R.parent_publication,complete_changes:R.complete_changes,all_other_production_unchanged:true},null,2)+"\n";
 const actualLedger=await joined(M.change_ledger_index);if(actualLedger!==derivedLedger)throw Error("complete all19 forward/inverse ledger differs");
 const result={schema:"heptatorch.public-tensor-matmul.complete-source-replay-result.v1",status:"PASS_COMPLETE_SOURCE_AND_ALL_THIRTY_THREE_FILES_ONLY",parent_publication:I.parent_publication,complete_assembly_checks:R.checks,complete_finite_source_review:review,complete_production_roster:roster.production,complete_input_identity:U.identity(raw),complete_final_change_ledger_identity:U.identity(actualLedger),whole_production_files_readback_equal:true,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false};
 const out=JSON.stringify(result,null,2)+"\n",expected=await get(M.expected_complete_result);
 if(out!==expected)throw Error("entire matmul source result not reproduced byte for byte");
 if(JSON.stringify(review,null,2)+"\n"!==await get(M.expected_complete_review))throw Error("whole finite source review differs");
 return result;
 })();
}
