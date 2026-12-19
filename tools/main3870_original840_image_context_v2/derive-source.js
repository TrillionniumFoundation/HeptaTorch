function deriveWide840LegacyStatBoundary(input){
"use strict";
const U=new Function(input.utilities.identity.raw)(),UTF8=new Function(input.utilities.utf8.raw+"\nreturn createStrictUtf8;")()(),Git=new Function("return ("+input.utilities.git_identity.raw+");")()(UTF8);
let checks=0;function need(v,m){checks++;if(!v)throw Error("wide840 legacy physical boundary source: "+m);}
function pin(raw){return{blob_sha:Git.gitBlob(U.utf8(raw)),...U.identity(raw)};}
function full(row,label){need(typeof row.raw==="string","full source text "+label);const p=pin(row.raw);need(p.blob_sha===row.pin.blob_sha&&p.bytes===row.pin.bytes&&p.sha256===row.pin.sha256,"whole source pin "+label);return row.raw;}
for(const[k,v]of Object.entries(input.utilities))full(v,k);
const P=new Function(full(input.json_types,"exact integer JSON")+"\nreturn createWide840JsonTypes;")()(U);
const T=new Function(full(input.public_trace,"unchanged public helper")+"\nreturn createWide840PublicTrace;")()(U,P);
const contextRaw=full(input.context_core,"unchanged current physical gates"),createContext=new Function(contextRaw+"\nreturn createWide840ContextCore;")();
const original=full(input.original_image,"whole original image review");
const actual=P.parse(full(input.complete_original_FAIL,"complete original FAIL"),"whole original actual FAIL").value;
need(actual.status==="FAIL_COMPLETE_RECEIVED112_CASE_SEMANTIC_REVIEW"&&actual.complete_errors.length===1,"one preserved original full FAIL");
const error=actual.complete_errors[0];
need(error.stage==="IMAGE_CONTEXT_COMPLETE"&&error.message==="wide840 saved-public semantic: full original executable physical fields","exact actual error");
need(actual.complete_case_outcomes.length===112&&actual.complete_case_outcomes.every(x=>x.status==="PASS_COMPLETE_ORIGINAL_CASE_PUBLIC12_WIRE_AND_LIFECYCLE_ONLY")&&actual.complete_recomputed_population.difference_count===0,"all original case outcomes kept separate");
const native=JSON.parse(full(input.contracts.native,"fixed native contract")),app=JSON.parse(full(input.contracts.application,"fixed application contract"));
for(const[k,v]of Object.entries(input.original_producers))full(v,"whole producer "+k);
const src=input.original_producers;
need(src.baseline.raw.includes('("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")'),"complete baseline literal six fields");
need(src.baseline.raw.includes('return raw, dict(**identity(raw), mode=stat.S_IMODE(before.st_mode), stat=state(before))')&&src.baseline.raw.includes('return report, dict(executable=image_fact, objects=files)'),"baseline state/read/check_native full return chain");
need(src.native_source.raw.includes('old = inputs.module(base / ORIGINAL_COLD, "main3870_unchanged_original_cold_checks"')&&src.native_source.raw.includes('return old, supervisor'),"native imports complete unchanged baseline");
need(src.native_cold.raw.includes('check_receipt, check_partition, check_native = old.check_receipt, SOURCE_MODULE.check_partition, old.check_native')&&src.native_cold.raw.includes('reports[side], snapshots[side] = check_native(native, contract)')&&src.native_cold.raw.includes('physical_build_files=snapshots'),"native cold exact legacy physical origin");
need(src.application_admission.raw.includes('builds[side],physical[side]=old.check_native(output,c)')&&src.application_admission.raw.includes('physical[side]==cold["physical_build_files"][side]')&&src.application_admission.raw.includes('image_raw,fact=G.read(image,cold["native"])')&&src.application_admission.raw.includes('physical=fact["physical"]')&&src.application_admission.raw.includes('complete_physical_build_files=physical'),"application preserves legacy census and separately reads current physical fields");
need(src.application_common.raw.includes('PHYSICAL=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")')&&src.application_common.raw.includes('before.st_nlink==1'),"original seven-field current image and single-link predicate");
need(src.native_common.raw.includes('STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")'),"current native Inputs are seven-field, must not be globally rewritten");
for(const[name,key]of [["native_common","common.py"],["native_source","source.py"],["native_cold","cold.py"]])need(P.valueEqual({bytes:src[name].pin.bytes,sha256:src[name].pin.sha256},native.local_inputs[key]),"entire native producer contract "+key);
for(const[name,key]of [["application_common","common.py"],["application_admission","build_admission.py"]])need(P.valueEqual({bytes:src[name].pin.bytes,sha256:src[name].pin.sha256},app.local_inputs[key]),"entire application producer contract "+key);
need(P.valueEqual({bytes:src.baseline.pin.bytes,sha256:src.baseline.pin.sha256},native.base_inputs["tools/current_runtime/scoped_main_typed_triangle_cold_v1/cold.py"]),"complete fixed baseline cold pin");
const helper=`function legacyStat(legacy,current,label){
 const fields=["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"];
 T.keys(legacy,fields,"all exact original legacy stat fields "+label);
 T.keys(current,fields.concat(["st_nlink"]),"all independently recorded current physical fields "+label);
 for(const k of fields)T.integer(legacy[k],"exact original legacy stat integer "+k);
 for(const k of fields.concat(["st_nlink"]))T.integer(current[k],"exact current physical integer "+k);
 same(legacy,Object.fromEntries(fields.map(k=>[k,current[k]])),"every original legacy stat field equals independently recorded current field "+label);
 legacy_stat_bindings.push({label,complete_original_legacy_stat:legacy,complete_independently_recorded_current_physical:current,all_six_original_fields_equal:true,original_st_nlink_recorded:false,current_st_nlink:current.st_nlink,missing_original_st_nlink_inferred:false});
}
`;
const edits=[
{before:"let registry=null,closed=false;\n",after:"let registry=null,closed=false;\nconst legacy_stat_bindings=[];\n"+helper},
{before:'same(p.executable.stat,image.physical,"full original executable physical fields");',after:'legacyStat(p.executable.stat,image.physical,"executable/"+side);'},
{before:'same(f.stat,K.originalPhysical("cold/"+side+"/native/"+unit.name+".o"),"all original object stat fields");',after:'legacyStat(f.stat,K.originalPhysical("cold/"+side+"/native/"+unit.name+".o"),"object/"+side+"/"+unit.name);'},
{before:"complete_native_build_reviews:builds,complete_original_phase_terminals:",after:"complete_native_build_reviews:builds,complete_legacy_native_stat_bindings:legacy_stat_bindings,complete_original_phase_terminals:"}
];
let current=original;const ledger=[];
for(const e of edits){const at=current.indexOf(e.before);need(at>=0&&current.indexOf(e.before,at+1)===-1,"unique complete exact edit");const before_source=pin(current);current=current.slice(0,at)+e.after+current.slice(at+e.before.length);ledger.push({...e,character_offset:at,before_source,after_source:pin(current)});}
let global=current,coordinate=current;
for(const e of ledger.slice().reverse()){need(global.split(e.after).length===2,"unique global inverse");global=global.replace(e.after,e.before);need(coordinate.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"whole coordinate inverse");coordinate=coordinate.slice(0,e.character_offset)+e.before+coordinate.slice(e.character_offset+e.after.length);need(P.valueEqual(pin(global),e.before_source)&&P.valueEqual(pin(coordinate),e.before_source),"both complete intermediate inverse identities");}
need(global===original&&coordinate===original,"whole original source restored exactly twice");
need(typeof new Function(current+"\nreturn createWide840ImageReview;")()==="function","complete updated factory compiles without invocation");
need(contextRaw===input.context_core.raw&&current.includes('K.physical(image.physical,image.identity,image.path);same(image.physical,K.originalPhysical("cold/"+side+"/native/heptatorch"),"entire current image physical row");'),"existing complete seven-field image/archive and single-link gates unchanged");
const bindings=[],same=(a,b,m)=>{T.need(P.valueEqual(a,b),m);},test=new Function("T","same","legacy_stat_bindings",helper+"\nreturn legacyStat;")(T,same,bindings);
const a=error.detail.actual,b=error.detail.expected,clone=x=>P.parse(P.canonical(x),"exact controlled actual row").value;
const fields=["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"];
test(a,b,"complete actual first executable");
need(bindings.length===1&&!Object.prototype.hasOwnProperty.call(bindings[0].complete_original_legacy_stat,"st_nlink")&&bindings[0].current_st_nlink===1&&bindings[0].missing_original_st_nlink_inferred===false,"actual row accepted without adding absent link count");
let refusals=0;
function refused(fn,label){let rejected=false;try{fn();}catch(e){rejected=true;}need(rejected,label);refusals++;}
function changed(v){const n=typeof v==="number"?BigInt(v):BigInt(v.exact_integer),next=n+1n;return next<=BigInt(Number.MAX_SAFE_INTEGER)&&next>=BigInt(Number.MIN_SAFE_INTEGER)?Number(next):{exact_integer:String(next)};}
for(const key of fields){const left=clone(a);left[key]=changed(left[key]);refused(()=>test(left,b,"changed legacy "+key),"reject changed actual legacy "+key);const right=clone(b);right[key]=changed(right[key]);refused(()=>test(a,right,"changed observed "+key),"reject changed current "+key);}
for(const key of ["st_dev","st_ctime_ns"]){const x=clone(a);delete x[key];refused(()=>test(x,b,"missing legacy"),"reject missing legacy "+key);}
const extra=clone(a);extra.st_nlink=1;refused(()=>test(extra,b,"invented legacy field"),"reject invented old link field");
const missing=clone(b);delete missing.st_nlink;refused(()=>test(a,missing,"missing current link"),"reject missing actually recorded link");
const invalid=clone(a);invalid.st_mtime_ns=1.5;refused(()=>test(invalid,b,"noninteger stat"),"reject noninteger actual stat");
const link2=clone(b);link2.st_nlink=2;test(a,link2,"legacy six fields do not infer missing nlink");
need(bindings.at(-1).current_st_nlink===2&&bindings.at(-1).original_st_nlink_recorded===false,"separate observed nlink preserved without old inference");
const K=createContext(U,P,T,{app_contract:{},native_contract:{},files:[],original_archive:{complete_files:[]}});
K.physical(b,{bytes:14286848},"original current executable");
refused(()=>K.physical(link2,{bytes:14286848},"original current executable"),"unchanged current executable predicate still rejects two links");
K.physical(link2,{bytes:14286848},"original archive object",false);
return{schema:"heptatorch.main3870.original840.legacy-stat-source-correction.v1",status:"PASS_FINITE_SOURCE_AND_EXACT_CAPTURED_FAILURE_ONLY",checks,helper_checks:T.checks(),refusals,original_source:pin(original),current_source:pin(current),complete_original:original,complete_current:current,complete_edits:ledger,global_inverse_equal:true,coordinate_inverse_equal:true,complete_original_failure:input.complete_original_FAIL.pin,complete_original_error:error,all112_previous_case_outcomes_unchanged:true,original_whole_FAIL_preserved:true,original6_fields:fields,independent_current7_fields:fields.concat(["st_nlink"]),complete_controlled_physical_bindings:bindings,complete_context_core_unchanged:input.context_core.pin,original_current_single_link_predicate_preserved:true,legacy_object_link_count_not_inferred:true,original_native_inputs7_not_changed:true,source_producer_contracts_unchanged:true,original_limits_unchanged:true,actual_context_files_read:0,actual840_reads_repeated:0,actual_context_requalification:"HOLD_REQUIRES_COMPLETE_PINNED_CONTEXT_REVIEW",new_native_or_Torch_executions:0};
}
