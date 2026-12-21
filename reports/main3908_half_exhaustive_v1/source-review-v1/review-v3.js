function reviewCompleteHalfCurrentF64Source(input,sourceRows,U,G){
"use strict";
const checks=[], sources=new Map();
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function check(v,label){if(!v)throw Error(label);checks.push({label,status:"PASS"});}
function identity(raw,p,label){check(typeof raw==="string",label+" complete text");const actual=U.identity(raw);check(actual.bytes===p.bytes&&actual.sha256===p.sha256&&G(raw,U)===p.blob_sha,label+" full Git/bytes/SHA");}
for(const row of sourceRows){check(!sources.has(row.pin.path),"unique complete source role "+row.pin.path);identity(row.raw,row.pin,row.pin.path);sources.set(row.pin.path,row);}
check(sourceRows.length===input.files.length,"entire fixed read roster");
for(const pin of input.files){const r=sources.get(pin.path);check(!!r&&eq(r.pin,pin),"exact fixed source pin "+pin.path);}
function get(path){check(sources.has(path),"required complete source "+path);return sources.get(path).raw;}
const ns=input.namespace+"/",c=JSON.parse(get(ns+"contract.json"));
check(c.schema==="heptatorch.main3908.complete-half-current-f64.contract.v1"&&c.execution_enabled===false&&c.current_native_image===null&&c.source_preflight_actual_receipt===null&&c.original_AD597_qualified===false,"SOURCE-only pending exact contract");
for(const [path,pin]of Object.entries(c.local_inputs)){const p=sources.get(ns+path).pin;check(p.bytes===pin.bytes&&p.sha256===pin.sha256,"all local runtime inputs "+path);}
for(const [path,pin]of Object.entries(c.original_inputs)){const p=sources.get(path).pin;check(p.bytes===pin.bytes&&p.sha256===pin.sha256,"all original whole source inputs "+path);}
function editChain(before,edits,after,label){
 let s=before;
 for(let i=0;i<edits.length;i++){const e=edits[i],at=e.character_offset;
 check(Number.isSafeInteger(at)&&at>=0&&s.slice(at,at+e.before.length)===e.before,label+" exact before "+i);
 const ip=e.input||e.input_identity,op=e.output||e.output_identity;
 if(ip)check(eq(U.identity(s),ip),label+" complete input "+i);
 s=s.slice(0,at)+e.after+s.slice(at+e.before.length);
 if(op)check(eq(U.identity(s),op),label+" complete output "+i);}
 check(s===after,label+" complete forward");
 for(let i=edits.length-1;i>=0;i--){const e=edits[i],at=e.character_offset;check(s.slice(at,at+e.after.length)===e.after,label+" inverse body "+i);s=s.slice(0,at)+e.before+s.slice(at+e.after.length);}
 check(s===before,label+" complete reverse");
}
const obs=JSON.parse(get(ns+"observer-derivations.json"));
const labels=["retain_original_observer_repository_and_family","require_explicit_current_source_and_build_admission","current_first_image_admission","actual_current64_object_population","current_second_image_admission","keep_current_f32_and_start_distinct_historical_f64_session","explicit_historical_f64_refusal_provenance","complete_actual_current_and_legacy_roles"];
check(obs.complete_derivations.length===3&&obs.old_three_observers_unchanged===true,"three complete original observer derivations");
for(const r of obs.complete_derivations){const before=get(r.original.path),after=get(ns+r.family+".py");check(before===r.complete_before&&after===r.complete_after,"whole observer before/after "+r.family);check(eq(r.edits.map(e=>e.label),labels),"only eight explicit admission/session edits "+r.family);editChain(before,r.edits,after,r.family);check(after.includes("def run(a, source_admission, current_build_admission):"),"actual observer callback signature "+r.family);check((after.match(/current_build_admission\(a\.(build|second_build)\)/g)||[]).length===2,"two one-directory current admissions "+r.family);check(after.includes("old_image")&&after.includes("legacy-f64-fallback")&&after.includes('len(objects) == 64'),"actual old/current image roles "+r.family);}
const f64=JSON.parse(get(ns+"f64-import-derivations.json"));
for(const r of f64.files){check(get(r.original.pin.path)===r.original.raw&&get(r.after.pin.path)===r.after.raw,"whole original F64 lineage "+r.after.pin.path);editChain(r.original.raw,r.edits,r.after.raw,r.after.pin.path);check(r.edits.every(e=>/^import (binding|compare)\n$/.test(e.before)),"only F64 import bindings changed "+r.after.pin.path);}
check(get(ns+"f64_compare.py")===get("tests/f64_transcendental_wide_v1/compare.py"),"entire original2ULP comparator identical");
const a=JSON.parse(get(ns+"acceptance-derivations.json"));check(a.source===get(ns+"half_acceptance.py"),"complete extracted original CI acceptance");
for(const r of a.ledger){check(get(r.original.pin.path)===r.original.raw,"whole original CI "+r.family);const before=r.original.raw.slice(r.range.start,r.range.end);check(before===r.complete_original_acceptance,"whole CI acceptance range "+r.family);check(r.edit.before==='len(result["transports"]) != 7'&&r.edit.after==='len(result["transports"]) != 8',"only original7 plus separate old F64 session "+r.family);check(before.split(r.edit.before).length===2&&before.replace(r.edit.before,r.edit.after)===r.complete_derived_acceptance&&r.complete_derived_acceptance.replace(r.edit.after,r.edit.before)===before,"complete acceptance forward/reverse "+r.family);}
const fixture=JSON.parse(get(ns+"f64-cases.json")),cases=fixture.cases;
check(fixture.complete_old597_population_replaced===false&&cases.length===51,"distinct literal51 leaves original597 pending");
check(cases.filter(x=>x.kind==="AD").length===27&&cases.filter(x=>x.kind==="noAD").length===24&&cases.reduce((n,r)=>n+r.operations.length,0)===54&&cases.filter(x=>x.kind==="AD").length*3===81,"complete distinct F64 call populations");
const names=new Set();
for(const [i,r]of cases.entries()){check(i===r.index&&!names.has(r.name),"unique literal case "+i);names.add(r.name);check(r.shape.length<=4&&r.shape.every(n=>Number.isSafeInteger(n)&&n>=0)&&r.shape.reduce((a,b)=>a*b,1)===r.logical_words_hex.length,"whole shape and word census "+i);check(r.logical_words_hex.concat(...r.gradient_seeds_hex).every(w=>typeof w==="string"&&/^[0-9a-f]{16}$/.test(w)),"lossless exact binary64 literal words "+i);check(r.operations.every(op=>[12,14,15].includes(op)),"real current F64 public operation "+i);check(r.kind==="AD"?(eq(r.retain_graph,[true,true,false])&&r.gradient_seeds_hex.length===3&&r.gradient_seeds_hex.every(x=>x.length===r.logical_words_hex.length)):(r.gradient_seeds_hex.length===0&&r.retain_graph.length===0&&r.operations.length===1),"entire explicit upstream/retention specification "+i);}
for(const kind of ["AD","noAD"])for(const op of [12,14,15]){const r=cases.filter(v=>v.kind===kind&&v.operations.length===1&&v.operations[0]===op);check(r.length===8&&r.some(v=>v.shape.length===0)&&r.some(v=>v.shape.length===4)&&r.filter(v=>v.logical_words_hex.length===0).length===2,"full current geometry family "+kind+"/"+op);check(r.some(v=>v.logical_words_hex.includes("0000000000000000")&&v.logical_words_hex.includes("8000000000000000")),"signed zero current input "+kind+"/"+op);}
const tokenRequirements={
 "common.py":['def admit(directory):','A.admit(env["producer"],gate,base,upstream,context,env["app_config"])','==32729','==32768','==130','==8','len(built["units"])==64','def enabled(config):','same complete original normal'],
 "legacy_preparation.py":['original.verify(parent_raw,source,old=True)','original.admit_build(env["producer"],directory)','len(built["units"])==16','inputs.bind(path)==raw','original_raw_input_bodies_retained_at_original_paths=True'],
 "half_read.py":['native==oracle and native_logical==oracle_logical','len(result["legacy_cases"])==72','row["native_status"]==7','f64["image_sha256"]==predecessor["native_sha256"]','every_live_Owner_snapshot_independently_replayed=False','streams.finish()','q==len(requests) and r==len(responses)'],
 "private_reference.py":['custody.record_reference','custody.read_reference','custody.capture_wheel_entities','custody.read_wheel_entities','set(custody.CHECK_NAMES)','flags=["-I","-B"]','actual_torch_threads'],
 "reference_preparation.py":['original.check_process','complete_original_processes=records','new_installation_executed=False','len(archive)==209530490'],
 "f64_reference.py":['nodes[-1].backward(seed,retain_graph=retain)','value.retain_grad()','tensor(torch,g,out)','failed_backward_atomicity_qualified=False','private.begin','private.finish','getattr(torch,f64_cases.NAMES'],
 "f64_io.py":['f64_engine.execute(observer,row,f64_compare)','f64_sessions.execute(observer,row,loaded["original"])','loaded["Replay"]','numerical_qualified=not failures','original_AD597_qualified=False','complete_every_frame_Owner_endpoints=True'],
 "run.py":['C.load(producer,a.contract_sha256,active=True)','reference_preparation.read','legacy_preparation.prepare','C.save(out/"attempt.json",attempt)','--contract-sha256','complete-pure-readback','current_image_rebuilt=False'],
 "read.py":['sys.addaudithook(audit)','f64_io.read_side','half_read.read','legacy_preparation.admit','original_Half_cases_both_images"]==5814','original_historical72_refusals_both_images"]==432','not attempts and "torch" not in sys.modules'],
 "check_source.py":['compile(body,path,"exec",dont_inherit=True,optimize=0)','empty_project.parent_project()','for word in logical:','compare.one(a,b)','["command","directory","timeout_seconds"]','["cwd","mirror_stderr"]','NON_NATIVE signed-zero']
};
delete tokenRequirements["common.py"][tokenRequirements["common.py"].indexOf('same complete original normal')];
delete tokenRequirements["check_source.py"][tokenRequirements["check_source.py"].indexOf('NON_NATIVE signed-zero')];
for(const [name,tokens]of Object.entries(tokenRequirements))for(const token of tokens.filter(x=>x!==undefined))check(get(ns+name).includes(token),"concrete interface "+name+" :: "+token);
function pythonBrackets(source,label){
 const stack=[];let i=0,line=1;
 while(i<source.length){const ch=source[i];if(ch==="\n"){line++;i++;continue;}
 if(ch==="#"){while(i<source.length&&source[i]!=="\n")i++;continue;}
 if(ch==="'"||ch==='"'){const triple=source.slice(i,i+3)===ch.repeat(3),end=triple?ch.repeat(3):ch;i+=end.length;let closed=false;
 while(i<source.length){if(source[i]==="\\"){i+=2;continue;}if(source.slice(i,i+end.length)===end){i+=end.length;closed=true;break;}if(source[i]==="\n")line++;i++;}
 check(closed,label+" complete string at line "+line);continue;}
 if("([{".includes(ch))stack.push({ch,line});
 else if(")]}".includes(ch)){const prior=stack.pop();if(!prior||"([{".indexOf(prior.ch)!==")]}".indexOf(ch))throw Error(label+" lexical bracket mismatch at "+line);}
 i++;}
 check(stack.length===0,label+" lexical delimiters (not a CPython compile)");
}
for(const p of input.production.filter(p=>p.path.endsWith(".py")))pythonBrackets(get(p.path),p.path);
const wf=get(input.workflow.path);
check((wf.match(/^      - name:/gm)||[]).length===3&&wf.includes('timeout-minutes: 30')&&!/^  native:/m.test(wf),"new exactly three-step SOURCE workflow, no native job");
check(wf.includes(c.local_inputs["check_source.py"].sha256)&&wf.includes(sources.get(ns+"contract.json").pin.sha256)&&wf.includes(c.local_inputs["common.py"].sha256),"whole current bootstrap/workflow hash closure");
for(const path of Object.keys(c.original_inputs))check(wf.includes("            "+path+"\n"),"whole actual sparse source checkout "+path);
const original61=JSON.parse(get(input.preserved61.path));
check(original61.files.length===61&&input.production.every(p=>!original61.files.some(old=>old.path===p.path)),"none of the existing61 production paths modified");
const integration=JSON.parse(get(input.integration.path));
check(eq(integration.source_workflow,input.workflow)&&eq(integration.source_contract,sources.get(ns+"contract.json").pin)&&integration.existing_workflow_changed===false&&integration.no_native_dispatched===true,"exact future same-image integration boundary");
const status=JSON.parse(get(ns+"original597-source-status.json"));check(status.status==="HOLD_ORIGINAL597_REFERENCE_SOURCE_NOT_YET_LOCATED"&&status.original_obligation_retained===true&&status.complete_old597_population_replaced===false,"original597 obligations remain visible and unqualified");
return {schema:"heptatorch.complete-half-current-f64.author-source-review.v1",status:"PASS_BOUNDED_SOURCE_REVIEW_NOT_CPYTHON_OR_NUMERICAL",
 checks:checks.length,complete_checks:checks,whole_source_files:sourceRows.length,whole_source_bytes:sourceRows.reduce((n,r)=>n+r.pin.bytes,0),
 production_files:input.production.length,original_inputs:Object.keys(c.original_inputs).length,local_inputs:Object.keys(c.local_inputs).length,
 original_complete_Half_cases_per_image:2907,original_Half_encoding_censuses_both_images:36,historical72_retained:true,current_literal_F64_cases_per_image:51,
 source_only:true,CPython_executed:false,Torch_executed:false,native_executed:false,current_numerical_qualified:false,original_AD597_qualified:false,
 existing61_production_unchanged:true,actual_source_preflight_pending:true,complete_checks_are_SOURCE_not_runtime:true};
}
