function buildBool3435Application(input, identity, workflowBuilder) {
 const need=(x,m)=>{if(!x)throw Error(m)},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),p=JSON.parse(input.complete_provenance);
 const files={},stages=[];
 function derive(raw,ledger,label){
  need(same(identity(raw),ledger.original),"whole original "+label);let current=raw;
  for(let i=0;i<ledger.edits.length;i++){
   const e=ledger.edits[i];need(current.split(e.before).length===2&&current.indexOf(e.before)===e.at&&same(identity(current),e.before_source),"whole forward context "+label+"/"+i);
   current=current.slice(0,e.at)+e.after+current.slice(e.at+e.before.length);
   need(same(identity(current),e.after_source),"whole intermediate "+label+"/"+i);
  }
  need(same(identity(current),ledger.current),"whole result "+label);
  let global=current,coordinate=current;
  for(const e of ledger.edits.slice().reverse()){
   need(global.split(e.after).length===2&&coordinate.slice(e.at,e.at+e.after.length)===e.after,"exact inverse contexts "+label);
   global=global.replace(e.after,e.before);coordinate=coordinate.slice(0,e.at)+e.before+coordinate.slice(e.at+e.after.length);
  }
  need(global===raw&&coordinate===raw,"entire two original inverses "+label);
  stages.push({label,original:identity(raw),current:identity(current),edits:ledger.edits.length,whole_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true});
  return current;
 }
 for(const [name,chain]of Object.entries(p.complete_source_derivations)){
  let raw=p.complete_original_files[name];need(typeof raw==="string","complete original file "+name);
  for(let i=0;i<chain.length;i++)raw=derive(raw,chain[i],name+"/"+i);files[name]=raw;
 }
 for(const [name,row]of Object.entries(p.complete_new_literal_files)){need(!Object.hasOwn(files,name)&&same(identity(row.content),row.identity),"complete unique new literal "+name);files[name]=row.content;}
 files["archive.py"]=input.complete_original_archive;
 need(same(identity(files["archive.py"]),{bytes:9348,sha256:"392f63e3a6d421192f808b1c386bea5dafedf86b31c8015775cf931549cf7939"}),"whole unchanged original archive");
 files["cold-reader-edits.json"]=input.complete_cold_reader_edits;
 files["source-provenance.json"]=input.complete_provenance;
 for(const field of ["complete_new_Torch_exception_type_adjustment","complete_new_source_check_workflow_interface","complete_new_Torch_partial_actual_capture_preservation"]){
  const row=p[field];need(row&&derive(row.complete_original,row.derivation,"new-literal/"+field)===row.complete_current,"complete separately preserved new literal change");
 }
 const c=JSON.parse(input.complete_contract_template);
 need(c.source.bytes===11275915&&c.source.sha256==="b01d747c89c3fd15930322046b49e1010f1164ba3d8071ad82b9bcc06b9b2e72"&&c.qualification==="HOLD"&&c.runtime_qualified===false&&c.candidate_native===null&&c.actual_native_run===null&&c.actual_reference_run===null,"new exact3435 image qualification remains future");
 const keys=Object.keys(c.local_inputs);need(keys.length===21&&keys.every(k=>Object.hasOwn(files,k))&&Object.keys(files).length===21,"all21 current local inputs without omitted source");
 for(const k of keys)c.local_inputs[k]=identity(files[k]);c.source_provenance=identity(files["source-provenance.json"]);
 files["contract.json"]=JSON.stringify(c,null,2)+"\n";
 const ordered=Object.fromEntries(input.application_file_order.map(name=>[name,files[name]]));
 need(Object.keys(ordered).length===22&&Object.values(ordered).every(x=>typeof x==="string"),"exact22 application file population");
 const workflow=workflowBuilder({complete_parent_workflow:input.complete_parent_workflow,application_files:ordered,gate_files:input.complete_gate_files},identity);
 return {application_files:ordered,workflow,derivation_stages:stages,qualification:"HOLD",Python_executed:false,native_executed:false,Torch_executed:false};
}
