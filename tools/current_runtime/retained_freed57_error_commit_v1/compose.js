function composeRetainedFreed57ErrorCommit(parentSource,originalOwner,helpers,candidateOwner,contract,identity) {
 const need=(x,m)=>{if(!x)throw Error("retained freed57 composition: "+m);};
 const exact=(raw,pin,label)=>{const got=identity(raw);need(got.bytes===pin.bytes&&got.sha256===pin.sha256,label);};
 need(contract.schema==="HEPTATORCH_RETAINED_FREED57_ERROR_COMMIT_CONTRACT_V1","fixed contract schema");
 exact(parentSource,contract.parent_source,"complete original3434 source");
 exact(originalOwner,contract.parent_Owner,"complete original Owner");
 exact(helpers,contract.helpers,"complete four helper bytes");
 exact(candidateOwner,contract.candidate_Owner,"complete candidate Owner");
 need(parentSource.endsWith("\nend\n")&&helpers.startsWith("fn ")&&helpers.endsWith("\nend\n"),"exact contiguous HIA append boundary");
 const parentNames=[...parentSource.matchAll(/^fn (\w+)\(/gm)].map(m=>m[1]);
 const helperNames=[...helpers.matchAll(/^fn (\w+)\(/gm)].map(m=>m[1]);
 need(parentNames.length===3434&&new Set(parentNames).size===3434,"complete original function population");
 need(JSON.stringify(helperNames)===JSON.stringify(contract.helper_names)&&helperNames.every(n=>!parentNames.includes(n)),"four disjoint helpers");
 let derivedOwner=originalOwner;for(const edit of contract.complete_Owner_derivation.edits){exact(derivedOwner,edit.whole_before,"whole original Owner edit");need(derivedOwner.slice(edit.offset,edit.offset+edit.before.length)===edit.before&&derivedOwner.split(edit.before).length===2,"unique exact Owner source edit");derivedOwner=derivedOwner.slice(0,edit.offset)+edit.after+derivedOwner.slice(edit.offset+edit.before.length);exact(derivedOwner,edit.whole_after,"whole derived Owner edit");}
 need(derivedOwner===candidateOwner,"complete generated Owner");
 let local=candidateOwner,global=candidateOwner;for(const edit of [...contract.complete_Owner_derivation.edits].reverse()){need(local.slice(edit.offset,edit.offset+edit.after.length)===edit.after,"complete coordinate inverse");local=local.slice(0,edit.offset)+edit.before+local.slice(edit.offset+edit.after.length);need(global.split(edit.after).length===2,"unique inverse source");global=global.replace(edit.after,edit.before);}
 need(local===originalOwner&&global===originalOwner,"both whole Owner inverses");
 const source=parentSource+helpers;exact(source,contract.candidate_source,"complete candidate3438 source");
 need(source.slice(0,-helpers.length)===parentSource,"entire parent source inverse");
 return {source,owners:candidateOwner,report:{status:"COMPLETE_SOURCE_COMPOSITION_ONLY_EXECUTION_PENDING",parent_source:identity(parentSource),candidate_source:identity(source),parent_functions:3434,candidate_functions:3438,all3434_parent_body_bytes_and_order_unchanged:true,complete_source_inverse:true,parent_Owner:identity(originalOwner),candidate_Owner:identity(candidateOwner),whole_Owner_forward_and_dual_inverses:true,new_helpers:helperNames,new_HIA_executed:false,native_executed:false,Torch_executed:false,Bool3435_composed:false}};
}