return async function(IO,H,P) {
let checks=0; const inputs=[],raws={},statics={};
function need(v,m){checks++;if(!v)throw Error("Power observed readback: "+m);}
function canon(x){if(x===null||typeof x!=="object")return JSON.stringify(x);if(Array.isArray(x))return"["+x.map(canon).join(",")+"]";return"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";}
function eq(a,b,m){need(canon(a)===canon(b),m);}
function pin3(x){return{blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256};}
function validPin(x){return x&&Number.isSafeInteger(x.bytes)&&x.bytes>=0&&/^[0-9a-f]{40}$/.test(x.blob_sha||"")&&/^[0-9a-f]{64}$/.test(x.sha256||"");}
function three(a,b,m){eq(pin3(a),pin3(b),m);}
async function whole(pin){need(validPin(pin),"whole input identity "+pin.path);const raw=await IO.read(pin);three(H.identity(raw),pin,pin.path);inputs.push(pin);return raw;}
const initialReads=await Promise.allSettled(Object.entries(P.sources).map(async([name,pin])=>[name,await whole(pin)]));
for(const r of initialReads){need(r.status==="fulfilled","all fixed sources read");const[name,raw]=r.value;raws[name]=raw;}
const strict=Function(raws.strict_json+";return createStoppedDiagnosticSourceDecoder")()(H);
const decode=Function(raws.console_decoder+";return decoderFactory")()(H,null);
function parse(raw,label){const p=strict.parseBody(raw);need(p.raw_preserved===true,"raw preserved "+label);return p.value;}
const capture=parse(raws.capture,"capture"),manifest=parse(raws.manifest,"terminal manifest");
eq({run:capture.run,job:capture.job,head:capture.head,run_attempt:capture.run_attempt},{run:51796478080,job:160129559641,head:"925abe07557abfe4e9829b0860a51eafcccce428",run_attempt:1},"exact completed job");
need(capture.log_GET_count===1&&capture.maximum_log_GETs===1&&capture.original_run_conclusion==="success"&&capture.original_job_conclusion==="success"&&capture.qualification_claimed===false,"once-only captured success metadata, no qualification");
eq(capture.terminal.parts,manifest.parts,"ordered complete parts");
eq(capture.terminal.manifest,P.sources.manifest,"fixed manifest pin");eq(manifest.whole_identity,capture.terminal.identity,"whole terminal identity");
let offset=0,terminal="";
for(let i=0;i<manifest.parts.length;i++){const r=manifest.parts[i];need(r.ordinal===i&&r.byte_offset===offset,"part ordinal/offset");terminal+=await whole(r.pin);offset+=r.pin.bytes;}
three(H.identity(terminal),capture.terminal.identity,"complete joined terminal");
const decoded=decode.decode(terminal,"OWNED_LEAF"),headers=new Map(),kinds={},headerUnsafe=[];let packetBytes=0;
for(const original of terminal.split("\n")){
 const line=original.replace(/\x1b\[[0-9;]*m/g,"").replace(/^\ufeff?\d{4}-\d\d-\d\dT\S+Z /,"");
 if(!line.startsWith("OWNED_LEAF-"))continue;const at=line.indexOf(" "),kind=line.slice(11,at);
 if(!["COMPLETE","PART","INDEX_ONLY","MISSING"].includes(kind))continue;
 const p=strict.parseBody(line.slice(at+1));kinds[kind]=(kinds[kind]||0)+1;packetBytes+=H.identity(line+"\n").bytes;
 if(kind==="PART")continue;
 need(typeof p.value.role==="string"&&!headers.has(p.value.role),"one status per original role");headers.set(p.value.role,{kind,value:p.value});
 if(p.unsafe_integer_lexemes.length)headerUnsafe.push({role:p.value.role,kind,unsafe_integer_lexemes:p.unsafe_integer_lexemes});
}
eq(kinds,{COMPLETE:71,PART:113,INDEX_ONLY:332,MISSING:12},"exact frame census");
need(decoded.rows.length===71&&decoded.binary.length===0&&decoded.indexes.length===332&&decoded.missing.length===12,"whole/unavailable body census");
need(packetBytes===2096703&&packetBytes<=2097152,"unchanged shared 2MiB console cap");
const body=new Map(),rowMap=new Map(),parsedKinds={json:0,empty:0,text:0},bodyLexemes=[];
for(const row of decoded.rows){
 need(!rowMap.has(row.role),"unique whole role");three(H.identity(row.raw),row.identity,"whole body "+row.role);rowMap.set(row.role,row);
 if(row.raw===""){body.set(row.role,{format:"empty",value:""});parsedKinds.empty++;continue;}
 if(/^\s*[\{\[]/.test(row.raw)){const p=strict.parseBody(row.raw);body.set(row.role,{format:"json",value:p.value});parsedKinds.json++;if(p.unsafe_integer_lexemes.length)bodyLexemes.push({role:row.role,unsafe_integer_lexemes:p.unsafe_integer_lexemes});}
 else{body.set(row.role,{format:"text",value:row.raw});parsedKinds.text++;}
}
function V(role){const b=body.get(role);need(b&&b.format==="json","whole JSON "+role);return b.value;}
for(const name of["FI","CW","AW","cases","YAML","recovery_selection"])statics[name]=parse(raws[name],"fixed "+name);
const FI=statics.FI,CW=statics.CW,AW=statics.AW,cases=statics.cases.cases,YAML=statics.YAML;
const acquisition=V("acquisition"),paths=acquisition.paths,base="/home/runner/work/_temp/";
const inventory=AW.emission.roles.map(r=>{
 const head=headers.get(r.role);need(head,"fixed original role "+r.role);
 const physical=paths[r.root]+"/"+r.relative;need(physical.startsWith(base)&&!physical.includes("/../"),"fixed physical root");
 const identity=head.kind==="COMPLETE"?head.value.identity:head.kind==="INDEX_ONLY"?head.value.fact.identity:null;
 if(identity)need(validPin(identity),"complete recorded three identity");
 if(head.kind==="COMPLETE")three(rowMap.get(r.role).identity,identity,"whole declared identity");
 else eq(head.kind==="INDEX_ONLY"?head.value.fact.path:head.value.path,physical,"exact captured role path");
 return{role:r.role,root:r.root,relative:r.relative,physical_path:physical,expected_zip_member:physical.slice(base.length),availability:head.kind==="COMPLETE"?"WHOLE_UTF8":head.kind,identity,whole_body_verified:head.kind==="COMPLETE",physical_stat:head.kind==="INDEX_ONLY"?head.value.fact.physical:null};
});
need(inventory.length===415&&headers.size===415,"all415 original roles covered");
const byRole=new Map(inventory.map(x=>[x.role,x])),selection=statics.recovery_selection;
eq(selection.recorded_roles,inventory.map(({physical_stat,...r})=>r),"sealed recovery selection exact role list");
eq(selection.terminal_identity,capture.terminal.identity,"recovery selection exact terminal");
const owners=new Map(),pinnedExtra=new Map();
function walk(x,role){
 if(!x||typeof x!=="object")return;
 if(x.compressed&&validPin(x.compressed)&&validPin(x.raw)&&typeof x.compressed.path==="string"&&/^owners\/[a-f0-9]{64}\.bin\.gz$/.test(x.compressed.path)){
  const member=paths.collector.split("/").pop()+"/native/"+x.compressed.path,e={expected_zip_member:member,compressed_identity:pin3(x.compressed),original_identity:x.raw,observed_in_roles:[]},prior=owners.get(member);
  if(prior){eq(prior.compressed_identity,e.compressed_identity,"recorded Owner gzip identity");eq(prior.original_identity,e.original_identity,"recorded raw Owner identity");}else owners.set(member,e);
  if(!owners.get(member).observed_in_roles.includes(role))owners.get(member).observed_in_roles.push(role);
 }
 if(validPin(x)&&typeof x.path==="string"&&x.path.startsWith(base)){
  const member=x.path.slice(base.length),prior=pinnedExtra.get(member);
  if(prior)three(prior.identity,x,"consistent physical file pin");else pinnedExtra.set(member,{expected_zip_member:member,identity:pin3(x),observed_in_roles:[]});
  if(!pinnedExtra.get(member).observed_in_roles.includes(role))pinnedExtra.get(member).observed_in_roles.push(role);
 }
 for(const value of Object.values(x))walk(value,role);
}
for(const[role,b]of body)if(b.format==="json")walk(b.value,role);
const ownerList=[...owners.values()].sort((a,b)=>a.expected_zip_member.localeCompare(b.expected_zip_member));
const extras=[...pinnedExtra.values()].filter(x=>!inventory.some(r=>r.expected_zip_member===x.expected_zip_member)).sort((a,b)=>a.expected_zip_member.localeCompare(b.expected_zip_member));
eq(ownerList,selection.observed_owner_carriers.files,"visible Owner descriptor list only");eq(extras,selection.extra_outer_process_files,"extra outer process descriptors");
need(owners.size===168&&ownerList.reduce((s,x)=>s+x.compressed_identity.bytes,0)===449610,"visible28-case Owner descriptor census");
const context=acquisition.current_context,entry=V("outer-entry");
eq(context,entry.current_context,"acquisition and outer actual contexts");
eq({run:context.GITHUB_RUN_ID,attempt:context.GITHUB_RUN_ATTEMPT,head:context.GITHUB_SHA,job:context.GITHUB_JOB,repo:context.GITHUB_REPOSITORY},{run:"51796478080",attempt:"1",head:capture.head,job:"portable-pytorch-source-oracle",repo:"TrillionniumFoundation/HeptaTorch"},"real current consumer context");
need(entry.complete===true&&entry.native_numeric_qualification===true&&entry.full_PyTorch_qualification===false,"outer reported limited success");
three(entry.controller_report,byRole.get("controller-report").identity,"outer controller pointer");
need(entry.terminal.all_exact_incarnations_stopped===true,"outer exact incarnations stopped");
const stop=entry.terminal.value;
need(stop.started===true&&stop.exit_code===0&&stop.forced_cleanup===false&&stop.stdout_EOF===true&&stop.stderr_EOF===true,"outer normal completion and EOF");
eq(stop.cleanup_errors,[],"outer cleanup");eq(stop.running_descendants_after_cleanup,[],"outer descendants");eq(stop.terminated_process_groups,[],"outer forced groups");
need(stop.timeout_seconds===18900&&stop.elapsed_seconds>0&&stop.elapsed_seconds<18900,"outer original timeout");
for(const name of["stdout","stderr"]){const a=entry.terminal.complete_streams[name];need(a.bytes===stop[name+"_bytes"]&&a.sha256===stop[name+"_sha256"],"exact outer stream descriptors");}
need(stop.stderr_bytes===0,"outer empty stderr");
const py=stop.argv.indexOf("/usr/bin/python3.12");need(py>0,"actual Python argv");
eq(stop.argv.slice(py,py+4),["/usr/bin/python3.12","-I","-S","-B"],"strict no-site outer");
eq(stop.argv.slice(0,2),["/usr/bin/env","-i"],"explicit outer clean environment");
function argvValue(argv,key){const n=argv.indexOf(key);need(n>=0&&n+1<argv.length,"argv "+key);return argv[n+1];}
eq(argvValue(stop.argv,"--input-sha256"),P.sources.CW.sha256,"actual exact controller input");
eq(argvValue(stop.argv,"--output"),paths.controller,"controller root");
eq(argvValue(stop.argv,"--origin-sha256"),byRole.get("origin").identity.sha256,"external origin SHA");
eq(argvValue(stop.argv,"--producer-checkout"),paths.producer+"/checkout","producer root");
eq(argvValue(stop.argv,"--artifact-root"),paths.acquire+"/artifact","acquired artifact root");
eq(argvValue(stop.argv,"--artifact-archive"),paths.acquire+"/artifact.zip","acquired archive");
eq(argvValue(stop.argv,"--retained-root"),paths.retained+"/checkout","retained root");
const processReport=V("acquisition-processes");eq(processReport.records,acquisition.processes,"whole acquisition embedded receipts agree");
need(acquisition.complete===true&&acquisition.primary_failure===null&&acquisition.status==="PASS_COMPLETE_PARALLEL_REAL_ACQUISITION","completed acquisition");
three(acquisition.input,P.sources.AW,"actual Actions input");
eq(acquisition.original_caps,{artifact:1200,producer:600,retained:600},"original acquisition caps");
eq(acquisition.supervision_caps,{artifact:1230,producer:630,retained:630},"acquisition monitored caps");
need(acquisition.whole_window_seconds===1370&&acquisition.elapsed_seconds<1370,"whole acquisition bound");
const stoppedBranches=[];
for(const role of["artifact","producer","retained"]){
 const x=acquisition.processes[role];
 need(x.exit_code===0&&x.fully_waited===true&&x.all_exact_incarnations_stopped===true&&x.complete_original_streams===true&&x.stdout_EOF===true&&x.stderr_EOF===true,"whole stopped acquisition "+role);
 need(x.forced_cleanup===false&&x.timed_out===false&&x.stream_limit_exceeded===false,"normal acquisition "+role);
 eq(x.cleanup_errors,[],"acquisition cleanup");eq(x.terminated_process_groups,[],"acquisition terminated groups");
 need(x.timeout_seconds===AW.supervision_caps[role]&&x.original_entry_seconds===AW.branch_caps[role],"unchanged acquisition branch timeout");
 need(x.elapsed_seconds>=0&&x.elapsed_seconds<x.timeout_seconds,"acquisition elapsed");
 need(x.secret_environment_saved===false&&x.signed_URL_saved===false,"no saved secret environment or signed URL");
 for(const stream of["stdout","stderr"]){const r=rowMap.get("acquisition-"+role+"-"+stream);need(r,"whole acquisition stream");three(r.identity,x[stream],"acquisition complete original stream");}
 eq(V("acquisition-"+role+"-stdout"),x.original_stdout_value,"standalone acquisition stdout agrees");
 stoppedBranches.push({role,timeout_seconds:x.timeout_seconds,original_entry_seconds:x.original_entry_seconds,elapsed_seconds:x.elapsed_seconds,exit_code:0,stdout:pin3(x.stdout),stderr:pin3(x.stderr),receipt:x.receipt,body_source:"Complete embedded receipt values and standalone streams; separate process.json is INDEX_ONLY."});
}
const artifact=V("github-artifact"),request=acquisition.request;
eq(request.producer,{run_id:51753297089,run_attempt:1,job_id:159990972074,head_sha:"1f0918731eb957a970efb22e9d58900ce719aad5"},"selected producer");
eq(request.artifact,{id:17850008853,name:"frozen-pytorch-cpu-private-imports-51753297089-1"},"selected private-import artifact");
need(artifact.id===request.artifact.id&&artifact.name===request.artifact.name&&!artifact.expired&&artifact.workflow_run.id===request.producer.run_id&&artifact.workflow_run.head_sha===request.producer.head_sha,"whole artifact metadata matches");
need(acquisition.producer_summary.status==="PASS_COMPLETE_STOPPED_REAL_PRODUCER27_CHECKOUT","reported actual27 checkout");
need(acquisition.artifact_summary.exact_source_oracle_qualification===false&&acquisition.producer_summary.exact_source_oracle_qualification===false,"acquisition alone does not grant source qualification");

const initial=V("initial-compile-report"),preflight=V("preflight");
need(initial.status==="PASS_COMPLETE_ACTIONS_COMPILE"&&initial.complete===true&&initial.actual_CPython===true&&initial.actual_HIA===false&&initial.actual_Torch===false,"actual complete initial Python compile");
eq(initial.files,AW.files,"239 actual runtime descriptor records");three(initial.input,P.sources.AW,"initial input");
eq(initial.compiled,AW.files.filter(x=>x.path.endsWith(".py")).map(x=>x.path).sort(),"126 original Python compile paths");
need(preflight.status==="PASS_COMPLETE_PORTABLE_POWER_PREFLIGHT"&&preflight.complete===true&&preflight.actual_CPython===true&&preflight.actual_HIA===false&&preflight.actual_Torch===false,"actual preflight report");
eq(preflight.complete_runtime,CW.files,"220 controller input descriptors");eq(preflight.complete_retained_runtime,CW.retained_files,"68 retained descriptors");
eq(preflight.compiled_python,CW.files.filter(x=>x.path.endsWith(".py")).map(x=>x.path).sort(),"115 controller Python paths");
eq(preflight.compiled_retained_python,CW.retained_files.filter(x=>x.path.endsWith(".py")).map(x=>x.path).sort(),"retained compile path");
for(const[role,head]of Object.entries({current:capture.head,producer:request.producer.head_sha,retained:CW.retained_commit})){
 const r=preflight.heads[role];need(r.exit_code===0&&r.stderr.bytes===0&&r.timeout_seconds===30,"Git HEAD record "+role);three(H.identity(head+"\n"),r.stdout,"exact expected Git HEAD stdout identity "+role);
}
for(const name of["initial","acquire","preflight","execute"]){eq(rowMap.get("driver-"+name+"-exit").raw,"0\n","actual step exit");need(rowMap.get("driver-"+name+"-stderr").identity.bytes===0,"actual empty step stderr");}
const job=YAML.jobs["portable-pytorch-source-oracle"];need(job&&job["timeout-minutes"]===360,"actual job cap");
eq(job.steps.filter(x=>x["timeout-minutes"]!==undefined).map(x=>x["timeout-minutes"]),[7,24,6,316,1,5],"359 minutes original actual steps");
eq(AW.outer_budget.total_step_minutes,359,"actual359 separate from historical357");
const upload=job.steps[job.steps.length-1];need(upload.with["compression-level"]===0&&upload.with["include-hidden-files"]===true,"whole retained artifact configuration");
eq(FI.case_count,37,"37 original recipes");eq(FI.primary_calls,111,"111 original calls");eq(FI.forms,["method","function","operator"],"three original forms");eq(cases.length,37,"complete fixed case population");
eq(FI.source_commit,"31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457","fixed frozen Torch commit");
eq(FI.oracle_build_version,"2.15.0+cpu.frozen31a77fc9","fixed CPU version");
eq(FI.source_runtime,{blob_sha:"86c827b0aca6be4d5d16339d5561e58e693a7b3c",bytes:14699158,sha256:"a6db68ebca65cdb42885885a1c56202950eebe3ef5c8f215fd11990d36dc6c12"},"fixed integrated86 SOURCE");
need(Object.keys(FI.client14).length===14,"fourteen original clients");
need(raws.S.includes("dict(functions=4230, blocks=43460, instructions=199786)")&&raws.S.includes('value["units"] == 53')&&raws.S.includes('value["external_calls"] == 22463'),"fixed profile SOURCE gates in whole support");
need(raws.S.includes('value["all44_original_objects_exact_each"] is True')&&raws.S.includes('value["all108_tool_processes_stopped"] is True')&&raws.S.includes('value["all114_product_instances_read"] is True')&&raws.S.includes('value["all57_products_equal"] is True'),"original profile object/stop/product gates present");
need(raws.A.includes("def project_cases(")&&raws.A.includes("original_records")&&raws.N.includes("def verify_transport(")&&raws.N.includes("def read_native("),"whole original projection/native-reader source");
need(raws.F.includes("imported_origins(")&&raws.F.includes("private_import_probe"),"final reference private origin scanner");
const projection=V("case-projection-index");
need(projection.complete_native_cases===37&&projection.original_report_and_cases_unmodified===true&&projection.qualification===false&&projection.source_status==="PASS_ACTUAL_POWER37_ALL_THREE_PUBLIC_FORMS","reported37 does not replace absent body");
three(projection.source_report,byRole.get("native-report").identity,"native report pointer");need(projection.files.length===37,"37 original projected descriptors");
for(let i=0;i<cases.length;i++){const c=cases[i],r=byRole.get("values-"+c.id);need(r,"original projection role");three(projection.files[i],r.identity,"all37 projection identities");eq(projection.files[i].path,r.physical_path,"all37 projection paths");}
function bytes(hex){need(typeof hex==="string"&&/^(?:[0-9a-f]{2})*$/.test(hex),"canonical captured hex");const a=[];for(let i=0;i<hex.length;i+=2)a.push(parseInt(hex.slice(i,i+2),16));return a;}
function signedValues(hex){const a=bytes(hex);need(a.length%8===0,"i64 logical bytes");const r=[];for(let i=0;i<a.length;i+=8){let v=0n;for(let k=7;k>=0;k--)v=(v<<8n)+BigInt(a[i+k]);r.push(BigInt.asIntN(64,v).toString());}return r;}
function checkMetadata(m,label){
 eq(Object.keys(m).sort(),["dtype","logical_hex","numel","offset","physical_hex","shape","storage_bytes","strides","width"].sort(),label+" full metadata fields");
 need(m.dtype===2&&m.width===8&&Array.isArray(m.shape)&&Array.isArray(m.strides)&&m.shape.length===m.strides.length,label+" I64 shape/stride");
 for(const v of[...m.shape,...m.strides,m.offset,m.storage_bytes,m.numel])need(Number.isSafeInteger(v)&&v>=0,label+" safe exact metadata integers");
 const n=m.shape.reduce((a,b)=>a*b,1);need(n===m.numel&&m.physical_hex.length===m.storage_bytes*2,label+" physical extent");
 const physical=bytes(m.physical_hex);let logical="";
 for(let k=0;k<n;k++){let rest=k,element=m.offset;for(let d=m.shape.length-1;d>=0;d--){const coordinate=rest%m.shape[d];rest=Math.floor(rest/m.shape[d]);element+=coordinate*m.strides[d];}need(element>=0&&element*8+8<=physical.length,label+" original address bounds");logical+=m.physical_hex.slice(element*16,element*16+16);}
 eq(logical,m.logical_hex,label+" original logical bytes from physical storage");return signedValues(logical);
}
function checkSnapshot(s,label){
 eq(checkMetadata(s.metadata,label),s.signed_values,label+" exact signed integer lexemes");need(s.version===0&&s.witness.version_row[2]===s.version,label+" recorded version");
 eq(s.witness.data_hex,s.metadata.physical_hex,label+" recorded physical witness");
 eq([s.witness.descriptor[24],s.witness.descriptor[27],s.witness.descriptor[28],s.witness.descriptor[40]],[s.handle,s.storage,s.version_handle,s.incarnation],label+" recorded Tensor/Storage/Version/incarnation");
 need(validPin(s.owner.compressed)&&validPin(s.owner.raw)&&s.owner.live===1&&s.owner.length===s.owner.raw.bytes,label+" Owner descriptor only");
}
function broadcast(a,b){const n=Math.max(a.length,b.length),x=Array(n-a.length).fill(1).concat(a),y=Array(n-b.length).fill(1).concat(b);return x.map((v,i)=>{need(v===y[i]||v===1||y[i]===1,"original broadcast compatibility");return v===1?y[i]:v;});}
const caseResults=[],unreadCases=[],referenceCorroboration=[],beforeCorroboration=[];
let operationCount=0,numericWords=0,referenceCases=0,referenceActual=0,referenceBefore=0;
for(let i=0;i<cases.length;i++){
 const c=cases[i],role="values-"+c.id;
 if(!body.has(role)){unreadCases.push({id:c.id,role,identity:byRole.get(role).identity,availability:byRole.get(role).availability});continue;}
 const value=V(role),original=value.original_case,input=original.actual_inputs,records=value.original_records;
 need(value.projection_only===true&&value.new_numeric_qualification===false,"projection existing evidence only");
 three(value.source_report,byRole.get("native-report").identity,"projection native report");three(value.source_case,byRole.get("native-case-"+c.id).identity,"projection original case");
 eq(original.input,c,"whole original recipe "+c.id);need(original.record_first===i*3&&original.record_end===i*3+3&&records.length===3,"original3 call interval");
 eq(original.exact_eight_table_counts,Array(8).fill(0),"recorded eight-table zero counts");need(original.all_public_and_geometry_owners_released===true,"recorded release assertion");
 for(const name of["left","right"]){
  const s=input[name],d=c[name];checkSnapshot(s,c.id+" "+name);
  eq({dtype:s.metadata.dtype,width:s.metadata.width,shape:s.metadata.shape,strides:s.metadata.strides,offset:s.metadata.offset,physical_hex:s.metadata.physical_hex,storage_elements:s.metadata.storage_bytes/8},d,"declared original input geometry");
  eq(input.input_witnesses[String(s.handle)],s.witness,"repeated complete input witness");
 }
 const externalCase=body.has("reference-case-"+c.id)?V("reference-case-"+c.id):null;
 if(externalCase){referenceCases++;eq(externalCase.input,c,"separate reference recipe");eq(externalCase.left,input.left.metadata,"separate reference left");eq(externalCase.right,input.right.metadata,"separate reference right");eq([externalCase.left_version,externalCase.right_version],[0,0],"separate reference input versions");}
 let words=0;const outcomes=[];
 for(let j=0;j<3;j++){
  const record=records[j],form=FI.forms[j],expected=record.expected_reference,result=record.result;
  eq(record.route,{family:"power",case_id:c.id,action:8,name:"pow",opcode:150,method:form},"original public route");
  eq(record.expected_command,[150,1,8,input.left.handle,input.right.handle,0,0,0],"recorded exact command, raw frames unavailable");
  need(record.kind==="reference-success"&&record.status===0&&record.full_input_owned_regions_unchanged===true,"recorded successful original comparison");
  need(expected.action===8&&expected.name==="pow"&&expected.form===form&&expected.status==="success"&&expected.inputs_unchanged===true,"reference action/form/status");
  eq(expected.input_versions_after,[0,0],"reference unchanged input versions");
  checkSnapshot(result,c.id+" "+form);eq(result.metadata,expected.default,"whole projected complete metadata actual/expected");eq(result.signed_values,expected.signed_values,"whole projected exact signed actual/expected");eq(result.version,expected.version,"whole projected result version");
  eq(result.metadata.shape,broadcast(c.left.shape,c.right.shape),"ordinary broadcast result shape");
  need(![input.left.handle,input.right.handle].includes(result.handle)&&![input.left.storage,input.right.storage].includes(result.storage)&&![input.left.version_handle,input.right.version_handle].includes(result.version_handle),"recorded result Tensor/Storage/Version independent");
  need(Number.isSafeInteger(record.frame_start)&&Number.isSafeInteger(record.frame_end)&&record.frame_start<record.frame_end&&record.frame_end<=1891,"recorded frame interval");
  if(externalCase)eq(expected,externalCase.results[j],"separate whole reference result");
  const actualRole="reference-"+c.id+"-"+form+"-actual";
  if(body.has(actualRole)){eq(V(actualRole),expected,"separate whole per-call reference actual");referenceActual++;referenceCorroboration.push({role:actualRole,identity:rowMap.get(actualRole).identity});}
  const beforeRole="reference-"+c.id+"-"+form+"-before";
  if(body.has(beforeRole)){const b=V(beforeRole);eq(b.input,c,"separate before recipe");eq(b.form,form,"separate before form");eq(b.left,input.left.metadata,"separate before left");eq(b.right,input.right.metadata,"separate before right");eq(b.input_versions,[0,0],"separate before versions");referenceBefore++;beforeCorroboration.push({role:beforeRole,identity:rowMap.get(beforeRole).identity});}
  words+=result.signed_values.length;operationCount++;outcomes.push({form,result_version:result.version,result_shape:result.metadata.shape,result_numel:result.metadata.numel,signed_values_match_embedded_reference:true,full_metadata_match_embedded_reference:true,separate_reference_case_whole:!!externalCase,separate_reference_actual_whole:body.has(actualRole),recorded_frame_interval:[record.frame_start,record.frame_end]});
 }
 numericWords+=words;caseResults.push({ordinal:i,id:c.id,role,projection_identity:rowMap.get(role).identity,original_case_identity:pin3(value.source_case),original_record_interval:[original.record_first,original.record_end],input_versions:[input.left.version,input.right.version],recorded_eight_table_counts:original.exact_eight_table_counts,operations:outcomes,recorded_signed_result_elements_compared:words,owner_raw_bytes_read:false,raw_transport_frames_read:false});
}
need(caseResults.length===28&&unreadCases.length===9&&operationCount===84&&referenceCases===4&&referenceActual===6&&referenceBefore===2,"exact available original case/call scope");
const transport=V("native-transport");
need(transport.attempted_frames===1891&&transport.completed_frames===1891&&transport.automatic_request_retry===false&&transport.clean_eof===true&&transport.exit_code===0&&transport.error===null&&transport.process_stopped===true,"whole native transport report");
eq(transport.cleanup_errors,[],"native cleanup");eq(transport.binary_before,transport.binary_after,"native binary before/after reported identity");
eq(transport.binary_before,{bytes:16236544,sha256:"108730aa4f4e899e5c0f3c610976f0e44ed6d0e217c634da9b77120c765bad15"},"reported integrated86 native binary");
need(rowMap.get("native-stderr").identity.bytes===0&&rowMap.get("native-stdout-tail").identity.bytes===0,"whole empty native tail streams");
const unseenRequired=["controller-report","functional-report","native-report","reference-report","profile-report","oracle-report","portable-initial-readback","oracle-before","oracle-after","oracle-binding","reference-request","origin","artifact-readback","producer-readback","parallel-preparation"].map(role=>{const r=byRole.get(role);need(r.availability==="INDEX_ONLY","principal body gap "+role);return r;});

return{
 schema:"heptatorch.actual-power-private-import-success.visible-readback.v1",
 status:"PASS_FIXED_CAPTURE_VISIBLE_EVIDENCE_ONLY_COMPLETE_ADMISSION_PENDING_ARTIFACT_RECOVERY",
 complete_visible_evidence_review:true,
 exact_source_CPU_qualification_from_this_reader:false,
 full_37_case_111_call_and_owner_qualification_from_this_reader:false,
 full_PyTorch_qualification:false,current_main64_or_4397_qualification:false,
 authorship:"The reader author reviewed the private-import Power successor and authored earlier portable/M components. This new read-only observation consumes fixed captured bytes, without rerunning or qualifying unread SOURCE, installation, or Owner artifacts.",
 actual_job:{run_id:capture.run,job_id:capture.job,head:capture.head,run_attempt:1,workflow:capture.workflow_path,original_job_conclusion:capture.original_job_conclusion,outer_reported_numeric_qualification:entry.native_numeric_qualification},
 capture:{pin:P.sources.capture,terminal:manifest.whole_identity,manifest:P.sources.manifest,parts:manifest.parts.map(x=>x.pin),new_log_GETs:0,new_artifact_GETs:0,original_log_GETs:1},
 complete_file_accounting:{original_roles:415,whole_utf8:71,whole_binary:0,index_only:332,missing:12,whole_original_bytes:decoded.rows.reduce((s,r)=>s+r.identity.bytes,0),protocol_bytes:packetBytes,protocol_limit_bytes:2097152,protocol_remaining_bytes:2097152-packetBytes,whole_body_formats:parsedKinds,unsafe_integer_body_roles:bodyLexemes.length,unsafe_integer_header_roles:headerUnsafe.length,all_unsafe_integer_lexemes_retained:true},
 source_contract:{FI:P.sources.FI,CW:P.sources.CW,AW:P.sources.AW,cases:P.sources.cases,source_commit:FI.source_commit,expected_CPU_version:FI.oracle_build_version,profile:FI.profile,source_runtime:FI.source_runtime,expected_counts:{functions:4230,blocks:43460,instructions:199786,units:53,external_calls:22463},expected_client14:FI.client14,original_population:{recipes:37,forms:FI.forms,primary_calls:111},actual_profile_report_body:"INDEX_ONLY. Static source bindings and preflight descriptors do not replace the complete runtime profile readback."},
 whole_preflight:{initial_status:initial.status,initial_files:initial.files.length,initial_python_files:initial.compiled.length,controller_status:preflight.status,controller_files:preflight.complete_runtime.length,controller_python_files:preflight.compiled_python.length,retained_files:preflight.complete_retained_runtime.length,three_head_identities_match:true,whole_program_bodies_read_by_this_reader:["S","R","N","F","A"],all_other_runtime_bodies_re_read:false},
 whole_stop_evidence:{outer:{elapsed_seconds:stop.elapsed_seconds,timeout_seconds:stop.timeout_seconds,exit_code:stop.exit_code,all_exact_incarnations_stopped:true,tracked_incarnations:stop.tracked_processes.length,fully_empty_stderr:true,complete_receipt_value_embedded:true,standalone_receipt_body_read:false,receipt:entry.terminal.receipt,streams:entry.terminal.complete_streams},acquisition:stoppedBranches,native_transport_report:{identity:rowMap.get("native-transport").identity,attempted_frames:1891,completed_frames:1891,process_stopped:true,exit_code:0,binary_before_after:transport.binary_before,original_raw_frame_files_read:false},all_functional_and_profile_internal_receipts_independently_checked:false},
 producer_and_artifact:{request,whole_artifact_metadata:artifact,acquisition_status:acquisition.status,reported_producer_checkout_status:acquisition.producer_summary.status,current_origin_identity:byRole.get("origin").identity,current_archive_bytes_read:false,complete_origin_and_portable_installation_proofs_read:false},
 visible_numeric_evidence:{projected_whole_cases:28,projected_whole_original_calls:84,recorded_signed_result_elements_compared:numericWords,separate_whole_reference_cases:referenceCases,separate_whole_reference_actual_files:referenceActual,separate_whole_reference_before_files:referenceBefore,case_results:caseResults,separate_reference_actual_files:referenceCorroboration,separate_reference_before_files:beforeCorroboration,remaining_9_cases:unreadCases,original_report_claimed_cases:projection.complete_native_cases,original_report_claimed_status:projection.source_status,reported_release_and_eight_zero_counts_checked_as_recorded_fields_only:true,no_new_numeric_computation_or_population:true},
 Owner_evidence:{visible_compressed_carrier_descriptors:168,visible_compressed_bytes:449610,raw_body_bytes_read:0,encoded_body_bytes_read:0,complete_memory_or_release_replay:false,raw_identity_not_substituted_for_encoded_identity:true},
 pending_full_admission:{principal_INDEX_ONLY_reports:unseenRequired,need_original_37_cases_and_111_original_reference_calls:true,need_all_original_native_owners_and_frames:true,need_complete_before_after_oracle_and_profile_reads:true,need_complete_all_branch_and_phase_stop_receipts:true,artifact_recovery_selection:P.sources.recovery_selection},
 forbidden_inferences:["Workflow success and the37-case index do not establish independent full report or Owner verification.","The28 projected comparisons cannot establish the remaining9 cases.","Owner descriptors and recorded zero counts cannot replace complete Owner carriers.","A whole transport summary cannot replace raw requests, responses and frame JSONL.","This fixed integrated86/CPU reference run gives no current main64,4397,general PyTorch,F64 or other-population qualification."],
 original_budget:{actual_outer:AW.outer_budget,original_functional:FI.budgets},
 whole_inputs:inputs.slice().sort((a,b)=>a.path.localeCompare(b.path)),whole_input_count:inputs.length,whole_input_bytes:inputs.reduce((s,p)=>s+p.bytes,0),
 parser_pins:{console:P.sources.console_decoder,strict_json:P.sources.strict_json},
 review_checks:checks,
 complete_file_inventory:inventory,
 unsafe_integer_lexemes:{bodies:bodyLexemes,headers:headerUnsafe},
 visible_owner_carriers:ownerList
};
};
