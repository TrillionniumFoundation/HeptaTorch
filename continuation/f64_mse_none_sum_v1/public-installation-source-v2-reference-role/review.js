async function reviewPublic3997IdentitySuccessor(input,readComplete,H){
 const checks=[],reads=[],body={};
 function need(v,label){if(!v)throw new Error("public3997 bounded SOURCE: "+label);checks.push(label);}
 function stable(x){if(x===null||typeof x!=="object")return JSON.stringify(x);if(Array.isArray(x))return"["+x.map(stable).join(",")+"]";return"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+stable(x[k])).join(",")+"}";}
 const same=(a,b)=>stable(a)===stable(b),pair=x=>({bytes:x.bytes,sha256:x.sha256}),pin=x=>({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256});
 need(input.schema==="heptatorch.public3997.reference-role-source-review-input.v1","fixed bounded input schema");
 for(const[role,p]of Object.entries(input.complete_inputs)){
  const raw=await readComplete(p);need(typeof raw==="string","complete UTF8 "+role);
  const actual=H.identity(raw);need(same(actual,p),"all three physical identities "+role);
  body[role]=raw;reads.push({role,...actual});
 }
 const P=JSON.parse(body.proof),D=JSON.parse(body.reference_inverse),R2=JSON.parse(body.R2);
 const C=JSON.parse(body.public),oldC=JSON.parse(body.old_public),parent=JSON.parse(body.parent_public),N=JSON.parse(body.native),M=JSON.parse(body.map),oldM=JSON.parse(body.old_map),S=JSON.parse(body.source),spec=JSON.parse(body.spec),pending=JSON.parse(body.pending);
 function inverse(row,label){
  need(same(H.identity(row.before.complete_utf8),pin(row.before)),label+" complete before identity");
  need(same(H.identity(row.after.complete_utf8),pin(row.after)),label+" complete after identity");
  let raw=row.before.complete_utf8;
  for(const e of row.literal_edits){need(Number.isSafeInteger(e.occurrences)&&e.occurrences>0&&raw.split(e.before).length-1===e.occurrences,label+" literal before multiplicity");raw=raw.split(e.before).join(e.after);}
  need(raw===row.after.complete_utf8,label+" whole forward");
  for(const e of [...row.literal_edits].reverse()){need(raw.split(e.after).length-1===e.occurrences,label+" literal after multiplicity");raw=raw.split(e.after).join(e.before);}
  need(raw===row.before.complete_utf8,label+" whole inverse");
 }
 need(P.complete_production_derivations.length===3&&D.complete_files.length===4,"exact three consumer and four package changes");
 const roleBodies={checker:body.checker,contract:body.public,workflow:body.workflow};
 const oldBodies={checker:body.old_checker,contract:body.old_public,workflow:body.old_workflow};
 const final=[];
 for(const row of P.complete_production_derivations){
  inverse(row,"published-R2/"+row.role);
  need(oldBodies[row.role]===row.before.complete_utf8&&roleBodies[row.role]===row.after.complete_utf8,"physical published/current "+row.role);
  final.push({path:row.path,...pin(row.after),complete_utf8:row.after.complete_utf8});
 }
 const packageRoles={
  "heptatorch/profiles/training-native-source-contract.json":"native",
  "heptatorch/profiles/training-source-spec.json":"spec",
  "heptatorch/tensors.py":"runtime",
  "heptatorch/profiles/training-runtime.json":"pending"};
 for(const row of D.complete_files){
  inverse(row,"reference identity/"+row.name);
  need(body[packageRoles[row.name]]===row.after.complete_utf8,"physical full package after "+row.name);
  need(same(pin(C.production_files[row.after.path]),pin(row.after)),"exact production pin "+row.name);
  final.push({path:row.after.path,...pin(row.after),complete_utf8:row.after.complete_utf8});
 }
 need(D.literal_edit_count===7&&D.complete_files.reduce((n,r)=>n+r.literal_edits.length,0)===7,"exact seven reference-role text edits");
 need(final.length===7&&new Set(final.map(x=>x.path)).size===7,"seven distinct canonical production paths");
 for(const history of P.preserved_SOURCE_drafts){
  const after=final.find(x=>x.blob_sha===history.after_pin.blob_sha);
  need(!!after,"draft has explicit final successor "+history.role);
  inverse({before:history.before,after,literal_edits:history.literal_edits},"preserved SOURCE draft/"+history.role);
 }
 const r2After=new Map();
 for(const row of R2.whole_alias_files){
  const prior=D.complete_files.find(x=>x.before.path===row.path&&x.before.blob_sha===row.blob_sha);
  if(prior){need(same(pin(prior.before),pin(row)),"original R2 whole alias identity");r2After.set(row.path,prior.before);}
 }
 for(const row of R2.files){inverse(row,"original complete R2/"+row.path);r2After.set(row.after.path,row.after);}
 need(R2.files.reduce((n,r)=>n+r.literal_edits.length,0)===34,"all original 34 R2 literal changes retained");
 r2After.set(R2.new_spec.after.path,{...R2.new_spec.after,complete_utf8:R2.new_spec.complete_after});
 r2After.set(R2.new_pending_profile.after.path,{...R2.new_pending_profile.after,complete_utf8:R2.new_pending_profile.complete_after});
 for(const[path,row]of Object.entries(C.R2_original_afterimages)){
  need(same(pin(row.original),pin(row.physical))&&row.physical.path!==path,"explicit same-byte historical source "+path);
  need(r2After.has(path)&&same(pin(row.original),pin(r2After.get(path))),"historical source is exact R2 "+path);
  const d=D.complete_files.find(x=>x.before.path===path);
  need(d&&d.before.complete_utf8===r2After.get(path).complete_utf8,"whole original R2 reconstructed without current overwrite "+path);
 }
 need(same(C.R2_original_afterimages,D.R2_original_afterimages),"fixed four-path historical reader map");
 need(same(C.public_identity_successor,D&&{path:C.public_identity_successor.path,...H.identity(body.reference_inverse)}),"complete dependency proof identity");
 need(same(C.native_contract,M.native_contract)&&same(C.source_contract,M.source_contract)&&same(C.complete_lowlevel_interface,M.source_interface),"new map exact source/native/interface");
 need(same(C.candidate_source,N.candidate_source)&&same(C.candidate_source,S.source)&&same(C.candidate_source,M.source),"entire3997 source identity unchanged");
 need(same(C.source_population,S.complete_counts)&&same(C.source_population,M.complete_counts),"all exact SOURCE counts unchanged");
 need(same(C.qualification_only_counts,S.qualification_only_counts)&&same(C.qualification_only_counts,M.qualification_only_counts),"Owner-probe exact counts unchanged");
 need(same(C.packing_strategy,N.packing_strategy)&&same(C.packing_strategy,S.packing_strategy)&&same(C.packing_strategy,spec.packing_strategy),"entire preserve3991 packing dictionary unchanged");
 const nativeRow=D.complete_files.find(x=>x.name==="heptatorch/profiles/training-native-source-contract.json"),oldN=JSON.parse(nativeRow.before.complete_utf8);
 const nativeExpected={...oldN,local_inputs:{...oldN.local_inputs,"state_copy_join.py":N.local_inputs["state_copy_join.py"]}};
 need(same(nativeExpected,N),"native contract changes only the one exact state-copy-join identity");
 need(same(oldC.native_contract,D.native_before)&&same(oldM.native_contract,D.native_before),"original native and map retained");
 const fields=["candidate_source","source_population","qualification_only_counts","packing_strategy","parent_SOURCE_gate","installation_derivation","original_init","complete_original_dtype_files","scope","original_limits","preserved_parent_obligations","f64_mse_mean","f64_mse_reductions"];
 for(const f of fields)need(same(C[f],oldC[f]),"whole R2 semantic declaration retained: "+f);
 const obligations=["population_order","populations","actual_gate","MSE_actual_gate","cumsum126_gate","typed_policy","clone_contract","new_training_default_policy"];
 need(same(C.preserved_parent_obligations,Object.fromEntries(obligations.map(k=>[k,parent[k]]))),"all eight exact original population/gate obligations");
 need(Object.keys(C.installed_package).length===23&&same(Object.keys(C.installed_package).sort(),Object.keys(parent.installed_package).sort()),"23 unchanged package member names");
 const changed=new Set(["heptatorch/_optimizer/runtime.py","heptatorch/_training_admit.py","heptatorch/tensors.py","heptatorch/nn.py","heptatorch/profiles/training-source-spec.json","heptatorch/profiles/training-runtime.json","heptatorch/profiles/training-native-source-contract.json"]);
 const copied=Object.keys(C.installed_package).filter(x=>!changed.has(x));
 need(copied.length===16,"16 exact original unchanged package files");
 for(const name of copied)need(same(pin(C.installed_package[name]),pin(parent.installed_package[name])),"copied original entire identity "+name);
 need(same(spec.native_contract_template.identity,pair(input.complete_inputs.native)),"Spec exact new native template");
 need(same(pending.spec,pair(input.complete_inputs.spec)),"pending exact complete Spec");
 const specLine=body.runtime.split("\n").filter(x=>/^_SPEC\s*=/.test(x));
 need(specLine.length===1&&specLine[0].includes(input.complete_inputs.spec.sha256)&&specLine[0].includes(String(input.complete_inputs.spec.bytes)),"one exact Runtime _SPEC assignment");
 for(const[role,row]of Object.entries(spec.helper_sources)){
  const p=C.installed_package["heptatorch/"+row.path];
  need(p&&same(pair(p),row.identity),"whole Spec helper "+role);
 }
 for(const[name,id]of Object.entries(spec.optimizer_sources))need(same(pair(C.installed_package["heptatorch/"+name]),id),"whole optimizer identity "+name);
 need(same(spec.module_source,pair(C.installed_package["heptatorch/nn.py"])),"whole nn identity");
 for(const flag of["native_execution_enabled","full_Optimizer_qualified","full_Module_qualified","full_training_qualified","old_image_qualification_transferred","SOURCE_gate_grants_native_or_Torch"])need(C[flag]===false,"no SOURCE promotion "+flag);
 need(C.actual_native_qualification===null&&C.actual_Torch_qualification===null&&pending.activation===null&&pending.native===null,"actual qualifications remain absent");
 need(body.parent_common.includes('return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\\n").encode("utf-8")'),"exact actual parent encoder");
 need(body.parent_boundary.includes("def fact(dtype=4, shape=(2,2), strides=(2,1), numel=4):")&&body.parent_boundary.includes("complete_before=before")&&body.parent_boundary.includes("self.exchanges.append(records)"),"complete original tuple-bearing boundary evidence");
 need(body.parent_checker.includes("complete_boundary_controls=boundary_result")&&body.parent_checker.includes('try:C.write(output/"source.json",report)')&&body.parent_checker.includes("return report"),"actual parent return and finally writer linkage");
 const check=body.checker;
 need(!check.includes("C.decode(parent_report_raw) == original_return"),"reject faulty representation comparison");
 need(check.includes("returned_raw == saved_raw")&&check.includes("saved_value = C.decode(saved_raw)")&&check.includes("original_return, parent_report_raw, P.C.encode, retain_parent_return"),"strict whole original encoder byte comparison");
 const returnedAt=check.indexOf('report["parent_SOURCE_attempted"]["returned"] = True'),retainedAt=check.indexOf('report["complete_parent_original_return_before_report_read"] = {'),readAt=check.indexOf("parent_report_raw = inputs.read(parent_report_path)"),persistedAt=check.indexOf("P.C.write_bytes(path, raw)"),dropAt=check.indexOf('del report["complete_parent_original_return_before_report_read"]');
 need(returnedAt<retainedAt&&retainedAt<readAt&&readAt<persistedAt&&persistedAt<dropAt,"complete returned text retained before any saved-report read, discarded only after persistence");
 need(check.indexOf("retain_complete(returned_raw)")<check.indexOf("saved_value = C.decode(saved_raw)"),"comparison retains full return before strict decode and equality");
 for(const s of['original_return["schema"] == "heptatorch.training-unified.public-source-interface.v1"','original_return["status"] == PARENT_STATUS','original_return["actual_Python_SOURCE"] is True','original_return["actual_compiler"] is False','original_return["actual_Owner_started"] is False','original_return["actual_native"] is False','original_return["actual_Torch"] is False','original_return["old_image_qualification_transferred"] is False'])need(check.includes(s),"unchanged parent predicate "+s);
 const labels=["original-boundary-tuples","JSON-native-container-input","one-nested-field-changed","matching-bytes-with-native-flag","duplicate-JSON-field","malformed-saved-JSON","same-value-different-complete-bytes"];
 for(const label of labels)need(check.includes('("'+label+'",'),"pending actual-helper NON_NATIVE control "+label);
 need(check.includes('result = check_complete_parent_return(value, saved, encode_original, retained.append)')&&check.includes('"old_decoded_equality_counterexample_reproduced": True'),"controls call the actual new comparison and actual pinned encoder");
 need(C.current_SOURCE_interface.new_binding_refusals===2&&C.current_SOURCE_interface.new_serialization_controls===7,"two original binding controls plus seven serialization controls declared separately");
 let wf=body.workflow.replaceAll(input.complete_inputs.public.sha256,input.complete_inputs.old_public.sha256).replaceAll(input.complete_inputs.checker.sha256,input.complete_inputs.old_checker.sha256);
 need(wf===body.old_workflow,"entire workflow inverse except exact contract/checker digests");
 need((body.workflow.match(/^\s+- name:/gm)||[]).length===3&&body.workflow.includes("cancel-in-progress: false")&&body.workflow.includes("if: always()"),"same three steps, queue behavior and full output retention");
 return {schema:"heptatorch.public3997.reference-role-source-review-result.v1",status:"PASS_BOUNDED_SOURCE_ONLY",scope:input.scope,check_count:checks.length,checks,complete_input_callbacks:reads,complete_current_seven_production:final,original_binding_controls:2,new_pending_CPython_serialization_controls:{count:7,positive:2,negative:5,executed_here:false},actual_CPython:false,actual_native:false,actual_Torch:false,actual_Owner:false,Runtime_admit_installer_executed:false,HIA_graph_or_SSA_replayed:false,refs_written:false,read_mode:"Complete immutable bodies supplied by caller; this is not a claim of fresh network reads."};
}
