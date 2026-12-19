function receiveActualStandaloneJournal(input,U,parseJSON){
"use strict";
let checks=0;const labels=[];
function need(value,label){checks++;labels.push(label);if(!value)throw Error("actual journal: "+label);}
function sort(x){return Array.isArray(x)?x.map(sort):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sort(x[k])])):x;}
const compact=x=>JSON.stringify(sort(x));
function eq(a,b,label){need(compact(a)===compact(b),label);}
function parse(raw,label){const q=parseJSON(raw);need(q.stats.complete_parse&&q.stats.exact_unsafe_integer_tokens===0&&q.stats.exact_nonfinite_number_tokens===0,label+" complete exact JSON");return q.value;}
function pin(raw,p,label){eq(U.identity(raw),p,label+" whole bytes");}
function keys(x,names,label){eq(Object.keys(x).sort(),names.slice().sort(),label+" all fields");}
need(input.schema==="heptatorch.public.tensor-journal.actual-inputs.v1","fixed input schema");
const fixed=input.fixed,raw=input.complete_originals,source=input.complete_source;
eq(fixed,{run_id:50499990942,job_id:155820984902,head:"72bf27318217ee1baa9a940104877ef986b20d56",attempt:1},"exact fixed actual tuple");
for(const [k,p]of Object.entries(input.original_identities))pin(raw[k],p,"official "+k);
for(const [p,v]of Object.entries(source))pin(v.raw,{bytes:v.bytes,sha256:v.sha256},"fixed published source "+p);
const run=parse(raw.run,"run"),jobs=parse(raw.jobs,"jobs"),arts=parse(raw.artifacts,"artifacts");
need(run.id===fixed.run_id&&run.head_sha===fixed.head&&run.run_attempt===1&&run.event==="push"&&run.status==="completed"&&run.conclusion==="success","official completed successful run");
need(run.path===".github/workflows/hia-public-tensor-journal.yml"&&run.workflow_id===460453853&&run.repository.full_name==="TrillionniumFoundation/HeptaTorch","workflow and repository");
need(jobs.total_count===1&&jobs.jobs.length===1,"entire single-job population");
const job=jobs.jobs[0];need(job.id===fixed.job_id&&job.run_id===fixed.run_id&&job.head_sha===fixed.head&&job.run_attempt===1&&job.status==="completed"&&job.conclusion==="success"&&job.runner_id>0,"actual job tuple and runner");
eq(job.steps.map(x=>x.number),[1,2,3,4,5,6,12,13],"complete original step ordinals");
for(const s of job.steps)need(s.status==="completed"&&s.conclusion==="success"&&typeof s.started_at==="string"&&typeof s.completed_at==="string","complete original step "+s.number);
const wf=parse(source[".github/workflows/hia-public-tensor-journal.yml"].raw,"original whole workflow"),steps=wf.jobs.journal.steps;
need(steps.length===5&&wf.jobs.journal["timeout-minutes"]===5&&wf.jobs.journal["runs-on"]==="ubuntu-24.04","original explicit workflow and budget");
for(const [i,s]of steps.entries())eq(s.name,job.steps[i+1].name,"actual workflow name "+i);
eq(wf.permissions,{contents:"read"},"read-only original permission");
need(steps[0].with.ref==="$"+"{{ github.sha }}"&&steps[0].with["persist-credentials"]===false,"exact source commit checkout");
const script=steps[1].run,a=script.indexOf("pins=")+5,b=script.indexOf("\nroot=Path.cwd()",a);
need(a>=5&&b>a,"whole original pin object boundaries");
const sourcePins=parse(script.slice(a,b),"original source pin object");
eq(Object.keys(sourcePins).sort(),Object.keys(source).filter(x=>!x.startsWith(".github/")).sort(),"all four source pins");
for(const [p,v]of Object.entries(sourcePins))eq(v,{bytes:source[p].bytes,sha256:source[p].sha256},"workflow source pin "+p);
const contract=parse(source["tools/public_tensor_journal_v1/source-contract.json"].raw,"original contract");
eq(contract.environment,{implementation:"cpython",version:[3,12],isolated:true,no_site:true,dont_write_bytecode:true,optimize:0,platform:"linux"},"original actual environment");
eq(Object.keys(contract.files).sort(),Object.keys(sourcePins).filter(x=>!x.endsWith("/source-contract.json")).sort(),"all original contract source paths");
for(const [p,v]of Object.entries(contract.files))eq(v,sourcePins[p],"contract exact pin "+p);
need(contract.actual_validation.status==="PENDING_ACTUAL_CPYTHON_WORKFLOW"&&contract.public_Tensor_integration==="PENDING"&&contract.full_PyTorch_contracts_credited===0,"historical source pending labels not rewritten");
need(arts.total_count===1&&arts.artifacts.length===1,"entire original artifact population");
const artifact=arts.artifacts[0];
need(artifact.id===17316450559&&artifact.name==="heptatorch-tensor-journal-50499990942-1"&&artifact.size_in_bytes===103422&&artifact.digest==="sha256:f48e98c6a534954cf86273589063f29f85bc188a2603b006aeaab179e627f4df"&&artifact.workflow_run.id===fixed.run_id&&artifact.workflow_run.head_sha===fixed.head,"full official artifact identity");
for(const text of["Artifact ID 17316450559","Final size is 103422 bytes.","f48e98c6a534954cf86273589063f29f85bc188a2603b006aeaab179e627f4df"])need(raw.whole_job_log.includes(text),"original log artifact "+text);
need(!raw.whole_job_log.includes("##[error]")&&raw.whole_job_log.endsWith("\n"),"whole successful log EOF");
const records=[];
for(const [i,line]of raw.whole_job_log.split("\n").entries()){const m=/^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+Z) (.*)$/.exec(line);if(m&&m[2].startsWith("{")){const p=parseJSON(m[2]);need(p.stats.complete_parse&&p.stats.exact_unsafe_integer_tokens===0&&p.stats.exact_nonfinite_number_tokens===0,"strict original log record "+i);records.push({line:i,timestamp:m[1],raw:m[2],value:p.value,parse_stats:p.stats});}}
eq(records.map(x=>x.value.status),["PASS_COMPLETE_TENSOR_JOURNAL_SOURCE_PINS_ONLY","PASS_ACTUAL_CPYTHON_JOURNAL_PERSISTENCE_ONLY","COMPLETE_ACTUAL_JOURNAL_REPORT_IDENTITY"],"complete three JSON records in original order");
eq(records[0].value.files,sourcePins,"complete actual source admission");
const report=records[1].value,fileIdentity=records[2].value,reportRaw=JSON.stringify(sort(report),null,2)+"\n";
need([...reportRaw].every(c=>c.codePointAt(0)<128),"exact ASCII report serialization");
eq(records[1].raw,compact(report),"entire original compact stdout report");
pin(reportRaw,{bytes:fileIdentity.bytes,sha256:fileIdentity.sha256},"on-disk complete report reconstruction");
pin(reportRaw,{bytes:12848,sha256:"c3729c6f8645f7a6d619c483a6b137f4c4369c0f9b11be2b92e37cfabffd865e"},"fixed root-observed report identity");
keys(report,["schema","status","source","cases","failures","Python_executed","native_executed","Torch_executed","Tensor_runtime_integrated","numerical_qualification"],"complete actual report");
need(report.schema==="heptatorch.public.tensor-journal.cpython-checks.v1"&&report.status==="PASS_ACTUAL_CPYTHON_JOURNAL_PERSISTENCE_ONLY"&&report.Python_executed===true&&report.native_executed===false&&report.Torch_executed===false&&report.Tensor_runtime_integrated===false&&report.numerical_qualification===false,"CPython-only actual qualification");
eq(report.failures,[],"original complete empty failures");
eq(report.source,sourcePins["tools/public_tensor_journal_v1/package/heptatorch/_tensor_journal.py"],"whole actual tested source");
const test=source["tests/public_tensor_journal_v1/check.py"].raw,module=source["tools/public_tensor_journal_v1/package/heptatorch/_tensor_journal.py"].raw;
need(test.includes('(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\\n").encode()')&&test.includes('print(json.dumps(report, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)'),"complete original disk and stdout serializers");
const declared=[...test.matchAll(/^        check\("([^"]+)", (\w+)\)$/gm)].map(m=>({label:m[1],function:m[2]}));
need(declared.length===10&&report.cases.length===10,"complete ten original test groups");
eq(report.cases.map(x=>x.label),declared.map(x=>x.label),"all original test labels and order");
for(const c of report.cases){keys(c,["label","status","result"],"group "+c.label);need(c.status==="PASS","actual PASS group "+c.label);}
const result=i=>report.cases[i].result;
const err=(label,reason,exception="JournalError")=>({label,exception,message:exception==="JournalError"?"Tensor request journal: "+reason:reason});
const expect=(i,value)=>eq(result(i),value,"every original result field group "+(i+1));
function event(i,op,status="SUCCESS"){return{ordinal:i,opcodes:op.slice(),status,native_frame:i+1,response:{bytes:16,sha256:U.identity(String(i+1)).sha256},native_status:status==="SUCCESS"?0:4,response_records:0};}
function model(events,unfinished){let text="",sequence=0;function append(phase,event){text+=compact({schema:"heptatorch.public.tensor-request-log.v1",sequence:sequence++,previous_sha256:U.identity(text).sha256,phase,event})+"\n";}for(const ev of events){append("start",{ordinal:ev.ordinal,opcodes:ev.opcodes,status:"STARTED"});append("finish",ev);}if(unfinished)append("start",unfinished);return{identity:U.identity(text),records:sequence,complete_serialized_model:text};}
const ops=[[],[1],[202],[65535],[39,41]],events=ops.map((op,i)=>event(i,op,i===3?"NATIVE_REFUSAL":"SUCCESS")),roundtrip=model(events);
expect(0,{events:5,records:10,complete_bytes:roundtrip.identity,final_events:events,caller_mutation_did_not_change_disk:true});
expect(1,{complete_failure_event:{ordinal:0,opcodes:[39],status:"TRANSPORT_OR_PROTOCOL_FAILURE",error:{type:"EOFError",message:"actual fixture EOF"}}});
expect(2,{refusals:[err("finish without start","a started request is required"),err("boolean opcode","complete unsigned opcode list"),err("negative opcode","complete unsigned opcode list"),err("oversized opcode","complete unsigned opcode list"),err("tuple instead of complete opcode list","complete unsigned opcode list"),err("overlapping start","one request at a time"),err("wrong request ordinal","exact request ordinal and ordered opcodes"),err("wrong original opcode order","exact request ordinal and ordered opcodes"),err("start is not terminal","terminal request status"),err("duplicate terminal","a started request is required"),err("write after close","writer is closed or failed")]});
const scale=result(3);keys(scale,["workloads","wall_clock_speedup_measured","every_write_at_prior_EOF","every_new_byte_read_once"],"actual scale result");
need(scale.wall_clock_speedup_measured===false&&scale.every_write_at_prior_EOF===true&&scale.every_new_byte_read_once===true,"actual I/O measurement boundary");
eq(scale.workloads.map(x=>x.requests),[32,128,512],"all original scaling workloads");
const measured=[];
for(const q of scale.workloads){keys(q,["requests","actual_write_calls","actual_written_bytes","append_readback_bytes","complete_identity"],"all scaling fields "+q.requests);let bytes=0,sequence=0;for(let i=0;i<q.requests;i++)for(const [phase,ev]of[["start",{ordinal:i,opcodes:[39],status:"STARTED"}],["finish",event(i,[39])]])bytes+=U.identity(compact({schema:"heptatorch.public.tensor-request-log.v1",sequence:sequence++,previous_sha256:"0".repeat(64),phase,event:ev})+"\n").bytes;
 keys(q.complete_identity,["bytes","sha256"],"complete measured identity "+q.requests);
 need(q.actual_write_calls===2*q.requests&&q.actual_written_bytes===bytes&&q.append_readback_bytes===bytes&&q.complete_identity.bytes===bytes&&/^[0-9a-f]{64}$/.test(q.complete_identity.sha256),"independent serialized-byte count "+q.requests);
 measured.push({...q,independently_recomputed_serialized_bytes:bytes,whole_file_SHA_from_actual_report_not_received_journal_bytes:true});}
need(scale.workloads[1].actual_written_bytes<4.2*scale.workloads[0].actual_written_bytes&&scale.workloads[2].actual_written_bytes<4.2*scale.workloads[1].actual_written_bytes,"original growth inequalities");
const crash=model([event(0,[1])],{ordinal:1,opcodes:[2],status:"STARTED"});
expect(4,{actual_child_returncode:17,complete_retained_identity:crash.identity,unfinished_ordinal:1,terminal_refusal:err("unfinished request cannot be qualified as terminal","every started request has a terminal record")});
expect(5,{refusal:err("short append","whole new record written"),blocked:err("failed writer stays failed","writer is closed or failed"),partial_record:err("partial stored record remains invalid","complete bounded record and newline")});
expect(6,{refusal:err("fsync error","[Errno 5] injected storage sync failure","OSError"),blocked:err("write after failed sync","writer is closed or failed"),committed_identity_refusal:err("uncommitted bytes cannot satisfy prior identity","complete externally expected journal identity")});
expect(7,{refusals:[err("replace","complete prior file identity and extent"),err("hardlink","ordinary independent journal file"),err("same-size-change","complete prior file identity and extent")]});
expect(8,{refusals:[err("finish-without-start","one terminal record follows its original start"),err("overlap","no overlapping unfinished request"),err("wrong-ordinal","exact request ordinal and ordered opcodes"),err("wrong-opcode","exact request ordinal and ordered opcodes"),err("wrong-phase","one terminal record follows its original start"),err("wrong-sequence","complete ordered prefix identity"),err("wrong-prefix","complete ordered prefix identity"),err("unknown-envelope-field","all and only record envelope fields"),err("wrong-schema","complete ordered prefix identity"),err("nonterminal-finish","terminal request status"),err("truncated-line","complete bounded record and newline"),err("duplicate-key","duplicate record key"),err("oversized-line","complete bounded record and newline"),err("wrong whole expected identity","complete externally expected journal identity")]});
expect(9,{actual_fork_refusal:"Tensor request journal: writer cannot cross a fork",parent_finished:1});
need(module.includes('MAX_RECORD_BYTES = 1 << 20')&&test.includes('module.os.fsync = fail_sync')&&test.includes('os._exit(17)')&&test.includes('child_pid = os.fork()'),"original bound, injected sync error, exit and fork paths");
return{schema:"heptatorch.public.tensor-journal.actual-independent-receipt.v1",status:"PASS_COMPLETE_ACTUAL_CPYTHON_TEN_GROUPS_ONLY",checks,complete_check_labels:labels,official:{run_id:run.id,job_id:job.id,head:run.head_sha,attempt:run.run_attempt,workflow_id:run.workflow_id,step_numbers:job.steps.map(x=>x.number),artifact},complete_original_identities:input.original_identities,complete_source_identities:Object.fromEntries(Object.entries(source).map(([p,x])=>[p,{blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256}])),complete_log_JSON_records:records.map(x=>({line:x.line,timestamp:x.timestamp,identity:U.identity(x.raw),parse_stats:x.parse_stats,status:x.value.status})),complete_actual_report_raw:reportRaw,complete_actual_report_identity:U.identity(reportRaw),complete_actual_report:report,complete_ten_source_case_bindings:declared,independent_serialization_models:{roundtrip,crash},scaling:measured,qualification:{actual_CPython_persistence:true,actual_ten_groups:true,host_reexecuted_Python:false,HIA_executed:false,native_executed:false,Tensor_runtime_integrated:false,Torch_executed:false,numerical_qualification:false,artifact_ZIP_bytes_received:false,original_journal_files_received:false,original_source_contract_mutated:false,refs_modified:false,CI_redispatched:false}};
}
