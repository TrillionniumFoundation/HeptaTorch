function composeAggregateParseMaterializer(X,H){
 "use strict";
 const need=(v,m)=>{if(!v)throw Error("Aggregate parse M: "+m);};
 const clone=x=>JSON.parse(JSON.stringify(x));
 const encode=x=>JSON.stringify(x,null,2)+"\n";
 const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
 const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const pin3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const defs=raw=>{const r=[...raw.matchAll(/^def ([A-Za-z_][A-Za-z0-9_]*)\(/gm)];return Object.fromEntries(r.map((x,i)=>[x[1],raw.slice(x.index,i+1<r.length?r[i+1].index:raw.length)]));};
 for(const [name,row]of Object.entries(X)){
  need(same(H.identity(row.raw),pin3(row.pin)),"complete supplied input "+name);
  if(row.pin.path.endsWith(".json"))need(encode(JSON.parse(row.raw))===row.raw,"whole JSON encoding "+name);
 }
 const oldI=JSON.parse(X.oldMI.raw),BI=JSON.parse(X.batchI.raw),baseI=JSON.parse(X.originalMI.raw);
 need(same(oldI.program,X.oldM.pin)&&same(BI.program,X.batch.pin),"actual self roles");
 need(BI.stage_rows.length===9&&BI.stage_rows[8].name==="shared-ua-entry"&&same(oldI.final_source.program,BI.stage_rows[8].program)&&same(oldI.final_source.input,BI.stage_rows[8].input),"same nine-stage final SOURCE");
 need(BI.files.some(p=>same(p,X.helper.pin)),"real helper in batch closure");
 const a=X.oldM.raw.indexOf("\nBATCH = "),b=X.oldM.raw.indexOf("\nFINAL_SOURCE = ",a);
 need(a>=0&&b>a,"whole BATCH boundary");
 const before=X.oldM.raw.slice(a+1,b),batch={program:X.batch.pin,input:X.batchI.pin};
 need(same(JSON.parse(before.slice("BATCH = ".length)),oldI.batch),"original whole BATCH");
 const after="BATCH = "+JSON.stringify(batch,null,4);
 need(before!==after&&X.oldM.raw.split(before).length===2,"one BATCH literal");
 const programRaw=X.oldM.raw.replace(before,after);
 need(programRaw.replace(after,before)===X.oldM.raw&&same(defs(programRaw),defs(X.oldM.raw)),"whole M inverse and all functions");
 const program={path:X.oldM.pin.path,...H.identity(programRaw)};
 const I=clone(oldI);I.program=program;I.batch=batch;
 const roster=new Map();
 function add(p){
  need(p&&Object.keys(p).sort().join(",")==="blob_sha,bytes,path,sha256","complete descriptor keys");
  need(/^[a-f0-9]{40}$/.test(p.blob_sha)&&/^[a-f0-9]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0,"valid descriptor");
  need(!roster.has(p.path)||same(roster.get(p.path),p),"one identity "+p.path);roster.set(p.path,p);
 }
 for(const p of baseI.files)add(p);
 for(const p of BI.files)add(p);
 for(const p of [...Object.values(I.fixed),...Object.values(I.batch),...Object.values(I.final_source),I.original_object_input,I.program])add(p);
 I.files=[...roster.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
 I.file_count=I.files.length;I.python_count=I.files.filter(p=>p.path.endsWith(".py")).length;I.full_file_bytes=I.files.reduce((n,p)=>n+p.bytes,0);
 const fieldEdits=Object.keys(oldI).filter(k=>JSON.stringify(oldI[k])!==JSON.stringify(I[k])).map(key=>({key,before:oldI[key],after:I[key]}));
 const forward=clone(oldI),reverse=clone(I);
 for(const e of fieldEdits)forward[e.key]=clone(e.after);
 for(const e of [...fieldEdits].reverse())reverse[e.key]=clone(e.before);
 const inputRaw=encode(I);
 need(encode(forward)===inputRaw&&encode(reverse)===X.oldMI.raw,"whole JSON byte forward/inverse including key order");
 need(same(Object.keys(oldI).sort(),Object.keys(I).sort()),"same input field domain");
 for(const k of Object.keys(oldI))if(!["program","batch","files","file_count","python_count","full_file_bytes"].includes(k))need(JSON.stringify(oldI[k])===JSON.stringify(I[k]),"unchanged full field "+k);
 need(I.retained_files.length===68&&Object.keys(I.original14_limits).length===14&&same(I.final_census,{functions:4397,blocks:44504,instructions:207471,units:64,external_calls:24068}),"retained68, original14 and actual4397");
 const oldFiles=new Map(oldI.files.map(p=>[p.path,p])),newFiles=new Map(I.files.map(p=>[p.path,p]));
 const delta={removed:oldI.files.filter(p=>!newFiles.has(p.path)),added:I.files.filter(p=>!oldFiles.has(p.path)),replaced:I.files.filter(p=>oldFiles.has(p.path)&&!same(oldFiles.get(p.path),p)).map(p=>({before:oldFiles.get(p.path),after:p})),unchanged:I.files.filter(p=>oldFiles.has(p.path)&&same(oldFiles.get(p.path),p)).length};
 return {program:{pin:program,raw:programRaw,complete_literal:{before,after},unchanged_functions:Object.entries(defs(programRaw)).map(([name,raw])=>({name,identity:H.identity(raw)}))},input:{pin:{path:X.oldMI.pin.path,...H.identity(inputRaw)},raw:inputRaw,value:I,field_edits:fieldEdits,runtime_changes:delta},boundaries:{M_functions_all_unchanged:true,source_all_unchanged:true,native_executed:false,actual_time_fit:false}};
}
