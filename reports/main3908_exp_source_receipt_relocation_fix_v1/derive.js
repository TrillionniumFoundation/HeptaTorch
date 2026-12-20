function deriveExpRelocationReceiptRepair(input,raws,U,G){
"use strict";
const checks=[],files={},textLedgers=[],jsonLedgers=[];
const clone=v=>JSON.parse(JSON.stringify(v));
const canonical=v=>JSON.stringify(v===null||typeof v!=="object"?v:Array.isArray(v)?v.map(x=>JSON.parse(canonical(x))):Object.fromEntries(Object.keys(v).sort().map(k=>[k,JSON.parse(canonical(v[k]))])));
const equal=(a,b)=>canonical(a)===canonical(b),dump=v=>JSON.stringify(v,null,2)+"\n";
const check=(v,label)=>{if(!v)throw Error("Exp relocation SOURCE refusal: "+label);checks.push({label,ok:true});};
const id=raw=>U.identity(raw);
const roles=Object.keys(input.sources);
check(Object.keys(raws).length===roles.length,"all fixed complete SOURCE input roles");
for(const role of roles){const p=input.sources[role],raw=raws[role];check(typeof raw==="string"&&id(raw).bytes===p.bytes&&id(raw).sha256===p.sha256&&G(raw,U)===p.blob_sha,"whole SOURCE bytes "+role);}
const original=role=>JSON.parse(raws[role]);
const names=raw=>[...raw.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)].map(m=>m[1]);
function textEdit(name,start,edits){
 let raw=start;const ledger=[];
 for(const e of edits){check(typeof e.before==="string"&&e.before.length>0&&typeof e.after==="string","nonempty exact edit "+name);const positions=[];let at=0;while((at=raw.indexOf(e.before,at))>=0){positions.push(at);at+=e.before.length;}check(positions.length===e.occurrences,"exact occurrence count "+name+" "+ledger.length);
 const before=id(raw);raw=raw.split(e.before).join(e.after);ledger.push({before:e.before,after:e.after,positions,occurrences:positions.length,whole_before:before,whole_after:id(raw)});}
 let inverse=raw;for(const e of [...ledger].reverse()){check(equal(id(inverse),e.whole_after),"text inverse input "+name);const delta=e.after.length-e.before.length;for(let i=e.positions.length-1;i>=0;i--){const at=e.positions[i]+i*delta;check(inverse.slice(at,at+e.after.length)===e.after,"exact text inverse coordinate "+name);inverse=inverse.slice(0,at)+e.before+inverse.slice(at+e.after.length);}check(equal(id(inverse),e.whole_before),"text inverse output "+name);}
 check(inverse===start,"entire original text inverse "+name);textLedgers.push({path:name,before:id(start),after:id(raw),edits:ledger,whole_inverse:true});files[name]=raw;return raw;
}
function jsonEdit(name,beforeRaw,value){
 const before=JSON.parse(beforeRaw),ops=[];
 check(dump(before)===beforeRaw,"original complete JSON serialization "+name);
 function walk(a,b,path){
  if(equal(a,b)&&JSON.stringify(a)===JSON.stringify(b))return;
  if(Array.isArray(a)&&Array.isArray(b)&&b.length>=a.length){for(let i=0;i<a.length;i++)walk(a[i],b[i],path.concat(i));for(let i=a.length;i<b.length;i++)ops.push({path:path.concat(i),before_present:false,after_present:true,after:b[i]});return;}
  if(a&&b&&typeof a==="object"&&typeof b==="object"&&!Array.isArray(a)&&!Array.isArray(b)){
   const ak=Object.keys(a),bk=Object.keys(b);if(ak.every((k,i)=>bk[i]===k)){for(const k of ak)walk(a[k],b[k],path.concat(k));for(const k of bk.slice(ak.length))ops.push({path:path.concat(k),before_present:false,after_present:true,after:b[k]});return;}
  }
  ops.push({path,before_present:true,after_present:true,before:a,after:b});
 }
 walk(before,value,[]);
 function apply(root,op,reverse){
  const has=reverse?op.after_present:op.before_present,expected=reverse?op.after:op.before,newHas=reverse?op.before_present:op.after_present,next=reverse?op.before:op.after;
  if(op.path.length===0){check(has&&equal(root,expected),"whole JSON patch input "+name);return clone(next);}
  let parent=root;for(const k of op.path.slice(0,-1))parent=parent[k];const k=op.path.at(-1);
  check(Object.prototype.hasOwnProperty.call(parent,k)===has&&(!has||equal(parent[k],expected)),"JSON coordinate input "+name+" "+op.path.join("/"));
  if(newHas){if(!has&&Array.isArray(parent))check(k===parent.length,"only ordered array append "+name);parent[k]=clone(next);}
  else {if(Array.isArray(parent)){check(k===parent.length-1,"only reverse array pop "+name);parent.pop();}else delete parent[k];}
  return root;
 }
 let forward=clone(before);for(const op of ops)forward=apply(forward,op,false);
 check(dump(forward)===dump(value),"whole exact JSON forward "+name);
 let inverse=clone(value);for(const op of [...ops].reverse())inverse=apply(inverse,op,true);
 check(dump(inverse)===beforeRaw,"whole exact JSON inverse "+name);
 const raw=dump(value);jsonLedgers.push({path:name,before:id(beforeRaw),after:id(raw),complete_value_edits:ops,whole_inverse:true});files[name]=raw;return raw;
}
const N="tools/current_runtime/main3908_exp_native_v1",A="tests/main3908_exp_public48_v1",T="tools/current_runtime/main3908_exp_application_gate_v1",WF=".github/workflows/hia-main3908-exp-native.yml";
check(input.parent_publication==="7189d27c6e615f9ea413a00eb4ab52eae4976956"&&input.actual_or_native_execution===false,"fixed published production parent and SOURCE-only scope");
const model=original("model"),oldFacts=original("parent-facts"),facts=original("facts"),oldPlan=original("parent-plan"),plan=original("plan");
const oldMap=new Map(oldFacts.core.map(r=>[r.name,r])),nowMap=new Map(facts.core.map(r=>[r.name,r]));
check(oldMap.size===3908&&nowMap.size===3908&&equal([...oldMap.keys()],[...nowMap.keys()]),"all3908 original unique complete fact definition order");
const providers=p=>{const m=new Map();for(const row of p.unit_roster)if(!["owners","rng03"].includes(row.name))for(const name of row.complete_defined_function_order){if(m.has(name))throw Error("duplicate complete provider "+name);m.set(name,row.name);}check(m.size===3908,"all3908 complete providers are unique");return m;};
const oldProviders=providers(oldPlan),newProviders=providers(plan),moved=[];
for(const [name,row]of nowMap)if(oldProviders.get(name)!==newProviders.get(name)){check(equal(row,oldMap.get(name)),"whole original relocated facts/body/ABI "+name);moved.push({name,before_module:oldProviders.get(name),after_module:newProviders.get(name),complete_body_identity:row.body,body_changed:false,ABI:row.ABI});}
const modelRows=model.complete_body_relocations;
check(moved.length===19&&modelRows.length===19&&!equal(moved,modelRows),"original bug reproduced:19 correct rows have different array orders");
function predicate(actual,modeled,admitted){
 const fields=["name","before_module","after_module","complete_body_identity","body_changed","ABI"].sort();
 function keyed(rows,label){
  if(!Array.isArray(rows)||rows.length!==19)throw Error("all19 relocation rows: "+label);
  const m={};
  for(const r of rows){
   if(r===null||typeof r!=="object"||Array.isArray(r)||!equal(Object.keys(r).sort(),fields)||typeof r.name!=="string"||!r.name||Object.hasOwn(m,r.name)||typeof r.before_module!=="string"||!r.before_module||typeof r.after_module!=="string"||!r.after_module||r.before_module===r.after_module||r.body_changed!==false)throw Error("unique complete unchanged relocation row: "+label);
   const b=r.complete_body_identity,a=r.ABI;
   if(b===null||typeof b!=="object"||Array.isArray(b)||!equal(Object.keys(b).sort(),["bytes","sha256"])||!Number.isSafeInteger(b.bytes)||b.bytes<=0||typeof b.sha256!=="string"||!/^[0-9a-f]{64}$/.test(b.sha256)||!Array.isArray(a)||a.length!==3||!a.every(p=>Array.isArray(p)&&p.every(x=>typeof x==="string")))throw Error("complete relocation body identity and typed ABI: "+label);
   m[r.name]=r;
  }
  if(Object.keys(m).length!==19)throw Error("nineteen unique relocation names: "+label);return m;
 }
 const a=keyed(actual,"facts definition order"),m=keyed(modeled,"model plan order"),p=keyed(admitted,"actual admission plan order");
 if(!equal(modeled,admitted))throw Error("all19 model/admission complete relocation rows in original plan order");
 if(!equal(a,m)||!equal(m,p))throw Error("all19 exact definition relocations and whole original ABIs");
}
const controlCases=[];
function control(label,a,m,p,want){
 const before=JSON.stringify([a,m,p]);let accepted=true,failure=null;try{predicate(a,m,p);}catch(e){accepted=false;failure=e.message;}
 check(accepted===want&&JSON.stringify([a,m,p])===before,"NON_NATIVE SOURCE relocation control "+label);
 controlCases.push({label,expected_accepted:want,accepted,complete_failure:failure,facts_definition_rows:a,model_plan_rows:m,admission_plan_rows:p,all_original_control_input_values_unchanged:true});
}
control("original facts order differs from original model/admission order",clone(moved),clone(modelRows),clone(modelRows),true);
control("same complete rows in model order",clone(modelRows),clone(modelRows),clone(modelRows),true);
control("missing one complete facts row",clone(moved.slice(0,-1)),clone(modelRows),clone(modelRows),false);
const dup=clone(moved);dup[18]=clone(moved[0]);control("duplicate name with19 rows",dup,clone(modelRows),clone(modelRows),false);
for(const field of ["name","before_module","after_module","complete_body_identity","body_changed","ABI"]){const changed=clone(moved);if(field==="complete_body_identity")changed[0][field].sha256="0".repeat(64);else if(field==="body_changed")changed[0][field]=true;else if(field==="ABI")changed[0][field][0].push("u64");else changed[0][field]+="_changed";control("changed complete "+field,changed,clone(modelRows),clone(modelRows),false);}
const size=clone(moved);size[0].complete_body_identity.bytes++;control("changed complete body bytes",size,clone(modelRows),clone(modelRows),false);
const extra=clone(moved);extra[0].unbound_field=false;control("extra unbound row field",extra,clone(modelRows),clone(modelRows),false);
control("admission changes the original model plan order",clone(moved),clone(modelRows),clone(modelRows).reverse(),false);
check(controlCases.length===13&&controlCases.filter(r=>r.accepted).length===2,"two positive and eleven rejection controls");
const reader=textEdit(N+"/source_receipt.py",raws.reader,input.reader_edits.map(r=>({...r,occurrences:1})));
const checker=textEdit(N+"/check_source.py",raws.checker,input.checker_edits.map(r=>({...r,occurrences:1})));
check(equal(names(reader),["verify_relocations",...names(raws.reader)]),"only one new strict relocation helper; original verify body preserved except one call");
check(names(checker).join(",")===names(raws.checker).join(","),"original check_source top-level function population");
check(reader.includes('need(model_rows == admission_rows,')&&reader.includes('need(actual == modeled == admitted,')&&reader.includes('row["body_changed"] is False')&&reader.includes('type(body["bytes"]) is int'),"actual Python helper retains model/admission array order, whole map equality and exact field types");
for(const row of controlCases)check(checker.includes(row.label)||row.label.startsWith("changed complete "),"each finite source control is wired into real reader.verify_relocations");
check(checker.includes('reader.verify_relocations(actual_rows, model_rows, admission_rows)')&&checker.includes('if receipt["actual_CPython_source_report_qualification"] is True:')&&checker.includes('native_execution_enabled=c["native_execution_enabled"]'),"real CPython controls and source availability are independent of native activation");
const q=original("qualification"),ev=original("repository-evidence"),semantic=original("root-semantic"),native=original("native-contract");
check(q.status==="PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_EXP_SOURCE_REPORTS_ONLY"&&q.publication==="2954cb36c7a73f192bfc34af39843391b008a55f"&&q.source_publication==="6305ec7f34cf8b64033b88d962d6fc36bd79fa2d","exact published complete Root source qualification");
check(q.run_id===50656981160&&q.job_id===156311022010&&q.original_counts.raw_bytes===11420695&&q.original_counts.storage_parts===26&&q.complete_original_reports.length===17&&q.complete_evidence.length===7,"fixed original run/job and complete seventeen reports/twenty-six parts");
check(equal(q.complete_semantic_receipt,id(raws["root-semantic"]))&&semantic.check_count===81669&&semantic.status===q.exact_semantic_status&&semantic.native_executed===false&&semantic.Torch_executed===false&&semantic.current_native_image===null,"original Root full semantic receipt remains SOURCE-only");
check(q.native_execution_activated===false&&q.native_gate_relocation_order_repair_required===true&&q.numerical_qualification_transferred===false&&q.old_image_qualification_transferred===false,"unchanged Root qualification does not claim this later fix or native execution");
check(equal(q.source,native.candidate)&&equal(q.Owner_source,native.Owner_source)&&equal(q.RNG_source,native.RNG_source),"unchanged complete candidate and Owner/RNG identities");
check(Object.keys(ev.repository_inputs).length===33&&ev.complete_Git_inputs.length===33&&equal(ev.source_manifest_existing_input,{path:native.source_preflight_manifest_path,blob_sha:ev.source_manifest_existing_input.blob_sha,...native.repository_inputs[native.source_preflight_manifest_path]}),"exact33 existing repository evidence paths and existing manifest identity");
const evidenceByPath=new Map(ev.complete_Git_inputs.map(r=>[r.path,r]));check(evidenceByPath.size===33,"all33 unique evidence paths");
for(const [path,pin]of Object.entries(ev.repository_inputs)){check(equal(pin,{bytes:evidenceByPath.get(path).bytes,sha256:evidenceByPath.get(path).sha256}),"complete evidence identity "+path);check(!Object.hasOwn(native.repository_inputs,path),"new evidence path collision refused "+path);}
for(const row of q.complete_evidence)check(equal(ev.repository_inputs[row.path],{bytes:row.bytes,sha256:row.sha256}),"complete seven-role binding "+row.role);
let parts=0,total=0;for(const row of q.complete_original_reports){let at=0;for(const [i,part]of row.complete_parts.entries()){check(part.index===i&&part.start===at&&part.end-part.start===part.identity.bytes&&equal(part.identity,{bytes:part.storage.bytes,sha256:part.storage.sha256})&&equal(ev.repository_inputs[part.storage.path],part.identity),"unchanged complete report storage part "+row.path+" "+i);at=part.end;parts++;}check(at===row.identity.bytes,"complete report EOF "+row.path);total+=at;}check(parts===26&&total===11420695,"all original byte identities retained without reading or decoding payload");
check(native.native_execution_enabled===false,"native remains explicitly disabled");
native.local_inputs["source_receipt.py"]=id(reader);native.local_inputs["check_source.py"]=id(checker);native.local_inputs["source-qualification.json"]=id(raws.qualification);
native.source_preflight_actual_receipt=q;native.source_publication_commit=q.source_publication;native.source_preparation_publication_commit=q.source_publication;
for(const [path,pin]of Object.entries(ev.repository_inputs))native.repository_inputs[path]=pin;
const nativeRaw=jsonEdit(N+"/contract.json",raws["native-contract"],native);
files[N+"/source-qualification.json"]=raws.qualification;
jsonEdit(N+"/source-qualification.json",raws["native-qualification-old"],q);
check(files[N+"/source-qualification.json"]===raws.qualification,"qualification original complete bytes copied exactly");
const sub=original("original16-contract");sub.native_contract=id(nativeRaw);sub.actual_source_preflight=q;sub.source_publication=q.source_publication;sub.source_preflight_publication=q.publication;
sub.native_producer_files=Object.fromEntries(Object.entries(native.local_inputs).map(([name,pin])=>[N+"/"+name,pin]));sub.native_producer_files[N+"/contract.json"]=id(nativeRaw);
const subRaw=jsonEdit(A+"/original16/contract.json",raws["original16-contract"],sub);
const app=original("application-contract");app.source_preflight_actual_receipt=q;app.native_producer.contract=id(nativeRaw);app.native_producer.source_publication=q.source_publication;app.source_contract=id(nativeRaw);app.original_adam16_replay.contract=id(subRaw);app.local_inputs["original16/contract.json"]=id(subRaw);
const derivation=original("application-derivation"),derived=derivation.complete_derived_sources.find(r=>r.name==="original16/contract.json");
check(derived.complete_after===raws["original16-contract"]&&equal(derived.after_identity,id(raws["original16-contract"])),"exact prior subordinate contract and entire original derivation");
derived.edits.push({before:raws["original16-contract"],after:subRaw,positions:[0],occurrences:1,whole_before:id(raws["original16-contract"]),whole_after:id(subRaw)});derived.complete_after=subRaw;derived.after_identity=id(subRaw);
derivation.complete_candidate_contract_fields=Object.fromEntries(Object.entries(app).filter(([k])=>!["local_inputs","source_derivation"].includes(k)));
const derivationRaw=jsonEdit(A+"/exp-source-derivation.json",raws["application-derivation"],derivation);
app.local_inputs["exp-source-derivation.json"]=id(derivationRaw);app.source_derivation=id(derivationRaw);
const appRaw=jsonEdit(A+"/contract.json",raws["application-contract"],app);
for(const row of derivation.complete_derived_sources){
 let x=row.complete_before;for(const e of row.edits){check(equal(id(x),e.whole_before),"full original application derivation before "+row.name);const pos=[];let at=0;while((at=x.indexOf(e.before,at))>=0){pos.push(at);at+=e.before.length;}check(equal(pos,e.positions)&&pos.length===e.occurrences,"full original application edit coordinates "+row.name);x=x.split(e.before).join(e.after);check(equal(id(x),e.whole_after),"full original application derivation after "+row.name);}
 check(x===row.complete_after&&equal(id(x),row.after_identity),"whole application afterimage "+row.name);
 for(const e of [...row.edits].reverse()){const delta=e.after.length-e.before.length;for(let i=e.positions.length-1;i>=0;i--){const at=e.positions[i]+i*delta;check(x.slice(at,at+e.after.length)===e.after,"complete historical application reverse coordinate "+row.name);x=x.slice(0,at)+e.before+x.slice(at+e.after.length);}check(equal(id(x),e.whole_before),"complete historical application reverse identity "+row.name);}
 check(x===row.complete_before&&equal(id(x),row.before_identity),"whole historical application beforeimage "+row.name);
}
check(derivation.complete_derived_sources.length===15&&equal(derivation.complete_unchanged_sources,original("application-derivation").complete_unchanged_sources),"all15 original derived sources and complete unchanged population retained");
const transport=original("transport-contract");transport.native_contract=id(nativeRaw);transport.application_contract.identity=id(appRaw);transport.source_qualification_available=true;
for(const [path,raw]of Object.entries(files))if(Object.hasOwn(transport.complete_repository_inputs,path))transport.complete_repository_inputs[path]=id(raw);
const transportRaw=jsonEdit(T+"/contract.json",raws["transport-contract"],transport);
function pinEntry(path,pin){return "            "+JSON.stringify(path)+": {\n              \"bytes\": "+pin.bytes+",\n              \"sha256\": "+JSON.stringify(pin.sha256)+"\n            }";}
const wfEdits=[];
for(const[path,raw]of Object.entries(files)){
 const oldRole=Object.entries(input.sources).find(([role,p])=>p.path===path)?.[0];check(!!oldRole,"all changed production beforeimages present "+path);
 const before=pinEntry(path,id(raws[oldRole])),after=pinEntry(path,id(raw));const count=raws.workflow.split(before).length-1;
 check(count===(path===T+"/contract.json"?3:2),"complete workflow pin occurrences "+path);
 wfEdits.push({before,after,occurrences:count});
}
const evidenceRows=Object.entries(ev.repository_inputs).sort(([a],[b])=>a.localeCompare(b)).map(([path,pin])=>pinEntry(path,pin)+",").join("\n")+"\n";
const firstTest='            "tests/main3884_call_forwarders_public48_v1/basis-resource.py": {';
wfEdits.push({before:firstTest,after:evidenceRows+firstTest,occurrences:2});
const sparse="            tools/current_runtime/main3908_exp_source_v1\n";
wfEdits.push({before:sparse,after:sparse+"            reports/main3908_exp_source_v1/actual-50656981160\n",occurrences:2});
for(const[before,after,count]of [
 ["Bind all602 complete SOURCE inputs","Bind all635 complete SOURCE inputs",1],
 ["len(report['complete_inputs'])==602","len(report['complete_inputs'])==635",1],
 ["PASS_COMPLETE602_EXP_NATIVE_SOURCE_PINS_ONLY","PASS_COMPLETE635_EXP_NATIVE_SOURCE_PINS_ONLY",1],
 ["assert len(pins)==602","assert len(pins)==635",1],
 [id(raws["native-contract"]).sha256,id(nativeRaw).sha256,1],
 [id(raws["application-contract"]).sha256,id(appRaw).sha256,1],
 [id(raws["transport-contract"]).sha256,id(transportRaw).sha256,3]])wfEdits.push({before,after,occurrences:count});
