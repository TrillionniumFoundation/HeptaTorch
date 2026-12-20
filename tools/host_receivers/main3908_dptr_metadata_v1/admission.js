function createDptrMetadataAdmission(S, U, fixed) {
  "use strict";
  const CNAME="producer/contract.json", WNAME="producer/hia-main3908-dptr-inline-report-metadata-receive.yml";
  function official(run,jobs,artifacts,tuple,artifact,steps,label) {
    S.same([run.id,run.head_sha,run.run_attempt,run.workflow_id,run.path,run.event,run.status,run.conclusion],
      [tuple.run_id,tuple.head,1,tuple.workflow_id,tuple.path,"push","completed","success"],label+" exact terminal run tuple");
    S.need(run.repository.id===1458991568&&run.repository.full_name===fixed.repository,label+" exact repository");
    S.need(jobs.total_count===1&&Array.isArray(jobs.jobs)&&jobs.jobs.length===1,label+" complete one-job list");
    const job=jobs.jobs[0];
    S.same([job.id,job.run_id,job.head_sha,job.run_attempt,job.status,job.conclusion],
      [tuple.job_id,tuple.run_id,tuple.head,1,"completed","success"],label+" exact job");
    S.same(job.steps.map(r=>({number:r.number,name:r.name,status:r.status,conclusion:r.conclusion})),steps,label+" all original step numbers/names/statuses");
    S.need(artifacts.total_count===1&&Array.isArray(artifacts.artifacts)&&artifacts.artifacts.length===1,label+" complete one-artifact list");
    const a=artifacts.artifacts[0];
    S.same([a.id,a.name,a.size_in_bytes,a.digest,a.expired,a.workflow_run.id,a.workflow_run.head_sha],
      [artifact.id,artifact.name,artifact.bytes,"sha256:"+artifact.sha256,false,tuple.run_id,tuple.head],label+" exact full artifact identity");
    return {run, jobs, artifacts};
  }
  function review(raws) {
    S.keys(raws,fixed.complete_inputs.map(r=>r.alias),"all complete source and official inputs");
    const readRoster=[];
    for(const row of fixed.complete_inputs) {
      S.whole(raws[row.alias],row,"fixed source "+row.alias);
      readRoster.push({alias:row.alias,path:row.path,blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256});
    }
    const get=alias=>S.parse(raws[alias],alias).value;
    const contract=get(CNAME), lock=get("producer/source-lock.json"), workflow=get(WNAME);
    S.need(contract.schema==="heptatorch.main3908.dptr-inline.original48.complete-report-metadata-receive.v1"&&contract.repository===fixed.repository,"exact metadata producer contract");
    S.same(contract.limits,{whole_ZIP_bytes:194576333,maximum_expanded_ZIP_total_bytes:536870912,maximum_manifest_bytes:16777216,maximum_selected_member_bytes:16777216,maximum_selected_total_bytes:67108864,maximum_export_files:256,maximum_export_raw_bytes:402653184,maximum_encoded_characters:4194304,raw_part_bytes:675000,maximum_stream_bytes:1048576,chunk_characters:16384,official_metadata_bytes:33554432},"all unchanged original producer limits");
    S.need(contract.original_TAR_member_count===4616&&contract.ZIP_members.length===11&&Object.keys(contract.metadata_members).length===8,"original4616 TAR/11 ZIP/8 metadata populations");
    S.same(contract.actual_producer_sources,{publication:fixed.original_native_publication,complete_archive_writer:U.identity(raws["producer/original-archive-writer.py"]),complete_window_contract:U.identity(raws["producer/original-window-contract.json"])},"entire archive-writer and window-contract source identities");
    S.need(lock.schema==="heptatorch.main3908.dptr-inline.original48.metadata-receiver-source-lock.v1","original lock schema");
    const locked={};
    for(const row of fixed.complete_inputs.filter(r=>r.alias.startsWith("producer/"))) {
      const name=row.alias.slice(9);
      if(name!=="source-lock.json"&&!name.endsWith(".yml")) locked[name]={bytes:row.bytes,sha256:row.sha256};
    }
    S.same(lock.files,locked,"every original eleven source-lock entry");
    const wfSource=workflow.jobs.receive.steps[1].run, match=/^PINS=(\{[^\n]+\})$/m.exec(wfSource);
    S.need(match!==null,"whole literal workflow PINS map");
    const declared=S.parse(match[1],"workflow complete PINS").value, expected={};
    for(const row of fixed.complete_inputs.filter(r=>r.alias.startsWith("producer/")&&!r.alias.endsWith(".yml"))) expected[row.path]={bytes:row.bytes,sha256:row.sha256};
    S.same(declared,expected,"all twelve workflow pin entries");
    S.same(workflow.permissions,{contents:"read",actions:"read"},"read-only metadata workflow permissions");
    S.need(workflow.jobs.receive["timeout-minutes"]===20&&workflow.jobs.receive["runs-on"]==="ubuntu-24.04"&&workflow.jobs.receive.steps.length===5,"exact original metadata job and five explicit steps");
    const wfSteps=workflow.jobs.receive.steps, lockSHA=U.identity(raws["producer/source-lock.json"]).sha256;
    S.need(wfSource.includes('tuple(sys.version_info[:3])==(3,12,3)')&&wfSource.includes("sys.flags.isolated")&&wfSource.includes("sys.flags.no_site")&&wfSource.includes("sys.flags.dont_write_bytecode")&&wfSource.includes("not sys.flags.optimize"),"original actual CPython3.12.3 isolated source gate");
    S.need(wfSteps[0].with.ref==="${{ github.sha }}"&&wfSteps[0].with["persist-credentials"]===false,"fixed metadata head checkout");
    for(const [at,phase]of [[2,"receive"],[3,"export"]]) S.need(wfSteps[at].run.includes("python3.12 -I -S -B tools/main3908_dptr_inline_report_metadata_receive_v1/receive.py --source-lock-sha256 "+lockSHA)&&wfSteps[at].run.includes("--phase "+phase),"exact original receive/export CLI "+phase);
    S.need(wfSteps[3].if==="always()"&&wfSteps[4].if==="always()"&&wfSteps[4].with["if-no-files-found"]==="error","complete failure and success export/retention");
    const native=get("native-contract.json"), windows=get("producer/original-window-contract.json");
    S.need(native.schema==="heptatorch.main3908.dptr-inline.complete-native-build-contract.v1"&&native.functions===3908&&native.units===64&&native.cold_builds===2&&native.expected_application_compiler_linker_children===130&&native.native_execution_enabled===true&&native.source_preflight_qualification_required===true,"fixed original source-only metadata dependencies of actual native contract");
    S.same(windows.native_contract,U.identity(raws["native-contract.json"]),"whole original native contract in window source");
    S.same(windows.original_limits,contract.original_report_limits,"whole original report limits in both producer contracts");
    S.same(windows.window_limits,contract.original_window_limits,"whole explicit window limits in both producer contracts");
    S.same(windows.source,native.candidate,"original dptr source identity agreement, not host source-image qualification");
    const original={run:get("producer/original-run.json"),jobs:get("producer/original-jobs.json"),artifacts:get("producer/original-artifacts.json")};
    const originalSteps=original.jobs.jobs[0].steps.map(r=>({number:r.number,name:r.name,status:r.status,conclusion:r.conclusion}));
    S.same(originalSteps.map(s=>s.number),contract.original.complete_step_numbers,"all original native step numbers");
    for(const step of originalSteps) S.need(step.status==="completed"&&step.conclusion===(contract.original.skipped_steps.includes(step.number)?"skipped":"success"),"original native step conclusion "+step.number);
    official(original.run,original.jobs,original.artifacts,contract.original,{id:contract.artifact_id,name:contract.artifact_name,...contract.zip},originalSteps,"original native");
    const metadata=official(get("official-run"),get("official-jobs"),get("official-artifacts"),fixed.metadata_run,fixed.metadata_artifact,fixed.metadata_run.steps,"actual metadata receiver");
    S.need(metadata.jobs.jobs[0].name==="receive","actual receiving job name");
    S.same(metadata.jobs.jobs[0].steps.filter(s=>[2,3,4,5,6].includes(s.number)).map(s=>s.name),wfSteps.map(s=>s.name),"every producer workflow step joined to original official job");
    return {schema:"heptatorch.main3908.dptr-inline.metadata-host-source-admission.v1",status:"PASS_COMPLETE_FIXED_SOURCE_AND_OFFICIAL_METADATA_ONLY",complete_read_roster:readRoster,contract,source_lock:lock,native_contract:native,window_contract:windows,original_official:original,metadata_official:metadata,all_source_bytes_fixed:true,original_archive_was_decoded_here:false,inventory_decoded:false,metadata_payload_decoded:false,native_executed:false,Torch_executed:false,native_qualified:false,source_image_qualified:false,full_original_qualification:false,checks:S.snapshot()};
  }
  return Object.freeze({review});
}
