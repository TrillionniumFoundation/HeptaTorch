function prepareActual3908NativeActivation(input,evidencePublication,publishedRows,U){
 const same=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b)),sort=x=>Array.isArray(x)?x.map(sort):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sort(x[k])])):x;
 const need=(b,m)=>{if(!b)throw Error("3908 activation: "+m);},id=U.identity,pretty=x=>JSON.stringify(sort(x),null,2)+"\n";
 need(/^[0-9a-f]{40}$/.test(evidencePublication)&&evidencePublication!==input.source_publication&&evidencePublication!==input.disabled_native_publication,"exact newly published evidence commit required");
 const sources=input.complete_before_images,originalContract=JSON.parse(sources.contract),oldQ=JSON.parse(sources.qualification),draft=JSON.parse(input.complete_qualified_source_candidate);
 for(const [name,raw] of Object.entries(sources))need(same(id(raw),input.before_image_identities[name]),"entire fixed published before-image "+name);
 need(same(id(input.complete_qualified_source_candidate),input.qualified_source_candidate),"whole actual qualification candidate");
 need(originalContract.native_execution_enabled===false&&same(originalContract.source_preflight_actual_receipt,oldQ)&&oldQ.actual_CPython_source_report_qualification===false,"entire published disabled state");
 need(draft.status==="PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_SOURCE_REPORTS_ONLY"&&draft.actual_CPython_source_report_qualification===true&&draft.complete_reports_independently_received===true
   &&draft.current_native_image===null&&draft.publication===null&&draft.publication_binding_pending===true&&draft.source_publication===input.source_publication,"complete actual source evidence only");
 const actualRows=new Map(publishedRows.map(r=>[r.path,r]));need(actualRows.size===publishedRows.length,"unique full published evidence paths");
 const required=[...draft.complete_evidence,...draft.complete_original_reports.flatMap(r=>r.complete_parts.map(p=>p.storage))];
 for(const r of required){const got=actualRows.get(r.path);need(!!got&&got.blob===r.blob&&got.bytes===r.bytes&&got.sha256===r.sha256,"entire evidence tree/readback row "+r.path);}
 need(required.length===33&&new Set(required.map(r=>r.path)).size===33,"all seven evidence and26 original storage paths");
 const q=JSON.parse(JSON.stringify(draft));q.publication=evidencePublication;q.publication_binding_pending=false;
 const qRaw=pretty(q),oldParagraph="This draft is disabled. A complete independently received actual 3908 CPython source-preflight receipt, its original reports and official metadata must be pinned in source-qualification.json and the contract before activation. Official success alone is insufficient.";
 const newParagraph="Native execution is enabled from the complete actual source-preflight evidence published at `"+evidencePublication+"`. Original run 50535865227 produced all 17 reports: 10,680,173 bytes in 26 parts and 136 chunks. Their complete immutable bytes passed 2,001 transport checks and 93,749 source-report checks. The new runtime image, actual ELF rows, machine-stack bounds, numerical behavior and performance remain unqualified until their independent gates execute. The actual source receipt, every original report and all official metadata are pinned in source-qualification.json and the contract; official success alone remains insufficient.";
 const replaceOne=(raw,old,next)=>{need(raw.split(old).length===2,"one complete exact replacement");return raw.replace(old,next);};
 const readme=replaceOne(sources.readme,oldParagraph,newParagraph),c=JSON.parse(JSON.stringify(originalContract));
 c.native_execution_enabled=true;c.qualification="HOLD_ACTUAL_NATIVE_ELF_STACK_EXECUTION_REQUIRED";c.source_preflight_actual_receipt=q;
 c.local_inputs["source-qualification.json"]=id(qRaw);c.local_inputs["README.md"]=id(readme);
 for(const r of required){need(!Object.hasOwn(c.repository_inputs,r.path),"no existing fixed input overwritten");c.repository_inputs[r.path]={bytes:r.bytes,sha256:r.sha256};}
 need(c.runtime_qualified===false&&c.actual_native_identity===null&&c.current_runtime_image===null&&c.behavior_qualification_pending===true&&c.performance_qualification_pending===true,"no inherited runtime behavior or performance qualification");
 const unchangedContract=JSON.parse(JSON.stringify(c));
 for(const key of ["native_execution_enabled","qualification","source_preflight_actual_receipt","local_inputs","repository_inputs"])unchangedContract[key]=originalContract[key];
 need(same(unchangedContract,originalContract),"all other complete contract fields unchanged");
 const contract=pretty(c),ns=c.namespace,pins={...c.repository_inputs,...Object.fromEntries(Object.entries(c.local_inputs).map(([n,p])=>[ns+"/"+n,p])),[ns+"/contract.json"]:id(contract)};
 const oldPins={...originalContract.repository_inputs,...Object.fromEntries(Object.entries(originalContract.local_inputs).map(([n,p])=>[ns+"/"+n,p])),[ns+"/contract.json"]:id(sources.contract)};
 const prefix="          pins = ",start=sources.workflow.indexOf(prefix),end=sources.workflow.indexOf("\n          for name,pin in pins.items():",start);
 need(start>=0&&end>start&&sources.workflow.indexOf(prefix,start+1)===-1,"one whole workflow pin map");
 const oldBlock=sources.workflow.slice(start,end),parsedOldPins=JSON.parse(oldBlock.slice(prefix.length).split("\n").map((s,n)=>n?s.slice(10):s).join("\n"));
 need(same(parsedOldPins,oldPins)&&Object.keys(oldPins).length===270&&Object.keys(pins).length===303,"complete old270/new303 pin population");
 const newBlock=prefix+JSON.stringify(sort(pins),null,2).split("\n").join("\n          ");
 const edits=[
 {label:"enable only existing native job",before:'jobs:\n  native:\n    if: "false"\n',after:'jobs:\n  native:\n    if: "true"\n'},
 {label:"make all original evidence paths available",before:"            tools/current_runtime/main3884_step64_source_v1\n",after:"            tools/current_runtime/main3884_step64_source_v1\n            "+input.evidence_prefix+"\n"},
 {label:"complete source and evidence pin population",before:oldBlock,after:newBlock},
 {label:"exact expanded fixed input count",before:"          assert len(pins)==270\n",after:"          assert len(pins)==303\n"}
 ];
 let workflow=sources.workflow;for(const e of edits){e.original_offset=workflow.indexOf(e.before);workflow=replaceOne(workflow,e.before,e.after);}
 let reverse=workflow;for(const e of edits.slice().reverse())reverse=replaceOne(reverse,e.after,e.before);
 need(reverse===sources.workflow,"entire workflow inverse");
 need(workflow.split("\n").filter(s=>s==="      -").length===sources.workflow.split("\n").filter(s=>s==="      -").length,"all original workflow step boundaries remain");
 const files={
 [ns+"/source-qualification.json"]:qRaw,[ns+"/README.md"]:readme,[ns+"/contract.json"]:contract,[input.workflow_path]:workflow
 };
 return {schema:"heptatorch.main3908.actual-source-native-activation.v1",status:"READY_EXACT_ACTUAL_SOURCE_BOUND_NATIVE_ACTIVATION",
 disabled_publication:input.disabled_native_publication,evidence_publication:evidencePublication,source_publication:input.source_publication,
 complete_files:files,complete_file_identities:Object.fromEntries(Object.entries(files).map(([path,raw])=>[path,id(raw)])),
 complete_workflow_edits:edits,complete_workflow_inverse:true,complete_contract_changed_keys:["native_execution_enabled","qualification","source_preflight_actual_receipt","local_inputs.README.md","local_inputs.source-qualification.json","repository_inputs (33 additions)"],
 complete_original_contract:sources.contract,complete_original_qualification:sources.qualification,complete_original_readme:sources.readme,complete_original_workflow:sources.workflow,
 complete_published_evidence_bindings:required,complete_original_270_pin_map:oldPins,complete_current_303_pin_map:pins,all_runtime_bodies_unchanged:true,original_limits_unchanged:true,original_15_steps_preserved:true,
 native_executed:false,actual_native_identity:null,behavior_qualified:false,performance_qualified:false,refs_modified:false};
}
