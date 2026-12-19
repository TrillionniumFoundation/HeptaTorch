function reviewAdam16OriginalZipRelay(input,output,U){
"use strict";const checks=[],negative=[];
const normal=v=>Array.isArray(v)?v.map(normal):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,normal(v[k])])):v;
const eq=(a,b)=>JSON.stringify(normal(a))===JSON.stringify(normal(b));
const pin=r=>U.identity(r),root=input.namespace+"/",get=n=>output.files[root+n];
function ok(v,name,detail=null){if(!v)throw Error("Adam16 relay finite source review: "+name);checks.push({ordinal:checks.length+1,check:name,detail});}
function body(raw,name){const m=new RegExp("^(?:def|class) "+name+"\\b","m").exec(raw);ok(!!m,"complete definition "+name);const n=raw.slice(m.index+1).search(/\n(?:def|class) /);return n<0?raw.slice(m.index):raw.slice(m.index,m.index+n+2);}
function inverse(before,after,edits,label){let raw=before;for(const e of edits){ok(raw.slice(e.offset,e.offset+e.complete_before.length)===e.complete_before,label+" exact forward interval");raw=raw.slice(0,e.offset)+e.complete_after+raw.slice(e.offset+e.complete_before.length);}ok(raw===after,label+" whole forward");for(const e of edits.slice().reverse()){ok(raw.slice(e.offset,e.offset+e.complete_after.length)===e.complete_after,label+" exact reverse interval");raw=raw.slice(0,e.offset)+e.complete_before+raw.slice(e.offset+e.complete_after.length);}ok(raw===before,label+" whole inverse");}
const c=JSON.parse(get("source-contract.json")),lock=JSON.parse(get("source-lock.json")),wf=JSON.parse(output.files[input.workflow_path]),driver=get("receive.py");
ok(output.roster.length===23&&Object.keys(output.files).length===23,"complete twenty-three production files");
for(const r of output.roster)ok(eq(pin(output.files[r.path]),{bytes:r.bytes,sha256:r.sha256}),"whole produced file "+r.path);
for(const [n,p]of Object.entries(lock.files))ok(eq(pin(get(n)),p),"whole source-lock entry "+n);
ok(Object.keys(lock.files).length===21,"source-lock complete namespace except itself");
ok(eq(c.files,Object.fromEntries(Object.entries(lock.files).filter(([n])=>n!=="source-contract.json"))),"all contract source pins agree");
ok(c.namespace===input.namespace.split("/").at(-1),"source namespace and HERE basename agree");
for(const [name,key]of [["original_download_codec.py","download_codec"],["original_zip_receiver.py","zip_receiver"],["original_metadata_receiver.py","collector_receive"]])ok(get(name)===input.base[key].raw,"entire original module unchanged "+name);
const mapping={"archive.py":"original_application_archive.py","contract.json":"original_application_contract.json","controller.py":"original_application_controller.py","run_native.py":"original_run_native.py","native.py":"original_native.py","cases.json":"original-cases.json","public_wire.py":"original_public_wire.py"};
for(const [n,p]of Object.entries(mapping))ok(get(p)===input.original_sources[n].raw,"complete original failed application source "+n);
for(const n of ["run","jobs","artifacts"])ok(get("original-"+n+".json")===input["original_"+n].raw,"complete original official raw "+n);
const arc=JSON.parse(get("archive-derivation.json"));
ok(arc.complete_original_source===input.base.archive_reader.raw&&arc.complete_derived_source===get("archive_reader.py"),"complete original and derived archive reader");
ok(arc.edits.length===1,"one original producer custody edit");
inverse(arc.complete_original_source,arc.complete_derived_source,arc.edits,"archive");
for(const m of arc.complete_original_source.matchAll(/^def ([^\s(]+)\(/gm))if(m[1]!=="rows_and_extent")ok(body(arc.complete_original_source,m[1])===body(arc.complete_derived_source,m[1]),"entire original TAR helper unchanged "+m[1]);
ok(arc.edits[0].complete_after.includes('archive["application_execution_attempted"] is True')&&arc.edits[0].complete_after.includes('archive["original_application_qualification"] == "HOLD"'),"exact original attempted-failure archive custody");
const md=JSON.parse(get("metadata-derivation.json"));
ok(md.complete_original_source===body(input.base.collector_receive.raw,"validate_metadata"),"full original metadata predicate");
ok(driver.includes(md.complete_derived_source)&&md.complete_derived_source.trimEnd()===body(driver,"validate_metadata").trimEnd()&&md.edits.length===8,"eight exact producing-metadata edits used");
inverse(md.complete_original_source,md.complete_derived_source,md.edits,"metadata");
ok(driver.includes(body(input.base.collector_receive.raw,"official"))&&body(driver,"official").trimEnd()===body(input.base.collector_receive.raw,"official").trimEnd(),"full original four-endpoint API implementation unchanged");
const bd=JSON.parse(get("driver-bound-derivation.json"));ok(bd.complete_derived_source===driver&&bd.edits.length===2,"two narrow explicit proof/export bounds");
inverse(bd.complete_original_source,bd.complete_derived_source,bd.edits,"proof bounds");
ok(eq(pin(driver),input.complete_expected_driver_identity),"independently frozen complete receiver");
const oldLimits=JSON.parse(input.original_collector_contract).limits;
for(const [name,value]of Object.entries(oldLimits))ok(c.limits[name]===value,"unchanged original limit "+name,value);
ok(c.part_bytes===675000&&c.part_bytes<c.limits.maximum_part_bytes,"smaller fixed original ZIP part size");
ok(eq(c.planned_part_lengths,[675000,675000,382762])&&c.planned_part_lengths.reduce((a,b)=>a+b,0)===c.zip.bytes,"exact complete ZIP partition");
for(const n of c.planned_part_lengths)ok(n>0&&n<=c.limits.maximum_part_bytes&&n<=c.limits.maximum_original_stream_bytes,"whole planned part within original stream limits",n);
for(const [needle,label]of [
['contract["original_complete_file_count"], [], cache, output / "selected-originals"',"zero selections do not skip complete TAR verification"],
['len(archive["complete_files"]) == contract["original_complete_file_count"]',"complete original 310-file population"],
['limits["maximum_total_export_bytes"]',"unchanged whole export bound"],
['count <= limits["maximum_original_stream_bytes"]',"per encoded stream bound"],
['encoded_total <= limits["maximum_encoded_characters"]',"whole encoded population bound"],
['require(len(raw) <= 16777216, "whole generated report',"full generated-proof bound"],
['len(stream_inputs) == 14',"complete fourteen-stream census"],
['b"".join(row[1] for row in stream_inputs) == zip_raw',"independent complete ZIP reassembly"],
['R.binary_chunks(name, raw, role)',"unchanged complete original twelve-field codec invoked"],
['before == after and metadata == metadata_after',"all before/after official metadata preserved"],
['stable(zip_path, contract["zip"]) == (zip_raw, zip_physical)',"whole physical ZIP unchanged through receipt"],
['physical == row["physical"]',"whole source physical custody retained"],
['save_raw(output / "failure.txt"',"full failure traceback preserved"],
['save(output / "result.json", report)',"complete terminal reader result preserved"],
['raw_Owner_memory_not_collected_by_original_observer=True',"original absence of raw process memory explicit"],
['numeric_failure_cause=None',"no inferred F64 cause"],
['actual_case_results_decoded=False',"transport does not pretend case interpretation"],
['qualification="TRANSPORT_ONLY"',"no application qualification transfer"]
])ok(driver.includes(needle),label);
ok(driver.indexOf('encoded_total <= limits["maximum_encoded_characters"]')<driver.indexOf('print(json.dumps(dict(status="BEGIN_FIXED_ORIGINAL_ADAM16_ZIP_RELAY"'),"all populations checked before first stdout part");
ok(driver.includes('if args.check_only:')&&driver.includes('else:\n            token = os.environ.get("GITHUB_TOKEN", "")'),"source-only path never calls download");
ok(!driver.includes("subprocess")&&!driver.includes("Popen")&&!driver.includes("os.system")&&!driver.includes("extractall")&&!driver.includes("tar.extract"),"no process or archive execution");
ok((driver.match(/= module\(/g)||[]).length===3,"only three fixed source helper imports");
const app=JSON.parse(get("original_application_contract.json")),cases=JSON.parse(get("original-cases.json"));
ok(eq(pin(get("original-cases.json")),app.fixed_case_source),"complete original case fixture identity");
ok(cases.expected_case_count===16&&cases.cases.length===16&&cases.expected_cycle_count===128&&cases.expected_snapshot_count===3104,"unchanged original sixteen cases and expected population");
ok(eq(c.original_case_names,cases.cases.map((v,ordinal)=>({ordinal,name:v.name}))),"complete original case names and ordinals");
for(const name of ["requests.frames.bin","responses.frames.bin","stderr.bin","stdout-after-eof.bin","transport.json","frames.json","report.json"])ok(body(driver,"original_case_availability").includes('"'+name+'"'),"complete original case file category "+name);
ok(get("original_public_wire.py").includes("b'HTOWNR01'")&&get("original_public_wire.py").includes("b'HTOWNS01'")&&get("original_public_wire.py").includes("process_memory_accessed=False"),"Owner protocol frames preserved separately from absent process-memory observation");
const stdout=JSON.parse(input.complete_original_archive_stdout),line=stdout.selected_complete_original_lines[0];
ok(stdout.complete_original_log.blob_sha===input.original_complete_job_log.blob_sha&&eq({bytes:stdout.complete_original_log.bytes,sha256:stdout.complete_original_log.sha256},{bytes:input.original_complete_job_log.bytes,sha256:input.original_complete_job_log.sha256}),"entire original log identity from prior whole read");
const start=line.complete_original_line.indexOf("{"),parsed=JSON.parse(line.complete_original_line.slice(start));
ok(eq(parsed,line.parsed_complete_stdout),"entire selected original log line is retained");
ok(eq(parsed.archive,c.gzip)&&parsed.complete_files===310&&parsed.original_application_status==="INCOMPLETE_OR_FAILED"&&parsed.qualification==="TRANSPORT_ONLY","original inner gzip and failure census");

const run=JSON.parse(input.original_run.raw),jobs=JSON.parse(input.original_jobs.raw),arts=JSON.parse(input.original_artifacts.raw);
function admit(r,j,a,one){
if(!(r.id===c.run_id&&r.head_sha===c.run_head&&r.repository.full_name===c.repository&&r.head_repository.full_name===c.repository&&r.repository.id===c.repository_id&&r.head_repository.id===c.repository_id&&r.workflow_id===c.workflow_id&&r.run_attempt===1&&r.event==="push"&&r.head_branch===c.branch&&r.path===c.original_workflow&&r.status==="completed"&&r.conclusion==="failure"))return false;
if(!(Number.isInteger(j.total_count)&&j.total_count===1&&j.jobs.length===1))return false;
const x=j.jobs[0];if(!(x.id===c.job_id&&x.run_id===r.id&&x.head_sha===c.run_head&&x.run_attempt===1&&x.name==="native"&&x.head_branch===c.branch&&x.status==="completed"&&x.conclusion==="failure"&&eq(x.steps,c.complete_original_steps)))return false;
if(!(Number.isInteger(a.total_count)&&a.total_count===2&&a.artifacts.length===2&&eq(a.artifacts,c.complete_original_artifacts)&&eq(a.artifacts.filter(v=>v.id===c.artifact_id),[c.complete_fixed_artifact])))return false;
const f=c.complete_fixed_artifact;
if(!(f.id===c.artifact_id&&f.expired===false&&f.size_in_bytes===c.zip.bytes&&f.digest==="sha256:"+c.zip.sha256&&f.workflow_run.id===c.run_id&&f.workflow_run.head_sha===c.run_head&&f.workflow_run.repository_id===c.repository_id&&f.workflow_run.head_repository_id===c.repository_id&&f.workflow_run.head_branch===c.branch))return false;
return one===undefined||eq(one,c.complete_fixed_artifact);
}
ok(admit(run,jobs,arts,c.complete_fixed_artifact),"whole real original failure metadata accepted by the finite source port");
const copy=v=>JSON.parse(JSON.stringify(v));
const trials=[
["queued parent",a=>{a[0].status="queued";a[0].conclusion=null;}],
["false parent success",a=>{a[0].conclusion="success";}],
["wrong parent head",a=>{a[0].head_sha="0".repeat(40);}],
["wrong original attempt",a=>{a[0].run_attempt=2;}],
["different workflow",a=>{a[0].workflow_id++;}],
["false job success",a=>{a[1].jobs[0].conclusion="success";}],
["missing original step",a=>{a[1].jobs[0].steps.pop();}],
["missing sibling artifact",a=>{a[2].artifacts.pop();a[2].total_count=1;}],
["wrong complete ZIP bytes",a=>{a[2].artifacts.find(v=>v.id===c.artifact_id).size_in_bytes++;}],
["wrong complete ZIP SHA",a=>{a[2].artifacts.find(v=>v.id===c.artifact_id).digest="sha256:"+"0".repeat(64);}],
["wrong direct artifact",a=>{a[3].id++;}],
["changed direct expiry",a=>{a[3].expired=true;}]
];
for(const [label,change]of trials){const a=[copy(run),copy(jobs),copy(arts),copy(c.complete_fixed_artifact)];change(a);const rejected=!admit(...a);ok(rejected,"targeted actual-metadata refusal "+label);negative.push({label,rejected});}
ok(eq(wf.permissions,{contents:"read",actions:"read"}),"read-only workflow permission boundary");
ok(Object.keys(wf.jobs).length===1&&Object.keys(wf.jobs)[0]==="relay","one receiver job");
const job=wf.jobs.relay;
ok(job["runs-on"]==="ubuntu-24.04"&&job["timeout-minutes"]===30,"bounded original Linux receiver platform");
ok(job.steps.length===4&&!Object.hasOwn(job,"env")&&!Object.hasOwn(wf,"env"),"four steps and only valid step-level credential environment");
ok(job.steps[0].with["persist-credentials"]===false&&job.steps[0].with.ref==="$"+"{{ github.sha }}","exact source head with no persisted API credential");
ok(job.steps[0].with["sparse-checkout"]===input.namespace+"\n"+input.workflow_path,"complete sole source namespace checkout");
ok(job.steps[2].env.GITHUB_TOKEN==="$"+"{{ github.token }}"&&Object.keys(job.steps[2].env).length===1,"token confined to actual readonly receipt step");
ok(job.steps[1].run.includes("python3.12 -I -S -B")&&job.steps[1].run.includes("--check-only"),"isolated actual source preflight before receipt");
ok(job.steps[2].run.includes("--output")&&!job.steps[2].run.includes("--check-only"),"actual complete original ZIP entry");
ok(job.steps[3].if==="always()"&&job.steps[3].with["include-hidden-files"]===true&&job.steps[3].with["if-no-files-found"]==="error","complete always archive retains failures");
ok(!JSON.stringify(wf).includes("continue-on-error"),"no receipt or upload result ignored");
const found=job.steps[1].run.match(/pins=([\s\S]*?)\nfields=/);ok(!!found,"entire embedded workflow source pin dictionary");
const pins=JSON.parse(found[1]);ok(Object.keys(pins).length===22,"all twenty-two namespace files pinned");
for(const [path,want]of Object.entries(pins))ok(eq(pin(output.files[path]),want),"complete workflow pin "+path);
ok(eq(wf.on.push.paths,[input.workflow_path,input.namespace+"/**"]),"reports-only followups do not trigger duplicate receipt");
return {schema:"heptatorch.adam16.actual50498695624.finite-source-review.v1",
status:"PASS_COMPLETE_SOURCE_INTERFACES_ONLY",checks:checks.length,complete_checks:checks,
targeted_actual_metadata_refusals:negative,production_files:output.roster,original_limits:c.limits,
original_run:c.run_id,original_job:c.job_id,original_artifact:c.artifact_id,
original_failure_preserved:true,Python_executed:false,ZIP_received:false,
native_or_Torch_executed:false,numeric_failure_cause:null};
}