async function publishCompletedPowerCase({sequence,ordinal,version,extra_payload=[],status_replacements=[],extra_recovery={},expected_execution_workflow=null},tools,load,store){
const {H,IO,G}=Function(load("R163:Publication:CreateHelpers")+";return createResilientRootHelpers")()(tools,load,store);
const seq=String(sequence).padStart(3,"0"),label="PowerCasePublication:"+seq;
function need(q,m){if(!q)throw Error(m);}
need(Number.isInteger(sequence)&&sequence===ordinal+1&&ordinal>=0&&ordinal<36,"ordinary finite case range");
need(!load(label+":Published"),"publication already completed; inspect stored result");
const r=load("R1757:PowerStaged:Receipt:"+seq),iv=load("R1757:PowerStaged:Invocation:"+seq),events=load("R1757:PowerStaged:Events:"+seq),reservation=load("R1757:PowerStaged:Reservation:"+seq),oldProgress=load("Root:PowerStaged:Progress");
need(r&&iv&&iv.invocations===1&&r.status==="PERSISTED_STAGE_AWAITING_NEXT_EXEC"&&r.phase==="case"&&r.ordinal===ordinal,"one complete receipt");
need(r.original_programs_executed===false&&r.qualifications_not_promoted===true&&r.io.cache_entries===0&&r.io.cache_raw_bytes===0,"reader boundaries");
const cp=JSON.parse(await IO.read(r.checkpoint));
need(cp.complete===true&&cp.status==="PASS_PERSISTED_ORIGINAL_EVIDENCE_STAGE"&&cp.actual_original_programs_executed===false&&cp.phase==="case"&&cp.ordinal===ordinal,"complete finite checkpoint");
const intent=events.find(x=>x.event==="POWER_STAGE_INTENT_SEALED"),sealed=events.find(x=>x.event==="POWER_STAGE_CHECKPOINT_SEALED");
need(intent&&sealed&&intent.stage.ordinal===ordinal&&sealed.complete===false&&sealed.checkpoint.blob_sha===r.checkpoint.blob_sha,"original seal");
need(oldProgress.value.successful_case_count===ordinal&&oldProgress.value.successful_stage_count===sequence&&oldProgress.value.last_checkpoint.blob_sha===reservation.value.previous_checkpoint.blob_sha&&!oldProgress.value.stages.some(x=>x.sequence===sequence),"exact next stage");
const nextSeq=String(sequence+1).padStart(3,"0"),nextOrdinal=String(ordinal+1).padStart(2,"0");
const nextValue={...reservation.value,sequence:sequence+1,ordinal:ordinal+1,previous_checkpoint:r.checkpoint};
const nextPin=await IO.json("continuation/power_complete_evidence_reader_v1/durable-stages-v1/root-reservations/"+nextSeq+"-case-"+nextOrdinal+".json",nextValue);
store("R1757:PowerStaged:Reservation:"+nextSeq,{pin:nextPin,value:nextValue});
const progressValue={...oldProgress.value,stages:[...oldProgress.value.stages,{sequence,intent:intent.intent,receipt:r}],last_checkpoint:r.checkpoint,successful_stage_count:sequence+1,successful_case_count:ordinal+1,next_reservation:nextPin};
const progressPin=await IO.json(oldProgress.pin.path,progressValue);
store(label+":Progress",{pin:progressPin,value:progressValue});
const old=load("Root:ActiveStatus"),marker="## Earlier detailed implementation snapshot\n",at=old.raw.indexOf(marker);
need(at>=0,"historical marker");
const tail=old.raw.slice(at);need(H.identity(tail).sha256==="601bf0b3871a2ae29c4bba52d4ce01619111e4aa5b903d4157704df9fcd00a2f","historical tail");
let header=old.raw.slice(0,at);
const powerText="Power's fixed old 86c827 evidence has completed the profile and cases 0–"+ordinal+" through "+(sequence+1)+" separately sealed finite stages. Case "+ordinal+" read "+r.io.physical_reads+" whole physical files / "+r.io.physical_read_bytes+" bytes with zero cached raw bytes. Its complete original-evidence stage checkpoint is retained. "+(ordinal+1)+" of 37 cases are processed; the overall review remains incomplete. Case "+(ordinal+1)+" is reserved for one next invocation only after publication. No old log/archive was fetched, and no Power qualification transfers to 4397 or 4400. The formal acceptance baseline remains HOLD 0/17.";
need(/Power's fixed old 86c827 evidence[^\n]*\n/.test(header),"live Power paragraph");
header=header.replace(/Power's fixed old 86c827 evidence[^\n]*\n/,powerText+"\n");
for(const edit of status_replacements){need(typeof edit.before==="string"&&edit.before.length>0&&typeof edit.after==="string"&&header.split(edit.before).length===2,"unique status replacement");header=header.replace(edit.before,edit.after);}
const activeRaw=header+tail,activePin=await IO.put(old.pin.path,activeRaw);
store(label+":Active",{pin:activePin,raw:activeRaw,expected_before:old.pin});
const base=load("Root:LatestRecoveryIndex"),target=load("Root:Actual4400:Target"),job=load("Root:Actual4400:LatestJob");
const recovery={schema:"heptatorch.root-hosted-recovery-index.v"+version,checkpoint:"Power-case"+ordinal+"-complete-original-evidence-persisted",base:base.pin,head_before_checkpoint:load("Root:CurrentHead"),actual_target:target.pin,actual_spec:target.spec,actual_job_last_metadata:job?{id:job.id,status:job.status,conclusion:job.conclusion,run_attempt:job.run_attempt,head_sha:job.head_sha}:null,original_CLOSED_transports_and_entries:"inherit base unchanged; no replay",Power_progress:progressPin,Power_successful_stages:sequence+1,Power_successful_cases:ordinal+1,Power_new_closed_stage:{sequence,invocations:1,intent:intent.intent,receipt:r},Power_next_reservation:nextPin,finite_publication_helper:load("Root:PowerFinitePublicationHelper").pin,additional_evidence:extra_recovery,active_document:activePin,formal_acceptance:load("RecoveryV153:Index").value.formal_acceptance,formal_acceptance_status:"HOLD0/17",restore_order:["Restore base and all inherited CLOSED entries/transports.","Sequence "+seq+" / case "+ordinal+" completed once; do not replay.","Read the persisted progress before invoking reserved sequence "+nextSeq+" / case "+(ordinal+1)+".","Only a new exact completed actual4400 job may be captured once; old logs and archives remain closed.","No Power numerical or full-PyTorch qualification has been promoted."]};
const recoveryPin=await IO.json("continuation/actual_collector_terminal_recovery_v1/root-hosted-recovery-v"+version+"/INDEX.json",recovery);
store("RecoveryV"+version+":Index",{pin:recoveryPin,value:recovery});
const payload=[intent.intent,r.checkpoint,...r.result.parts.map(x=>x.pin),nextPin,progressPin,activePin,recoveryPin,...extra_payload];
const map=new Map();for(const p of payload){need(!map.has(p.path)||map.get(p.path).blob_sha===p.blob_sha,"payload collision");map.set(p.path,p);}
const unique=[...map.values()],current=unique.map(p=>p.path===oldProgress.pin.path?oldProgress.pin:p.path===old.pin.path?old.pin:p);
const executionWorkflow=expected_execution_workflow??load("RecoveryV153:Index").value.final_execution.YAML;
need(executionWorkflow&&executionWorkflow.path===load("RecoveryV153:Index").value.final_execution.YAML.path&&/^[0-9a-f]{40}$/.test(executionWorkflow.blob_sha)&&/^[0-9a-f]{64}$/.test(executionWorkflow.sha256)&&Number.isSafeInteger(executionWorkflow.bytes)&&executionWorkflow.bytes>0,"explicit complete current execution workflow identity");
current.push(base.pin,recovery.formal_acceptance,executionWorkflow);
store(label+":Prepared",{payload:unique,current});
const lease=await Function(load("R660:LeaseHelper")+";return reviewPublicationLease")()(H,IO,G,load,store,label,current,unique,[],load("Root:CurrentTree"));store(label+":Lease",lease);
const publication=await Function(load("R348:Publication:Helper")+";return publish")()(label,"Retain complete original Power case "+ordinal+" evidence and its one-stage continuation",unique,H,IO,G,tools,load,store);
store("Root:ActiveStatus",load(label+":Active"));store("Root:LatestRecoveryIndex",load("RecoveryV"+version+":Index"));store("Root:PowerStaged:Progress",{...load(label+":Progress"),publication});
store("R1757:PowerStaged:Invocation:"+seq,{...iv,status:"CLOSED_PERSISTED_SINGLE_STAGE",publication});
return {publication,successful_cases:ordinal+1,recovery:recoveryPin,next:nextPin};
}
