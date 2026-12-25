async function reviewFourComponentBatchMaterializerPeer(IO,H,inputPin,readyPin) {
 "use strict";
 let checks=0;
 const reads=[];
 const need=(v,label)=>{checks++;if(!v)throw Error("Batch/M peer: "+label);};
 const canon=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canon).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";
 const same=(a,b)=>canon(a)===canon(b),eq=(a,b,label)=>need(same(a,b),label);
 const encode=x=>JSON.stringify(x,null,2)+"\n";
 const id3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const pin4=p=>({path:p.path,...id3(p)});
 const clone=x=>JSON.parse(JSON.stringify(x));
 const compact=s=>s.replace(/\s+/g," ").trim();
 const has=(s,t,label)=>need(compact(s).includes(compact(t)),label);
 const count=(s,t)=>s.split(t).length-1;
 async function read(p) {
  need(p&&typeof p.path==="string"&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=1048576,"bounded physical whole input");
  const raw=await IO.read(p);
  need(typeof raw==="string","complete UTF8 body");
  eq(H.identity(raw),id3(p),"whole three identities: "+p.path);
  reads.push(pin4(p));return raw;
 }
 async function group(specs) {
  const result={};
  for(let i=0;i<specs.length;i+=8) {
   const batch=specs.slice(i,i+8);
   const all=await Promise.allSettled(batch.map(async([k,p])=>[k,await read(p)]));
   for(let j=0;j<all.length;j++) {
    need(all[j].status==="fulfilled","complete read "+batch[j][0]);
    const [k,v]=all[j].value;result[k]=v;
   }
  }return result;
 }
 function defs(raw) {
  const marks=[...raw.matchAll(/^def ([A-Za-z_]\w*)\(/gm)],out={};
  for(let i=0;i<marks.length;i++) {
   let end=i+1<marks.length?marks[i+1].index:raw.length;
   if(i+1===marks.length){const guard=raw.indexOf("\nif __name__",marks[i].index);if(guard>=0)end=guard;}
   need(!Object.prototype.hasOwnProperty.call(out,marks[i][1]),"unique top-level definition");
   out[marks[i][1]]=raw.slice(marks[i].index,end);
  }return out;
 }
 function args(def) {
  const m=/^def \w+\(([\s\S]*?)\):/.exec(def);
  need(!!m,"complete Python signature");
  return m[1].split(",").map(x=>x.trim()).filter(Boolean);
 }
 function constant(raw,name) {
  const m=new RegExp("^"+name+" = ","m").exec(raw);
  need(!!m,"actual header constant "+name);
  const start=m.index+m[0].length,first=raw[start];
  if(first!=="{"&&first!=="[")return JSON.parse(raw.slice(start,raw.indexOf("\n",start)));
  let depth=0,quoted=false,escape=false;
  for(let i=start;i<raw.length;i++){
   const c=raw[i];
   if(quoted){if(escape)escape=false;else if(c==="\\")escape=true;else if(c==='"')quoted=false;}
   else if(c==='"')quoted=true;
   else if(c==="{"||c==="[")depth++;
   else if(c==="}"||c==="]"){depth--;if(depth===0)return JSON.parse(raw.slice(start,i+1));}
  }throw Error("unterminated header constant "+name);
 }
 function stageRows(raw) {
  const a=raw.indexOf("STAGE_ROWS = (\n"),b=raw.indexOf("\n)\n",a);
  need(a>=0&&b>a,"actual Python stage tuple delimiters");
  const rows=raw.slice(a,b).split("\n").filter(s=>s.trim().startsWith("{"));
  need(rows.length===9,"exact nine complete tuple rows");
  return rows.map(line=>JSON.parse(line.trim().replace(/,$/,"")));
 }
 function literalProof(before,after,record,n,label) {
  eq(record.before,RI.before[label],"old program identity "+label);
  eq(record.after,RI.after[label],"new program identity "+label);
  need(record.edits.length===n,"exact literal count "+label);
  let forward=before;
  for(const e of record.edits) {
   need(e.count===1&&typeof e.before==="string"&&e.before.length>0&&typeof e.after==="string"&&e.after.length>0,"complete nonempty literal "+e.name);
   need(count(forward,e.before)===1,"unique forward literal "+e.name);
   forward=forward.replace(e.before,e.after);
  }need(forward===after,"whole exact program forward "+label);
  let inverse=after;
  for(const e of record.edits.slice().reverse()) {
   need(count(inverse,e.after)===1,"unique inverse literal "+e.name);
   inverse=inverse.replace(e.after,e.before);
  }need(inverse===before,"whole exact program inverse "+label);
  return record.edits.map(e=>({name:e.name,before:H.identity(e.before),after:H.identity(e.after)}));
 }
 function jsonProof(beforeRaw,afterRaw,record,n,label) {
  eq(record.before,RI.before[label],"old JSON identity "+label);
  eq(record.after,RI.after[label],"new JSON identity "+label);
  const before=JSON.parse(beforeRaw),after=JSON.parse(afterRaw),keys=record.fields.map(x=>x.key);
  need(record.fields.length===n&&new Set(keys).size===n,"exact changed JSON fields "+label);
  eq(Object.keys(before),Object.keys(after),"JSON top-level field order "+label);
  eq(Object.keys(before).filter(k=>!same(before[k],after[k])).sort(),keys.slice().sort(),"only declared changed JSON fields "+label);
  let forward=clone(before),inverse=clone(after);
  for(const f of record.fields){eq(forward[f.key],f.before,"whole old field "+label+"."+f.key);eq(after[f.key],f.after,"whole new field "+label+"."+f.key);forward[f.key]=clone(f.after);}
  need(encode(forward)===afterRaw,"whole exact JSON forward including key order "+label);
  for(const f of record.fields.slice().reverse()){eq(inverse[f.key],f.after,"whole inverse field "+label+"."+f.key);inverse[f.key]=clone(f.before);}
  need(encode(inverse)===beforeRaw,"whole exact JSON inverse including key order "+label);
  return keys;
 }

 const RI=JSON.parse(await read(inputPin));
 const dmPin=RI.complete_derivation.physical_manifest,DM=JSON.parse(await read(dmPin));
 need(RI.complete_derivation.whole_blob_exists===false&&DM.whole_body_created_as_single_Git_blob===false,"logical derivation never fetched as whole blob");
 need(DM.schema==="heptatorch.complete-utf8-parts.v1"&&DM.encoding==="utf-8"&&DM.parts.length===4&&DM.part_count===4,"complete four-part derivation");
 let offset=0;const parts=[];
 for(let i=0;i<DM.parts.length;i++){
  const p=DM.parts[i];need(p.ordinal===i+1&&p.byte_offset===offset,"part ordinal and offset");
  parts.push(await read(p.pin));offset+=p.pin.bytes;
 }
 const dRaw=parts.join("");
 eq(H.identity(dRaw),DM.whole_identity,"whole joined derivation all three identities");
 eq(DM.whole_identity,id3(RI.complete_derivation.logical_identity),"logical derivation authority");
 need(offset===DM.whole_identity.bytes,"complete derivation byte coverage");
 const D=JSON.parse(dRaw);
 eq(D.before,RI.before,"all eleven before authorities");
 eq(D.after,RI.after,"all five after authorities");
 eq(D.source_authority,RI.source_authority,"all five actual SOURCE authorities");
 const raw=await group([
  ...Object.entries(RI.before).map(([k,p])=>["before_"+k,p]),
  ...Object.entries(RI.after).map(([k,p])=>["after_"+k,p]),
  ...Object.entries(RI.source_authority).map(([k,p])=>["source_"+k,p]),
  ["bound_READY",readyPin]
 ]);
 const oldBI=JSON.parse(raw.before_BI),oldMI=JSON.parse(raw.before_MI),oldOI=JSON.parse(raw.before_OI);
 const BI=JSON.parse(raw.after_BI),MI=JSON.parse(raw.after_MI),OI=JSON.parse(raw.after_OI);
 const SI=JSON.parse(raw.source_input),SD=JSON.parse(raw.source_derivation),SR=JSON.parse(raw.source_ready);
 const manifest=JSON.parse(raw.source_manifest),oldSI=JSON.parse(raw.before_SI);
 const originalMI=JSON.parse(raw.before_OriginalMI),C=JSON.parse(raw.before_Contract),ready=JSON.parse(raw.bound_READY);
 eq(ready.execution,RI.after,"final bound READY all execution pins");
 eq(ready.source_authority,RI.source_authority,"final bound READY SOURCE authority");
 eq(ready.review_input,inputPin,"final READY review-input pin");
 eq(ready.complete_derivation.physical_manifest,dmPin,"final READY derivation physical manifest");
 eq(id3(ready.complete_derivation.logical_identity),DM.whole_identity,"final READY logical derivation");
 eq(ready.complete_derivation.physical_parts,DM.parts,"final READY all four physical parts");
 need(ready.complete_derivation.logical_blob_created===false,"no fictitious whole derivation blob");
 const programEdits={
  Batch:literalProof(raw.before_Batch,raw.after_Batch,D.program_derivations.Batch,10,"Batch"),
  M:literalProof(raw.before_M,raw.after_M,D.program_derivations.M,6,"M")
 };
 const inputFields={
  BI:jsonProof(raw.before_BI,raw.after_BI,D.input_derivations.BI,7,"BI"),
  OI:jsonProof(raw.before_OI,raw.after_OI,D.input_derivations.OI,5,"OI"),
  MI:jsonProof(raw.before_MI,raw.after_MI,D.input_derivations.MI,15,"MI")
 };
 const b0=defs(raw.before_Batch),b=defs(raw.after_Batch),m0=defs(raw.before_M),m=defs(raw.after_M);
 const s=defs(raw.source_program),oldS=defs(raw.before_Source),o=defs(raw.before_O);
 eq(Object.keys(b0),Object.keys(b),"same Batch definition roster");
 need(Object.keys(b).length===20,"twenty original Batch definitions");
 eq(Object.keys(b).filter(k=>b[k]!==b0[k]),["bind","checked_read","_run_source"],"only three Batch definitions changed");
 eq(Object.keys(m0),Object.keys(m),"same M definition roster");
 need(Object.keys(m).length===13,"thirteen original M definitions");
 for(const k of Object.keys(m))need(m[k]===m0[k],"whole unchanged M definition "+k);

 const rows=stageRows(raw.after_Batch),oldRows=stageRows(raw.before_Batch);
 eq(rows,BI.stage_rows,"all nine actual Python tuple rows equal complete BI.stage_rows");
 eq(oldRows,oldBI.stage_rows,"all nine predecessor tuple rows equal old BI");
 eq(rows.slice(0,8),oldRows.slice(0,8),"first eight stage rows whole unchanged");
 eq(rows.map(r=>r.name),oldRows.map(r=>r.name),"all nine physical stage names retained");
 const retained=constant(raw.after_Batch,"RETAINED_SHARED_UA");
 eq(retained,oldRows[8],"retained whole original shared-UA stage authority");
 const base=constant(raw.after_Batch,"BASE_CONV");
 eq(base,constant(raw.before_Batch,"BASE_CONV"),"whole original Conv base authority retained");
 eq(base,BI.base_conv,"actual base Conv equals BI");
 for(const k of ["program","input","ready"])eq(rows[8][k],RI.source_authority[k],"actual final row "+k);
 eq(constant(raw.source_program,"PARENT"),retained.program,"real new-to5012 program edge");
 eq(constant(raw.source_program,"PARENT_INPUT"),retained.input,"real new-to5012 input edge");
 eq(constant(raw.source_program,"PARENT_READY"),retained.ready,"real new-to5012 READY edge");
 eq(constant(raw.before_Source,"PARENT"),rows[7].program,"real 5012-to2025 program edge");
 eq(constant(raw.before_Source,"PARENT_INPUT"),rows[7].input,"real 5012-to2025 input edge");
 eq(RI.before.Source,retained.program,"whole retained SOURCE program read");
 eq(RI.before.SI,retained.input,"whole retained SOURCE input read");
 eq(SI.profile,rows[8].profile,"true new profile belongs to last stage");
 eq(constant(raw.source_program,"PROFILE"),rows[8].profile,"actual new SOURCE profile");
 eq(constant(raw.source_program,"READ_STATUS"),rows[8].read_status,"actual stage read status");
 eq(constant(raw.after_Batch,"HISTORY_BASENAME"),constant(raw.source_program,"HISTORY_BASENAME"),"same true history basename");
 need(constant(raw.after_Batch,"HISTORY_BASENAME")==="shared-ua-entry-4397-history","fixed separate history sibling");
 need(constant(raw.source_program,"STAGE_BASENAME")==="shared-ua-entry","fixed final stage basename");
 need(args(b.bind).length===3&&args(b.run_source).length===3&&args(b.read_source).length===3,"Batch original bind/run/read arguments");
 has(b.bind,"return root, R, I, input_fact, tuple(stages)","actual Batch five return slots");
 for(const snippet of [
  'retained_S, retained_binding = current_binding[1], current_binding[3]',
  'len(retained_binding) == 6 and retained_binding[0] == root',
  'retained_binding[2] is R',
  'R.same(retained_binding[4]["program"], RETAINED_SHARED_UA["program"])',
  'Path(retained_S.__file__).resolve(strict=True)',
  'R.same(retained_fact, retained_binding[5])',
  'R.same(retained_S.PARENT, parent["program"])',
  'R.same(retained_S.PARENT_INPUT, parent["input"])',
  'next_module, next_binding = retained_binding[1], retained_binding[3]',
  'stages.append((row, S, current_binding))',
  'S, current_binding = next_module, next_binding',
  'R.complete(root / RETAINED_SHARED_UA["ready"]["path"], RETAINED_SHARED_UA["ready"])'
 ])has(b.bind,snippet,"real two-hop binding: "+snippet);
 need(b.stage_arguments===b0.stage_arguments,"whole original stage argument construction");
 has(b.stage_arguments,"BASE_DIRS + NAMES[:index]","actual ordered predecessor directories");
 has(b.stage_arguments,"return (*bound[4][index][2], *previous, paths[NAMES[index]])","actual six-slot binding remains at index2");
 need(args(s.run_stage).length===21&&args(s.read_stage).length===21
  &&args(s.run_source).length===22&&args(s.read_source).length===22,"actual21 adapter and22 natural SOURCE signatures");
 eq(args(s.run_stage),args(s.read_stage),"run-stage/read-stage exact argument ordering");
 eq(args(s.run_source),args(s.read_source),"natural run/read exact argument ordering");
 const priorNames=["recovery_output","source_output","client_output","adamw_output","fourteen_output","conv_output","remaining_output","parameters_output","pool_output","dropout_output","gather_output","pure_shrink_output","batchnorm_output","closed_round_output"];
 eq(args(s.run_stage).slice(6,-1),priorNames,"fourteen original predecessor slots in stage adapter");
 eq(args(s.run_source).slice(6,-2),priorNames,"fourteen original predecessor slots in natural SOURCE");
 eq(args(s.run_source).slice(-2),["shared_ua_output","output"],"explicit history then final roots");
 for(const snippet of [
  "history = output.parent / HISTORY_BASENAME",
  "history != output and history.parent == output.parent",
  "not history.is_symlink()",
  "all(base != history and base not in history.parents and history not in base.parents",
  "not history.exists() and not output.exists()",
  "history.is_dir() and output.is_dir()"
 ])has(s.stage_history,snippet,"actual disjoint history contract: "+snippet);
 has(s.run_stage,"saved_parent = P.run_source(*shared_ua_binding, *previous, history)","original parent run in independent history");
 has(s.run_stage,"independently_read_parent = P.read_source(*shared_ua_binding, *previous, history)","independent original parent whole read");
 has(s.run_stage,"R.same(saved_parent, independently_read_parent)","whole parent run/read equality");
 has(s.run_stage,"return run_source(root, P, R, shared_ua_binding, I, input_fact, *previous, history, output)","true22 argument final run");
 has(s.read_stage,"history = stage_history(root, previous, output, False)","read requires both existing outputs");
 has(s.read_stage,"return read_source(root, P, R, shared_ua_binding, I, input_fact, *previous, history, output)","true22 argument readonly final read");
 need(!/\b(?:P\.)?run_source\s*\(/.test(s.read_stage)&&!/\b(?:write|mkdir|repair)\s*\(/.test(s.read_stage),"stage reader has no run or repair");
 has(s.services,"return P.services(shared_ua_binding[1], shared_ua_binding[3])","SOURCE services preserves true original A/C");
 has(b.parser_scope,"A, C = S.services(stage_binding[1], stage_binding[3])","parser scope invokes selected SOURCE services");
 for(const k of ["deadline","parser_scope","parse_reuse_policy","scope_paths","read_source","run_source","calculate","_read_source","assemble_value","main"])need(b[k]===b0[k],"whole original Batch control retained "+k);
 has(b.checked_read,"reader = S.read_stage if index == 8 else S.read_source","only final stage read dispatch changes");
 has(b._run_source,"runner = S.run_stage if index == 8 else S.run_source","only final stage run dispatch changes");
 has(b._run_source,"require(R.same(produced, readback)","complete run and independent read equality retained");
 has(b.checked_read,'parent = report["value"]["parent_complete_shared_UA_source_readback"]',"whole parent report selected from actual returned field");
 has(b.checked_read,"parent_input = stage_binding[3][4]","true retained input slot");
 has(b.checked_read,'parent["report"]["fact"]["path"] == str(history / "REPORT.json")',"whole history report custody path");
 has(b.checked_read,'parent["report"]["value"]["source_runtime"]',"complete parent source runtime identity retained");
 has(b.checked_read,'parent["report"]["value"]["whole_client14"]',"complete original client authority retained");
 has(s.calculate,'"parent_shared_UA_output": str(shared_ua_output)',"producer actual history path field");
 has(s.calculate,'"parent_complete_shared_UA_source_readback": parent',"producer actual whole parent field");
 has(s.calculate,'R.inventory(output) in (expected, sorted(expected + ["REPORT.json"]))',"final96 plus report exact physical inventory");
 has(s.read_source,'{"status": READ_STATUS, "report": {"fact": fact, "value": value}',"actual final read fact/value shape");

 need(args(m.bind).length===4&&args(m.run_source).length===10&&args(m.read_source).length===10,"actual M four-argument bind and ten-argument run/read");
 has(m.bind,"return repository, old_M, old_binding, batch, batch_binding, O, I, custody.files[str(input_path)]","actual M eight-slot binding");
 has(m.bind,"len(old_binding) == 5 and old_binding[0] == repository and len(old_binding[2]) == 15","unchanged original M/Q bindings");
 has(m.bind,"len(batch_binding) == 5","real Batch five-slot binding");
 has(m.bind,"row, final_module, final_binding = batch_binding[4][8]","true final stage index8");
 has(m.source_contract,'P.same(final_I, batch_binding[4][8][2][4])',"M final input is actual selected binding slot4");
 has(m.parent_source,"original = Q.source_state(*old[:13], parent_output, *old[13:])","unchanged complete original Conv Q.source_state");
 has(m.parent_source,'batch.read_source(batch_binding, parent_output, parent_output / "source-cascade")',"complete independent Batch reader");
 has(m.parent_source,'batch_read["independent_batch_report_recomputed"] is True',"saved batch result cannot substitute independent read");
 has(m.parent_source,'batch.checked_read(batch_binding, parent_output, parent_output / "source-cascade", 8)',"separate complete final-stage read");
 has(m.parent_source,'source = parent_output / "shared-ua-entry/source82"',"actual final SOURCE physical root");
 has(m.parent_source,'client = parent_output / "shared-ua-entry/client14"',"actual final client physical root");
 need(count(m.calculate,"A.check_sources(")===2,"both original physical SOURCE checks retained");
 has(m.calculate,"B0, R, original_root, originals","first physical source domain");
 has(m.calculate,"B1, R, source, observing","second observing physical domain");
 has(m.calculate,'P.inventory(output) in (wanted, sorted(wanted + [REPORT]))',"observing82 plus one admission exact inventory");
 has(m.calculate,"all(observing[name] == originals[name] for name in originals if name != BUILDER)","all81 complete non-builder files equal");
 has(m.calculate,"O.admit_original_object_domain( custody, repository, original_root,","actual O only admits final producer physical source");
 has(m.calculate,'physical_source82_whole_read"] is True',"actual whole82 O gate");
 has(m.calculate,'physical_unit64_whole_read"] is True',"actual whole64 O gate");
 has(m.calculate,'O.derive_domain(original_contract, I["source82_after"], manifest)',"observing domain derives only after complete physical equality");
 need(count(m.run_source,"old_M.before_cold(Q, parent_output)")===3,"three original first-cold guards");
 need(!m.read_source.includes("before_cold(")&&!m.calculate.includes("before_cold("),"independent M read remains valid after stopped cold builds");
 has(m.run_source,"P.put(output / REPORT, P.encode(value))","unchanged original admission write/whole read helper");
 has(m.read_source,'saved = custody.read(output / REPORT, limit=64 << 20)',"original M read limit unchanged");
 has(m.read_source,"P.same(value, complete) and saved == P.encode(complete)","entire independent M report byte/value equality");
 has(m.read_source,'report=dict(fact=custody.files[str(output / REPORT)], value=value)',"actual M fact/value return shape");
 for(const name of ["original_object_domain","original_object_admission","object_domain_transfer","complete_final_SOURCE"])
  has(m.read_source,name+'=value["'+name+'"]',"full downstream M field "+name);
 const known=constant(raw.after_M,"KNOWN"),batchConstant=constant(raw.after_M,"BATCH");
 const finalConstant=constant(raw.after_M,"FINAL_SOURCE");
 eq(known,constant(raw.before_M,"KNOWN"),"all original M/O helper authorities unchanged");
 eq(known,MI.fixed,"actual M fixed authorities equal MI");
 eq(batchConstant,{program:RI.after.Batch,input:RI.after.BI},"actual new Batch program/input bound by M");
 eq(MI.batch,batchConstant,"whole MI Batch pair");
 eq(MI.profile,constant(raw.after_M,"PROFILE"),"actual M profile equals input");
 eq(MI.source_profile,SI.profile,"M names actual final SOURCE profile");
 eq(BI.profile,constant(raw.after_Batch,"PROFILE"),"actual Batch profile equals input");
 eq(finalConstant,Object.fromEntries(["program","input","derivation","ready"].map(k=>[k,RI.source_authority[k]])),"all four final SOURCE identities bound in M");
 eq(MI.final_source,finalConstant,"whole MI final SOURCE authority");
 eq(constant(raw.after_M,"ORIGINAL_OBJECT_INPUT"),RI.after.OI,"actual new O input bound in M");
 eq(MI.original_object_input,RI.after.OI,"whole MI O input");
 eq(known.original_object_helper,RI.before.O,"original O program wholly read and unchanged");
 eq(OI.program,RI.before.O,"OI retains exact original O code");
 eq(OI.original_contract,RI.before.Contract,"original4211 contract pin retained");
 eq(OI.source_input,RI.source_authority.input,"OI true final input");
 eq(OI.source_derivation,RI.source_authority.derivation,"OI true final derivation");
 eq(OI.source_ready,RI.source_authority.ready,"OI true final READY");
 for(const [name,value] of Object.entries({program:RI.source_authority.program,input:RI.source_authority.input,derivation:RI.source_authority.derivation}))
  eq(SR[name],value,"SOURCE READY authority "+name);
 eq(SI.program,RI.source_authority.program,"actual SOURCE input program");
 eq(SD.program,SI.program,"actual SOURCE derivation program");
 eq(SI.derivation,RI.source_authority.derivation,"actual SOURCE input derivation");
 eq(OI.source82,SI.source82,"object authority is complete final source82");
 eq(MI.source82_before,SI.source82,"M before source82 is actual final producer");
 eq(SD.source82_after,SI.source82,"final source82 across SOURCE derivation");
 eq(MI.client14,SI.client14,"all14 final clients");
 eq(MI.client14,oldMI.client14,"all14 original clients unchanged");
 eq(MI.client14,originalMI.client14,"all14 original observed-client authority unchanged");
 need(Object.keys(SI.source82).length===82&&Object.keys(SI.client14).length===14,"complete source82/client14 mappings");
 const builder="tools/current_runtime/build.py",manifestPath="tools/current_runtime/source/manifest.json",runtimePath="tools/current_runtime/source/runtime.hepta";
 eq(Object.keys(MI.source82_before),Object.keys(MI.source82_after),"source82 complete path order preserved");
 eq(Object.keys(MI.source82_before).filter(k=>!same(MI.source82_before[k],MI.source82_after[k])),[builder],"only observing builder differs");
 eq(MI.source82_before[builder],originalMI.source82_before[builder],"unchanged original frozen builder authority");
 eq(MI.source82_after[builder],originalMI.source82_after[builder],"same frozen observer builder authority");
 for(const table of [SI.source82,SI.client14,MI.source82_before,MI.source82_after])
  for(const [path,p] of Object.entries(table)){
   eq(Object.keys(p).sort(),["blob_sha","bytes","sha256"],"all three identity fields "+path);
   need(Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256),"exact valid SOURCE identity "+path);
  }
 eq(id3(RI.source_authority.manifest),SI.source82[manifestPath],"complete actual manifest carrier");
 eq(MI.source82_after[manifestPath],SI.source82[manifestPath],"whole observing manifest unchanged");
 eq(manifest.runtime,MI.manifest_runtime,"actual manifest runtime equals MI");
 eq(manifest.runtime,OI.manifest_runtime,"actual manifest runtime equals OI");
 for(const r of [SD.after_runtime,SR.after_runtime,MI.source_runtime,MI.source82_after[runtimePath]])
  eq(r,SI.source_runtime,"entire aggregate authority across actual bindings");
 eq(SI.source_runtime,SI.source82[runtimePath],"SOURCE aggregate identity");
 eq(SI.source_counts,SD.after_counts,"SOURCE canonical census");
 eq(MI.final_census,SD.after_counts,"M final census from complete actual SOURCE D");
 eq(D.source_census,SD.after_counts,"binding derivation census");
 eq(RI.source_census,SD.after_counts,"binding review-input census");
 eq(SD.after_counts,{functions:4400,blocks:44503,instructions:207236,units:64,external_calls:24044},"fixed derived candidate census");
 for(const k of ["functions","blocks","instructions","units","external_calls"])
  eq(MI.final_census_paths[k],["after_counts",k],"explicit complete census path "+k);
 for(const k of ["functions","blocks","instructions"])eq(manifest.runtime[k],SD.after_counts[k],"whole manifest count "+k);
 eq(manifest.runtime.sha256,SI.source_runtime.sha256,"whole manifest names true aggregate");
 for(const t of [BI.original14_limits,MI.original14_limits,OI.original14_limits,SD.original14_limits,SR.original14_limits,C.limits])
  eq(t,SI.original14_limits,"all fourteen original limits exactly retained");
 need(Object.keys(SI.original14_limits).length===14,"fourteen original limits");
 for(const k of ["compiler","linker","retained_files","retained_commit","retained_tree","qualification"])
  eq(MI[k],oldMI[k],"whole original M contract field "+k);
 need(MI.retained_files.length===68,"all68 retained descriptors");
 eq(BI.qualification,oldBI.qualification,"whole original Batch qualification contract");
 eq(OI.qualification_transferred,false,"no O qualification transfer");
 eq(BI.process_seconds,600,"whole original Batch600 cap");
 eq(constant(raw.after_Batch,"CAP_SECONDS"),600,"actual600 deadline constant");
 eq(constant(raw.after_Batch,"PARSE_REUSE"),constant(raw.before_Batch,"PARSE_REUSE"),"complete unchanged two-pool parser helper");

 function union(parts,label) {
  const byPath=new Map();
  for(const pin of parts) {
   need(pin&&typeof pin.path==="string"&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0,"complete runtime descriptor "+label);
   need(/^[0-9a-f]{40}$/.test(pin.blob_sha)&&/^[0-9a-f]{64}$/.test(pin.sha256),"whole runtime three identities "+label);
   if(byPath.has(pin.path))eq(pin,byPath.get(pin.path),"same identity for duplicate runtime path "+pin.path);
   byPath.set(pin.path,pin);
  }
  return [...byPath.keys()].sort().map(p=>byPath.get(p));
 }
 function roster(actual,expected,label,n,py,bytes) {
  eq(actual.files,expected,"entire independent runtime union "+label);
  need(new Set(actual.files.map(p=>p.path)).size===actual.files.length,"all runtime paths distinct "+label);
  eq(actual.files.map(p=>p.path),actual.files.map(p=>p.path).slice().sort(),"runtime paths sorted "+label);
  need(actual.files.length===actual.file_count&&actual.file_count===n,"actual descriptor count "+label);
  need(actual.files.filter(p=>p.path.endsWith(".py")).length===actual.python_count&&actual.python_count===py,"actual Python descriptor count "+label);
  need(actual.files.reduce((t,p)=>t+p.bytes,0)===actual.full_file_bytes&&actual.full_file_bytes===bytes,"complete declared byte sum "+label);
  for(const p of actual.files)eq(p,expected.find(x=>x.path===p.path),"complete runtime descriptor all fields "+p.path);
 }
 const rolePins=[...rows,retained,base].flatMap(row=>["program","input","ready"].map(k=>row[k]));
 const Bexpected=union([...SI.files,...rolePins,BI.program,constant(raw.after_Batch,"PARSE_REUSE")],"Batch");
 roster(BI,Bexpected,"Batch",1017,128,131197832);
 eq(BI.program,RI.after.Batch,"actual Batch program self binding");
 const Mexpected=union([...originalMI.files,...BI.files,...Object.values(known),...Object.values(batchConstant),
  ...Object.values(finalConstant),RI.after.OI,MI.program],"M");
 roster(MI,Mexpected,"M",1042,142,132686424);
 eq(MI.program,RI.after.M,"actual M program self binding");
 for(const p of SI.files) {
  eq(BI.files.find(x=>x.path===p.path),p,"all final SOURCE runtime descriptors preserved in Batch");
  eq(MI.files.find(x=>x.path===p.path),p,"all final SOURCE runtime descriptors preserved in M");
 }
 for(const p of oldSI.files)eq(SI.files.find(x=>x.path===p.path),p,"original843 SOURCE runtime descriptors preserved");
 need(oldSI.files.length===843,"full previous SOURCE runtime descriptor domain");
 eq(BI.files.filter(p=>p.bytes===0),oldBI.files.filter(p=>p.bytes===0),"both original empty descriptors exact");
 eq(MI.files.filter(p=>p.bytes===0),oldMI.files.filter(p=>p.bytes===0),"original M empty descriptors exact");
 const prefix="tools/current_runtime/source/units/",sourcePrefix="tools/current_runtime/source/";
 const original={};
 eq(C.build_counts,{complete_core_bodies_matched:4211,functions:4211,units_planned:52},"fixed historical4211/52 source contract");
 need(Object.keys(C.after_source70).length===70&&Object.keys(C.products).length===56,"whole original70 source and56 product descriptors");
 for(const path of Object.keys(C.after_source70).sort()) {
  if(!path.startsWith(prefix))continue;
  const name=path.slice(prefix.length,-6),pin=C.after_source70[path];
  need(path.endsWith(".hepta")&&/^[A-Za-z_]\w*$/.test(name)&&!original[name],"unique original source unit");
  need(C.products[name+".o"]!==undefined,"original object for every original unit");
  original[name]={source_path:path,source:pin,object:C.products[name+".o"]};
 }
 need(Object.keys(original).length===52,"complete original52 units");
 eq(Object.keys(C.products).sort(),[...Object.keys(original).map(k=>k+".o"),"heptatorch","link.request.bin","manifest.json","runtime.hepta"].sort(),"all56 original product paths");
 eq(Object.keys(SI.source82).filter(k=>!k.startsWith(prefix)).sort(),Object.keys(C.after_source70).filter(k=>!k.startsWith(prefix)).sort(),"all18 original nonunit SOURCE paths");
 need(manifest.schema==="heptatorch.complete-runtime-source.v1"&&manifest.units.length===64,"actual complete64 manifest");
 const unchanged={},changed={},added={},order=[],paths=[];
 for(const unit of manifest.units) {
  eq(Object.keys(unit).sort(),["name","path","sha256"],"complete manifest unit fields");
  need(/^[A-Za-z_]\w*$/.test(unit.name)&&unit.path==="units/"+unit.name+".hepta"&&!order.includes(unit.name),"canonical unique unit name and path");
  const path=sourcePrefix+unit.path,current=SI.source82[path];
  need(!!current&&current.sha256===unit.sha256,"manifest binds complete source identity "+unit.name);
  order.push(unit.name);paths.push(path);
  if(!Object.prototype.hasOwnProperty.call(original,unit.name))
   added[unit.name]={source_path:path,source:current,original_object_expectation:null};
  else {
   const prior=original[unit.name];
   need(path===prior.source_path,"original unit path retained");
   if(same({bytes:current.bytes,sha256:current.sha256},prior.source))
    unchanged[unit.name]={source_path:path,source:current,object:prior.object};
   else changed[unit.name]={source_path:path,source:current,original_source:prior.source,
    historical_original_object:prior.object,original_object_expectation:null};
  }
 }
 eq(paths.slice().sort(),Object.keys(SI.source82).filter(k=>k.startsWith(prefix)).sort(),"all and only64 units in current SOURCE");
 need(Object.keys(original).every(k=>order.includes(k)),"no original unit or object gate omitted");
 const counts={original_units:52,current_units:64,unchanged_original_objects:Object.keys(unchanged).length,
  changed_original_units:Object.keys(changed).length,new_units:Object.keys(added).length,
  without_original_object_equality:order.filter(k=>!Object.prototype.hasOwnProperty.call(unchanged,k)).length,omitted_original_units:0};
 eq(counts,{original_units:52,current_units:64,unchanged_original_objects:22,changed_original_units:30,new_units:12,without_original_object_equality:42,omitted_original_units:0},"independent exact52-object domain partition");
 const domain={manifest_unit_order:order,all_original_source52:original,unchanged_original_objects:unchanged,
  changed_original_units:changed,new_units:added,original_object_names:order.filter(k=>Object.prototype.hasOwnProperty.call(unchanged,k)),
  changed_units:order.filter(k=>!Object.prototype.hasOwnProperty.call(unchanged,k)),counts,
  all_eligible_original_object_gates_retained:true,original_compiler:C.compiler,original_linker:C.linker,
  original14_limits:C.limits,new_object_sizes_inferred:false,native_image_size_inferred:false,
  compiled_objects_observed:false,qualification_transferred:false};
 eq(domain,D.original_object_domain_from_complete_descriptors,"entire independent object domain equals bound derivation");
 eq(domain,SD.original_object_domain_after,"entire independent object domain equals actual SOURCE derivation");
 eq(domain.counts,RI.original_object_domain,"independent object-domain counts equal review-input");
 eq(domain.counts,ready.original_object_domain.counts,"independent object-domain counts equal final READY");
 eq(domain.original_object_names,ready.original_object_domain.original_object_names,"all original object equality names in final READY");
 eq(ready.original_object_domain.helper,RI.before.O,"final READY original O program");
 eq(ready.original_object_domain.input,RI.after.OI,"final READY O input");
 need(ready.original_object_domain.physical_admission_executed===false&&ready.original_object_domain.physical_admission_still_required===true,"READY descriptor-only versus physical admission");
 need(!!o.derive_domain&&!!o.admit_original_object_domain,"original O pure and physical interfaces present");
 has(o.admit_original_object_domain,"regular_tree(candidate) == set(spec[\"source82\"])","original physical82 inventory gate");
 has(o.admit_original_object_domain,'raw = custody.read(candidate / relative_path, pin3(expected))',"all82 originals must be read at actual runtime");
 has(o.admit_original_object_domain,'authority["source_input"]["source82"] == spec["source82"]',"original O true SOURCE input field");
 has(o.admit_original_object_domain,'authority["source_derivation"]["source82_after"] == spec["source82"]',"original O true SOURCE derivation field");
 eq(D.physical_original_object_admission_executed,false,"descriptor derivation not physical admission");
 for(const [k,v] of Object.entries({stages:9,phases:16,batch_seconds:600,roles:536,priorities:209,required_whole:25,console_bytes:2097152}))
  eq(D.preserved[k],v,"declared unchanged downstream constraint "+k);
 eq(D.preserved.original14_limits,MI.original14_limits,"derivation original14 limits");
 eq(D.preserved.retained68,MI.retained_files,"all68 retained descriptors across derivation");
 eq(D.preserved.parse_reuse,constant(raw.after_Batch,"PARSE_REUSE"),"unchanged pure parser helper pin");
 eq(D.preserved.cache_implementation_modified,false,"no cache implementation delta");
 need(Object.values(ready.qualification).every(v=>v===false),"bound READY has no actual qualification");
 const ordered=reads.slice().sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:a.blob_sha<b.blob_sha?-1:a.blob_sha>b.blob_sha?1:0);
 return {
  schema:"heptatorch.four-component-batch-materializer.peer-source33.v1",
  status:"PASS_LIMITED_STATIC_INTERFACE_NO_DEFINITE_BLOCKER",
  reviewer:"source33_branch_recovery",
  independence:"I authored the selected four-component SOURCE and earlier Q/outer work. This review is independent only of native_held_review's new Batch/BI/OI/M/MI binding, not of the SOURCE implementation or its semantic proofs.",
  authority:{review_input:inputPin,ready:readyPin,complete_derivation_manifest:dmPin,complete_derivation_identity:DM.whole_identity,before:RI.before,after:RI.after,source_authority:RI.source_authority},
  checks,whole_reads:ordered.length,whole_read_bytes:ordered.reduce((n,p)=>n+p.bytes,0),whole_read_roster:ordered,
  complete_derivation:{parts:DM.parts.length,bytes:DM.whole_identity.bytes,whole_three_identities:true,logical_blob_fetched:false},
  complete_program_forward_inverse:programEdits,complete_JSON_field_forward_inverse:inputFields,
  preserved_definition_counts:{Batch:20,Batch_unchanged:17,Batch_changed:["bind","checked_read","_run_source"],M:13,M_unchanged:13},
  actual_interface:{Batch_bind_slots:5,Batch_run_read_args:3,stages:9,prior_stage_rows_whole_unchanged:8,
   actual_Python_tuple_matches_BI_all9:true,last_index:8,two_real_parent_hops:["70a4 -> 5012","5012 -> 2025"],
   actual_final_I_slot:"batch_binding[4][8][2][4]",stage_adapter_args:21,natural_SOURCE_args:22,
   source_history_sibling:"shared-ua-entry-4397-history",history_outside_final97_and_observing83:true,
   whole_parent_history_report_embedded:true,stage_reader_readonly:true,original_parent_run_and_independent_read_preserved:true,
   M_bind_slots:8,M_run_read_args:10,original_Conv_Q_source_state_preserved:true,
   independent_Batch_read_required:true,separate_checked_read_index8:true,
   both_physical_A_check_sources_preserved:true,all81_nonbuilder_files_and64_units_physically_checked:true,
   physical_O_on_final_SOURCE_only:true,all3_before_cold_guards_preserved:true,later_M_read_valid_after_colds:true},
  runtime_descriptors:{Batch:{files:BI.file_count,Python:BI.python_count,bytes:BI.full_file_bytes},
   M:{files:MI.file_count,Python:MI.python_count,bytes:MI.full_file_bytes},
   independently_reconstructed_complete_unions:true,retained_original_SOURCE_descriptors:843,empty_descriptors_preserved:true},
  source_census:SD.after_counts,original_object_domain:domain,
  constraints:{original14_limits:MI.original14_limits,retained68_descriptors:true,Batch_seconds:600,
   declared_downstream_phases:16,declared_roles:536,declared_priorities:209,declared_required_whole:25,declared_console_bytes:2097152},
  scope:{limited_full_program_and_input_review:true,bound_READY_reviewed:true,author_converter_called:false,
   author_review_entry_called:false,old_CLOSED_entry_called:false,aggregate_or64_unit_bodies_read:false,
   complete1017_or1042_runtime_bodies_read:false,CPython_executed:false,SOURCE_executed:false,
   physical_O_admission_executed:false,native_or_cold_executed:false,Actions_logs_or_artifacts_read:false,
   refs_written:false,downstream_Q_outer_YAML_reviewed:false},
  pending:["actual CPython SOURCE and physical original-object admission",
   "whole runtime dependency bodies and current-tree placement outside this limited review",
   "actual600-second Batch fit, including the retained parent run and independent reads",
   "effective original32MiB M first admission write, subsequent report and emission limits",
   "both cold builds and physical ELF/stack/RELA/link checks",
   "native and numerical qualification; no transfer from previous profiles"]
 };
}
