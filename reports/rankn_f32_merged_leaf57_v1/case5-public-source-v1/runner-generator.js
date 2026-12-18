function deriveOrdinary57MergedLeafRunner(original,identity) {
 const need=(ok,m)=>{if(!ok)throw Error("ordinary57 runner derivation: "+m);};
 need(JSON.stringify(identity(original))===JSON.stringify({bytes:17663,sha256:"28730a2d2ec41390d9e41499c91ae2d9d6172e0535da22ddde2ada4b4400ed86"}),"complete frozen3394 original runner");
 const specifications=[
 ["function runCurrent3394NonretainingMatmulCase(input)","function runOrdinary57MergedLeafCase(input)","isolated function name"],
 ['only complete current3394 candidate execution is supported','only complete ordinary57 merged-leaf candidate execution is supported','explicit candidate identity scope'],
 ['proof.status==="PASS_COMPLETE_CURRENT3394_HOSTED_SOURCE_ONLY"','proof.status==="PASS_COMPLETE_HOSTED_SOURCE_COMPOSITION_ONLY"','complete exact one-function source construction proof'],
 ['entire current3394 construction proof required','entire ordinary57 merged-leaf construction proof required','source proof description'],
 ['const fixedParent={bytes:11123221,sha256:"d2227485e76ed2a8077490b33231f996a6254da4c4ed603674e28636841c7c94"},fixedCandidate={bytes:11128797,sha256:"01890199ff35fad722a10f2a169d237a528557966e244493c21b39d7d9d2c103"};',
  'const fixedParent={bytes:11274792,sha256:"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"},fixedCandidate={bytes:11274789,sha256:"d67b1010b771496827406ba44cb6521d95f712a911c916b9613de875b3c2bff8"};','complete parent and candidate full-source pins'],
 ['exact immutable complete current3393/current3394 identities','exact immutable complete current3434/ordinary57 merged-leaf identities','source lineage description'],
 ['const admittedRaw=mode==="parent"?input.completeBoundSources.parent:input.completeBoundSources.source,requiredSource=mode==="parent"?fixedParent:fixedCandidate;',
  'const admittedRaw=input.completeBoundSources.source,requiredSource=fixedCandidate;','the existing candidate-only mode admits only the exact candidate bytes'],
 ['parsedSource.functions===(mode==="parent"?3393:3394)','parsedSource.functions===3434','complete count fixed at unchanged3434'],
 ['/^ranknretain_v1_|','/^ranknf32dag_|^ranknretain_v1_|','coverage only: record existing DAG branches and calls'],
 ['schema:"heptatorch.current3394-matmul-nonretaining.complete-public-source-case.v1",status:"PASS_COMPLETE_FINITE_CURRENT3394_NONRETAINING_PUBLIC_SOURCE_MODEL"',
  'schema:"heptatorch.ordinary57-merged-leaf.complete-public-source-case.v1",status:"PASS_COMPLETE_FINITE_ORDINARY57_MERGED_LEAF_PUBLIC_SOURCE_MODEL"','actual source-only success schema'],
 ['schema:"heptatorch.current3394-matmul-nonretaining.complete-public-source-case.v1",status:"FAIL_COMPLETE_FINITE_CURRENT3394_NONRETAINING_PUBLIC_SOURCE_MODEL"',
  'schema:"heptatorch.ordinary57-merged-leaf.complete-public-source-case.v1",status:"FAIL_COMPLETE_FINITE_ORDINARY57_MERGED_LEAF_PUBLIC_SOURCE_MODEL"','actual source-only failure schema'],
 ['active_nonleaf_retention_enabled_in_this_case:false,whole_current3394:true','active_nonleaf_retention_enabled_in_this_case:false,whole_ordinary57_merged_leaf_candidate:true','success scope'],
 ['actual_received_whole_HIA_source_model:true,whole_current3394:true','actual_received_whole_HIA_source_model:true,whole_ordinary57_merged_leaf_candidate:true','failure scope']
 ];
 let raw=original;const stages=[];
 for(const[before,after,reason]of specifications){
  const offset=raw.indexOf(before);need(offset>=0&&raw.split(before).length===2,"one whole literal: "+reason);
  const previous=raw;raw=previous.slice(0,offset)+after+previous.slice(offset+before.length);
  need(previous.replace(before,after)===raw,"global forward: "+reason);
  need(raw.slice(0,offset)+before+raw.slice(offset+after.length)===previous,"positional inverse: "+reason);
  need(raw.split(after).length===2&&raw.replace(after,before)===previous,"global inverse: "+reason);
  stages.push({reason,offset,before,after,original:identity(previous),derived:identity(raw),global_forward:true,positional_forward:true,global_inverse:true,positional_inverse:true});
 }
 let undone=raw;for(const e of stages.slice().reverse()){need(JSON.stringify(identity(undone))===JSON.stringify(e.derived),"inverse stage pin");undone=undone.slice(0,e.offset)+e.before+undone.slice(e.offset+e.after.length);}
 need(undone===original,"every original public operation, expectation, limit, capture and lifecycle byte restored");
 return{runner:raw,derivation:{schema:"heptatorch.ordinary57-merged-leaf.runner-whole-derivation.v1",original:identity(original),derived:identity(raw),stages,complete_inverse:true,fixture_expected_outputs_changed:false,public_frame_logic_changed:false,engine_or_session_changed:false,limits_changed:false}};
}