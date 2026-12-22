/* Complete finite source replay only; no Python, compiler, native or graph execution. */
function deriveMeanNativeSupport(I,B,H) {
"use strict";
const checks=[];
function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw Error(label);}
function same(a,b){if(a===b)return true;if(a===null||b===null||typeof a!==typeof b||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const x=Object.keys(a).sort(),y=Object.keys(b).sort();return x.length===y.length&&x.every((k,n)=>k===y[n]&&same(a[k],b[k]));}
function ident(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function read(p,label){const raw=B[p.blob_sha];need(typeof raw==="string","whole input present: "+label);need(same(H.identity(raw),ident(p)),"whole three identities: "+label);return raw;}
need(I.schema==="heptatorch.f64.mean-noad.native-support-derivation-input.v1"&&I.status==="SOURCE_ONLY_NOT_EXECUTED","fixed input schema and scope");
need(I.output_prefix==="continuation/f64_mean_noad_v1/native-qualification-v1/","isolated exact target prefix");
const fixture=JSON.parse(read(I.original_fixture,"original fixture"));
const typedOriginal=read(I.original_typed,"original4033 typed");
const component=JSON.parse(read(I.candidate_component,"complete mean component"));
const source=JSON.parse(read(I.source_construction,"complete mean construction"));
need(same(component.changed_functions.map(r=>r.name),["f64ad_accumulate","f64ad_retained_sum","f64permview_plain_v1","f64mixed3128_linear_step","f64clonejoin_previous_backward","sd_permute_tensor","softmin_protocol_previous_command"]),"all seven exact replacement functions");
need(same(component.added_functions.map(r=>r.name),["f64permute_axes_valid_v1","f64permute_grad_alias_v1","f64permute_seed_v1","f64permute_pullback_v1","f64permute_accumulate_v1","f64mean_noad_reduce_v1"]),"all six exact added helpers");
need(same(component.moves,[]),"no provider move");
need(same(component.candidate_units.map(r=>Number(r.name.slice(-2))).sort((a,b)=>a-b),[32,41,42,49,54,58]),"all six exact physical candidate providers");
need(source.schema==="heptatorch.f64.mean-noad.corrected-source-native-fixture-construction.v1","whole construction schema");
need(same(source.main,{core_functions:4011,native_definitions:4039,global_exports:4022,all_calls:45379,external_calls:31812,objects:64}),"all main population fields exact");
need(source.probe.all_calls===45387&&source.probe.external_calls===31819,"separate Owner probe population");
need(source.manifest.name==="f64-mean-noad-native-fixture-v1","fixed manifest name");
need(source.original_function_bodies_unchanged===3998,"all3998 original bodies preserved");
need(same(source.component,I.candidate_component),"construction binds exact complete component");
const rows=[],byRole={};
for(const role of ["prepare","build","admission","typed"]){
 const before=read(I.before[role],role);
 const pin=role==="admission"?fixture.programs.qualifier:role==="typed"?fixture.dependencies.candidate_typed_calls:fixture.programs[role];
 need(same(pin,I.before[role]),"original saved fixture role: "+role);
 const name=role==="admission"?"candidate_admission.py":role==="typed"?"typed_calls_4011.py":role+".py";
 need(I.expected_outputs[role].path===I.output_prefix+name,"exact successor path: "+role);
 let raw=before;const edits=[];
 for(const [old,next,count] of I.operations[role]){
  need(typeof old==="string"&&old.length>0&&typeof next==="string"&&old!==next,"nonempty fixed edit: "+role);
  let start=0,found=0;
  for(;;){const at=raw.indexOf(old,start);if(at<0)break;edits.push({offset:at,before:old,after:next});raw=raw.slice(0,at)+next+raw.slice(at+old.length);start=at+next.length;found++;}
  need(found===count,"complete literal occurrence count: "+role+" "+old);
 }
 let restored=raw;
 for(let n=edits.length-1;n>=0;n--){const e=edits[n];need(restored.slice(e.offset,e.offset+e.after.length)===e.after,"exact inverse span "+role+" "+n);restored=restored.slice(0,e.offset)+e.before+restored.slice(e.offset+e.after.length);}
 need(restored===before,"whole source inverse: "+role);
 need(same(H.identity(raw),ident(I.expected_outputs[role])),"complete output identity: "+role);
 const row={role,before:{...I.before[role],source:before},after:{...I.expected_outputs[role],source:raw},edits,restored:{...H.identity(restored),source:restored},whole_inverse:true};
 rows.push(row);byRole[role]=row;
}
const tail0='    need(len(done) == 4033, "all4005+18+10 complete scoped functions")\n';
const tail1='    need(len(done) == 4038, "all4010+18+10 complete scoped functions")\n';
const tail2='    need(len(done) == 4039, "all4011+18+10 complete scoped functions")\n';
need(byRole.typed.edits.length===1&&byRole.typed.edits[0].offset===3643,"one typed tail at exact original byte3643");
need(typedOriginal.replace(tail0,tail1)===byRole.typed.before.source,"whole original4033 to prior4038 inverse");
need(byRole.typed.after.source.replace(tail2,tail0)===typedOriginal,"whole candidate4039 direct inverse to original4033");
function fixed(raw){const m=raw.match(/^FIXED = json\.loads\(r'''([^\n]*)'''\)$/m);need(m!==null,"entire fixed admission literal");return JSON.parse(m[1]);}
const a=fixed(byRole.admission.before.source),b=fixed(byRole.admission.after.source);
for(const [k,p] of [["candidate_component",I.candidate_component],["source_construction",I.source_construction],["prepare",I.expected_outputs.prepare],["build",I.expected_outputs.build]])need(same(b[k],p),"new fixed actual binding: "+k);
need(same(b.dependencies.candidate_typed_calls,I.expected_outputs.typed),"new fixed typed module binding");
for(const k of ["candidate_source","main","probe"])need(same(b[k],source[k]),"exact whole construction role: "+k);
const changes=["candidate_component","source_construction","prepare","build","dependencies","candidate_source","main","probe"];
for(const k of Object.keys(a))if(!changes.includes(k))need(same(a[k],b[k]),"original admission binding unchanged: "+k);
for(const k of Object.keys(a.dependencies))if(k!=="candidate_typed_calls")need(same(a.dependencies[k],b.dependencies[k]),"original admission dependency unchanged: "+k);
need(same(a.probe.owner_probe,b.probe.owner_probe),"complete original Owner/probe source retained");
need(byRole.prepare.after.source.includes("_typed_candidate_pin = "+JSON.stringify(I.expected_outputs.typed)),"prepare selects exact new typed pin");
need(byRole.prepare.after.source.includes("original4033 and candidate4039 typed-call modules have exact fixed identities"),"original and candidate typed sources both fixed");

const p=byRole.prepare.before.source;
const start=p.indexOf("                _function_header = B.HEADER.match(body)");
const end=p.indexOf("                highest = slots.highest_slot(body)",start);
need(start>=0&&end>start,"original header/entry guard whole span");
const entryGuard=p.slice(start,end);
need(byRole.prepare.after.source.includes(entryGuard),"complete original function/entry name/order/type guard unchanged");
function functions(raw){const m=[...raw.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)];return Object.fromEntries(m.map((x,n)=>[x[1],raw.slice(x.index,n+1<m.length?m[n+1].index:raw.length)]));}
const preserved=[];
for(const [role,names] of [["prepare",["whole"]],["build",["whole","native"]],["admission",["whole","wanted","canonical"]],["typed",["need","pin"]]]){
 const x=functions(byRole[role].before.source),y=functions(byRole[role].after.source);
 for(const name of names){need(x[name]===y[name],"whole original function unchanged: "+role+"."+name);preserved.push({role,name,identity:H.identity(x[name]),source:x[name]});}
}
for(const role of ["prepare","build","admission"]){
 const r=byRole[role];
 need((r.before.source.match(/\b(?:C\.)?need\(/g)||[]).length===(r.after.source.match(/\b(?:C\.)?need\(/g)||[]).length,"no original guard calls removed: "+role);
 need(r.after.source.includes("32768"),"original strict global limit retained: "+role);
 need(!r.after.source.includes("heptatorch.permute-gradient-version."),"new execution schemas fully isolated: "+role);
}
for(const role of ["build","admission"])for(const token of ["8384512","8388608","4096","16777216","130"])need((byRole[role].before.source.match(new RegExp("\\b"+token+"\\b","g"))||[]).length===(byRole[role].after.source.match(new RegExp("\\b"+token+"\\b","g"))||[]).length,"original budget/count token retained: "+role+" "+token);
for(const text of ["structural.check_function(name, body)","highest <= 2047","packing = dict(functions=256, blocks=2560, instructions=8192)","Q.check_inverse(joint, joint_inverse, adapter)"])need(byRole.prepare.after.source.includes(text),"original prepare guard: "+text);
for(const text of ['sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode','runtime_component["changed_methods"] == ["Runtime._load"]','and stderr == b""','old_image_qualification_transferred=False'])need(byRole.admission.after.source.includes(text),"original actual loading guard: "+text);
need(byRole.build.after.source.includes('request = b"HIASTKR1" + struct.pack("<3Q", 64, 5, 0) + b"probe"'),"original Owner link packet unchanged");
need(byRole.prepare.after.source.includes("PASS_ACTUAL_F64_MEAN_NOAD_SOURCE_ONLY")&&byRole.build.after.source.includes("PASS_ACTUAL_F64_MEAN_NOAD_SOURCE_ONLY"),"prepare producer/consumer exact status");
need(byRole.build.after.source.includes("PASS_F64_MEAN_NOAD_TWO_COLD_AND_ORIGINAL_OWNER_PREPARATION")&&byRole.admission.after.source.includes("PASS_F64_MEAN_NOAD_TWO_COLD_AND_ORIGINAL_OWNER_PREPARATION"),"build producer/admission exact status");
need(byRole.admission.after.source.includes("profiles/f64-mean-noad-runtime.json")&&byRole.admission.after.source.includes("mean_application_qualified=False"),"new separate profile with no numerical claim");
return {schema:"heptatorch.f64.mean-noad.complete-native-support-derivation.v1",status:"PASS_FINITE_COMPLETE_SOURCE_DERIVATION_ONLY",
input_identity:H.identity(JSON.stringify(I,null,2)+"\n"),checks,check_count:checks.length,complete_sources:rows,
complete_preserved_functions:preserved,original_entry_parameter_guard:entryGuard,original_typed_source:typedOriginal,
old_fixed_admission:a,new_fixed_admission:b,declared_main:source.main,declared_probe:source.probe,
original_limits_preserved:true,full_graph_recomputed_here:false,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false};
}
