function createMseReportingReview(U) {
 const J=v=>JSON.stringify(v),clone=v=>JSON.parse(J(v));
 const sorted=v=>Array.isArray(v)?v.map(sorted):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,sorted(v[k])])):v;
 const canonical=v=>JSON.stringify(sorted(v),null,2)+"\n";
 const py=v=>v===null?"None":typeof v==="boolean"?(v?"True":"False"):typeof v==="string"?J(v):Array.isArray(v)?"["+v.map(py).join(",")+"]":typeof v==="object"?"{"+Object.keys(v).map(k=>J(k)+":"+py(v[k])).join(",")+"}":String(v);
 function functions(raw){
  const rows={};for(const m of raw.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)){
   const headerEnd=raw.indexOf("):\n",m.index);
   if(headerEnd<0)throw Error("complete fixed function header "+m[1]);
   let end=headerEnd+3;const rest=raw.slice(end),next=/^[^\s#][^\n]*(?:\n|$)/m.exec(rest);
   end=next?end+next.index:raw.length;
   if(rows[m[1]])throw Error("duplicate top-level function "+m[1]);
   rows[m[1]]=raw.slice(m.index,end);
  }return rows;
 }
 function review(input,raws){
  const checks=[],need=(x,n)=>{if(!x)throw Error(n);checks.push(n);},eq=(a,b,n)=>need(canonical(a)===canonical(b),n),get=role=>{
   const p=input.sources[role],raw=raws[p.blob_sha];eq(U.identity(raw),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256},"complete source "+role);return raw;
  };
  const r={};for(const role of Object.keys(input.sources))r[role]=get(role);
  const ledger=JSON.parse(r.ledger),map=JSON.parse(r.map),sets=JSON.parse(r.sets),oldMap=JSON.parse(r.old_interface),C=JSON.parse(r.after_source_contract),N=JSON.parse(r.after_native_contract);
  need(ledger.complete_text_derivations.length===5&&input.complete_production.length===9,"five full text derivations and nine complete production paths");
  need(new Set(input.complete_production.map(p=>p.path)).size===9,"unique nine paths");
  for(const row of ledger.complete_text_derivations){
   const before=raws[row.before_source.blob_sha],after=raws[row.after_source.blob_sha];
   need(before===row.complete_before&&after===row.complete_after,"whole physical before and after "+row.role);
   let value=before;
   for(const e of row.edits){need(value.slice(e.offset,e.offset+e.before.length)===e.before,"forward literal "+row.role+"/"+e.ordinal);value=value.slice(0,e.offset)+e.after+value.slice(e.offset+e.before.length);}
   need(value===after,"whole forward "+row.role);
   for(const e of [...row.edits].reverse()){need(value.slice(e.offset,e.offset+e.after.length)===e.after,"inverse literal "+row.role+"/"+e.ordinal);value=value.slice(0,e.offset)+e.before+value.slice(e.offset+e.after.length);}
   need(value===before,"whole inverse "+row.role);
  }
  let restored=clone(C);delete restored.reporting_successor;restored.lineage=oldMap.lineage;
  need(canonical(restored)===r.before_source_contract,"complete source contract inverse");
  restored=clone(N);restored.source_contract=oldMap.source_contract;restored.source_checker=oldMap.source_checker;
  need(canonical(restored)===r.before_native_contract,"complete native contract two-field inverse");
  eq(N.local_inputs,JSON.parse(r.before_native_contract).local_inputs,"all14 local native body pins unchanged");
  need(Object.keys(N.local_inputs).length===14&&N.native_execution_enabled===false&&N.actual_source_qualification===null&&N.actual_native_image===null,"no native qualification transferred");
  eq(N.source_contract,input.sources.after_source_contract,"native exact reporting SOURCE descriptor");
  eq(N.source_checker,input.sources.after_source_checker,"native exact reporting SOURCE checker");
  need(r.after_source_checker.includes("CONTRACT = "+J({bytes:N.source_contract.bytes,sha256:N.source_contract.sha256}))&&r.after_source_checker.includes('CONTRACT_PATH = "'+N.source_contract.path+'"'),"actual checker contract pin and distinct path");
  const beforeL=functions(r.before_lineage),afterL=functions(r.after_lineage),beforeS=functions(r.before_source_checker),afterS=functions(r.after_source_checker),unchanged=[];
  eq(Object.keys(afterL).filter(n=>n!=="load_reporting_parent"),Object.keys(beforeL),"exact lineage function inventory plus one explicit loader");
  for(const name of Object.keys(beforeL))if(!["execute_parent","validate_three_layer_source_report"].includes(name)){
   need(beforeL[name]===afterL[name],"whole original lineage function "+name);unchanged.push({scope:"lineage",name,identity:U.identity(beforeL[name])});
  }
  eq(Object.keys(afterS),Object.keys(beforeS),"no added HIA checker function or alternate SOURCE path");
  for(const name of Object.keys(beforeS))if(!["report_dependencies","validate_complete_source_report","run"].includes(name)){
   need(beforeS[name]===afterS[name],"whole original checker function "+name);unchanged.push({scope:"checker",name,identity:U.identity(beforeS[name])});
  }
  const inv=JSON.parse(r.parent_inverse);
  need(inv.edits.length===7&&inv.before.complete_utf8===r.old_parent_checker&&inv.after.complete_utf8===r.reporting_parent_checker,"actual whole old/new3963 producer inverse");
  let parent=r.old_parent_checker;for(const e of inv.edits){need(parent.slice(e.offset,e.offset+e.before.length)===e.before,"actual parent forward "+e.ordinal);parent=parent.slice(0,e.offset)+e.after+parent.slice(e.offset+e.before.length);}
  need(parent===r.reporting_parent_checker,"actual complete corrected parent, never a fabricated report");
  for(const e of [...inv.edits].reverse()){need(parent.slice(e.offset,e.offset+e.after.length)===e.after,"actual parent inverse "+e.ordinal);parent=parent.slice(0,e.offset)+e.before+parent.slice(e.offset+e.after.length);}
  need(parent===r.old_parent_checker,"actual preserved3963 checker recovered");
  const p=C.reporting_successor;
  eq(p.parent_reporting_proof,map.parent_reporting_proof,"source and interface complete proof same fields");
  need(r.after_lineage.includes("REPORTING_PARENT_CHECKER = "+py(map.parent_reporting_proof.executed_checker))&&r.after_lineage.includes("REPORTING_PARENT_INVERSE = "+py(map.parent_reporting_inverse))&&r.after_lineage.includes("REPORTING_PARENT_PROOF = "+py(map.parent_reporting_proof)),"all actual lineage constants exactly match source descriptor");
  eq(p.parent_reporting_proof.parent_reporting_successor,inv.parent_reporting_proof,"same corrected3960 descendant proof");
  need(afterL.load_reporting_parent.includes('module.validate_contract(parent)')&&afterL.load_reporting_parent.includes('current == historical_raw')&&afterL.load_reporting_parent.includes('current == reporting_raw')&&afterL.load_reporting_parent.includes('and len(proof["edits"]) == 7'),"complete loader validates full two-way bodies before selected module");
  const ex=afterL.execute_parent;
  need(ex.indexOf("validate_inverse_proof(")<ex.indexOf("load_reporting_parent(")&&ex.indexOf("load_reporting_parent(")<ex.indexOf('directory = output /')&&ex.indexOf("executed_checker=REPORTING_PARENT_CHECKER")<ex.indexOf("returned = original.run(directory)"),"inverse, source admission and exact execution capture precede run");
  need(ex.includes("original_two_layer_checker_executed=False")&&ex.includes("explicit_reporting_successor_executed=True")&&afterL.validate_three_layer_source_report.includes('prior["original_two_layer_checker_executed"] is False')&&afterL.validate_three_layer_source_report.includes('prior["explicit_reporting_successor_executed"] is True'),"validator does not relabel historical body execution");
  need(ex.includes("except BaseException as primary:")&&ex.includes('attempt["report_capture_secondary"]')&&ex.includes('attempt["complete_unparsed_original_report_hex"]')&&ex.includes('attempt["complete_noncanonical_original_report_utf8"]'),"all complete primary, secondary and original return capture paths retained");
  need(afterS.run.indexOf("report_dependencies(C,bind)")<afterS.run.indexOf("before = dict(facts)")&&afterS.run.includes('need(facts == before, "report validation introduces no unchecked source input")'),"complete new dependency preload before unchanged final custody gate");
  need(afterS.validate_complete_source_report.includes('type(value["imports"]) is int')&&afterS.validate_complete_source_report.includes('sum(row["imports"] for row in value["complete_unit_metrics"])'),"current imports strictly integer and all64-derived");
  const reports=[r.current_strict_reader,r.parent_strict_reader];
  need(reports.every(s=>s.includes('imports'))&&!input.complete_production.some(p=>[input.sources.current_strict_reader.path,input.sources.parent_strict_reader.path].includes(p.path)),"both strict existing report readers stay outside production changes");
  for(const field of ["load_parent","complete_inverse","validate_inverse_proof","compare_complete_source_reports"])need(typeof beforeL[field]==="string"&&beforeL[field].startsWith("def "+field+"(")&&beforeL[field]===afterL[field],"entire existing inverse/comparison "+field);
  eq(map.native_files,oldMap.native_files,"complete native helper map unchanged");
  eq(map.interfaces.activation_allowed_fields,["native_execution_enabled","actual_source_qualification","status"],"exact three allowed actual activation fields");
  eq(map.interfaces.source_comparison_API.parameters,["left","right","C","bind"],"full report comparison API unchanged");
  const base=JSON.parse(r.parent_input_sets);
  eq(sets.parent3963_source_report,base.current_source_report,"all248 actual parent report source pins retained");
  eq(sets.parent3960_source_report,base.unchanged_parent3960_source_report,"all164 actual ancestor report source pins retained");
  const factory=()=>{const m=new Map();return{add(p){need(p&&typeof p.path==="string"&&typeof p.blob_sha==="string","physical source pin");const got=m.get(p.path);if(got)eq({blob_sha:got.blob_sha,bytes:got.bytes,sha256:got.sha256},{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256},"repeated whole source pin "+p.path);m.set(p.path,{path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});},value(){return[...m.values()].sort((a,b)=>a.path.localeCompare(b.path));}};};
  const dep=[p.historical_source_contract,C.lineage,C.immediate_parent_checker,C.immediate_parent_contract,p.parent_reporting_checker,p.parent_reporting_inverse],plan=JSON.parse(r.plan_manifest).complete_ordered_parts;
  const src=factory();base.current_source_report.files.forEach(q=>src.add(q));[input.sources.after_source_contract,input.sources.after_source_checker,...dep].forEach(q=>src.add(q));
  const keys=[...new Set([...r.after_source_checker.matchAll(/(?:bind|source_module)\(C\["([^"]+)"\]/g)].map(m=>m[1]))];
  for(const key of keys)src.add(C[key]);for(const q of C.complete_units)src.add(q);for(const q of plan)src.add(q);
  eq(src.value(),sets.current_source_report.files,"complete273 current source bind closure from actual field calls and inherited inputs");
  const consumer=factory();consumer.add(input.sources.after_native_contract);Object.values(oldMap.native_files).forEach(q=>consumer.add(q));[input.sources.after_source_contract,input.sources.after_source_checker,...dep,C.lineage_controls].forEach(q=>consumer.add(q));
  eq(consumer.value(),sets.consumer_source_report.files,"complete24 consumer bind closure");
  const prepare=factory();[input.sources.after_native_contract,input.sources.after_source_contract,input.sources.after_source_checker,C.manifest,C.complete_plan_manifest,C.aggregate_reconstruction,C.source_interface,oldMap.native_files["portable.py"],N.dependencies.probe_composer,oldMap.native_files["probe.hepta"],...dep,...plan,...C.complete_units].forEach(q=>prepare.add(q));
  eq(prepare.value(),sets.preparation.repository.files,"complete87 preparation repository bind closure");
  eq([sets.current_source_report.count,sets.parent3963_source_report.count,sets.parent3960_source_report.count,sets.consumer_source_report.count,sets.preparation.repository.count],[273,248,164,24,87],"exact independent role populations");
  need(sets.preparation.generated_input_paths.length===66&&new Set(sets.preparation.generated_input_paths).size===66&&sets.preparation.complete_output_paths.length===74&&new Set(sets.preparation.complete_output_paths).size===74&&sets.automatic_source_collection.files.length===75,"all finite output/input file populations");
  need(sets.preparation.complete_output_paths.includes("source-check/complete-parent3963-source/complete-parent3960-source/source-report.json")&&sets.preparation.complete_output_paths.includes("source-check/complete-parent3963-source/source-report.json"),"all three actual report directories included");
  need(r.prepare.includes("checker.validate_complete_source_report(report,source,source_bind)")&&r.build.includes("source_checker.compare_complete_source_reports(")&&r.build.includes('"whole_parent3960_and3940_SOURCE_reports_compared"'),"actual unchanged native consumers enforce new full validators and all report layers");
  need(r.controls.includes('L, reporting, parent = S.report_dependencies(C,bind)')&&r.controls.includes('len(rows) == 17')&&r.controls.includes('compile(ast.Expression(selected[0].args[0])')&&!r.controls.includes('reporting.run(')&&!r.controls.includes('S.run('),"generated17 controls use actual import/AST APIs without running complete HIA suite");
  need((r.after_workflow.match(/^      - name:/gm)||[]).length===3&&(r.before_workflow.match(/^      - name:/gm)||[]).length===3,"same three-step SOURCE workflow");
  for(const key of ["after_source_contract","after_source_checker","after_native_contract","controls"])need(r.after_workflow.includes(input.sources[key].sha256+"  "+input.sources[key].path),"whole workflow pin "+key);
  need(r.after_workflow.includes("python3.12 -I -S -B "+input.sources.controls.path)&&r.after_workflow.includes("python3.12 -I -S -B "+input.sources.after_source_checker.path),"actual controls and corrected producer wired to CI");
  need(r.after_workflow.includes("/continuation/")&&r.after_workflow.includes("/tools/")&&r.after_workflow.includes("/tests/"),"all complete source and physical parts available to checkout");
  const lines=r.after_workflow.split("\n"),runs=[];for(let i=0;i<lines.length;i++)if(/^\s+run: \|$/.test(lines[i])){const indent=lines[i].search(/\S/)+2;let text="";for(let j=i+1;j<lines.length;j++){if(lines[j]&&lines[j].search(/\S/)<indent)break;text+=lines[j].slice(indent)+"\n";}need(text.length<=21000,"complete SOURCE run scalar <=21000");runs.push({characters:text.length,complete_run:text});}
  return{schema:"heptatorch.unified3991.reporting-successor.finite-review.v1",status:"PASS_FINITE_SOURCE_ONLY",check_count:checks.length,complete_checks:checks,complete_preserved_functions:unchanged,complete_production:input.complete_production,complete_input_populations:{current:273,parent3963:248,parent3960:164,consumer:24,prepare_repository:87,prepare_generated:66},complete_run_scalars:runs,future_CPython_controls:17,actual_CPython:false,actual_complete_HIA_SOURCE:false,actual_native:false,actual_Torch:false,old_run_restarted:false};
 }
 return{review};
}
