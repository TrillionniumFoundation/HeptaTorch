async function repairAutogradReferenceFixturePins(packet, readBlob, I){
 const checks=[],changes=[],files={},before={},pins={};
 function need(ok,label){if(!ok)throw Error("autograd reference pin repair: "+label);checks.push(label);}
 function identity(raw){return I.identity(raw);}
 function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 function dump(v){return JSON.stringify(v,null,2)+"\n";}
 for(const row of packet.files){const raw=await readBlob(row.blob_sha);need(eq(identity(raw),{bytes:row.bytes,sha256:row.sha256}),"entire before source "+row.path);before[row.path]=raw;pins[row.path]=identity(raw);}
 const commonPath="tests/public_tensor_autograd_reference_v1/common.py",referencePath="tests/public_tensor_autograd_reference_v1/source-contract.json",derivationPath="tools/public_tensor_autograd_frontend_v1/source-derivations.json",contractPath="tools/public_tensor_autograd_frontend_v1/contract.json",fixturePath="tests/public_tensor_autograd_reference_v1/fixtures.json",nativeFixturePath="tests/public_tensor_autograd_frontend_v1/autograd-fixtures.json",workflowPath=".github/workflows/hia-public-tensor-autograd-frontend.yml",boundaryPath=".github/workflows/hia-public-tensor-proof-boundary.yml";
 need(packet.schema==="heptatorch.public.autograd.reference-fixture-source-pin-repair.inputs.v1"&&packet.files.length===9&&Object.keys(before).length===9,"fixed complete nine-source repair input");
 const reference=JSON.parse(before[referencePath]),contract=JSON.parse(before[contractPath]),derivations=JSON.parse(before[derivationPath]),fixture=JSON.parse(before[fixturePath]);
 for(const path of [referencePath,contractPath,derivationPath])need(dump(JSON.parse(before[path]))===before[path],"lossless original JSON layout "+path);
 need(before[fixturePath]===before[nativeFixturePath]&&eq(identity(before[fixturePath]),reference.fixture)&&eq(reference.fixture,contract.autograd_fixture),"same full unchanged fixture at both native and reference paths");
 need(fixture.cases.length===32&&fixture.cases.reduce((s,r)=>s+r.actions.length,0)===408&&fixture.cases.reduce((s,r)=>s+r.actions.filter(a=>a.expected!==undefined&&a.expected!==null).length,0)===218,"all32 cases408 actions218 trajectory captures remain");
 const referenceProgram=before["tests/public_tensor_autograd_reference_v1/reference.py"];
 need(eq(identity(referenceProgram),reference.complete_reference_files["tests/public_tensor_autograd_reference_v1/reference.py"])&&referenceProgram.split('before = capture(grad, "returned-gradient-before-parent-release", expected)').length===2&&referenceProgram.split('after = capture(grad, "returned-gradient-after-parent-release", expected)').length===2&&reference.finite_population.captures===218+2,"two separate original returned-gradient lifetime captures complete220 unchanged captures");
 need(eq(pins[commonPath],reference.complete_reference_files[commonPath])&&eq(pins[referencePath],contract.reference_contract)&&eq(pins[referencePath],contract.planned_reference.reference_contract),"all current downstream complete pins before edit");
 let common=before[commonPath];const commonEdits=[];
 function editCommon(from,to,label){need(common.split(from).length===2,"one exact constant "+label);const offset=common.indexOf(from);common=common.slice(0,offset)+to+common.slice(offset+from.length);commonEdits.push({offset,before:from,after:to,label});}
 editCommon('contract["fixture"]["sha256"] == "1a91d9d4bdfc2e6a5c147d842908f38c1d55336e7b316f4624eec90797d2e7e4"','contract["fixture"]["sha256"] == "'+reference.fixture.sha256+'"',"bind the unchanged complete current fixture SHA");
 editCommon('contract["fixture"]["bytes"] == 154791','contract["fixture"]["bytes"] == '+reference.fixture.bytes,"bind the unchanged complete current fixture bytes");
 let commonInverse=common;for(const e of [...commonEdits].reverse()){need(commonInverse.slice(e.offset,e.offset+e.after.length)===e.after,"exact new constant inverse");commonInverse=commonInverse.slice(0,e.offset)+e.before+commonInverse.slice(e.offset+e.after.length);}
 need(commonInverse===before[commonPath],"every other common byte remains unchanged");
 files[commonPath]=common;
 const row=derivations.complete_file_derivations[commonPath];
 need(row.complete_current===before[commonPath]&&eq(row.current_identity,pins[commonPath]),"whole original common lineage before repair");
 row.complete_current=common;row.current_identity=identity(common);row.complete_edits.push(...commonEdits);
 for(const [path,r]of Object.entries(derivations.complete_file_derivations)){
  let forward=r.complete_parent,inverse=r.complete_current;
  for(const e of r.complete_edits){need(forward.slice(e.offset,e.offset+e.before.length)===e.before,"whole forward edit "+path);forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);}
  for(const e of [...r.complete_edits].reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"whole inverse edit "+path);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
  need(forward===r.complete_current&&inverse===r.complete_parent&&eq(identity(r.complete_parent),r.parent_identity)&&eq(identity(r.complete_current),r.current_identity),"full existing source derivation preserved "+path);
 }
 files[derivationPath]=dump(derivations);
 reference.complete_reference_files[commonPath]=identity(common);files[referencePath]=dump(reference);
 for(const path of [commonPath,referencePath,derivationPath]){need(eq(contract.production_files[path],pins[path]),"old exact active production pin "+path);contract.production_files[path]=identity(files[path]);}
 contract.reference_contract=identity(files[referencePath]);contract.planned_reference.reference_contract=identity(files[referencePath]);contract.source_derivations=identity(files[derivationPath]);files[contractPath]=dump(contract);
 const productPaths=[commonPath,referencePath,derivationPath,contractPath];
 for(const wfPath of [workflowPath,boundaryPath]){
  let text=before[wfPath];const wfEdits=[];
  for(const path of productPaths){
   const oldFragment=JSON.stringify(path)+":"+JSON.stringify(pins[path]),newFragment=JSON.stringify(path)+":"+JSON.stringify(identity(files[path]));
   const encode=s=>wfPath===boundaryPath?JSON.stringify(s).slice(1,-1):s,old=encode(oldFragment),current=encode(newFragment);
   need(text.split(old).length===2,"one complete workflow input pin "+wfPath+" "+path);
   const offset=text.indexOf(old);text=text.slice(0,offset)+current+text.slice(offset+old.length);wfEdits.push({offset,before:old,after:current,path});
  }
  let inverse=text;for(const e of [...wfEdits].reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"exact workflow pin inverse");inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
  need(inverse===before[wfPath],"all other workflow bytes unchanged "+wfPath);files[wfPath]=text;changes.push({workflow:wfPath,complete_pin_edits:wfEdits});
 }
 const oldD=JSON.parse(before[derivationPath]),newD=JSON.parse(files[derivationPath]);newD.complete_file_derivations[commonPath]=oldD.complete_file_derivations[commonPath];need(dump(newD)===before[derivationPath],"all other original derivation rows and metadata byte-identical");
 const newRef=JSON.parse(files[referencePath]);newRef.complete_reference_files[commonPath]=JSON.parse(before[referencePath]).complete_reference_files[commonPath];need(dump(newRef)===before[referencePath],"all original reference numerical and execution contracts unchanged");
 const newContract=JSON.parse(files[contractPath]),oldContract=JSON.parse(before[contractPath]);for(const path of [commonPath,referencePath,derivationPath])newContract.production_files[path]=oldContract.production_files[path];newContract.reference_contract=oldContract.reference_contract;newContract.planned_reference.reference_contract=oldContract.planned_reference.reference_contract;newContract.source_derivations=oldContract.source_derivations;need(dump(newContract)===before[contractPath],"only complete downstream source pins change");
 need(common.includes('contract["pinned_Torch"]["version"] == "2.15.0+cpu"')&&common.includes('contract["allow_unverified_local"] is False')&&reference.pinned_Torch.original_predicates===11&&reference.reference_execution.timeout_seconds===300&&reference.full_frontend_qualified===false,"unchanged pinned Torch and complete original reference boundaries");
 return {schema:"heptatorch.public.autograd.reference-fixture-source-pin-repair.result.v1",status:"PASS_ONLY_REFERENCE_FIXTURE_CONSTANTS_AND_COMPLETE_SOURCE_PIN_CLOSURE",complete_files:files,complete_after_identities:Object.fromEntries(Object.entries(files).map(([p,r])=>[p,identity(r)])),complete_common_edits:commonEdits,complete_workflow_pin_edits:changes,checks,check_count:checks.length,complete_input_manifest:packet,fixture_unchanged:reference.fixture,whole_original_math_reader_native_Owner_and32_cases_unchanged:true,all57_native_workflow_steps_other_bytes_unchanged:true,all3_JSON_boundary_workflow_steps_other_bytes_unchanged:true,actual_reference_executed:false,actual_new_native_executed:false};
}