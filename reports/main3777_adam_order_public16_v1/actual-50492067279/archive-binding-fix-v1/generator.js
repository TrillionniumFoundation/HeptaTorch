function deriveAdam16ArchiveExactBinding(input,U){
 const need=(x,m)=>{if(!x)throw Error("Adam16 archive binding derivation: "+m);};
 const out={},ledgers=[];
 const bindingPin=U.identity(input.current_build_admission),oldArchive=input.original_archive;
 const oldLiteral=oldArchive.match(/^BINDING=(\{[^\n]+\})$/m);need(oldLiteral,"exact one old archive BINDING row");
 const oldBinding=JSON.parse(oldLiteral[1]);
 need(oldBinding.bytes===12073&&oldBinding.sha256==="41cd89298493c6cb83bd9d8f5d6e8ab22eb7e41bca9e279f6445f667377887c1","old exact stale direct consumer");
 need(bindingPin.bytes===13308&&bindingPin.sha256==="3f2a34d73fabcbb436594ab67ef9bdae623036e9c45fbbdc145592bff0d64fbe","full actual current context-fixed build reader");
 const changed=(path,raw,steps)=>{
  const complete_before=raw, edits=[];
  for(const [label,before,after,count]of steps){
   need(before!==after&&raw.split(before).length-1===count&&!raw.includes(after),"exact source edit "+label);
   const prior=raw,positions=[];let from=0,delta=0;
   while(true){const at=prior.indexOf(before,from);if(at<0)break;positions.push({before_byte_offset:U.utf8(prior.slice(0,at)).length,after_byte_offset:U.utf8(prior.slice(0,at)).length+delta});delta+=U.utf8(after).length-U.utf8(before).length;from=at+before.length;}
   raw=prior.split(before).join(after);
   need(raw.split(after).join(before)===prior,"global exact inverse "+label);
   let inverse=raw;for(const p of [...positions].reverse()){need(inverse.slice(p.after_byte_offset,p.after_byte_offset+after.length)===after,"coordinate match "+label);inverse=inverse.slice(0,p.after_byte_offset)+before+inverse.slice(p.after_byte_offset+after.length);}
   need(inverse===prior,"whole coordinate inverse "+label);
   edits.push({label,before,after,count,positions,input:U.identity(prior),output:U.identity(raw)});
  }
  ledgers.push({path,input:U.identity(complete_before),output:U.identity(raw),complete_before,complete_after:raw,edits});
  out[path]=raw;return raw;
 };
 const ns="tests/main3777_adam_order_public16_v1";
 const archive=changed(ns+"/archive.py",oldArchive,[["Only bind the complete current build reader",oldLiteral[0],"BINDING="+JSON.stringify(bindingPin),1]]);
 const contract=changed(ns+"/contract.json",input.original_contract,[["Archive source identity only",U.identity(oldArchive).sha256,U.identity(archive).sha256,1]]);
 const oldContract=JSON.parse(input.original_contract),newContract=JSON.parse(contract);
 const restored=JSON.parse(contract);restored.files["archive.py"]=oldContract.files["archive.py"];
 need(JSON.stringify(restored)===JSON.stringify(oldContract),"all other complete original contract values untouched");
 need(newContract.files["archive.py"].bytes===U.identity(archive).bytes,"original archive byte length unchanged");
 const wf=changed(input.workflow_path,input.original_workflow,[
 ["One complete workflow archive input pin",U.identity(oldArchive).sha256,U.identity(archive).sha256,1],
 ["Whole application contract pin and both actual CLIs",U.identity(input.original_contract).sha256,U.identity(contract).sha256,3]]);
 return {schema:"heptatorch.main3777-adam16.actual50492067279.archive-binding-fix.v1",
  original_run:50492067279,original_job:155796647099,original_head:"b8019f2040c0902b457d20ef266fa64ae16a77cf",
  files:out,complete_source_edits:ledgers,complete_current_build_reader:bindingPin,old_stale_binding:oldBinding,
  original_case_objects_changed:false,original_numeric_or_refusal_predicates_changed:false,
  original_resource_budgets_changed:false,original_workflow_order_or_conditions_changed:false,
  original_failures_replaced:false,Python_executed:false,application_executed:false,qualification:"SOURCE_ONLY"};
}
