function composeAbsSelected221Fix(I,U,capture){
 "use strict";
 const N="tools/public_tensor_autograd_main3908_frontend_v1",T="tests/public_tensor_autograd_main3908_frontend_v1",R="tests/public_tensor_autograd_main3908_reference_v1";
 const W=".github/workflows/hia-public-tensor-autograd-main3908-frontend.yml",S=".github/workflows/hia-public-autograd-gradient-warning-source.yml";
 const order=[T+"/abs_source.py",T+"/getw_source_controls.py",N+"/package-contract.json",R+"/source-contract.json",N+"/source-derivations.json",N+"/contract.json",W,S];
 const before=I.complete_before,files={},edits={},checks=[];
 function need(x,label){checks.push({label,pass:!!x});if(!x)throw Error(label);}
 function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 function record(path,after,label){
  const old=files[path]===undefined?before[path]:files[path];let start=0,end=0;
  while(start<old.length&&start<after.length&&old[start]===after[start])start++;
  while(end<old.length-start&&end<after.length-start&&old[old.length-1-end]===after[after.length-1-end])end++;
  const e={label,offset:start,before:old.slice(start,old.length-end),after:after.slice(start,after.length-end)};
  need(e.before!==e.after,"nonempty exact edit "+label);
  (edits[path]||(edits[path]=[])).push(e);files[path]=after;
 }
 function textEdit(path,old,next,label){
  const raw=files[path]===undefined?before[path]:files[path];need(raw.split(old).length===2,"one complete anchor "+label);
  record(path,raw.replace(old,next),label);
 }
 function jsonEdit(path,operation,label){
  const raw=files[path]===undefined?before[path]:files[path],x=JSON.parse(raw);
  need(JSON.stringify(x,null,2)+"\n"===raw,"unchanged canonical whole JSON before "+label);
  operation(x);record(path,JSON.stringify(x,null,2)+"\n",label);
 }
 need(I.schema==="heptatorch.public.abs-selected221-order-fix-input.v1","fixed input schema");
 need(I.source_parent==="a84da2e6931929ccefd15fe48d21df141a12254b","actual failed source parent");
 need(same(Object.keys(before),order),"fixed complete eight beforeimage order");
 for(const p of order){need(typeof before[p]==="string"&&same(U.identity(before[p]),I.before_identities[p]),"whole beforeimage "+p);files[p]=before[p];edits[p]=[];}
 const oldPredicate='all(row[key] == original[row["name"]][key]\n                       for key in ("name", "module", "offset", "body", "bytes", "sha256", "ABI", "callees"))';
 const newPredicate='all(row[key] == original[row["name"]][key]\n                       for key in ("name", "module", "offset", "body", "bytes", "sha256", "ABI"))\n                   and original[row["name"]]["callees"] == list(dict.fromkeys(names))\n                   and row["callees"] == sorted(original[row["name"]]["callees"])';
 textEdit(order[0],oldPredicate,newPredicate,"selected221 comparison preserves both original callee representations");
 need(same(U.identity(I.complete_Python_control_helper),I.Python_control_helper_identity),"whole added Python control helper");
 textEdit(order[1],"def run(args):\n",I.complete_Python_control_helper+"def run(args):\n","actual AST and CPython compiled predicate controls");
 textEdit(order[1],"    abs_order_regression = abs_callee_order_regression(c, contract, inputs, neg_guard)\n",
  "    abs_order_regression = abs_callee_order_regression(c, contract, inputs, neg_guard)\n    abs_selected_regression = abs_selected221_order_regression(c, contract, inputs)\n","run additional controls alongside unchanged11 and4");
 textEdit(order[1],"        abs_callee_order_regression=abs_order_regression,\n",
  "        abs_callee_order_regression=abs_order_regression,\n        abs_selected221_order_regression=abs_selected_regression,\n","retain complete new source results separately");
 const absId=U.identity(files[order[0]]);
 for(const p of [order[2],order[3],order[4]])jsonEdit(p,x=>{
  need(same(x.absolute_value_extension.source_checker,U.identity(before[order[0]])),"exact original Abs checker pointer "+p);
  x.absolute_value_extension.source_checker=absId;
 },"current Abs checker identity "+p);
 const refId=U.identity(files[order[3]]),lineageId=U.identity(files[order[4]]);
 jsonEdit(order[5],x=>{
  for(const p of order.slice(0,5)){
   need(same(x.production_files[p],U.identity(before[p])),"current complete contract production pointer "+p);
   x.production_files[p]=U.identity(files[p]);
  }
  need(same(x.absolute_value_extension.source_checker,U.identity(before[order[0]])),"contract current Abs checker before");
  x.absolute_value_extension.source_checker=absId;
  need(same(x.source_derivations,U.identity(before[order[4]])),"complete lineage current pointer before");
  x.source_derivations=lineageId;
  const stale={bytes:25406,sha256:"3b02a859c6f2752f9934d7690be31295f50b1b509ac30de55d6cb6db0cb5c5c6"};
  need(same(x.reference_contract,stale)&&same(x.planned_reference.reference_contract,stale)
    &&same(x.local_gradient_warning_observation.reference_contract,stale),"retain actual three stale current reference pointers");
  x.reference_contract=refId;x.planned_reference.reference_contract=refId;
  x.local_gradient_warning_observation.reference_contract=refId;
 },"close all current production and reference identities");
 for(const p of order.slice(0,6)){
  const old=JSON.stringify(p)+":"+JSON.stringify(U.identity(before[p]));
  const next=JSON.stringify(p)+":"+JSON.stringify(U.identity(files[p]));
  textEdit(W,old,next,"whole main workflow source pin "+p);
 }
 textEdit(S,JSON.stringify(order[3])+":"+JSON.stringify(U.identity(before[order[3]])),
  JSON.stringify(order[3])+":"+JSON.stringify(refId),"warning workflow current3908 reference contract pin");
 if(capture)capture({schema:"heptatorch.public.abs-selected221-complete-before-comparison.v1",complete_files:files,complete_edits:edits});
 const closure={};
 for(const p of order){
  let forward=before[p];for(const e of edits[p]){need(forward.slice(e.offset,e.offset+e.before.length)===e.before,"whole forward span "+p+" "+e.label);forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);}
  need(forward===files[p],"whole forward equality "+p);
  let reverse=files[p];for(const e of edits[p].slice().reverse()){need(reverse.slice(e.offset,e.offset+e.after.length)===e.after,"whole reverse span "+p+" "+e.label);reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);}
  need(reverse===before[p],"whole inverse equality "+p);
  closure[p]={before:U.identity(before[p]),after:U.identity(files[p]),edit_count:edits[p].length};
 }
 const L0=JSON.parse(before[order[4]]),L1=JSON.parse(files[order[4]]);
 L1.absolute_value_extension.source_checker=L0.absolute_value_extension.source_checker;
 need(same(L0,L1),"all original complete lineage and21 inverse records unchanged");
 const C=JSON.parse(files[order[5]]);
 need(same(C.reference_contract,refId)&&same(C.planned_reference.reference_contract,refId)
  &&same(C.local_gradient_warning_observation.reference_contract,refId)
  &&same(C.production_files[order[3]],refId),"all four current reference contract pointers agree");
 const steps=raw=>(raw.match(/^      -(?: name:|\s*$)/gm)||[]).length;
 need(steps(before[W])===52&&steps(files[W])===52,"all52 actual main workflow steps retained");
 need(steps(before[S])===3&&steps(files[S])===3,"all3 actual warning workflow steps retained");
 need(files[order[0]].includes('sorted(set(names)) == row["callees"]')
  &&files[order[0]].includes('len(row["complete_callee_multiplicities"]) == len(set(names))'),"prior complete call multiplicity and canonical callee guard unchanged");
 return {schema:"heptatorch.public.abs-selected221-order-fix-result.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_ONLY",
  source_parent:I.source_parent,complete_production_order:order,complete_after_files:files,
  complete_edits:edits,complete_identities:closure,complete_checks:checks,check_count:checks.length,
  actual_Python_source_controls_executed:false,original_run_failure_reclassified:false,
  native_or_Torch_executed:false,API_fixture_Owner_or_HIA_modified:false,
  new_source_controls:{whole_shared_rows:49,archived_order_refusals:48,negative_cases:8,
   old11_getw_and4_callee_controls_retained:true},main_steps:52,warning_steps:3};
}
