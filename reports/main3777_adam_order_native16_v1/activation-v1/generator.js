function activateAdamNative16FromActualSource(I,U){
"use strict";
const checks=[],edits=[],clone=x=>JSON.parse(JSON.stringify(x));
const stable=x=>JSON.stringify(x,(_,v)=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.entries(v).sort(([a],[b])=>a.localeCompare(b))):v);
const eq=(a,b)=>stable(a)===stable(b),id=x=>U.identity(x),pin=x=>({bytes:x.bytes,sha256:x.sha256});
function need(ok,s){if(!ok)throw Error("Adam activation: "+s);checks.push(s);}
const N="tools/current_runtime/main3777_adam_order_native_v1/",A="tests/main3777_adam_order_public16_v1/",W=".github/workflows/hia-main3777-adam-order-native16.yml",P="reports/main3777_adam_order_source_preflight_v1/actual-50467371758-v1/";
const paths=[N+"README.md",A+"README.md",N+"contract.json",A+"contract.json",W],F=clone(I.complete_original_files);
need(I.schema==="heptatorch.adam-native16.actual-source-activation-input.v1","exact input schema");
need(I.corrected_publication==="dd7e5900a402da94b810d60d2682986358c24384"&&I.actual_source_publication==="6c974311d17f4b92e5f89702a44804c4d4fd4c7e","fixed two published prerequisites");
need(Object.keys(F).length===5&&I.complete_original_production_roster.length===42,"five exact mutable originals within42");
for(const f of paths)need(eq(id(F[f]),pin(I.complete_original_production_roster.find(r=>r.path===f))),"whole corrected original "+f);
const known={
 ready:["b30342bd03184b97bd9daa25fc1bcb5d661c1556",24513,"77d480d312071687f9028e63d4b848a39484bc2516bcb3109a99328cfa1e477f","ready.json"],
 transport:["b9b4124e4e9dbcc61d650ba4d462bbe2bbf04e7b",103123,"073092e85b2ac9038e779dc976c2e9c96539297d3e8a369bb3c8996296c7ad89","transport-report.json"],
 semantic:["83a93ddbbb65bbb9ac91a62b696c9a820fe41896",1838553,"799f5f1a196aef5f7b0b895608667e13a1ecff65efda61054b9a8dcc7b5b8d6b","semantic-report.json"],
 replay:["e01e5f22f010acc8a322e8829bf686bff0ccb6cd",49903,"541bb14a1f1ad873335c1a9f73bb43625fb5056a06870b0e976c0d853be932c4","author-replay.json"]
};
const proofs={},proofPins={};for(const[k,[blob_sha,bytes,sha256,file]]of Object.entries(known)){const q={path:P+file,blob_sha,bytes,sha256};need(eq(I.proof_pins[k],q)&&eq(id(I.complete_proofs[k]),pin(q)),"complete fixed actual proof "+k);proofPins[k]=q;proofs[k]=JSON.parse(I.complete_proofs[k]);}
const {ready,transport:T,semantic:S,replay:R}=proofs,tuple={run:50467371758,job:155720445999,head:"2c5eaa3896d196dfab99487bf7d9fb116ec9c217",attempt:1};
for(const[k,v]of Object.entries(proofs))need(eq(v.tuple,tuple),"exact actual tuple "+k);
const NC=JSON.parse(F[N+"contract.json"]),AC=JSON.parse(F[A+"contract.json"]);
need(!NC.native_execution_enabled&&!AC.execution_enabled&&NC.actual_source_preflight===null&&AC.actual_source_preflight===null,"original disabled draft preserved");
need(NC.actual_runtime_native_identity===null&&AC.actual_runtime_image===null,"no baseline runtime inheritance");
need(ready.status==="PASS_COMPLETE_ACTUAL_SOURCE_PREFLIGHT_RECEIPT_AND_INDEPENDENT_REPLAY_ONLY","complete actual ready");
need(T.status==="PASS_COMPLETE_ACTUAL_SOURCE_REPORT_TRANSPORT_ONLY"&&T.checks===876,"complete876 transport proof");
need(S.status==="PASS_COMPLETE_ACTUAL_ADAM_ORDER_CPYTHON_SOURCE_PREFLIGHT_ONLY"&&S.checks===138620&&S.source_semantic_admission===true,"complete138620 semantic proof");
need(R.status==="PASS_COMPLETE_FROZEN_ACTUAL_SOURCE_PREFLIGHT_REPLAY_ONLY"&&R.checks===275&&R.actual_source_semantic_admission===true,"complete275 root-identical replay proof");
need(eq(S.source,NC.candidate)&&eq(S.source,AC.source)&&eq(R.source,S.source)&&eq(S.Owner_source,NC.Owner_source)&&eq(S.Owner_source,AC.Owner_source)&&eq(S.Owner_source,R.Owner_source),"all exact current source and Owner identities");
need(eq([T.actual_files,T.actual_streams,T.actual_chunks,T.actual_total_report_bytes],[20,28,123,10868211])&&eq([R.whole_reports,R.streams,R.chunks,R.whole_report_bytes],[20,28,123,10868211]),"entire actual report census");
need(eq([S.actual_input_count,S.actual_input_bytes,S.unchanged_original_input_count,S.actual_source_units,S.actual_changed_units,S.actual_unchanged_units],[185,82843097,99,63,1,62]),"all actual producer input and source units");
need(S.actual_patch_controls.length===4&&S.actual_patch_controls.every(x=>x.status==="REJECTED"),"all four original patch controls");
const reports=Object.fromEntries(T.files.map(r=>[r.path,r.identity]));
need(T.files.length===20&&Object.keys(reports).length===20&&eq(reports,S.complete_report_identities)&&eq(reports,Object.fromEntries(R.complete_original_reports.map(r=>[r.path,pin(r)]))),"all20 complete original report identities");
for(const[k,key]of [["transport","transport_report"],["semantic","semantic_report"]])need(eq(R[key],id(I.complete_proofs[k]))&&eq(ready["complete_"+key],{blob:known[k][0],...id(I.complete_proofs[k])}),"root/ready whole report binding "+k);
need(eq(T.original_missing,["source/failure.json"])&&eq(S.original_export_missing,T.original_missing)&&eq(R.original_missing,T.original_missing),"only original absent failure report");
const sourceWorkflow=".github/workflows/hia-main3777-adam-order-source-preflight.yml";
need(eq(id(I.complete_actual_source_workflow),S.complete_static_source_identities[sourceWorkflow])&&id(I.complete_actual_source_workflow).sha256==="f655fa384f2df9732ebfc7502cd1f558db0d62aa706f8e2e9a2cc021b5439348","complete actual source workflow input");
for(const[p,q]of Object.entries(S.complete_static_source_identities))need(eq(p===sourceWorkflow?id(I.complete_actual_source_workflow):NC.repository_inputs[p],q),"all21 actual producer sources retained "+p);
need(S.compiler_or_linker_children===0&&S.actual_new_native_image===null&&!S.runtime_qualification&&!S.numerical_qualification&&!S.Torch_executed&&!S.HIA_VM_executed&&R.new_native_children===0&&R.new_Torch_processes===0&&!R.runtime_qualification&&!R.numerical_qualification,"source-only receipt never creates runtime qualification");
for(const role of ["native","application"]){const raw=I.complete_source_peer_receipts[role];need(typeof raw==="string"&&eq(id(raw),pin(I.source_peer_pins[role])),"complete final independent source peer "+role);const q=JSON.parse(raw);need(q.status===I.source_peer_acceptance[role].status&&I.source_peer_acceptance[role].actual_execution===false,"explicit source-only final peer status "+role);}
need(JSON.parse(I.complete_source_peer_receipts.native).replay_summary.checks===5027,"final corrected native17 peer5027");
function edit(path,before,after,label){const raw=F[path],at=raw.indexOf(before);need(before&&before!==after&&at>=0&&raw.lastIndexOf(before)===at,"unique edit "+label);const next=raw.slice(0,at)+after+raw.slice(at+before.length);need(next.indexOf(after)===at&&next.lastIndexOf(after)===at&&next.replace(after,before)===raw,"global inverse "+label);need(next.slice(0,at)+before+next.slice(at+after.length)===raw,"coordinate inverse "+label);edits.push({path,label,at,before,after,before_source:id(raw),after_source:id(next)});F[path]=next;}

