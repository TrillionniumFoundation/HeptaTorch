function review3908DptrActivationCascade(input,result,U){
"use strict";
const checks=[],need=(v,m)=>{if(!v)throw Error("dptr activation review: "+m);checks.push(m);};
function ordered(v){if(Array.isArray(v))return v.map(ordered);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,ordered(v[k])]));return v;}
const same=(a,b)=>JSON.stringify(ordered(a))===JSON.stringify(ordered(b)),id=r=>U.identity(r),clone=v=>JSON.parse(JSON.stringify(v));
const ns={n:"tools/current_runtime/main3908_dptr_inline_native_v1",a:"tests/main3908_dptr_inline_public48_v1",w:"tools/current_runtime/main3908_dptr_inline_application_gate_v1",wf:".github/workflows/hia-main3908-dptr-inline-native.yml"};
const B=input.complete_before_files,C={...B,...result.complete_changed_files},rows=JSON.parse(input.complete_production_roster);
const N0=JSON.parse(B[ns.n+"/contract.json"]),N=JSON.parse(C[ns.n+"/contract.json"]),A0=JSON.parse(B[ns.a+"/contract.json"]),A=JSON.parse(C[ns.a+"/contract.json"]),S0=JSON.parse(B[ns.a+"/original16/contract.json"]),S=JSON.parse(C[ns.a+"/original16/contract.json"]),W0=JSON.parse(B[ns.w+"/contract.json"]),W=JSON.parse(C[ns.w+"/contract.json"]),Q=JSON.parse(C[ns.n+"/source-qualification.json"]),qt=JSON.parse(input.complete_actual_qualification_template);
need(result.schema==="heptatorch.main3908.dptr-inline.complete-activation-cascade.v1"&&result.status==="SOURCE_READY_FOR_ROOT_PUBLICATION_ACTUAL_NATIVE_NOT_EXECUTED","exact source-only activation output");
need(rows.length===80&&Object.keys(B).length===80&&Object.keys(C).length===80,"all80 fixed before and current sources");
const allowed=[ns.n+"/source-qualification.json",ns.n+"/README.md",ns.n+"/contract.json",ns.a+"/original16/contract.json",ns.a+"/README.md",ns.a+"/inline-source-derivation.json",ns.a+"/contract.json",ns.w+"/archive_windows.py",ns.w+"/archive-derivation.json",ns.w+"/contract.json",ns.wf];
need(same(Object.keys(result.complete_changed_files).sort(),[...allowed].sort())&&result.complete_derivations.length===11,"exact11 dependent activation files");
for(const row of rows){
 need(same(id(B[row.path]),{bytes:row.bytes,sha256:row.sha256}),"entire original beforeimage "+row.path);
 const after=result.complete_current80.find(r=>r.path===row.path);
 need(after&&after.original_blob===row.blob&&same(id(C[row.path]),{bytes:after.bytes,sha256:after.sha256})&&after.changed===allowed.includes(row.path),"whole current source roster "+row.path);
 if(!allowed.includes(row.path))need(C[row.path]===B[row.path],"unmodified complete production source "+row.path);
}
need(same(result.complete_original80,rows)&&result.complete_current80.length===80&&new Set(result.complete_current80.map(r=>r.path)).size===80,"original and current whole source populations");
function onlyKeys(old,now,allowedKeys,label){
 need(same(Object.keys(old).sort(),Object.keys(now).sort()),"same complete field population "+label);
 for(const k of Object.keys(old))if(!allowedKeys.includes(k))need(same(old[k],now[k]),"unchanged whole field "+label+"/"+k);
 const changed=Object.keys(old).filter(k=>!same(old[k],now[k]));need(changed.every(k=>allowedKeys.includes(k)),"only exact approved fields "+label);return changed;
}
const nfields=onlyKeys(N0,N,["local_inputs","native_execution_enabled","qualification","repository_inputs","source_preflight_actual_receipt","source_preparation_publication_commit","source_publication_commit"],"native contract");
const afields=onlyKeys(A0,A,["execution_enabled","source_preflight_actual_receipt","native_producer","source_contract","local_inputs","original_adam16_replay","application_execution_boundary","source_derivation"],"application contract");
const sfields=onlyKeys(S0,S,["source_publication","source_preflight_publication","native_contract","execution_enabled","actual_source_preflight","native_producer_files"],"original16 contract");
const wfields=onlyKeys(W0,W,["native_contract","application_contract","complete_repository_inputs","local_inputs"],"archive contract");
need(qt.publication===null&&Q.publication===input.actual_receipt_publication&&same({...Q,publication:null},qt),"qualification changes only actual receipt publication");
const publicationBefore='  "publication": null,',publicationAfter='  "publication": "'+Q.publication+'",';
need(input.complete_actual_qualification_template.split(publicationBefore).length===2
 &&C[ns.n+"/source-qualification.json"]===input.complete_actual_qualification_template.replace(publicationBefore,publicationAfter),"entire actual qualification text differs by exactly publication line");
