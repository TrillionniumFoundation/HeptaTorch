async function replayLosslessJsonArraySinkPackage(packet,readBlobRawString,U) {
 "use strict";
 const checks=[],need=(ok,label)=>{if(!ok)throw Error("array-sink package: "+label);checks.push(label);};
 need(packet&&packet.schema==="heptatorch.lossless-json-array-sink.replay-inputs.v1","exact source package schema");
 need(typeof readBlobRawString==="function"&&typeof U.identity==="function","whole immutable reader and identity");
 const names=["original-lossless-json.js","derive.js","reader.js","derivation.json","checks.js","checks.json","review-original94.js","exact-pretty-json.js","read-original-file.js","identity.js","README.md","history/initial-reader.js","history/initial-derive.js","history/initial-derivation.json","history/initial-checks.json","history/fixed-bound-correction.json","history/authoring-syntax-note.json","original94-inputs.json","actual-original94-review.json"];
 need(JSON.stringify(packet.files.map(x=>x.name))===JSON.stringify(names),"complete ordered nineteen-file package");
 const files={},readbacks=[];
 for(const row of packet.files){
  need(/^[0-9a-f]{40}$/.test(row.blob)&&Number.isSafeInteger(row.bytes)&&row.bytes>=0&&/^[0-9a-f]{64}$/.test(row.sha256),"complete immutable source pin "+row.name);
  const raw=await readBlobRawString(row.blob);need(typeof raw==="string","whole text "+row.name);
  const id=U.identity(raw);need(id.bytes===row.bytes&&id.sha256===row.sha256,"whole identity "+row.name);
  files[row.name]=raw;readbacks.push({...row,whole_received:true});
 }
 const compare=(a,b,label)=>need(a===b,label);
 const derive=raw=>new Function(raw+"\nreturn deriveLosslessJsonArraySink;")();
 const check=new Function(files["checks.js"]+"\nreturn checkLosslessJsonArraySink;")();
 const old=derive(files["history/initial-derive.js"])(files["original-lossless-json.js"],U.identity);
 const current=derive(files["derive.js"])(files["original-lossless-json.js"],U.identity);
 compare(old.source,files["history/initial-reader.js"],"entire initial reader reproduced");
 compare(current.source,files["reader.js"],"entire fixed reader reproduced");
 compare(JSON.stringify(old.report,null,2)+"\n",files["history/initial-derivation.json"],"entire initial derivation reproduced");
 compare(JSON.stringify(current.report,null,2)+"\n",files["derivation.json"],"entire fixed derivation reproduced");
 need(old.report.whole_forward_and_reverse&&current.report.whole_forward_and_reverse,"both whole original-parser inverses");
 const oldChecks=check(files["original-lossless-json.js"],old.source,U.identity),currentChecks=check(files["original-lossless-json.js"],current.source,U.identity);
 compare(JSON.stringify(oldChecks,null,2)+"\n",files["history/initial-checks.json"],"entire historical bounded suite reproduced");
 compare(JSON.stringify(currentChecks,null,2)+"\n",files["checks.json"],"entire current bounded suite reproduced");
 need(oldChecks.checks===223&&currentChecks.checks===223,"exact bounded populations without qualification inflation");
 const correction=JSON.parse(files["history/fixed-bound-correction.json"]);
 let code=files["history/initial-derive.js"];
 for(const edit of correction.complete_generator_edits){
  need(JSON.stringify(U.identity(code))===JSON.stringify(edit.original),"whole generator before "+edit.label);
  need(code.indexOf(edit.before)===edit.at&&code.split(edit.before).length===2,"unique exact generator coordinate "+edit.label);
  code=code.slice(0,edit.at)+edit.after+code.slice(edit.at+edit.before.length);
  need(JSON.stringify(U.identity(code))===JSON.stringify(edit.current),"whole generator after "+edit.label);
 }
 compare(code,files["derive.js"],"complete corrected generator");
 for(const edit of correction.complete_generator_edits.slice().reverse()){
  need(code.slice(edit.at,edit.at+edit.after.length)===edit.after,"exact inverse coordinate "+edit.label);
  code=code.slice(0,edit.at)+edit.before+code.slice(edit.at+edit.after.length);
 }
 compare(code,files["history/initial-derive.js"],"entire initial generator recovered");
 const parseOld=new Function(old.source)(),parseCurrent=new Function(current.source)();
 const firstOptions=JSON.parse(JSON.stringify(correction.initial_options));let oldDelivered=0;
 const oldResult=parseOld(correction.fixture,firstOptions,()=>{oldDelivered++;firstOptions.maximumElementCharacters=correction.fixture.length;});
 need(oldDelivered===correction.old_delivered_elements&&oldResult.stats.complete_parse===correction.old_original_complete_parse,"actual historical callback-bound behavior preserved");
 const nextOptions=JSON.parse(JSON.stringify(correction.initial_options));let currentDelivered=0,currentError=null;
 try{parseCurrent(correction.fixture,nextOptions,()=>{currentDelivered++;nextOptions.maximumElementCharacters=correction.fixture.length;});}catch(error){currentError=String(error);}
 need(currentDelivered===correction.new_delivered_elements&&currentError===correction.new_error,"fixed initial cap refuses later oversized element");
 const actual=JSON.parse(files["actual-original94-review.json"]),inputs=JSON.parse(files["original94-inputs.json"]);
 const readerIdentity=U.identity(files["reader.js"]);
 need(actual.parser.bytes===readerIdentity.bytes&&actual.parser.sha256===readerIdentity.sha256,"recorded actual94 uses exact fixed reader");
 need(actual.complete_cases===94&&actual.complete_case_hash_matches===94&&actual.complete_case_rows.length===94,"complete recorded94 case identities present");
 need(actual.all_parse_statistics_exact===true&&JSON.stringify(actual.original_full_parse_statistics)===JSON.stringify(actual.current_full_parse_statistics),"whole recorded actual parse statistics");
 need(actual.raw_input_text_retained===true&&actual.selected_case_objects_retained_after_callback===false&&actual.peak_memory_measured===false,"exact materialization and measurement scope");
 need(inputs.complete_original_native_part_readbacks.length===25&&inputs.actual_large_report_read_completed===true,"complete recorded original25-part intake");
 need(typeof new Function(files["review-original94.js"]+"\nreturn reviewOriginal94WithArraySink;")()==="function","complete actual reviewer syntax");
 return {
  schema:"heptatorch.lossless-json-array-sink.source-package-replay.v1",
  status:"PASS_COMPLETE_SOURCE_REPLAY_AND_FIXED_BOUND_HISTORY",
  current_bounded_checks:currentChecks.checks,historical_bounded_checks:oldChecks.checks,
  replay_checks:checks.length,complete_checks:checks,complete_file_readbacks:readbacks,
  current_derivation:U.identity(files["derivation.json"]),current_bounded_result:U.identity(files["checks.json"]),
  complete_fixed_bound_reexecution:{old_delivered:oldDelivered,old_complete_parse:oldResult.stats.complete_parse,current_delivered:currentDelivered,current_error:currentError},
  original94_actual_result:U.identity(files["actual-original94-review.json"]),
  recorded_actual94_review_complete:true,actual_large_report_reexecuted_in_this_replay:false,
  native_executed:false,Torch_executed:false,numerical_oracle_executed:false,peak_memory_measured:false
 };
}
