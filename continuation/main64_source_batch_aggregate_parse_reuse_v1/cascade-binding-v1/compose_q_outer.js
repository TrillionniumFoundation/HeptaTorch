function composeAggregateParseQOuter(X,H){
"use strict";
const base="continuation/main64_source_batch_aggregate_parse_reuse_v1/";
const need=(ok,msg)=>{if(!ok)throw new Error(msg);};
const clone=x=>JSON.parse(JSON.stringify(x));
const canon=x=>Array.isArray(x)?x.map(canon):(x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x);
const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
const encode=x=>JSON.stringify(x,null,2)+"\n";
const id=(path,raw)=>({path,...H.identity(raw)});
const parse=x=>JSON.parse(x.raw);
const pin=x=>x.pin;
const defs=raw=>{const m=[...raw.matchAll(/^def ([A-Za-z_][A-Za-z0-9_]*)\(/gm)];return Object.fromEntries(m.map((x,i)=>[x[1],raw.slice(x.index,i+1<m.length?m[i+1].index:raw.length)]));};
function edits(raw,changes){
  let text=raw;
  const rows=[];
  for(const [name,value] of changes){
    const r=new RegExp("^"+name+" = [^\\n]+$","gm"),found=[...text.matchAll(r)];
    need(found.length===1,"one complete constant "+name);
    const before=found[0][0],after=name+" = "+JSON.stringify(value);
    need(before!==after,"nonidentity edit "+name);
    rows.push({name,before,after});text=text.replace(before,after);
  }
  let inverse=text;
  for(const row of [...rows].reverse()){need(inverse.split(row.after).length===2,"unique inverse "+row.name);inverse=inverse.replace(row.after,row.before);}
  need(inverse===raw,"complete program inverse");
  need(same(defs(text),defs(raw)),"every original complete function remains identical");
  return {raw:text,edits:rows,functions:Object.keys(defs(raw)).map(name=>({name,before:H.identity(defs(raw)[name]),after:H.identity(defs(text)[name]),unchanged:true}))};
}
function union(groups){
  const map=new Map();
  for(const group of groups)for(const p of group){
    need(p&&typeof p.path==="string"&&Object.keys(p).sort().join(",")==="blob_sha,bytes,path,sha256","complete fixed descriptor");
    need(/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0,"all descriptor identities");
    need(!map.has(p.path)||same(map.get(p.path),p),"no identity conflict "+p.path);
    map.set(p.path,p);
  }
  return [...map.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
}
function finish(I,files){I.files=files;I.file_count=files.length;I.python_count=files.filter(p=>p.path.endsWith(".py")).length;I.full_file_bytes=files.reduce((s,p)=>s+p.bytes,0);}
function fields(a,b){
  need(same(Object.keys(a).sort(),Object.keys(b).sort()),"exact top-level input key set");
  const rows=Object.keys(a).filter(k=>!same(a[k],b[k])).map(key=>({key,before:a[key],after:b[key]}));
  const forward=clone(a),reverse=clone(b);
  for(const e of rows){need(same(forward[e.key],e.before),"whole field before");forward[e.key]=clone(e.after);}
  for(const e of [...rows].reverse()){need(same(reverse[e.key],e.after),"whole field after");reverse[e.key]=clone(e.before);}
  need(encode(forward)===encode(b)&&encode(reverse)===encode(a),"complete JSON forward and inverse");
  return rows;
}
function changes(before,after){
 const a=new Map(before.map(p=>[p.path,p])),b=new Map(after.map(p=>[p.path,p]));
 return {removed:before.filter(p=>!b.has(p.path)),added:after.filter(p=>!a.has(p.path)),replaced:after.filter(p=>a.has(p.path)&&!same(a.get(p.path),p)).map(p=>({before:a.get(p.path),after:p})),unchanged:after.filter(p=>a.has(p.path)&&same(a.get(p.path),p)).length};
}
const oldQI=parse(X.oldQI),oldWI=parse(X.oldWI),oldMI=parse(X.oldMI),newMI=parse(X.newMI),BI=parse(X.batchI),FI=parse(X.sourceI),donorQI=parse(X.donorQI),donorWI=parse(X.donorWI);
for(const key of Object.keys(X)){
 const x=X[key];need(same(H.identity(x.raw),{blob_sha:x.pin.blob_sha,bytes:x.pin.bytes,sha256:x.pin.sha256}),"whole supplied input "+key);
 if(x.pin.path.endsWith(".json"))need(encode(parse(x))===x.raw,"whole canonical JSON "+key);
}
need(same(newMI.batch,{program:pin(X.batch),input:pin(X.batchI)}),"actual M to batch");
need(same(newMI.program,pin(X.newM))&&same(BI.program,pin(X.batch)),"actual executing self roles");
need(same(oldMI.final_source,newMI.final_source)&&same(oldMI.final_source.input,pin(X.sourceI)),"complete final SOURCE authority unchanged");
need(same(oldMI.source82_before,newMI.source82_before)&&same(oldMI.source82_after,newMI.source82_after)&&same(oldMI.client14,newMI.client14),"all actual source and client mappings unchanged");
need(same(oldMI.final_census,newMI.final_census)&&same(oldMI.original14_limits,newMI.original14_limits)&&same(oldMI.retained_files,newMI.retained_files),"census, all14 limits and retained68 unchanged");
need(newMI.retained_files.length===68&&BI.stage_rows.length===9&&BI.stage_rows[8].name==="shared-ua-entry","original retained and nine-stage route");
need(same(newMI.final_census,{functions:4397,blocks:44504,instructions:207471,units:64,external_calls:24068}),"unchanged actual final census");
need(same(BI.stage_rows[8].program,oldQI.final_source_program)&&same(BI.stage_rows[8].input,oldQI.final_source_input)&&same(BI.stage_rows[8].ready,oldQI.final_source_ready),"actual final stage original authority");
const Q=edits(X.oldQ.raw,[["PREFIX",base+"cold-source-adapter-v1/"],["MATERIALIZER",pin(X.newM)],["MATERIALIZER_INPUT",pin(X.newMI)],["SOURCE_BATCH",pin(X.batch)],["SOURCE_BATCH_INPUT",pin(X.batchI)]]);
Q.pin=id(base+"cold-source-adapter-v1/qualify_two_cold.py",Q.raw);
const QI=clone(oldQI);
QI.program=Q.pin;QI.materializer=pin(X.newM);QI.materializer_input=pin(X.newMI);QI.source_batch_program=pin(X.batch);QI.source_batch_input=pin(X.batchI);
const additions={previous_observing_program:QI.previous_observing_program,previous_observing_input:QI.previous_observing_input,source_batch_program:QI.source_batch_program,source_batch_input:QI.source_batch_input,final_source_program:QI.final_source_program,final_source_input:QI.final_source_input,final_source_derivation:QI.final_source_derivation,final_source_ready:QI.final_source_ready};
finish(QI,union([donorQI.files,newMI.files,BI.files,FI.files,Object.values(additions),[pin(X.newM),pin(X.newMI),Q.pin]]));
const qiRaw=encode(QI),qiPin=id(base+"cold-source-adapter-v1/input.json",qiRaw);
const W=edits(X.oldW.raw,[["PREFIX",base+"outer-source-adapter-v1/"],["COLD",Q.pin],["COLD_INPUT",qiPin]]);
W.pin=id(base+"outer-source-adapter-v1/workflow.py",W.raw);
const PF=edits(X.oldPF.raw,[["PREFIX",base+"outer-source-adapter-v1/"],["COLD",Q.pin],["COLD_INPUT",qiPin]]);
PF.pin=id(base+"outer-source-adapter-v1/preflight.py",PF.raw);
const WI=clone(oldWI);
WI.programs.cold=Q.pin;WI.programs.workflow=W.pin;WI.programs.preflight=PF.pin;WI.inputs.cold=qiPin;
const previous=[WI.previous_observing_workflow,WI.previous_observing_preflight,WI.previous_observing_workflow_input];
finish(WI,union([donorWI.files,QI.files,previous,Object.values(WI.programs),[qiPin]]));
const wiRaw=encode(WI),wiPin=id(base+"outer-source-adapter-v1/workflow-input.json",wiRaw);
need(same(QI.budget,oldQI.budget)&&same(WI.budget,oldWI.budget)&&same(QI.budget,WI.budget),"all original budget fields whole-equal");
need(same(QI.limits,oldQI.limits)&&Object.keys(QI.limits).length===14&&same(QI.build_scope,oldQI.build_scope),"all original14 limits and actual build scope");
need(same(QI.unchanged_original_objects,oldQI.unchanged_original_objects),"whole original52 domain unchanged");
for(const f of ["emission_roles","priority_roles","required_success_whole_roles","actual_context","post_capture","component_derivation","retained_files","qualification","build_scope","source_provider","source_runtime"])need(same(WI[f],oldWI[f]),"whole outer preserved field "+f);
need(WI.emission_roles.length===536&&WI.priority_roles.length===209&&WI.required_success_whole_roles.length===25&&WI.console_bytes===2097152,"all actual role/count/cap gates");
need(wiRaw.length<1048576,"outer input original1MiB cap");
need(Q.raw.slice(Q.raw.indexOf("\ndef "))===X.oldQ.raw.slice(X.oldQ.raw.indexOf("\ndef ")),"Q all function tail");
need(W.raw.slice(W.raw.indexOf("\ndef "))===X.oldW.raw.slice(X.oldW.raw.indexOf("\ndef ")),"outer all function tail");
need(PF.raw.slice(PF.raw.indexOf("\ndef "))===X.oldPF.raw.slice(X.oldPF.raw.indexOf("\ndef ")),"PF all function tail");
return {Q,QI:{pin:qiPin,raw:qiRaw,value:QI,field_edits:fields(oldQI,QI),runtime_changes:changes(oldQI.files,QI.files)},W,PF,WI:{pin:wiPin,raw:wiRaw,value:WI,field_edits:fields(oldWI,WI),runtime_changes:changes(oldWI.files,WI.files)},unchanged_budget:clone(QI.budget),whole_runtime_descriptors_only:true};
}