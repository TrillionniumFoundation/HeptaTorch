function buildMaskedSourceV4Controller(){
 const H=eval(load("scope-next-kernel-hash-source")),m=load("scope-ms161-v4-source-module-work"),v3=load("scope-ms161-v3-controller-work"),oldm=load("scope-ms161-v3-source-module-work");
 const J=x=>JSON.stringify(x,null,2)+"\n",clone=x=>JSON.parse(JSON.stringify(x)),B="/home/qq/heptatorch-work/20261210-96be4b2d",C=B+"/continuation-inputs";
 const payload=clone(v3.payload);payload.status="UNEXECUTED_SOURCE_V4_BOUNDED_CANONICAL_IO_AND_LAST_USE_RELEASE_REQUIRES_ROOT_REVIEW";payload.directory=m.Q;payload.output=m.O;payload.files=Object.entries(m.files).map(([name,text])=>({name,text,...H.pin(text),mode:420}));payload.preparation_files=payload.files.length;payload.local_inputs=Object.fromEntries(payload.files.map(r=>[r.name,r.sha256]));payload.prior_cancelled_v3_payload={path:C+"/scope-masked-scatter1475-complete-source-payload-v3.json",...v3.payloadPin,actual_job:"1a26de3705a-10ced-11a01",state:"cancelled",exit_code:-9,cause:"UNKNOWN"};payload.bounded_evidence_revision={...H.pin(m.files["bounded-evidence-revision-v4.json"]),all1475_HIA_bodies_unchanged:true,all_original_control_modules_unchanged:true};
 const payloadText=J(payload),payloadPin=H.pin(payloadText);const payloadPath=C+"/scope-masked-scatter1475-complete-source-payload-v4.json",controllerPath=C+"/prepare-scope-masked-scatter1475-complete-source-v4.py",dPath=C+"/prepare-scope-masked-scatter1475-complete-source-v4-derivation.json",intentPath=C+"/scope-masked-scatter1475-complete-source-v4-intent.json";
 let controller=v3.controller;const edits=[];function edit(label,before,after){if(before===after||controller.split(before).length!==2)throw Error("exact controller edit "+label);controller=controller.replace(before,after);edits.push({label,before,after,count:1});}
 edit("unique_v4_payload_path",'PAYLOAD=Path("'+C+'/scope-masked-scatter1475-complete-source-payload-v3.json")','PAYLOAD=Path("'+payloadPath+'")');
 edit("whole_v4_payload_pin",'PAYLOAD_SHA="'+v3.payloadPin.sha256+'"','PAYLOAD_SHA="'+payloadPin.sha256+'"');
 edit("independent_v4_Q",'Q=T/"tensor_masked_scatter_v3"','Q=T/"tensor_masked_scatter_v4"');
 edit("independent_v4_O",'O=B/"tensor-masked-scatter1475-draft-v1/source-v3"','O=B/"tensor-masked-scatter1475-draft-v1/source-v4"');
 edit("bounded_writer_state","READS={}\n","READS={}\nBOUNDED=None\n");
 const olddump='def dump(path,value):write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\\n").encode())\n';
 const newdump=`def dump(path,value):
 if BOUNDED is None:
  write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\\n").encode());return
 path=Path(path)
 groups=(O/"original1457-controls",O/"original1467-controls",O/"controls")
 group=path.parent if path.parent in groups else path.parent.parent
 tracked=path.name=="report.json"and group in groups
 label=(group.name+"-"+("aggregate"if path.parent==group else path.parent.name))if tracked else None
 if tracked:BOUNDED.phase("before-"+label)
 BOUNDED.dump(path,value)
 if tracked:BOUNDED.phase("after-"+label)
`;
 edit("canonical_dump_callback_only_and_flushed_variant_observations",olddump,newdump);
 edit("one_namespace_project_edit_no_control_change",'"159c74c94f8ed6151666e65685796cfc09581e556f2c2f9f3d8f4dc1734cabcc",18),','"159c74c94f8ed6151666e65685796cfc09581e556f2c2f9f3d8f4dc1734cabcc",19),');
 edit("precise_prior_separator_vs_namespace_metadata",'result["failed_source_v2_intermediate"]=dict(bytes=len(failed),sha256=sha(failed),original_edits=13,separator_revision_edits=count-13,actual_SOURCE_status="FAILED1")','result["failed_source_v2_intermediate"]=dict(bytes=len(failed),sha256=sha(failed),original_edits=13,separator_revision_edits=5 if label=="project"else 1,bounded_namespace_edits=1 if label=="project"else 0,actual_SOURCE_status="FAILED1")');
 const cancelledModules=`  cancelled=before
  prefix=18 if label=="project"else 14
  for item in d["edits"][:prefix]:
   old=item["before"].encode();new=item["after"].encode();need(item["count"]==1 and cancelled.count(old)==1,"cancelled-v3 exact whole module reconstruction");cancelled=cancelled.replace(old,new,1)
  expected_cancelled={"project":(26835,"4fd157a28e478099669463b5545d7e1ba3dac264d114bf0defb42f8a4af938fb"),"source_controls":(31388,"3f997e78436021c0fa47020450cdcb88e27f250f1c583627888f20b1a08685ce")}[label]
  need((len(cancelled),sha(cancelled))==expected_cancelled and cancelled==read(T/"tensor_masked_scatter_v3"/after_name,expected_cancelled[1]),"complete cancelled-v3 module physical bytes")
  if label=="project":need(cancelled==read(Q/"history/cancelled-v3/project.py",pins["history/cancelled-v3/project.py"])and d["cancelled_source_v3_intermediate"]["complete_text"].encode()==cancelled,"entire cancelled-v3 project retained")
  else:need(cancelled==after,"own source controls completely unchanged from cancelled-v3")
  result["cancelled_source_v3_intermediate"]=dict(bytes=len(cancelled),sha256=sha(cancelled),original_edits=prefix,actual_state="cancelled",exit_code=-9,cause="UNKNOWN",qualification_transferred=False)
`;
 edit("whole_cancelled_v3_modules_and_unchanged_controls","  outcomes[label]=result\n",cancelledModules+"  outcomes[label]=result\n");
 const custody=`def cancelled_v3_custody(pins):
 old_payload_path=B/"continuation-inputs/scope-masked-scatter1475-complete-source-payload-v3.json"
 old_payload=json.loads(read(old_payload_path,"b3079513caa7f9820c7017f80b870a3e8794dde06c48a889aa36ef274e9c135a"))
 oldQ=T/"tensor_masked_scatter_v3"
 need(old_payload["directory"]==str(oldQ)and old_payload["preparation_files"]==63,"complete original63 cancelled-v3 source")
 original_names=set();unchanged=0
 changed={"README.md","project.py","project-derivation.json","source-contract-template.json","contract-template-derivation.json","generation/project.js"}
 for row in old_payload["files"]:
  name=row["name"];need(name not in original_names and not Path(name).is_absolute()and".."not in Path(name).parts,"original unique source path");original_names.add(name)
  raw=read(oldQ/name,row["sha256"]);need(raw==row["text"].encode()and len(raw)==row["bytes"]and stat.S_IMODE((oldQ/name).lstat().st_mode)==row["mode"],"all original63 complete bytes and modes")
  if name not in changed:
   need(raw==read(Q/name,pins[name])and stat.S_IMODE((Q/name).lstat().st_mode)==row["mode"],"every unchanged prior source byte and mode");unchanged+=1
  else:
   need(raw==read(Q/"history/cancelled-v3"/name,pins["history/cancelled-v3/"+name]),"complete changed prior module retained")
 need(len(original_names)==63 and unchanged==57 and set(old_payload["local_inputs"])==original_names,"all63 prior source files accounted")
 need({p.relative_to(oldQ).as_posix()for p in oldQ.rglob("*")if p.is_file()}==original_names|{"source-contract.json"}and all(not p.is_symlink()for p in oldQ.rglob("*")),"exact cancelled original source directory")
 old_contract=json.loads(read(oldQ/"source-contract.json","72ee998c7ecbdd6bfe432bb4e353ae911e5f0813a24352a4fdec21aa73311199"))
 need(old_contract["local_inputs"]==old_payload["local_inputs"]and old_contract["local_modes"]=={r["name"]:r["mode"]for r in old_payload["files"]}and old_contract["functions"]==1475 and old_contract["source_sha256"]=="a79cd671067a8dfcb6f8b5623e7a9c44eb58cd11ef03bd50e40d259cd7a27b1a","cancelled physical contract identity only, not completion")
 for name,path,pin in(
  ("source-controller.py",B/"continuation-inputs/prepare-scope-masked-scatter1475-complete-source-v3.py","dbf48e016f30a559af056ff08af8958c0cb82576cc638cca439310302417f2df"),
  ("source-controller-derivation.json",B/"continuation-inputs/prepare-scope-masked-scatter1475-complete-source-v3-derivation.json","033cdbdc927112aa519c7dc68e5592b2f9f09411e96115c3b20e31f2e1d01cfb")):
  need(read(path,pin)==read(Q/"history/cancelled-v3"/name,pins["history/cancelled-v3/"+name]),"original cancelled controller full physical bytes unchanged")
 return dict(job_id="1a26de3705a-10ced-11a01",state="cancelled",exit_code=-9,cause="UNKNOWN",original_files=63,whole_unchanged_files=57,complete_changed_histories=6,all_original_files_physically_rechecked=True,SOURCE_success_transferred=False)
`;
 edit("complete_original63_custody_no_success_transfer","def main():\n",custody+"def main():\n global BOUNDED\n");
 edit("independent_v4_derivation",'derivation_path=B/"continuation-inputs/prepare-scope-masked-scatter1475-complete-source-v3-derivation.json"','derivation_path=B/"continuation-inputs/prepare-scope-masked-scatter1475-complete-source-v4-derivation.json"');
 const cancelledController=` cancelled_controller=original1467_controller
 for edit in derivation["edits"][:57]:
  old=edit["before"].encode();new=edit["after"].encode();need(edit["count"]==1 and cancelled_controller.count(old)==1,"cancelled-v3 controller full reconstruction");cancelled_controller=cancelled_controller.replace(old,new,1)
 need(len(cancelled_controller)==39277 and sha(cancelled_controller)=="dbf48e016f30a559af056ff08af8958c0cb82576cc638cca439310302417f2df"and derivation["cancelled_source_v3_intermediate"]["complete_text"].encode()==cancelled_controller and derivation["cancelled_source_v3_intermediate"]["edits_from_parent"]==57,"entire actual cancelled-v3 controller retained")
 need(cancelled_controller==read(B/"continuation-inputs/prepare-scope-masked-scatter1475-complete-source-v3.py",sha(cancelled_controller)),"old cancelled-v3 controller physical bytes unchanged")
 controller_inverse["cancelled_source_v3_intermediate"]=dict(bytes=len(cancelled_controller),sha256=sha(cancelled_controller),original_edits=57,actual_state="cancelled",exit_code=-9,cause="UNKNOWN",qualification_transferred=False)
`;
 edit("whole_cancelled_controller_intermediate",' controller_inverse["failed_source_v2_intermediate"]=dict(bytes=len(failed_controller),sha256=sha(failed_controller),original_edits=48,actual_SOURCE_status="FAILED1")\n',' controller_inverse["failed_source_v2_intermediate"]=dict(bytes=len(failed_controller),sha256=sha(failed_controller),original_edits=48,actual_SOURCE_status="FAILED1")\n'+cancelledController);
 const configure=`  BOUNDED=load(Q/"bounded_source_evidence.py",pins["bounded_source_evidence.py"],"masked161_bounded_source_evidence")
  BOUNDED.configure(O,READS);BOUNDED.phase("all-source-files-installed")
  bounded_controls=load(Q/"bounded_evidence_controls.py",pins["bounded_evidence_controls.py"],"masked161_bounded_evidence_controls")
  bounded_control_report=bounded_controls.run(read(Q/"bounded_source_evidence.py",pins["bounded_source_evidence.py"]),Q/"bounded_source_evidence.py",O/"bounded-evidence-controls")
  need(bounded_control_report["positive_cases"]==27 and bounded_control_report["refused_cases"]==21 and bounded_control_report["semantic_serialization_mutants"]==6 and bounded_control_report["all_original_json_options"]is True and bounded_control_report["whole_parent_fragment_bytes_preserved"]is True,"independent complete canonical I/O controls; no original control replaced")
  read(O/"bounded-evidence-controls/report.json",sha((json.dumps(bounded_control_report,sort_keys=True,indent=2,allow_nan=False)+"\\n").encode()))
  BOUNDED.phase("canonical-io-controls-complete",release=True)
  cancelled_custody=cancelled_v3_custody(pins)
  BOUNDED.phase("cancelled-v3-original63-custody-complete",release=True)
`;
 edit("load_bounded_IO_and_additional_byte_controls_before_original_gates","  source_inverses=local_derivations(pins,original1467_controller)\n",configure+"  source_inverses=local_derivations(pins,original1467_controller)\n  BOUNDED.phase(\"complete-source-module-inverses\")\n");
 edit("phase_complete_parent_proofs_before_candidate",'  inputs={Q/name:read(Q/name,pin)for name,pin in pins.items()};inputs[p.PARENT]=parent1467\n','  BOUNDED.phase("complete-original-ancestor-proofs",release=True)\n  inputs={Q/name:read(Q/name,pin)for name,pin in pins.items()};inputs[p.PARENT]=parent1467\n');
 edit("phase_original1445_begin",'  inherited_report=inherited_controls.run(common1445,','  BOUNDED.phase("before-original1445-controls")\n  inherited_report=inherited_controls.run(common1445,');
 edit("phase_original1445_and_parser",'  parsed=build.parse_source(candidate);need(parsed["functions"]==1475,"entire original strict parser")\n','  BOUNDED.phase("before-full-parser-partition",release=True)\n  parsed=build.parse_source(candidate);need(parsed["functions"]==1475,"entire original strict parser")\n');
 edit("release_partition_verification_replicas_after_last_use",'  need(checked==candidate and len(checked_units)==len(units)and summary["complete_core_bodies_matched"]==1475,"fixed parser/import-signature/unit coverage")\n','  need(checked==candidate and len(checked_units)==len(units)and summary["complete_core_bodies_matched"]==1475,"fixed parser/import-signature/unit coverage")\n  del checked,checked_units\n  BOUNDED.phase("complete-parser-partition",release=True)\n');
 edit("release_original1457_baseline_after_complete_publication",'  dump(O/"original1457-complete-baseline-parser-diagnostic.json",dict(encoding="typed-python-diagnostic.v1",whole_roundtrip=True,diagnostic=old_baseline))\n','  dump(O/"original1457-complete-baseline-parser-diagnostic.json",dict(encoding="typed-python-diagnostic.v1",whole_roundtrip=True,diagnostic=old_baseline))\n  del parsed_parent,old_baseline\n  BOUNDED.phase("original1457-baseline-published",release=True)\n');
 edit("preserve_complete1457_duplicate_then_release_report",'  dump(O/"original1457-source-controls.json",original_control_report)\n','  original_control_fragment=BOUNDED.copy_report(O/"original1457-source-controls.json",O/"original1457-controls/report.json",original_control_report)\n  del original_control_report\n  BOUNDED.phase("original1457-controls-published-and-released",release=True)\n');
 edit("release_original1467_baseline_after_complete_publication",'  dump(O/"original1467-complete-baseline-parser-diagnostic.json",dict(encoding="typed-python-diagnostic.v1",whole_roundtrip=True,diagnostic=parent1467_baseline))\n','  dump(O/"original1467-complete-baseline-parser-diagnostic.json",dict(encoding="typed-python-diagnostic.v1",whole_roundtrip=True,diagnostic=parent1467_baseline))\n  del parsed1467,parent1467_baseline\n  BOUNDED.phase("original1467-baseline-published",release=True)\n');
 edit("preserve_complete1467_duplicate_then_release_report",'  dump(O/"original1467-source-controls.json",original1467_control_report)\n','  original1467_control_fragment=BOUNDED.copy_report(O/"original1467-source-controls.json",O/"original1467-controls/report.json",original1467_control_report)\n  del original1467_control_report\n  BOUNDED.phase("original1467-controls-published-and-released",release=True)\n');
 edit("release_own_full_baseline_after_complete_publication",'  dump(O/"complete-baseline-parser-diagnostic.json",dict(encoding="typed-python-diagnostic.v1",whole_roundtrip=True,diagnostic=baseline_diagnostic))\n','  dump(O/"complete-baseline-parser-diagnostic.json",dict(encoding="typed-python-diagnostic.v1",whole_roundtrip=True,diagnostic=baseline_diagnostic))\n  del parsed,baseline_diagnostic\n  BOUNDED.phase("own-baseline-published",release=True)\n');
 edit("preserve_complete_own48_duplicate_then_release_report",'  dump(O/"source-controls.json",control_report);dump(O/"complete-source-module-inverses.json",source_inverses)\n','  BOUNDED.copy_report(O/"source-controls.json",O/"controls/report.json",control_report)\n  del control_report\n  BOUNDED.phase("own48-controls-published-and-released",release=True)\n  dump(O/"complete-source-module-inverses.json",source_inverses)\n');
 edit("phase_final_contract_and_public_source_verifier",'  proof=p.verify_source(candidate,read);need(p.recover_parent(candidate,read)==parent1467,"public complete source verifier after final immutable contract")\n','  BOUNDED.phase("before-public-source-proof",release=True)\n  proof=p.verify_source(candidate,read);need(p.recover_parent(candidate,read)==parent1467,"public complete source verifier after final immutable contract")\n');
 const oldparent='  dump(O/"parent-proof.json",dict(parent_contract=parent1467_contract,parent_proof=parent1467_proof,whole_parent_inverse_sha256=sha(parent1467),actual_original1467_source_controls=original1467_control_report,actual_original1457_source_controls=original_control_report,actual_original1445_source_controls=inherited_report,all_old_qualifications_transferred=False))\n';
 const newparent='  BOUNDED.phase("before-complete-parent-proof-publication",release=True)\n  BOUNDED.dump_object(O/"parent-proof.json",dict(parent_contract=parent1467_contract,parent_proof=parent1467_proof,whole_parent_inverse_sha256=sha(parent1467),actual_original1467_source_controls=original1467_control_fragment,actual_original1457_source_controls=original_control_fragment,actual_original1445_source_controls=inherited_report,all_old_qualifications_transferred=False))\n  del original1467_control_fragment,original_control_fragment\n  BOUNDED.phase("after-complete-parent-proof-publication",release=True)\n';
 edit("all_parent_proof_fields_and_full_reports_canonical_embedded",oldparent,newparent);
 edit("whole_input_recheck_streams_all_bytes_without_large_allocations",'  for spelling,row in list(READS.items()):need(len(read(spelling,row["sha256"]))==row["bytes"],"all physical inputs unchanged")\n','  BOUNDED.phase("before-complete-physical-input-recheck",release=True)\n  for spelling,row in list(READS.items()):BOUNDED.recheck(spelling,row)\n');
 for(const n of ["source-controls.json","original1467-source-controls.json","original1457-source-controls.json"])edit("complete_streamed_final_hash_"+n,'sha(read(O/"'+n+'"))','BOUNDED.digest(O/"'+n+'")');
 edit("separate_full_IO_evidence_not_original_control_denominators",'  dump(O/"report.json",result);print(json.dumps(result,sort_keys=True,allow_nan=False),flush=True)\n','  result.update(bounded_source_evidence=BOUNDED.evidence_summary(),bounded_canonical_IO_controls=bounded_control_report,cancelled_v3_original_source_custody=cancelled_custody,all_original_controls_modules_unchanged=True,all_original127_complete_diagnostics_retained=True,all_original_aggregate_duplicate_files_retained=True,complete_parent_report_contents_retained=True)\n  dump(O/"report.json",result);print(json.dumps(result,sort_keys=True,allow_nan=False),flush=True)\n');
 let reverse=controller;for(const e of edits.slice().reverse()){if(reverse.split(e.after).length!==2)throw Error("v4 reverse "+e.label);reverse=reverse.replace(e.after,e.before);}if(reverse!==v3.controller)throw Error("whole v3 inverse");
 const d=clone(v3.controllerDerivation);d.edits=d.edits.concat(edits);d.derived=H.pin(controller);d.derived_complete_text=controller;d.bounded_evidence_revision_edits=edits;d.cancelled_source_v3_intermediate={...H.pin(v3.controller),complete_text:v3.controller,edits_from_parent:57,actual_job:"1a26de3705a-10ced-11a01",actual_state:"cancelled",exit_code:-9,cause:"UNKNOWN"};
 let forward=d.original_complete_text;for(const e of d.edits){if(e.count!==1||forward.split(e.before).length!==2)throw Error("whole ancestor forward "+e.label);forward=forward.replace(e.before,e.after);}if(forward!==controller)throw Error("ancestor forward endpoint");
 reverse=controller;for(const e of d.edits.slice().reverse()){if(reverse.split(e.after).length!==2)throw Error("whole ancestor reverse "+e.label);reverse=reverse.replace(e.after,e.before);}if(reverse!==d.original_complete_text)throw Error("ancestor reverse endpoint");
 const dText=J(d);
 const req=clone(v3.intent.request);req.args[3]=controllerPath;req.idempotency_key="scope-masked-scatter1475-complete-source-v4";
 const requestEdits=[{path:["args",3],before:v3.intent.request.args[3],after:controllerPath},{path:["idempotency_key"],before:v3.intent.request.idempotency_key,after:req.idempotency_key}];
 let reqBack=clone(req);reqBack.args[3]=v3.intent.request.args[3];reqBack.idempotency_key=v3.intent.request.idempotency_key;if(JSON.stringify(reqBack)!==JSON.stringify(v3.intent.request))throw Error("whole actual request inverse");
 const inputTexts={[controllerPath]:controller,[dPath]:dText,[payloadPath]:payloadText};
 const intent={schema:"heptatorch.masked-scatter1475.complete-source-exact-intent.v4",status:"AWAITING_ROOT_EXACT_REVIEW_NO_MATERIALIZATION_OR_H_DISPATCH",scope:"SOURCE_PARSER_SSA_PARTITION_ONLY_WITH_BOUNDED_EVIDENCE_IO",request:req,session_timeout_seconds:120,complete_input_files:Object.entries(inputTexts).map(([path,text])=>({path,...H.pin(text),mode:384,expected_version:"absent"})),exact_actual_predecessor_request:{job_id:"1a26de3705a-10ced-11a01",state:"cancelled",exit_code:-9,cause:"UNKNOWN",authority:H.pin(load("scope-ms161-source-v3-failure-authority-text")),actual_authority_capsule_git:"832a0ac5b9cf6e2f608eacd6193f241610bbe44f",request:v3.intent.request,changes:requestEdits,whole_inverse_equal:true},source_candidate:m.candidatePin,unchanged_denominators:{own_variants:48,own_refusals:96,inherited1467:[36,72],inherited1457:[40,80],inherited1445:[20,40],complete_parser_diagnostics:127},extra_IO_controls_scope:"27 canonical byte values + empty composite + single capture, 21 refusal fixtures and6 actual helper mutations only; not replacement HIA/source variant counts",changes_only:"independent namespace; bounded canonical evidence publication and whole streaming rechecks; explicit last-use release; phase/resource observations; all original control modules and HIA unchanged",no_resource_limits_changed:true,prohibited:{Torch:true,reference:true,compiler:true,native_product:true,Git_ref_mutation:true,default_runtime:true,automatic_new_retry_key:true},authorization_required_before_materialization_and_launch:true};
 const intentText=J(intent);inputTexts[intentPath]=intentText;
 store("scope-ms161-v4-controller-work",{payload,payloadText,payloadPin,controller,controllerEdits:edits,controllerDerivation:d,controllerDerivationText:dText,intent,intentText,inputTexts});
 return{files:payload.files.length,payload:payloadPin,controller:H.pin(controller),controller_new_edits:edits.length,total_ancestor_edits:d.edits.length,derivation:H.pin(dText),intent:H.pin(intentText),complete_parent_request_inverse:true};
}