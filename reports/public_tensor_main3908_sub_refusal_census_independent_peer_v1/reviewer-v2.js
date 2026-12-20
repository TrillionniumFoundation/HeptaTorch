function reviewSubRefusalCensusIndependent(input, texts, U, G) {
"use strict";
const checks = [];
const need = (ok,label,detail=null) => {
  const row={ordinal:checks.length,label,pass:!!ok};
  if(detail!==null) row.detail=detail;
  checks.push(row);
  if(!ok){const e=new Error("Sub census independent SOURCE review: "+label);e.complete_checks=checks;throw e;}
};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const identity=x=>U.identity(x);
const pin=x=>({blob_sha:G(x,U),...identity(x)});
const clone=x=>JSON.parse(JSON.stringify(x));
const pretty=x=>JSON.stringify(x,null,2)+"\n";
const exactKeys=(a,b)=>same(Object.keys(a).sort(),Object.keys(b).sort());
const get=role=>{need(typeof texts[role]==="string","complete source is available: "+role);return texts[role];};
const paths=input.paths, roster=[];
need(input.schema==="heptatorch.sub-census-independent.fixed-source-input.v1","fixed independent input schema");
need(input.parent_publication==="abbf621eb5a8d0fa10e1902fbfc290340e93a879","exact published Sub parent");
need(input.forbidden_direct_whole_blob_shas.length===2&&new Set(input.forbidden_direct_whole_blob_shas).size===2,"two explicit large direct-GET prohibitions");
need(input.sources.length===35&&new Set(input.sources.map(x=>x.role)).size===35,"exact 35 source roles");
need(new Set(input.sources.map(x=>x.blob_sha)).size===35,"all 35 source identities are unique");
for(const p of input.sources){
 const raw=get(p.role), actual=pin(raw);
 need(Number.isSafeInteger(p.bytes)&&p.bytes>=0&&same(actual,{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole byte/SHA/Git source identity: "+p.role);
 need(!input.forbidden_direct_whole_blob_shas.includes(p.blob_sha),"bounded piece source, never whole lineage request: "+p.role);
 roster.push({role:p.role,...actual});
}
const ready=JSON.parse(get("ready")), authorRoster=JSON.parse(get("roster")), fixtureRaw=get("fixture"), fixture=JSON.parse(fixtureRaw);
need(ready.parent_publication===input.parent_publication&&authorRoster.source_parent===input.parent_publication,"author Ready/roster bind same published parent");
need(ready.scope.production_count===4&&ready.scope.readback_expression_changes===1&&authorRoster.production_count===4,"exact four production paths and single semantic expression");
need(ready.scope.source_only===true&&ready.scope.Python_executed===false&&ready.scope.native_executed===false&&ready.scope.Torch_executed===false&&ready.scope.actual_failure_inferred===false,"author qualification remains SOURCE only");
need(same(ready.complete_before_sources,input.before)&&same(ready.complete_after_sources,input.after),"independently fixed complete before/after identities");
const productionRows=authorRoster.files.filter(x=>x.kind==="production");
need(productionRows.length===4&&new Set(productionRows.map(x=>x.path)).size===4,"author roster contains four unique production paths");
for(const p of Object.values(paths)){
 const row=productionRows.find(x=>x.path===p);
 need(row&&same({blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256},input.after[p]),"publication path binds reviewed candidate: "+p);
}
const joined={}, joinedFacts=[];
for(const stage of ["before","after"]){
 const m=JSON.parse(get(stage+"-manifest")), fixed=input[stage][paths.lineage];
 need(same(m.whole,fixed),"lineage manifest exact "+stage+" whole identity");
 need(m.parts.length===9&&(m.max_piece_bytes??m.max_part_bytes)===900000,"nine bounded pieces with 900000-byte ceiling: "+stage);
 let bytes=0,chars=0,raw="";
 for(let i=0;i<m.parts.length;i++){
  const p=m.parts[i],piece=get("part:"+p.blob_sha), actual=pin(piece);
  need(p.ordinal===i&&p.byte_offset===bytes&&p.character_offset===chars&&p.character_end===chars+piece.length&&p.characters===piece.length,"contiguous ordered UTF8 offsets: "+stage+"/"+i);
  need(actual.bytes<=900000&&same(actual,{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"complete bounded part identity: "+stage+"/"+i);
  bytes+=actual.bytes;chars+=piece.length;raw+=piece;
 }
 need(chars===(m.whole_characters??m.character_count)&&bytes===fixed.bytes,"complete byte/character EOF: "+stage);
 need(same(pin(raw),fixed),"reconstructed full lineage SHA/Git: "+stage);
 joined[stage]=raw;joinedFacts.push({stage,...fixed,parts:9,characters:chars,direct_whole_GET:false});
}
const bm=JSON.parse(texts["before-manifest"]),am=JSON.parse(texts["after-manifest"]);
need(am.old_parts_reused===5&&am.new_parts===4,"exact five shared / four changed storage pieces");
for(let i=0;i<9;i++)need((am.parts[i].blob_sha===bm.parts[i].blob_sha)===(i<5)&&am.parts[i].reused_parent===(i<5),"whole storage-prefix retention: "+i);
const B={},A={};
for(const key of ["readback","contract","workflow"]){
 B[paths[key]]=get("before:"+paths[key]);A[paths[key]]=get("after:"+paths[key]);
 need(same(pin(B[paths[key]]),input.before[paths[key]])&&same(pin(A[paths[key]]),input.after[paths[key]]),"entire production source identity: "+key);
}
B[paths.lineage]=joined.before;A[paths.lineage]=joined.after;
const oldExpression="wanted_refusals == [5, 2, 5, 2, 2, 10]";
const newExpression="wanted_refusals == [5, 2, 5, 2, 2, 10, 2]";
const oldReader=B[paths.readback],newReader=A[paths.readback],at=oldReader.indexOf(oldExpression);
need(at===53801&&oldReader.split(oldExpression).length===2,"unique original complete ordered-list expression");
need(newReader.split(newExpression).length===2&&newReader.indexOf(newExpression)===at,"unique repaired complete ordered-list expression");
const exactEdit={offset:at,before:oldExpression,after:newExpression};
need(oldReader.slice(0,at)+newExpression+oldReader.slice(at+oldExpression.length)===newReader,"independent whole readback forward: one three-byte addition");
need(newReader.slice(0,at)+oldExpression+newReader.slice(at+newExpression.length)===oldReader,"independent whole readback inverse preserves every other byte");
need(newReader.length-oldReader.length===3&&identity(newReader).bytes-identity(oldReader).bytes===3,"exact semantic delta size");
const blockStart=newReader.lastIndexOf("    wanted_refusals =",at),blockEnd=newReader.indexOf("    return dict(",at);
need(blockStart>=0&&blockEnd>at,"complete refusal predicate source boundaries");
const completePredicate=newReader.slice(blockStart,blockEnd);
need(completePredicate.includes('[row["status"] for row in sessions[0]["complete_native_refusals"]] == wanted_refusals == [5, 2, 5, 2, 2, 2, 10]')===false,"no invented refusal sequence");
need(completePredicate.includes('[row["status"] for row in sessions[0]["complete_native_refusals"]] == wanted_refusals == [5, 2, 5, 2, 2, 10, 2]')&&completePredicate.includes('sessions[1]["complete_native_refusals"] == sessions[2]["complete_native_refusals"] == []'),"whole three-session predicate retains exact order and empty secondary sessions");
need(!/\bset\s*\(|\bsorted\s*\(/.test(completePredicate),"no set normalization, sorting or acceptance widening");
need(newReader.includes("actual_native_sessions=3, actual_native_refusals=7,")&&newReader.includes("actual_native_refusals=14, actual_public_observations=804,"),"existing per-side and two-side counts unchanged");
need(newReader.includes('all(row["complete_gradient_acquire_balances"] == [] for row in sessions)')&&newReader.includes("len(captures) == len(expected_raw_captures) == 402"),"complete capture and zero-extra-acquire guards retained");
need(newReader.includes('c.canonical(result) == c.canonical(report["complete_readback"][index])'),"complete JSON representation boundary retained");
const functionRows=raw=>{
 const rows=[],lines=raw.split("\n");
 let offset=0;
 for(const line of lines){if(/^(?:class|def) [A-Za-z_]/.test(line))rows.push({offset,header:line});offset+=line.length+1;}
 return rows.map((x,i)=>({header:x.header,body:raw.slice(x.offset,rows[i+1]?.offset??raw.length)}));
};
const oldFns=functionRows(oldReader),newFns=functionRows(newReader);
need(same(oldFns.map(x=>x.header),newFns.map(x=>x.header)),"all original top-level class/function signatures remain identical");
const changedFunctions=[];
for(let i=0;i<oldFns.length;i++){
 const f=oldFns[i],n=newFns[i],has=f.body.includes(oldExpression);
 need(has?n.body===f.body.replace(oldExpression,newExpression):n.body===f.body,"whole top-level definition byte conservation: "+f.header);
 if(has)changedFunctions.push(f.header);
}
need(changedFunctions.length===1&&changedFunctions[0].startsWith("def review_observation("),"only review_observation predicate body changes");
const refusalRows=[];
for(let ci=0;ci<fixture.cases.length;ci++){
 const c=fixture.cases[ci];
 for(let ai=0;ai<c.actions.length;ai++){
  const a=c.actions[ai];
  if(Object.hasOwn(a,"native_status"))refusalRows.push({case_index:ci,case_name:c.name,action_index:ai,complete_action:a});
 }
}
const statuses=refusalRows.map(x=>x.complete_action.native_status),expected=[5,2,5,2,2,10,2];
need(fixture.cases.length===56&&same(statuses,expected),"complete unchanged 56-case fixture yields exactly seven ordered statuses");
need(same(refusalRows.map(x=>[x.case_index,x.action_index]),[[13,1],[14,3],[15,1],[23,2],[28,12],[28,34],[55,2]]),"all seven precise fixture coordinates");
for(let i=0;i<refusalRows.length;i++){
 const row=refusalRows[i],a=row.complete_action;
 need(Number.isSafeInteger(a.native_status)&&a.native_status===expected[i]&&a.torch_exception==="RuntimeError","exact native status and public RuntimeError preserved: "+i);
 need(i===5?!Object.hasOwn(a,"complete_Owner_rollback"):a.complete_Owner_rollback===true,"original per-action Owner rollback field retained: "+i);
}
need(refusalRows[6].case_name==="sub_shape_refusal_then_released_intermediate_backward"&&refusalRows[6].complete_action.op==="sub_refusal","seventh code comes from existing Sub shape case");
need(same(statuses.slice(0,6),[5,2,5,2,2,10]),"all original six ordered refusals retained");
const actionCount=fixture.cases.reduce((s,c)=>s+c.actions.length,0);
need(actionCount===734&&fixture.host_rejections.length===26,"fixture action/host-rejection population unchanged");
need(fixture.actual_native_executed===false&&fixture.actual_Torch_executed===false&&fixture.full_frontend_qualified===false,"fixture still declares no actual native/Torch/full qualification");
const bc=JSON.parse(B[paths.contract]),ac=JSON.parse(A[paths.contract]);
need(pretty(bc)===B[paths.contract]&&pretty(ac)===A[paths.contract],"both full contracts have exact lossless JSON roundtrip");
const idOnly=p=>({bytes:p.bytes,sha256:p.sha256});
for(const p of [paths.readback,paths.lineage])need(same(bc.production_files[p],idOnly(input.before[p]))&&same(ac.production_files[p],idOnly(input.after[p])),"old/new production_files binding: "+p);
need(same(bc.source_derivations,idOnly(input.before[paths.lineage]))&&same(ac.source_derivations,idOnly(input.after[paths.lineage])),"old/new separate source_derivations binding");
const contractReversed=clone(ac);
contractReversed.production_files[paths.readback]=clone(bc.production_files[paths.readback]);
contractReversed.production_files[paths.lineage]=clone(bc.production_files[paths.lineage]);
contractReversed.source_derivations=clone(bc.source_derivations);
need(pretty(contractReversed)===B[paths.contract],"whole contract inverse: exactly three identity fields and every other byte retained");
need(Object.keys(ac.production_files).length===49&&exactKeys(ac.production_files,bc.production_files),"all 49 current production entries retained");
for(const p of Object.keys(ac.production_files))need([paths.readback,paths.lineage].includes(p)||same(ac.production_files[p],bc.production_files[p]),"unchanged complete production pin outside two targets: "+p);
for(const p of [input.fixture_paths.native,input.fixture_paths.reference])need(same(ac.production_files[p],identity(fixtureRaw))&&same(bc.production_files[p],identity(fixtureRaw)),"unchanged whole fixture at original production path: "+p);
const oldLineage=JSON.parse(joined.before),newLineage=JSON.parse(joined.after),key=input.lineage_row_key;
need(pretty(oldLineage)===joined.before&&pretty(newLineage)===joined.after,"complete lineage JSON token preservation in both directions");
need(oldLineage.schema==="heptatorch.public.autograd.main3908-complete-lineage.v1"&&newLineage.schema===oldLineage.schema,"same original current3908 lineage schema");
const oldRows=oldLineage.current3908_integration.complete_file_rebindings,newRows=newLineage.current3908_integration.complete_file_rebindings;
need(Object.keys(oldRows).length===21&&same(Object.keys(oldRows),Object.keys(newRows)),"all 21 original row identities/order retained");
const targetBefore=oldRows[key],targetAfter=newRows[key];
need(targetBefore.path===paths.readback&&targetAfter.path===paths.readback&&targetBefore.complete_current===oldReader&&targetAfter.complete_current===newReader,"precise readback row bound to full production source");
need(targetBefore.complete_edits.length===30&&targetAfter.complete_edits.length===31&&same(targetAfter.complete_edits.slice(0,30),targetBefore.complete_edits),"append one edit after all thirty original edits");
const appended=targetAfter.complete_edits[30];
need(appended.offset===exactEdit.offset&&appended.before===exactEdit.before&&appended.after===exactEdit.after,"appended lineage edit equals independent semantic edit");
const targetReversed=clone(targetAfter);
targetReversed.complete_current=targetBefore.complete_current;
targetReversed.current_identity=clone(targetBefore.current_identity);
targetReversed.complete_edits.pop();
need(same(targetReversed,targetBefore),"target row inverse changes only complete current text/identity and appended edit");
newLineage.current3908_integration.complete_file_rebindings[key]=clone(targetBefore);
need(pretty(newLineage)===joined.before,"entire 8MB lineage inverse; no other row/top-level field changed");
newLineage.current3908_integration.complete_file_rebindings[key]=targetAfter;
const parentRaw=oldLineage.complete_parent_source_derivations,parent=JSON.parse(parentRaw);
need(parentRaw===newLineage.complete_parent_source_derivations&&same(identity(parentRaw),oldLineage.parent_source_derivations_identity)&&same(identity(parentRaw),newLineage.parent_source_derivations_identity),"complete historical lineage bytes and whole identity retained");
need(same(Object.keys(parent.complete_file_derivations),Object.keys(oldRows)),"all 21 historical/current lineage keys match in original order");
function transform(parent,current,edits,label){
 let f=parent;
 for(let i=0;i<edits.length;i++){
  const e=edits[i];
  need(Number.isSafeInteger(e.offset)&&e.offset>=0&&typeof e.before==="string"&&typeof e.after==="string"&&f.slice(e.offset,e.offset+e.before.length)===e.before,label+" forward coordinate "+i);
  f=f.slice(0,e.offset)+e.after+f.slice(e.offset+e.before.length);
 }
 need(f===current,label+" complete forward source equality");
 let r=current;
 for(let i=edits.length-1;i>=0;i--){
  const e=edits[i];need(r.slice(e.offset,e.offset+e.after.length)===e.after,label+" inverse coordinate "+i);
  r=r.slice(0,e.offset)+e.before+r.slice(e.offset+e.after.length);
 }
 need(r===parent,label+" complete inverse source equality");
 return {edits:edits.length,whole_forward_equal:true,whole_inverse_equal:true};
}
const lineageRows=[];
for(const k of Object.keys(oldRows)){
 const h=parent.complete_file_derivations[k],b=oldRows[k],a=newRows[k];
 need(b.complete_parent===h.complete_current&&same(b.parent_identity,h.current_identity),"historical-current full source bridge: "+k);
 need(same(identity(h.complete_parent),h.parent_identity)&&same(identity(h.complete_current),h.current_identity),"both historical full source identities: "+k);
 need(same(identity(b.complete_parent),b.parent_identity)&&same(identity(b.complete_current),b.current_identity)&&b.whole_inverse_equal===true,"both parent integration full source identities: "+k);
 need(same(identity(a.complete_parent),a.parent_identity)&&same(identity(a.complete_current),a.current_identity)&&a.whole_inverse_equal===true,"both candidate integration full source identities: "+k);
 need(k===key||same(a,b),"all unaffected entire lineage rows retained: "+k);
 const oldTransform=transform(b.complete_parent,b.complete_current,b.complete_edits,"original integration/"+k);
 let newTransform=oldTransform;
 if(k===key)newTransform=transform(a.complete_parent,a.complete_current,a.complete_edits,"repaired integration/"+k);
 const hTransform=transform(h.complete_parent,h.complete_current,h.complete_edits,"historical original/"+k);
 need(same(ac.production_files[a.path],a.current_identity)&&same(bc.production_files[b.path],b.current_identity),"current path/whole identity agrees with both production contracts: "+k);
 lineageRows.push({key:k,path:a.path,parent_identity:a.parent_identity,before_identity:b.current_identity,after_identity:a.current_identity,unchanged:k!==key,historical:hTransform,before:oldTransform,after:newTransform});
}
const workflowEdits=[];let workflow=B[paths.workflow];
for(const p of [paths.readback,paths.lineage,paths.contract]){
 const before=JSON.stringify(p)+":"+JSON.stringify(idOnly(input.before[p])),after=JSON.stringify(p)+":"+JSON.stringify(idOnly(input.after[p]));
 need(workflow.split(before).length===2,"single original complete workflow path+identity: "+p);
 const offset=workflow.indexOf(before);workflowEdits.push({offset,before,after});
 workflow=workflow.slice(0,offset)+after+workflow.slice(offset+before.length);
}
need(workflow===A[paths.workflow],"whole workflow independently derived by exactly three complete pin substitutions");
transform(B[paths.workflow],A[paths.workflow],workflowEdits,"whole workflow");
const pinMaps=raw=>raw.split("\n").filter(l=>/^\s*pins = \{/.test(l)&&l.trim().endsWith("}")).map(l=>JSON.parse(l.trim().slice("pins = ".length)));
const oldMaps=pinMaps(B[paths.workflow]),newMaps=pinMaps(A[paths.workflow]);
need(oldMaps.length===3&&newMaps.length===3,"three complete one-line current workflow pin dictionaries");
const affectedMaps=[];
for(let i=0;i<oldMaps.length;i++){
 need(exactKeys(oldMaps[i],newMaps[i]),"whole workflow map key set retained: "+i);
 const deltas=Object.keys(oldMaps[i]).filter(k=>!same(oldMaps[i][k],newMaps[i][k]));
 need(deltas.length===0||same(deltas,[paths.readback,paths.lineage,paths.contract]),"exact changed pins and order inside workflow map: "+i);
 if(deltas.length)affectedMaps.push(i);
}
need(affectedMaps.length===1,"only one current workflow pin map changes");
const changedMap=newMaps[affectedMaps[0]];
for(const p of Object.keys(ac.production_files))need(same(changedMap[p],ac.production_files[p]),"all 49 current production files agree with workflow map: "+p);
need(same(changedMap[paths.contract],identity(A[paths.contract])),"workflow binds entire final contract");
const oldStepLines=B[paths.workflow].split("\n").filter(l=>/^\s*- (?:name:|uses:)/.test(l)),newStepLines=A[paths.workflow].split("\n").filter(l=>/^\s*- (?:name:|uses:)/.test(l));
need(same(oldStepLines,newStepLines),"all original workflow step declarations unchanged");
const guardRows=[];
for(const p of input.sources.filter(p=>p.role.startsWith("guard:"))){
 const path=p.role.slice(6),raw=texts[p.role];
 need(ready.complete_unchanged_guard_sources.some(x=>x.path===path&&same({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256},{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256})),"author unchanged guard points to exact independent body: "+path);
 if(ac.production_files[path])need(same(ac.production_files[path],identity(raw))&&same(bc.production_files[path],identity(raw)),"unchanged guard body bound in both production contracts: "+path);
 for(const oldPin of [input.before[paths.readback],input.before[paths.lineage],input.before[paths.contract]])need(!raw.includes(oldPin.sha256),"no stale target current hash in unchanged guard: "+path+"/"+oldPin.sha256);
 guardRows.push({path,...pin(raw),unchanged:true});
}
const guard=texts["guard:tests/public_tensor_autograd_main3908_frontend_v1/source_lineage.py"];
const gate=texts["guard:tests/public_tensor_autograd_main3908_frontend_v1/check.py"];
for(const s of [
'complete_raw = c.whole(namespace / "source-derivations.json", contract["source_derivations"])[0]',
'transform(c, row["complete_parent"], row["complete_current"], row["complete_edits"], path)',
'c.whole(root / row["path"], row["current_identity"])[0]',
'row["complete_current"].encode("utf-8")',
'forward[at:at + len(before)] == before',
'inverse[at:at + len(after)] == after'
])need(guard.includes(s),"unchanged source-lineage reader actual full-source interface: "+s);
for(const s of [
'for name, expected in contract["production_files"].items():',
'raw, fact = c.whole(ROOT / name, expected)',
'and len(autograd["cases"]) == 56',
'== [5, 2, 5, 2, 2, 10, 2]',
'integration["complete_file_rebindings"][path]["complete_parent"] == current',
'integration["complete_file_rebindings"][path]["complete_current"].encode("utf-8")'
])need(gate.includes(s),"unchanged source check full contract/fixture/lineage interface: "+s);
const referenceContract=JSON.parse(texts["guard:tests/public_tensor_autograd_main3908_reference_v1/source-contract.json"]);
need(referenceContract.finite_population.cases===56&&referenceContract.finite_population.actions===734&&referenceContract.finite_population.captures===402&&referenceContract.finite_population.semantic_refusals===7&&referenceContract.finite_population.native_host_only_boundaries===26,"original reference contract already requires exact Sub population");
const counter=JSON.parse(get("counterexample")),single=JSON.parse(get("single-edit")),author=JSON.parse(get("author-result")),correction=JSON.parse(get("candidate-correction"));
need(counter.complete_readback_source===oldReader&&counter.complete_fixture_raw===fixtureRaw,"original SOURCE counterexample preserves complete exact reader and fixture");
need(counter.guard_whole_list_equal===false&&counter.unchanged_original_six_prefix_equal===true&&same(counter.fixture_native_statuses,statuses),"original SOURCE defect retained as whole-list mismatch, never native observation");
need(single.complete_before===oldReader&&single.complete_after===newReader&&same(single.complete_edit,exactEdit),"author single edit complete before/after independently matched");
need(single.source_only===true&&single.Python_executed===false&&single.native_executed===false,"author initial exact edit retains non-actual scope");
need(same(author.complete_readback_edit,{label:appended.label,...exactEdit})&&same(author.complete_workflow_edits,workflowEdits),"author final edit ledger equals independent complete derivation");
need(same(author.complete_before_lineage_row,targetBefore)&&same(author.complete_after_lineage_row,targetAfter),"author entire original and candidate lineage rows are exact");
need(author.scope.source_only===true&&author.scope.Python_executed===false&&author.scope.native_executed===false,"author full result remains source-only");
need(correction.complete_after_generator===get("generator"),"candidate correction final generator exact");
need(correction.complete_generator_edits.length===4,"four saved generator-only identity-cascade corrections");
transform(correction.complete_before_generator,correction.complete_after_generator,correction.complete_generator_edits,"preserved author generator correction");
need(same(identity(correction.complete_before_generator),correction.complete_before_generator_identity)&&same(identity(correction.complete_after_generator),correction.complete_after_generator_identity),"both complete generator correction identities");
need(correction.complete_new_candidate_contract===A[paths.contract]&&correction.complete_new_candidate_workflow===A[paths.workflow],"corrected author candidate is exact final contract/workflow");
const badContract=JSON.parse(correction.complete_old_candidate_contract);
need(same(badContract.production_files[paths.lineage],idOnly(input.before[paths.lineage]))&&!same(badContract.production_files[paths.lineage],idOnly(input.after[paths.lineage])),"earlier stale-lineage draft preserved and specifically rejected");
badContract.production_files[paths.lineage]=clone(ac.production_files[paths.lineage]);
need(pretty(badContract)===A[paths.contract],"stale draft contract differs only in the missing lineage identity");
need(correction.native_executed===false&&correction.scope==="SOURCE_ONLY_NOT_ACTUAL","earlier candidate correction makes no native claim");
const model=(s0,s1,s2,wanted)=>same(s0,wanted)&&same(wanted,expected)&&s1.length===0&&s2.length===0;
const modelCases=[
 {name:"exact original seven",s0:expected,s1:[],s2:[],wanted:expected,want:true},
 {name:"old six cannot satisfy repaired predicate",s0:expected.slice(0,6),s1:[],s2:[],wanted:expected,want:false},
 {name:"fixture cannot silently lose the seventh refusal",s0:expected.slice(0,6),s1:[],s2:[],wanted:expected.slice(0,6),want:false},
 {name:"extra refusal rejected",s0:[...expected,2],s1:[],s2:[],wanted:expected,want:false},
 {name:"changed original first status rejected",s0:[2,...expected.slice(1)],s1:[],s2:[],wanted:expected,want:false},
 {name:"changed seventh status rejected",s0:[...expected.slice(0,6),5],s1:[],s2:[],wanted:expected,want:false},
 {name:"ordered first two refusals swapped",s0:[2,5,...expected.slice(2)],s1:[],s2:[],wanted:expected,want:false},
 {name:"secondary session cannot add refusal",s0:expected,s1:[2],s2:[],wanted:expected,want:false},
 {name:"third session cannot add refusal",s0:expected,s1:[],s2:[2],wanted:expected,want:false},
 {name:"matching two secondary nonempty arrays still rejected",s0:expected,s1:[2],s2:[2],wanted:expected,want:false}
];
const modelResults=modelCases.map(c=>{const actual=model(c.s0,c.s1,c.s2,c.wanted);need(actual===c.want,"NON_NATIVE exact-list boundary model: "+c.name);return {...c,actual,non_native:true};});
need(!same(statuses,[5,2,5,2,2,10]),"old production guard deterministically rejects full unchanged fixture list");
return {
 schema:"heptatorch.sub-census-independent.complete-source-review.v1",
 status:"PASS_EXACT_SEVEN_REFUSAL_CENSUS_AND_WHOLE_SOURCE_CASCADE_ONLY",
 parent_publication:input.parent_publication,
 complete_source_read_roster:roster,
 complete_production_before:input.before,complete_production_after:input.after,
 complete_bounded_lineage_reconstruction:joinedFacts,
 complete_semantic_edit:exactEdit,
 complete_repaired_three_session_predicate:completePredicate,
 complete_original_fixture_native_refusals:refusalRows,
 original_six_prefix:statuses.slice(0,6),exact_current_seven:statuses,
 complete_changed_definition_headers:changedFunctions,
 complete_lineage_row_bindings:lineageRows,
 complete_contract_changed_identity_paths:[
 ["production_files",paths.readback],["production_files",paths.lineage],["source_derivations"]],
 complete_workflow_edits:workflowEdits,
 original_workflow_step_declarations:oldStepLines,
 unchanged_guard_sources:guardRows,
 fixture:{...pin(fixtureRaw),cases:56,actions:actionCount,captures:402,native_refusals:7,host_refusals:fixture.host_rejections.length,negative_zero_text_substrings_including_strings:(fixtureRaw.match(/-0\.0/g)||[]).length,entire_original_raw_unchanged:true},
 complete_non_native_list_controls:modelResults,
 preserved_history:{published_six_vs_seven_source_counterexample:input.sources.find(x=>x.role==="counterexample"),author_stale_lineage_candidate_and_full_four_edit_inverse:input.sources.find(x=>x.role==="candidate-correction"),actual_native_failure_inferred:false},
 complete_checks:checks,
 checks:checks.length,
 scope:{source_only:true,Python_executed:false,native_executed:false,Torch_executed:false,
 actual_payload_read:false,job_log_read:false,START_created:false,refs_written:false,
 large_lineage_whole_GET:false,original_Abs_math_rerun:false,
 production_semantic_edits:1,production_paths:4,original_numerical_Owner_lifetime_resource_predicates_changed:false,
 prior_Sub_peer_retained_with_later_census_finding:true,
 new_native_or_full_frontend_qualification:false}
};
}
