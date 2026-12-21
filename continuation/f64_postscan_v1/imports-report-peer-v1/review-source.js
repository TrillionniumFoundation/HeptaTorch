function createImportsReportPeer(U) {
  const pair = p => ({bytes:p.bytes,sha256:p.sha256});
  const id = p => ({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const canon = v => v===null||typeof v!=="object" ? JSON.stringify(v)
    : Array.isArray(v) ? "["+v.map(canon).join(",")+"]"
    : "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";
  const same = (a,b) => canon(a)===canon(b);
  function functions(raw) {
    const starts=[...raw.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*/gm)];
    return Object.fromEntries(starts.map((m,i)=>[m[1],raw.slice(m.index,i+1<starts.length?starts[i+1].index:raw.length)]));
  }
  async function run(input,readRaw) {
    const checks=[], reads=[], raw={}, blobs=new Map();
    const check=(ok,label)=>{if(!ok){const e=new Error(label);e.complete_checks=checks;throw e;}checks.push(label);};
    for(const [role,p] of Object.entries(input.sources)) {
      check(!p.logical_only&&p.blob_sha!==input.fenced_object,"physical allowed SOURCE "+role);
      const reused=blobs.has(p.blob_sha), text=reused?blobs.get(p.blob_sha):await readRaw(p);
      check(typeof text==="string"&&same(id(U.identity(text)),id(p)),"whole identity "+role);
      blobs.set(p.blob_sha,text);raw[role]=text;reads.push({role,pin:p,source:reused?"same-whole-blob-in-this-invocation":"complete-reader-callback"});
    }
    const J=k=>JSON.parse(raw[k]), oldR=J("old_roster"), R=J("final_roster");
    check(R.rows.length===24&&oldR.rows.length===24,"complete24 production roster");
    const byPath=Object.fromEntries(R.rows.map(r=>[r.path,r]));
    check(Object.keys(byPath).length===24,"unique publication paths");
    const finalDelta=R.rows.filter(r=>!same(id(r.after),id(oldR.rows.find(o=>o.path===r.path).after))).map(r=>r.path);
    check(same(finalDelta.sort(),[input.control_path,input.workflow_path].sort()),"only control selector and workflow identity change after original candidate");
    for(const r of R.rows) {
      const body=blobs.get(r.after.blob_sha);
      check(typeof body==="string"&&same(id(U.identity(body)),id(r.after)),"actual final production body "+r.path);
    }
    const apply=(before,after,edits,label)=>{
      let text=before;
      for(const [i,e]of edits.entries()){
        check(e.ordinal===undefined||e.ordinal===i,label+" ordered edit "+i);
        check(text.slice(e.offset,e.offset+e.before.length)===e.before,label+" before "+i);
        text=text.slice(0,e.offset)+e.after+text.slice(e.offset+e.before.length);
      }
      check(text===after,label+" complete forward");
      for(const e of [...edits].reverse()){
        check(text.slice(e.offset,e.offset+e.after.length)===e.after,label+" after");
        text=text.slice(0,e.offset)+e.before+text.slice(e.offset+e.after.length);
      }
      check(text===before,label+" complete inverse");
    };
    const core=J("core"), parentCore=J("parent_core"), delta=J("selector_inverse");
    check(core.before.complete_utf8===raw.old_checker&&core.after.complete_utf8===raw.new_checker&&core.edits.length===7,"current full7 exact source derivation");
    check(parentCore.before.complete_utf8===raw.old_parent&&parentCore.after.complete_utf8===raw.new_parent&&parentCore.edits.length===3,"parent full3 exact source derivation");
    apply(raw.old_checker,raw.new_checker,core.edits,"current");
    apply(raw.old_parent,raw.new_parent,parentCore.edits,"parent");
    check(delta.before.complete_utf8===raw.old_controls&&delta.after.complete_utf8===raw.controls,"selector full before/after");
    apply(raw.old_controls,raw.controls,[delta.edit],"selector");
    check(delta.edit.before.includes('n.name=="run"')&&delta.edit.after.includes('n.name=="check"'),"selector is actual run-to-check correction only");
    const cf=functions(raw.controls), oldCF=functions(raw.old_controls), pf=functions(raw.public_checker), parentFn=functions(raw.new_parent), currentFn=functions(raw.new_checker);
    const wanted=name=>[...raw.public_checker.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)].map(m=>m[1]).filter(x=>x===name);
    const selectorModel=[
      {scope:"original-d7b5",selected:"run",actual_top_level_matches:wanted("run"),accepted:wanted("run").length===1},
      {scope:"corrected-cd264",selected:"check",actual_top_level_matches:wanted("check"),accepted:wanted("check").length===1}
    ];
    check(!selectorModel[0].accepted&&selectorModel[1].accepted,"NON_NATIVE exact source-name filter model reproduces prior refusal and corrected selection");
    check(cf.installed_spec_controls.includes('n.name=="check"')&&oldCF.installed_spec_controls.includes('n.name=="run"'),"actual control contains corrected selection");
    check(pf.check.includes("        identity_rows=")&&pf.check.includes("complete installed Runtime differs from checked historical afterimage only by exact_SPEC pin")&&pf.methods,"selected actual check has complete try identity statements and methods helper");
    check(cf.run.includes("installed_identity=installed_spec_controls(raw)")&&cf.run.includes("dispatch=parent_dispatch_controls(raw)"),"all added real control entry functions are reached");
    check(cf.parent_dispatch_controls.includes('prefix.body = prefix.body[:end] + [ast.Return(value=ast.Constant(value=True))]')&&cf.parent_dispatch_controls.includes('actual_parent_run_calls=0,actual_filesystem_output_calls=0'),"parent controls deliberately stop before output/run boundary");
    const controlsPins=JSON.parse(raw.controls.match(/^PINS = (.*)$/m)[1]);
    const expectedControlRoles={before:"old_checker",after:"new_checker",parent_before:"old_parent",parent_after:"new_parent",reports:"reports",parent_reports:"parent_reports",portable:"portable",fixture:"fixture",public_checker:"public_checker"};
    for(const [k,role]of Object.entries(expectedControlRoles))check(same(id(controlsPins[k]),id(input.sources[role])),"control exact actual dependency "+k);
    for(const marker of ["counter_cases=14","activation_cases=16","parent_dispatch_cases=4","installed_identity_cases=5"])check(cf.run.includes(marker),"declared bounded39 control group "+marker);
    check(14+16+4+5===39,"39 future CPython cases statically accounted; not executed here");
    check(!/^    return /m.test(parentFn.run)&&parentFn.run.includes('with (output / "source-report.json").open("xb") as stream:'),"parent run has implicit None and writes full finally report");
    const dispatch=currentFn.execute_original_parent_source;
    check(dispatch.includes('historical_raw = bind(C["immediate_parent_checker"])')&&dispatch.includes('reporting_raw = bind(REPORTING_PARENT_CHECKER)')&&dispatch.includes('original = source_module(REPORTING_PARENT_CHECKER,'),"new parent is explicitly selected after whole historical/new verification");
    check(dispatch.includes("original.run(directory)")&&dispatch.includes('path = directory / "source-report.json"'),"actual parent return is not mistaken for complete saved report");
    check(dispatch.indexOf("restored == reporting_raw")<dispatch.indexOf("original.run(directory)")&&dispatch.indexOf("original.validate_contract(parent)")<dispatch.indexOf("original.run(directory)"),"whole inverse and original contract precede parent execution");
    check(currentFn.validate_two_layer_source_report.includes('type(current["imports"]) is int')&&currentFn.validate_two_layer_source_report.includes('current["imports"] == sum(row["imports"] for row in current["complete_unit_metrics"])'),"both new report counters require exact integer full64 totals");
    check(currentFn.validate_two_layer_source_report.includes('REPORTING_PARENT_PROOF["executed_checker"] == REPORTING_PARENT_CHECKER'),"executed parent provenance separately bound");
    const fixture=J("fixture"), metricRows=[
      {name:"current3963",value:fixture.current,old:fixture.current.counts.imports,total:5639},
      {name:"parent3960",value:fixture.parent,old:fixture.parent.imports,total:5629}];
    for(const layer of metricRows)check(layer.value.complete_unit_metrics.length===64&&layer.value.complete_unit_metrics.reduce((n,r)=>n+r.imports,0)===layer.total&&Array.isArray(layer.old),layer.name+" complete received metric sum vs original bad array");
    check(fixture.old_actual_reports_unchanged&&fixture.actual_activation_failed&&!fixture.actual_native,"original actual failed reports remain failed");
    check(raw.reports.includes('"ALL64_REPORTED_CENSUS_ASSOCIATIONS"')&&raw.parent_reports.includes('"ALL64_REPORTED_CENSUS_ASSOCIATIONS"')&&!R.rows.some(r=>[input.sources.reports.path,input.sources.parent_reports.path,input.sources.old_checker.path,input.sources.old_parent.path].includes(r.path)),"both original readers and old checker paths untouched");
    const sets=J("sets"),oldSets=J("old_sets"), roleNames=["current_source_report","unchanged_parent3960_source_report","consumer_source_report","complete_checkout_closure"];
    for(const [i,name]of roleNames.entries()){
      const x=sets[name], names=x.files.map(p=>p.path);
      check(x.count===[248,164,18,281][i]&&x.files.length===x.count&&new Set(names).size===names.length&&same([...names].sort(),names)&&x.bytes===x.files.reduce((n,p)=>n+p.bytes,0),"whole unique exact input set "+name);
      if(i<3)check(x.files.every(p=>sets.complete_checkout_closure.files.some(q=>q.path===p.path&&same(id(q),id(p)))),"checkout includes entire "+name);
    }
    check(sets.unchanged_parent3960_source_report.files.every(p=>sets.current_source_report.files.some(q=>q.path===p.path&&same(id(q),id(p)))),"complete executed parent subset current");
    check(sets.current_source_report.files.some(p=>p.path===input.sources.old_parent.path&&same(id(p),id(input.sources.old_parent)))&&sets.current_source_report.files.some(p=>p.path===input.sources.new_parent.path&&same(id(p),id(input.sources.new_parent))),"current binds both historical and executed parent source");
    check(!sets.unchanged_parent3960_source_report.files.some(p=>p.path===input.sources.old_parent.path)&&sets.unchanged_parent3960_source_report.files.some(p=>p.path===input.sources.new_parent.path),"parent self input explicitly new");
    const N=J("native"),oldN=J("old_native"),copyN=JSON.parse(raw.native);copyN.source_checker=oldN.source_checker;
    check(same(copyN,oldN)&&same(id(N.source_checker),id(input.sources.new_checker)),"whole native contract only corrected source checker");
    const P=J("public"),oldP=J("old_public"),A=J("activation"),oldA=J("old_activation"),S=J("spec"),oldS=J("old_spec"),pending=J("pending"), oldPending=J("old_pending");
    check(same(P.populations,oldP.populations)&&same(P.actual_gate,oldP.actual_gate)&&same(P.typed_policy,oldP.typed_policy)&&same(P.immutable_bounds,oldP.immutable_bounds),"135/270 and actual training/Owner/math boundaries unchanged");
    check(same(A.activation_changes,oldA.activation_changes)&&same(A.immutable_limits,oldA.immutable_limits)&&same(A.source_receipt_logical_file_policy,oldA.source_receipt_logical_file_policy),"activation fields and earlier large-report policy retained");
    check(same(A.complete_SOURCE_input_counts,Object.fromEntries(roleNames.map(k=>[k,sets[k].count]))),"strict readers receive exact new counts");
    const preserved8=[];
    for(const k of ["exporter","exporter_controls","receipt_workflow"]){check(same(A.dependencies[k],oldA.dependencies[k]),"original receipt repair preserved "+k);preserved8.push({role:k,pin:A.dependencies[k]});}
    for(const k of ["common.py","reports.py","activate.py","controls.py","workflow.js"]){check(same(A.local_inputs[k],oldA.local_inputs[k]),"original activation repair preserved "+k);preserved8.push({role:"activation/"+k,pin:A.local_inputs[k]});}
    const oldLiteral="_SPEC = "+JSON.stringify(pair(input.sources.old_spec)),newLiteral="_SPEC = "+JSON.stringify(pair(input.sources.spec));
    check(raw.old_runtime.split(oldLiteral).length===2&&raw.old_runtime.replace(oldLiteral,newLiteral)===raw.runtime,"entire Runtime differs only one exact _SPEC declaration");
    check(same(pending.spec,pair(input.sources.spec))&&pending.activation===null&&pending.native===null&&oldPending.activation===null&&oldPending.native===null,"pending remains uninstalled and disabled with new spec");
    check(same(S.native_contract_template.identity,pair(input.sources.native))&&same(id(S.complete_lowlevel_interface),id(input.sources.public_interface)),"spec binds exact native template and interface");
    check(same(id(P.installed_package["heptatorch/profiles/training-source-spec.json"]),id(input.sources.spec))&&same(id(P.runtime_source),id(input.sources.runtime)),"public installation hashes are actual spec and Runtime afterimages");
    const li=J("ledger_index");let ledgerRaw="",offset=0;
    for(const [i,p]of li.parts.entries()){
      const body=raw["ledger_part_"+i];
      check(p.ordinal===i&&p.offset===offset&&p.bytes<=600000&&same(id(U.identity(body)),id(p)),"complete contiguous ledger part "+i);
      ledgerRaw+=body;offset+=p.bytes;
    }
    check(same(id(U.identity(ledgerRaw)),id(li.whole)),"whole bounded ledger reconstruction without logical GET");
    const ledger=JSON.parse(ledgerRaw),currentRows=ledger.rows.filter(r=>r.path===P.runtime_source.path&&r.current);
    check(currentRows.length===1&&currentRows[0].before.complete_utf8===raw.old_runtime&&currentRows[0].after.complete_utf8===raw.runtime,"one ledger identity successor binds complete Runtime before/after");
    const historical=ledger.rows.find(r=>r.label==="current3960 Runtime to current3963 cumsum Runtime");
    check(historical.after.complete_utf8===raw.old_runtime&&!historical.current,"original functional Runtime retained as immutable historical row");
    const newRows=ledger.rows.filter(r=>r.label.startsWith("complete imports-report identity successor "));
    check(newRows.length===6,"only six public identity successors appended");
    for(const row of newRows){check(same(id(U.identity(row.before.complete_utf8)),id(row.before))&&same(id(U.identity(row.after.complete_utf8)),id(row.after)),"whole ledger identities "+row.path);apply(row.before.complete_utf8,row.after.complete_utf8,row.complete_edits,"public "+row.path);}
    const start=raw.public_checker.indexOf("        identity_rows="),end=raw.public_checker.indexOf("\n        cumsum_controls_pin=",start);
    const beforeAssert='        C.need(package("tensors.py").decode("utf-8")==current_runtime["after"]["complete_utf8"],\n            "complete current installed Runtime equals whole checked afterimage")';
    check(start>=0&&end>start&&raw.old_public_checker.split(beforeAssert).length===2&&raw.old_public_checker.replace(beforeAssert,raw.public_checker.slice(start,end))===raw.public_checker,"whole public checker changes only strict identity successor block");
    for(const x of ['fixed_before==current_runtime["after"]["complete_utf8"]','fixed_before.replace(spec_nodes[0][1],spec_nodes[1][1],1)==fixed_after','methods(fixed_before)==methods(fixed_after)==current_after','package("tensors.py").decode("utf-8")==fixed_after'])check(raw.public_checker.includes(x),"exact installed identity predicate "+x);
    let wf=raw.old_workflow;
    for(const [a,b]of [["old_native","native"],["old_public","public"],["old_activation","activation"],["old_image_binding","image_binding"]]){check(wf.includes(input.sources[a].sha256),"old workflow bound "+a);wf=wf.split(input.sources[a].sha256).join(input.sources[b].sha256);}
    const anchor="          python3.12 -I -S -B tests/public_tensor_training_f64_cumsum_main3908_v1/check_source.py \\\n";
    const regression="          printf '%s  %s\\n' '"+input.sources.controls.sha256+"' '"+input.control_path+"' | sha256sum -c -\n"+"          python3.12 -I -S -B "+input.control_path+"\n";
    check(wf.split(anchor).length===2,"single actual public SOURCE command");
    wf=wf.replace(anchor,regression+anchor);
    const pathAnchor="      - tests/public_tensor_training_f64_cumsum_main3908_v1/**\n";
    wf=wf.replace(pathAnchor,pathAnchor+"      - tests/main3908_unified_cumsum_source_report_v1/**\n");
    check(wf===raw.workflow,"whole workflow only four pins, controls command and trigger; all shell/env/cwd/jobs preserved");
    check(raw.workflow.includes("            /tests/\n")&&raw.workflow.includes("            /tools/\n"),"new control and exact source dependencies in complete checkout");
    const stepKeys=v=>v.split("\n").filter(l=>/^  [A-Za-z_][A-Za-z_0-9]*:$/.test(l)||/^      - name:/.test(l));
    check(same(stepKeys(raw.workflow),stepKeys(raw.old_workflow)),"full job and step names/order unchanged");
    const changed=R.rows.filter(r=>r.before&&!same(id(r.before),id(r.after)));
    const intersections={};
    for(const role of ["current_source_report","unchanged_parent3960_source_report"]){
      intersections[role]=oldSets[role].files.filter(p=>changed.some(r=>r.path===p.path));
      check(intersections[role].length===0,"3991 unchanged parent SOURCE dependency intersection "+role);
    }
    const lf=functions(raw.lineage3991);
    check(lf.execute_parent.includes("original.run(directory)")&&lf.execute_parent.includes("returned is None")&&!lf.execute_parent.includes("copytree"),"3991 executes real-root historical parent and does not reconstruct a filesystem");
    for(const role of ["source3991","checker3991","lineage3991","prepare3991","consumer3991"]){
      for(const name of ["complete-inputs.json","consumer-interface.json","145ecff1629a1b980f7456655e9a4b993f85fe9a"])check(!raw[role].includes(name),"no old consumer metadata source dependency "+role+"/"+name);
    }
    const n3991=J("native3991");
    check(n3991.complete_parent_native_lineage.blob_sha===input.sources.old_native.blob_sha&&!n3991.complete_parent_native_lineage.actual_native_qualification_inherited,"3991 native preserves original historical contract record without native inheritance");
    for(const role of ["prepare3991","consumer3991","common3991","build3991"])check(!raw[role].includes('["complete_parent_native_lineage"]'),"inspected actual entry does not bind historical native metadata "+role);
    check(raw.workflow3991.includes("main3908_unified_f64_mse_mean_v1/check_source.py")&&raw.workflow3991.includes("main3908_unified_f64_mse_mean_native_v1/check_consumers.py"),"actual existing3991 SOURCE workflow selects its independent consumer and lineage");
    return {schema:"heptatorch.imports-report.finite-independent-peer.v1",status:"PASS_FINITE_SOURCE_AFTER_EXPLICIT_SELECTOR_FIX",scope:"SOURCE_TEXT_AND_IDENTITY_ONLY",checks,check_count:checks.length,complete_inputs:reads,whole_reader_callbacks:blobs.size,complete_reader_bytes:[...blobs.values()].reduce((n,t)=>n+U.identity(t).bytes,0),final_production_roster:input.sources.final_roster,full24_production_bindings:R.rows.map(r=>({path:r.path,before:r.before,after:r.after})),historical_blocker:input.historical_blocker,selector_model:{classification:"NON_NATIVE_SOURCE_NAME_FILTER_MODEL_NOT_PYTHON_AST_EXECUTION",cases:selectorModel},counter_facts:metricRows.map(x=>({layer:x.name,whole_metrics:64,expected_total:x.total,old_report_field_type:"list",original_failure_unchanged:true})),new_input_counts:Object.fromEntries(roleNames.map(k=>[k,sets[k].count])),exact_eight_previous_receipt_bindings:preserved8,existing3991:{filesystem_overlay:false,parent_current247_changed_intersection:intersections.current_source_report,parent_parent164_changed_intersection:intersections.unchanged_parent3960_source_report,old_native_contract_record_only:n3991.complete_parent_native_lineage,reviewed_scope:"existing SOURCE checker/lineage/native preparation and consumer entries; not pending public3991 installation"},complete_direct_evidence:{corrected_parent_execution:dispatch,current_report_validator:currentFn.validate_two_layer_source_report,actual_controls:cf.installed_spec_controls,actual_public_identity_block:raw.public_checker.slice(start,end),existing3991_parent_execution:lf.execute_parent},future_AST_controls:{declared:39,groups:{counter:14,activation:16,parent_dispatch:4,installed_identity:5},executed_here:false},actual_CPython:false,actual_full_SOURCE_checker:false,actual_HIA_parser:false,actual_native:false,actual_Torch:false,qualification_granted:false,refs_written:0};
  }
  return {run};
}
