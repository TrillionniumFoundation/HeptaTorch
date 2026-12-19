function reviewSaved6ManifestSource(input, result, U) {
  const checks=[];
  function need(value,label,evidence=null){
    checks.push({label,pass:value===true,evidence});
    if(value!==true)throw Error("Saved6 manifest source review: "+label);
  }
  function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
  function fact(raw){return U.identity(raw);}
  const NS="tools/saved6_native22_application_manifest_receive_v1",F=result.complete_files;
  const C=JSON.parse(F[NS+"/source-contract.json"]),L=JSON.parse(F[NS+"/source-lock.json"]);
  const W=JSON.parse(F[C.current_workflow]),oldW=JSON.parse(input.complete_original_receiving_workflow);
  const driver=F[NS+"/receive.py"],before=input.complete_basis_driver;
  need(Object.keys(F).length===32,"32 complete source/workflow/log files");
  need(Object.keys(L.files).length===30,"30 complete sources and original log parts locked before lock/workflow");
  for(const[name,pin]of Object.entries(L.files)){
    need(name in F,"entire locked input present "+name);
    need(same(fact(F[name]),pin),"whole exact locked bytes "+name,pin);
  }
  need(same(fact(driver),result.complete_driver_source),"whole generated entry identity");
  need(same(fact(F[NS+"/source-contract.json"]),result.complete_contract),"whole exact profile identity");
  need(same(fact(F[NS+"/source-lock.json"]),result.complete_lock),"whole exact source lock identity");
  need(same(fact(F[C.current_workflow]),result.complete_workflow),"whole exact current workflow identity");
  let forward=before;
  for(const e of result.complete_driver_edits){
    need(same(fact(forward),e.before_file),"complete edit predecessor "+e.label);
    need(forward.slice(e.offset,e.offset+e.before.length)===e.before,"exact complete source edit interval "+e.label);
    need(forward.split(e.before).length===2,"unique full source replacement "+e.label);
    forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);
    need(same(fact(forward),e.after_file),"complete edit result "+e.label);
  }
  need(forward===driver,"all12 source edits reconstruct exact whole entry");
  let positional=driver,global=driver;
  for(const e of [...result.complete_driver_edits].reverse()){
    need(positional.slice(e.offset,e.offset+e.after.length)===e.after,"whole positional inverse interval "+e.label);
    positional=positional.slice(0,e.offset)+e.before+positional.slice(e.offset+e.after.length);
    need(global.split(e.after).length===2,"unique complete global inverse "+e.label);
    global=global.replace(e.after,e.before);
    need(same(fact(positional),e.before_file)&&positional===global,"both whole source inverses "+e.label);
  }
  need(positional===before&&global===before,"complete original31696 diagnostic source restored");
  need(result.complete_driver_edits.length===12&&result.complete_workflow_edits.length===12,"explicit source/workflow edit populations");
  let WF=JSON.parse(JSON.stringify(oldW));
  for(const e of result.complete_workflow_edits){
    let at=WF;for(const k of e.path.slice(0,-1))at=at[k];
    const key=e.path[e.path.length-1];
    need(same(at[key],e.before),"whole previous workflow object "+e.path.join("."));
    at[key]=e.after;
  }
  need(same(WF,W),"complete original five-step workflow explicit derivation");
  for(const e of [...result.complete_workflow_edits].reverse()){
    let at=WF;for(const k of e.path.slice(0,-1))at=at[k];
    const key=e.path[e.path.length-1];
    need(same(at[key],e.after),"whole workflow reverse object "+e.path.join("."));
    at[key]=e.before;
  }
  need(same(WF,oldW),"complete original94 receiving workflow restored");
  need(same(W.permissions,{contents:"read",actions:"read"}),"read-only API permissions");
  need(W.jobs.receive.steps.length===5&&W.jobs.receive["timeout-minutes"]===90,"same five-step/90-minute receipt shell");
  need(W.jobs.receive.steps[0].uses===oldW.jobs.receive.steps[0].uses
       &&W.jobs.receive.steps[0].with["persist-credentials"]===false,"unchanged fixed checkout/no persisted credential");
  need(W.jobs.receive.steps[3].uses===oldW.jobs.receive.steps[3].uses
       &&W.jobs.receive.steps[3].if==="always()","unchanged fixed complete artifact preservation after failure");
  need(W.jobs.receive.steps[3].with["include-hidden-files"]===true
       &&W.jobs.receive.steps[3].with["if-no-files-found"]==="error"
       &&W.jobs.receive.steps[3].with["compression-level"]===6
       &&W.jobs.receive.steps[3].with["retention-days"]===30,"all original receiving artifact preservation flags");
  const guard=W.jobs.receive.steps[1].run.match(/^expected=(\{[^\n]+\})$/m);
  need(guard!==null,"whole literal entry+lock guard");
  const guardPins=JSON.parse(guard[1]);
  need(same(guardPins,{[NS+"/receive.py"]:fact(driver),[NS+"/source-lock.json"]:fact(F[NS+"/source-lock.json"])}),
       "actual executing entry and lock are both independently fixed");
  need(W.jobs.receive.steps[2].run.includes("--source-lock-sha256 "+fact(F[NS+"/source-lock.json"]).sha256),
       "CLI uses exact newly constructed source lock");
  need(W.jobs.receive.steps[2].run.includes(' --output "$SAVED6_MANIFEST_OUTPUT" --cache "$SAVED6_MANIFEST_CACHE"'),
       "separate actual output/cache CLI");
  need(Object.keys(W.jobs.receive.steps[2].env).join("|")==="GH_TOKEN|SAVED6_MANIFEST_OUTPUT|SAVED6_MANIFEST_CACHE",
       "only original API credential and two independent paths");
  need(W.on.push.paths[0]===NS+"/**"&&W.on.push.paths[1]===C.current_workflow,
       "one isolated new receiving namespace and workflow trigger");
  const B=JSON.parse(input.complete_Bool_profile);
  for(const key of ["maximum_selected_file_count","maximum_original_member_bytes","maximum_selected_original_bytes",
                    "maximum_total_export_bytes","maximum_encoded_characters","maximum_part_bytes",
                    "maximum_original_stream_bytes","chunk_characters"])
    need(C.limits[key]===B.limits[key],"old bound is recorded without silent increase "+key,{actual:C.limits[key],basis:B.limits[key]});
  need(C.mode==="COMPLETE_MANIFEST_AND_SELECTION_ONLY"&&C.qualification==="HOLD","manifest-only source mode cannot imply application qualification");
  need(C.original_file_count===63024&&C.original_file_bytes===3243132332
       &&C.manifest.bytes===32459489&&C.archive.bytes===703404032&&C.zip.bytes===707920463,
       "exact original dimensions bound to this artifact");
  const official=Object.fromEntries(["run","jobs","artifacts"].map(k=>[k,JSON.parse(F[NS+"/original-"+k+".json"])]));
  need(official.run.id===50449630902&&official.run.head_sha===C.run_head&&official.run.workflow_id===460075259
       &&official.run.status==="completed"&&official.run.conclusion==="success","entire original official run fixed independently");
  need(official.jobs.total_count===1&&official.jobs.jobs[0].id===155664561455
       &&same(official.jobs.jobs[0].steps,C.complete_original_steps),"whole exact original job and27 steps");
  need(C.complete_original_steps.length===27&&C.complete_original_steps.every(x=>x.status==="completed"&&x.conclusion==="success"),
       "all original step states retained as observations");
  need(same(official.artifacts,C.complete_fixed_artifacts)&&official.artifacts.total_count===2,
       "whole native+application artifact page retained");
  const a=official.artifacts.artifacts.find(x=>x.id===17296064646);
  need(same(a,C.complete_fixed_artifact)&&a.size_in_bytes===C.zip.bytes&&a.digest==="sha256:"+C.zip.sha256,
       "selected application artifact never confused with original native artifact");
  const ix=JSON.parse(F[NS+"/original-log-index.json"]);
  let log="",cursor=0;
  for(let i=0;i<ix.parts.length;i++){
    const r=ix.parts[i],p=F[NS+"/original-job.part-"+i+".log"];
    need(r.ordinal===i&&r.offset===cursor,"complete original log part position "+i);
    need(same(fact(p),{bytes:r.bytes,sha256:r.sha256}),"complete original log part bytes "+i);
    log+=p;cursor+=r.bytes;
  }
  need(same(fact(log),ix.whole_log)&&same(ix.whole_log,C.original_complete_log),"whole official log byte hash and EOF");
  const values=[];
  for(const line of log.split("\n")){
    const at=line.indexOf("{");if(at<0)continue;
    try{const value=JSON.parse(line.slice(at));if(value&&typeof value==="object")values.push(value);}catch{}
  }
  const rd=values.filter(x=>x.status==="PASS_COMPLETE_NATIVE_EVIDENCE_TAR_READBACK");
  need(rd.length===1&&same(rd[0],C.complete_original_archive_readback),"archive census/identities from the actual complete original log record");
  need(same(rd[0].archive,C.archive)&&same(rd[0].manifest,C.manifest)&&same(rd[0].checksums,C.checksums),
       "all exact inner identities originate in fixed whole original log");
  need(log.includes("SAVED6_PREFIX3445_NATIVE22_ROOT: "+C.original_application_root)
       &&log.includes("SAVED6_PREFIX3445_NATIVE_ROOT: "+C.original_native_root),"original separate same-job native/application root roles");
  const APP=JSON.parse(F[NS+"/original-application-contract.json"]),OW=JSON.parse(F[NS+"/original-workflow.json"]);
  need(same(fact(F[NS+"/original-application-contract.json"]),C.original_application_contract),"whole exact original application contract");
  need(same(fact(F[NS+"/original-workflow.json"]),C.original_workflow_source),"whole exact original21-step execution workflow");
  const lit=OW.jobs.native.steps[5].run.match(/^expected = (\{[^\n]+\})$/m);
  need(lit!==null,"actual original30-input literal binding");
  const orig=JSON.parse(lit[1]),derived={};
  need(Object.keys(orig).length===30&&Object.keys(APP.original_stage_inputs).length===17,"original30 plus17 stage roles");
  for(const[n,pin]of Object.entries(APP.original_stage_inputs))derived["staged-repository/"+n]=pin;
  for(const[n,pin]of Object.entries(orig))derived["staged-repository/"+n]=pin;
  need(same(derived,C.expected_staged_inputs)&&Object.keys(derived).length===47,"all47 archive stage identities exact from original sources");
  for(const[n,pin]of Object.entries(APP.local_inputs))
    need(same(orig["tests/rankn_f32_dag22_saved6_native3445_v1/"+n],pin),"whole original local application identity "+n);
  for(const key of ["source","required_Owner","planned_population","reference","supervision_seconds"]){
    const target={source:"original_source",required_Owner:"original_Owner",planned_population:"original_planned_population",
                  reference:"original_reference_contract",supervision_seconds:"original_supervision"}[key];
    need(same(APP[key],C[target]),"original semantic/numerical/execution contract preserved "+key);
  }
  need(APP.planned_population.native_processes===44&&APP.planned_population.public_frames===4270
       &&APP.planned_population.whole_owner_reads===5418&&APP.planned_population.complete_tensor_comparisons===906
       &&APP.planned_population.actual_refusals_if_all_cases_pass===574&&APP.planned_population.Saved6_prefix_commits===4,
       "all requested case population remains a source plan until actual reports arrive");
  need(C.required_original_members.length===324&&new Set(C.required_original_members).size===324,"complete unique required report/native paths");
  const native=F[NS+"/original-native.py"],run=F[NS+"/original-run.py"],q=F[NS+"/original-qualify.py"],runner=F[NS+"/original-runner.py"];
  for(const name of ["report.json","trajectory.json"]){
    need(native.includes('directory / "'+name+'"'),"per-case original output source "+name);
    for(const side of ["a","b"])for(let i=0;i<22;i++)
      need(C.required_original_members.includes("application/native/"+side+"/"+String(i).padStart(2,"0")+"/"+name),
           "complete actual per-case output role "+side+"/"+i+"/"+name);
  }
  need(runner.includes('(output / "frames.jsonl").open("x")')
       &&runner.includes('(output / "owner-witnesses.jsonl").open("x")')
       &&native.includes('(output / "owner-live.jsonl").open("x")'),"all requested public/Owner witness names bound to original writer bodies");
  need(q.includes('for name in ("requests.frames.bin", "responses.frames.bin"):')
       &&q.includes('directories[0] / "transport" / name'),"whole requested original native transport paths");
  need(run.includes('output / "private-environment-before.json"')&&run.includes('output / "private-environment-after.json"')
       &&run.includes('output / "private-environment-location.json"'),"private metadata roles from complete original controller");
  need(C.additional_original_selection.all_native_files_below==="application/native/"
       &&C.additional_original_selection.all_process_receipts_below==="application/processes/"
       &&C.additional_original_selection.source_process_receipts_below==="processes/source-admission/"
       &&C.additional_original_selection.reference_custody_json_below==="application/reference/reference-custody/",
       "explicit complete report/wire/CAS/supervisor selector prefixes");
  need(!driver.includes("X.inflate_xz(")&&!driver.includes("X.consume_tar(")
       &&!driver.includes("subprocess")&&!driver.includes('import torch'),"first receipt invokes neither original XZ/TAR reader nor any numerical process");
  const expectedReads=["manifest.json","checksums.json","readback.json"];
  for(const name of expectedReads)need(driver.includes('outer/"'+name+'"'),"complete fixed original ZIP metadata read "+name);
  need(driver.includes("zipped=Z.whole_zip(raw,contract")&&driver.includes('stable(zip_path,contract["zip"])==(raw,physical)'),
       "full original ZIP verify and independent whole physical reread");
  need(driver.includes('rows=X.validate_manifest(manifest,contract["original_file_count"],contract["original_file_bytes"])'),
       "full unchanged original manifest validator uses exact complete census");
  need(driver.includes('manifest["root"]==contract["original_application_root"]'),"exact original application root guard");
  need(driver.includes('missing_required_members=sorted(required-set(rows))')
       &&driver.includes('failed_bounds=sorted(k for k,v in bounds.items() if not v)'),
       "all missing and over-limit facts explicitly retained without widening");
  need(driver.includes('for name in rows:')&&driver.includes('records=[dict(path=name,identity=rows[name]["identity"]) for name in sorted(chosen)]'),
       "all selected complete manifest identities are retained rather than a sample");
  need(driver.includes("len(paths)==len(set(paths))==17"),"all17 complete first-stage report/official metadata outputs");
  need(driver.includes('len(raw)<=contract["manifest"]["bytes"]+65536'),"complete metadata per-file bound tied to actual fixed manifest");
  need(driver.includes('len(part)<=limits["maximum_original_stream_bytes"]')
       &&driver.includes('len(row["encoded"])<=limits["chunk_characters"]'),"all unchanged original part/chunk limits retained");
  need(driver.includes('total+len(inventory_raw)<=limits["maximum_total_export_bytes"]')
       &&driver.includes('encoded<=limits["maximum_encoded_characters"]'),"complete whole export budget checked before first emission");
  need(driver.includes('part["start"]==cursor and identity(value)==part["identity"]')
       &&driver.includes('cursor==len(raw) and stable(output/record["path"],record["identity"])==(raw,physical)'),
       "all complete original metadata bytes, physical identities and EOF checked before/after export");
  need(driver.includes('need(before==after and before_proof==after_proof')
       &&driver.includes('verify_sources(source_inputs)'),"complete source and official before/after custody");
  need(driver.includes('except BaseException as error:')&&driver.includes('traceback=traceback.format_exc()')
       &&driver.includes('finally:\n        dump(output/"result.json",result)'),"complete actual failure retained through final output");
  need(driver.includes('application_report_body_received=False,original_XZ_decoded=False,qualification="HOLD"'),
       "actual first-stage result never upgrades incomplete application qualification");
  for(const[name,raw,pin]of[
    ["archive_xz.py",input.complete_XZ_reader,input.XZ_reader_identity],
    ["original_zip_receiver.py",input.complete_ZIP_reader,input.ZIP_reader_identity],
    ["original_download.py",input.complete_download,input.download_identity]])
    need(F[NS+"/"+name]===raw&&same(fact(raw),pin),"whole original parser/downloader/codec unchanged "+name,pin);
  const symbols=[...driver.matchAll(/^def (\w+)\(/gm)].map(m=>m[1]);
  need(symbols.length===new Set(symbols).size&&symbols.length===16,"complete unique top-level receiver functions");
  need(["source_admission","metadata","official","selection_plan","receive_manifest","export_manifest","verify_sources","main"].every(n=>symbols.includes(n)),
       "every actual main-to-receive-to-export interface exists");
  return {schema:"heptatorch.saved6-native22.manifest-receive.source-review.v1",
    status:"PASS_SOURCE_AND_INTERFACE_ONLY",check_count:checks.length,complete_checks:checks,
    complete_entry:fact(driver),complete_contract:result.complete_contract,complete_workflow:result.complete_workflow,
    original_run:C.run_id,original_job:C.job_id,original_artifact:C.artifact_id,
    original_complete_log:C.original_complete_log,full_original_job_steps:C.complete_original_steps,
    every_published_file_whole_hash_checked:true,complete_driver_edits:result.complete_driver_edits.length,
    complete_workflow_edits:result.complete_workflow_edits.length,
    complete_source_and_global_positional_inverses:true,
    original_application_bytes_received:false,original_XZ_decoded:false,
    compiler_executed:false,native_executed:false,Torch_executed:false,Python_executed:false,
    qualification:"HOLD"};
}