function review3394WholeLedger(ledger, id) {
 const need=(x,m)=>{if(!x)throw Error("3394 ledger review: "+m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 let value=ledger.original_text;need(eq(id(value),ledger.original),"entire original");
 const rows=[];for(const e of ledger.edits){
  need(eq(id(value),e.input)&&value.split(e.before).length-1===e.count,"original edit pin/count");
  const forward=value.split(e.before).join(e.after);let coordinate=value;
  for(let i=e.positions_before.length-1;i>=0;i--){const at=e.positions_before[i];need(coordinate.slice(at,at+e.before.length)===e.before,"forward coordinate");coordinate=coordinate.slice(0,at)+e.after+coordinate.slice(at+e.before.length);}
  need(coordinate===forward&&eq(id(forward),e.output),"both whole forwards");
  need(forward.split(e.after).length-1===e.count&&forward.split(e.after).join(e.before)===value,"whole global inverse");
  let back=forward;for(let i=e.positions_after.length-1;i>=0;i--){const at=e.positions_after[i];need(back.slice(at,at+e.after.length)===e.after,"reverse coordinate");back=back.slice(0,at)+e.before+back.slice(at+e.after.length);}
  need(back===value,"whole coordinate inverse");rows.push({label:e.label,original:e.input,derived:e.output,count:e.count,whole_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true});value=forward;
 }
 need(value===ledger.current_text&&eq(id(value),ledger.current),"entire final");
 return{original:ledger.original,current:ledger.current,edits:rows,all_whole_inverses:true};
}

function reviewSource3394Files(input,g) {
 const id=new Function(input.identityCode)().identity,need=(v,m)=>{if(!v)throw Error("3394 source review: "+m);};
 const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x,eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const cfg=g.config,ns=cfg.namespace,oldNS="tools/current_runtime/current_f32_opcode69_partition3393_v1";
 const rows=[...cfg.parent_parts,...cfg.candidate_parts,...cfg.new_component_files,...cfg.existing_inputs],files={...input.originalFiles,...input.componentFiles,...input.fixedAdditionalSources,...g.files};
 need(rows.length===cfg.fixed_input_count&&rows.length===input.expectedFixedCount&&new Set(rows.map(r=>r.path)).size===rows.length,"whole unique fixed roster");
 const pins=[];for(const r of rows){
  if(cfg.parent_parts.includes(r)||cfg.candidate_parts.includes(r)){
   const rec=input.completePartReadbacks.find(x=>x.path===r.path);
   need(rec&&rec.bytes===r.bytes&&rec.sha256===r.sha256,"complete original literal-part receipt "+r.path);
   pins.push({...r,kind:"whole_part_readback",blob:rec.blob});continue;
  }
  need(typeof files[r.path]==="string"&&eq(id(files[r.path]),{bytes:r.bytes,sha256:r.sha256}),"whole file "+r.path);pins.push({...r,kind:"whole_text_checked"});
 }
 const raw=g.files[ns+"/check.py"],m=/^CONFIG = json.loads\(r'''([\s\S]*?)'''\)$/m.exec(raw);
 need(m&&eq(JSON.parse(m[1]),cfg),"entire embedded config");
 need(g.check_derivation.original_text===input.originalFiles[oldNS+"/check.py"]&&g.check_derivation.current_text===raw,"whole checker endpoints");
 for(const n of ["partition_portable.py","build_portable.py","original_partition_portable.py","partition-derivation.json"])need(g.files[ns+"/"+n]===input.originalFiles[oldNS+"/"+n],"unchanged whole original "+n);
 const plan=JSON.parse(g.files[ns+"/complete-plan.json"]);
 need(eq(plan,JSON.parse(input.planRaw))&&g.files[ns+"/plan.js"]===input.planCode&&eq(plan.unchanged_original_builder_limits,input.originalConfig.original_limits),"entire independent plan and old limits");
 need(plan.units_planned===62&&plan.original_contiguous_grouping.units===65&&plan.total_native_defined_functions===3422&&plan.global_exports===3405&&plan.complete_import_declarations_checked===3908,"fixed actual plan census");
 const defs=s=>{const ms=[...s.matchAll(/^def (\w+)\(/gm)];return Object.fromEntries(ms.map((r,i)=>[r[1],s.slice(r.index,ms[i+1]?.index??s.length)]));},now=defs(raw),old=defs(input.originalFiles[oldNS+"/check.py"]);
 need(now.run===g.run_derivation.current_text&&now.exact_call_bridge===input.exactBridgeCode,"whole runner and ABI code");
 need(now.typed_affected===old.typed_affected.replace(input.selectEdit.before,input.selectEdit.after),"only exact u64-select clause changed");
 for(const n of ["need","pin","physical","whole","unique","document","encode","write","invoke","original_module","parameters","main"])need(now[n]===old[n],"whole unchanged helper "+n);
 need(now.emit_complete_reports===old.emit_complete_reports.split("3393").join("3394"),"entire unchanged transport logic and budgets");
 need((now.run.match(/ = invoke\(/g)||[]).length===4,"four original Python children");
 for(const code of ['structure.check_function(name, raw)','slots.highest_slot(raw)','calls.check_calls','slots.LIMIT == 2047','strict = typed_affected(current, (ADDED, *CONFIG["changed_functions"]))','whole(parent_path, CONFIG["parent"])[0] == parent','all3394_original_block_SSA_and_call_gates_executed=True','status="PASS_ACTUAL_PYTHON3394_COMPOSITION_AND62_UNIT_SOURCE_PARTITION"'])need(raw.includes(code),"mandatory gate "+code);
 return{checker:id(raw),complete_fixed_count:rows.length,complete_fixed_pins:pins,source:plan.source,counts:{units:62,old:65,definitions:3422,exports:3405,imports:3908},original_limits:cfg.original_limits,unchanged_helpers:g.unchanged_helpers};
}

function review3394Workflow(input,g) {
 const id=new Function(input.identityCode)().identity,need=(v,m)=>{if(!v)throw Error("3394 WF review: "+m);};
 const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x,eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const old=JSON.parse(input.originalFiles[".github/workflows/hia-current-f32-opcode69-source3393.yml"]),path=".github/workflows/hia-rankn-f32-leaf-fill-source3394.yml",raw=g.files[path],wf=JSON.parse(raw),steps=wf.jobs.source.steps,cfg=g.config,oldNS="tools/current_runtime/current_f32_opcode69_partition3393_v1",ns=cfg.namespace,checker=g.files[ns+"/check.py"];
 need(steps.length===5&&wf.jobs.source["timeout-minutes"]===45&&wf.jobs.source["runs-on"]==="ubuntu-24.04"&&eq(wf.permissions,{contents:"read"}),"original workflow limits");
 const o=old.jobs.source.steps,syntax=o[1].run.replace(oldNS+"/check.py",ns+"/check.py").replace(JSON.stringify(id(input.originalFiles[oldNS+"/check.py"])),JSON.stringify(id(checker))).replace("PASS_WHOLE_CURRENT3393_CHECKER_PIN_AND_PYTHON_COMPILE","PASS_WHOLE_CURRENT3394_CHECKER_PIN_AND_PYTHON_COMPILE");
 need(steps[1].run===syntax,"whole self-pin and CPython compile gate");
 need(steps[2].run===o[2].run.replace(oldNS+"/check.py",ns+"/check.py")&&steps[2].env.SOURCE_OUTPUT==="${{ runner.temp }}/hia-current3394-python-source","exact controller argv and step env");
 const rows=[...cfg.parent_parts,...cfg.candidate_parts,...cfg.new_component_files,...cfg.existing_inputs],sparse=steps[0].with["sparse-checkout"].split("\n");
 for(const r of rows)need(sparse.some(x=>r.path===x||r.path.startsWith(x+"/")),"whole checkout includes "+r.path);
 need(steps[3].with.path==="${{ runner.temp }}/hia-current3394-python-source/"&&steps[3].with.name==="hia-current3394-python-source-${{ github.run_id }}-${{ github.run_attempt }}","matching artifact path");
 const candidateDir=cfg.candidate_parts[0].path.slice(0,cfg.candidate_parts[0].path.lastIndexOf("/"));
 need(eq(wf.on.push.paths,[path,ns+"/**",cfg.component+"/**",candidateDir+"/aggregate.part-*.hepta"]),"intended trigger paths");
 const restored=JSON.parse(raw),r=restored.jobs.source.steps;
 restored.name=old.name;restored.on.push.paths=old.on.push.paths;
 r[0].name=o[0].name;r[0].with["sparse-checkout"]=o[0].with["sparse-checkout"];r[1].run=o[1].run;r[2].env=o[2].env;r[2].run=o[2].run;r[3].with.name=o[3].with.name;r[3].with.path=o[3].with.path;r[4].run=o[4].run;
 need(eq(restored,old),"all other workflow properties unchanged");
 need(steps[4].run===o[4].run.replace("CURRENT3393_SOURCE_ARTIFACT_IDENTITY","CURRENT3394_SOURCE_ARTIFACT_IDENTITY"),"whole artifact identity gate");
 return{workflow:id(raw),steps:5,timeout_minutes:45,all_original_actions_and_permissions_unchanged:true,all_fixed_paths_checkout_covered:rows.length,checker_pin:id(checker),complete_compile_gate_preserved:true,exact_step_ENV_and_artifact_paths:true,all_other_workflow_fields_unchanged:true};
}