edit(N+"README.md","SOURCE_DRAFT / HOLD.","ACTUAL_SOURCE_ADMITTED / NEW_NATIVE_AND_ADAM16_PENDING.","native stage");
edit(N+"README.md","The draft contract disables native execution and records the successor sourcepreflight result and runtime image as null until separately admitted actual evidence exists.","The activated contract binds the complete actual sourcepreflight receipts published at6c974311d17f4b92e5f89702a44804c4d4fd4c7e:876 transport,138620 semantic and275 independent replay checks. The disabled corrected draft remains atdd7e5900a402da94b810d60d2682986358c24384. Activation permits a new independent double-cold build; its actual runtime image remains null until those new executions are received.","native actual prerequisite");
edit(A+"README.md","This independent application is SOURCE_DRAFT / HOLD.","This independent application has ACTUAL_SOURCE_ADMISSION and remains NEW_NATIVE_AND_ADAM16_PENDING.","application stage");
edit(A+"README.md","The draft app contract disables execution. Root may activate it only with the separately reviewed successor native contract and sourcepreflight evidence. The workflow draft, production code and all derivations are frozen without branch/ref writes or execution.","The activated app contract binds the independently reviewed successor native contract and complete actual sourcepreflight evidence. It permits the original16-case application only after both new current images pass their original cold gates. This source activation does not itself run Python, native code or Torch, write a branch/ref, or establish any Adam numerical result.","application actual prerequisite");
const admission={schema:"heptatorch.adam-native16.required-actual-source-preflight.v1",publication:I.actual_source_publication,tuple,workflow_id:460194721,complete_proof_files:proofPins,source:S.source,Owner_source:S.Owner_source,complete_original_report_identities:reports,complete_transport_checks:876,complete_semantic_checks:138620,complete_independent_replay_checks:275,actual_source_reports:20,actual_streams:28,actual_chunks:123,actual_report_bytes:10868211,actual_source_input_count:185,unchanged_original_input_count:99,source_units:63,changed_units:1,unchanged_units:62,original_missing:["source/failure.json"],actual_source_semantic_admission:true,actual_native_image:null,runtime_qualification:false,numerical_qualification:false,receipt_scope:"Complete frozen actual source report proofs, not a native image or fresh numerical result."};
const nn=clone(NC);nn.native_execution_enabled=true;nn.actual_source_preflight=admission;nn.qualification="ACTUAL_SOURCE_ADMITTED_NEW_NATIVE_AND_ADAM16_PENDING";nn.local_inputs["README.md"]=id(F[N+"README.md"]);
for(const q of Object.values(proofPins)){need(!Object.hasOwn(nn.repository_inputs,q.path),"unique new actual prerequisite "+q.path);nn.repository_inputs[q.path]=pin(q);}
need(!Object.hasOwn(nn.repository_inputs,sourceWorkflow),"exact additional source workflow was absent from native draft");nn.repository_inputs[sourceWorkflow]=id(I.complete_actual_source_workflow);
edit(N+"contract.json",F[N+"contract.json"],JSON.stringify(nn,null,2)+"\n","native activation complete contract");
const aa=clone(AC);aa.execution_enabled=true;aa.actual_source_preflight=admission;aa.qualification="ACTUAL_SOURCE_ADMITTED_NEW_NATIVE_AND_ADAM16_PENDING";aa.native_contract=id(F[N+"contract.json"]);aa.native_producer_files[N+"contract.json"]=aa.native_contract;aa.native_producer_files[N+"README.md"]=id(F[N+"README.md"]);aa.files["README.md"]=id(F[A+"README.md"]);
edit(A+"contract.json",F[A+"contract.json"],JSON.stringify(aa,null,2)+"\n","application activation complete contract");
edit(W,'name: "HIA Adam-order successor double-cold and original public16 (disabled draft)"','name: "HIA Adam-order successor double-cold and original public16"',"workflow label");
edit(W,'    if: "false"','    if: "true"',"explicit reviewed workflow activation");
edit(W,"            reports/main3777_adam_order_source_v1/composition-v1\n","            reports/main3777_adam_order_source_v1/composition-v1\n            "+P.slice(0,-1)+"\n","actual receipt sparse root");