need(same(Q,N.source_preflight_actual_receipt)&&same(Q,A.source_preflight_actual_receipt)&&same(Q,S.actual_source_preflight),"same complete actual source receipt in four consumers");
need(Q.run_id===50555347731&&Q.job_id===155993416928&&Q.head_sha===Q.source_publication&&Q.source_publication==="4dc5adb46558401ec5e4897fb404423ec44a1e4e"&&Q.attempt===1,"exact original source run job head");
need(Q.status==="PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_DPTR_INLINE_SOURCE_REPORTS_ONLY"
 &&Q.actual_CPython_source_report_qualification===true&&Q.complete_reports_independently_received===true
 &&Q.current_native_image===null&&Q.old_image_qualification_transferred===false,"source-only actual qualification remains separate from native");
for(const k of ["actual_ELF_relocation_rows_received","actual_archive_ZIP_received","actual_performance_compared","actual_stack_checked"])
 need(!Object.hasOwn(Q,k)||Q[k]===false,"no inherited current actual result "+k);
need(N.native_execution_enabled===true&&A.execution_enabled===true&&S.execution_enabled===true&&result.workflow_enabled===true,"only construction/application enable flags activated");
need(N.source_publication_commit===Q.source_publication&&N.source_preparation_publication_commit===Q.source_publication
 &&A.native_producer.source_publication===Q.source_publication&&S.source_publication===Q.source_publication&&S.source_preflight_publication===Q.publication,"all exact source and receipt publication fields");
need(N.qualification==="ACTUAL_SOURCE_BOUND_NATIVE_ELF_STACK_AND_ORIGINAL48X2_PENDING"&&N.runtime_qualified===false
 &&N.current_runtime_image===null&&N.current_runtime_ELF===null&&N.current_runtime_stack===null
 &&A.runtime_qualified===false&&A.application_executed===false&&A.current_runtime_image===null&&S.actual_runtime_image===null,"no native or behavioral PASS is created");
for(const [prefix,c]of [[ns.n,N],[ns.a,A],[ns.w,W]]){
 const expectedCount=prefix===ns.n?18:prefix===ns.a?54:4;need(Object.keys(c.local_inputs).length===expectedCount,"same complete local source population "+prefix);
 for(const [name,pin]of Object.entries(c.local_inputs))need(same(id(C[prefix+"/"+name]),pin),"every current full local source pin "+prefix+"/"+name);
}
const extra=Object.keys(N.repository_inputs).filter(p=>!Object.hasOwn(N0.repository_inputs,p));
need(same(extra.sort(),Object.keys(input.evidence_repository_inputs).sort())&&same(result.complete_evidence_repository_inputs,input.evidence_repository_inputs),"exact complete actual evidence union added");
for(const [path,pin]of Object.entries(N0.repository_inputs))need(same(N.repository_inputs[path],pin),"every original native repository pin "+path);
for(const [path,pin]of Object.entries(input.evidence_repository_inputs))need(same(N.repository_inputs[path],pin),"every complete actual source evidence pin "+path);
const requiredEvidence={};for(const row of Q.complete_evidence)requiredEvidence[row.path]={bytes:row.bytes,sha256:row.sha256};
let rawTotal=0,partTotal=0;for(const row of Q.complete_original_reports){
 let offset=0;for(const [i,p]of row.complete_parts.entries()){
  need(p.index===i&&p.start===offset&&p.end-p.start===p.identity.bytes&&p.identity.bytes<=900000
   &&same(p.identity,{bytes:p.storage.bytes,sha256:p.storage.sha256}),"all contiguous original part boundaries "+row.path+"/"+i);
  offset=p.end;partTotal++;requiredEvidence[p.storage.path]={bytes:p.storage.bytes,sha256:p.storage.sha256};
 }need(offset===row.identity.bytes,"whole original report extent "+row.path);rawTotal+=offset;
}
need(Q.complete_evidence.length===7&&Q.complete_original_reports.length===17&&partTotal===31
 &&Q.original_counts.storage_parts===31&&Q.original_counts.raw_bytes===rawTotal
 &&same(requiredEvidence,input.evidence_repository_inputs),"seven original records and all17 original report bytes are required at runtime");
