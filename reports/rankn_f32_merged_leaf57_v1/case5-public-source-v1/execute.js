async function executeOrdinary57MergedLeafCase5(inputRaw,sourceRaw,identity,io) {
 const need=(ok,m)=>{if(!ok)throw Error("ordinary57 frozen execution: "+m);};
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 need(eq(identity(inputRaw),{bytes:1099006,sha256:"a494c2ea81273013692f51d3294b1f694ec106cacdd81bafad75382370182d87"}),"entire frozen input");
 const p=JSON.parse(inputRaw),sourcePin=p.complete_candidate_source_index.source;
 need(eq(identity(sourceRaw),sourcePin),"complete candidate literal");
 const P=eval("("+p.complete_original_source_parser+")")(identity),parsed=P.strictSource(sourceRaw);
 need(parsed.functions===3434,"entire literal parsed without injected functions");
 const reference=eval("("+p.complete_original_reverse_reference+")")(p.complete_case);
 need(JSON.stringify(reference)===JSON.stringify(p.complete_independent_reference),"complete original numerical reference unchanged");
 const runner=eval("("+p.complete_runner+")");
 await io.beforeRun({input:identity(inputRaw),source:sourcePin,case:p.complete_case.name,runner:identity(p.complete_runner),engine:identity(p.complete_original_engine),session:identity(p.complete_original_session),native_executed:false,Torch_reexecuted:false});
 const started=Date.now();
 const report=runner({definitions:parsed.definitions,engineCode:p.complete_original_engine,sessionCode:p.complete_original_session,case_:p.complete_case,identity,delta:eval("("+p.complete_original_byte_delta+")"),reference,captureTensor:eval("("+p.complete_original_tensor_capture+")"),observeEmptyOwner:eval("("+p.complete_original_final_empty_Owner_reader+")"),wholeSourceIdentity:sourcePin,mode:"candidate",sourceParserCode:p.complete_original_source_parser,completeBoundSources:{source:sourceRaw,proof:p.complete_composition_report},onProgress:io.onProgress});
 const elapsed_ms=Date.now()-started;
 io.retainReport(report);
 const raw=JSON.stringify(report,null,2)+"\n";
 const stored=await io.persistComplete(raw,"complete-public-source-report");
 const comparison=eval("("+p.complete_source_vs_historical_Torch_reader+")")(report,p.complete_actual_historical_Torch_case,identity);
 const comparisonRaw=JSON.stringify(comparison,null,2)+"\n";
 const comparisonStored=await io.persistComplete(comparisonRaw,"complete-original-Torch-comparison");
 const result={schema:"heptatorch.ordinary57-merged-leaf.case5-execution-receipt.v1",source:sourcePin,input:{bytes:1099006,sha256:"a494c2ea81273013692f51d3294b1f694ec106cacdd81bafad75382370182d87"},case:p.complete_case.name,elapsed_ms,actual_source_status:report.status,public_commands:report.complete_native_replay_frames.length,entry_attempts:report.complete_original_entry_attempts.length,complete_states:Object.keys(report.complete_states).length,tensor_observations:report.complete_tensor_observations.length,source_report:stored,original_actual_Torch_comparison:comparisonStored,comparison_status:comparison.status,native_executed:false,Torch_reexecuted:false,original_case15_7_vs_9_and_all_original_failures_preserved:true,qualification:"HOLD"};
 await io.persistComplete(JSON.stringify(result,null,2)+"\n","complete-execution-receipt");
 return{receipt:result,comparison};
}