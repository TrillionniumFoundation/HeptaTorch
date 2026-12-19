function createRetainedInt643439RecoveryReplay(){
 function need(ok,why){if(!ok)throw Error(why);}
 const ev=s=>new Function("return ("+s+");")();
 function build(packet){
  const subject=packet.complete_subject,U=new Function(subject.complete_identity_utility)();
  const host=ev(subject.complete_host_program)(U.identity);
  return {U,host,inputs:{sources:subject.complete_production.files,dependencies:subject.complete_host_dependencies}};
 }
 async function replay(packet,readBlob){
  need(typeof readBlob==="function","whole immutable input reader");
  const made=build(packet),subject=packet.complete_subject,id=made.U.identity;
  const inputs=await Promise.allSettled([readBlob(subject.previous_packet.blob),readBlob(subject.base_packet.blob),readBlob(subject.original_terminal_roster.blob)]);
  for(let i=0;i<inputs.length;i++)need(inputs[i].status==="fulfilled"&&typeof inputs[i].value==="string","complete immutable input "+i);
  const raw=inputs.map(x=>x.value),pins=[subject.previous_packet,subject.base_packet,subject.original_terminal_roster];
  for(let i=0;i<raw.length;i++){const got=id(raw[i]);need(got.bytes===pins[i].bytes&&got.sha256===pins[i].sha256,"whole immutable source identity "+i);}
  const previous=JSON.parse(raw[0]),basis=JSON.parse(raw[1]),roster=JSON.parse(raw[2]);
  const originalMap={archive:"source/archive.py",common:"source/common.py",contract:"source/contract.json",workflow:"source/workflow.json",run:"run.json",jobs:"jobs.json",artifacts:"artifacts.json",receipt:"receipt.json"};
  const prefix="reports/retained_bool_ordinary57_int64_affinity3439_native_v1/actual-50430604148/";
  for(const [key,name]of Object.entries(originalMap)){
   const matches=roster.files.filter(x=>x.path===prefix+name);need(matches.length===1,"unique complete actual input "+name);
   const got=id(subject.complete_original[key]);need(got.bytes===matches[0].bytes&&got.sha256===matches[0].sha256,"whole received actual source/metadata "+name);
  }
  const reproduced=ev(packet.complete_profile_deriver)(previous,subject.complete_original,basis,id);
  const expected={...subject};delete expected.complete_expected_source_review;
  need(JSON.stringify(reproduced)===JSON.stringify(expected),"entire new profile object and every complete derivation exactly reproduced");
  const review=ev(subject.complete_source_review_program)(subject,basis,made.U);
  need(JSON.stringify(review)===JSON.stringify(subject.complete_expected_source_review),"entire169 source and host preparation result exactly reproduced");
  const unchanged=Object.keys(previous.complete_production.contract.limits);
  need(JSON.stringify(previous.complete_production.contract.limits)===JSON.stringify(subject.complete_production.contract.limits),"all original limits exactly retained");
  return {schema:"heptatorch.retained-int64-3439.native-archive-recovery.full-replay.v1",
   status:"PASS_COMPLETE_SOURCE_DERIVATION_AND_HOST_PREPARATION_ONLY",
   complete_source_review:review,complete_source_review_identity:id(JSON.stringify(review,null,2)+"\n"),
   complete_profile_derivation_identity:id(JSON.stringify(subject.complete_profile_derivation,null,2)+"\n"),
   complete_original_packet_identity:id(raw[0]),complete_base_packet_identity:id(raw[1]),complete_actual_roster_identity:id(raw[2]),
   all_eight_actual_inputs_bound:true,unchanged_original_limit_keys:unchanged,
   actual_receive_called:false,Python_executed:false,native_executed:false,Torch_executed:false,
   original_failure_reclassified:false,qualification:"HOLD"};
 }
 return Object.freeze({replay,build});
}
