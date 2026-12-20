function reviewAutogradImporterActualReceipt(input,U,parseExactJSON) {
"use strict";
const checks=[];
function need(ok,label){checks.push({label,passed:!!ok});if(!ok){const e=new Error(label);e.complete_checks=checks;throw e;}}
function canon(v){if(Array.isArray(v))return "["+v.map(canon).join(",")+"]";if(v&&typeof v==="object")return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";return JSON.stringify(v);}
const same=(a,b)=>canon(a)===canon(b);
function parse(raw,label){need(typeof raw==="string",label+" complete UTF8");const r=parseExactJSON(raw);need(r.stats.complete_parse===true,label+" complete strict JSON");return r.value;}
function id(raw,pin,label){need(typeof raw==="string",label+" whole source");const d=U.identity(raw);need(d.bytes===pin.bytes&&d.sha256===pin.sha256,label+" exact bytes/SHA");}
const expected={run:50557650731,job:156000633567,head:"47c4ea3c0f0139a9eb36b333b0fbef45a81dd0f0",attempt:1,workflow:460881298,workflow_path:".github/workflows/hia-public-tensor-autograd-reference-import-preflight.yml",workflow_name:"CPython Autograd three reference importer preflight",repository:"TrillionniumFoundation/HeptaTorch"};
id(input.check_source,{bytes:12811,sha256:"0a76a1d141f8b9f343ce2ac9bd16411e02393be44124d187f25aaf657598a03b"},"published complete checker");
id(input.source_lock,{bytes:9728,sha256:"97a984b744f48ed44dfd805a3ba58eaa4b744178105efd349e00aaa701f632eb"},"published complete source lock");
id(input.workflow_source,{bytes:2914,sha256:"213409be46d326cc765779d8cb3a09114bd5e11a8ae2410c1d72bdd0476468a3"},"published complete workflow");
const lock=parse(input.source_lock,"source lock"),run=parse(input.run,"official run"),jobs=parse(input.jobs,"official jobs"),artifacts=parse(input.artifacts,"official artifacts");
need(run.id===expected.run&&run.head_sha===expected.head&&run.run_attempt===1&&run.workflow_id===expected.workflow&&run.path===expected.workflow_path,"exact receiving run tuple");
need(run.status==="completed"&&run.conclusion==="success"&&run.event==="push","completed successful actual push");
need(run.repository.full_name===expected.repository&&typeof run.head_branch==="string"&&run.head_branch.length>0,"official source repository and branch");
need(jobs.total_count===1&&Array.isArray(jobs.jobs)&&jobs.jobs.length===1,"complete one-job inventory");
const job=jobs.jobs[0];
need(job.id===expected.job&&job.run_id===expected.run&&job.head_sha===expected.head&&job.run_attempt===1,"exact actual job tuple");
need(job.status==="completed"&&job.conclusion==="success"&&job.name==="importers","actual importers job success");
const required=["Check out the complete immutable candidate and before trees","Verify the complete short preflight program and source lock","Execute all three original refusals and corrected real imports","Preserve the complete actual PASS or failure report"];
let prior=0;
for(const name of required){const a=job.steps.filter(x=>x.name===name);need(a.length===1&&a[0].status==="completed"&&a[0].conclusion==="success"&&Number.isInteger(a[0].number)&&a[0].number>prior,"complete original workflow step "+name);prior=a[0].number;}
need(job.steps.every(x=>x.status==="completed"&&x.conclusion==="success"),"actual setup and cleanup completed successfully");
need(artifacts.total_count===1&&artifacts.artifacts.length===1,"complete actual artifact inventory");
const artifact=artifacts.artifacts[0];
need(artifact.name==="hia-autograd-reference-import-preflight-"+expected.run+"-1"&&artifact.expired===false&&Number.isSafeInteger(artifact.id)&&Number.isSafeInteger(artifact.size_in_bytes)&&artifact.size_in_bytes>0,"actual report artifact identity fields");
need(artifact.workflow_run.id===expected.run&&artifact.workflow_run.head_sha===expected.head,"artifact original producing run/head");
need(typeof artifact.digest==="string"&&/^sha256:[0-9a-f]{64}$/.test(artifact.digest),"official original artifact whole digest");
need(typeof input.log==="string"&&input.log.length>0,"full actual official log");
const lines=input.log.split("\n"),found=[];
for(let i=0;i<lines.length;i++){
 let line=lines[i];if(line.endsWith("\r"))line=line.slice(0,-1);
 const m=/^(?:\uFEFF)?([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]+)?Z) AUTOGRAD_IMPORT_PREFLIGHT_RESULT (\{.*\})$/.exec(line);
 if(m)found.push({line:i+1,timestamp:m[1],raw:m[2]+"\n"});
}
need(found.length===1,"unique full actual stdout report record");
const reportRaw=found[0].raw,report=parse(reportRaw,"complete actual CPython report");
need(/^[\x00-\x7f]*$/.test(reportRaw),"producer ensure_ascii report retained exactly");
need(report.schema==="heptatorch.autograd-reference-helper-import-preflight.v1"&&report.status==="PASS_ACTUAL_CPYTHON_THREE_REFERENCE_IMPORTERS_ONLY"&&!Object.prototype.hasOwnProperty.call(report,"failure"),"original narrow PASS with no failure field");
need(report.python.implementation==="cpython"&&/^3\.12\.[0-9]+(?:\s|$)/.test(report.python.version)&&report.python.isolated===1&&report.python.no_site===1&&report.python.dont_write_bytecode===true,"actual CPython 3.12 -I -S -B");
need(report.actual_CI.run_id===String(expected.run)&&report.actual_CI.run_attempt==="1"&&report.actual_CI.head_sha===expected.head&&report.actual_CI.workflow===expected.workflow_name&&report.actual_CI.event==="push","complete report actual CI identity");
need(report.actual_CI.workflow_ref===expected.repository+"/"+expected.workflow_path+"@refs/heads/"+run.head_branch,"actual full workflow ref");
const scope={full_module_imports_required_for_pass:true,original_three_helper_refusals_required:true,run_main_invoked:false,reference_main_invoked:false,pure_read_invoked:false,Torch_executed:false,native_executed:false,numeric_qualification:false,original_failed_run_preserved:true};
need(same(report.scope,scope),"all original scope fields unchanged");
need(same(report.historical_failure,lock.historical_failure),"complete original failure retained");
need(same(report.seven_production_candidates,lock.production_targets)&&report.seven_production_candidates.length===7,"seven exact formal targets unchanged");
const physicalFields=["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"].sort();
function integer(value,label){
 if(typeof value==="number"){need(Number.isSafeInteger(value),label+" exact safe integer");return BigInt(value);}
 need(value&&same(Object.keys(value),["exact_integer"])&&/^-?(?:0|[1-9][0-9]*)$/.test(value.exact_integer),label+" exact original integer lexeme");
 return BigInt(value.exact_integer);
}
function receipt(row,pin,path,label){
 need(row&&same(Object.keys(row).sort(),["bytes","path","physical","sha256"]),label+" complete original receipt fields");
 need(row.bytes===pin.bytes&&row.sha256===pin.sha256&&row.path===path,label+" full identity and actual path");
 need(same(Object.keys(row.physical).sort(),physicalFields),label+" all seven original physical fields");
 const values=Object.fromEntries(physicalFields.map(k=>[k,integer(row.physical[k],label+"/"+k)]));
 need(values.st_size===BigInt(pin.bytes)&&(values.st_mode&61440n)===32768n&&values.st_nlink>0n,label+" regular file exact length and link count");
 need(values.st_dev>=0n&&values.st_ino>=0n,label+" original device/inode integer fields");
}
const names=Object.keys(lock.input_files).sort();
need(names.length===13&&same(Object.keys(report.before).sort(),names)&&same(Object.keys(report.after).sort(),names),"all thirteen exact original input rows before and after");
const first=names[0],firstPath=report.before[first].path;
need(typeof firstPath==="string"&&firstPath.startsWith("/")&&firstPath.endsWith("/"+first),"original source-root physical prefix");
const root=firstPath.slice(0,-first.length-1);
need(root.length>0&&!root.endsWith("/")&&!root.split("/").includes(".."),"one absolute original source root");
for(const name of names){
 receipt(report.before[name],lock.input_files[name],root+"/"+name,"before/"+name);
 receipt(report.after[name],lock.input_files[name],root+"/"+name,"after/"+name);
 need(same(report.before[name],report.after[name]),"all original physical and byte fields unchanged "+name);
}
const ns="tools/public_tensor_autograd_reference_import_preflight_v1";
receipt(report.complete_check_source,U.identity(input.check_source),root+"/"+ns+"/check.py","complete executed checker");
receipt(report.complete_source_lock,U.identity(input.source_lock),root+"/"+ns+"/source-lock.json","complete executed lock");
const relCommon="tests/public_tensor_autograd_reference_v1/common.py",commonPin=lock.candidate_files[relCommon];
need(same(Object.keys(report.complete_common_custody).sort(),["before","candidate"]),"two complete bootstrap common receipts");
for(const kind of ["before","candidate"]){
 const relative=lock[kind+"_root"]+"/"+relCommon;
 receipt(report.complete_common_custody[kind],commonPin,root+"/"+relative,"bootstrap common/"+kind);
 need(same(report.complete_common_custody[kind],report.before[relative]),"bootstrap common complete source custody "+kind);
}
need(Array.isArray(report.original_importer_rejections)&&report.original_importer_rejections.length===3&&Array.isArray(report.corrected_importer_observations)&&report.corrected_importer_observations.length===3,"three original refusals and three corrected observations");
for(let i=0;i<3;i++){
 const expectedImporter=lock.importers[i],old=report.original_importer_rejections[i],now=report.corrected_importer_observations[i];
 need(same(Object.keys(old).sort(),["action","exception","exception_type","expected_refusal","path","traceback"]),"complete original refusal fields "+i);
 need(old.path===expectedImporter.path&&old.action===expectedImporter.action&&old.exception_type==="ValueError"&&old.exception===expectedImporter.original_error&&old.expected_refusal===true,"exact original importer refusal "+i);
 need(typeof old.traceback==="string"&&old.traceback.startsWith("Traceback (most recent call last):\n")&&old.traceback.endsWith("ValueError: "+expectedImporter.original_error+"\n"),"complete original ValueError traceback "+i);
 need(same(Object.keys(now).sort(),["action","helper","helper_root","imported_module","main_invoked","path","source"]),"complete corrected observation fields "+i);
 need(now.path===expectedImporter.path&&now.action===expectedImporter.action&&now.imported_module==="autograd_import_candidate_"+i&&now.main_invoked===false,"corrected real importer mode "+i);
 const relative=lock.candidate_root+"/"+expectedImporter.path;
 receipt(now.source,lock.candidate_files[expectedImporter.path],root+"/"+relative,"actual corrected importer/"+i);
 need(same(now.source,report.before[relative]),"corrected complete source row matches original input "+i);
 receipt(now.helper,commonPin,root+"/"+lock.candidate_root+"/"+relCommon,"actual resolved helper/"+i);
 need(same(now.helper,report.complete_common_custody.candidate)&&now.helper_root===root+"/"+lock.candidate_root,"resolved real helper physical root and complete receipt "+i);
}
for(const row of lock.production_targets){
 const relative=lock.candidate_root+"/"+row.path;
 need(report.before[relative].bytes===row.bytes&&report.before[relative].sha256===row.sha256,"exact deferred production candidate was physically read "+row.path);
}
return {schema:"heptatorch.autograd-import-preflight.complete-actual-receipt.v1",status:"PASS_COMPLETE_ACTUAL_CPYTHON_IMPORTERS_ONLY",checks:checks.length,complete_checks:checks,actual_tuple:expected,complete_source_identities:{checker:U.identity(input.check_source),lock:U.identity(input.source_lock),workflow:U.identity(input.workflow_source)},complete_original_official_identities:{run:U.identity(input.run),jobs:U.identity(input.jobs),artifacts:U.identity(input.artifacts),job_log:U.identity(input.log)},complete_original_report_identity:U.identity(reportRaw),complete_original_report_raw:reportRaw,original_stdout_line:found[0].line,original_stdout_timestamp:found[0].timestamp,actual_original_importer_refusals:3,actual_corrected_complete_imports:3,complete_original_inputs_before_after:13,all_original_physical_fields_exact:true,unsafe_original_integer_lexemes_preserved:true,seven_exact_production_candidates:lock.production_targets,seven_formal_candidates_admitted_by_short_CPython_gate:true,original_failed_run_preserved:lock.historical_failure,artifact_declared_by_official_API:{id:artifact.id,name:artifact.name,bytes:artifact.size_in_bytes,digest:artifact.digest},artifact_ZIP_received:false,formal_paths_or_refs_written:false,long_native_or_reference_gate_executed:false,Torch_executed:false,native_executed:false,numeric_qualification:false};
}