const currentNativeInputs=Object.fromEntries(Object.entries(N.local_inputs).map(([name,pin])=>[ns.n+"/"+name,pin]));currentNativeInputs[ns.n+"/contract.json"]=id(C[ns.n+"/contract.json"]);
need(same(S.native_producer_files,currentNativeInputs)&&same(S.native_contract,id(C[ns.n+"/contract.json"])),"entire19-source original16 native binding");
need(same(A.native_producer.contract,id(C[ns.n+"/contract.json"]))&&same(A.source_contract,id(C[ns.n+"/contract.json"])),"both full native contract application identities");
onlyKeys(A0.native_producer,A.native_producer,["contract","source_publication"],"native producer provenance");
onlyKeys(A0.application_execution_boundary,A.application_execution_boundary,["current_workflow_application_step_installed"],"same-workspace phase boundary");
need(A.application_execution_boundary.current_workflow_application_step_installed===true,"existing18-step application is now enabled");
onlyKeys(A0.original_adam16_replay,A.original_adam16_replay,["contract"],"original16 replay");
need(same(A.original_adam16_replay.contract,id(C[ns.a+"/original16/contract.json"])),"full original16 contract binding");
need(same(S.files,S0.files)&&Object.keys(S.files).length===23,"all23 original16 production source pins retained");
for(const [name,pin]of Object.entries(S.files))need(same(id(C[ns.a+"/original16/"+name]),pin),"original16 complete body "+name);

