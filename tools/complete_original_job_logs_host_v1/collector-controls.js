async function verifyOriginalJobLogsCollector(createCollector, identity, utf8, parseJSON, receive, hostRaw, captureRaw, fixture) {
  "use strict";
  function need(ok, why) { if (!ok) throw new Error(why); }
  function make(mode) {
    const saved = new Map(), events = [], base = fixture.fixture();
    let getCount = 0, logCalls = 0;
    const io = {
      async getAPI(url) {
        events.push({kind:"API",url});
        getCount++;
        if(mode==="after-failure"&&getCount===3)throw Error("synthetic-post-log-metadata-failure");
        if(url.endsWith("/artifacts?per_page=100"))return base.args.artifactsRaw;
        if(url.endsWith("/jobs?per_page=100")){
          const value=JSON.parse(base.args.jobsRaw);
          if(mode==="queued"){value.jobs[0].status="queued";value.jobs[0].conclusion=null;}
          return fixture.dump(value);
        }
        const value=JSON.parse(base.args.runRaw);
        if(mode==="queued"){value.status="queued";value.conclusion=null;}
        return fixture.dump(value);
      },
      async getJobLog(repository,job){events.push({kind:"log",repository,job});logCalls++;return base.args.log;},
      async save(path,raw){need(!saved.has(path),"exclusive synthetic save");saved.set(path,raw);events.push({kind:"save",path});return path;},
      async readSaved(path){events.push({kind:"readback",path});return saved.get(path)+(mode==="bad-readback"?"x":"");}
    };
    return {io,saved,events,base,getCount:()=>getCount,logCalls:()=>logCalls};
  }
  const api=createCollector(identity,utf8,parseJSON,receive,hostRaw),result=[];
  const queued=make("queued"),hold=await api.collect(queued.io,captureRaw);
  need(hold.proof.status==="HOLD_RECEIVING_JOB_NOT_SUCCESSFUL"&&queued.logCalls()===0&&queued.getCount()===2
    &&!queued.events.some(e=>e.kind==="API"&&e.url.includes("/artifacts")),
    "queued metadata cannot request logs/artifacts or become a success");
  result.push({name:"actual-status-queued-synthetic-input",status:hold.proof.status,
    complete_saved_input_count:queued.saved.size,log_calls:queued.logCalls(),artifact_requests:0});
  const complete=make("success"),pass=await api.collect(complete.io,captureRaw);
  need(pass.proof.status==="PASS_COMPLETE_ORIGINAL_JOB_LOG_HOST_COLLECTION"
    &&complete.logCalls()===1&&pass.proof.complete_receiving_proof.all_three_members_complete_to_EOF,
    "complete synthetic successful collection");
  need(complete.saved.get("complete-original-logs.json")===complete.base.manifestRaw
    &&complete.saved.get("native16/original-job.log")===complete.base.logTexts[0]
    &&complete.saved.get("native8/original-job.log")===complete.base.logTexts[1],
    "all entire decoded original members saved without rewriting");
  const logReadback=complete.events.findIndex(e=>e.kind==="readback"&&e.path==="official/complete-receiving-job.log");
  const afterAPI=complete.events.map((e,i)=>({e,i})).filter(x=>x.e.kind==="API")[2].i;
  need(logReadback>=0&&logReadback<afterAPI,"complete saved official log precedes after metadata");
  result.push({name:"full-success-synthetic-input",complete_saved_input_count:complete.saved.size,
    log_calls:complete.logCalls(),all_saved_members_read_back:true,log_saved_before_after_API:true,
    official_log_identity:identity(utf8.encode(complete.saved.get("official/complete-receiving-job.log"))),
    original_after_metadata_bytes_received:pass.proof.original_target_after_metadata_raw_bytes_received,
    artifact_ZIP_bytes_received:pass.proof.artifact_ZIP_bytes_received});
  const later=make("after-failure");let laterError=null;
  try{await api.collect(later.io,captureRaw);}catch(error){laterError=error.message;}
  need(laterError==="synthetic-post-log-metadata-failure"&&later.logCalls()===1
    &&later.saved.get("official/complete-receiving-job.log")===later.base.args.log,
    "complete receiving log retained even if a later metadata request fails");
  result.push({name:"post-log-metadata-error",rejected:true,error:laterError,
    entire_official_log_already_saved_and_read_back:true,complete_saved_input_count:later.saved.size});
  const corrupt=make("bad-readback");let readbackError=null;
  try{await api.collect(corrupt.io,captureRaw);}catch(error){readbackError=error.message;}
  need(readbackError==="every complete saved evidence body independently read back"
    &&corrupt.getCount()===0&&corrupt.logCalls()===0,"altered save cannot advance to actual log fetch");
  result.push({name:"saved-body-readback-mismatch",rejected:true,error:readbackError,
    API_requests:0,log_calls:0});
  return {schema:"heptatorch.complete-original-job-logs-host.collector-source-controls.v1",
    status:"PASS_FOUR_FINITE_SYNTHETIC_COLLECTOR_SOURCE_CONTROLS",controls:result,
    actual_API_or_job_log_requested:false,actual_original_log_bytes_received:false,
    native_or_Torch_executed:false,application_qualified:false};
}
