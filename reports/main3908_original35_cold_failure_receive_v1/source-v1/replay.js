return async function replayCold35(io,fixed,U,G){
"use strict";
const checks=[],reads=[];
function need(value,label){checks.push({label,pass:!!value});if(!value)throw Error("cold35 source replay: "+label);}
async function whole(pin,slot){
 const at=checks.length; checks.push(null,null);
 function exact(value,offset,label){checks[at+offset]={label,pass:!!value};if(!value)throw Error("cold35 source replay: "+label);}
 const raw=await io.readBlob(pin.blob_sha);
 exact(typeof raw==="string",0,"complete raw string "+slot);
 const actual=U.identity(raw);
 exact(actual.bytes===pin.bytes&&actual.sha256===pin.sha256&&G(raw,U)===pin.blob_sha,1,"whole immutable identity "+slot);
 reads[slot]={blob_sha:pin.blob_sha,...actual};
 return raw;
}
const pins=[fixed.complete_input,fixed.composer,fixed.expected_complete_result,fixed.production_roster];
const loaded=await Promise.allSettled(pins.map((pin,index)=>whole(pin,index)));
need(loaded.every(row=>row.status==="fulfilled"),"all four independent whole reads settled before replay");
const [inputRaw,program,expectedRaw,rosterRaw]=loaded.map(row=>row.value);
const input=JSON.parse(inputRaw),roster=JSON.parse(rosterRaw);
need(roster.length===21&&new Set(roster.map(x=>x.path)).size===21,"exact21 new publication paths");
const rawFiles=await Promise.allSettled(roster.map((pin,index)=>whole(pin,index+4)));
need(rawFiles.every(row=>row.status==="fulfilled"),"all21 production bodies settled and whole");
const result=new Function(program)()(input,U,G);
const raw=JSON.stringify(result,null,2)+"\n";
need(raw===expectedRaw,"entire source-construction result byte-equal");
need(result.check_count===144&&result.checks.every(x=>x.pass===true),"all144 finite source checks");
need(result.actual_Python_controls_executed===false&&result.actual_artifact_downloaded===false&&result.actual_archive_decoded===false&&result.original_job_log_read===false&&result.native_reexecuted===false&&result.full_original_qualification===false,"SOURCE-only execution boundary");
for(let i=0;i<roster.length;i++){
 const pin=roster[i],body=rawFiles[i].value;
 need(result.files[pin.path]===body,"complete published body equals construction "+pin.path);
 need(JSON.stringify(result.complete_production_roster[i])===JSON.stringify(pin),"same complete production row "+i);
}
const wf=JSON.parse(result.files[input.workflow_path]);
need(wf.jobs.receive.steps.length===6&&wf.jobs.receive.steps[4].if==="always()"&&wf.jobs.receive.steps[5].if==="always()","always export and whole failure upload remain");
return{schema:"heptatorch.main3908.original35.cold-failure.fresh-source-replay.v1",
status:"PASS_COMPLETE_FIXED_RECEIVER_SOURCE_REPLAY_ONLY",checks,check_count:checks.length,
complete_read_roster:reads,complete_read_count:reads.length,
whole_read_bytes:reads.reduce((n,x)=>n+x.bytes,0),
complete_source_result_identity:U.identity(raw),complete_production_roster:roster,
source_checks:result.check_count,actual_CPythonsynthetic_controls_executed:false,
original_artifact_downloaded:false,original_job_log_read:false,original_archive_decoded:false,
native_or_Torch_executed:false,original_failure_reclassified:false,full_original_qualification:false};
};