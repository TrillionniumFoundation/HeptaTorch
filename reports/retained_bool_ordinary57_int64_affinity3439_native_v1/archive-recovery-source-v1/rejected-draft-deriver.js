function deriveRetainedInt643439Recovery(previous, original, basis, identity) {
 const fail=(ok,why)=>{if(!ok)throw Error(why);},ev=s=>new Function("return ("+s+");")();
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b),ledgers=[];
 const substitutions=[
  ["tools/retained3439_native_archive_recovery_v1","tools/retained_int64_3439_native_archive_recovery_v1"],
  ["hia-retained3439-native-archive-recovery.yml","hia-retained-int64-3439-native-archive-recovery.yml"],
  ["retained_bool_ordinary57_affinity_native3439_v1","retained_bool_ordinary57_int64_affinity_native3439_v1"],
  ["hia-retained-bool-ordinary57-affinity3439-native.yml","hia-retained-bool-ordinary57-int64-affinity3439-native.yml"],
  ["retained_boolordinary57_3439_affinity","retained_boolordinary57_int64_3439_affinity"],
  ["50426987819","50430604148"],["155590871709","155602844386"],
  ["459940730","459959619"],["17289162889","17290490473"],
  ["7be375092cf40d955485feec123b11cd28fb4f3f","7b105ca0e37a90bafe07d4a4aff632b30b747455"],
  ["149986694","165782401"],
  ["aff1070c31f8b913a523da34bd9a571b4c00859cdcf3aa059ef39762bb5284cb","6e21f63eb3ad697429720ff7c587396609ad0f879aecc3800181bc9a736b9ed9"],
  ["11299471","11299969"],
  ["e4c81b5cb6a2483aa82779ec85f02ef919bd1a6905d672f1f936ec4cd8851894","9e6dc820385807e5a357a23bd912653a3a339d33c03f1c5529ae83beb2d3cf51"],
  ["11b5c3a9d94200efb0bad013d8a768b346563fc7","43776e9adea842be141662ad1eeea4343699e0d7"],
  ["707657","715894"],
  ["f6f04d96affc4b7e22e49db428e9721df28821fe90b4697849089dabc3b365bc","d597b31ed08f1d4bd7e192aa7045227be121cbd8f5b44907306362b5d21dbb07"],
  ["admission/retained-composition/","admission/int64-composition/"],
  ["admission/processes/retained-compose/","admission/processes/int64-compose/"],
  ["76/repository","99/repository"],
  ["Object.keys(origGate.repository_inputs).length===76","Object.keys(origGate.repository_inputs).length===99"],
  ["original304 input","original327 input"],["original_bound_input_count:304","original_bound_input_count:327"],
  ["retained3439","retained-int64-3439"],["Retained3439","RetainedInt643439"],
  ["RETAINED3439","RETAINED_INT64_3439"],["NATIVE3439","NATIVEINT643439"],
  ["original3439","originalInt643439"],["failed3439","failedInt643439"]
 ];
 function transaction(source,label,pairs){
  fail(typeof source==="string","complete textual source "+label);
  const initial=source,edits=[];
  for(const [before,after]of pairs){
   const count=source.split(before).length-1;if(!count)continue;
   fail(before!==after&&!source.includes(after),"disjoint exact global edit "+label);
   let shift=0,cursor=0,positions=[];
   for(;;){let at=source.indexOf(before,cursor);if(at<0)break;
    positions.push({before_character:at,after_character:at+shift,before_byte:identity(source.slice(0,at)).bytes});
    shift+=after.length-before.length;cursor=at+before.length;
   }
   const next=source.split(before).join(after);
   for(const pos of positions)pos.after_byte=identity(next.slice(0,pos.after_character)).bytes;
   fail(next.split(after).join(before)===source,"whole global inverse "+label);
   let reverse=next;
   for(const pos of positions.slice().reverse()){
    fail(reverse.slice(pos.after_character,pos.after_character+after.length)===after,"coordinate interval "+label);
    reverse=reverse.slice(0,pos.after_character)+before+reverse.slice(pos.after_character+after.length);
   }
   fail(reverse===source,"whole coordinate inverse "+label);
   edits.push({before,after,count,input:identity(source),output:identity(next),positions});source=next;
  }
  const ledger={label,input:identity(initial),output:identity(source),edits,whole_forward_and_global_and_coordinate_inverse:true};
  ledgers.push(ledger);return source;
 }
 const transform=(s,label)=>transaction(s,label,substitutions);
 fail(previous.complete_production.namespace==="tools/retained3439_native_archive_recovery_v1","fixed reviewed original recovery namespace");
 const originalGate=JSON.parse(original.contract),originalRun=JSON.parse(original.run);
 fail(originalRun.id===50430604148&&originalRun.workflow_id===459959619,"actual fixed new run");
 fail(Object.keys(originalGate.base_inputs).length===215&&Object.keys(originalGate.local_inputs).length===12&&Object.keys(originalGate.repository_inputs).length===99,"all327 actual original inputs");
 const baseCode=transform(previous.complete_base_builder,"complete base builder"),
       assemblyCode=transform(previous.complete_assembly_program,"complete production assembly"),
       workflowCode=transform(previous.complete_workflow_program,"complete workflow generator"),
       receiver=transform(previous.complete_receiver,"complete receiver");
 const base=ev(baseCode)(basis,original,identity);
 const selection=previous.complete_production.contract.original_selected_members.map(s=>s.replace("admission/retained-composition/","admission/int64-composition/").replace("admission/processes/retained-compose/","admission/processes/int64-compose/"));
 fail(selection.length===72&&selection.filter((s,i)=>s!==previous.complete_production.contract.original_selected_members[i]).length===4,"exact four source-composition selection changes");
 const production=ev(assemblyCode)(base,original,receiver,selection,identity);
 const workflow=ev(workflowCode)(production,basis,identity);
 production.files[workflow.workflow_path]=workflow.source;
 production.workflow_derivation=workflow.derivation;
 production.complete_workflow_pins=workflow.complete_workflow_pins;

 function inheritedAmendment(prior,label,current,convert){
  const first=convert(prior.complete_original,label+" prior"),edits=[];let atSource=first;
  for(const old of prior.edits){
   const before=transform(old.before,label+" inherited before"),after=transform(old.after,label+" inherited after");
   const at=atSource.indexOf(before);
   fail(at>=0&&atSource.split(before).length===2,"unique inherited amendment "+label);
   edits.push({at,before,after});atSource=atSource.slice(0,at)+after+atSource.slice(at+before.length);
  }
  fail(atSource===current,"same inherited final amendment "+label);
  return {schema:transform(prior.schema,label+" schema"),input:identity(first),output:identity(current),edits,complete_original:first,complete_current:current,whole_forward_and_both_inverses:true};
 }
 const receiverAmendment=inheritedAmendment(previous.complete_receiver_final_edit,"receiver admission",receiver,transform);
 const actualPins=Object.fromEntries(Object.entries(production.files).sort(([a],[b])=>a.localeCompare(b)).map(([p,s])=>[p,identity(s)]));
 function hostTransform(source,label){
  let current=transform(source,label);
  const start=current.indexOf("const PINS="),end=current.indexOf("const DEPS=",start);
  fail(start>=0&&end>start,"whole host production pin block");
  const before=current.slice(start,end),after="const PINS="+JSON.stringify(actualPins,null,2)+";\n";
  return transaction(current,label+" all17 exact pins",[[before,after]]);
 }
 const hostCode=hostTransform(previous.complete_host_program,"complete host");
 const hostAmendment=inheritedAmendment(previous.complete_host_final_edit,"host pin freeze",hostCode,hostTransform);
 hostAmendment.actual_receive_called=false;
 const reviewCode=transform(previous.complete_source_review_program,"complete inherited source reviewer");
 const expectedHost=ev(hostCode)(identity).prepare({sources:production.files,dependencies:previous.complete_host_dependencies}).report;
 const subject={
  schema:"heptatorch.retained-int64-3439.native-archive-recovery.complete-source-package.v1",
  previous_publication_commit:"88cc895fcf260e4442b5120eff8f85d14e390125",
  previous_packet:{blob:"01a73c7b90ab134859f6b861f0a775625d49899f",bytes:1083006,sha256:"2807c668c65e649c3e01911aef7986e7240df2f3339f914eae5aaf25cdea3a61"},
  original_terminal_roster:{blob:"65f73617c4b2d9fc571a799fe19bc216cc75afa7",bytes:3320,sha256:"407856d51f4bd53b193d5a7dd67379e5d01d46e8cac7da1ea4625aec17a9f102"},
  base_packet:previous.base_packet,
  complete_base_builder:baseCode,complete_assembly_program:assemblyCode,complete_workflow_program:workflowCode,
  complete_original:original,complete_receiver:receiver,complete_receiver_final_edit:receiverAmendment,
  complete_production:production,complete_host_program:hostCode,
  complete_host_dependencies:previous.complete_host_dependencies,
  complete_host_dependency_pins:previous.complete_host_dependency_pins,
  complete_host_dependency_locators:previous.complete_host_dependency_locators,
  complete_host_original_strict152:previous.complete_host_original_strict152,
  complete_original_binary_population:previous.complete_original_binary_population,
  complete_expected_host_preparation:expectedHost,
  complete_source_review_program:reviewCode,
  complete_identity_utility:previous.complete_identity_utility,
  complete_host_final_edit:hostAmendment,
  complete_exact_profile_substitutions:substitutions,
  complete_profile_derivation:ledgers,
  authoring_boundary:{
   complete_fixed_original_log_received:true,actual_original_ZIP_received:false,
   actual_original_run_or_cold_report_received:false,
   actual_original_metadata_substitutes_for_reports:false,
   Python_executed:false,host_actual_receive_called:false,native_executed:false,Torch_executed:false,
   old_receiver_production_changed:false,original_failures_reclassified:false,qualification:"HOLD"
  }
 };
 fail(equal(subject.complete_production.contract.limits,previous.complete_production.contract.limits),"every original archive/transport limit unchanged");
 fail(subject.complete_production.files[production.namespace+"/original_zip_receiver.py"]===previous.complete_production.files[previous.complete_production.namespace+"/original_zip_receiver.py"],"whole ZIP implementation unchanged");
 fail(subject.complete_production.files[production.namespace+"/original_download_codec.py"]===previous.complete_production.files[previous.complete_production.namespace+"/original_download_codec.py"],"whole original HTTP/download/codec unchanged");
 fail(Object.keys(production.files).length===17,"complete17 new production files");
 return subject;
}
