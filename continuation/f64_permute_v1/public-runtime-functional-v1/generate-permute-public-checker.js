function generatePermutePublicChecker(I,U){
"use strict";
const checks=[],need=(ok,label)=>{if(!ok)throw Error("permute public checker: "+label);checks.push(label);};
const fixed={"original_generator":{"path":"tools/public_tensor_mse_scalar_view44_v1/identity-successor/generate-view44-checker.js","blob_sha":"44054aec7a873cbf5b8bb4983399cb347f9c2d44","bytes":4032,"sha256":"8eca0dd1e659f4a0f8efdaa61875d949c04598bb2483bd80a3edaf17f130f28b"},"original_parent_checker":{"path":"tests/public_tensor_training_f64_mse_reductions_v1/check_installation_source.py","blob_sha":"2ca310bd75a6dbcebe05a4d164695c7b45f72a01","bytes":78810,"sha256":"3a322c59c7332ea2ce381c8fbceac588631d8644476b23e6038c62a85084134e"},"original_history_fragment":{"path":"tools/public_tensor_mse_scalar_view44_v1/identity-successor/checker-history-fragment.py","blob_sha":"4f07641978565d8ae9f5d3f0283d8c47f63dea23","bytes":10539,"sha256":"858c13a38133c7ec5e5a044ca25c08d176574652246fd6b2eb302af7bf064e63"},"original_entry_fragment":{"path":"tools/public_tensor_mse_scalar_view44_v1/identity-successor/checker-entry-fragment.py","blob_sha":"4300f7f8d198ce2821196ddeb7983ce72c0b80d6","bytes":6255,"sha256":"94b86e58e88766b12510dad09c15606ec7f6f717735481f1e9f1dc7eb6fdca96"},"parent_component":{"path":"tools/public_tensor_mse_scalar_view44_v1/identity-successor/complete-checker-successor.json","blob_sha":"81e59d1e6ef9e3d136edcc9899e870fde1758d1f","bytes":205442,"sha256":"f57c097bfb3a4f1f4d301d8221cabf464510994c95edb7848785c8e47d50a680"},"parent_checker":{"path":"tests/public_tensor_training_f64_mse_reductions_v1/check_installation_source.py","blob_sha":"3bd8408c2e2940f9b4c6fe031fdcdc4b04f2e7ac","bytes":95610,"sha256":"3c2e517c5f22bc653338fcb0351160e699cd2f48eaa4dfefa804493e0c7399ac"},"helper":{"path":"continuation/f64_permute_v1/public-runtime-functional-v1/permute-public-checker-helper.py","blob_sha":"77022a10b10d6eb295bc261ab87ec3d12fe54708","bytes":11059,"sha256":"600c8c4487328c5380b5351b5a83167cd168357176da0f7d97f31f695cab8414"},"extension_plan":{"path":"continuation/f64_permute_v1/public-runtime-functional-v1/complete-checker-extension-plan.json","blob_sha":"adc6b678eecbde8f6cd924d9d699901bd73f3780","bytes":15269,"sha256":"e050afa978c8358faf72e6b0fc9b511d5f48848075ab38e532ae08d2bbfa02da"},"functional_component":{"path":"continuation/f64_permute_v1/public-runtime-functional-v1/complete-runtime-functional-component.json","blob_sha":"6419c9b89bd641bd552d940abc7ea2393569400a","bytes":261627,"sha256":"8d8f89baef9482a416f4bb08f8db40ce7daf91f5216797e5734cd94a1d8f8acb"},"profile":{"path":"continuation/f64_permute_v1/public-runtime-functional-v1/profile.json","blob_sha":"bd9de22d10cd5cb36829c7a21084393c6696debe","bytes":1043,"sha256":"a75cd3c20843ced1e1eee060005197fdeec5984376c431d1f98bd0f668230786"}};
const ident=raw=>U.identity(raw), encode=o=>JSON.stringify(o,null,2)+"\n";
const pair=p=>({bytes:p.bytes,sha256:p.sha256});
const R={},pins={};
need(I.schema==="heptatorch.public.permute-checker-extension-input.v1","exact fixed input schema");
need(Array.isArray(I.inputs)&&I.inputs.length===Object.keys(fixed).length,"exact ten complete source inputs");
for(const row of I.inputs){
 need(Object.hasOwn(fixed,row.role)&&!Object.hasOwn(R,row.role)&&typeof row.complete_utf8==="string","unique fixed input role");
 const p=ident(row.complete_utf8),expected=fixed[row.role];
 need(row.path===expected.path&&["blob_sha","bytes","sha256"].every(k=>p[k]===row[k]&&p[k]===expected[k]),"whole fixed input "+row.role);
 R[row.role]=row.complete_utf8;pins[row.role]={path:row.path,...p};
}
const previous=JSON.parse(R.parent_component),plan=JSON.parse(R.extension_plan);
const originalInput={schema:"heptatorch.mse-scalar-view44.public-checker-input.v1",inputs:["parent_checker","history_fragment","entry_fragment"].map(role=>({role,...pins["original_"+role],complete_utf8:R["original_"+role]}))};
const generateOriginal=Function(R.original_generator+";return generateView44PublicChecker")();
const original=generateOriginal(originalInput,{identity:raw=>pair(ident(raw))},raw=>ident(raw).blob_sha);
need(encode(original)===R.parent_component,"original generator complete return equals actual prior component");
need(original.checks===22&&original.complete_checks.length===22,"all twenty-two original generator checks re-executed");
const parentRow=previous.complete_files[0];
need(previous.schema==="heptatorch.mse-scalar-view44.public-checker-successor.v1"&&previous.complete_files.length===1&&parentRow.role==="checker"&&parentRow.method==="literal","one complete prior checker");
need(parentRow.after.complete_utf8===R.parent_checker&&["blob_sha","bytes","sha256"].every(k=>parentRow.after[k]===pins.parent_checker[k]),"actual complete R8 checker after equals source input");
need(plan.schema==="heptatorch.public.permute-checker-extension-plan.v1"&&JSON.stringify(plan.parent_checker)===JSON.stringify(pins.parent_checker)&&JSON.stringify(plan.parent_component)===JSON.stringify(pins.parent_component)&&JSON.stringify(plan.helper)===JSON.stringify(pins.helper),"exact whole extension plan parents and helper");
need(plan.edits.length===4&&plan.edits[0].after===R.helper+plan.edits[0].before,"one explicit helper insertion and exactly four source edits");
need(JSON.stringify(JSON.parse(R.profile).runtime_component)===JSON.stringify(pins.functional_component),"whole fixed frontend profile component join");
const count=(text,part)=>text.split(part).length-1;
function apply(before,edits,label){
 let value=before;
 for(const edit of edits){
  need(Object.keys(edit).sort().join(",")==="after,before,occurrences"&&typeof edit.before==="string"&&edit.before.length>0&&typeof edit.after==="string"&&edit.after.length>0&&edit.occurrences===1,"unique declared "+label+" edit");
  need(count(value,edit.before)===1,label+" exact before occurrence");
  value=value.replace(edit.before,edit.after);
 }
 return value;
}
function inverse(after,edits,label){
 let value=after;
 for(const edit of [...edits].reverse()){
  need(count(value,edit.after)===1,label+" exact after occurrence");
  value=value.replace(edit.after,edit.before);
 }
 return value;
}
need(apply(parentRow.before.complete_utf8,parentRow.literal_edits,"original")===R.parent_checker,"original three exact full-body forward edits");
need(inverse(R.parent_checker,parentRow.literal_edits,"original")===parentRow.before.complete_utf8,"whole scalar checker inverse before extension");
const after=apply(R.parent_checker,plan.edits,"permute");
need(inverse(after,plan.edits,"permute")===R.parent_checker,"whole R8 checker inverse after extension");
need(["blob_sha","bytes","sha256"].every(k=>ident(after)[k]===plan.after[k]),"whole fixed new checker identity");
const literal_edits=parentRow.literal_edits.concat(plan.edits);
need(apply(parentRow.before.complete_utf8,literal_edits,"combined")===after,"complete original three and appended four forward edits");
need(inverse(after,literal_edits,"combined")===parentRow.before.complete_utf8,"whole original scalar checker seven-edit inverse");
const functions=text=>{
 const a=[...text.matchAll(/^def ([A-Za-z_][A-Za-z0-9_]*)\(/gm)],map={};
 for(let k=0;k<a.length;k++){need(!Object.hasOwn(map,a[k][1]),"unique top-level Python function");map[a[k][1]]=text.slice(a[k].index,k+1<a.length?a[k+1].index:text.length).trimEnd();}
 return map;
};
const oldFunctions=functions(R.parent_checker),newFunctions=functions(after),functionsProof=[];
for(const name of Object.keys(oldFunctions)){
 const unchanged=name!=="replay_view44_identity_successor";
 need(Object.hasOwn(newFunctions,name)&&(!unchanged||newFunctions[name]===oldFunctions[name]),"preserved prior Python function "+name);
 functionsProof.push({name,changed:!unchanged,before:ident(oldFunctions[name]),after:ident(newFunctions[name]),whole_unchanged:unchanged});
}
need(Object.keys(newFunctions).length===Object.keys(oldFunctions).length+1&&Object.hasOwn(newFunctions,"permute_runtime_functional_inverse"),"only one new strict functional inverse helper");
const refusal='        elif method == "functional-runtime-then-literal":\n            raise ValueError("view44 identity successor cannot change Runtime numerical methods")\n';
need(count(after,refusal)===1&&count(R.parent_checker,refusal)===1,"original numerical-method refusal retained verbatim");
for(const token of ['len(core["complete_files"]) == 7','len(checker["complete_files"]) == 1','len(unchanged) == 17','len(compiled) == 23','whole original encoded scalar SOURCE return equals saved report','scalar_binding_controls(package, public, native, ancestor)','scalar_profile_controls(package, public)']){
 need(count(after,token)===count(R.parent_checker,token)&&count(after,token)>0,"unchanged existing strict obligation "+token);
}
need(count(after,'elif method == "permute-functional-then-literal":')===1&&count(after,'def permute_runtime_functional_inverse(')===1,"one explicit permute branch and one helper");
const component={
 schema:previous.schema,status:"SOURCE_ONLY_UNEXECUTED",
 inputs:previous.inputs.concat(Object.entries(pins).filter(([role])=>!role.startsWith("original_")).map(([role,p])=>({role:"permute_"+role,...p}))),
 complete_files:[{role:"checker",method:"literal",before:parentRow.before,after:{path:parentRow.after.path,...ident(after),complete_utf8:after},literal_edits}],
 original_checker_component:pins.parent_component,original_checker_generator:pins.original_generator,
 permute_checker_extension_plan:pins.extension_plan,permute_runtime_component:pins.functional_component,
 permute_profile_declaration:pins.profile,complete_function_correspondence:functionsProof,
 original_reexecuted_checks:original.complete_checks,checks:checks.length,complete_checks:checks,
 actual_CPython:false,actual_native:false,actual_Torch:false,qualification:false
};
return component;
}
