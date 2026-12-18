function replayOrdinary57MergedLeafPublication(parentSource,executionInputRaw,actualReportRaw,dataReviewerCode,identity) {
 const need=(ok,m)=>{if(!ok)throw Error("ordinary57 publication replay: "+m);};
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 need(eq(identity(executionInputRaw),{bytes:1099006,sha256:"a494c2ea81273013692f51d3294b1f694ec106cacdd81bafad75382370182d87"}),"whole fixed execution input");
 need(eq(identity(actualReportRaw),{bytes:7237529,sha256:"1400c8de0df08b10d0e84437355e0cb3dad4d53843a049142dafda90987a34b1"}),"whole actual106-command report");
 need(eq(identity(dataReviewerCode),{bytes:14361,sha256:"1ab9da79e1720aa04d22363c14a2d7559cd6744d289b3681be7415f8ba0b36f5"}),"complete frozen corrected data reviewer");
 const input=JSON.parse(executionInputRaw),actual=JSON.parse(actualReportRaw);
 const composed=eval("("+input.complete_composer+")")(parentSource,JSON.stringify(input.complete_candidate_draft,null,2)+"\n",identity,input.complete_original_source_parser);
 need(JSON.stringify(composed.report)===JSON.stringify(input.complete_composition_report),"entire original source construction report and all3433 unchanged function pins reproduced");
 need(eq(identity(composed.source),input.complete_candidate_source_index.source),"entire candidate source reproduced");
 const derived=eval("("+input.complete_runner_generator+")")(input.complete_original_runner,identity);
 need(derived.runner===input.complete_runner&&JSON.stringify(derived.derivation)===JSON.stringify(input.complete_runner_derivation),"all13 complete runner transformations and inverse reproduced");
 const reviewed=eval("("+dataReviewerCode+")")(actual,input,identity),reviewRaw=JSON.stringify(reviewed,null,2)+"\n";
 need(eq(identity(reviewRaw),{bytes:322645,sha256:"be9a55c7b9bf15372900fe3170120b1a773eeb989def505b3b229b57e2098b50"}),"entire500434-check pure-data result reproduced");
 return{schema:"heptatorch.ordinary57-merged-leaf.publication-replay.v1",status:"PASS_COMPLETE_SOURCE_AND_ALREADY_EXECUTED_CASE5_DATA_REPLAY_ONLY",parent:identity(parentSource),candidate:identity(composed.source),source_composition:identity(JSON.stringify(composed.report,null,2)+"\n"),runner:identity(derived.runner),runner_edits:derived.derivation.stages.length,actual_report:identity(actualReportRaw),complete_data_review:identity(reviewRaw),data_checks:reviewed.checks,observations:reviewed.complete_original_Torch_field_comparison.complete_observation_pairs.length,original_Torch_fields:reviewed.complete_original_Torch_field_comparison.comparison_count,differences:reviewed.complete_original_Torch_field_comparison.differences.length,source_VM_reexecuted:false,native_executed:false,Torch_reexecuted:false,qualification:"HOLD"};
}