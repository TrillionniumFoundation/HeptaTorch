function deriveFixed1071Window2OuterWrapper(before,U){
"use strict";
const expected={"bytes":4316,"sha256":"d5fb1698bd34f6cb8436f27e3610a2822456c351171ee724a2360e298f57e370"};
const id=U.identity(before);
if(id.bytes!==expected.bytes||id.sha256!==expected.sha256)throw Error("exact original window1 complete bytes");
let after=before;const edits=[];
function edit(old,next,count=1){const n=after.split(old).length-1;if(n!==count)throw Error("W2 wrapper exact edit count "+n+" != "+count+" for "+old);const previous=after;after=after.split(old).join(next);edits.push({ordinal:edits.length,complete_before_fragment:old,complete_after_fragment:next,occurrences:count,before_identity:U.identity(previous),after_identity:U.identity(after)});}
edit("runMain3908Fixed1071Window1ActualOnce","runMain3908Fixed1071Window2ActualOnce");
edit("R1071:WINDOW1_OUTER_ONCE","R1071:WINDOW2_OUTER_ONCE");
edit("window2_started:false","window3_started:false");
edit("FIXED1071_ACTUAL_WINDOW:1","FIXED1071_ACTUAL_WINDOW:2",2);
edit("window1","window2",5);
edit("input.window_input.window!==1","input.window_input.window!==2");
edit('for(let i=254;i<=507;i++){const p=io.load("R1071:PART:"+i),f=io.load("R1071:WHOLE_FILE:"+i);if(p)parts.push({ordinal:i,...p});if(f)files.push({ordinal:i,...f});}','for(let i=508;i<=704;i++){const p=io.load("R1071:PART:"+i);if(p)parts.push({ordinal:i,...p});}\n for(let i=508;i<=687;i++){const f=io.load("R1071:WHOLE_FILE:"+i);if(f)files.push({ordinal:i,...f});}');
for(const name of ["WINDOW_RESULT_PENDING","WINDOW_FAILURE_PENDING","WINDOW_FAILURE_EXPORT_ERROR","WINDOW_IO_PENDING"])edit("R1071:"+name+":1","R1071:"+name+":2");
edit("FAIL_OUTER_WINDOW1_RECEPTION_STOPPED","FAIL_OUTER_WINDOW2_RECEPTION_STOPPED");
edit("original_window0_restarted:false","original_windows0_and1_restarted:false");
let inverse=after;for(const e of edits.slice().reverse()){const n=inverse.split(e.complete_after_fragment).length-1;if(n!==e.occurrences)throw Error("inverse multiplicity "+e.ordinal);inverse=inverse.split(e.complete_after_fragment).join(e.complete_before_fragment);}
if(inverse!==before)throw Error("whole wrapper inverse mismatch");
const fn=new Function("return ("+after+");")();if(typeof fn!=="function")throw Error("wrapper not a function");
return{schema:"heptatorch.main3908.fixed1071.window2-outer-wrapper-source-derivation.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_ONLY_NO_START",complete_parent:{blob_sha:"060a12f2551b39d852ef9c14a5fb1150761bb898",...id},complete_before:before,complete_after:after,complete_edits:edits,complete_original_recovered_by_inverse:inverse===before,complete_new_identity:U.identity(after),source_factory_constructed_only:true,wrapper_executed:false,actual_START_created:false,expected_part_range:[508,704],expected_finishing_whole_file_range:[508,687],deferred_whole_file:688,next_window_prior_part:704};
}
