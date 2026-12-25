async function reviewCFGCascade(IO,H,inputPin){
 "use strict";
 let checks=0;const reads=[],cache=new Map();
 function need(x,msg){checks++;if(!x)throw Error("CFG cascade review: "+msg);}
 const canonical=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(canonical).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";
 const equal=(a,b,m)=>need(canonical(a)===canonical(b),m);
 function pin(p){need(p&&Object.keys(p).sort().join(",")==="blob_sha,bytes,path,sha256","complete physical pin");need(typeof p.path==="string"&&!p.path.startsWith("/")&&!p.path.includes("\\")&&p.path.split("/").every(x=>x&&x!=="."&&x!==".."),"safe physical path");need(Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256),"typed identity");if(p.bytes===0)need(p.blob_sha==="e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"&&p.sha256==="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855","exact empty file");}
 async function read(p){pin(p);const key=p.path+"\n"+p.blob_sha;if(cache.has(key))return cache.get(key);const raw=await IO.read(p);equal(H.identity(raw),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256},"whole physical file "+p.path);cache.set(key,raw);reads.push(p);return raw;}
 const riRaw=await read(inputPin),I=JSON.parse(riRaw);
 const before={},after={},upstream={};
 for(const [role,p]of Object.entries(I.before))before[role]=await read(p);
 for(const [role,p]of Object.entries(I.after))after[role]=await read(p);
 for(const [role,p]of Object.entries(I.upstream))upstream[role]=await read(p);
 const manifest=JSON.parse(await read(I.derivation_carrier));
 equal(manifest.logical,I.logical_derivation,"complete logical derivative authority");
 need(manifest.whole_blob_created===false&&I.logical_whole_blob_created===false&&manifest.encoding==="utf8","physical parts only");
 let dRaw="",offset=0;
 for(let i=0;i<manifest.parts.length;i++){const row=manifest.parts[i];need(row.ordinal===i&&row.byte_offset===offset,"contiguous exact parts");const raw=await read(row.pin);dRaw+=raw;offset+=H.identity(raw).bytes;need(row.pin.bytes<=400000,"physical part bound");}
 need(manifest.part_count===manifest.parts.length,"all declared parts");equal(H.identity(dRaw),manifest.whole_identity,"complete derivative three identities");
 equal(manifest.whole_identity,{blob_sha:manifest.logical.blob_sha,bytes:manifest.logical.bytes,sha256:manifest.logical.sha256},"logical manifest identity");
 const D=JSON.parse(dRaw);equal(D.before,I.before,"all original authorities");equal(D.after,I.after,"all exact outputs");equal(D.upstream,I.upstream,"same final helper Batch authority");
 const count=(s,x)=>x.length?s.split(x).length-1:0;
 const sourceProof=[];
 for(const role of ["M","Q","Outer","PF","YAML"]){
  let raw=before[role];const edits=D.program_and_YAML_literal_edits[role];
  for(const e of edits){need(count(raw,e.before)===e.count,"forward literal count "+role);raw=raw.split(e.before).join(e.after);}
  need(raw===after[role],"complete source forward "+role);
  for(const e of [...edits].reverse()){need(count(raw,e.after)===e.count,"inverse literal count "+role);raw=raw.split(e.after).join(e.before);}
  need(raw===before[role],"complete source inverse "+role);
  sourceProof.push({role,literal_groups:edits.length,before:I.before[role],after:I.after[role],whole_forward_equal:true,whole_inverse_equal:true});
 }
 const parsed={};
 for(const role of ["BI","MI","QI","W","OriginalMI","OriginalQI","OriginalW","FI","SD","SR","OI"])parsed["old"+role]=JSON.parse(before[role]);
 for(const role of ["MI","QI","W"])parsed[role]=JSON.parse(after[role]);
 parsed.BI=JSON.parse(upstream.BI);
 const inputProof=[];
 for(const role of ["MI","QI","W"]){
  const old=parsed["old"+role],next=parsed[role],record=D.input_top_level_edits[role],value=JSON.parse(JSON.stringify(old));
  need(JSON.stringify(old,null,2)+"\n"===before[role],"before JSON whole serializer "+role);
  equal(Object.keys(old),Object.keys(next),"complete field order "+role);
  for(const e of record.patches){equal(value[e.key],e.before,"exact before field "+role+"."+e.key);value[e.key]=e.after;}
  need(JSON.stringify(value,null,2)+"\n"===after[role],"full JSON forward "+role);
  for(const e of [...record.patches].reverse()){equal(value[e.key],e.after,"exact after field "+role+"."+e.key);value[e.key]=e.before;}
  need(JSON.stringify(value,null,2)+"\n"===before[role],"full JSON inverse "+role);
  const changed=Object.keys(old).filter(k=>canonical(old[k])!==canonical(next[k]));
  equal(changed,record.patches.map(e=>e.key),"exact changed keys "+role);
  for(const key of record.unchanged_fields)equal(old[key],next[key],"entire preserved field "+role+"."+key);
  inputProof.push({role,changed,unchanged:record.unchanged_fields,whole_forward_equal:true,whole_inverse_equal:true});
 }
 function defs(raw){const m=[...raw.matchAll(/^def ([A-Za-z_]\w*)\(/gm)];return m.map((v,i)=>({name:v[1],body:raw.slice(v.index,m[i+1]?.index??raw.length)}));}
 const bodies={};
 for(const role of ["M","Q","Outer","PF"]){
  const a=defs(before[role]),b=defs(after[role]);need(a.length===b.length,"complete function census "+role);
  bodies[role]=a.map((v,i)=>{need(v.name===b[i].name&&v.body===b[i].body,"complete unchanged function "+role+"."+v.name);return{name:v.name,...H.identity(v.body)};});
 }
 need(Object.values(bodies).reduce((n,v)=>n+v.length,0)===53,"all53 original definitions");
 function union(rows){
  const map=new Map();for(const p of rows){pin(p);if(map.has(p.path))equal(map.get(p.path),p,"one identity per physical path");else map.set(p.path,p);}
  return [...map.keys()].sort().map(k=>map.get(k));
 }
 function exactRoster(value,expected,label){
  equal(value.files,union(expected),"independently rebuilt whole union "+label);
  need(value.file_count===value.files.length&&value.python_count===value.files.filter(p=>p.path.endsWith(".py")).length&&value.full_file_bytes===value.files.reduce((n,p)=>n+p.bytes,0),"exact full runtime statistics "+label);
  return{files:value.file_count,python:value.python_count,bytes:value.full_file_bytes};
 }
 const MI=parsed.MI,QI=parsed.QI,W=parsed.W,BI=parsed.BI,FI=parsed.oldFI;
 equal(BI.program,I.upstream.Batch,"actual Batch program");equal(MI.batch,{program:I.upstream.Batch,input:I.upstream.BI},"M explicit Batch roles");
 equal(QI.materializer,I.after.M,"Q actual M");equal(QI.materializer_input,I.after.MI,"Q actual MI");equal(QI.source_batch_program,I.upstream.Batch,"Q actual B");equal(QI.source_batch_input,I.upstream.BI,"Q actual BI");
 equal(W.programs.cold,I.after.Q,"outer actual Q");equal(W.inputs.cold,I.after.QI,"outer actual QI");equal(W.programs.workflow,I.after.Outer,"outer actual self");equal(W.programs.preflight,I.after.PF,"outer actual PF");
 const runtime={};
 runtime.MI=exactRoster(MI,[...parsed.oldOriginalMI.files,...BI.files,...Object.values(MI.fixed),...Object.values(MI.batch),...Object.values(MI.final_source),MI.original_object_input,MI.program],"MI");
 const extras=["previous_observing_program","previous_observing_input","source_batch_program","source_batch_input","final_source_program","final_source_input","final_source_derivation","final_source_ready"].map(k=>QI[k]);
 runtime.QI=exactRoster(QI,[...parsed.oldOriginalQI.files,...MI.files,...BI.files,...FI.files,...extras,I.after.M,I.after.MI,I.after.Q],"QI");
 runtime.W=exactRoster(W,[...parsed.oldOriginalW.files,...QI.files,W.previous_observing_workflow,W.previous_observing_preflight,W.previous_observing_workflow_input,...Object.values(W.programs),I.after.QI],"W");
 for(const [role,value]of Object.entries({MI,QI,W})){
  const old=parsed["old"+role],a=new Map(old.files.map(p=>[p.path,p])),b=new Map(value.files.map(p=>[p.path,p]));
  const d={removed:old.files.filter(p=>!b.has(p.path)),added:value.files.filter(p=>!a.has(p.path)),changed:value.files.filter(p=>a.has(p.path)&&canonical(a.get(p.path))!==canonical(p)),retained:value.files.filter(p=>a.has(p.path)&&canonical(a.get(p.path))===canonical(p)).length,files:value.file_count,python:value.python_count,bytes:value.full_file_bytes};
  equal(d,D.runtime_delta[role],"exact runtime diff "+role);need(d.changed.length===0,"retained path identities unchanged "+role);
 }
 function oneJSON(raw,name){
  const re=new RegExp("^"+name+" = (.*)$","m"),m=raw.match(re);need(!!m,"actual header role "+name);
  const start=m.index+name.length+3;
  if(raw[start]!=="{")return JSON.parse(m[1]);
  let level=0,quote=false,escape=false,end=-1;
  for(let i=start;i<raw.length;i++){const c=raw[i];if(quote){if(escape)escape=false;else if(c==="\\")escape=true;else if(c==='"')quote=false;continue;}if(c==='"')quote=true;else if(c==="{")level++;else if(c==="}"&&--level===0){end=i+1;break;}}
  need(end>start,"complete JSON role body");return JSON.parse(raw.slice(start,end));
 }
 equal(oneJSON(after.M,"BATCH"),MI.batch,"M actual whole Batch assignment");
 equal(oneJSON(after.M,"FINAL_SOURCE"),MI.final_source,"M whole source authority");
 equal(oneJSON(after.M,"ORIGINAL_OBJECT_INPUT"),MI.original_object_input,"original OI code authority");
 for(const [name,p]of [["MATERIALIZER",I.after.M],["MATERIALIZER_INPUT",I.after.MI],["SOURCE_BATCH",I.upstream.Batch],["SOURCE_BATCH_INPUT",I.upstream.BI]])equal(oneJSON(after.Q,name),p,"actual Q role "+name);
 for(const role of ["Outer","PF"]){equal(oneJSON(after[role],"COLD"),I.after.Q,"actual cold role "+role);equal(oneJSON(after[role],"COLD_INPUT"),I.after.QI,"actual cold input "+role);}
 equal(oneJSON(after.M,"PROFILE"),MI.profile,"real M profile");
 equal(oneJSON(after.Q,"PROFILE"),QI.profile,"real Q source profile");
 for(const role of ["Outer","PF"])equal(oneJSON(after[role],"SOURCE_PROFILE"),QI.profile,"real outer source profile");
 need(after.Outer.includes('admission["profile"] == '+JSON.stringify(MI.profile)),"exact corrected complete_result profile");
 need(!after.Outer.includes('admission["profile"] == "main64-shared-ua-observing-source-v1"'),"old wrong profile absent");
 equal(MI.source_profile,QI.profile,"source profile distinct from M profile");
 for(const role of ["M","Q","Outer","PF"])need(!after[role].includes("parse_reuse_policy"),"no stale hardcoded Batch policy "+role);
 const mParent=defs(after.M).find(v=>v.name==="parent_source").body;
 need(mParent.includes("batch.read_source(batch_binding, parent_output,")&&mParent.includes('batch_read["status"] == batch.READ_STATUS')&&mParent.includes('batch_read["independent_batch_report_recomputed"] is True')&&mParent.includes("batch.checked_read(batch_binding, parent_output,"),"actual independent bound B read and final read");
 need(mParent.includes('report_raw == batch_binding[1].encode(result["report"]["value"])'),"full report checked against current Batch result");
 equal(MI.source82_before,FI.source82,"whole final82 source map");equal(MI.source82_before,parsed.oldSD.source82_after,"D after82");equal(MI.client14,FI.client14,"whole14clients");equal(MI.source_runtime,FI.source_runtime,"aggregate authority unchanged");
 equal(MI.final_census,parsed.oldSD.after_counts,"complete census D");equal(MI.final_census,parsed.oldSR.after_counts,"complete census READY");
 need(MI.final_census.functions===4400&&MI.final_census.units===64,"actual4400/64");
 equal(MI.original_object_input,I.before.OI,"unchanged original-object input");equal(parsed.oldOI.source82,FI.source82,"true O52 final SOURCE authority");
 need(Object.keys(QI.unchanged_original_objects).length===22,"actual22 original equal objects");
 for(const key of ["budget","build_scope","limits","retained_files","compiler","linker","qualification","unchanged_original_objects"])equal(QI[key],parsed.oldQI[key],"Q unchanged full gate "+key);
 for(const key of ["budget","build_scope","actual_context","retained_files","emission_roles","priority_roles","required_success_whole_roles","console_bytes","qualification","source_provider","source_runtime","post_capture"])equal(W[key],parsed.oldW[key],"outer unchanged full gate "+key);
 need(BI.stage_rows.length===9&&BI.process_seconds===600&&QI.budget.phase_count===16&&QI.budget.builder_seconds_each===330&&QI.budget.tool_seconds_each===120,"original stage caps");
 equal(BI.stage_rows,parsed.oldBI.stage_rows,"all true original nine stages");
 need(W.emission_roles.length===536&&W.priority_roles.length===209&&W.required_success_whole_roles.length===25&&W.console_bytes===2097152,"complete original evidence roles/budget");
 need(W.retained_files.length===68&&Object.keys(QI.limits).length===14,"original68 and14limits");
 const current=[...new Set([...W.files.map(p=>p.path),I.after.W.path,I.after.YAML.path])].sort();
 equal(current,D.checkout.current,"full exact checkout list");equal(W.retained_files,D.checkout.retained,"full retained list");
 const push="    paths:\n"+current.map(p=>"      - '"+p+"'").join("\n")+"\n",sparse="          sparse-checkout: |\n"+current.map(p=>"            "+p).join("\n")+"\n";
 need(count(after.YAML,push)===1&&count(after.YAML,sparse)===1,"actual YAML full path rosters");
 const inline="<<'MAIN4396_PREFLIGHT'\n"+after.PF.trimEnd().split("\n").map(x=>"          "+x).join("\n")+"\n          MAIN4396_PREFLIGHT\n";
 need(count(after.YAML,inline)===1,"actual complete PF heredoc");
 need(count(after.YAML,'"'+I.after.W.sha256+'"')===3,"three real W SHA arguments");
 need(count(after.YAML,'"$PWD/'+I.after.W.path+'"')===3,"three real W path arguments");
 for(const mode of ["supervise","emit"])need(count(after.YAML,I.after.Outer.path+" --mode "+mode)===1,"actual outer script "+mode);
 need(after.YAML.split("\n")[0]===before.YAML.split("\n")[0],"workflow name unchanged");
 equal(W.files.filter(p=>p.bytes===0),parsed.oldW.files.filter(p=>p.bytes===0),"all original canonical empty descriptors retained");
 const result={
 schema:"heptatorch.main64-cfg-reuse-cascade.complete-small-review.v1",
 status:"PASS_COMPLETE_NEW_SMALL_BINDING_REVIEW_ONLY",
 review_input:inputPin,derivation_carrier:I.derivation_carrier,logical_derivation:manifest.logical,
 checks,whole_files:reads.length,whole_bytes:reads.reduce((n,p)=>n+p.bytes,0),whole_inputs:reads,
 complete_source_edits:sourceProof,complete_JSON_edits:inputProof,unchanged_complete_definitions:bodies,
 runtime,current_checkout:current.length,retained_checkout:W.retained_files.length,
 actual_binding:{M_profile:MI.profile,SOURCE_profile:MI.source_profile,census:MI.final_census,original_equal_objects:Object.keys(QI.unchanged_original_objects).length,stage_count:BI.stage_rows.length,phase_count:QI.budget.phase_count,roles:W.emission_roles.length,priorities:W.priority_roles.length,required_whole:W.required_success_whole_roles.length,console_bytes:W.console_bytes,budget:W.budget},
 history:{profile_fix_preserved:true,old_profile_error_not_inherited:true,complete_original_functions_preserved:true,old_CLOSED_entries_called:0,composer_reinvoked:false},
 qualification:{actual_Python:false,actual_SOURCE:false,actual_parser:false,actual_cold:false,actual_native:false,actual_runtime_fit:false,heap_bound:false,logs_artifacts_or_Actions_called:false,refs_written:false}
 };
 cache.clear();return result;
}
