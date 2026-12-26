(function deriveLocalComputeMaterializerCold(H, X) {
"use strict";
let checks=0;
function need(ok,message){checks++;if(!ok)throw new Error(message);}
function same(a,b){if(Object.is(a,b))return true;if(a===null||b===null||typeof a!==typeof b||typeof a!=="object")return false;if(Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a),bk=Object.keys(b);if(ak.length!==bk.length)return false;if(Array.isArray(a))return ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));return ak.every(k=>Object.prototype.hasOwnProperty.call(b,k)&&same(a[k],b[k]));}
function id(pin){return {blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256};}
function pinOK(pin){need(pin&&typeof pin==="object"&&!Array.isArray(pin)&&Object.keys(pin).sort().join(",")==="blob_sha,bytes,path,sha256","exact descriptor fields");need(typeof pin.path==="string"&&pin.path&&!pin.path.startsWith("/")&&!pin.path.includes("\\")&&pin.path.split("/").every(p=>p&&p!=="."&&p!==".."),"repository path");need(/^[0-9a-f]{40}$/.test(pin.blob_sha)&&/^[0-9a-f]{64}$/.test(pin.sha256)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0,"exact three identities");if(pin.bytes===0)need(same(id(pin),H.identity("")),"exact empty fixture");}
function verify(item){pinOK(item.pin);need(typeof item.raw==="string"&&same(H.identity(item.raw),id(item.pin)),"whole fixed authority "+item.pin.path);}
function json(item){verify(item);const v=JSON.parse(item.raw);need(JSON.stringify(v,null,2)+"\n"===item.raw,"complete canonical JSON preimage "+item.pin.path);return v;}
function named(raw,name){const re=new RegExp("^"+name+" = .*\\n","m"),m=raw.match(re);need(m&&raw.split(m[0]).length===2,"unique whole header "+name);return m[0];}
function apply(raw,operations,reverse){const ops=reverse?[...operations].reverse():operations;for(const op of ops){const a=reverse?op.after:op.before,b=reverse?op.before:op.after;need(typeof a==="string"&&typeof b==="string"&&a!==b&&raw.split(a).length===2,"unique complete literal "+op.name);raw=raw.replace(a,b);}return raw;}
function programs(before,raw,operations,path){need(apply(before.raw,operations,false)===raw,"whole forward program");need(apply(raw,operations,true)===before.raw,"whole inverse program");const a=before.raw.search(/^def /m),b=raw.search(/^def /m);need(a>=0&&b>=0&&raw.slice(b)===before.raw.slice(a),"all actual function bodies unchanged");const names=[...raw.matchAll(/^def (\w+)\(/gm)].map(m=>m[1]);need(names.length===17&&new Set(names).size===17,"exact seventeen original functions");return {pin:{path,...H.identity(raw)},raw,operations,unchanged_functions:names,unchanged_suffix_identity:H.identity(raw.slice(b))};}
function union(groups,prior){const map=new Map();for(const pins of groups)for(const pin of pins){pinOK(pin);const old=map.get(pin.path);need(old===undefined||same(old,pin),"no runtime identity collision "+pin.path);map.set(pin.path,pin);}const previous=new Map((prior||[]).map(p=>[p.path,p]));return [...map.keys()].sort().map(path=>{const pin=map.get(path),old=previous.get(path);return old&&same(old,pin)?old:pin;});}
function inventory(files){return {file_count:files.length,python_count:files.filter(p=>p.path.endsWith(".py")).length,full_file_bytes:files.reduce((s,p)=>s+p.bytes,0)};}
function verifyInventory(value,files){need(same(value.files,files),"complete runtime descriptor union");const c=inventory(files);for(const k of Object.keys(c))need(value[k]===c[k],"actual inventory "+k);}
function delta(before,after){const b=new Map(before.map(p=>[p.path,p])),a=new Map(after.map(p=>[p.path,p]));const common=[],retired=[],entered=[],changed=[];for(const p of before){if(!a.has(p.path))retired.push(p);else if(same(p,a.get(p.path)))common.push({path:p.path,identity:id(p),serialized_key_order_unchanged:JSON.stringify(p)===JSON.stringify(a.get(p.path))});else changed.push({before:p,after:a.get(p.path)});}for(const p of after)if(!b.has(p.path))entered.push(p);need(changed.length===0,"no existing runtime path overwritten");need(common.every(p=>p.serialized_key_order_unchanged),"all common descriptor key orders retained");return {retired,entered,changed,common_count:common.length,common_descriptor_identities:common};}
function jsonOps(before,after,keys){need(Object.keys(before).join("\n")===Object.keys(after).join("\n"),"all input top-level key order retained");const actual=Object.keys(before).filter(k=>JSON.stringify(before[k])!==JSON.stringify(after[k]));need(same(actual.slice().sort(),keys.slice().sort()),"only explicit complete input fields");const ops=actual.map(k=>({path:[k],before:before[k],after:after[k]}));const inverse=JSON.parse(JSON.stringify(after));for(const op of ops)inverse[op.path[0]]=op.before;need(JSON.stringify(inverse,null,2)+"\n"===JSON.stringify(before,null,2)+"\n","whole input inverse including field and pin key order");const forward=JSON.parse(JSON.stringify(before));for(const op of ops)forward[op.path[0]]=op.after;need(JSON.stringify(forward,null,2)+"\n"===JSON.stringify(after,null,2)+"\n","whole input forward");return ops;}
const NS="continuation/main64_recovery_archive_local_compute_source_cold_v1/";
need(X.namespace===NS,"fixed independent successor namespace");
verify(X.M);verify(X.Q);verify(X.oldB);verify(X.newB);
const oldMI=json(X.MI),oldQI=json(X.QI),oldBI=json(X.oldBI),BI=json(X.newBI);
const originalM=json(X.originalMInput),provider=json(X.providerInput),FI=json(X.finalInput),donor=json(X.originalColdInput);
pinOK(X.helper);
need(same(oldMI.program,X.M.pin)&&same(oldQI.program,X.Q.pin),"actual M/Q preimages");
need(same(oldMI.batch,{program:X.oldB.pin,input:X.oldBI.pin}),"actual old Batch two roles");
need(same(oldBI.program,X.oldB.pin)&&same(BI.program,X.newB.pin),"fixed original/new Batch programs");
need(same(oldBI.stage_rows,BI.stage_rows)&&oldBI.stage_rows.length===9,"nine unchanged SOURCE stage authorities");
need(same(oldBI.original14_limits,BI.original14_limits)&&Object.keys(BI.original14_limits).length===14&&oldBI.process_seconds===600&&BI.process_seconds===600,"Batch budget and fourteen limits");
need(BI.files.some(p=>same(p,X.helper)),"fixed helper actually declared");
need(same(oldMI.fixed.original_materializer_input,X.originalMInput.pin)&&same(oldMI.recovery_provider.input,X.providerInput.pin)&&same(oldMI.final_source.input,X.finalInput.pin)&&same(oldQI.previous_observing_input,X.originalColdInput.pin),"actual input authority roles");
function mFiles(mi,batchI,program){return union([originalM.files,batchI.files,provider.files,Object.values(mi.fixed),Object.values(mi.batch),Object.values(mi.final_source),[mi.original_object_input],Object.values(mi.recovery_provider),[program]],oldMI.files);}
verifyInventory(oldMI,mFiles(oldMI,oldBI,X.M.pin));
const newBatch={program:X.newB.pin,input:X.newBI.pin};
const mOperations=[
{name:"PREFIX",before:named(X.M.raw,"PREFIX"),after:'PREFIX = "'+NS+'observing-source-v1"\n'},
{name:"BATCH complete authority",before:"BATCH = "+JSON.stringify(oldMI.batch,null,2)+"\n",after:"BATCH = "+JSON.stringify(newBatch,null,2)+"\n"}];
const M=programs(X.M,apply(X.M.raw,mOperations,false),mOperations,NS+"observing-source-v1/materialize_source.py");
const MI=JSON.parse(JSON.stringify(oldMI));MI.program=M.pin;MI.batch=newBatch;MI.files=mFiles(MI,BI,M.pin);Object.assign(MI,inventory(MI.files));
const miRaw=JSON.stringify(MI,null,2)+"\n",miPin={path:NS+"observing-source-v1/input.json",...H.identity(miRaw)};
const miOperations=jsonOps(oldMI,MI,["program","batch","files","file_count","python_count","full_file_bytes"]);
const miDelta=delta(oldMI.files,MI.files);need(miDelta.retired.length===3&&miDelta.entered.length===4,"M old B/BI/M -> new B/BI/M + helper");
const additionsKeys=["previous_observing_program","previous_observing_input","source_batch_program","source_batch_input","final_source_program","final_source_input","final_source_derivation","final_source_ready","archive_recovery_provider","archive_recovery_provider_input","archive_recovery_driver"];
const stdoutLine=named(X.Q.raw,"SOURCE_STDOUT_ADAPTER");
const stdoutPin=JSON.parse(stdoutLine.slice("SOURCE_STDOUT_ADAPTER = ".length));
function qFiles(qi,mi,bi){return union([donor.files,mi.files,bi.files,FI.files,additionsKeys.map(k=>qi[k]),[qi.materializer,qi.materializer_input,stdoutPin,qi.program]],oldQI.files);}
verifyInventory(oldQI,qFiles(oldQI,oldMI,oldBI));
const qOperations=[
{name:"PREFIX",before:named(X.Q.raw,"PREFIX"),after:'PREFIX = "'+NS+'cold-source-adapter-v1/"\n'},
{name:"MATERIALIZER",before:named(X.Q.raw,"MATERIALIZER"),after:"MATERIALIZER = "+JSON.stringify(M.pin)+"\n"},
{name:"MATERIALIZER_INPUT",before:named(X.Q.raw,"MATERIALIZER_INPUT"),after:"MATERIALIZER_INPUT = "+JSON.stringify(miPin)+"\n"},
{name:"SOURCE_BATCH",before:named(X.Q.raw,"SOURCE_BATCH"),after:"SOURCE_BATCH = "+JSON.stringify(X.newB.pin)+"\n"},
{name:"SOURCE_BATCH_INPUT",before:named(X.Q.raw,"SOURCE_BATCH_INPUT"),after:"SOURCE_BATCH_INPUT = "+JSON.stringify(X.newBI.pin)+"\n"}
];
const Q=programs(X.Q,apply(X.Q.raw,qOperations,false),qOperations,NS+"cold-source-adapter-v1/qualify_two_cold.py");
const QI=JSON.parse(JSON.stringify(oldQI));QI.program=Q.pin;QI.materializer=M.pin;QI.materializer_input=miPin;QI.source_batch_program=X.newB.pin;QI.source_batch_input=X.newBI.pin;QI.files=qFiles(QI,MI,BI);Object.assign(QI,inventory(QI.files));
const qiRaw=JSON.stringify(QI,null,2)+"\n",qiPin={path:NS+"cold-source-adapter-v1/input.json",...H.identity(qiRaw)};
const qiOperations=jsonOps(oldQI,QI,["program","materializer","materializer_input","source_batch_program","source_batch_input","files","file_count","python_count","full_file_bytes"]);
const qiDelta=delta(oldQI.files,QI.files);need(qiDelta.retired.length===5&&qiDelta.entered.length===6,"Q old B/BI/M/MI/Q -> new B/BI/M/MI/Q + helper");
for(const key of ["source82_before","source82_after","client14","source_runtime","manifest_runtime","final_census","final_census_paths","original14_limits","retained_files","qualification","final_source","original_object_input","recovery_provider"])need(JSON.stringify(MI[key])===JSON.stringify(oldMI[key]),"M entire frozen field "+key);
for(const key of ["budget","build_scope","profile","limits","retained_files","qualification","unchanged_original_objects","final_source_program","final_source_input","final_source_derivation","final_source_ready","archive_recovery_provider","archive_recovery_provider_input","archive_recovery_driver"])need(JSON.stringify(QI[key])===JSON.stringify(oldQI[key]),"Q entire frozen field "+key);
need(MI.source82_after&&Object.keys(MI.source82_after).length===82&&Object.keys(MI.client14).length===14&&MI.retained_files.length===68,"source/client/retained population unchanged");
return {schema:"heptatorch.local-computation-materializer-cold-binding.v1",status:"STATIC_SOURCE_BINDING_ONLY",M,MI:{pin:miPin,raw:miRaw,value:MI,operations:miOperations,runtime_delta:miDelta},Q,QI:{pin:qiPin,raw:qiRaw,value:QI,operations:qiOperations,runtime_delta:qiDelta},checks,actual_python_executed:false,actual_SOURCE_executed:false,actual_entry_invoked:false,workflow_activated:false,reference_modified:false,performance_measured:false};
})
