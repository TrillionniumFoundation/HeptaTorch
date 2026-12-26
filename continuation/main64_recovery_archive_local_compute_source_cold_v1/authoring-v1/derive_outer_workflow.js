(function deriveBoundTail(H,X){
"use strict";let checks=0;
function need(x,m){checks++;if(!x)throw Error(m);}
function same(a,b){if(Object.is(a,b))return true;if(a===null||b===null||typeof a!==typeof b||typeof a!=="object")return false;if(Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a),bk=Object.keys(b);if(ak.length!==bk.length)return false;return ak.every((k,i)=>(!Array.isArray(a)||k===bk[i])&&Object.prototype.hasOwnProperty.call(b,k)&&same(a[k],b[k]));}
function id(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function verify(v){need(v&&v.pin&&typeof v.raw==="string"&&same(id(v.pin),H.identity(v.raw)),"entire fixed authority");}
function constant(raw,name){const m=raw.match(new RegExp("^"+name+" = (.*)\\n","m"));need(m&&raw.split(m[0]).length===2,"unique header "+name);return {raw:m[0],value:JSON.parse(m[1])};}
function apply(raw,ops,reverse){for(const op of reverse?[...ops].reverse():ops){const a=reverse?op.after:op.before,b=reverse?op.before:op.after;need(raw.split(a).length===2,"unique literal "+op.name);raw=raw.replace(a,b);}return raw;}
function makeProgram(before,path){verify(before);const ops=[{name:"PREFIX",before:constant(before.raw,"PREFIX").raw,after:"PREFIX = "+JSON.stringify(NS+"outer-source-adapter-v1/")+"\n"},...["COLD","COLD_INPUT","FINITE_STDOUT_TESTS"].map((n,i)=>({name:n,before:constant(before.raw,n).raw,after:n+" = "+JSON.stringify([X.Q.pin,X.QI.pin,X.tests.pin][i])+"\n"}))];const raw=apply(before.raw,ops,false);need(apply(raw,ops,true)===before.raw,"whole program inverse");const a=before.raw.search(/^def /m),b=raw.search(/^def /m);need(a>=0&&b>=0&&raw.slice(b)===before.raw.slice(a),"all actual function definitions remain identical");const functions=[...raw.matchAll(/^def (\w+)\(/gm)].map(m=>m[1]);return {pin:{path,...H.identity(raw)},raw,operations:ops,unchanged_functions:functions,unchanged_suffix_identity:H.identity(raw.slice(b))};}
function validPin(p){need(p&&Object.keys(p).sort().join(",")==="blob_sha,bytes,path,sha256"&&typeof p.path==="string"&&p.path&&!p.path.startsWith("/")&&!p.path.includes("\\")&&p.path.split("/").every(x=>x&&x!=="."&&x!==".."),"exact repository descriptor");need(Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256),"exact three identities");if(p.bytes===0)need(same(id(p),H.identity("")),"exact empty fixture preserved");}
function union(w,qi,tests){const m=new Map();function add(p){validPin(p);const old=m.get(p.path);need(!old||same(old,p),"no conflicting runtime identity");m.set(p.path,p);}for(const p of [...donor.files,...qi.files])add(p);for(const p of [w.previous_observing_workflow,w.previous_observing_preflight,w.previous_observing_workflow_input,...Object.values(w.programs),w.inputs.cold,tests,stdoutBefore,contractPin])add(p);const old=new Map(before.files.map(p=>[p.path,p]));return [...m.keys()].sort().map(path=>{const p=m.get(path),o=old.get(path);return o&&same(o,p)?o:p;});}
function census(files){return {file_count:files.length,python_count:files.filter(p=>p.path.endsWith(".py")).length,full_file_bytes:files.reduce((n,p)=>n+p.bytes,0)};}
const NS="continuation/main64_recovery_archive_local_compute_source_cold_v1/";need(X.namespace===NS,"fixed successor namespace");
for(const k of ["Outer","PF","W","donor","oldQI","Q","QI","tests","YAML"])verify(X[k]);
const before=JSON.parse(X.W.raw),donor=JSON.parse(X.donor.raw),oldQI=JSON.parse(X.oldQI.raw),QI=JSON.parse(X.QI.raw);
need(JSON.stringify(before,null,2)+"\n"===X.W.raw,"complete original W serialization");
need(same(before.programs.cold,oldQI.program)&&same(before.inputs.cold,X.oldQI.pin),"actual old Q/QI");
const stdoutBefore=constant(X.Outer.raw,"STDOUT_BEFORE_Q").value,contractPin=constant(X.Outer.raw,"ARCHIVE_COLLECTOR_CONTRACT").value;
need(same(stdoutBefore,constant(X.PF.raw,"STDOUT_BEFORE_Q").value)&&same(contractPin,constant(X.PF.raw,"ARCHIVE_COLLECTOR_CONTRACT").value),"two unchanged collector/test roles");
const oldTests=constant(X.Outer.raw,"FINITE_STDOUT_TESTS").value;
need(same(oldTests,constant(X.PF.raw,"FINITE_STDOUT_TESTS").value),"two old finite test roles");
const oldUnion=union(before,oldQI,oldTests);need(same(oldUnion,before.files),"complete old W actual union");
const oldC=census(oldUnion);for(const k of Object.keys(oldC))need(before[k]===oldC[k],"original W "+k);
const Outer=makeProgram(X.Outer,NS+"outer-source-adapter-v1/workflow.py"),PF=makeProgram(X.PF,NS+"outer-source-adapter-v1/preflight.py");
need(Outer.unchanged_functions.length===16&&PF.unchanged_functions.length===9,"all twenty-five original definitions");
const W=JSON.parse(X.W.raw);W.programs.cold=X.Q.pin;W.programs.workflow=Outer.pin;W.programs.preflight=PF.pin;W.inputs.cold=X.QI.pin;W.files=union(W,QI,X.tests.pin);Object.assign(W,census(W.files));
const changed=Object.keys(before).filter(k=>JSON.stringify(before[k])!==JSON.stringify(W[k]));need(same(changed.slice().sort(),["programs","inputs","files","file_count","python_count","full_file_bytes"].sort()),"only six W complete fields");
const operations=changed.map(k=>({path:[k],before:before[k],after:W[k]}));const restored=JSON.parse(JSON.stringify(W));for(const o of operations)restored[o.path[0]]=o.before;need(JSON.stringify(restored,null,2)+"\n"===X.W.raw,"whole W inverse including all key ordering");
const wRaw=JSON.stringify(W,null,2)+"\n",wPin={path:NS+"outer-source-adapter-v1/workflow-input.json",...H.identity(wRaw)};
for(const k of Object.keys(W).filter(k=>!changed.includes(k)))need(JSON.stringify(W[k])===JSON.stringify(before[k]),"entire unchanged W field "+k);
need(W.role_count===536&&W.emission_roles.length===536&&W.priority_roles.length===209&&W.required_success_whole_roles.length===25&&W.console_bytes===2097152&&W.retained_files.length===68,"all roles/retained/transport remain");
need(same(W.budget,QI.budget)&&QI.budget.phase_count===16&&QI.budget.additional_final_SOURCE_batch_run_seconds===600&&QI.budget.additional_final_SOURCE_batch_read_seconds===600,"exact sixteen phases and SOURCE600 unchanged");
const oldMap=new Map(before.files.map(p=>[p.path,p])),newMap=new Map(W.files.map(p=>[p.path,p])),retired=before.files.filter(p=>!newMap.has(p.path)),entered=W.files.filter(p=>!oldMap.has(p.path)),common=W.files.filter(p=>oldMap.has(p.path));for(const p of common)need(JSON.stringify(p)===JSON.stringify(oldMap.get(p.path)),"entire common descriptor including key order");
need(retired.length===9&&entered.length===10&&common.length===1189,"exact nine retired/ten entered/1189 preserved");
const canonical=X.YAML.pin.path;need(canonical===".github/workflows/hia-main4396-observing-source-two-cold.yml","original fixed activation path");
function roster(w,pin){return [canonical,pin.path,...w.files.map(p=>p.path)].sort();}
const oldRoster=roster(before,X.W.pin),newRoster=roster(W,wPin);need(new Set(oldRoster).size===oldRoster.length&&new Set(newRoster).size===newRoster.length,"unique runtime checkout plus two authority paths");
function listBlock(paths,kind){return paths.map(p=>kind==="trigger"?"      - '"+p+"'\n":"            "+p+"\n").join("");}
function indent(raw){need(raw.endsWith("\n"),"full PF final newline");return raw.slice(0,-1).split("\n").map(line=>"          "+line+"\n").join("");}
const oldInputLine='            "$PWD" "$PWD/'+X.W.pin.path+'" "'+X.W.pin.sha256+'" "$MAIN4396_COLD_SCOPE" \\\n';
const newInputLine='            "$PWD" "$PWD/'+wPin.path+'" "'+wPin.sha256+'" "$MAIN4396_COLD_SCOPE" \\\n';
function command(p,w,mode){return "            "+p.path+" --mode "+mode+" \\\n"+'            --repository "$PWD" \\\n'+'            --input "$PWD/'+w.path+'" \\\n'+'            --input-sha256 "'+w.sha256+'" --scope "$MAIN4396_COLD_SCOPE" \\\n';}
const yOperations=[
{name:"exact push path inventory",before:listBlock(oldRoster,"trigger"),after:listBlock(newRoster,"trigger")},
{name:"complete current checkout inventory",before:listBlock(oldRoster,"checkout"),after:listBlock(newRoster,"checkout")},
{name:"complete inline preflight source",before:indent(X.PF.raw),after:indent(PF.raw)},
{name:"preflight actual input path and SHA argument",before:oldInputLine,after:newInputLine},
{name:"supervise actual program and input arguments",before:command(X.Outer.pin,X.W.pin,"supervise"),after:command(Outer.pin,wPin,"supervise")},
{name:"emit actual program and input arguments",before:command(X.Outer.pin,X.W.pin,"emit"),after:command(Outer.pin,wPin,"emit")}
];
const yRaw=apply(X.YAML.raw,yOperations,false);need(apply(yRaw,yOperations,true)===X.YAML.raw,"whole canonical YAML inverse");
need(yRaw.split(indent(PF.raw)).length===2,"exact one full inline PF");
need(yRaw.split(wPin.sha256).length-1===3&&yRaw.split(X.W.pin.sha256).length===1,"only three exact new input SHA shell arguments");
need(newRoster.length===1201&&oldRoster.length===1200,"actual current checkout counts");
return {schema:"heptatorch.archive-local-compute.tail-workflow-binding.v1",status:"STATIC_BOUND_SOURCE_ONLY",Outer,PF,W:{pin:wPin,raw:wRaw,value:W,operations,runtime_delta:{retired,entered,common_paths:common.map(p=>p.path),common_count:common.length,all_common_descriptors_and_key_order_unchanged:true}},YAML:{pin:{path:NS+"workflow-binding-v1/workflow-candidate.yml",...H.identity(yRaw)},activation_path:canonical,raw:yRaw,operations:yOperations,before_checkout:oldRoster,after_checkout:newRoster,retained_files:W.retained_files},checks,Python_calls:0,old_entry_calls:0,SOURCE_calls:0,actual_reader_calls:0,workflow_or_ref_changes:0};
})
