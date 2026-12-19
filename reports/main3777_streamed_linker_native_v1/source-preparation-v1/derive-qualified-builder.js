function deriveQualifiedMain3777NativeBuilder(recovery,qualified,identity,editWhole) {
"use strict";
const original=recovery.complete_image16_recovery.complete_current;
const recorded=recovery.complete_original_recording_four_edits;
if(identity(original).bytes!==18959 || identity(original).sha256!=="bd36a76f5f15b5473b5a75ce3317d8da31fc9bbea3aafaf76b681ea5503da6f2"
 ||recorded.complete_original!==original||recorded.edits.length!==4||recorded.current.sha256!=="a283bd03928f7c126eb23ee72edd5ca19c09811821f90ba6a66cf3f665fa5bfc")
 throw Error("exact original image16 and four original argument-recording edits");
const q=qualified;
if(!q||q.schema!=="heptatorch.main3777.fixed-actual-streamed-linker-qualification.v1"
 ||q.run_id!==50455917374||q.workflow_id!==460078825||q.head_sha!=="6fe9c58becbc23c47ffcf5c085bc89b1b7512f70"
 ||q.attempt!==1||!Number.isSafeInteger(q.job_id)||q.job_id<1
 ||!q.native||!Number.isSafeInteger(q.native.bytes)||q.native.bytes<=0||q.native.bytes>16777216
 ||!/^[0-9a-f]{64}$/.test(q.native.sha256)||q.native.sha256==="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68")
 throw Error("HOLD until the exact actually completed native gate and real native identity are bound");
const changes=recorded.edits.map(e=>({before:e.before,after:e.after}));
changes.push(
 {before:'"owners": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"',after:'"owners": "09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"'},
 {before:'LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"',after:'LINKER = "'+q.native.sha256+'"'},
 {before:'        bind(_PUBLIC32_LEDGER, _PUBLIC32_LEDGER_SHA)\n',after:'        bind(_PUBLIC32_LEDGER, _PUBLIC32_LEDGER_SHA)\n        bind(_STREAMED_QUALIFICATION_PATH, _STREAMED_QUALIFICATION_SHA)\n'},
 {before:'    report["actual_process_recording_derivation"] = _PUBLIC32_DERIVATION\n',after:'    report["actual_process_recording_derivation"] = _PUBLIC32_DERIVATION\n    report["qualified_streamed_linker_derivation"] = _STREAMED_QUALIFICATION_PROOF\n'}
);
const derived=editWhole(original,changes,identity);
if(derived.edits.length!==8||derived.complete_current.indexOf('"owners": "09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"')<0)throw Error("exact original-to-current Owner identity and complete explicit edits");
const ledger={schema:"heptatorch.main3777.qualified-streamed-native-builder-edits.v1",
 original:derived.original,current:derived.current,edits:derived.edits,
 original_image16_parent_preserved:true,Owner_support_unchanged:false,
 original_Owner_source:{bytes:19708,sha256:"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"},
 candidate_Owner_source:{bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"},
 exact_Owner_support_identity_rebound:true,
 qualified_native:q.native,actual_gate:{run_id:q.run_id,job_id:q.job_id,attempt:q.attempt,head_sha:q.head_sha},
 complete_global_inverse_equal:derived.whole_global_inverse_equal,
 complete_coordinate_inverse_equal:derived.whole_coordinate_inverse_equal};
return {complete_source:derived.complete_current,complete_derivation:derived,ledger,
 recorded_builder:derived.current,native_executed_by_generation:false,
 qualification_scope:"Fixed original native builder with the independently completed streamed-linker gate identity; current main3777 execution remains pending"};
}