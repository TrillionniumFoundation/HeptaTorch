function inspectPermuteSourceTerminal(metadata, raw, H) {
 const checks=[];
 function need(v,s){if(!v)throw Error(s);checks.push(s);}
 need(metadata.run.id===51048085638 && metadata.run.head_sha==="3b84f3c88f16295ee29aa0de4a888ec7c9dbe57b","exact immutable source run");
 need(metadata.run.status==="completed" && metadata.run.conclusion==="success","actual completed success");
 const jobs=metadata.jobs.jobs;
 need(jobs.length===1 && jobs[0].id===157612935221 && jobs[0].conclusion==="success","one exact successful actual source job");
 need(jobs[0].steps.every(s=>s.status==="completed"&&s.conclusion==="success"),"all setup execution binding artifact and cleanup steps successful");
 const whole=H.identity(raw);
 need(whole.blob_sha==="eca58a41edb742d2ee224258f8f06326bb18bb00"&&whole.bytes===55759&&whole.sha256==="8338fe94abdb4db584650a439afca3b140f8761de92de767a00417831d605747","whole actual terminal bytes");
 const observations=[];let offset=0;
 for(const [index,line] of raw.split("\n").entries()){
  const clean=line.replace(/^\d{4}-\d{2}-\d{2}T[0-9:.]+Z /,"");
  if(clean.startsWith("{")||clean.startsWith("COMPLETE_FIXED27_SOURCE_OBSERVATION ")){
   const json=clean.startsWith("{")?clean:clean.slice("COMPLETE_FIXED27_SOURCE_OBSERVATION ".length);
   try{const value=JSON.parse(json);if(value.status)observations.push({line:index+1,utf8_offset:offset,exact_line:line,value});}catch(e){throw Error("actual JSON result parse "+e.message);}
  }
  offset+=H.utf8(line+"\n").length;
 }
 const source=observations.filter(x=>x.value.status==="PASS_ACTUAL_CPYTHON_PERMUTE27_SOURCE_LOADERS_ONLY");
 const bound=observations.filter(x=>x.value.status==="PASS_ACTUAL_CPYTHON_FIXED27_COMPLETE_SOURCE_BINDING");
 need(source.length===1 && bound.length===1,"one real direct loader result and one real independent whole binding result");
 const a=source[0].value,b=bound[0].value;
 need(a.contexts===2&&b.contexts===2,"both actual Python loader contexts");
 need(a.report_bytes===b.report.bytes&&a.report_sha256===b.report.sha256,"actual report size and SHA reported identically at both stages");
 need(b.report.blob_sha==="212f847866d21b3b2cc5bc89f5dca5ddb35a7dc5"&&b.report.bytes===736884
  &&b.report.sha256==="41fe29ccc8519d945401262c61b69bb5354022def2d1c8aab340bde7f6a9b83e","exact CI-observed whole report identity");
 need(b.source_publication==="a24b1caec67232f57cc04624359bfe0aac4e1707","source publication is actual import-order snapshot");
 need(a.actual_native===false&&a.actual_Torch===false&&a.numeric_qualification===false
  &&b.actual_native===false&&b.actual_Torch===false&&b.numeric_qualification===false,"actual result remains SOURCE only");
 need(b.counts.reference_cases===27&&b.counts.native_per_cold===27&&b.counts.comparisons===54
  &&b.counts.processes===3&&b.counts.expected_refusals_per_cold===5,"fixed27 declaration scope, not executed numeric population");
 const artifacts=metadata.artifacts.artifacts;
 need(artifacts.length===1&&artifacts[0].id===17542773690&&artifacts[0].size_in_bytes===128835
  &&artifacts[0].expired===false,"actual complete SOURCE report artifact metadata");
 return {schema:"heptatorch.actual-r11-permute-source-terminal-review.v1",status:"PASS_ACTUAL_CPYTHON_SOURCE_ONLY",
  checks,check_count:checks.length,whole_terminal:whole,complete_observed_results:observations,
  actual_CPython_SOURCE:true,actual_native:false,actual_Torch:false,numeric_qualification:false,
  original_report_bytes_locally_downloaded:false,original_report_verified_inside_successful_CI:true,
  original_report_artifact:artifacts[0],scope:"Complete job terminal retained; report bytes live in original successful CI artifact"};
}
