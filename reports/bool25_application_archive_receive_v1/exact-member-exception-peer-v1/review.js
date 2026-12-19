function reviewBoolExactMemberException(packet,driverRaw,contractRaw,U){
 "use strict";const I=typeof U==="function"?U:U.identity,checks=[];
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const need=(ok,name)=>{if(!ok)throw Error(name);checks.push({name,pass:true});};
 const d=packet.complete_derivations.receive,c=packet.complete_derivations.contract;
 need(d.complete_candidate===driverRaw&&c.complete_candidate===contractRaw,"complete independently fetched candidate files");
 need(same(I(driverRaw),{bytes:32212,sha256:"5c398242143515e11575b514a2a3b959364f1741e068c0cf29ae580796b2f385"}),"exact candidate driver");
 need(same(I(contractRaw),{bytes:21025,sha256:"44bfa51bb3920863ca9b255615b76c7fd6455d0a41343d3d28f01745df7f3474"}),"exact candidate contract");
 for(const [role,transaction]of Object.entries(packet.complete_derivations)){
  need(same(I(transaction.complete_original),transaction.original_identity),"whole original "+role);
  let value=transaction.complete_original;
  for(const edit of transaction.complete_edits){
   need(same(I(value),edit.before_whole),"whole before "+role+"/"+edit.label);
   need(value.slice(edit.start,edit.end)===edit.before&&edit.end===edit.start+edit.before.length,"complete source edit coordinate "+role+"/"+edit.label);
   need(value.indexOf(edit.before)===edit.start&&value.indexOf(edit.before,edit.start+edit.before.length)<0,"unique edit source "+role+"/"+edit.label);
   const next=value.slice(0,edit.start)+edit.after+value.slice(edit.end);
   need(same(I(next),edit.after_whole),"whole after "+role+"/"+edit.label);
   need(next.slice(edit.start,edit.candidate_end)===edit.after&&edit.candidate_end===edit.start+edit.after.length,"complete changed source coordinate "+role+"/"+edit.label);
   need(next.split(edit.after).length===2&&next.replace(edit.after,edit.before)===value,"whole unique global inverse "+role+"/"+edit.label);
   value=next;
  }
  need(value===transaction.complete_candidate&&same(I(value),transaction.candidate_identity),"whole candidate "+role);
  for(const edit of [...transaction.complete_edits].reverse()){
   need(value.slice(edit.start,edit.candidate_end)===edit.after,"coordinate inverse context "+role+"/"+edit.label);
   value=value.slice(0,edit.start)+edit.before+value.slice(edit.candidate_end);
  }
  need(value===transaction.complete_original,"whole coordinate inverse "+role);
 }
 const contract=JSON.parse(contractRaw),prior=JSON.parse(c.complete_original);
 need(same(contract.limits,prior.limits),"every original limit unchanged");
 for(const key of Object.keys(prior))need(same(contract[key],prior[key]),"complete previous contract field preserved "+key);
 need(Object.keys(contract).length===Object.keys(prior).length+1,"one additional exact exception field");
 const expected={path:"application/report.json",identity:{bytes:68518546,sha256:"b3ec02728fd704450aa56929f8f9abad29aab41e892b83b8eae3bdfdb08cc9cb"},
  manifest:{bytes:30113850,sha256:"9c71821df023a9f76daf4638f30a1a58978a39843c11537ef755dff9908a9e6c"},
  basis:{complete_selection_diagnostic:{bytes:45800,sha256:"ea3ebe4de6281c0f228be5a6c05a26b25e65231b18296c4226f766783c79171f"},selected_file_count:187,selected_original_bytes:195063103}};
 need(same(contract.exact_original_member_size_exception,expected)&&same(packet.complete_exact_exception,expected),"one complete original manifest/path/bytes/SHA identity exception");
 need(same(expected.manifest,contract.manifest),"exception manifest equals complete fixed original manifest");
 need(contract.limits.maximum_original_member_bytes===67108864&&expected.identity.bytes>67108864,"only known 68518546-byte original needs greater than unchanged64MiB");
 need(expected.basis.selected_file_count<=contract.limits.maximum_selected_file_count&&expected.basis.selected_original_bytes<=contract.limits.maximum_selected_original_bytes,"fixed diagnostic population remains within original global bounds");
 const pred='def original_member_within_limit(contract, name, actual):\n'+
 '    if actual["bytes"] <= contract["limits"]["maximum_original_member_bytes"]:\n'+
 '        return True\n'+
 '    exception = contract["exact_original_member_size_exception"]\n'+
 '    return (exception["manifest"] == contract["manifest"]\n'+
 '            and name == exception["path"]\n'+
 '            and actual == exception["identity"])\n\n';
 need(packet.complete_shared_python_predicate===pred&&driverRaw.split(pred).length===2,"exact seven-line shared predicate with three conjunctive whole bindings");
 need(driverRaw.match(/original_member_within_limit\(/g).length===3,"one declaration and exactly two call sites");
 function defs(raw){const all=[...raw.matchAll(/^def ([A-Za-z_]\w*)\(/gm)],out={};for(let n=0;n<all.length;n++){const a=all[n];let e=n+1<all.length?all[n+1].index:raw.length;const guard=raw.indexOf('\nif __name__',a.index);if(guard>=a.index&&guard<e)e=guard+1;out[a[1]]=raw.slice(a.index,e);}return out;}
 const before=defs(d.complete_original),after=defs(driverRaw);
 need(same(Object.keys(before),Object.keys(after).filter(n=>n!=="original_member_within_limit")),"all original functions and order preserved");
 for(const key of Object.keys(before))if(!["select","export"].includes(key))need(before[key]===after[key],"whole existing function preserved "+key);
 const oldSelect='original_member_bytes=all(rows[n]["identity"]["bytes"]<=limits["maximum_original_member_bytes"] for n in chosen)';
 const newSelect='original_member_bytes=all(original_member_within_limit(contract,n,rows[n]["identity"]) for n in chosen)';
 need(after.select.split(newSelect).length===2&&after.select.replace(newSelect,oldSelect)===before.select,"selection only substitutes one per-member predicate; complete count/total/selection unchanged");
 const oldExport='        need(len(raw)<=limits["maximum_original_member_bytes"],"whole report size bound without field removal")';
 const newExport='        need(original_member_within_limit(contract,\n'+
 '                 name[len("selected/"):] if name.startswith("selected/") else None, identity(raw)),\n'+
 '             "whole report size bound or exact original manifest/path/identity exception without field removal")';
 need(after.export.split(newExport).length===2&&after.export.replace(newExport,oldExport)===before.export,"export only substitutes one per-member predicate; parts/chunks/total/encoded all unchanged");
 const expectedRead='        if name.startswith("selected/"):\n'+
 '            original=selected_readback[name[len("selected/"):]]\n'+
 '            raw,physical=stable(output/name,original["identity"])\n'+
 '            need({k:str(v) for k,v in physical.items()}==original["current_transport_physical"],\n'+
 '                 "same full selected original file and physical identity before export")\n';
 need(after.export.includes(expectedRead)&&after.export.indexOf(expectedRead)<after.export.indexOf(newExport),"selected original SHA and seven physical fields validated before exception");
 need(newExport.includes('else None, identity(raw)')&&!newExport.includes('original["identity"]'),"nonselected files receive None and predicate receives recomputed full-byte identity");
 need(typeof expected.path==="string"&&expected.path!=="selected/"+expected.path,"fixed original relative path cannot equal Python None or prefixed path");
 need(driverRaw.includes('CONTRACT_PIN = '+JSON.stringify(I(contractRaw))),"entire new contract externally pinned by receiver");
 need(after.source_admission.includes("CONTRACT_PIN")&&after.source_admission.includes('stable(HERE/"source-contract.json",CONTRACT_PIN)'),"whole source contract admitted before any exception use");
 need(after.archive.includes('stable(outer/"manifest.json",contract["manifest"])')&&after.archive.includes("X.validate_manifest"),"selection obtains rows from entire independently pinned original manifest");
 need(after.archive.indexOf('stable(outer/"manifest.json",contract["manifest"])')<after.archive.indexOf("select(contract,rows,D,output)"),"full manifest identity dominates selection exception");
 need(after.export.includes('set(selected_readback)==set(selected)'),"complete selected physical binding population still checked");
 need(after.export.includes('stable(output/record["path"],record["identity"])==(raw,physical)'),"entire selected actual bytes and physical file remain checked through export EOF");
 const report={schema:"heptatorch.bool25.exact-member-exception-limited-source-peer.v1",
  status:"PASS_SOURCE_ONLY",check_count:checks.length,checks,
  complete_driver:I(driverRaw),complete_contract:I(contractRaw),complete_exception:expected,
  exact_known_overage_bytes:expected.identity.bytes-contract.limits.maximum_original_member_bytes,
  reviewed_call_sites:["select: complete original manifest row identity","export: complete stable selected raw-byte identity"],
  conclusion:"Original <=64MiB acceptance is unchanged. Above it, only the fixed original manifest/path/whole-byte identity conjunction can succeed; nonselected local files have no eligible path. Complete global limits remain unchanged.",
  source_scope_only:true,actual_diagnostic_bytes_independently_received_by_this_peer:false,
  metadata_negative_controls_repeated:false,generic_controls_repeated:false,
  Python_executed:false,receiver_executed:false,VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
 return report;
}