const b=F[W].indexOf("          pins = "),e=F[W].indexOf("\n          for name, pin in pins.items():",b);
need(b>=0&&e>b,"complete workflow pin block");
const block=F[W].slice(b,e),oldPins=JSON.parse(block.slice("          pins = ".length)),newPins=clone(oldPins);
need(Object.keys(oldPins).length===270,"all270 corrected source pins");
for(const f of paths.filter(f=>f!==W))newPins[f]=id(F[f]);
for(const q of Object.values(proofPins))newPins[q.path]=pin(q);
newPins[sourceWorkflow]=id(I.complete_actual_source_workflow);
const sorted=Object.fromEntries(Object.entries(newPins).sort(([a],[b])=>a.localeCompare(b)));
edit(W,block,"          pins = "+JSON.stringify(sorted,null,2).split("\n").map((s,i)=>i?"          "+s:s).join("\n"),"all source pins plus four actual proof files");
for(const f of Object.keys(oldPins))need(paths.includes(f)||eq(oldPins[f],newPins[f]),"unchanged original workflow pin "+f);
const guard=[
"native_contract = json.loads(Path('"+N+"contract.json').read_bytes())",
"application_contract = json.loads(Path('"+A+"contract.json').read_bytes())",
"assert native_contract['native_execution_enabled'] is True and application_contract['execution_enabled'] is True",
"admission = native_contract['actual_source_preflight']",
"assert admission == application_contract['actual_source_preflight']",
"assert admission['publication'] == '6c974311d17f4b92e5f89702a44804c4d4fd4c7e'",
"assert admission['source'] == native_contract['candidate'] == application_contract['source']",
"assert admission['Owner_source'] == native_contract['Owner_source'] == application_contract['Owner_source']",
"assert native_contract['actual_runtime_native_identity'] is None and application_contract['actual_runtime_image'] is None",
"proofs = {}",
"for role, pin in admission['complete_proof_files'].items():",
"    assert native_contract['repository_inputs'][pin['path']] == pins[pin['path']] == {'bytes':pin['bytes'],'sha256':pin['sha256']}",
"    proofs[role] = json.loads(Path(pin['path']).read_bytes())",
"assert set(proofs) == {'ready','transport','semantic','replay'}",
"ready, transport, semantic, replay = (proofs[k] for k in ('ready','transport','semantic','replay'))",
"assert all(p['tuple'] == admission['tuple'] for p in proofs.values())",
"assert admission['tuple'] == {'run':50467371758,'job':155720445999,'head':'2c5eaa3896d196dfab99487bf7d9fb116ec9c217','attempt':1}",
"assert ready['status'] == 'PASS_COMPLETE_ACTUAL_SOURCE_PREFLIGHT_RECEIPT_AND_INDEPENDENT_REPLAY_ONLY'",
"assert transport['status'] == 'PASS_COMPLETE_ACTUAL_SOURCE_REPORT_TRANSPORT_ONLY' and transport['checks'] == 876",
"assert semantic['status'] == 'PASS_COMPLETE_ACTUAL_ADAM_ORDER_CPYTHON_SOURCE_PREFLIGHT_ONLY' and semantic['checks'] == 138620",
"assert replay['status'] == 'PASS_COMPLETE_FROZEN_ACTUAL_SOURCE_PREFLIGHT_REPLAY_ONLY' and replay['checks'] == 275",
"assert semantic['source_semantic_admission'] is True and replay['actual_source_semantic_admission'] is True",
"assert semantic['source'] == replay['source'] == admission['source']",
"assert semantic['Owner_source'] == replay['Owner_source'] == admission['Owner_source']",
"assert (transport['actual_files'],transport['actual_streams'],transport['actual_chunks'],transport['actual_total_report_bytes']) == (20,28,123,10868211)",
"assert (replay['whole_reports'],replay['streams'],replay['chunks'],replay['whole_report_bytes']) == (20,28,123,10868211)",
"assert (semantic['actual_input_count'],semantic['actual_input_bytes'],semantic['unchanged_original_input_count'],semantic['actual_source_units'],semantic['actual_changed_units'],semantic['actual_unchanged_units']) == (185,82843097,99,63,1,62)",

"assert len(semantic['actual_patch_controls']) == 4 and all(c['status'] == 'REJECTED' for c in semantic['actual_patch_controls'])",
"reports = {r['path']:r['identity'] for r in transport['files']}",
"assert len(reports) == len(transport['files']) == 20 and reports == semantic['complete_report_identities'] == admission['complete_original_report_identities']",
"assert {r['path']:{'bytes':r['bytes'],'sha256':r['sha256']} for r in replay['complete_original_reports']} == reports",
"assert all(native_contract['repository_inputs'][p] == identity for p,identity in semantic['complete_static_source_identities'].items())",
"assert semantic['original_export_missing'] == transport['original_missing'] == replay['original_missing'] == ['source/failure.json']",
"for role, field in (('transport','transport_report'),('semantic','semantic_report')):",
"    q = admission['complete_proof_files'][role]",
"    assert replay[field] == {'bytes':q['bytes'],'sha256':q['sha256']}",
"    assert ready['complete_'+field] == {'blob':q['blob_sha'],'bytes':q['bytes'],'sha256':q['sha256']}",
"assert semantic['compiler_or_linker_children'] == 0 and semantic['actual_new_native_image'] is None",
"assert semantic['runtime_qualification'] is False and semantic['numerical_qualification'] is False",
"assert replay['new_native_children'] == replay['new_Torch_processes'] == 0 and replay['runtime_qualification'] is False and replay['numerical_qualification'] is False",
"print(json.dumps({'status':'PASS_REQUIRED_COMPLETE_ACTUAL_ADAM_SOURCE_PREFLIGHT_ONLY','run':50467371758,'source':admission['source'],'native_image':None,'numerical_qualification':False},sort_keys=True))"
].map(s=>"          "+s).join("\n");
const oldGuard="          assert json.loads(Path('"+N+"contract.json').read_bytes())['native_execution_enabled'] is True, 'native draft is disabled'\n          assert json.loads(Path('"+A+"contract.json').read_bytes())['execution_enabled'] is True, 'application draft is disabled'";
edit(W,oldGuard,guard,"full actual source-semantic prerequisite before fresh compiler");
for(const path of [N+"contract.json",A+"contract.json"]){
 const old=id(I.complete_original_files[path]).sha256,now=id(F[path]).sha256;let count=0;
 while(F[W].includes("--contract-sha256 "+old)){const at=F[W].indexOf("--contract-sha256 "+old),ls=F[W].lastIndexOf("\n",at)+1,le=F[W].indexOf("\n",at),line=F[W].slice(ls,le);edit(W,line,line.replace(old,now),"CLI whole contract "+path+" "+count++);}
 need(count===(path.startsWith(N)?1:2),"all original CLI contract callsites "+path);
}
need(Object.keys(newPins).length===275&&Object.keys(nn.repository_inputs).length===237,"four complete proof files and actual source workflow added without prior population loss");
need(eq(nn.limits,NC.limits)&&eq(nn.source_partition_limits,NC.source_partition_limits)&&eq(nn.base_inputs,NC.base_inputs),"all original native limits and source toolchain inputs unchanged");
need(eq(aa.comparison,AC.comparison)&&eq(aa.original_resource_limits,AC.original_resource_limits)&&eq(aa.fixed_reference,AC.fixed_reference),"all original Adam numbers/tolerances/errors/reference unchanged");
need(nn.actual_runtime_native_identity===null&&aa.actual_runtime_image===null&&aa.actual_native_case_processes===null&&aa.actual_comparison_reports===null,"new actual image and numerical results remain null");
const inverse=clone(F),coordinate=clone(F);
for(const row of edits.slice().reverse()){
 need(eq(id(inverse[row.path]),row.after_source)&&inverse[row.path].indexOf(row.after)===row.at&&inverse[row.path].lastIndexOf(row.after)===row.at,"whole inverse context "+row.label);
 inverse[row.path]=inverse[row.path].replace(row.after,row.before);
 coordinate[row.path]=coordinate[row.path].slice(0,row.at)+row.before+coordinate[row.path].slice(row.at+row.after.length);
 need(eq(id(inverse[row.path]),row.before_source),"whole inverse result "+row.label);
}
for(const f of paths)need(inverse[f]===I.complete_original_files[f]&&coordinate[f]===I.complete_original_files[f],"two whole disabled-draft inverses "+f);
const roster=I.complete_original_production_roster.map(r=>({path:r.path,...(F[r.path]?id(F[r.path]):pin(r)),changed:paths.includes(r.path)}));
need(roster.filter(r=>r.changed).length===5&&roster.filter(r=>!r.changed).length===37,"only5 files changed;37 complete production files retained");
return{complete_files:F,report:{schema:"heptatorch.adam-native16.actual-source-activation-review.v1",status:"PASS_SOURCE_ACTIVATION_PREREQUISITES_ONLY",corrected_publication:I.corrected_publication,actual_source_publication:I.actual_source_publication,actual_source:admission,complete_peer_pins:I.source_peer_pins,complete_edit_ledger:edits,complete_production_roster:roster,checks:checks.length,complete_checks:checks,changed_files:5,unchanged_files:37,repository_inputs:237,workflow_pins:275,Python_executed:false,native_executed:false,Torch_executed:false,refs_written:false,workflow_dispatched:false,actual_runtime_image:null,numerical_qualification:false,qualification:"HOLD_ACTUAL_NEW_NATIVE_AND_ADAM16"}};
}
