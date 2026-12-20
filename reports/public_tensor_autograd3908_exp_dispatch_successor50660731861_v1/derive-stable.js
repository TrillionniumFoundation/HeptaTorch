function buildExp42DispatchCascade(fixed, source, U, Git) {
"use strict";
const checks=[], files={}, ledger=[];
const T="tests/public_tensor_autograd_main3908_frontend_v1/";
const P="tools/public_tensor_autograd_main3908_frontend_v1/";
const W=".github/workflows/hia-public-tensor-autograd-main3908-frontend.yml";
const changed=[T+"readback.py",T+"getw_source_controls.py",P+"source-derivations.json",P+"contract.json",W];
const need=(ok,label)=>{if(!ok)throw Error("Exp42 dispatch SOURCE: "+label);checks.push(label);};
const identityCache=new Map(),pinCache=new Map();
const id=raw=>{if(!identityCache.has(raw))identityCache.set(raw,U.identity(raw));return identityCache.get(raw);};
const pin=raw=>{if(!pinCache.has(raw))pinCache.set(raw,{blob_sha:Git(raw,U),...id(raw)});return pinCache.get(raw);};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const pretty=o=>JSON.stringify(o,null,2)+"\n";
const clone=o=>JSON.parse(JSON.stringify(o));
const roster=JSON.parse(source.candidate_roster);
need(roster.complete_production.length===42&&roster.production_files===42,"fixed complete42 candidate roster");
need(fixed.current_production_publication==="81b5a8adcfbc5e9a0457ffbf0e08ba74bf333305","real published dispatch repair parent");
need(fixed.candidate_Ready.blob_sha==="f0213d3d023da8c1493f09aa9da42dad98ac77d8","exact complete Exp42 predecessor");
const before=source.candidate, current=source.current;
const identities={};
for(const row of roster.complete_production){
 const raw=before[row.path];
 need(typeof raw==="string","whole candidate body "+row.path);
 need(same(pin(raw),row.after),"whole original candidate identity "+row.path);
 identities[row.path]=id(raw);
}
need(Object.keys(before).length===42,"only complete42 candidate bodies");
for(const path of changed){
 need(typeof current[path]==="string","whole current published beforeimage "+path);
 need(same(pin(current[path]),fixed.current_beforeimages[path]),"published five exact beforeimages "+path);
}
const change=(raw,a,b,label,edits)=>{
 const at=raw.indexOf(a);need(at>=0&&raw.indexOf(a,at+1)===-1,"unique edit anchor "+label);
 const edit={label,offset:at,before:a,after:b};
 const out=raw.slice(0,at)+b+raw.slice(at+a.length);
 need(out.slice(at,at+b.length)===b,"whole forward edit "+label);
 need(out.slice(0,at)+a+out.slice(at+b.length)===raw,"whole immediate inverse "+label);
 edits.push(edit);return out;
};
const apply=(raw,edits,label)=>{
 let value=raw;
 for(let i=0;i<edits.length;i++){
  const e=edits[i];need(Number.isSafeInteger(e.offset)&&e.offset>=0&&typeof e.before==="string"&&typeof e.after==="string","full edit fields "+label+"/"+i);
  need(value.slice(e.offset,e.offset+e.before.length)===e.before,"complete edit input "+label+"/"+i);
  value=value.slice(0,e.offset)+e.after+value.slice(e.offset+e.before.length);
 }
 return value;
};
const reverse=(raw,edits,label)=>{
 let value=raw;
 for(let i=edits.length-1;i>=0;i--){
  const e=edits[i];need(value.slice(e.offset,e.offset+e.after.length)===e.after,"complete inverse input "+label+"/"+i);
  value=value.slice(0,e.offset)+e.before+value.slice(e.offset+e.after.length);
 }
 return value;
};
const record=(path,after,edits)=>{
 need(reverse(after,edits,path)===before[path],"entire candidate restored "+path);
 need(apply(before[path],edits,path)===after,"entire candidate forward "+path);
 files[path]=after;
 ledger.push({path,published_current_before:pin(current[path]),candidate_before:pin(before[path]),candidate_after:pin(after),complete_edits:edits,whole_forward_equal:true,whole_inverse_equal:true});
};
const readEdits=[];
let reader=before[T+"readback.py"];
reader=change(reader,"words[1] in (1, 2, 3) and words[2] in active","words[1] in (1, 2, 3, 4) and words[2] in active","binary existing Div4",readEdits);
reader=change(reader,"words[1] in (5, 6, 26) and words[2] in active","words[1] in (5, 6, 11, 12, 16, 26) and words[2] in active","unary existing Sqrt11 Square16 and retained Exp12",readEdits);
reader=change(reader,"words[1] in (2, 3) and status == 2","words[1] in (2, 3, 4) and status == 2","existing Div shape exact status2",readEdits);
need(reader===source.fixed_readback_after&&same(pin(reader),fixed.fixed_readback_after),"already frozen complete3-expression candidate");
record(T+"readback.py",reader,readEdits);
const template=source.control_template;
need(template.startsWith("def readback_dispatch_regression(c, contract, inputs, *, exp=False):\n")&&template.endsWith("\n\n\n"),"complete original published control template");
need(current[T+"getw_source_controls.py"].includes(template),"entire template retained in real current controls");
need(current[T+"getw_source_controls.py"].includes("    reader_dispatch_regression = readback_dispatch_regression(c, contract, inputs)\n"),"current80 case control remains baseline-only");
need(!before[T+"getw_source_controls.py"].includes("def readback_dispatch_regression("),"candidate has no preexisting duplicate regression");
const controlEdits=[];
let controls=before[T+"getw_source_controls.py"];
controls=change(controls,"def run(args):\n",template+"def run(args):\n","insert complete previously published AST predicate controller",controlEdits);
controls=change(controls,"    abs_selected_regression = abs_selected221_order_regression(c, contract, inputs)\n","    abs_selected_regression = abs_selected221_order_regression(c, contract, inputs)\n    reader_dispatch_regression = readback_dispatch_regression(c, contract, inputs, exp=True)\n","explicit Exp88 dispatch controller",controlEdits);
controls=change(controls,"        abs_selected221_order_regression=abs_selected_regression,\n","        abs_selected221_order_regression=abs_selected_regression,\n        readback_dispatch_regression=reader_dispatch_regression,\n","retain complete AST controller result",controlEdits);
need(controls.includes("import ast\n")&&controls.includes("import copy\n"),"existing real AST and deepcopy imports");
need(controls.includes('actual_Python_source_controls_executed=True')&&controls.includes('actual_HIA_executed=False'),"future actual CPython report retains execution distinctions");
record(T+"getw_source_controls.py",controls,controlEdits);
const line=JSON.parse(before[P+"source-derivations.json"]),curLine=JSON.parse(current[P+"source-derivations.json"]);
need(pretty(line)===before[P+"source-derivations.json"],"lossless exact original lineage JSON serialization");
need(pretty(curLine)===current[P+"source-derivations.json"],"lossless exact current lineage JSON serialization");
need(line.complete_parent_source_derivations===curLine.complete_parent_source_derivations,"same complete untouched historical parent text");
const keys=Object.keys(line.current3908_integration.complete_file_rebindings);
need(keys.length===21,"all21 complete original rebindings");
const parent=JSON.parse(line.complete_parent_source_derivations);
need(same([...keys].sort(),Object.keys(parent.complete_file_derivations).sort()),"all21 historical source key members; each original order retained");
const sourceRows=[];
for(const key of keys){
 const row=line.current3908_integration.complete_file_rebindings[key],p=parent.complete_file_derivations[key];
 need(row.complete_parent===p.complete_current&&same(row.parent_identity,p.current_identity),"whole historical parent binding "+key);
 need(same(id(row.complete_parent),row.parent_identity)&&same(id(row.complete_current),row.current_identity),"whole historical/current identities "+key);
 const forward=apply(row.complete_parent,row.complete_edits,key);
 need(forward===row.complete_current,"entire original21 forward "+key);
 need(reverse(row.complete_current,row.complete_edits,key)===row.complete_parent,"entire original21 inverse "+key);
 if(Object.prototype.hasOwnProperty.call(before,row.path))need(before[row.path]===row.complete_current,"candidate actual body joined "+key);
 sourceRows.push({historical_path:key,path:row.path,parent_identity:row.parent_identity,current_identity:row.current_identity,complete_edits:row.complete_edits.length});
}
const entry=keys.find(k=>line.current3908_integration.complete_file_rebindings[k].path===T+"readback.py");
need(typeof entry==="string","one complete current reader lineage row");
const nextLine=clone(line),row=nextLine.current3908_integration.complete_file_rebindings[entry];
row.complete_current=reader;row.current_identity=id(reader);row.complete_edits.push(...readEdits);
need(apply(row.complete_parent,row.complete_edits,"new full reader")===reader,"new complete reader historical forward");
need(reverse(reader,row.complete_edits,"new full reader")===row.complete_parent,"new complete reader historical inverse");
for(const key of keys)if(key!==entry)need(same(nextLine.current3908_integration.complete_file_rebindings[key],line.current3908_integration.complete_file_rebindings[key]),"other whole rebinding unchanged "+key);
for(const key of Object.keys(line))if(key!=="current3908_integration")need(same(nextLine[key],line[key]),"other complete lineage section unchanged "+key);
for(const key of Object.keys(line.current3908_integration))if(key!=="complete_file_rebindings")need(same(nextLine.current3908_integration[key],line.current3908_integration[key]),"other integration section unchanged "+key);
const nextLineRaw=pretty(nextLine),oldLineRaw=before[P+"source-derivations.json"];
let left=0;while(left<oldLineRaw.length&&left<nextLineRaw.length&&oldLineRaw[left]===nextLineRaw[left])left++;
let right=0;while(right<oldLineRaw.length-left&&right<nextLineRaw.length-left&&oldLineRaw[oldLineRaw.length-1-right]===nextLineRaw[nextLineRaw.length-1-right])right++;
const lineEdits=[{label:"only complete reader text identity and appended three exact inverse coordinates",offset:left,before:oldLineRaw.slice(left,oldLineRaw.length-right),after:nextLineRaw.slice(left,nextLineRaw.length-right)}];
record(P+"source-derivations.json",nextLineRaw,lineEdits);
const contract=JSON.parse(before[P+"contract.json"]),nextContract=clone(contract);
need(pretty(contract)===before[P+"contract.json"],"exact whole old contract encoding");
for(const path of changed.slice(0,3)){
 need(same(contract.production_files[path],id(before[path])),"old production contract binding "+path);
 nextContract.production_files[path]=id(files[path]);
}
need(same(contract.source_derivations,id(before[P+"source-derivations.json"])),"old whole lineage contract field");
need(same(contract.getw_provider_source_repair.controls,id(before[T+"getw_source_controls.py"])),"old whole getw controls contract field");
nextContract.source_derivations=id(files[P+"source-derivations.json"]);
nextContract.getw_provider_source_repair.controls=id(files[T+"getw_source_controls.py"]);
const contractEdits=[];
let contractRaw=before[P+"contract.json"];
const replacements=changed.slice(0,3).map(path=>({path,old:id(before[path]),next:id(files[path]),expected:path===T+"readback.py"?1:2}));
for(const q of replacements){
 const pattern=new RegExp('"bytes": '+q.old.bytes+',\\n([ ]+)"sha256": "'+q.old.sha256+'"',"g");
 const matches=[...contractRaw.matchAll(pattern)];
 need(matches.length===q.expected,"exact semantic contract pin occurrence count "+q.path);
 for(let i=matches.length-1;i>=0;i--){
  const m=matches[i],b=m[0],a='"bytes": '+q.next.bytes+',\n'+m[1]+'"sha256": "'+q.next.sha256+'"';
  const e={label:"complete contract pin "+q.path,offset:m.index,before:b,after:a};
  contractRaw=apply(contractRaw,[e],"contract pin");contractEdits.push(e);
 }
}
need(contractRaw===pretty(nextContract),"only five exact contract pin coordinates changed");
record(P+"contract.json",contractRaw,contractEdits);
const wfEdits=[];
let wf=before[W];
const wfTargets=[...changed.slice(0,3),P+"contract.json"];
for(const path of wfTargets){
 const b=JSON.stringify(path)+":"+JSON.stringify(id(before[path]));
 const a=JSON.stringify(path)+":"+JSON.stringify(id(files[path]));
 const points=[];let p=0;while((p=wf.indexOf(b,p))>=0){points.push(p);p+=b.length;}
 need(points.length===2,"two exact workflow pin maps "+path);
 for(let i=points.length-1;i>=0;i--){
  const e={label:"complete workflow pin "+path,offset:points[i],before:b,after:a};
  wf=apply(wf,[e],"workflow pin");wfEdits.push(e);
 }
}
record(W,wf,wfEdits);
const maps=raw=>raw.split("\n").map(s=>s.trim()).filter(s=>s.startsWith('pins = {"')).map(s=>JSON.parse(s.slice(7)));
const oldMaps=maps(before[W]),newMaps=maps(wf);
need(oldMaps.length===4&&newMaps.length===4,"four original compact maps retained; other multiline map untouched");
let targetMaps=0;
for(let i=0;i<oldMaps.length;i++){
 const a=oldMaps[i],b=newMaps[i];
 need(same(Object.keys(a),Object.keys(b)),"whole workflow map members order "+i);
 if(a[T+"readback.py"]){
  targetMaps++;
  for(const key of Object.keys(a))need(same(b[key],wfTargets.includes(key)?id(files[key]):a[key]),"complete map identity "+i+"/"+key);
 }else need(same(a,b),"other compact source/install pin map unchanged "+i);
}
need(targetMaps===2,"two and only two changed frontend SOURCE/native maps");
need(wf.includes('  tensor:\n    needs: source\n    if: "false"\n'),"exact original quoted false native job gate");
const nativeAt=wf.indexOf("\n  tensor:\n");
const steps=raw=>raw.split("\n").filter(l=>/^      -(?:$| )/.test(l)).length;
const sourceAt=wf.indexOf("\n  source:\n");
need(sourceAt>0&&nativeAt>sourceAt&&steps(wf.slice(sourceAt,nativeAt))===4&&steps(wf.slice(nativeAt))===52,"complete four SOURCE and52 native workflow steps preserved");
const warningWorkflow=before[".github/workflows/hia-public-autograd-gradient-warning-source.yml"];
need(steps(warningWorkflow.slice(warningWorkflow.indexOf("\njobs:\n")))===3,"three unchanged shared warning steps");
need(nextContract.native_execution_enabled===false&&nextContract.native===null&&nextContract.exp_extension.native_execution_enabled===false,"new image qualification remains absent");
need(nextContract.exp_extension.current_native===null&&nextContract.exp_extension.full_frontend_qualified===false,"Exp semantic scopes remain null and false");
need(nextContract.exp_extension.current_direct_class_methods===83&&nextContract.exp_extension.complete_population.cases===88&&nextContract.exp_extension.complete_population.actions===1127&&nextContract.exp_extension.complete_population.captures===604&&nextContract.exp_extension.complete_population.grad_actions===206,"complete unchanged Exp public population");
need(same(nextContract.exp_extension.original8_native_refusal_codes,[5,2,5,2,2,10,2,2]),"all original eight exact native refusal codes");
const fixture=JSON.parse(before[T+"autograd-fixtures.json"]);
need(fixture.cases.length===88&&fixture.cases.reduce((n,c)=>n+c.actions.length,0)===1127,"whole unchanged88 fixture population");
const opcounts={};for(const c of fixture.cases)for(const a of c.actions)opcounts[a.op]=(opcounts[a.op]||0)+1;
for(const op of ["add","sub","mul","div","relu","neg","abs","square","sqrt","exp","sub_refusal","mul_refusal","div_refusal"])need(opcounts[op]>0,"original fixture contains admitted operation "+op);
const api=before[P+"package/heptatorch/tensors.py"],classes={};
const lines=api.split("\n");let className=null;
for(const line of lines){
 const m=/^class ([A-Za-z_]\w*)\b/.exec(line);
 if(m){className=m[1];classes[className]=[];}
 else if(line&&line[0]!==" "&&line[0]!=="\t"&&!line.startsWith("#"))className=null;
 const f=/^    def ([A-Za-z_]\w*)\(/.exec(line);
 if(f&&className)classes[className].push(f[1]);
}
need(classes.Tensor.length===37&&classes.Runtime.length===45&&classes.NativeError.length===1,"exact class-indented83 methods; nested_decode.pairs excluded");
const nativepairs={_add:[2,1],_sub:[2,2],_mul:[2,3],_div:[2,4],_relu:[3,5],_neg:[3,6],_sqrt:[3,11],_square:[3,16],_abs:[3,26],_exp:[3,12]};
for(const [name,pair]of Object.entries(nativepairs)){
 const start=api.indexOf("    def "+name+"(");need(start>=0,"original complete Runtime native method "+name);
 const end=api.indexOf("\n    def ",start+1),body=api.slice(start,end<0?api.length:end);
 const expected="self._exchange_locked([("+pair[0]+", "+pair[1]+",";
 need(body.includes(expected),"original public/native pair "+name);
}
const modelRows=[],active=[4311744513,4311744514],dead=4311744515;
const binary=(code,a=active[0],b=active[1],tail=0)=>[2,code,a,b,tail,0,0,0];
const unary=(code,a=active[0],tail=0)=>[3,code,a,tail,0,0,0,0];
const predicates={
 binary:w=>[1,2,3,4].includes(w[1])&&active.includes(w[2])&&active.includes(w[3])&&w.slice(4).every(v=>v===0),
 unary:w=>[5,6,11,12,16,26].includes(w[1])&&active.includes(w[2])&&w.slice(3).every(v=>v===0),
 refusal:(w,o,s)=>(o===57&&[2,5,10].includes(s))||(o===2&&[2,3,4].includes(w[1])&&s===2)
};
const oldpred={
 binary:w=>[1,2,3].includes(w[1])&&active.includes(w[2])&&active.includes(w[3])&&w.slice(4).every(v=>v===0),
 unary:w=>[5,6,26].includes(w[1])&&active.includes(w[2])&&w.slice(3).every(v=>v===0),
 refusal:(w,o,s)=>(o===57&&[2,5,10].includes(s))||(o===2&&[2,3].includes(w[1])&&s===2)
};
const checkModel=(kind,name,words,opcode,status,expected,archived=false)=>{
 const actual=(archived?oldpred:predicates)[kind](words,opcode,status);
 need(actual===expected,"explicit NON_NATIVE three-predicate model "+name);
 modelRows.push({name,kind,words,active:[...active],opcode,status,expected,actual,archived,NON_NATIVE:true});
};
for(const n of [1,2,3,4])checkModel("binary","binary_code_"+n,binary(n),2,0,true);
for(const n of [5,6,11,16,26,12])checkModel("unary","unary_code_"+n,unary(n),3,0,true);
for(const n of [2,3,4])checkModel("refusal","binary_shape_status2_code_"+n,binary(n),2,2,true);
for(const n of [2,5,10])checkModel("refusal","backward_status_"+n,[57,active[0],0,0,0,0,0,0],57,n,true);
const refusals=[
["binary","unknown_binary_code",binary(5),2,0],["binary","binary_dead_left",binary(4,dead),2,0],["binary","binary_dead_right",binary(4,active[0],dead),2,0],["binary","binary_reserved_word",binary(4,active[0],active[1],1),2,0],
["unary","unknown_unary_code",unary(7),3,0],["unary","unary_dead_handle",unary(11,dead),3,0],["unary","unary_reserved_word",unary(16,active[0],1),3,0],
["refusal","add_shape_status_is_not_admitted",binary(1),2,2],["refusal","div_wrong_status",binary(4),2,5],["refusal","unary_shape_status_is_not_admitted",unary(11),3,2],["refusal","backward_wrong_status",[57,active[0],0,0,0,0,0,0],57,7]];
for(const r of refusals)checkModel(...r,false);
for(const r of [["binary","archived_div_refused",binary(4),2,0],["unary","archived_sqrt_refused",unary(11),3,0],["unary","archived_square_refused",unary(16),3,0],["refusal","archived_div_shape_refused",binary(4),2,2],["unary","archived_exp_refused",unary(12),3,0]])checkModel(...r,false,true);
need(modelRows.length===32,"exact32 explicit NON_NATIVE model rows; future CPython separately gated");
const nextRoster=clone(roster);
nextRoster.schema="heptatorch.public.autograd.main3908-Exp42-dispatch-successor-production.v1";
nextRoster.status="SOURCE_CANDIDATE_FULL42_CURRENT_BEFOREIMAGES_AND_DISPATCH_CASCADE";
nextRoster.parent_publication=fixed.current_production_publication;
nextRoster.previous_complete_candidate_Ready=fixed.candidate_Ready;
nextRoster.previous_complete_candidate_roster=fixed.candidate_roster;
nextRoster.changed_from_previous_candidate=5;nextRoster.unchanged_previous_candidate_files=37;
for(const row of nextRoster.complete_production){
 row.previous_candidate_after=clone(row.after);
 if(changed.includes(row.path)){
  row.previous_published_before=clone(row.published_before);
  row.published_before=pin(current[row.path]);row.after=pin(files[row.path]);row.changed_from_previous_candidate=true;
  if(row.complete_storage)delete row.complete_storage;
 }else{need(same(pin(before[row.path]),row.after),"whole unchanged37 body "+row.path);row.changed_from_previous_candidate=false;}
}
need(nextRoster.complete_production.filter(r=>r.changed_from_previous_candidate).length===5,"only five candidate bodies changed");
need(nextRoster.complete_production.filter(r=>r.published_before!==null).length===35,"35 existing and seven new paths retained");
need(nextRoster.complete_production.filter(r=>r.published_before===null).length===7,"seven original new-path requirements retained");
for(const row of nextRoster.complete_production)row.changed_from_historical=!same(row.after,row.historical_candidate_after);
nextRoster.changed_from_historical_candidate=nextRoster.complete_production.filter(r=>r.changed_from_historical).length;
nextRoster.unchanged_historical_candidate_files=42-nextRoster.changed_from_historical_candidate;
const storageFiles={},parts=[];let offset=0,byteOffset=0;
while(offset<nextLineRaw.length){
 let end=Math.min(offset+800000,nextLineRaw.length);
 if(end<nextLineRaw.length&&nextLineRaw.charCodeAt(end-1)>=0xd800&&nextLineRaw.charCodeAt(end-1)<=0xdbff)end--;
 let raw=nextLineRaw.slice(offset,end);
 while(id(raw).bytes>800000){end--;raw=nextLineRaw.slice(offset,end);}
 const path=fixed.output_prefix+"/storage/source-derivations/part-"+String(parts.length).padStart(4,"0")+".txt";
 const p=pin(raw);need(p.bytes>0&&p.bytes<=800000,"bounded complete new lineage piece "+parts.length);
 parts.push({ordinal:parts.length,byte_offset:byteOffset,character_offset:offset,character_end:end,path,...p});
 storageFiles[path]=raw;offset=end;byteOffset+=p.bytes;
}
need(byteOffset===id(nextLineRaw).bytes&&parts.map(p=>storageFiles[p.path]).join("")===nextLineRaw,"full new lineage parts EOF and whole identity");
const storageManifest={schema:"heptatorch.complete-UTF8-source-storage.v1",label:"Exp42 exact reader-dispatch successor lineage",whole:pin(nextLineRaw),whole_characters:nextLineRaw.length,max_piece_bytes:800000,parts,join:"Concatenate complete UTF8 pieces in ordinal order; verify whole bytes, SHA256 and Git identity.",whole_aggregate_direct_GET:false,manifest_is_a_SOURCE_storage_plan:true,source_only:true,native_executed:false,Torch_executed:false};
const manifestPath=fixed.output_prefix+"/storage/source-derivations/manifest.json";
const manifestRaw=pretty(storageManifest);storageFiles[manifestPath]=manifestRaw;
nextRoster.complete_production.find(r=>r.path===P+"source-derivations.json").complete_storage={manifest:{path:manifestPath,...pin(manifestRaw)},whole:pin(nextLineRaw),piece_count:parts.length,whole_aggregate_GET_forbidden:true};
nextRoster.current_native_image=null;nextRoster.publication_commit=null;nextRoster.actual_native_execution=false;
for(const oldHash of [id(before[T+"readback.py"]).sha256,id(before[T+"getw_source_controls.py"]).sha256,id(before[P+"source-derivations.json"]).sha256,id(before[P+"contract.json"]).sha256]){
 for(const sourceRow of roster.complete_production){
  const path=sourceRow.path,raw=Object.prototype.hasOwnProperty.call(files,path)?files[path]:before[path];
  if(path===P+"source-derivations.json")continue;
  need(!raw.includes(oldHash),"no stale active changed-body hash "+path+"/"+oldHash);
 }
}
const result={
 schema:"heptatorch.public.autograd.main3908-Exp42-dispatch-successor-source-proof.v1",
 status:"PASS_COMPLETE_FIVE_FILE_SOURCE_CASCADE_AND_EXACT_INVERSES_ONLY",
 current_published_parent:fixed.current_production_publication,
 complete_previous_candidate_Ready:fixed.candidate_Ready,
 complete_previous_candidate_roster:fixed.candidate_roster,
 original_actual_run:50660731861,original_actual_run_failure_preserved:true,
 original_actual_first_failed_wire_frame:null,actual_original_wire_received:false,
 changed_candidate_files:5,unchanged_candidate_files:37,complete_production_files:42,
 complete_current_beforeimages:fixed.current_beforeimages,
 complete_derived_files:changed.map(path=>({path,...pin(files[path])})),
 complete_source_derivations:ledger,
 complete_original21_rebinding_checks:sourceRows,
 complete_direct_Runtime_pairs:nativepairs,
 complete_class_method_names:classes,
 complete_fixture_identity:id(before[T+"autograd-fixtures.json"]),
 complete_fixture_operations:opcounts,
 complete_negative_zero_tokens_preserved:true,
 complete_fixture_bytes_unchanged:true,
 explicit_NON_NATIVE_predicate_model:{cases:32,complete_rows:modelRows,actual_CPython_executed:false,actual_HIA_executed:false,actual_Tensor_executed:false,actual_Torch_executed:false},
 future_CPython_AST_controller:{entry:"readback_dispatch_regression(c, contract, inputs, exp=True)",whole_function_identity:id(template),actual_predicates:3,source_bound_Runtime_methods:10,complete_controls:32,invoked_by_existing_getw_run:true,executed_in_this_SOURCE_review:false},
 production_roster:nextRoster,
 complete_new_lineage_storage_manifest:{path:manifestPath,...pin(manifestRaw)},complete_new_lineage_storage:storageManifest,
 checks:checks.length,complete_checks:checks,
 native_execution_enabled:false,current_native_image:null,private_provider_activation_changed:false,
 actual_CPython_executed:false,actual_native_executed:false,actual_Torch_executed:false,
 actual_log_reads:0,actual_payload_reads:0,decoder_calls:0,START_created:false,refs_written:false,
 scope:"Complete immutable SOURCE bodies, exact structural identities and explicit JavaScript predicate model only. Future actual CPython, native image, wire and Torch outcomes are not inferred."
};
return {files,storageFiles,result};
}