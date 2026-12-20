function reviewOriginal35ReceiptV5Delta(base,input,U,gitBlob){
 "use strict";
 const checks=[],read=[];const id=r=>U.identity(r);
 const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
 const eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const need=(ok,label,observed)=>{checks.push({label,passed:!!ok,observed});if(!ok){const e=new Error("original35 receipt v5 peer: "+label);e.complete_failure={checks,complete_read_roster:read};throw e;}};
 const map={};
 for(const x of base.complete_inputs){const p={blob_sha:gitBlob(x.raw),...id(x.raw)};need(eq(p,x.pin),"complete prior-stage input "+x.role,p);map[x.role]=x.raw;}
 const current={};for(const x of input.complete_inputs){const p={blob_sha:gitBlob(x.raw),...id(x.raw)};need(eq(p,x.pin)&&!Object.prototype.hasOwnProperty.call(current,x.role),"complete unique current input "+x.role,p);current[x.role]=x.raw;read.push({role:x.role,...p});}
 need(input.schema==="heptatorch.main3908.original35.receipt-v5-peer-input.v1","exact new review input schema",input.schema);
 const source=current.reader_v5,old=map.new_source_receipts,root=JSON.parse(current.Root_admission),sem=JSON.parse(map.Generator64_complete_semantics),template=JSON.parse(current.Generator64_template),byteReady=JSON.parse(current.original_byte_Ready),roster=JSON.parse(current.original_byte_roster);
 const Q=template.qualification,E=template.semantic_evidence,bundle=JSON.parse(current.reader_derivation_bundle),correction=JSON.parse(current.reader_shape_correction);
 const occurrence=(s,text,label)=>{const at=s.indexOf(text);need(at>=0&&s.indexOf(text,at+text.length)<0,label,{text,character_offset:at});};
 function replay(ledger,label,extra=[]){
  let raw=ledger.complete_before;need(typeof raw==="string"&&typeof ledger.complete_after==="string","complete derivation endpoints "+label,{before:id(raw),after:id(ledger.complete_after)});
  const edits=[...ledger.complete_edits,...extra],out=[];
  for(let i=0;i<edits.length;i++){const e=edits[i],a=e.character_offset;need(Number.isSafeInteger(a)&&a>=0&&raw.slice(a,a+e.before.length)===e.before,label+" exact before "+i,{at:a,before_bytes:id(e.before).bytes,after_bytes:id(e.after).bytes});if(e.complete_input)need(eq(id(raw),e.complete_input),label+" full input identity "+i,id(raw));const prev=raw;raw=raw.slice(0,a)+e.after+raw.slice(a+e.before.length);need(raw.slice(0,a)+e.before+raw.slice(a+e.after.length)===prev,label+" single whole inverse "+i,id(raw));if(e.complete_output)need(eq(id(raw),e.complete_output),label+" full output identity "+i,id(raw));out.push({ordinal:i,character_offset:a,before:id(e.before),after:id(e.after),complete_input:id(prev),complete_output:id(raw)});}
  need(raw===ledger.complete_after,label+" complete forward",id(raw));
  for(let i=edits.length-1;i>=0;i--){const e=edits[i],a=e.character_offset;need(raw.slice(a,a+e.after.length)===e.after,label+" reverse after span "+i,a);raw=raw.slice(0,a)+e.before+raw.slice(a+e.after.length);}
  need(raw===ledger.complete_before,label+" whole reverse",id(raw));return out;
 }
 const first=replay(bundle.initial,"initial consumer",bundle.initial.additional_edits??[]);
 const next=replay(bundle.root_and_complete_text,"Root and raw-source serialization");
 const final=replay(correction,"fixed Root and qualification field shapes");
 need(bundle.initial.complete_after===old&&bundle.root_and_complete_text.complete_before===old,"entire v3 reviewed source is real intermediate",id(old));
 need(bundle.root_and_complete_text.complete_after===correction.complete_before&&correction.complete_after===source,"complete v3→invalid v4→corrected v5 chain",id(source));
 need(eq(bundle.final,{blob_sha:gitBlob(source),...id(source)}),"bundle final is exact new source",{blob_sha:gitBlob(source),...id(source)});
 need(eq(bundle.shape_correction,{blob_sha:gitBlob(current.reader_shape_correction),...id(current.reader_shape_correction)}),"bundle freezes the entire three-edit correction",{blob_sha:gitBlob(current.reader_shape_correction),...id(current.reader_shape_correction)});
 need(correction.runtime_attempted===false&&correction.native_or_Torch_executed===false&&bundle.Python_executed===false,"shape corrections are explicitly pre-execution source corrections",{runtime_attempted:correction.runtime_attempted,Python_executed:bundle.Python_executed});
 const at=old.indexOf("\ndef admit_Generator64("),newAt=source.indexOf("\ndef admit_Generator64(");
 need(at===newAt&&source.slice(0,newAt)===old.slice(0,at),"entire original402 reader and helpers remain unchanged",id(old.slice(0,at)));
 need(root.schema==="heptatorch.main3908.generator64.root-actual-source-admission.v1"&&root.status==="PASS_ROOT_REPLAY_ACTUAL_GENERATOR64_SOURCE_PREREQUISITE_ONLY","actual Root admission schema/status",{schema:root.schema,status:root.status});
 need(eq(E.root_admission,{path:"reports/main3908_generator_probe64_v1/actual-50569940649-v1/independent-source-semantics-v1/root-admission.json",blob_sha:gitBlob(current.Root_admission),...id(current.Root_admission)}),"complete actual Root proof pin",E.root_admission);
 need(E.publication==="1c841c659a2c95dd944c1e2703ce4dea126af606"&&template.complete_independent_semantic_publication===E.publication,"Root proof is published at fixed real commit",E.publication);
 need(root.source_publication===Q.source_publication&&root.original_run===Q.source_run_id&&root.original_job===Q.source_job_id&&root.workflow_id===sem.workflow&&root.attempt===sem.attempt,"all actual root/source/qualification tuple fields use their real names",{source:Q.source_publication,run:Q.source_run_id,job:Q.source_job_id,workflow:root.workflow_id,attempt:root.attempt});
 need(root.entire_result_byte_equal===true&&root.native_activation_performed===false,"Root admission is exact source-only replay",{byte_equal:root.entire_result_byte_equal,native_activation:root.native_activation_performed});
 const joined=sem.complete_original_reports.map(({name,blob_sha,bytes,sha256})=>({name,blob_sha,bytes,sha256}));
 need(eq(root.all11_reports_joined_to_Root_original_byte_reception,joined),"actual eleven-row Root join is a complete list",joined);
 need(eq(E.report,{path:"reports/main3908_generator_probe64_v1/actual-50569940649-v1/independent-source-semantics-v1/complete-result.json",blob_sha:gitBlob(map.Generator64_complete_semantics),...id(map.Generator64_complete_semantics)}),"fixed complete semantic report pin",E.report);
 need(E.required_schema===sem.schema&&E.required_status===sem.status,"actual semantic schema/status not invented",{schema:E.required_schema,status:E.required_status});
 need(Q.schema==="heptatorch.main3908.generator131.actual-probe64-source-input.v1"&&Q.native_qualified===false&&Q.publication===null,"new storage template remains unactivated until real publication",{schema:Q.schema,publication:Q.publication,native_qualified:Q.native_qualified});
 need(template.native_or_Torch_execution_enabled===false,"template does not enable native/Torch",template.native_or_Torch_execution_enabled);
 need(eq(Object.keys(Q.complete_original_files).sort(),joined.map(x=>x.name).sort())&&Object.keys(Q.complete_original_files).length===11,"exact11 complete original report names",Object.keys(Q.complete_original_files));
 const published=new Map(roster.files.map(row=>[row.path,row]));
 const allPaths=new Set(),parts=[];let wholeBytes=0;
 for(const full of joined){
  const name=full.name,row=Q.complete_original_files[name],declared=template.complete_original_reports[name],original=byteReady.complete_original_reports[name];
  need(eq(declared,original),"entire original published report locator "+name,declared);
  need(eq({name,blob_sha:declared.blob_sha,bytes:declared.bytes,sha256:declared.sha256},full),"same original whole bytes as independent semantic report "+name,full);
  need(eq(row.identity,{bytes:full.bytes,sha256:full.sha256})&&row.identity.bytes<=16*1048576,"whole source consumer identity and original16MiB bound "+name,row.identity);
  need(Array.isArray(row.parts)&&row.parts.length>0,"nonempty ordered report parts "+name,row.parts.length);
  let offset=0;for(let i=0;i<row.parts.length;i++){const p=row.parts[i];need(p.index===i&&p.byte_offset===offset&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&p.bytes<=900000&&!allPaths.has(p.path)&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256),"declared contiguous bounded immutable part "+name+"/"+i,{...p});need(p.path&&!p.path.startsWith("/")&&!p.path.includes("\\")&&p.path.split("/").every(x=>x&&x!=="."&&x!==".."),"canonical relative original part path "+name+"/"+i,p.path);allPaths.add(p.path);offset+=p.bytes;parts.push({name,...p});}
  need(offset===row.identity.bytes,"declared part extent equals complete report "+name,offset);wholeBytes+=offset;
  if(row.parts.length===1){const p=row.parts[0];need(eq({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256},original)&&eq(published.get(p.path),original),"small report directly reuses published complete original "+name,p.path);}
  else need((name==="original-source.json"||name==="qualification-plan.json")&&row.parts.length===8,"only two original big reports use eight explicit storage pieces",name);
 }
 need(parts.length===25&&wholeBytes===14349252&&wholeBytes<=64*1048576,"all25 declared parts represent exactly11/14349252 under64MiB",{parts:parts.length,whole_bytes:wholeBytes});
 for(const [role,p] of Object.entries(Q.official_files)){const oldRole=role==="whole_log"?"log":role;need(eq({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256},byteReady.complete_original_official[oldRole]),"complete original official identity "+role,p);need(eq(published.get(p.path),p),"original published official path "+role,p.path);}
 const requiredText=[
  ['root["original_run"] == qualification["source_run_id"]',"real run field join"],
  ['root["original_job"] == qualification["source_job_id"]',"real job field join"],
  ['root["all11_reports_joined_to_Root_original_byte_reception"] ==\n             [{key:row[key] for key in ("name", "blob_sha", "bytes", "sha256")}\n              for row in semantic["complete_original_reports"]]',"all11 whole root rows compared"],
  ['joint = result["joint_source"]',"complete original rawjoint selected"],
  ['type(joint) is bytes and identity(joint) == semantic["complete_joint_source"]',"rawjoint whole identity before representation change"],
  ['joint_text = joint.decode("utf-8", "strict")',"explicit strict whole UTF8 representation"],
  ['joint_text.encode("utf-8", "strict") == joint',"entire reencoding exactbyteguard"],
  ['serialized = dict(result)',"shallow output copy does not mutate original consumer object"],
  ['serialized["joint_source"] = joint_text',"only rawjoint outputfield converted"],
  ['"original_identity":identity(joint)',"original raw identity remains with complete text"],
  ['"complete_reencoding_byte_equal":True',"byte-equal representation explicitly recorded"]
 ];
 for(const [text,label] of requiredText)occurrence(source,text,label);
 const oldActivation=map.activation_generator,newActivation=current.activation_v2;
 const insertion='pin(S.root_admission,"Generator64 complete Root replay receipt");\n  need(S.publication==="1c841c659a2c95dd944c1e2703ce4dea126af606",\n       "actual published Generator64 source semantics");\n  ';
 const insertionAt=newActivation.indexOf(insertion);
 need(insertionAt>=0&&newActivation.slice(0,insertionAt)+newActivation.slice(insertionAt+insertion.length)===oldActivation,"sole192byte generator addition and complete inverse",{offset:insertionAt,added_bytes:id(insertion).bytes});
 const derive=new Function(newActivation+"; return deriveOriginal35ReceiptActivation;")();
 const pending=derive(JSON.parse(map.activation_input),id,gitBlob),pendingRaw=JSON.stringify(pending,null,2)+"\n";
 need(pendingRaw===map.activation_pending,"new generator actualpending output remains exactly original1100bytes",id(pendingRaw));
 return {schema:"heptatorch.main3908.original35.receipt-v5-independent-source-delta-review.v1",status:"PASS_FINITE_V5_RECEIPT_ROOT_AND_JSON_INTERFACES_ONLY",complete_read_roster:read,check_count:checks.length,checks,complete_edit_replay:{initial:first,Root_and_serialization:next,shape_correction:final},complete_original_reports_and_declared_parts:parts,complete_root11_join:joined,
  boundaries:{Python_executed:false,native_executed:false,Torch_executed:false,archive_decoded:false,original_job_log_read:false,original_report_payloads_reread:false,big_report_storage_parts_reread:false,only_storage_metadata_reviewed:true,actual402_report_received:false,actual_storage_publication_pending:true,active_two_JSON_outputs_generated:false,latest_native_entry_reviewed:false},
  resolved_source_interface_observation:"The original raw joint_source remains bytes for common/preparation; only a copied receipt result carries full strict UTF-8 text with original whole identity and exact reencoding guard. Actual CPython execution remains pending."};
}
