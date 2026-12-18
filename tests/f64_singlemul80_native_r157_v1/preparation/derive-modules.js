(function deriveNativeModules(){
const B=eval(load("byte_helper"))(),enc=eval(load("utf8encode_source")),pin=s=>({bytes:enc(s).length,sha256:B.sha256(enc(s))});
const base=load("singlemul_r157_native_basis80_packet").files,ref=load("singlemul_r157_reference_packet").files,out=Object.fromEntries(Object.entries(base).map(([n,r])=>[n,r.text])),changes={};
const SOURCE="3f534214e1577ff18213972d8291356b902b37ba293bc2e1bdf12fa4d0546c75",PARENT="b753218da1294f561fe1f30659121ac32884c63bbe20d7a73185bbf3d0e3f05e";
function change(name,edits){const path="probe/"+name;let s=base[path].text;const rows=[];for(const [before,after] of edits){const count=s.split(before).length-1;if(!before||before===after||count<1)throw Error("missing exact edit "+name+" "+before);s=s.split(before).join(after);rows.push({before,after,count});}let old=s;for(const e of rows.slice().reverse()){if(old.split(e.after).length-1!==e.count)throw Error("reverse edit count "+name+" "+e.after);old=old.split(e.after).join(e.before);}if(old!==base[path].text)throw Error("whole inverse "+name);out[path]=s;changes[name]={basis:"basis-singlediv80-"+name,original:pin(old),effective:pin(s),edits:rows,whole_parent_inverse:true};out["probe/basis-singlediv80-"+name]=old;}
change("cold-reader.py",[
["fe3656c876c700d9e057b27ac1cbd1ea997c52f14b4e76935958d726448a72b4",SOURCE],
["41f7d49868a11e139b138c82c827042f8264b236e294b5736eea66a0f362850c",PARENT],
["singlediv80_complete_actual_HIA_parent_composition","singlemul80_complete_actual_HIA_parent_composition"]]);
change("binding.py",[
["fe3656c876c700d9e057b27ac1cbd1ea997c52f14b4e76935958d726448a72b4",SOURCE],
["singlediv80","singlemul80"],["r155.v1","r157.v1"],
["separate division observer source","separate multiplication observer source"],
["whole division observer specialization","whole multiplication observer specialization"],
["PASS_IDENTICAL_SINGLEDIV3400_SOURCE_TWO_COLD_BUILDS_AND_ALL94_LOCAL_PRODUCTS","PASS_IDENTICAL_SINGLEMUL3400_SOURCE_TWO_COLD_BUILDS_AND_ALL97_LOCAL_PRODUCTS"],
["original_complete94_inventory","original_complete97_inventory"],["len(expected)==94","len(expected)==97"],
["all188","all194"],["second[\"units\"]==29","second[\"units\"]==30"],["second[\"processes\"]==30","second[\"processes\"]==31"],
["complete_products_per_build=94","complete_products_per_build=97"]]);
change("reader.py",[
["All80 division observations","All80 multiplication observations"],["derived80 division population","derived80 multiplication population"],
["(240,204,20,24)","(240,204,16,24)"],["all80 complete actual division reference counts","all80 complete actual multiplication reference counts"],
["F64_DIVISION_AND_FULL_CUSTODY","F64_MULTIPLICATION_AND_FULL_CUSTODY"],
["singlediv80","singlemul80"],["executed34-file source package","executed46-file source package"],
["only_declared_gradient_flags_and_unsaved_action_changed","only_declared_operation_and_unsaved_dependency_action_changed"],
["r155.v1","r157.v1"],["ACTUAL_SINGLEDIV80","ACTUAL_SINGLEMUL80"]]);
change("preflight.py",[
["r[\"operation\"]==\"div\" for r in rows","r[\"operation\"]==\"mul\" for r in rows"],
["all80 single-gradient division forward","all80 single-gradient multiplication forward"],
["singlediv80.complete-native-source-admission.r155.v1","singlemul80.complete-native-source-admission.r157.v1"],
["genuine_saved_errors=20","genuine_saved_errors=16"]]);
change("run.py",[
["all80 derived F64 division cases","all80 derived F64 multiplication cases"],["F64_DIVISION","F64_MULTIPLICATION"],
["f64-singlediv80-r155","f64-singlemul80-r157"],
["genuine_Saved_errors=0 if failures else 20","genuine_Saved_errors=0 if failures else 16"],
["successful_backward_calls=0 if failures else 184","successful_backward_calls=0 if failures else 188"],
["derived80 division-domain cases","derived80 multiplication-domain cases"],
["every new division case","every new multiplication case"],
["genuine_saved_errors\"] for r in results)==20","genuine_saved_errors\"] for r in results)==16"]]);
change("gate_stage.py",[
["all80 division cases","all80 multiplication cases"],["F64_DIVISION","F64_MULTIPLICATION"],
["report[\"genuine_Saved_errors\"]==20","report[\"genuine_Saved_errors\"]==16"],
["report[\"successful_backward_calls\"]==184","report[\"successful_backward_calls\"]==188"],
["all80 complete actual division or pure sessions","all80 complete actual multiplication or pure sessions"]]);
const caseRow=JSON.parse(ref["source-parent-inverses.json"].text).files["cases.py"];
if(base["probe/cases.py"].text!==ref[caseRow.basis].text)throw Error("whole literal case module parent");
change("cases.py",caseRow.edits.map(e=>[e.before,e.after]));
if(out["probe/cases.py"]!==ref["cases.py"].text)throw Error("whole original reference case module");
out["probe/cases.json"]=ref["cases.json"].text;out["probe/population-origin.json"]=ref["population-origin.json"].text;
const proof=JSON.parse(base["probe/fixed215-validation-derivation.json"].text);
function extract(s){const a=s.indexOf(proof.start_marker),b=s.indexOf(proof.end_marker,a);if(a<0||b<a)throw Error("full original extraction markers");return s.slice(a,b).split("\n").map(x=>x.startsWith(" ".repeat(8))?x.slice(8):x).join("\n")+"\n";}
if(extract(base["probe/basis-fixed215-singlediv80-run.py"].text)!==base["probe/fixed215-validation-block.py"].text)throw Error("whole original extraction");
out["probe/basis-fixed215-singlemul80-run.py"]=ref["run.py"].text;
out["probe/fixed215-validation-block.py"]=extract(ref["run.py"].text);
const vp={...proof,schema:"heptatorch.singlemul80.fixed215.complete-readonly-validation.v1",whole_original:pin(ref["run.py"].text),block:pin(out["probe/fixed215-validation-block.py"])};
out["probe/fixed215-validation-derivation.json"]=JSON.stringify(vp,null,2)+"\n";
for(const n of ["engine.py","model.py","model-derivation.json","derive.py"])if(out["probe/"+n]!==base["probe/"+n].text)throw Error("complete unchanged original engine/model "+n);
store("singlemul_r157_native_module_draft",out);store("singlemul_r157_native_module_changes",changes);store("singlemul_r157_native_validation_derivation",vp);
return {files:Object.keys(out).length,changed:Object.fromEntries(Object.entries(changes).map(([n,r])=>[n,{edits:r.edits.length,effective:r.effective}])),validation:vp,engine_and_model_byte_identical:true,runtime_config_bound:false,source_bridge_bound:false};
})