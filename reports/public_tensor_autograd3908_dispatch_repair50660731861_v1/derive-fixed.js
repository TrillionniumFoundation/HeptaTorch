function buildAutograd3908DispatchRepair(input, raw, U, G) {
 "use strict";
 const checks=[];
 const need=(ok,name)=>{checks.push({name,passed:!!ok});if(!ok)throw Error("Autograd3908 dispatch SOURCE: "+name);};
 const id=s=>U.identity(s);
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const files={},derivations=[];
 for(const row of input.inputs){
  const s=raw[row.role];
  need(typeof s==="string","complete input "+row.role);
  need(same(id(s),{bytes:row.bytes,sha256:row.sha256})&&G(s,U)===row.blob_sha,
       "whole input identity "+row.role);
 }
 need(input.schema==="heptatorch.autograd3908-dispatch-repair-input.v1"
      && input.original_run===50660731861 && input.original_job===156322681865
      && input.original_head==="1202144d735dd3f2cabfb1aea8bd8403ce3352ae",
      "fixed original failed run tuple");
 const T="tests/public_tensor_autograd_main3908_frontend_v1/";
 const P="tools/public_tensor_autograd_main3908_frontend_v1/";
 const W=".github/workflows/hia-public-tensor-autograd-main3908-frontend.yml";
 function edit(old,pairs,path){
  let s=old;const edits=[];
  for(const [label,before,after]of pairs){
   const offset=s.indexOf(before);
   need(offset>=0&&s.indexOf(before,offset+1)<0,"unique complete edit "+path+": "+label);
   edits.push({label,offset,before,after});
   s=s.slice(0,offset)+after+s.slice(offset+before.length);
  }
  let reverse=s;
  for(const e of [...edits].reverse()){
   need(reverse.slice(e.offset,e.offset+e.after.length)===e.after,"inverse match "+path+": "+e.label);
   reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);
  }
  need(reverse===old,"complete exact inverse "+path);
  derivations.push({path,before:{blob_sha:G(old,U),...id(old)},after:{blob_sha:G(s,U),...id(s)},
                    complete_edits:edits,complete_inverse_equal:true});
  files[path]=s;return {source:s,edits};
 }
 const readerPairs=[
  ["binary source commands include existing Div4",
   "words[1] in (1, 2, 3) and words[2] in active","words[1] in (1, 2, 3, 4) and words[2] in active"],
  ["unary source commands include existing Sqrt11 and Square16",
   "words[1] in (5, 6, 26) and words[2] in active","words[1] in (5, 6, 11, 16, 26) and words[2] in active"],
  ["existing Div shape refusal retains exact status2",
   "words[1] in (2, 3) and status == 2","words[1] in (2, 3, 4) and status == 2"]
 ];
 const reader=edit(raw.readback,readerPairs,T+"readback.py");
 need(raw.controls_function.endsWith("\n\n")
      && raw.controls_function.startsWith("def readback_dispatch_regression(c, contract, inputs, *, exp=False):\n")
      && !raw.controls_function.includes("subprocess")&&!raw.controls_function.includes("import heptatorch"),
      "only standalone AST source controls, no Tensor or process execution");
 const controls=edit(raw.controls,[
  ["complete three-predicate AST regression function","def run(args):\n",raw.controls_function+"def run(args):\n"],
  ["call the new source-only controls","    abs_selected_regression = abs_selected221_order_regression(c, contract, inputs)\n",
   "    abs_selected_regression = abs_selected221_order_regression(c, contract, inputs)\n    reader_dispatch_regression = readback_dispatch_regression(c, contract, inputs)\n"],
  ["save all new control results","        abs_selected221_order_regression=abs_selected_regression,\n",
   "        abs_selected221_order_regression=abs_selected_regression,\n        readback_dispatch_regression=reader_dispatch_regression,\n"]
 ],T+"getw_source_controls.py");
 const originalLineage=JSON.parse(raw.lineage);
 const rows=originalLineage.current3908_integration.complete_file_rebindings;
 need(Object.keys(rows).length===21,"all21 historical source rebindings retained");
 const key="tests/public_tensor_autograd_frontend_v1/readback.py", row=rows[key];
 need(row.path===T+"readback.py" && row.complete_current===raw.readback
      &&same(row.current_identity,id(raw.readback)),"complete current readback lineage before");
 for(const [name,r]of Object.entries(rows)){
  need(same(id(r.complete_parent),r.parent_identity)&&same(id(r.complete_current),r.current_identity),
       "both whole rebound sources "+name);
  let forward=r.complete_parent;
  for(const e of r.complete_edits){
   need(forward.slice(e.offset,e.offset+e.before.length)===e.before,"original full edit "+name+" "+e.offset);
   forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);
  }
  need(forward===r.complete_current,"original complete forward "+name);
  for(const e of [...r.complete_edits].reverse()){
   need(forward.slice(e.offset,e.offset+e.after.length)===e.after,"original full inverse "+name+" "+e.offset);
   forward=forward.slice(0,e.offset)+e.before+forward.slice(e.offset+e.after.length);
  }
  need(forward===r.complete_parent,"original complete inverse "+name);
 }
 const next=JSON.parse(JSON.stringify(row));
 next.complete_current=reader.source;next.current_identity=id(reader.source);
 next.complete_edits.push(...reader.edits);next.whole_inverse_equal=true;
 let final=next.complete_parent;
 for(const e of next.complete_edits){
  need(final.slice(e.offset,e.offset+e.before.length)===e.before,"new full readback lineage "+e.offset);
  final=final.slice(0,e.offset)+e.after+final.slice(e.offset+e.before.length);
 }
 need(final===reader.source,"all58 original plus new readback edits compose exactly");
 for(const e of [...next.complete_edits].reverse()){
  need(final.slice(e.offset,e.offset+e.after.length)===e.after,"new reverse readback lineage "+e.offset);
  final=final.slice(0,e.offset)+e.before+final.slice(e.offset+e.after.length);
 }
 need(final===next.complete_parent,"all58 reverse to original readback");
 const needle=JSON.stringify(key)+": ";
 const keyAt=raw.lineage.indexOf(needle);
 need(keyAt>=0&&raw.lineage.indexOf(needle,keyAt+1)<0,"unique exact current lineage row");
 const begin=keyAt+needle.length;
 need(raw.lineage[begin]==="{","current lineage row object");
 let end=-1,depth=0,inString=false,escape=false;
 for(let i=begin;i<raw.lineage.length;i++){
  const c=raw.lineage[i];
  if(inString){if(escape)escape=false;else if(c==="\\")escape=true;else if(c==='"')inString=false;}
  else if(c==='"')inString=true;
  else if(c==="{")depth++;
  else if(c==="}"&&--depth===0){end=i+1;break;}
 }
 need(end>begin,"complete current JSON row extent");
 const beforeRow=raw.lineage.slice(begin,end);
 need(same(JSON.parse(beforeRow),row),"whole exact current row parsed");
 const lineStart=raw.lineage.lastIndexOf("\n",keyAt)+1;
 const indent=raw.lineage.slice(lineStart,keyAt);
 need(/^ *$/.test(indent),"original JSON row indentation");
 const afterRow=JSON.stringify(next,null,2).split("\n").map((line,i)=>i?indent+line:line).join("\n");
 const lineage=edit(raw.lineage,[["one current readback lineage row only",beforeRow,afterRow]],P+"source-derivations.json").source;
 const nextLineage=JSON.parse(lineage);
 nextLineage.current3908_integration.complete_file_rebindings[key]=row;
 need(same(nextLineage,originalLineage),"all historical metadata and other20 current rows unchanged");

 const contract=JSON.parse(raw.contract);
 need(JSON.stringify(contract,null,2)+"\n"===raw.contract,"whole original contract format");
 const changes=[
  [["production_files",T+"readback.py"],id(reader.source)],
  [["production_files",T+"getw_source_controls.py"],id(controls.source)],
  [["production_files",P+"source-derivations.json"],id(lineage)],
  [["source_derivations"],id(lineage)]
 ];
 const pinEdits=[];
 let contractRaw=raw.contract;
 for(const [path,pin]of changes){
  let target=contract;
  for(const k of path.slice(0,-1))target=target[k];
  const last=path[path.length-1],before=target[last];
  need(before&&typeof before.bytes==="number"&&typeof before.sha256==="string","original complete contract identity "+path.join("/"));
  target[last]=pin;
  pinEdits.push({path,before,after:pin});
 }
 const nextContract=JSON.stringify(contract,null,2)+"\n";
 const baseContract=JSON.parse(nextContract);
 for(const e of [...pinEdits].reverse()){
  let value=baseContract;for(const k of e.path.slice(0,-1))value=value[k];
  need(same(value[e.path[e.path.length-1]],e.after),"exact contract inverse field");
  value[e.path[e.path.length-1]]=e.before;
 }
 need(JSON.stringify(baseContract,null,2)+"\n"===raw.contract,"complete contract inverse");
 files[P+"contract.json"]=nextContract;
 derivations.push({path:P+"contract.json",before:{blob_sha:G(raw.contract,U),...id(raw.contract)},
   after:{blob_sha:G(nextContract,U),...id(nextContract)},complete_JSON_edits:pinEdits,complete_inverse_equal:true});
 const wfPairs=[];
 for(const [path,source]of Object.entries(files)){
  const old=path===P+"contract.json"?id(raw.contract):baseContract.production_files[path];
  need(old!==undefined,"whole original workflow source identity "+path);
  const before=JSON.stringify(path)+":"+JSON.stringify(old);
  const after=JSON.stringify(path)+":"+JSON.stringify(id(source));
  wfPairs.push(["complete current source identity "+path,before,after]);
 }
 const workflow=edit(raw.workflow,wfPairs,W).source;
 need((raw.workflow.match(/^      - name:/gm)||[]).length===46
      &&(raw.workflow.match(/^      -$/gm)||[]).length===6
      &&(workflow.match(/^      - name:/gm)||[]).length===46
      &&(workflow.match(/^      -$/gm)||[]).length===6,"all52 original workflow steps,46 inline+6split");
 need(workflow.includes("getw_source_controls.py \\\n            --native-producer")
      &&workflow.includes("getw-source-controls.json"),"existing actual isolated-CPython source control invocation retained");
 need(Object.keys(files).length===5,"only five production files changed");
 const fixture=JSON.parse(raw.fixture);
 need(fixture.cases.length===80&&fixture.cases.reduce((n,c)=>n+c.actions.length,0)===1036,
      "all80/1036 original fixture cases and actions unchanged");
 const operations={};for(const c of fixture.cases)for(const a of c.actions)operations[a.op]=(operations[a.op]||0)+1;
 const bindings=[["_add",2,1],["_sub",2,2],["_mul",2,3],["_div",2,4],["_relu",3,5],
   ["_neg",3,6],["_abs",3,26],["_square",3,16],["_sqrt",3,11]];
 const commandBodies=[];
 for(const [method,opcode,operation]of bindings){
  const a=raw.api.indexOf("    def "+method+"("),b=raw.api.indexOf("\n    def ",a+1);
  need(a>=0,"complete original Runtime method "+method);
  const body=raw.api.slice(a,b<0?raw.api.length:b);
  const expected=opcode===2?"self._exchange_locked([("+opcode+", "+operation+", left._handle, right._handle)])":
    "self._exchange_locked([("+opcode+", "+operation+", value._handle)])";
  need(body.includes(expected)&&(body.match(/self\._exchange_locked\(/g)||[]).length===1,
       "one actual complete native exchange "+method);
  commandBodies.push({method,command:[opcode,operation],complete_body:body,identity:id(body)});
 }
 for(const op of ["div","square","sqrt","div_refusal","sub_refusal","mul_refusal"])
  need(operations[op]>0,"whole original fixture has "+op);
 const active=[4311744513,4311744514],left=active[0],right=active[1],dead=4311744515;
 const binary=(code,a=left,b=right,tail=0)=>[2,code,a,b,tail,0,0,0];
 const unary=(code,a=left,tail=0)=>[3,code,a,tail,0,0,0,0];
 const evaluator=(kind,w,op,status,old=false)=>{
  if(kind==="binary")return (old?[1,2,3]:[1,2,3,4]).includes(w[1])&&active.includes(w[2])&&active.includes(w[3])&&w.slice(4).every(n=>n===0);
  if(kind==="unary")return (old?[5,6,26]:[5,6,11,16,26]).includes(w[1])&&active.includes(w[2])&&w.slice(3).every(n=>n===0);
  return (op===57&&[2,5,10].includes(status))||(op===2&&(old?[2,3]:[2,3,4]).includes(w[1])&&status===2);
 };
 const controlsRows=[];
 const control=(kind,name,w,op,status,expected,old=false)=>{
  const actual=evaluator(kind,w,op,status,old);
  need(actual===expected,"NON_NATIVE exact predicate data "+name);
  controlsRows.push({kind,name,words:w,opcode:op,status,active,expected,actual,archived_predicate:old,NON_NATIVE:true});
 };
 for(const n of [1,2,3,4])control("binary","binary"+n,binary(n),2,0,true);
 for(const n of [5,6,11,16,26])control("unary","unary"+n,unary(n),3,0,true);
 for(const n of [2,3,4])control("refusal","binaryshape"+n,binary(n),2,2,true);
 for(const n of [2,5,10])control("refusal","backward"+n,[57,left,0,0,0,0,0,0],57,n,true);
 for(const [kind,name,w,op,status]of [
  ["binary","unknown",binary(5),2,0],["binary","deadleft",binary(4,dead),2,0],
  ["binary","deadright",binary(4,left,dead),2,0],["binary","reserved",binary(4,left,right,1),2,0],
  ["unary","unknown",unary(7),3,0],["unary","dead",unary(11,dead),3,0],["unary","reserved",unary(16,left,1),3,0],
  ["refusal","addshape",binary(1),2,2],["refusal","divwrong",binary(4),2,5],
  ["refusal","unaryshape",unary(11),3,2],["refusal","backwardwrong",[57,left,0,0,0,0,0,0],57,7],
  ["unary","unpublishedExp",unary(12),3,0]
 ])control(kind,name,w,op,status,false);
 for(const [kind,name,w,op,status]of [
  ["binary","olddiv",binary(4),2,0],["unary","oldsqrt",unary(11),3,0],
  ["unary","oldsquare",unary(16),3,0],["refusal","olddivshape",binary(4),2,2]
 ])control(kind,name,w,op,status,false,true);
 need(controlsRows.length===31,"31 explicit NON_NATIVE source-predicate cases");
 const untouched=[["reference_contract",raw.reference_contract],["package_contract",raw.package_contract],
                  ["warning_workflow",raw.warning_workflow],["fixture",raw.fixture],["API",raw.api],
                  ["source_lineage_reader",raw.source_lineage],["observer",raw.observe],["run",raw.run],
                  ["common",raw.common],["protocol",raw.protocol]];
 for(const [role,s]of untouched)need(typeof s==="string","whole unchanged source "+role);
 const stale=[id(raw.readback).sha256,id(raw.controls).sha256,id(raw.lineage).sha256,id(raw.contract).sha256];
 for(const hash of stale)need(!workflow.includes(hash),"no stale current workflow fingerprint "+hash);
 const result={schema:"heptatorch.autograd3908-dispatch-repair-source-result.v1",
  status:"PASS_FIVE_FILE_SOURCE_REPAIR_ONLY",original_run:input.original_run,original_job:input.original_job,
  original_head:input.original_head,original_actual_run_failure_preserved:true,
  original_first_failed_wire_frame:null,original_wire_received:false,
  actual_log_identity:input.original_log,complete_source_inputs:input.inputs,
  complete_production:Object.entries(files).map(([path,s])=>({path,blob_sha:G(s,U),...id(s)})),
  complete_derivations:derivations,whole_old21_row_inverse_checks:true,
  unchanged_complete_sources:untouched.map(([role,s])=>({role,blob_sha:G(s,U),...id(s)})),
  complete_API_command_bindings:commandBodies,fixture_operation_census:operations,
  complete_NON_NATIVE_predicate_cases:controlsRows,
  future_actual_CPython_controls:{function:"readback_dispatch_regression",case_count:31,
    existing_getw_controls_unchanged:true,existing_Abs4_and49plus8_controls_unchanged:true,executed:false},
  workflow:{actual_steps:52,inline_steps:46,split_steps:6,commands_changed:false,identity_maps_only:true},
  actual_Python_executed:false,actual_native_executed:false,actual_Torch_executed:false,
  full_frontend_qualified:false,checks,check_count:checks.length};
 return {files,result};
}