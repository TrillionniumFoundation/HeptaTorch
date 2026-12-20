function generateAutogradReferenceHelperPinRepair(input, U) {
"use strict";
const P="tests/public_tensor_autograd_reference_v1/",F="tools/public_tensor_autograd_frontend_v1/",W=".github/workflows/hia-public-tensor-autograd-frontend.yml";
const oldHash="eb10e0788db1974108d9c131b202884ff6c9b97f4b94e3112f1ca6e35dd9513b",newHash="66f28c4abba0fc4749a05865605cced4e3e21b7496c3fa15abcf4786009f6ecc";
const original=input.complete_original_files,files={},ledger=[],checks=[];
function need(v,name){if(!v)throw Error("Autograd complete helper pin repair: "+name);checks.push({name,passed:true});}
function same(a,b,name){need(JSON.stringify(a)===JSON.stringify(b),name);}
function identity(raw){return U.identity(raw);}
function fullIdentity(a,b,name){need(a.bytes===b.bytes&&a.sha256===b.sha256,name);}
function whole(path){need(typeof original[path]==="string"&&input.complete_original_pins[path],"complete original source "+path);fullIdentity(identity(original[path]),input.complete_original_pins[path],"complete fixed original identity "+path);return original[path];}
need(input.source_head==="8dbdcb4315f2427afa0bac002c84a3985a14b355","fixed original failed source head");
for(const path of Object.keys(original))whole(path);
const common=whole(P+"common.py");need(identity(common).bytes===4978&&identity(common).sha256===newHash,"whole new common remains exact");
function prettyObject(path){const value=JSON.parse(whole(path));need(JSON.stringify(value,null,2)+"\n"===original[path],"whole original JSON format preserved "+path);return value;}
function editFile(path,edits,expected){
 let raw=whole(path);const rows=[];
 for(const e of edits){const at=raw.indexOf(e.before);need(at>=0&&raw.indexOf(e.before,at+1)<0,"unique exact edit "+path+" "+e.label);const prior=identity(raw),byteOffset=U.utf8(raw.slice(0,at)).length;raw=raw.slice(0,at)+e.after+raw.slice(at+e.before.length);rows.push({label:e.label,character_offset:at,utf8_offset:byteOffset,offset:at,before:e.before,after:e.after,complete_input:prior,complete_output:identity(raw)});}
 if(expected!==undefined)need(raw===expected,"whole structured/current file equals exact edits "+path);
 let inverse=raw,coordinate=raw;
 for(const e of rows.slice().reverse()){const at=inverse.indexOf(e.after);need(at>=0&&inverse.indexOf(e.after,at+1)<0,"whole global inverse unique "+path);inverse=inverse.slice(0,at)+e.before+inverse.slice(at+e.after.length);need(coordinate.slice(e.offset,e.offset+e.after.length)===e.after,"whole coordinate inverse anchor "+path);coordinate=coordinate.slice(0,e.offset)+e.before+coordinate.slice(e.offset+e.after.length);}
 need(inverse===original[path]&&coordinate===original[path],"complete two inverses restore original "+path);
 files[path]=raw;ledger.push({path,complete_before_identity:identity(original[path]),complete_after_identity:identity(raw),complete_edits:rows,whole_global_inverse_equal:true,whole_coordinate_inverse_equal:true});return raw;
}
const pyPaths=[P+"reference.py",P+"read.py",P+"run.py"],coordinates=[397,318,366];
for(let i=0;i<pyPaths.length;i++){const path=pyPaths[i],raw=whole(path);need(raw.indexOf(oldHash)===coordinates[i]&&raw.split(oldHash).length===2,"one actual stale importer literal at exact position "+path);editFile(path,[{label:"bind the complete current finite reference helper",before:oldHash,after:newHash}]);need(files[path].length===raw.length&&files[path].replace(newHash,oldHash)===raw,"every other Python character is unchanged "+path);}
const dpath=F+"source-derivations.json",D=prettyObject(dpath),oldD=JSON.parse(original[dpath]),dEdits=[];
function property(key,value,depth){return JSON.stringify(key)+": "+JSON.stringify(value,null,2).replace(/\n/g,"\n"+"  ".repeat(depth));}
for(let i=0;i<pyPaths.length;i++){
 const path=pyPaths[i],row=D.complete_file_derivations[path],before=JSON.stringify(row,null,2).replace(/\n/g,"\n    ");
 need(row.complete_current===original[path],"complete current lineage matches original file "+path);
 const oldParent=row.complete_parent,oldEdits=JSON.stringify(row.complete_edits),oldParentIdentity=JSON.stringify(row.parent_identity);
 row.complete_current=files[path];row.current_identity=identity(files[path]);row.complete_edits.push({label:"bind complete current helper after the preserved 50547036279 import failure",offset:coordinates[i],before:oldHash,after:newHash});
 let forward=row.complete_parent;for(const e of row.complete_edits){need(forward.slice(e.offset,e.offset+e.before.length)===e.before,"entire historical plus current forward edit "+path);forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);}
 let reverse=row.complete_current;for(const e of row.complete_edits.slice().reverse()){need(reverse.slice(e.offset,e.offset+e.after.length)===e.after,"entire historical plus current reverse edit "+path);reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);}
 need(forward===row.complete_current&&reverse===oldParent&&row.complete_parent===oldParent&&JSON.stringify(row.parent_identity)===oldParentIdentity&&JSON.stringify(row.complete_edits.slice(0,-1))===oldEdits,"all complete historical bodies and edits retained "+path);
 dEdits.push({label:"append exactly one helper-binding edit to complete lineage "+path,before,after:JSON.stringify(row,null,2).replace(/\n/g,"\n    ")});
}
for(const[path,row]of Object.entries(D.complete_file_derivations))if(!pyPaths.includes(path))same(row,oldD.complete_file_derivations[path],"every other complete lineage row unchanged "+path);
for(const key of Object.keys(D))if(key!=="complete_file_derivations")same(D[key],oldD[key],"every unrelated lineage layer unchanged "+key);
editFile(dpath,dEdits,JSON.stringify(D,null,2)+"\n");
const rpath=P+"source-contract.json",RC=prettyObject(rpath),oldRC=JSON.parse(original[rpath]),rcEdits=[];
for(const path of pyPaths){const before=RC.complete_reference_files[path],after=identity(files[path]);rcEdits.push({label:"current reference source pin "+path,before:property(path,before,2),after:property(path,after,2)});RC.complete_reference_files[path]=after;}
editFile(rpath,rcEdits,JSON.stringify(RC,null,2)+"\n");
for(const key of Object.keys(RC))if(key!=="complete_reference_files")same(RC[key],oldRC[key],"reference case/Torch/numeric contract field unchanged "+key);
for(const path of Object.keys(RC.complete_reference_files))if(!pyPaths.includes(path))same(RC.complete_reference_files[path],oldRC.complete_reference_files[path],"other whole reference source unchanged "+path);
const cpath=F+"contract.json",C=prettyObject(cpath),oldC=JSON.parse(original[cpath]),cEdits=[],changedFive=pyPaths.concat([rpath,dpath]);
for(const path of changedFive){const before=C.production_files[path],after=identity(files[path]);cEdits.push({label:"full production identity "+path,before:property(path,before,2),after:property(path,after,2)});C.production_files[path]=after;}
for(const key of ["reference_contract","source_derivations"]){const before=C[key],after=identity(files[key==="reference_contract"?rpath:dpath]);cEdits.push({label:"complete direct contract "+key,before:property(key,before,1),after:property(key,after,1)});C[key]=after;}
const priorRef=C.planned_reference.reference_contract,nextRef=identity(files[rpath]);cEdits.push({label:"planned exact complete reference contract",before:property("reference_contract",priorRef,2),after:property("reference_contract",nextRef,2)});C.planned_reference.reference_contract=nextRef;
editFile(cpath,cEdits,JSON.stringify(C,null,2)+"\n");
for(const path of Object.keys(C.production_files))if(!changedFive.includes(path))same(C.production_files[path],oldC.production_files[path],"all other frontend production pins unchanged "+path);
const otherC=JSON.parse(JSON.stringify(C));for(const path of changedFive)otherC.production_files[path]=oldC.production_files[path];otherC.reference_contract=oldC.reference_contract;otherC.source_derivations=oldC.source_derivations;otherC.planned_reference.reference_contract=oldC.planned_reference.reference_contract;same(otherC,oldC,"all remaining frontend semantics/limits/lineage unchanged");
const wf=whole(W),lines=wf.split("\n"),matches=lines.filter(x=>/^\s+pins = /.test(x)&&x.includes(JSON.stringify(P+"reference.py")));
need(matches.length===1,"one complete active Autograd source pin dictionary");const line=matches[0],mapRaw=line.slice(line.indexOf("pins = ")+7),pins=JSON.parse(mapRaw),oldPins=JSON.parse(mapRaw),wfEdits=[];
need(JSON.stringify(pins)===mapRaw&&Object.keys(pins).length===32,"whole original compact32 current pin map");
for(const path of changedFive.concat([cpath])){const before=JSON.stringify(path)+":"+JSON.stringify(pins[path]),after=JSON.stringify(path)+":"+JSON.stringify(identity(files[path]));wfEdits.push({label:"whole workflow source pin "+path,before,after});pins[path]=identity(files[path]);}
const expected=wf.replace(line,line.slice(0,line.indexOf("pins = ")+7)+JSON.stringify(pins));editFile(W,wfEdits,expected);
for(const path of Object.keys(oldPins))if(!changedFive.concat([cpath]).includes(path))same(pins[path],oldPins[path],"every other workflow pin unchanged "+path);
need(Object.keys(files).length===7,"exactly seven required production files");
const staleActive=Object.entries(D.complete_file_derivations).filter(([,row])=>row.complete_current.includes(oldHash));need(staleActive.length===0,"all twenty-one current lineage bodies have no stale helper literal");
need(pyPaths.every(path=>files[path].split(newHash).length===2),"all three exact current helper imports retain one strict full hash check");
need(C.source&&C.native&&C.Owner,"complete original HIA/image/Owner records present");same(C.source,oldC.source,"complete original HIA source unchanged");same(C.native,oldC.native,"complete original native identity unchanged");same(C.Owner,oldC.Owner,"complete original Owner unchanged");
const fixture=whole(P+"fixtures.json"),fixtureObject=JSON.parse(fixture);need(fixtureObject.cases.length===32&&D.complete_file_derivations[P+"fixtures.json"].complete_current===fixture&&D.complete_file_derivations["tests/public_tensor_autograd_frontend_v1/autograd-fixtures.json"].complete_current===fixture,"both complete original32case fixture bodies remain identical");
return{schema:"heptatorch.public-tensor-autograd-reference-helper-pin-repair.v1",files,complete_derivation_ledger:ledger,source_review:{status:"PASS_COMPLETE_THREE_IMPORTER_SOURCE_PIN_CASCADE_ONLY",checks:checks.length,complete_checks:checks,original_source_head:input.source_head,complete_current_common:identity(common),changed_production_files:7,Python_literal_edits:3,lineage_appended_edits:3,complete_reference_file_pin_edits:3,frontend_contract_pin_sites:8,workflow_pin_sites:6,original_current_lineage_rows:21,original_reference_case_count:32,fixture_changed:false,common_changed:false,HIA_changed:false,Owner_changed:false,numeric_or_Torch_predicates_changed:false,workflow_steps_changed:false,actual_Python_native_or_Torch_executed:false,original_50547036279_failure_preserved:true}};
}
