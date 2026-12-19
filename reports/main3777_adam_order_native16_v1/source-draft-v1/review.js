function reviewAdamNative16SourceBundle(I,U){
 const checks=[],id=x=>U.identity(x),stable=x=>JSON.stringify(x,(k,v)=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.keys(v).sort().map(z=>[z,v[z]])):v),eq=(a,b)=>stable(a)===stable(b);
 const need=(v,m)=>{if(!v)throw new Error(m);checks.push({label:m,pass:true});};
 const N="tools/current_runtime/main3777_adam_order_native_v1/",A="tests/main3777_adam_order_public16_v1/";
 const n=I.native.files,a=I.application.files,w=I.workflow,NC=JSON.parse(n[N+"contract.json"]),AC=JSON.parse(a[A+"contract.json"]),base=JSON.parse(I.baseline["tools/current_runtime/main3777_streamed_linker_native_v1/contract.json"]);
 const source={bytes:12195074,sha256:"c55d5622e9b5c7ff249b8f254175187d34876fec56748a888859d60cc11e2d53"};
 need(Object.keys(n).length===17&&Object.keys(a).length===24&&w.report.steps===20,"complete17 native24 application20 workflow steps");
 need(eq(source,NC.candidate)&&eq(source,AC.source)&&eq(NC.Owner_source,AC.Owner_source),"exact current source and complete unchanged Owner");
 need(NC.native_execution_enabled===false&&AC.execution_enabled===false&&NC.actual_source_preflight===null&&NC.actual_runtime_native_identity===null&&AC.actual_runtime_image===null,"draft disabled with current actual outcomes separately pending");
 for(const key of ["base_inputs","limits","source_partition_limits","source_packing_limits","compiler","linker","recorded_builder","qualified_streamed_linker","streamed_linker_source","exact_external_interfaces","Owner_source","RNG_source"])
  need(eq(NC[key],base[key]),"entire original contract unchanged "+key);
 need(Object.keys(NC.base_inputs).length===215&&Object.keys(NC.repository_inputs).length===232&&Object.keys(NC.local_inputs).length===16,"215 baseline232 producer16 local sources");
 for(const [p,v]of Object.entries(NC.local_inputs))need(eq(v,id(n[N+p])),"complete native local "+p);
 for(const[p,s]of Object.entries(n))need(eq(AC.native_producer_files[p],id(s)),"complete app producer pin "+p);
 for(const[p,v]of Object.entries(AC.files))need(eq(v,id(a[A+p])),"complete app local "+p);
 need(Object.keys(AC.files).length===23&&!Object.hasOwn(AC.files,"contract.json"),"exact23 self-independent app inputs");
 function ledger(original,current,L,label){
  need(eq(id(original),L.original)&&eq(id(current),L.current),"whole endpoints "+label);let raw=original;
  for(let k=0;k<L.edits.length;k++){
   const r=L.edits[k];need(eq(id(raw),r.before_source||r.original)&&raw.indexOf(r.before)===r.at&&raw.split(r.before).length===2,"unique original edit "+label+"/"+k);
   raw=raw.slice(0,r.at)+r.after+raw.slice(r.at+r.before.length);need(eq(id(raw),r.after_source||r.current),"whole intermediate "+label+"/"+k);
  }
  need(raw===current,"whole forward "+label);let g=current,c=current;
  for(let k=L.edits.length-1;k>=0;k--){const r=L.edits[k];need(g.split(r.after).length===2&&c.slice(r.at,r.at+r.after.length)===r.after,"two inverse contexts "+label+"/"+k);g=g.replace(r.after,r.before);c=c.slice(0,r.at)+r.before+c.slice(r.at+r.after.length);}
  need(g===original&&c===original,"whole global coordinate inverse "+label);
 }
 for(const[f,L]of Object.entries(I.native.complete_derivations)){
  const old=I.baseline["tools/current_runtime/main3777_streamed_linker_native_v1/"+f],current=n[N+f];
  if(f==="compose.py"){
   need(eq(id(old),L.original)&&eq(id(current),L.current)&&old===L.complete_original&&current===L.complete_current,"explicit whole old/new composition wrapper");
   need(old.replace(old,current)===current&&current.replace(current,old)===old,"whole composition wrapper replacement inverse");
  }else ledger(old,current,L,"native/"+f);
 }
 ledger(I.originals.native,a[A+"native.py"],I.application.complete_core_derivations["native.py"],"app/native.py");
 ledger(I.originals.compare,a[A+"compare.py"],I.application.complete_core_derivations["compare.py"],"app/compare.py");
 for(const[f,k]of [["public_wire.py","wire"],["run_native.py","runner"],["basis-resource.py","resource"],["basis-supervisor.py","supervisor"],["cases.json","cases"]])need(a[A+f]===I.originals[k],"whole original "+f);
 function fn(raw,name){const m=new RegExp("^def "+name+"\\(","m").exec(raw);need(!!m,"function exists "+name);const tail=raw.slice(m.index),next=/\n(?:def |class |if __name__)/.exec(tail.slice(1));return next?tail.slice(0,next.index+1):tail;}
 const native=a[A+"native.py"],compare=a[A+"compare.py"],B=a[A+"build_admission.py"],controller=a[A+"controller.py"],archive=a[A+"archive.py"];
 need(fn(I.originals.native,"observe")===fn(native,"observe"),"entire original observer behavior and release EOF");
 need(compare.slice(0,compare.indexOf("def main():"))===I.originals.compare.slice(0,I.originals.compare.indexOf("def main():")),"entire SavedAdamDefaultReader and all original helper definitions");
 function numeric(s){return s.slice(s.indexOf("    differences=[];counts="),s.indexOf("    result=dict(schema="));}
 need(numeric(compare)===numeric(I.originals.compare),"entire original numeric policy and full wire replay body");
 const plan=JSON.parse(a[A+"cases.json"]),R=JSON.parse(a[A+"reference-observed/actual-provenance/adam-default-step-report.json"]),O=JSON.parse(a[A+"reference-observed/report.json"]),P=JSON.parse(a[A+"reference-observed/actual-provenance/report.json"]);
 const fields=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","retains_grad","logical_hex"];
 need(eq(plan.public_tensor_fields,fields)&&plan.original_tensor_fields.length===14&&plan.original_tensor_fields.includes("is_view")&&plan.original_tensor_fields.includes("storage_hex"),"original twelve public fields and fourteen archived reference fields");
 need(eq(plan.comparison,{policy:"exact_complete_finite_words_and_all_public_metadata",f32_tolerance:0,f64_tolerance:0,signed_zero_exact:true})&&eq(AC.comparison,plan.comparison),"exact finite words and signedzero zero tolerance");
 need(plan.cases.length===R.rows.length&&R.rows.length===16,"all16 actual original specs");
 let cycles=0,snapshots=0;
 for(let k=0;k<16;k++){const x=plan.cases[k],r=R.rows[k];need(eq(x,r.spec)&&x.name===r.name&&r.status==="PASS_COMPLETE_REFERENCE_OBSERVATION","complete historical actual spec "+k);need(x.cycles.length===r.cycles.length&&r.cycles.length===8&&r.snapshots===x.expected_snapshot_count&&r.snapshot_count===r.snapshots,"complete historical actual population "+k);cycles+=r.cycles.length;snapshots+=r.snapshots;}
 need(cycles===128&&snapshots===3104&&AC.planned_per_image.public_frames===12512&&AC.planned_per_image.field_comparisons===37248,"all original planned counters separate from new actual");
 for(const[p,v]of Object.entries(AC.reference_observed_files))need(eq(v,id(a[A+"reference-observed/"+p])),"whole immutable historical bytes "+p);
 need(eq(AC.fixed_reference,{bytes:2234928,sha256:"afa35abf595e9ad5589265211a93e7f75bfc0891a93f1a2802fc986ebd5923b1"})&&eq(R.case_source,id(a[A+"cases.json"])),"exact complete original reference and case source");
 need(eq(R.actual_process,P.actual_process)&&eq(P.actual_process.argv,O.process.argv)&&P.actual_process.pid===O.process.pid,"complete actual historical process no current reexecution");
 need(O.private_files===17467&&O.official_members===12567&&O.entire_before_after_custody_equal===true,"original reported private custody scope preserved");
 need(!eq(O.before,O.after)&&eq({bytes:O.before.bytes,sha256:O.before.sha256},{bytes:O.after.bytes,sha256:O.after.sha256})&&O.before.bytes===12793915,"distinct physical original custody rows with equal full content");
 need(compare.includes("need({k:outer['before'][k] for k in ('bytes','sha256')}=={k:outer['after'][k] for k in ('bytes','sha256')}==")&&compare.includes("complete_original_private_before=outer['before'],complete_original_private_after=outer['after']"),"content projection correct with both full original rows retained");
 need(!compare.includes("get(actual['python']['path'],actual['python'])")&&AC.original_private_environment_reopened===false&&AC.actual_Torch_reexecuted===false,"explicit history does not reopen original private environment");
 need(Object.values(P.oracle_provenance.checks).length===11&&Object.values(P.oracle_provenance.checks).every(x=>x===true)&&P.oracle_provenance.observed.version==="2.15.0+cpu"&&P.oracle_provenance.observed.git_commit==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"&&P.actual_cpu_capability==="AVX2"&&P.torch_threads===1,"complete original fixed Torch provenance facts only");
 need(B.includes('SOURCE = dict(bytes=12195074,sha256="'+source.sha256+'")')&&B.includes(JSON.stringify(id(n[N+"common.py"]))),"exact current source and common-module identity");
 need(controller.includes(JSON.stringify(id(B)))&&archive.includes(JSON.stringify(id(B))),"whole admission helper in controller and archive");
 const tokens=['source.originals(inputs,base,contract)','source.bind(build_root/"admission",base,contract)','linker.rebind(build_root,base,upstream,contract)','original.check_native(native_dir,contract)','cold.check_native_arguments(native_dir,reports[side],contract)','tuple(row["phase"] for row in registry["phases"])==run.NORMAL','registry["context"]==run.workflow_context()','registry["complete_workflow"]==dict(identity=pin(workflow),file=workflow_fact)','row["argv"]==run.command(row["phase"],build_root,base,upstream,contract)','row["timeout_seconds"]==1800','original.check_receipt(row["process_receipt"]','actual["application_compiler_linker_children"]==128','actual["separately_recorded_fresh_linker_children"]==8','len(comparisons)==130','lf["stat"]["st_ino"]','left==right','facts=inputs.finish()','C.read(producer_root/NAMESPACE/"contract.json")==(contract_raw,contract_fact)'];
 for(const t of tokens)need(B.includes(t),"complete current source/native/physical interface "+t);
 for(const f of ["originals","bind","check_partition"])need(new RegExp("^def "+f+"\\(","m").test(n[N+"source.py"]),"actual current source API "+f);
 need(/^def rebind\(/m.test(n[N+"linker.py"])&&/^def check_native_arguments\(/m.test(n[N+"cold.py"])&&/^def command\(/m.test(n[N+"run.py"]),"actual original/current cold linker run APIs");
 need(native.includes("NATIVE=None")&&native.includes("NATIVE=config['native']")&&native.includes("Path(production['images'][config['image_side']]['path'])")&&!native.includes("8492f4f8"),"actual side-specific image no baseline pin");
 need(compare.includes("admission_module.verify(Path(config['gate_root']),Path(config['producer_root']),config)")&&compare.includes("current_build==saved_admission"),"pure report reader binds actual current full producer without executing it");
 for(const t of ['for side in ("a","b"):','result.update(status="FAIL_RETAINED"','finally:\n                C.save(side_root/"result.json",result);C.save(output/"run.json",report)','need(B.verify(gate,producer,config)==binding','report["complete_source_inputs"]=inputs.finish()','native_case_processes_actual=None','native_case_processes_actual=32,cycles_actual=256,snapshots_actual=6208,frames_actual=25024'])
  need(controller.includes(t),"actual attempted-population/failure/custody interface "+t);
 need(controller.indexOf('config.update(native=binding["native"]')<controller.indexOf('command(side+"/native16"')&&controller.indexOf('command(side+"/native16"')<controller.indexOf('command(side+"/pure16"'),"current binding then original population then pure comparison");
 for(const[p,t]of Object.entries(AC.staged_source_map))need(Object.hasOwn(AC.files,t)&&!p.startsWith("/")&&!p.split("/").includes(".."),"complete staged source pin "+p);
 need(controller.includes('"--manifest-sha256",C.identity(encoded(native_manifest))["sha256"]')&&controller.includes('"--manifest-sha256",C.identity(encoded(manifest))["sha256"]')&&compare.includes("set(manifest['files'])=="),"exact native/strict source manifests and no omitted file population");
 need(archive.includes(I.archive_core.files)&&archive.includes(I.archive_core.body)&&archive.includes("common=C"),"whole original recursive archive/readback bound to current common");
 need(archive.includes('earlier_failure_conclusions_changed=False')&&archive.includes('original_application_status=attempted["status"]')&&archive.includes('qualification="TRANSPORT_ONLY"'),"complete archive retains actual outcome and scope");
 const wf=w.complete_source,parts=wf.split(/^      -\n/m),steps=parts.slice(1);
 need(parts.length===21&&parts[0].includes('if: "false"')&&parts[0].includes("timeout-minutes: 360")&&parts[0].includes('contents: "read"'),"disabled20step draft original runner permissions and job limit");
 for(const[p,v]of Object.entries(w.all_complete_production_pins)){need(eq(v,Object.hasOwn(n,p)?id(n[p]):Object.hasOwn(a,p)?id(a[p]):NC.repository_inputs[p]),"entire workflow pin "+p);need(w.complete_sparse_roots.some(r=>p===r||p.startsWith(r+"/")),"complete checkout covers "+p);}
 need(Object.keys(w.all_complete_production_pins).length===270,"entire270 workflow source population");
 const pinBlock=steps[3].slice(steps[3].indexOf("          pins = ")+17,steps[3].indexOf("          for name, pin"));need(eq(JSON.parse(pinBlock),w.all_complete_production_pins),"complete emitted Python pin dictionary");
 const ids=steps.map(s=>s.match(/        id: "([^"]+)"/)?.[1]||null);
 need(eq(ids.slice(3,10),["source","linker_source","toolchain","streamed_a","streamed_b","linker_bind","cold"])&&ids[10]==="adam"&&ids[11]==="custody","exact7 phases before app, original custody after app");
 for(const[k,p]of [[3,"source"],[4,"linker-source"],[5,"toolchain"],[6,"streamed-a"],[7,"streamed-b"],[8,"linker-bind"],[9,"cold"],[11,"custody"]])
  need(steps[k].includes(N+"run.py --phase "+p+' --base "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --root "$RUNNER_TEMP/hia-main3777-adam-order"'),"original exact phase CLI "+p);
 need(steps[10].includes('if: "success() && steps.cold.outcome == \'success\'"')&&steps[10].includes(A+"controller.py")&&steps[10].includes(id(a[A+"contract.json"]).sha256),"app only after successful cold with whole current contract");
 need(steps[12].includes('if: "always()"')&&steps[12].includes(id(n[N+"contract.json"]).sha256)&&steps[13].includes('if: "always() && steps.adam.outcome != \'skipped\'"')&&steps[13].includes(id(a[A+"contract.json"]).sha256),"both full archives after application failure");
 need(steps[14].includes('id: "upload"')&&steps[15].includes("steps.upload.outcome == 'failure'")&&steps[17].includes('id: "application_upload"')&&steps[18].includes("steps.application_upload.outcome == 'failure'"),"separate whole archives original retry rules");
 for(const k of [14,15,17,18])need(steps[k].includes("include-hidden-files: true")&&steps[k].includes('if-no-files-found: "error"')&&steps[k].includes("retention-days: 14"),"original complete artifact controls "+k);
 const originalParts=w.complete_original_source.split(/^      -\n/m),trans=originalParts.slice();
 for(const r of w.complete_step_derivations){need(trans[r.part]===r.before&&eq(id(r.before),r.before_identity)&&eq(id(r.after),r.after_identity),"complete workflow edit "+r.part);trans[r.part]=r.after;}
 const q=w.complete_added_steps,expected=trans.slice(1,11).concat([q.application],trans.slice(11,13),[q.application_archive],trans.slice(13),[q.upload,q.retry,q.final]);
 need(wf===trans[0]+expected.map(s=>"      -\n"+s).join(""),"entire exact workflow five-step addition assembly");
 for(const r of w.complete_step_derivations.slice().reverse()){need(trans[r.part]===r.after,"exact inverse workflow "+r.part);trans[r.part]=r.before;}
 need(trans[0]+trans.slice(1).map(s=>"      -\n"+s).join("")===w.complete_original_source,"entire original15step workflow inverse");
 return {schema:"heptatorch.main3777-adam-order.native16-source-interface-review.v1",status:"PASS_SOURCE_DRAFT_ONLY",checks:checks.length,complete_checks:checks,production_files:Object.fromEntries(Object.entries({...n,...a,[w.path]:wf}).map(([p,s])=>[p,id(s)])),
 source,Owner:NC.Owner_source,actual_historical_reference:AC.fixed_reference,original_public_fields:fields,archived_reference_only_fields:["is_view","storage_hex"],all_original_native_and_resource_limits_preserved:true,planned_native_processes:32,planned_per_image:{cases:16,cycles:128,snapshots:3104,frames:12512},actual_successor_image:null,actual_successor_Adam_qualification:null,original_private_environment_reopened:false,Python_executed:false,native_executed:false,Torch_executed:false,prior_reference_shape_defect_preserved:I.shape_failure,qualification:"HOLD"};
}