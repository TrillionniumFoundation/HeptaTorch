function buildMainSaved6Core(input,U) {
"use strict";
const need=(v,m)=>{if(!v)throw Error(m);};
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const pin=(s,id,label)=>{need(typeof s==="string"&&/^[\x00-\x7f]*$/.test(s),label+" complete ASCII");need(equal(U.identity(s),id),label+" complete identity");};
const MAIN={bytes:11992049,sha256:"98d165ad55f57230f8c56617aca23fde128e73682375fbddfc945ba818d36836"};
const DONOR={bytes:11299969,sha256:"9e6dc820385807e5a357a23bd912653a3a339d33c03f1c5529ae83beb2d3cf51"};
const OWNER={bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"};
const RNG={bytes:23515,sha256:"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"};
pin(input.main_source,MAIN,"main3727");pin(input.donor_source,DONOR,"donor3439");
pin(input.Owner,OWNER,"exact independently reviewed Owner");pin(input.rng,RNG,"original RNG");
const helperPins=[
["saved6prefix_v1_request",{bytes:4150,sha256:"ec2f8770b16c17a0221beca133f5adf68d42e828d578e58ca17cb97aae5368c0"}],
["saved6prefix_v1_probe",{bytes:9004,sha256:"aaf84d290b4ee2033e080bb83ad13adc4dece6c2480db82528fc0e75afcc8598"}],
["saved6prefix_v1_select",{bytes:10055,sha256:"bf5f9598e0f8573d675f1cfc9780f3ae2613fe426dfd8b9330084d749cd71565"}],
["saved6prefix_v1_run",{bytes:7526,sha256:"e1d3e054aaa3c28292d53f4314e552bc70526dbff0c223047fd6ae3bc3994d6a"}],
["saved6prefix_v1_execute",{bytes:9301,sha256:"07fe4400f8aa0f092edd2d1bedfab5ea71308dbbbcd36b76d0ea83652e43fcab"}],
["saved6prefix_v1_prepare",{bytes:2761,sha256:"d3f37696d6afaa8edfbbdaf6ad9eb6c360ec7e9fc043fe6f4251efa89a11fbb0"}]];
need(Object.keys(input.helpers).sort().join("\n")===helperPins.map(x=>x[0]).sort().join("\n"),"exact six complete helpers");
helperPins.forEach(([n,p])=>pin(input.helpers[n],p,n));
function abi(header) {
 const m=/^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (?:entry\([^)]*\)|external\(\))$/.exec(header);
 need(m,"complete function header");
 return [(m[2]?m[2].split(","):[]).map(x=>x.split(":")[1]),m[3]?m[3].split(","):[],m[4]?m[4].split(",").sort():[]];
}
function split(raw,count) {
 const first=/^hia-asm.v1 hepta.hia.program.v8 [A-Za-z_][A-Za-z_0-9]*\n/.exec(raw);need(first,"complete original aggregate header");
 const rows=[],map={};let at=first[0].length;
 while(at<raw.length) {
  const e=raw.indexOf("\n",at);need(e>=0,"header end");const header=raw.slice(at,e);
  const m=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(/.exec(header);need(m&&!map[m[1]],"unique complete definition at "+at);
  const end=raw.indexOf("\nend\n",e);need(end>=0,"function end");const body=raw.slice(at,end+5);
  const calls=[...body.matchAll(/\{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(x=>x[1]);
  need(calls.length===body.split(" = call(").length-1,"all original call instructions parsed "+m[1]);
  const f={name:m[1],offset:at,end:end+5,header,body,abi:abi(header),calls};rows.push(f);map[f.name]=f;at=end+5;
 }
 need(rows.length===count,"exact aggregate function population "+count);
 return {header:first[0],rows,map};
}
const main=split(input.main_source,3727),donor=split(input.donor_source,3439);
const renameHead=(b,n)=>b.replace(/^fn [A-Za-z_][A-Za-z_0-9]*\(/,"fn "+n+"(");
const neutral=b=>renameHead(b,"EXACT_FUNCTION_NAME");
const callsRename=(b,m)=>b.replace(/"function":"([A-Za-z_][A-Za-z_0-9]*)"/g,(s,n)=>'"function":"'+(m[n]||n)+'"');
const missing=donor.rows.filter(f=>!main.map[f.name]).map(f=>f.name);
const changed=donor.rows.filter(f=>main.map[f.name]&&main.map[f.name].body!==f.body);
const identical=donor.rows.filter(f=>main.map[f.name]&&main.map[f.name].body===f.body);
const mainAdded=main.rows.filter(f=>!donor.map[f.name]).map(f=>f.name);
need(missing.length===60&&changed.length===94&&identical.length===3285&&mainAdded.length===348,"whole two-parent difference populations");
for(const f of donor.rows)if(main.map[f.name])need(equal(f.abi,main.map[f.name].abi),"all same-name original ABI "+f.name);
const currentRename={};
for(const n of missing)if(main.map["main3692dag_"+n])currentRename[n]="main3692dag_"+n;
currentRename.ranknretain_v1_public_node="main3722retain_public_node";
currentRename.ranknretain_v1_grad_get="main3722retain_grad_get";
need(Object.keys(currentRename).length===31,"31 complete current feature correspondences");
const activeCorrespondences=[];
for(const [oldName,newName]of Object.entries(currentRename)) {
 let expected=callsRename(renameHead(donor.map[oldName].body,newName),currentRename);
 const extra=[];
 if(oldName==="ranknretain_v1_target"||oldName==="ranknretain_v1_capture") {
  need(expected.split('"function":"ranknmmad3128_node"').length===2,"one existing normal-retained extension");
  expected=expected.replace('"function":"ranknmmad3128_node"','"function":"main3722retain_node"');
  extra.push({before:"ranknmmad3128_node",after:"main3722retain_node",meaning:"Preserve already integrated main normal-retained target/active capture extension."});
 }
 need(expected===main.map[newName].body,"complete namespaced body correspondence "+oldName);
 need(equal(donor.map[oldName].abi,main.map[newName].abi),"mapped actual ABI "+oldName);
 activeCorrespondences.push({old:oldName,current:newName,donor:U.identity(donor.map[oldName].body),main:U.identity(main.map[newName].body),extra_existing_main_edits:extra});
}
const allMainBodyIndex=new Map();
for(const f of main.rows){const key=neutral(f.body);if(!allMainBodyIndex.has(key))allMainBodyIndex.set(key,[]);allMainBodyIndex.get(key).push(f.name);}
const scopeMap={},scopeAdditions=[],scopeOrder=[],active=new Set(),done=new Set();
function scopeVisit(name) {
 if(done.has(name))return;need(!active.has(name),"original exclusion DAG");active.add(name);
 const old=donor.map[name];need(old,"complete exclusion donor "+name);
 for(const c of old.calls)scopeVisit(c);
 const relocated=callsRename(old.body,scopeMap),matches=allMainBodyIndex.get(neutral(relocated));
 if(matches&&matches.length){scopeMap[name]=matches.includes(name)?name:matches[0];}
 else {const n="mainsaved6_scope_"+name;need(!main.map[n],"fresh isolated name");scopeMap[name]=n;
  scopeAdditions.push({name:n,origin:name,body:renameHead(relocated,n),kind:"exact-original-exclusion-scope",original:old.body});}
 scopeOrder.push(name);active.delete(name);done.add(name);
}
scopeVisit("ranknf32dag_extended");
need(scopeOrder.length===63&&scopeAdditions.length===19,"original 63-body domain with exactly 19 necessary isolated bodies");
for(const n of scopeOrder){
 const old=donor.map[n],target=scopeAdditions.find(f=>f.name===scopeMap[n])||main.map[scopeMap[n]];
 need(target&&target.body===renameHead(callsRename(old.body,scopeMap),scopeMap[n]),"every entire exclusion body/call preserved "+n);
 need(equal(abi(target.body.split("\n")[0]),old.abi),"exclusion ABI "+n);
}
const featureNames=["ranknshared147_query_lookup","rankngraph147_query_lookup","owner69_f32_strided_view","ranknf32fill3394_candidate","ranknf32dag_admit","ranknf32dag_tensor","ranknf32dag_make","ranknf32dag_needs_pair","ranknf32dag_public_matmul","ranknlegacy202_storage_rows","ranknlegacy202_private_span","ranknlegacy202_page_disjoint","ranknlegacy202_layout","ranknlegacy202_work_zero","ranknlegacy202_table_count","ranknlegacy202_parent_refs","ranknlegacy202_leaf_lifecycle","ranknlegacy202_leaf_state_valid","ranknlegacy202_query_lookup"];
const additions=[...scopeAdditions];
for(const name of featureNames){need(!main.map[name]&&donor.map[name],"new exact missing feature "+name);
 additions.push({name,origin:name,body:callsRename(donor.map[name].body,currentRename),kind:"donor-feature-with-current-normal-workers",original:donor.map[name].body});}
const boolAlias="rankn_bool_bitwise_not_previous_unary_tensor";
need(neutral(donor.map[boolAlias].body)===neutral(main.map.rankn_i64_unary_tensor.body),"complete current Bool fallback matches original donor alias");
additions.push({name:boolAlias,origin:"rankn_i64_unary_tensor",body:renameHead(main.map.rankn_i64_unary_tensor.body,boolAlias),kind:"preserve-entire-current-Bool-fallback",original:main.map.rankn_i64_unary_tensor.body});
const commandAlias="mainsaved6_previous_command_argument";
need(neutral(donor.map.ranknf32dag_previous_command_argument.body)===neutral(main.map.command_argument.body),"entire current original command argument");
need(neutral(donor.map.ranknf32dag_previous_backward_command.body)===neutral(main.map.main3692compat_previous_backward_command.body),"entire current backward fallback");
additions.push({name:commandAlias,origin:"command_argument",body:renameHead(main.map.command_argument.body,commandAlias),kind:"preserve-entire-current-public-argument-fallback",original:main.map.command_argument.body});
const retainedMap={...currentRename,ranknf32dag_extended:scopeMap.ranknf32dag_extended};
for(const name of ["retainedfreed57_v1_request","retainedfreed57_v1_select","retainedfreed57_v1_audit","retainedfreed57_v1_prepare"]){
 need(!main.map[name],"new error7 helper");
 additions.push({name,origin:name,body:callsRename(donor.map[name].body,retainedMap),kind:"original-error7-with-isolated-exclusion-and-current-capture",original:donor.map[name].body});
}
const savedMap={...currentRename};
for(const n of ["ranknf32dag_graph","ranknf32dag_node_local","ranknf32dag_mark_parent","ranknf32dag_selected"])savedMap[n]=scopeMap[n];
for(const [name] of helperPins) {
 need(!main.map[name],"new Saved6 helper");
 additions.push({name,origin:name,body:callsRename(input.helpers[name],savedMap),kind:"original-Saved6-with-strict-original-graph-domain-and-current-numerics",original:input.helpers[name]});
}
const replacementRows=[];
function replace(name,newBody,kind,edits) {
 const old=main.map[name];need(old&&newBody!==old.body,"changed current function "+name);need(equal(old.abi,abi(newBody.split("\n")[0])),"preserve current replacement ABI "+name);
 replacementRows.push({name,offset:old.offset,old_body:old.body,new_body:newBody,kind,edits});
}
function one(name,from,to,meaning) {
 const b=main.map[name].body;need(b.split(from).length===2,"unique complete edit "+name);const out=b.replace(from,to);
 need(out.split(to).length===2&&out.replace(to,from)===b,"global inverse unique "+name);
 replace(name,out,meaning,[{before:from,after:to,offset:b.indexOf(from)}]);
}
const ca=callsRename(donor.map.command_argument.body,{...currentRename,ranknf32dag_previous_command_argument:commandAlias});
replace("command_argument",ca,"Add existing donor F32 graph observation for opcode32 operands; preserve entire main opcode3 and all other fallback.",[
 {donor_function:"command_argument",complete_donor:U.identity(donor.map.command_argument.body),call_mapping:{ranknf32dag_graph:currentRename.ranknf32dag_graph,ranknf32dag_previous_command_argument:commandAlias}}]);
one("softmin_protocol_previous_command",'"function":"matmul"','"function":"ranknf32dag_public_matmul"',"Strict old/current constructor dispatch: original matmul remains complete fallback.");
one("rng_command",'"function":"rng_strided_view"','"function":"owner69_f32_strided_view"',"Preserve original constructor then F32 view root retention/graph recording.");
for(const n of ["ranknf64prefix_previous_u1524_rankn_fill_admit","ranknf64prefix_previous_u1524_rankn_fill_lookup"])one(n,'"function":"f64ranknfill3219_candidate"','"function":"ranknf32fill3394_candidate"',"Original admission success first; additional full F32 leaf incoming-edge census.");
one("rankn_command",'call(s_g110,v113) {"function":"rankn_lookup"}','call(s_g110,v113,action_g110) {"function":"rankngraph147_query_lookup"}',"Only original 147 observation actions2/3 gain full graph/shared validation; original mutations retain fallback.");
one("ranknmmad3128_query_lookup",'"function":"u1524_rankn_leaf_lookup"','"function":"ranknlegacy202_query_lookup"',"Preserve main normal-retained/owned success; only original failed lookup reaches complete strict legacy lifecycle audit.");
replace("rankn_i64_unary_tensor",donor.map.rankn_i64_unary_tensor.body,"Add existing exact Bool logical-not selection with the entire current I64 body under its original donor alias.",[
 {donor_function:"rankn_i64_unary_tensor",complete_donor:U.identity(donor.map.rankn_i64_unary_tensor.body),current_full_fallback:boolAlias}]);
need(replacementRows.length===8&&additions.length===50,"eight explicit dispatch changes and fifty appended functions");
need(new Set(additions.map(x=>x.name)).size===50&&additions.every(x=>!main.map[x.name]),"all added names fresh");
const ordered=replacementRows.slice().sort((a,b)=>a.offset-b.offset);let before=0,rewritten="",shift=0;
for(const r of ordered){need(input.main_source.slice(r.offset,r.offset+r.old_body.length)===r.old_body,"whole source coordinate "+r.name);r.new_offset=r.offset+shift;
 rewritten+=input.main_source.slice(before,r.offset)+r.new_body;before=r.offset+r.old_body.length;shift+=r.new_body.length-r.old_body.length;}
rewritten+=input.main_source.slice(before);const fragment=additions.map(x=>x.body).join("");const source=rewritten+fragment;
let inverse=source;need(inverse.endsWith(fragment),"exact complete appended fragment inverse");inverse=inverse.slice(0,-fragment.length);
for(const r of ordered.slice().reverse()){need(inverse.split(r.new_body).length===2,"whole unique replacement inverse "+r.name);inverse=inverse.replace(r.new_body,r.old_body);}
need(inverse===input.main_source,"entire global inverse to exact main source");
let positional=source.slice(0,-fragment.length);
for(const r of ordered.slice().reverse()){need(positional.slice(r.new_offset,r.new_offset+r.new_body.length)===r.new_body,"independent coordinate inverse "+r.name);positional=positional.slice(0,r.new_offset)+r.old_body+positional.slice(r.new_offset+r.new_body.length);}
need(positional===input.main_source,"independent whole coordinate inverse");
const candidate=split(source,3777),changedSet=new Set(replacementRows.map(x=>x.name));
const mainPreservation=[];
for(const f of main.rows){const g=candidate.map[f.name];need(g&&equal(f.abi,g.abi),"all 3727 public/internal current ABI");
 const changed=changedSet.has(f.name);need(changed?g.body===replacementRows.find(x=>x.name===f.name).new_body:g.body===f.body,"all current body decisions "+f.name);
 mainPreservation.push({name:f.name,original:U.identity(f.body),candidate:U.identity(g.body),unchanged:!changed,original_offset:f.offset,candidate_offset:g.offset});}
for(const name of mainAdded)need(candidate.map[name].body===main.map[name].body,"all 348 main-added features entirely unchanged "+name);
const resolution=missing.map(name=>{
 let target=currentRename[name],mode="existing-complete-current-correspondence";
 if(!target&&candidate.map[name]){target=name;mode="explicit-source-addition";}
 if(!target&&name==="ranknf32dag_previous_command_argument"){target=commandAlias;mode="entire-current-fallback-alias";}
 if(!target&&name==="ranknf32dag_previous_backward_command"){target="main3692compat_previous_backward_command";mode="existing-entire-current-fallback";}
 if(!target&&scopeMap[name]){target=scopeMap[name];mode="original-exclusion-scope";}
 need(target&&candidate.map[target],"every old missing name resolved "+name);
 need(equal(donor.map[name].abi,candidate.map[target].abi),"every old missing ABI "+name);
 return {name,target,mode,original:U.identity(donor.map[name].body),candidate:U.identity(candidate.map[target].body)};
});
const addedProof=additions.map(x=>{
 const whole=U.identity(x.body),original=U.identity(x.original);
 const sourceKind=x.kind.startsWith("preserve-entire-current")?"main3727":x.origin.startsWith("saved6prefix_")?"Saved6-six":"donor3439";
 return {name:x.name,origin:x.origin,source_kind:sourceKind,kind:x.kind,original,whole,abi:abi(x.body.split("\n")[0]),complete_body:x.body};
});
const namedPreservedAliases=[];
for(const f of changed)for(const a of main.rows)if(a.name!==f.name&&neutral(a.body)===neutral(f.body))namedPreservedAliases.push({name:f.name,alias:a.name,old:U.identity(f.body),main:U.identity(a.body)});
const helperClosureRoots=["retainedfreed57_v1_prepare","saved6prefix_v1_prepare"];
const contracts={
 selected_error7:"Exactly original63 exclusion-call semantics and request/root/retained/seed guards; current main capture only after that strict selection.",
 selected_error6:"Exact original F32 matmul graph/local/mark/terminal validation and true Saved6 witness; no retained nodes in probe; original seed/shape/family/4096 guards unchanged.",
 current_math:"All main3692dag numeric workers and normal retained capture/sum remain whole-body unchanged.",
 new_main_features:"All 348 current additions, default scalar state rules, owned optimizer and loss/unary paths are unchanged.",
 public_dispatch:"Eight complete explicit edits; original Bool and command-argument fallbacks preserved whole under aliases; other six only exact call expressions.",
 Owner:"Exact root-reviewed26483-byte Owner; existing19 import APIs retained and two selected prepare APIs added; no generic error commit.",
 source_only:true,native_qualified:false,Torch_executed:false,Python_executed:false,VM_executed:false,qualification:"HOLD"
};
const report={
 schema:"heptatorch.main3727-saved6.complete-core-composition.v1",status:"SOURCE_COMPOSED_NOT_EXECUTED",
 parents:{main:MAIN,donor:DONOR},source:U.identity(source),Owner:OWNER,rng:RNG,
 main_functions:3727,candidate_functions:3777,added_functions:50,modified_functions:8,
 original_parent_comparison:{identical:3285,changed:94,missing:60,main_added:348},
 whole_global_inverse:true,whole_coordinate_inverse:true,all3727_existing_ABIs_unchanged:true,all348_main_added_bodies_unchanged:true,
 complete_main_body_preservation:mainPreservation,complete_missing60_resolution:resolution,
 complete31_active_correspondences:activeCorrespondences,
 complete_exclusion63_mapping:scopeOrder.map(n=>({name:n,target:scopeMap[n],old:U.identity(donor.map[n].body),candidate:U.identity(candidate.map[scopeMap[n]].body),cloned:scopeMap[n].startsWith("mainsaved6_scope_")})),
 complete24_original_body_aliases:namedPreservedAliases,
 complete8_replacement_ledger:ordered,
 complete50_added_functions:addedProof,
 complete_all_original94_body_differences:changed.map(f=>({name:f.name,donor:U.identity(f.body),main:U.identity(main.map[f.name].body),ABI_unchanged:true,current_preserved_under_primary_name:!changedSet.has(f.name)})),
 entry_roots:helperClosureRoots,contracts
};
need(new Set(namedPreservedAliases.map(x=>x.name)).size===24,"24 existing complete original-body aliases");
return {source,fragment,replacements:ordered,report,scope_mapping:scopeMap,current_mapping:currentRename,contracts};
}
return buildMainSaved6Core;