const workflow=textEdit(WF,raws.workflow,wfEdits);
function maps(raw){const out=[];const re=/^          pins = \{/gm;let m;while((m=re.exec(raw))){const at=m.index+m[0].length-1;let depth=0,quote=false,escape=false,end=-1;for(let i=at;i<raw.length;i++){const ch=raw[i];if(quote){if(escape)escape=false;else if(ch==="\\")escape=true;else if(ch==='"')quote=false;}else if(ch==='"')quote=true;else if(ch==="{")depth++;else if(ch==="}"&&--depth===0){end=i+1;break;}}check(end>at,"whole workflow JSON map EOF");out.push(JSON.parse(raw.slice(at,end)));re.lastIndex=end;}return out;}
const beforeMaps=maps(raws.workflow),afterMaps=maps(workflow);check(beforeMaps.length===afterMaps.length&&afterMaps.length===4,"all four workflow maps preserved");
for(let i=0;i<2;i++){const expected=clone(beforeMaps[i]);for(const[path,raw]of Object.entries(files))if(path!==WF)expected[path]=id(raw);Object.assign(expected,ev.repository_inputs);check(equal(afterMaps[i],expected)&&Object.keys(afterMaps[i]).length===635,"complete635 workflow map "+i);}
check(equal(beforeMaps[2],afterMaps[2])&&Object.keys(afterMaps[2]).length===135,"all135 historical reference inputs unchanged");
const windowMap=clone(beforeMaps[3]);windowMap[T+"/contract.json"]=id(transportRaw);check(equal(windowMap,afterMaps[3])&&Object.keys(afterMaps[3]).length===5,"exact five current window inputs");
check(workflow.includes('  native:\n    needs: "source_controls"\n    if: "false"')&&native.native_execution_enabled===false&&app.execution_enabled===false&&sub.execution_enabled===false&&transport.native_execution_enabled===false,"all four execution flags and native job remain disabled");
check(equal(native.limits,original("native-contract").limits)&&equal(native.source_partition_limits,original("native-contract").source_partition_limits)&&equal(native.source_packing_limits,original("native-contract").source_packing_limits),"all original native/ELF/stack/capacity limits unchanged");
check(equal(app.profiles,original("application-contract").profiles)&&equal(app.comparison,original("application-contract").comparison)&&equal(app.original_resource_limits,original("application-contract").original_resource_limits)&&equal(app.combined_expected_populations,original("application-contract").combined_expected_populations),"all original48x2 fixtures/reference/mathematics/resource populations unchanged");
check(equal(transport.original_limits,original("transport-contract").original_limits)&&equal(transport.window_limits,original("transport-contract").window_limits),"all original archive and per-window caps unchanged");
const roster=Object.entries(files).map(([path,raw])=>({path,blob_sha:G(raw,U),...id(raw)}));
check(roster.length===9,"exact nine production files");
return {schema:"heptatorch.main3908.exp.complete-relocation-source-receipt-repair.v1",status:"PASS_COMPLETE_NARROW_SOURCE_RECEIPT_REPAIR_AND_DISABLED_QUALIFICATION_BINDING",scope:"SOURCE_AND_EXPLICIT_NON_NATIVE_CONTROLS_ONLY",parent_publication:input.parent_publication,complete_source_reads:input.sources,complete_original_failure_identity:id(raws["root-failure"]),original_failure_changed:false,original_order_comparison_accepted:false,complete_facts_definition_order_relocations:moved,complete_original_model_plan_order_relocations:modelRows,model_admission_order_must_remain_equal:true,complete_non_native_controls:controlCases,actual_CPython_controls_executed:false,actual_semantic_root_receipt:id(raws["root-semantic"]),complete_text_derivations:textLedgers,complete_JSON_derivations:jsonLedgers,complete_production_roster:roster,complete_production_files:files,checks,checks_count:checks.length,original_reports_rewritten:false,original_job_log_reads:0,original_payload_reads:0,actual_decoder_calls:0,native_executed:false,Torch_executed:false,CI_triggered:false,refs_changed:false,current_runtime_image:null,qualification:"NATIVE_AND_CALLER_REGRESSIONS_HOLD"};
}
