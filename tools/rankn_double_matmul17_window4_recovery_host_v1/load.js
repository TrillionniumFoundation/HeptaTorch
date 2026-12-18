async function loadNative17Window4SeparateRecovery(read,identity){
"use strict";
const NS="tools/rankn_double_matmul17_window4_recovery_host_v1", DEPENDENCIES={"bytes":12762,"sha256":"06c8c737d9077441deff41e816e388e8d469a95a5e4b2b36fdf258da447bb05b"}, DEPENDENCIES_BLOB="57a48ab1c6b1468f400d506f0b2b9f80d8d8f59f";
function need(v,r){if(!v)throw Error("Native17 complete report windows: "+r);}

function canon(v){if(Array.isArray(v))return "["+v.map(canon).join(",")+"]";if(v!==null&&typeof v==="object")return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";return JSON.stringify(v);}

function eq(a,b){return canon(a)===canon(b);}

function pin(raw,want,label){need(typeof raw==="string"||raw instanceof Uint8Array,"whole raw "+label);const got=identity(raw);need(eq(got,want),"whole identity "+label);return got;}

function wholeDerivation(row,original,current){
 pin(original,row.input,"entire derivation parent");pin(current,row.output,"entire derivation candidate");need(row.complete_original_source===original,"whole original source retained");
 let value=original;for(const e of row.edits){pin(value,e.input,e.label+" input");need(typeof e.before==="string"&&e.before.length&&typeof e.after==="string"&&e.after.length&&e.before!==e.after,"literal edit");const at=[];let p=0;while((p=value.indexOf(e.before,p))>=0){at.push(p);p+=e.before.length;}need(at.length===e.count&&eq(e.positions,at.map((x,i)=>({before_byte_offset:x,after_byte_offset:x+i*(e.after.length-e.before.length)}))),"entire byte-coordinate census");value=value.split(e.before).join(e.after);pin(value,e.output,e.label+" output");need(value.split(e.after).length-1===e.count,"unique complete inverse population");}
 need(value===current,"whole forward equality");let global=current,coordinate=current;
 for(const e of [...row.edits].reverse()){need(global.split(e.after).length-1===e.count,"inverse count");global=global.split(e.after).join(e.before);for(const p of [...e.positions].reverse()){const at=p.after_byte_offset;need(coordinate.slice(at,at+e.after.length)===e.after,"whole coordinate inverse");coordinate=coordinate.slice(0,at)+e.before+coordinate.slice(at+e.after.length);}pin(global,e.input,"global inverse");pin(coordinate,e.input,"coordinate inverse");}
 need(global===original&&coordinate===original,"both whole inverses");return{input:row.input,output:row.output,transactions:row.edits.length,complete_forward_equal:true,complete_coordinate_inverse_equal:true,complete_global_inverse_equal:true};
}

need(typeof read==="function"&&typeof identity==="function","explicit complete immutable text reader and identity provider");
const dependencyRaw=await read(NS+"/dependencies.json",DEPENDENCIES,{repository:"TrillionniumFoundation/HeptaTorch",blob:DEPENDENCIES_BLOB});
pin(dependencyRaw,DEPENDENCIES,"whole default dependency manifest");
const dep=JSON.parse(dependencyRaw);
need(dep.schema==="heptatorch.native17.window4.separate-recovery.host-dependencies.v1"&&dep.namespace===NS&&Object.keys(dep.sources).length===34,"exact complete default source population");
const source={};for(const[path,row]of Object.entries(dep.sources)){
 need(row.repository==="TrillionniumFoundation/HeptaTorch"&&/^[0-9a-f]{40}$/.test(row.blob),"immutable exact source locator");
 const raw=await read(path,row.identity,row);pin(raw,row.identity,"complete default source "+path);source[path]=raw;
}
const ledger=JSON.parse(source[NS+"/host-source-ledger.json"]);
const hostDerivation=wholeDerivation(ledger.complete_host_derivation,source[NS+"/original-host-receive.js"],source[NS+"/receive.js"]);
for(const record of[ledger.complete_window_function_derivation,ledger.complete_finish_function_derivation]){
 const prior=record.complete_original_source;need(source[NS+"/original-host-receive.js"].includes(prior),"whole unchanged original function in old host");
 let value=prior;for(const edit of record.edits)value=value.split(edit.before).join(edit.after);
 need(source[NS+"/receive.js"].includes(value),"whole separately derived function in new host");
 wholeDerivation(record,prior,value);
}
const original=Object.fromEntries(Object.entries(dep.sources).filter(([,r])=>r.role==="original").map(([p])=>[p,source[p]]));
const recovery=Object.fromEntries(Object.entries(dep.sources).filter(([,r])=>r.role==="recovery").map(([p])=>[p,source[p]]));
need(Object.keys(original).length===20&&Object.keys(recovery).length===8,"all complete old and new source-admission inputs");
const receiver=new Function("return ("+source[NS+"/receive.js"]+");")()(identity);
const admitted=receiver.admitSources(original),recoveryAdmitted=receiver.admitRecoverySources(admitted,recovery);
const parseStrict=new Function(source["tools/complete_original_job_logs_host_v1/strict-json.js"])();
const utf8=new Function("return ("+source["tools/complete_original_job_logs_host_v1/utf8.js"]+");")()();
pin(source[NS+"/original-semantic-review.js"],ledger.original_semantic_reviewer,"whole original semantic reviewer remains exact");
const reviewOriginalReports=new Function("return ("+source[NS+"/original-semantic-review.js"]+");")()(identity,parseStrict,utf8);
return Object.freeze({receiver,admitted,recoveryAdmitted,reviewOriginalReports,
 originalContractRaw:original["tools/rankn_double_matmul17_proof_parts_v2/source-contract.json"],
 complete_default_source_pins:dep.sources,complete_host_derivation:hostDerivation,
 actual_preparation_received:false,actual_window_received:false,
 original_generic_controls_reexecuted:false,public_qualification:"HOLD"});
}