const lpath=ns.a+"/inline-source-derivation.json",L0=JSON.parse(B[lpath]),L=JSON.parse(C[lpath]);
onlyKeys(L0,L,["complete_derived_sources","complete_candidate_contract_fields"],"original application derivation envelope");
need(L.complete_derived_sources.length===L0.complete_derived_sources.length&&L.complete_derived_sources.length===16,"all16 complete original derivations");
function applyApplication(row){
 let text=row.complete_before;
 for(const edit of row.edits){
  need(same(id(text),edit.whole_before),"whole application edit input "+row.name);
  const starts=[];let at=0;while((at=text.indexOf(edit.before,at))>=0){starts.push(at);at+=edit.before.length;}
  need(same(starts,edit.positions)&&starts.length===edit.occurrences,"exact complete application edit positions "+row.name);
  text=text.split(edit.before).join(edit.after);need(same(id(text),edit.whole_after),"whole application edit output "+row.name);
 }
 need(text===row.complete_after&&same(id(text),row.after_identity)&&same(id(row.complete_before),row.before_identity),"full application endpoint "+row.name);
 let reverse=text;for(const edit of [...row.edits].reverse()){
  const delta=edit.after.length-edit.before.length;for(let i=edit.positions.length-1;i>=0;i--){
   const at=edit.positions[i]+i*delta;need(reverse.slice(at,at+edit.after.length)===edit.after,"application reverse coordinate "+row.name);
   reverse=reverse.slice(0,at)+edit.before+reverse.slice(at+edit.after.length);
  }
 }need(reverse===row.complete_before,"entire original parent application restored "+row.name);
}
for(let i=0;i<L.complete_derived_sources.length;i++){
 const a=L0.complete_derived_sources[i],b=L.complete_derived_sources[i];
 need(a.name===b.name&&b.complete_before===a.complete_before,"same original full source and row order "+a.name);
 if(["README.md","original16/contract.json"].includes(a.name)){
  need(b.edits.length===a.edits.length+1&&same(b.edits.slice(0,-1),a.edits),"only append exact activation edit "+a.name);
  const e=b.edits.at(-1);need(e.before===a.complete_after&&e.after===C[ns.a+"/"+a.name]&&same(e.positions,[0])&&e.occurrences===1,"whole before/after activation ledger "+a.name);
 }else need(same(a,b),"entire unchanged parent derivation "+a.name);
 need(b.complete_after===C[ns.a+"/"+b.name],"every derived source matches current complete body "+b.name);applyApplication(b);
}
for(const name of L.complete_unchanged_sources)need(C[ns.a+"/"+name]===B[ns.a+"/"+name],"every original unchanged application body "+name);
need(same(L.complete_candidate_contract_fields,Object.fromEntries(Object.entries(A).filter(([k])=>!["local_inputs","source_derivation"].includes(k)))),"every candidate application field bound by complete ledger");
need(same(A.source_derivation,id(C[lpath]))&&same(L.complete_candidate_source_wrapper,id(C[ns.a+"/check_source.py"])),"full application ledger and unchanged actual checker identities");
const dpath=ns.w+"/archive-derivation.json",D0=JSON.parse(B[dpath]),D=JSON.parse(C[dpath]);
onlyKeys(D0,D,["current","complete_after","edits"],"archive derivation");
need(D.complete_before===B[ns.n+"/archive.py"]&&D.complete_after===C[ns.w+"/archive_windows.py"]
 &&D.edits.length===D0.edits.length+1&&same(D.edits.slice(0,-1),D0.edits),"only one final complete native contract literal edit");
let archive=D.complete_before;for(const e of D.edits){
 need(!/[^\x00-\x7f]/.test(archive)&&archive.split(e.before).length===2&&archive.indexOf(e.before)===e.at&&same(id(archive),e.before_source),"original archive apply_edits exact byte context");
 archive=archive.replace(e.before,e.after);need(same(id(archive),e.after_source),"original archive apply_edits whole output");
}
need(archive===D.complete_after&&same(id(archive),D.current),"full original archive derivation endpoint");
let ag=archive,ac=archive;for(const e of [...D.edits].reverse()){
 need(ag.split(e.after).length===2&&ac.slice(e.at,e.at+e.after.length)===e.after,"both original archive inverse contexts");
 ag=ag.replace(e.after,e.before);ac=ac.slice(0,e.at)+e.before+ac.slice(e.at+e.after.length);
}
need(ag===D.complete_before&&ac===D.complete_before,"original archive exact global and coordinate inverses");
const nativeLiteral='dict(bytes='+id(C[ns.n+"/contract.json"]).bytes+',\n             sha256="'+id(C[ns.n+"/contract.json"]).sha256+'")';
need(C[ns.w+"/archive_windows.py"].split(nativeLiteral).length===2,"actual archive driver whole native contract literal");
need(C[ns.w+"/source_check.py"]===B[ns.w+"/source_check.py"]&&C[ns.n+"/archive.py"]===B[ns.n+"/archive.py"],"both original source checker32 controls and original native exporter remain whole");
need(same(W.native_contract,id(C[ns.n+"/contract.json"]))&&same(W.application_contract.identity,id(C[ns.a+"/contract.json"])),"both archive current full contracts");
need(same(Object.keys(W.complete_repository_inputs).sort(),Object.keys(W0.complete_repository_inputs).sort()),"same complete archive source population");
for(const [path,pin]of Object.entries(W.complete_repository_inputs))need(same(pin,Object.hasOwn(C,path)?id(C[path]):W0.complete_repository_inputs[path]),"every archive source pin "+path);

