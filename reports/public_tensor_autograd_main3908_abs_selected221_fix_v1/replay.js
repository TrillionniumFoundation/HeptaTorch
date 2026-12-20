async function replayAbsSelected221SourceFix(packet,readWholePin,U,T,G,capture){
 "use strict";
 const checks=[],reads=[],cache=new Map();
 function need(x,label){checks.push({label,pass:!!x});if(!x)throw Error(label);}
 function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 async function read(p,label){
  need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&/^[0-9a-f]{64}$/.test(p.sha256),"complete read pin "+label);
  if(cache.has(p.blob_sha)){const raw=cache.get(p.blob_sha);need(same(U.identity(raw),{bytes:p.bytes,sha256:p.sha256}),"cached exact source pin "+label);return raw;}
  const slot=reads.length;reads.push({label,pin:p});
  const raw=await readWholePin(p);
  need(typeof raw==="string"&&same(U.identity(raw),{bytes:p.bytes,sha256:p.sha256})&&G.gitBlob(T.encode(raw))===p.blob_sha,"whole source read "+label);
  reads[slot]={label,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};cache.set(p.blob_sha,raw);return raw;
 }
 async function assembled(pin,label){
  const m=JSON.parse(await read(pin,label+" manifest"));let raw="",bytes=0,chars=0;
  for(let i=0;i<m.parts.length;i++){
   const p=m.parts[i];need(p.ordinal===i&&p.byte_offset===bytes&&p.character_offset===chars,"contiguous ordered part "+label+" "+i);
   const part=await read(p,label+" part "+i);need(part.length+p.character_offset===p.character_end,"complete character boundary "+label+" "+i);
   raw+=part;bytes+=p.bytes;chars+=part.length;
  }
  need(bytes===m.whole.bytes&&chars===m.whole_characters&&same(U.identity(raw),{bytes:m.whole.bytes,sha256:m.whole.sha256})&&G.gitBlob(T.encode(raw))===m.whole.blob_sha,"complete reconstructed whole "+label);
  return {raw,manifest:m};
 }
 need(packet.schema==="heptatorch.public.abs-selected221-source-replay-input.v1","fixed source-only replay input");
 const generator=await read(packet.generator,"complete generator"),helper=await read(packet.Python_control_helper,"complete Python control helper");
 const roster=JSON.parse(await read(packet.production_roster,"eight complete production rows"));
 const beforeLineage=await assembled(packet.before_lineage_storage,"parent lineage"),afterLineage=await assembled(packet.after_lineage_storage,"current lineage");
 const input={schema:"heptatorch.public.abs-selected221-order-fix-input.v1",source_parent:packet.source_parent,complete_before:{},before_identities:{},complete_Python_control_helper:helper,Python_control_helper_identity:U.identity(helper)},after={};
 for(const row of roster.complete_files){
  const large=row.path.endsWith("/source-derivations.json");
  const br=large?beforeLineage.raw:await read(row.before,"complete before "+row.path);
  const ar=large?afterLineage.raw:await read(row.after,"complete after "+row.path);
  need(same(U.identity(br),{bytes:row.before.bytes,sha256:row.before.sha256})&&same(U.identity(ar),{bytes:row.after.bytes,sha256:row.after.sha256}),"both full source identities "+row.path);
  input.complete_before[row.path]=br;input.before_identities[row.path]=U.identity(br);after[row.path]=ar;
 }
 const compose=new Function(generator+";return composeAbsSelected221Fix;")();
 const generated=compose(input,U,value=>{if(capture)capture("complete-generated-production-before-inverse",value);});
 const thin={...generated};delete thin.complete_after_files;
 const thinRaw=JSON.stringify(thin,null,2)+"\n";if(capture)capture("complete-derived-result-before-comparison",thinRaw);
 const expectedRaw=await read(packet.complete_edits_and_checks,"complete expected derivation");
 need(thinRaw===expectedRaw,"whole captured source derivation equals frozen expected");
 for(const p of generated.complete_production_order)need(generated.complete_after_files[p]===after[p],"whole emitted production equals frozen after "+p);
 const extension=JSON.parse(await read(packet.original_extension,"complete unchanged Abs extension"));
 const abi=JSON.parse(await read(packet.original_ABI,"complete unchanged original221 ABI"));
 const original=new Map(abi.complete_selected_functions.map(x=>[x.name,x]));
 const rows=extension.complete_current_HIA_source.complete_selected_functions,overlap=rows.filter(x=>original.has(x.name)),audit=[];
 need(rows.length===92&&original.size===221&&overlap.length===49,"complete actual92/221 source tables and49 overlap");
 const fixedFields=["name","module","offset","body","bytes","sha256","ABI"];
 function predicate(row,old,names){return fixedFields.every(k=>same(row[k],old[k]))&&same(old.callees,[...new Set(names)])&&same(row.callees,old.callees.slice().sort());}
 let oldRefusals=0,callCount=0;
 for(const row of overlap){
  const old=original.get(row.name),names=[...row.body.matchAll(/\{"function":"([A-Za-z0-9_]+)"\}/g)].map(m=>m[1]);
  const mult=new Map();for(const n of names)mult.set(n,(mult.get(n)||0)+1);
  need(fixedFields.every(k=>same(row[k],old[k])),"complete original body and ABI fields "+row.name);
  need(same(old.callees,[...new Set(names)]),"original first-occurrence callee sequence "+row.name);
  need(same(row.callees,[...new Set(names)].sort()),"unchanged Abs sorted unique sequence "+row.name);
  need([row,old].every(x=>x.complete_callee_multiplicities.length===mult.size&&x.complete_callee_multiplicities.every(([n,c])=>mult.get(n)===c)),"both complete multiplicity records "+row.name);
  need(predicate(row,old,names),"source-level repaired join "+row.name);
  const oldAccepted=same(row.callees,old.callees);oldRefusals+=Number(!oldAccepted);callCount+=names.length;
  audit.push({name:row.name,complete_original_body_identity:{bytes:row.bytes,sha256:row.sha256},calls:names.length,old_predicate_accepted:oldAccepted,repaired_source_predicate_accepted:true});
 }
 need(oldRefusals===48&&callCount===478,"all original48 order mismatches and478 complete calls");
 const target=overlap.find(x=>x.name==="softmin_protocol_previous_command"),names=[...target.body.matchAll(/\{"function":"([A-Za-z0-9_]+)"\}/g)].map(m=>m[1]);
 const mutations=[
 ["original_callee_order_reversed",(r,o)=>o.callees.reverse()],
 ["original_callee_removed",(r,o)=>o.callees.pop()],
 ["original_callee_duplicated",(r,o)=>o.callees.push(o.callees[0])],
 ["original_callee_replaced",(r,o)=>o.callees[0]="not_an_original_callee"],
 ["abs_callee_order_reversed",(r,o)=>r.callees.reverse()],
 ["original_complete_body_changed",(r,o)=>o.body+="\n"],
 ["original_typed_ABI_changed",(r,o)=>o.ABI[1]=["u32"]],
 ["original_byte_offset_changed",(r,o)=>o.offset++]
 ];
 for(const [name,mutate]of mutations){const row=JSON.parse(JSON.stringify(target)),old=JSON.parse(JSON.stringify(original.get(target.name)));mutate(row,old);need(!predicate(row,old,names),"source-level exact refusal "+name);}
 const log=await read(packet.original_log,"complete original failed job log");
 need(log.includes("ValueError: public Tensor: existing selected221 evidence unchanged: softmin_protocol_previous_command")&&log.includes('getw_source_controls.py", line 126')&&log.includes('abs_source.py", line 303'),"full actual log binds this exact failure without reclassification");
 const proof={schema:"heptatorch.public.abs-selected221-complete-source-replay.v1",status:"PASS_COMPLETE_SOURCE_FIX_REPLAY_ONLY",
  source_parent:packet.source_parent,complete_source_reads:reads,read_count:reads.length,
  complete_production_identities:generated.complete_identities,whole_generated_derivation:U.identity(thinRaw),
  complete_shared_row_review:audit,complete_source_checks:checks,source_check_count:checks.length,
  author_generation_checks:generated.check_count,shared_rows:49,old_order_refusals:48,source_negative_controls:8,
  original11_getw_and4_callee_controls_retained:true,actual_CPython_controls_executed:false,
  actual_CPythons_controls_pending_after_publication:{actual_compiled_predicate_positive_rows:49,exact_negative_controls:8},
  original_failed_run:50649404119,original_failed_job:156287326410,original_failure_reclassified:false,
  native_or_Torch_executed:false,main_workflow_steps:52,warning_workflow_steps:3};
 if(capture)capture("complete-source-replay-before-caller-comparison",proof);
 return proof;
}
