function assembleSaved6ManifestReceiver(input, U) {
  function need(v,m){ if(!v)throw Error("Saved6 manifest source assembly: "+m); }
  function same(a,b){ return JSON.stringify(a)===JSON.stringify(b); }
  function exact(raw,pin,label){ need(typeof raw==="string"&&same(U.identity(raw),pin),label); }
  exact(input.complete_basis_driver,input.basis_driver_identity,"complete previously frozen diagnostic driver");
  exact(input.complete_XZ_reader,input.XZ_reader_identity,"complete unchanged XZ/PAX reader");
  exact(input.complete_ZIP_reader,input.ZIP_reader_identity,"complete unchanged ZIP receiver");
  exact(input.complete_download,input.download_identity,"complete unchanged authenticated downloader/codec");
  const source = input.complete_source_inputs;
  const official = Object.fromEntries(["run","jobs","artifacts"].map(k=>[k,JSON.parse(input.complete_official[k])]));
  const app = JSON.parse(source["original-application-contract.json"]);
  const workflow = JSON.parse(source["original-workflow.json"]);
  const steps = workflow.jobs.native.steps;
  need(steps.length===21 && steps[5].name==="Verify all complete current22 Saved6 application inputs and original custody sources","exact original21-step workflow");
  const match=steps[5].run.match(/^expected = (\{[^\n]+\})$/m);
  need(match,"complete original workflow application pin literal");
  const workflowPins=JSON.parse(match[1]);
  need(Object.keys(workflowPins).length===30,"original30 application/common pins");
  const staged={};
  for(const [name,pin]of Object.entries(app.original_stage_inputs))staged["staged-repository/"+name]=pin;
  for(const [name,pin]of Object.entries(workflowPins))staged["staged-repository/"+name]=pin;
  need(Object.keys(staged).length===47 && Object.keys(app.original_stage_inputs).length===17
       && Object.keys(app.local_inputs).length===28,"complete47 staged-source roles");
  for(const [name,pin]of Object.entries(app.local_inputs))
    need(same(workflowPins["tests/rankn_f32_dag22_saved6_native3445_v1/"+name],pin),"fixed whole local input "+name);
  const C=JSON.parse(JSON.stringify(input.complete_fixed_profile));
  need(same(C.expected_staged_inputs,staged),"full staged-source map is independently derived");
  need(C.run_id===50449630902&&C.job_id===155664561455&&C.artifact_id===17296064646
       &&C.run_head==="7dfa15c1b3d11448c3221cfacfe5c265e054f6a1"&&C.workflow_id===460075259,"unique actual run/job/artifact");
  need(C.mode==="COMPLETE_MANIFEST_AND_SELECTION_ONLY"&&C.qualification==="HOLD","explicit original report bytes still pending");
  need(C.original_file_count===63024&&C.original_file_bytes===3243132332
       &&C.manifest.bytes===32459489&&C.zip.bytes===707920463
       &&C.archive.bytes===703404032,"actual complete archive dimensions");
  need(same(C.original_source,app.source)&&same(C.original_Owner,app.required_Owner)
       &&same(C.original_planned_population,app.planned_population)
       &&same(C.original_reference_contract,app.reference)
       &&same(C.original_supervision,app.supervision_seconds),"all original population and numerical/execution limits unchanged");
  const originalBoolProfile=JSON.parse(input.complete_Bool_profile);
  for(const k of ["maximum_selected_file_count","maximum_original_member_bytes","maximum_selected_original_bytes",
                 "maximum_total_export_bytes","maximum_encoded_characters","maximum_part_bytes",
                 "maximum_original_stream_bytes","chunk_characters"])
    need(C.limits[k]===originalBoolProfile.limits[k],"unchanged report-selection/codec bound "+k);
  need(official.run.id===C.run_id&&official.run.head_sha===C.run_head&&official.run.status==="completed"
       &&official.run.conclusion==="success"&&official.run.workflow_id===C.workflow_id
       &&official.jobs.total_count===1&&official.jobs.jobs[0].id===C.job_id
       &&same(official.jobs.jobs[0].steps,C.complete_original_steps)
       &&same(official.artifacts,C.complete_fixed_artifacts),"entire original official source snapshots");
  need(official.artifacts.total_count===2&&official.artifacts.artifacts.length===2
       &&same(official.artifacts.artifacts.find(x=>x.id===C.artifact_id),C.complete_fixed_artifact),"separate original native/application artifacts preserved");
  const parts=input.complete_log_parts, index=JSON.parse(input.complete_log_index);
  need(parts.length===index.parts.length,"all original complete log parts");
  let log="";
  for(let i=0;i<parts.length;i++){exact(parts[i],{bytes:index.parts[i].bytes,sha256:index.parts[i].sha256},"whole log part "+i);log+=parts[i];}
  exact(log,C.original_complete_log,"entire original application job log once");
  need(log.includes("SAVED6_PREFIX3445_NATIVE22_ROOT: "+C.original_application_root)
       &&log.includes("SAVED6_PREFIX3445_NATIVE_ROOT: "+C.original_native_root),"original observed same-job directory roles");
  const contractRaw=JSON.stringify(C,null,2)+"\n",contractPin=U.identity(contractRaw);
  let current=input.complete_basis_driver;
  const ledger=[];
  function edit(label,before,after){
    need(before!==after&&current.split(before).length===2,"unique exact edit "+label);
    const at=current.indexOf(before), previous=current;
    current=previous.slice(0,at)+after+previous.slice(at+before.length);
    need(current.slice(0,at)+before+current.slice(at+after.length)===previous,"positional inverse "+label);
    ledger.push({label,offset:at,before,after,before_file:U.identity(previous),after_file:U.identity(current)});
  }
  function replaceFunction(name,after){
    const re=new RegExp("^def "+name+"\\(","m"),m=re.exec(current);
    need(m,"complete original function "+name);
    const next=/\n(?=def |if __name__)/g;next.lastIndex=m.index+1;
    const n=next.exec(current),end=n?n.index+1:current.length;
    const before=current.slice(m.index,end);
    edit("whole function "+name,before,after+"\n");
  }
  edit("whole module purpose",'"""Receive the exact successful Bool25 application reports; never execute archived code."""',
       '"""Receive the exact Saved6 native22 manifest and complete report-selection facts; no application execution."""');
  edit("receiving namespace",'NAMESPACE = "tools/bool25_application_archive_receive_v1"',
       'NAMESPACE = "tools/saved6_native22_application_manifest_receive_v1"');
  edit("whole contract identity",'CONTRACT_PIN = {"bytes":20414,"sha256":"85ebdedb3618477ed330515e8db2a3268a17e68d4572c7efba4a49e266bbb5c3"}',
       "CONTRACT_PIN = "+JSON.stringify(contractPin));
  edit("unambiguous manifest byte-stream prefix",'PREFIX = "bool25-application-report-receive/"',
       'PREFIX = "saved6-native22-application-manifest/"');
  edit("strict error namespace",'"fixed Bool25 application report receipt: "', '"fixed Saved6 native22 manifest receipt: "');
  replaceFunction("source_admission",input.complete_new_functions.source_admission);
  replaceFunction("metadata",input.complete_new_functions.metadata);
  replaceFunction("selection_diagnostic",input.complete_new_functions.selection_plan);
  replaceFunction("select",input.complete_new_functions.receive_manifest);
  replaceFunction("archive",input.complete_new_functions.export_manifest);
  replaceFunction("export",input.complete_new_functions.verify_sources);
  replaceFunction("main",input.complete_new_functions.main);
  need(!current.includes("def archive(")&&!current.includes("def export(")&&!current.includes("X.inflate_xz(")
       &&!current.includes("X.consume_tar("),"first receipt never decodes original XZ or executes archived contents");
  const unchanged=["identity","pairs","parse","stable","dump","write","module","official"];
  function definitions(raw){
    const starts=[...raw.matchAll(/^def ([A-Za-z_]\w*)\(/gm)];
    const result={};
    starts.forEach((m,i)=>{
      let end=i+1<starts.length?starts[i+1].index:raw.indexOf('\nif __name__',m.index);
      if(end<0)end=raw.length;
      result[m[1]]=raw.slice(m.index,end).trimEnd()+"\n";
    });return result;
  }
  const oldDefs=definitions(input.complete_basis_driver),newDefs=definitions(current);
  for(const name of unchanged)need(oldDefs[name]===newDefs[name],"whole original definition retained "+name);
  let inverse=current;
  for(const e of [...ledger].reverse()){
    need(same(U.identity(inverse),e.after_file)&&inverse.slice(e.offset,e.offset+e.after.length)===e.after,
         "full reverse source identity "+e.label);
    inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);
    need(same(U.identity(inverse),e.before_file),"full source reverse "+e.label);
  }
  need(inverse===input.complete_basis_driver,"all prior driver bytes restored");
  const NS="tools/saved6_native22_application_manifest_receive_v1",files={};
  files[NS+"/receive.py"]=current;
  files[NS+"/archive_xz.py"]=input.complete_XZ_reader;
  files[NS+"/original_zip_receiver.py"]=input.complete_ZIP_reader;
  files[NS+"/original_download.py"]=input.complete_download;
  files[NS+"/basis-driver.py"]=input.complete_basis_driver;
  files[NS+"/basis-bool-profile.json"]=input.complete_Bool_profile;
  files[NS+"/source-contract.json"]=contractRaw;
  for(const[name,raw]of Object.entries(source))files[NS+"/"+name]=raw;
  for(const[k,raw]of Object.entries(input.complete_official))files[NS+"/original-"+k+".json"]=raw;
  files[NS+"/original-log-index.json"]=input.complete_log_index;
  parts.forEach((raw,i)=>files[NS+"/original-job.part-"+i+".log"]=raw);
  files[NS+"/source-construction.json"]=JSON.stringify({
    schema:"heptatorch.saved6-native22.manifest-receive.source-construction.v1",
    status:"PASS_SOURCE_DERIVATION_ONLY",complete_basis_driver:input.basis_driver_identity,
    complete_candidate_driver:U.identity(current),complete_edits:ledger,
    unchanged_complete_functions:unchanged.map(name=>({name,identity:U.identity(oldDefs[name])})),
    complete_full_global_and_positional_inverse:true,
    complete_original_manifest_only:true,complete_original_application_reports_received:false,
    unchanged_XZ_reader:input.XZ_reader_identity,unchanged_ZIP_reader:input.ZIP_reader_identity,
    unchanged_download_and_codec:input.download_identity,
    compiler_executed:false,native_executed:false,Torch_executed:false,Python_executed:false,
    qualification:"HOLD"
  },null,2)+"\n";
  files[NS+"/README.md"]=input.complete_README;
  const sourceLock={
    schema:"heptatorch.saved6-native22.application-manifest-receive.source-lock.v1",
    files:Object.fromEntries(Object.keys(files).sort().map(name=>[name,U.identity(files[name])])),
    scope:"Receive the complete fixed ZIP/manifest and report selection only. Original XZ/TAR/application bytes and numerical qualification remain pending.",
    qualification:"HOLD"
  };
  const lockRaw=JSON.stringify(sourceLock,null,2)+"\n";
  files[NS+"/source-lock.json"]=lockRaw;
  const oldWF=JSON.parse(input.complete_original_receiving_workflow);
  need(oldWF.jobs.receive.steps.length===5,"complete original separate read-only workflow skeleton");
  const WF=JSON.parse(JSON.stringify(oldWF)),wfEdits=[];
  function wfEdit(path,value){
    let at=WF;for(const k of path.slice(0,-1))at=at[k];
    const key=path[path.length-1],before=at[key];
    need(!same(before,value),"real explicit workflow edit "+path.join("."));
    wfEdits.push({path,before,after:value});at[key]=value;
  }
  wfEdit(["name"],"Receive exact Saved6 native22 manifest and complete report selection without replay");
  wfEdit(["on","push","paths"],[NS+"/**",C.current_workflow]);
  wfEdit(["concurrency","group"],"hia-saved6-native22-manifest-receive-"+"$"+"{{ github.ref }}");
  wfEdit(["jobs","receive","steps",0,"name"],"Checkout only exact Saved6 native22 read-only manifest receipt sources");
  wfEdit(["jobs","receive","steps",0,"with","sparse-checkout"],NS+"\n");
  const guard=input.complete_workflow_entry_guard.replace("__COMPLETE_ENTRY_AND_LOCK_PINS__",JSON.stringify({
    [NS+"/receive.py"]:U.identity(current),[NS+"/source-lock.json"]:U.identity(lockRaw)}));
  need(!guard.includes("__COMPLETE_ENTRY_AND_LOCK_PINS__"),"entire executing entry and lock identity");
  wfEdit(["jobs","receive","steps",1,"run"],guard);
  wfEdit(["jobs","receive","steps",2,"name"],"Receive exact original ZIP and entire manifest; export complete bounded report-selection facts only");
  wfEdit(["jobs","receive","steps",2,"env"],{
    GH_TOKEN:"$"+"{{ github.token }}",
    SAVED6_MANIFEST_OUTPUT:"$"+"{{ runner.temp }}/hia-saved6-native22-manifest-receive",
    SAVED6_MANIFEST_CACHE:"$"+"{{ runner.temp }}/hia-saved6-native22-manifest-cache"});
  wfEdit(["jobs","receive","steps",2,"run"],"set -euo pipefail\nulimit -s 8192\npython3.12 -I -S -B "+NS+"/receive.py --source-lock-sha256 "+U.identity(lockRaw).sha256+' --output "$SAVED6_MANIFEST_OUTPUT" --cache "$SAVED6_MANIFEST_CACHE"\n');
  wfEdit(["jobs","receive","steps",3,"with","name"],"hia-saved6-native22-manifest-receive-"+"$"+"{{ github.run_id }}-"+"$"+"{{ github.run_attempt }}");
  wfEdit(["jobs","receive","steps",3,"with","path"],"$"+"{{ runner.temp }}/hia-saved6-native22-manifest-receive/");
  const oldPrint=oldWF.jobs.receive.steps[4].run;
  need(oldPrint.split("ORIGINAL94_REPORT_RECEIPT_ARTIFACT").length===2,"one old receipt identity label");
  wfEdit(["jobs","receive","steps",4,"run"],oldPrint.replace("ORIGINAL94_REPORT_RECEIPT_ARTIFACT","SAVED6_NATIVE22_MANIFEST_RECEIPT_ARTIFACT"));
  const inverseWF=JSON.parse(JSON.stringify(WF));
  for(const e of [...wfEdits].reverse()){
    let at=inverseWF;for(const k of e.path.slice(0,-1))at=at[k];
    const key=e.path[e.path.length-1];need(same(at[key],e.after),"complete workflow inverse field");
    at[key]=e.before;
  }
  need(same(inverseWF,oldWF),"entire old read-only workflow inverse");
  files[C.current_workflow]=JSON.stringify(WF,null,2)+"\n";
  return {
    schema:"heptatorch.saved6-native22.manifest-receive.source-assembly.v1",
    status:"PASS_SOURCE_ASSEMBLY_ONLY",complete_files:files,
    complete_driver_edits:ledger,complete_workflow_edits:wfEdits,complete_driver_source:U.identity(current),
    complete_contract:contractPin,complete_lock:U.identity(lockRaw),
    complete_workflow:U.identity(files[C.current_workflow]),
    staged_sources:47,original_application_pin_literal:30,
    original_source:C.original_source,original_Owner:C.original_Owner,
    original_artifact:C.artifact_id,complete_original_manifest:C.manifest,
    complete_original_application_reports_received:false,
    original_XZ_decoded:false,archived_code_executed:false,
    compiler_executed:false,native_executed:false,Torch_executed:false,Python_executed:false,
    qualification:"HOLD"
  };
}