const marker="    steps:\n";
function workflow(raw){
 const at=raw.indexOf(marker);need(at>=0&&raw.indexOf(marker,at+marker.length)<0,"one workflow step sequence");
 const head=raw.slice(0,at+marker.length),steps=raw.slice(at+marker.length).split("      -\n").slice(1).map(x=>"      -\n"+x);
 need(steps.length===18,"same18 workflow steps");return {head,steps};
}
function maps(raw){
 const found=[...raw.matchAll(/^          pins = (\{[\s\S]*?^          \})/gm)];
 return found.map(m=>({literal:m[1],value:JSON.parse(m[1].split("\n").map((line,i)=>i?line.slice(10):line).join("\n"))}));
}
const oldWF=workflow(B[ns.wf]),newWF=workflow(C[ns.wf]);
need(newWF.head.replace('    if: "true"','    if: "false"')===oldWF.head&&newWF.head.split('    if: "true"').length===2,"only job enable flag changes in complete workflow header");
const oldMaps=maps(B[ns.wf]),newMaps=maps(C[ns.wf]);need(oldMaps.length===newMaps.length&&newMaps.length===3,"all native historical and archive maps retained");
const np={...N.repository_inputs};for(const row of rows.filter(r=>r.path.startsWith(ns.n+"/")))np[row.path]=id(C[row.path]);
const wp=Object.fromEntries(rows.filter(r=>r.path.startsWith(ns.w+"/")).map(r=>[r.path,id(C[r.path])]));
need(same(newMaps[0].value,np)&&same(result.complete_native_workflow_pins,np),"entire current native map including all actual evidence");
need(newMaps[1].literal===oldMaps[1].literal&&Object.keys(newMaps[1].value).length===135,"all135 whole historical reference pins unchanged");
need(same(newMaps[2].value,wp)&&same(result.complete_archive_workflow_pins,wp),"entire five-source archive workflow map");
need(newWF.steps[4].replace(newMaps[0].literal,oldMaps[0].literal).replace("assert len(pins)=="+Object.keys(np).length,"assert len(pins)==359")===oldWF.steps[4],"native step changes only whole pin map and exact count");
need(newWF.steps[5].replace(newMaps[2].literal,oldMaps[2].literal).replace("--contract-sha256 "+id(C[ns.w+"/contract.json"]).sha256,"--contract-sha256 "+id(B[ns.w+"/contract.json"]).sha256)===oldWF.steps[5],"historical/archive source step changes only archive map and exact CLI contract");
need(newWF.steps[12].replace("--contract-sha256 "+id(C[ns.a+"/contract.json"]).sha256,"--contract-sha256 "+id(B[ns.a+"/contract.json"]).sha256)===oldWF.steps[12],"original48 application step changes only current contract pin");
need(newWF.steps[14].replace("--contract-sha256 "+id(C[ns.n+"/contract.json"]).sha256,"--contract-sha256 "+id(B[ns.n+"/contract.json"]).sha256).replace("--transport-contract-sha256 "+id(C[ns.w+"/contract.json"]).sha256,"--transport-contract-sha256 "+id(B[ns.w+"/contract.json"]).sha256)===oldWF.steps[14],"both archive CLI contract identities updated together");
const newCheckout=newWF.steps[0],oldCheckout=oldWF.steps[0];need(newCheckout.startsWith(oldCheckout),"original fixed checkout body retained");
const tail=newCheckout.slice(oldCheckout.length);need(tail===""||/^            reports\/[A-Za-z0-9_./-]+\n$/.test(tail),"only exact additional evidence directory can extend checkout");
const checkoutRows=newCheckout.split("\n").filter(l=>/^            [^ ]/.test(l)).map(l=>l.trim());
for(const path of Object.keys(input.evidence_repository_inputs))need(checkoutRows.some(root=>path===root||path.startsWith(root+"/")),"every exact evidence path is checked out "+path);
for(let i=0;i<18;i++)if(![0,4,5,12,14].includes(i))need(newWF.steps[i]===oldWF.steps[i],"whole original workflow step "+(i+1));
const cli=[...C[ns.wf].matchAll(/--(transport-)?contract-sha256 ([0-9a-f]{64})/g)].map(m=>({transport:!!m[1],sha256:m[2]}));
need(same(cli,[{transport:false,sha256:id(C[ns.w+"/contract.json"]).sha256},{transport:false,sha256:id(C[ns.a+"/contract.json"]).sha256},{transport:false,sha256:id(C[ns.n+"/contract.json"]).sha256},{transport:true,sha256:id(C[ns.w+"/contract.json"]).sha256}]),"all four exact workflow contract CLI pins independently enumerated");
for(const d of result.complete_derivations){
 need(d.complete_before===B[d.path]&&d.complete_after===C[d.path]&&same(d.before,id(d.complete_before))&&same(d.after,id(d.complete_after)),"complete published inverse before/after "+d.path);
 if(d.kind==="exact_text"){
  let f=d.complete_before;for(const e of d.edits){need(f.slice(e.at,e.at+e.before.length)===e.before&&f.split(e.before).length===2,"complete finite text forward context");f=f.replace(e.before,e.after);}need(f===d.complete_after,"complete finite text forward");
  let g=f,c=f;for(const e of [...d.edits].reverse()){need(g.split(e.after).length===2&&c.slice(e.at,e.at+e.after.length)===e.after,"complete finite text reverse context");g=g.replace(e.after,e.before);c=c.slice(0,e.at)+e.before+c.slice(e.at+e.after.length);}need(g===d.complete_before&&c===d.complete_before,"complete finite text double inverse");
 }else if(d.kind==="exact_complete_JSON_fields"){
  const before=JSON.parse(d.complete_before),after=JSON.parse(d.complete_after),r=clone(after);
  for(const e of [...d.changes].reverse()){need(same(e.complete_after,after[e.key]??null)&&e.after_present===Object.hasOwn(after,e.key),"complete field current value");if(e.before_present)r[e.key]=e.complete_before;else delete r[e.key];}
  need(same(r,before),"complete field reverse preserves all values");
  need(d.complete_whole_text_inverse.before===d.complete_before&&d.complete_whole_text_inverse.after===d.complete_after,"exact original JSON text retained independent of object ordering");
 }else need(d.kind==="complete18_step_workflow"&&d.complete_original_step_count===18&&d.complete_current_step_count===18&&d.complete_whole_inverse===true,"complete workflow delta kind");
}
for(const k of ["native_code_changed","application_math_changed","Owner_changed","limits_changed","native_executed","Torch_executed","archive_executed","performance_measured","refs_modified"])need(result[k]===false,"source-only final boundary "+k);
need(result.native_image===null&&result.native_qualification==="HOLD_ACTUAL_NATIVE_ELF_STACK_AND_BEHAVIOR_REQUIRED"&&result.numeric_qualification==="HOLD","native and numerical qualifications remain pending");
return {schema:"heptatorch.main3908.dptr-inline.activation-independent-cross-file-review.v1",status:"PASS_COMPLETE_SOURCE_ACTIVATION_CASCADE_ONLY",
 complete_generator_output_identity:id(JSON.stringify(result,null,2)+"\n"),complete_before80:rows.map(r=>({path:r.path,blob:r.blob,bytes:r.bytes,sha256:r.sha256})),
 complete_after80:result.complete_current80,actual_source_run:Q.run_id,actual_source_head:Q.source_publication,actual_receipt_publication:Q.publication,
 approved_field_changes:{native:nfields,application:afields,original16:sfields,archive:wfields},complete_cli_contracts:cli,
 complete_native_pin_count:Object.keys(np).length,complete_historical_pin_count:135,complete_archive_pin_count:5,
 checks,check_count:checks.length,original18steps_preserved:true,original48x2_case_math_unchanged:true,original_Owner_resource_limits_unchanged:true,
 actual_Python_executed:false,actual_native_executed:false,actual_Torch_executed:false,actual_archive_executed:false,
 native_qualification:"HOLD",performance:"NOT_MEASURED",refs_modified:false};
}
