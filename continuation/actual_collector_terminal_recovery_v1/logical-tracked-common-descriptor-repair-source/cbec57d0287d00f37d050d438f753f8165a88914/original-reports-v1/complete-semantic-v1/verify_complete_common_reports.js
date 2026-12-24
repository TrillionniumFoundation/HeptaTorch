"use strict";
function createCommon131SemanticVerifier(H, dependencies) {
  const DEPENDENCIES = {"strict_decoder":{"path":"continuation/actual_collector_terminal_recovery_v1/f64-stopped-diagnostic-source/1b833ca44972b7a15fa8f3d9bb4600132400c57a/independent-readback-v1/decode_complete_source.js","blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"},"logical_verifier":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked-common-descriptor-repair-source/cbec57d0287d00f37d050d438f753f8165a88914/original-reports-v1/complete-semantic-v1/verify_logical_tracked_reports.js","blob_sha":"a28ee5ec9cd0b97c9143393910e8e6c9fea08f0f","bytes":17867,"sha256":"54329a28866abfb5a51c5878373fb9bac1c080bdbd8222c9153b0a8ab2a95f2c"},"visible_checker":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked-common-descriptor-repair-source/cbec57d0287d00f37d050d438f753f8165a88914/independent-visible-peer-v1/review_visible_outputs.js","blob_sha":"3b6f849baeb4702f8f2199a1882f61deffc1e5a5","bytes":18507,"sha256":"7bbfab2573d24e55b3709d5c1fc07e097eb77fabbc08dd51d7403343e0b67ba0"},"descriptor_checker":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked-common-descriptor-repair-source/cbec57d0287d00f37d050d438f753f8165a88914/independent-visible-peer-v1/review_descriptors.js","blob_sha":"7d0a08c06af2cb7775d3361073d3e1bcab99ed78","bytes":8558,"sha256":"3c2756cfbf3d6d3c81ade3f45d94d91dc61d6fba1acd605acd892a51ca198b29"}};
  const TARGETS = [{"role":"common","member":"controls/source-report.json","identity":{"blob_sha":"a8454f3c12510c8a1147b850b9bfe8dc3ec21a02","bytes":1370140,"sha256":"b79835f3a4b1921566e5fcddb563473eb08a382f4eef2ec0e41eb8f5e0e103c4"},"expected_parts":4},{"role":"logical","member":"logical-controls/source-report.json","identity":{"blob_sha":"bfe626a304b47dc459882daad725add35e21ad84","bytes":2600070,"sha256":"c57981ad25fce44aa9238f4895f032d6d7720dff229fa117e6595d3e3610d8be"},"expected_parts":7},{"role":"tracked","member":"logical-controls/tracked-owner-source/source-report.json","identity":{"blob_sha":"93237feb5cfad7a141791f1d652352951242f48b","bytes":1563713,"sha256":"bc4189da253249a79871f3457bb469ed41a0529be823992539b2e5f279acb5f5"},"expected_parts":4},{"role":"readmission","member":"controls/complete-source-readmission.json","identity":{"blob_sha":"e6dfec37baaff8575e9eb91b88f0d861947af0a1","bytes":5540446,"sha256":"35117b363611b5c12bc18d175db762301cff4c5317029a547c327a3755a0e64d"},"expected_parts":14}];
  const SOURCE = {repository:"TrillionniumFoundation/HeptaTorch",commit:"cbec57d0287d00f37d050d438f753f8165a88914",tree:"aba5146e3a9e7abcdc630b1e1c2c8f2331edfadb",run:51461413252,job:159027447312};
  const PIPELINE = {"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/pipeline-source-input.json","blob_sha":"dce61d61d9f08ffe0536d790ff2de664d6666fdc","bytes":250432,"sha256":"88c8d1c98f201d1f81c52265ff2f202840df01a27bdbed1743d7a992dd5b0fa2"};
  const can=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(can).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+can(v[k])).join(",")+"}";
  const same=(a,b)=>can(a)===can(b), id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const isid=(a,b)=>!!a&&!!b&&["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
  const clone=v=>JSON.parse(JSON.stringify(v));
  const fields4=["blob_sha","bytes","path","sha256"], phys5=["st_ctime_ns","st_dev","st_ino","st_mtime_ns","st_size"];
  const physical5=p=>Object.fromEntries(phys5.map(k=>[k,p[k]]));
  const integer=v=>Number.isSafeInteger(v)||(v&&same(Object.keys(v),["__exact_decimal_integer__"])&&/^-?(?:0|[1-9][0-9]*)$/.test(v.__exact_decimal_integer__));
  for(const [role,pin]of Object.entries(DEPENDENCIES)){
    const d=dependencies[role];
    if(!d||!same(d.pin,pin)||!isid(H.identity(d.raw),pin))throw Error("common131 fixed whole dependency "+role);
  }
  const Parse=Function(dependencies.strict_decoder.raw+";return createStoppedDiagnosticSourceDecoder")()(H).parseBody;
  const VerifyLogical=Function(dependencies.logical_verifier.raw+";return verifyCommon131LogicalAndTrackedReports")();
  const ReviewVisible=Function(dependencies.visible_checker.raw+";return reviewVisible")();
  const ReviewDescriptors=Function(dependencies.descriptor_checker.raw+";return reviewDescriptors")();
  function fixed(raw,name="FIXED"){
    const m=raw.match(new RegExp("^"+name+" = json\\.loads\\((.*)\\)$","m"));
    if(!m)throw Error("complete fixed source declaration "+name);
    const v=m[1];return Parse(v.startsWith("r'''")?v.slice(4,-3):JSON.parse(v)).value;
  }
  function embedded(wf){
    const lines=wf.split("\n"),out=[];let active=null;
    for(let i=0;i<lines.length;i++){
      const line=lines[i],m=/^( +)python3\.12 -I -S -B - <<'PY'$/.exec(line);
      if(m&&!active){active={indent:m[1],line:i+1,lines:[]};continue;}
      if(active){if(line===active.indent+"PY"){
        const source=active.lines.map(x=>x.startsWith(active.indent)?x.slice(active.indent.length):x).join("\n")+"\n";
        out.push({delimiter:"PY",line:active.line,source,identity:H.identity(source)});active=null;
      }else active.lines.push(line);}
    }
    if(active||out.length!==3)throw Error("all three complete workflow source heredocs");
    return out;
  }
  function regions(raw){
    const matches=[...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)[(:]/gm)],out={};
    for(let i=0;i<matches.length;i++)out[matches[i][1]]=raw.slice(matches[i].index,i+1<matches.length?matches[i+1].index:raw.length);
    return out;
  }
  function replay(proof,files,need){
    const before=files[proof.before.path],after=files[proof.after.path];
    need("route whole before "+proof.before.path,before&&same(before.pin,proof.before)&&isid(H.identity(before.raw),proof.before));
    need("route whole after "+proof.after.path,after&&same(after.pin,proof.after)&&isid(H.identity(after.raw),proof.after));
    let raw=before.raw;
    function position(text,byteOffset){let at=0;for(const ch of text){if(byteOffset===0)return at;byteOffset-=H.utf8(ch).length;at+=ch.length;if(byteOffset<0)throw Error("route offset inside UTF8 scalar");}if(byteOffset===0)return at;throw Error("route offset beyond complete body");}
    for(const [i,e]of proof.ordered_literal_edits.entries()){
      need("route exact equal byte positions "+i,Number.isSafeInteger(e.offset_in_current_before_bytes)&&e.offset_in_current_before_bytes===e.offset_in_current_after_bytes);
      const at=position(raw,e.offset_in_current_before_bytes);
      need("route complete forward literal "+i,typeof e.before==="string"&&typeof e.after==="string"&&raw.slice(at,at+e.before.length)===e.before);
      raw=raw.slice(0,at)+e.after+raw.slice(at+e.before.length);
    }
    need("route whole forward endpoint "+proof.after.path,raw===after.raw);
    for(let i=proof.ordered_literal_edits.length-1;i>=0;i--){
      const e=proof.ordered_literal_edits[i],at=position(raw,e.offset_in_current_after_bytes);
      need("route complete reverse literal "+i,raw.slice(at,at+e.after.length)===e.after);
      raw=raw.slice(0,at)+e.before+raw.slice(at+e.after.length);
    }
    need("route whole inverse endpoint "+proof.before.path,raw===before.raw);
    return {before:proof.before,after:proof.after,literals:proof.ordered_literal_edits.length,whole_forward:id(proof.after),whole_inverse:id(proof.before)};
  }
  function prepare(A){
    const checks=[],need=(name,ok)=>{if(!ok)throw Error("common131 preparation: "+name);checks.push({name,status:"PASS"});};
    const sources={};
    for(const [role,s]of Object.entries(A.sources)){
      need("complete source bytes "+role,s&&same(Object.keys(s.pin).sort(),fields4)&&isid(H.identity(s.raw),s.pin));
      sources[role]={...s,object:s.pin.path.endsWith(".json")?Parse(s.raw).value:null};
    }
    const I=sources.pipeline_input.object;
    need("fixed actual pipeline input",same(sources.pipeline_input.pin,PIPELINE));
    const registry=new Map(I.files.map(p=>[p.path,p]));
    need("complete closed767 input declaration",I.files.length===767&&registry.size===767&&I.complete_fixed_file_count===767&&I.complete_fixed_Python_file_count===300&&I.files.filter(p=>p.path.endsWith(".py")).length===300);
    for(const p of I.files)need("exact four-field input "+p.path,same(Object.keys(p).sort(),fields4)&&p.path&&!p.path.startsWith("/")&&p.path.split("/").every(x=>x&&x!=="."&&x!==".."));
    const PF=fixed(sources.pipeline_program.raw),AF=fixed(sources.admission_program.raw),TF=fixed(sources.tracked_source_program.raw),LF=fixed(sources.logical_source_program.raw),FF=fixed(sources.f64_parent_program.raw),SF=fixed(sources.scalar_parent_program.raw);
    need("whole pipeline current fixed declaration",same(I.program,sources.pipeline_program.pin)&&same(I.fixed,PF));
    const pair=[["fixture",PF.fixture],["admission_input",sources.fixture.object.union_source_inputs],["admission_program",sources.fixture.object.dependencies.union_source_admission],["logical_input",PF.logical_source_input],["tracked_input",PF.tracked_source_input],["logical_source_program",PF.logical_source_program],["tracked_source_program",AF.owner_program],["f64_parent_program",AF.parent_program],["f64_parent_input",AF.parent_input],["scalar_parent_program",FF.parent_program],["scalar_parent_input",FF.parent_input],["core_program",SF.parent_program],["core_input",SF.parent_input],["construction",AF.construction],["owner_component",AF.owner_component],["units",AF.complete_units],["predecessor_units",AF.predecessor_units],["logical_verifier",AF.logical_verifier],["custody_parent",LF.custody_parent],["scalar_owner_input",SF.owner_input],["scalar_construction",SF.construction],["scalar_units",SF.complete_units],["f64_owner_input",FF.owner_input],["f64_construction",FF.construction],["f64_units",FF.complete_units]];
    for(const [role,pin]of pair)need("exact current source role "+role,same(sources[role].pin,pin)&&same(registry.get(pin.path),pin));
    need("exact logical fixture path",sources.logical_input.pin.path==="continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/fixture-input.json");
    need("complete admission input fixed declaration",same(sources.admission_input.object.fixed,AF)&&same(sources.admission_input.object.program,sources.admission_program.pin));
    const files=A.source_files;
    for(const [path,f]of Object.entries(files))need("whole selected source file "+path,path===f.pin.path&&isid(H.identity(f.raw),f.pin));
    for(const [role,s]of Object.entries(sources))need("source role whole file record "+role,files[s.pin.path]&&same(files[s.pin.path].pin,s.pin)&&files[s.pin.path].raw===s.raw);
    const E=A.checkout;
    need("exact actual source checkout",E.repository===SOURCE.repository&&E.commit===SOURCE.commit&&E.tree===SOURCE.tree&&E.resolved_commit===SOURCE.commit&&E.resolved_tree===SOURCE.tree);
    need("all original767 tree bindings",E.entries.length===767);
    for(let i=0;i<767;i++){const e=E.entries[i],p=I.files[i];need("actual complete tree path "+p.path,same(e.pin,p)&&e.tree_entry.path===p.path.split("/").pop()&&e.tree_entry.type==="blob"&&e.tree_entry.mode==="100644"&&e.tree_entry.sha===p.blob_sha);}
    const visible={},exact={};
    const entry=Parse(A.visible_entry.raw).value;
    need("visible input same fixed source declaration",same(entry.source_input,PIPELINE));
    need("all26 complete original visible bodies",Object.keys(A.visible).length===26&&entry.complete_raw_outputs.length===26);
    for(const {role,pin}of entry.complete_raw_outputs){
      const v=A.visible[role];need("exact visible body "+role,v&&same(v.pin,pin)&&isid(H.identity(v.raw),pin));
      visible[role]={...v};if(v.raw.trim().startsWith("{")||v.raw.trim().startsWith("[")){const d=Parse(v.raw);visible[role].object=d.value;exact[role]=d;}
    }
    need("all18 complete visible JSON bodies",Object.keys(exact).length===18);
    for(const role of ["visible_entry","capture","original_index_packets","descriptor_census","root_visible_gate"])
      need("whole retained evidence "+role,isid(H.identity(A[role].raw),A[role].pin));
    need("whole original entry evidence links",same(entry.capture,A.capture.pin)&&same(entry.original_INDEX_packets,A.original_index_packets.pin)&&same(entry.descriptor_census,A.descriptor_census.pin)&&same(entry.workflow,sources.workflow.pin)&&same(entry.gate,A.root_visible_gate.pin));
    const capture=Parse(A.capture.raw).value,indexPacketModel=Parse(A.original_index_packets.raw).value;
    need("one original closed log session",capture.run===SOURCE.run&&capture.job===SOURCE.job&&capture.head===SOURCE.commit&&capture.log_GET_count===1&&capture.original_run_conclusion==="success"&&capture.original_job_conclusion==="success");
    const indices=indexPacketModel.complete_original_INDEX_packets.map(raw=>{
      need("exact original INDEX marker",raw.startsWith("LOGICAL-TRACKED-COMMON-PIPELINE-SOURCE-INDEX_ONLY "));
      return {...Parse(raw.slice(raw.indexOf(" ")+1)),raw};
    });
    need("exact ordered four original INDEX roles",same(indices.map(x=>x.value.role),["common-report","logical-report","tracked-report","complete-source-readmission"]));
    const em=embedded(sources.workflow.raw),third=em[2].source;
    const start=third.lastIndexOf("receipt=emit_complete_or_index(directory,("),end=third.indexOf(")),sys.stdout.buffer)",start);
    need("complete original workflow role list",start>=0&&end>start);
    const roles=[...third.slice(start,end+2).matchAll(/\("([^"]+)","([^"]+)"\)/g)].map(m=>({role:m[1],path:m[2]}));
    need("all30 original emitted roles",roles.length===30&&new Set(roles.map(x=>x.role)).size===30);
    need("whole original terminal binding",isid(H.identity(A.terminal.raw),capture.terminal.identity)&&isid(A.terminal.identity,capture.terminal.identity));
    const oldMarker="HEPTATORCH-OWNER-STOPPED-DIAGNOSTIC-SOURCE",newMarker="LOGICAL-TRACKED-COMMON-PIPELINE-SOURCE";
    need("one original strict decoder marker",dependencies.strict_decoder.raw.split(oldMarker).length===2);
    const terminalDecoder=Function(dependencies.strict_decoder.raw.replace(oldMarker,newMarker)+";return createStoppedDiagnosticSourceDecoder")()(H);
    const decoded=terminalDecoder.decode(A.terminal.raw,A.terminal.identity,roles.map(r=>r.role));
    need("whole original terminal26 complete4 INDEX0missing",decoded.complete_count===26&&decoded.index_only_count===4&&decoded.missing_count===0&&decoded.frame_count===85&&decoded.part_count===55);
    for(const row of decoded.rows){
      if(row.mode==="complete")need("whole original terminal body "+row.role,row.raw===visible[row.role].raw&&isid(row.identity,visible[row.role].pin));
      else need("complete unchanged original INDEX "+row.role,row.mode==="index-only"&&same(row.frame_metadata,indices.find(x=>x.value.role===row.role)?.value));
    }
    const originalPackets=A.terminal.raw.split("\n").filter(l=>l.includes(newMarker+"-INDEX_ONLY ")).map(l=>l.slice(l.indexOf(newMarker+"-INDEX_ONLY ")));
    need("all four original INDEX packet strings exact",same(originalPackets,indexPacketModel.complete_original_INDEX_packets));
    const proofs={};
    for(const role of ["prepare_proof","build_proof","gate_proof","fixture_proof","portable_proof","probe_composer_proof","source_admission_proof","construction_proof","source_admission_input_proof"]){
      need("fixed complete proof role "+role,same(sources[role].pin,PF[role]));
      proofs[role]=sources[role];
    }
    const visibleReview=ReviewVisible(H,entry,I,PIPELINE,capture,sources.workflow.pin,em,visible,exact,indices,roles,proofs,Parse(A.root_visible_gate.raw).value);
    const descriptors={};for(const [role,s]of Object.entries(sources))if(role.startsWith("descriptor_"))descriptors[s.pin.blob_sha]={raw:s.raw};
    const descriptorReview=ReviewDescriptors(H,sources.admission_program.raw,descriptors,Parse(A.descriptor_census.raw).value,exact["complete-ancestor-descriptor-controls"].value);
    const literalRoutes=[];for(const [role,p]of Object.entries(proofs))literalRoutes.push({role,...replay(p.object,files,need)});
    const own=Parse(files[I.program_derivation.path].raw).value;
    need("own complete coordinator route bindings",same(own.before,PF.parent_pipeline_program)&&same(own.after,I.program));
    const coordinatorRoute=replay(own,files,need);
    need("nine full routes and all63 complete literals",literalRoutes.length===9&&same(literalRoutes.map(r=>r.literals),[5,10,8,20,1,1,9,6,3]));
    return {A,sources,I,PF,AF,TF,LF,FF,SF,registry,files,visible,exact,indices,roles,proofs,descriptorReview,visibleReview,literalRoutes,coordinatorRoute,preparation_checks:checks};
  }
  function modelChecks(P,models){
    const sections={common:[],readmission:[],relations:[]},all=(section,name,ok)=>{if(!ok)throw Error("common131 "+section+": "+name);sections[section].push({name,status:"PASS"});};
    const ck=(name,ok)=>all("common",name,ok),rk=(name,ok)=>all("readmission",name,ok),qk=(name,ok)=>all("relations",name,ok);
    const {sources,I,PF,AF,TF,FF,SF,registry,visible,indices}=P,O=r=>visible[r].object;
    const C=models.common,M=models.logical,T=models.tracked,R=models.readmission;
    const F=sources.fixture.object,K=sources.construction.object;
    ck("exact complete common report field population",same(Object.keys(C).sort(),["C11_execution_bridge_changed","HIA_support_unit_changed","actual_CPython","actual_HIA_compiler","actual_Torch","actual_gate_prefix","actual_imported_helper_count","actual_native","all_descriptor_boundary_controls_passed","all_fifteen_boundary_refusals_passed","arithmetic_4019_core_aggregate_changed","changed_owner_parent_routes","compiled_python_count","complete_ancestor_descriptor_controls","complete_ancestor_descriptor_readback","complete_baseline_SOURCE_admission_code_preserved","complete_compiled_python","complete_current_owner_routes","complete_family_binding_rejections","complete_fresh_logical_final_gate","complete_fresh_logical_final_gate_value","complete_fresh_logical_source_report","complete_fresh_owner_source_report","complete_fresh_owner_source_summary","complete_gate_fixed_fixture","complete_imported_helpers","complete_input_count","complete_input_rejection_controls","complete_inputs","complete_literal_routes","complete_native_entry_guard_controls","complete_original_logical_binding_rejections","complete_original_logical_finite_binding","complete_parent_routes","complete_physical_readbacks","complete_predecessor_seven_family_source_binding","complete_retention_errors","complete_source_coordinator_derivation","complete_source_readmission_outputs","current_Runtime_constructor_and_qualifier_remain_HELD","descriptor_allowlist_occurrences","descriptor_control_count","descriptor_distinct_physical_paths","descriptor_positive_cases","descriptor_refusal_cases","exact_F64_to_tracked_routes","exact_c7_to_F64_Owner_routes","exact_versioned_Owner_and_probe_support_guards","family_binding_rejection_count","fixture","fresh_same_job_full_report_consumer_required","full_PyTorch_qualification","input_rejection_control_count","logical_binding_rejection_count","main","native_entry_guard_control_count","native_entrypoints_remain_HELD","numerical_qualification_transferred","original_compiler_linker_ELF_stack_limits_preserved","pipeline_input","primary_present","prior_gate_root_whole_report_scope","prior_logical_SOURCE_gate","probe","same_job_logical_composition_controls","same_job_logical_method_controls","same_job_original_parent_classifier_controls","same_job_plan_pin_controls","same_job_portable_rejections","same_job_report_json_boundary_controls","same_job_selector_controls","same_job_tracked_classifier_controls","same_job_tracked_commit_controls","same_job_tracked_preserve_controls","schema","source_method_replies_are_explicit_fixtures","status","unchanged_units"]));
    ck("common exact schema and success",C.schema==="heptatorch.public-logical-reductions.tracked-common.actual-pipeline-source.v1"&&C.status==="PASS_ACTUAL_LOGICAL_TRACKED_COMMON_PIPELINE_SOURCE_ONLY");
    ck("complete pipeline fixture and input order",same(C.pipeline_input,PIPELINE)&&same(C.fixture,PF.fixture)&&same(C.complete_inputs,I.files));
    ck("all767 inputs and300 compilation results",C.complete_input_count===767&&C.complete_physical_readbacks.length===767&&C.compiled_python_count===300&&same(C.complete_compiled_python,I.files.filter(p=>p.path.endsWith(".py"))));
    const phys=new Map(),sorted=[...I.files].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
    const root="/home/runner/work/HeptaTorch/HeptaTorch/",scope="/home/runner/work/_temp/heptatorch-logical-tracked-common-source-51461413252-1/";
    function fact5(name,f,p,path){ck(name,!!f&&same(Object.keys(f).sort(),["identity","path","physical"])&&f.path===path&&isid(f.identity,p)&&same(Object.keys(f.physical).sort(),phys5)&&Object.values(f.physical).every(integer)&&f.physical.st_size===p.bytes);}
    for(let i=0;i<sorted.length;i++){const p=sorted[i],f=C.complete_physical_readbacks[i];fact5("whole current physical source "+p.path,f,p,root+p.path);phys.set(p.path,f);}
    const expectedImports=[F.programs.prepare,F.programs.build,F.programs.gate,F.dependencies.union_source_admission,F.dependencies.portable,F.dependencies.candidate_probe_composer,F.dependencies.owner_source_controls,PF.logical_source_program,PF.logical_finite_binding];
    ck("all nine exact complete imported helpers",C.actual_imported_helper_count===9&&same(C.complete_imported_helpers,expectedImports));
    ck("all nine actual complete code-fixture routes",same(C.complete_literal_routes,O("complete-code-fixture-routes")));
    ck("all original closed native fixture fields",F.status==="HELD_SOURCE_ONLY_NO_REVIEWED_CURRENT_BUILD_ACTIVATION"&&F.source_only===true&&F.native_execution_enabled===false&&F.held_entry_contract.reason===PF.held_reason);
    for(const k of ["actual_logical_composition_SOURCE_gate","actual_tracked_common_SOURCE_gate","actual_tracked_common_build","actual_native_admission","actual_current_native_suite_binding","numerical_bundle"])ck("fixture remains unadmitted "+k,F[k]===null);
    ck("all fixture761 inputs retained",F.files.length===761&&F.files.every(p=>same(registry.get(p.path),p)));
    ck("unchanged prior SOURCE gate historical scope",same(C.prior_logical_SOURCE_gate,PF.prior_logical_SOURCE_gate)&&C.prior_gate_root_whole_report_scope===false&&C.fresh_same_job_full_report_consumer_required===true);
    const gateStat={device:"st_dev",inode:"st_ino",mode:"st_mode",links:"st_nlink",size:"st_size",mtime_ns:"st_mtime_ns",ctime_ns:"st_ctime_ns"},gf=C.complete_gate_fixed_fixture,fp=phys.get(PF.fixture.path);
    ck("actual original fixed gate path and whole identity",gf.path===fp.path&&same(gf.identity,fp.identity)&&same(Object.keys(gf).sort(),["identity","path","stat"])&&same(Object.keys(gf.stat).sort(),Object.keys(gateStat).sort()));
    for(const [key,target]of Object.entries(gateStat))ck("original gate stat field "+key,integer(gf.stat[key])&&(target==="st_mode"?gf.stat[key]===33188:target==="st_nlink"?gf.stat[key]===1:same(gf.stat[key],fp.physical[target])));
    ck("exact current gate prefix",C.actual_gate_prefix==="continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/");
    const idx=new Map(indices.map(x=>[x.value.role,x.value.fact]));
    for(const [key,role]of [["complete_fresh_logical_source_report","logical-report"],["complete_fresh_owner_source_report","tracked-report"]]){
      const f=C[key],original=idx.get(role);fact5("fresh complete report "+role,f,original.identity,original.path);ck("fresh same physical INDEX "+role,same(f.physical,physical5(original.physical)));
    }
    ck("exact common gate original common physical fact",same(physical5(idx.get("common-report").physical),O("common-gate").complete_report.physical)&&isid(O("common-gate").complete_report.identity,TARGETS[0].identity));
    ck("complete fresh logical gate value",same(C.complete_fresh_logical_final_gate_value,O("logical-gate")));
    ck("whole fresh logical gate receipt",same(C.complete_fresh_logical_final_gate,O("common-gate").complete_fresh_logical_final_gate)&&isid(C.complete_fresh_logical_final_gate.identity,visible["logical-gate"].pin)&&C.complete_fresh_logical_final_gate.path===scope+"logical-controls/gate-summary.json");
    ck("complete recomputed tracked summary link",same(C.complete_fresh_owner_source_summary,O("tracked-gate"))&&same(C.complete_fresh_owner_source_summary,M.fresh_tracked_owner_source.complete_summary));
    const supplemental=[["complete-ancestor-descriptor-controls.json","complete-ancestor-descriptor-controls"],["complete-source-readmission.json","readmission"],["complete-code-fixture-routes.json","complete-code-fixture-routes"],["complete-seven-family-ancestry.json","complete-seven-family-ancestry"],["complete-original-logical-finite-binding.json","complete-original-logical-finite-binding"],["complete-native-entry-guards.json","complete-native-entry-guards"],["complete-common-source-refusals.json","complete-common-source-refusals"]];
    ck("all seven complete supplemental outputs",same(Object.keys(C.complete_source_readmission_outputs).sort(),supplemental.map(x=>x[0]).sort()));
    for(const [name,role]of supplemental){const expected=role==="readmission"?TARGETS[3].identity:visible[role].pin,f=C.complete_source_readmission_outputs[name];fact5("complete supplemental "+name,f,expected,scope+"controls/"+name);if(role==="readmission")ck("readmission exact original physical INDEX",same(f.physical,physical5(idx.get("complete-source-readmission").physical)));}
    const D=O("complete-ancestor-descriptor-controls"),RF=O("complete-common-source-refusals"),NG=O("complete-native-entry-guards");
    ck("entire descriptor output embedded without change",same(C.complete_ancestor_descriptor_controls,D));
    ck("entire descriptor readback and separate readmission",same(C.complete_ancestor_descriptor_readback,R.exact_ancestor_descriptor_readback));
    for(const key of Object.keys(P.descriptorReview.inventory))ck("original readmission inventory "+key,same(R.exact_ancestor_descriptor_readback[key],P.descriptorReview.inventory[key]));
    const dr=R.exact_ancestor_descriptor_readback;
    ck("actual whole original callback descriptors traversed",dr.all_fixed_decorated_paths_read===true&&dr.actual_distinct_decorated_paths===73&&Number.isInteger(dr.actual_decorated_request_count)&&dr.actual_decorated_request_count>=73&&dr.actual_decorated_requests.length===73);
    for(let i=0;i<73;i++){const b=P.descriptorReview.bindings[i],d=dr.actual_decorated_requests[i];ck("original full descriptor path callback "+i,same(registry.get(b.canonical_pin.path),b.canonical_pin)&&d.path===b.canonical_pin.path&&Number.isInteger(d.requests)&&d.requests>0);}
    ck("callback complete request total",dr.actual_decorated_requests.reduce((s,x)=>s+x.requests,0)===dr.actual_decorated_request_count);
    ck("entire native entry guards embedded",same(C.complete_native_entry_guard_controls,NG.controls));
    ck("entire seven family SOURCE ancestry embedded",same(C.complete_predecessor_seven_family_source_binding,O("complete-seven-family-ancestry")));
    ck("entire original logical finite binding embedded",same(C.complete_original_logical_finite_binding,O("complete-original-logical-finite-binding")));
    ck("all seven original refusal details embedded",same(C.complete_input_rejection_controls,RF.input_controls)&&same(C.complete_family_binding_rejections,RF.original_family_controls)&&same(C.complete_original_logical_binding_rejections,RF.original_logical_binding_controls));
    const numbers={descriptor_control_count:12,descriptor_positive_cases:73,descriptor_refusal_cases:646,descriptor_allowlist_occurrences:358,descriptor_distinct_physical_paths:73,complete_parent_routes:256,changed_owner_parent_routes:4,complete_current_owner_routes:64,exact_F64_to_tracked_routes:64,unchanged_units:63,same_job_tracked_classifier_controls:277,same_job_tracked_preserve_controls:97,same_job_tracked_commit_controls:180,same_job_portable_rejections:14,same_job_plan_pin_controls:10,same_job_selector_controls:3,same_job_logical_method_controls:322,same_job_logical_composition_controls:18,same_job_report_json_boundary_controls:7,input_rejection_control_count:2,family_binding_rejection_count:3,logical_binding_rejection_count:2,native_entry_guard_control_count:8,exact_c7_to_F64_Owner_routes:64};
    for(const [k,v]of Object.entries(numbers))ck("complete common reported count "+k,C[k]===v);
    ck("all original parent classifier populations",same(C.same_job_original_parent_classifier_controls,[76,106,193]));
    ck("complete HIA main and probe source counts",same(C.main,{all_calls:45478,external_calls:31889,definitions:4047,exports:4030})&&same(C.probe,{all_calls:45486,external_calls:31896,definitions:4048}));
    ck("whole original coordinator derivation",same(C.complete_source_coordinator_derivation,I.program_derivation));
    for(const key of ["all_descriptor_boundary_controls_passed","all_fifteen_boundary_refusals_passed","native_entrypoints_remain_HELD","HIA_support_unit_changed","complete_baseline_SOURCE_admission_code_preserved","exact_versioned_Owner_and_probe_support_guards","original_compiler_linker_ELF_stack_limits_preserved","source_method_replies_are_explicit_fixtures","current_Runtime_constructor_and_qualifier_remain_HELD","actual_CPython"])ck("common exact true "+key,C[key]===true);
    for(const key of ["C11_execution_bridge_changed","arithmetic_4019_core_aggregate_changed","actual_HIA_compiler","actual_native","actual_Torch","numerical_qualification_transferred","full_PyTorch_qualification","primary_present"])ck("common exact false "+key,C[key]===false);
    ck("no retention error",same(C.complete_retention_errors,[]));
    for(const [abs,row]of Object.entries(M.complete_fixed_inputs_before))qk("same logical physical checkout "+row.pin.path,abs===root+row.pin.path&&same(row.fact.physical&&physical5(row.fact.physical),phys.get(row.pin.path)?.physical));
    for(const row of T.complete_source_inputs)qk("same standalone tracked physical checkout "+row.pin.path,same(row.pin,registry.get(row.pin.path))&&same(row.physical,phys.get(row.pin.path)?.physical));
    const cr=regions(sources.logical_source_program.raw),pr=regions(sources.custody_parent.raw),names=["need","identity","wanted","decode","encode","physical","whole","write","error_record","Inputs","SourceInterrupted","interrupt"];
    const expectedCustody=names.map(name=>{qk("entire original custody region "+name,typeof cr[name]==="string"&&cr[name]===pr[name]);return{name,...H.identity(cr[name])};});
    qk("all twelve original complete custody identities",same(M.complete_retained_custody.complete_preserved_regions,expectedCustody)&&same(M.complete_retained_custody.parent,sources.custody_parent.pin));
    for(const [role,field]of [["tracked_classifier_cases","complete_classifier_source_controls"],["tracked_scalar_parent_cases","complete_predecessor_classifier_source_controls"],["tracked_f64_parent_cases","complete_f64_predecessor_classifier_source_controls"],["tracked_floating_parent_cases","complete_floating_predecessor_classifier_source_controls"]]){
      const plan=sources[role].object,rows=T[field];qk("complete fixed case plan population "+role,rows.length===plan.cases.length);
      for(let i=0;i<rows.length;i++)qk("original exact case and expected branch "+role+"/"+i,rows[i].name===plan.cases[i].name&&rows[i].selected===plan.cases[i].expected&&rows[i].status==="PASS");
    }
    const owner=R.complete_owner_source_admission;
    const controlArrays=["complete_portable_rejections","complete_original_plan_pin_boundary_controls","complete_classifier_source_controls","complete_predecessor_classifier_source_controls","complete_f64_predecessor_classifier_source_controls","complete_floating_predecessor_classifier_source_controls","complete_floating_parent_domain_migrations","complete_explicit_domain_migrations"];
    const controlCounts=["portable_rejection_control_count","original_plan_pin_boundary_control_count","source_classifier_control_count","source_classifier_positive_count","source_classifier_fallback_count","predecessor_source_classifier_control_count","f64_predecessor_source_classifier_control_count","floating_predecessor_source_classifier_control_count","floating_parent_domain_migration_count","explicit_domain_migration_count"];
    const expectedOwner=clone(T);for(const key of controlArrays)expectedOwner[key]=[];for(const key of controlCounts)expectedOwner[key]=0;
    expectedOwner.actual_parent_all375_control_rows_replayed=false;expectedOwner.actual_HIA_source_control_flow_interpreted=false;delete expectedOwner.complete_saved_outputs;
    rk("exact controls=False owner report field population",same(Object.keys(owner).sort(),Object.keys(expectedOwner).sort()));
    for(const key of Object.keys(expectedOwner))rk("entire owner controls=False branch field "+key,same(owner[key],expectedOwner[key]));
    rk("entire logical verifier object matches same-job logical report",same(R.complete_logical_SOURCE_composition,M.complete_current_source_relations));
    const parent=R.complete_F64_predecessor_source_admission,c7=parent.complete_c7_predecessor_source_admission,core=c7.complete_original_four_parent_source_admission;
    function sourceRows(label,rows,expectedPins){
      rk(label+" complete ordered input list",Array.isArray(rows)&&same(rows.map(r=>r.pin.path),rows.map(r=>r.pin.path).slice().sort())&&new Set(rows.map(r=>r.pin.path)).size===rows.length);
      if(expectedPins)rk(label+" exact full input population",same(rows.map(r=>r.pin),expectedPins.slice().sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0)));
      for(const row of rows)rk(label+" physical "+row.pin.path,same(Object.keys(row).sort(),["physical","pin"])&&same(row.pin,registry.get(row.pin.path))&&same(row.physical,phys.get(row.pin.path)?.physical));
    }
    function inventory(label,report,previous,originalPinList){
      sourceRows(label+" successor",report.complete_successor_input_readbacks);
      sourceRows(label+" owner",report.complete_owner_source_admission.complete_source_inputs);
      rk(label+" immutable original core pins",same(report.complete_original_core_input_pins,originalPinList));
      const expected=new Map(previous.complete_input_pins.map(p=>[p.path,clone(p)]));
      for(const row of [...report.complete_owner_source_admission.complete_source_inputs,...report.complete_successor_input_readbacks]){
        const before=expected.get(row.pin.path);rk(label+" exact union identity "+row.pin.path,!before||isid(before,row.pin));if(!before)expected.set(row.pin.path,row.pin);
      }
      rk(label+" complete source input union",same(report.complete_input_pins,[...expected.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0)));
      for(const pin of report.complete_input_pins)rk(label+" union checkout identity "+pin.path,isid(pin,registry.get(pin.path))&&pin.path===registry.get(pin.path)?.path);
    }
    function routeShape(label,rows,names,ownerChanged){
      rk(label+" all four ordered64 parent routes",rows.length===256&&new Set(rows.map(r=>r.parent+"/"+r.name)).size===256&&same([...new Set(rows.map(r=>r.parent))],["base","typed_parent","mean_parent","parent_union"]));
      for(const parent of ["base","typed_parent","mean_parent","parent_union"])rk(label+" complete parent unit order "+parent,same(rows.filter(r=>r.parent===parent).map(r=>r.name),names));
      if(ownerChanged)rk(label+" exact four Owner patches",rows.filter(r=>r.exact_owner_patch_applied===true).length===4);
    }
    const U=sources.descriptor_export_units.object.complete_units,coreNames=U.map(r=>r.name);
    rk("core original source status and scope",core.schema==="heptatorch.f64-mean-avx2-order-union.export-closure-actual-parent-source-admission.v1"&&core.status==="PASS_ACTUAL_CPYTHON_SOURCE_ONLY"&&core.actual_CPython===true&&core.actual_compiler===false&&core.actual_native===false&&core.actual_Torch===false&&core.original_Owner_unchanged===true&&core.full_PyTorch_qualification===false&&core.native_qualification_transferred===false);
    routeShape("original core",core.whole_parent_routes,coreNames,false);
    const expectedCore=[];for(const kind of ["base","typed_parent","mean_parent","parent_union"])for(const unit of U)expectedCore.push({parent:kind,name:unit.name,before:id(unit[kind]),after:id(unit.candidate)});
    for(let i=0;i<256;i++)rk("whole original core route "+i,same(core.whole_parent_routes[i],expectedCore[i]));
    rk("core fixed admission identity fields",same(core.candidate_component,sources.core_input.object.component)&&same(core.complete_function_delta,sources.core_input.object.function_delta)&&same(core.numerical_bundle,sources.core_input.object.numerical_bundle)&&same(core.export_closure_parent_source_input,sources.core_input.object.export_closure_parent_source_input)&&isid(core.candidate_source,K.candidate_source));
    rk("core input registry unique",new Set(core.complete_input_pins.map(p=>p.path)).size===core.complete_input_pins.length);
    for(const pin of core.complete_input_pins)rk("whole original core input "+pin.path,isid(pin,registry.get(pin.path))&&pin.path===registry.get(pin.path)?.path&&(same(pin,registry.get(pin.path))||P.descriptorReview.bindings.some(b=>same(b.descriptor,pin))));
    const layerConfigs=[
      {label:"c7",report:c7,previous:core,fixed:SF,input:sources.scalar_parent_input.pin,ownerInput:sources.scalar_owner_input.object,units:sources.scalar_units.object,construction:sources.scalar_construction.object,schema:"heptatorch.scalar-index-owner-repair.actual-parent-source-admission.v1",ownerStatus:"PASS_ACTUAL_SCALAR_INDEX_OWNER_CPYTHON_SOURCE_ONLY"},
      {label:"F64",report:parent,previous:c7,fixed:FF,input:sources.f64_parent_input.pin,ownerInput:sources.f64_owner_input.object,units:sources.f64_units.object,construction:sources.f64_construction.object,schema:"heptatorch.f64-metadata-owner-preservation.actual-parent-source-admission.v1",ownerStatus:"PASS_ACTUAL_F64_METADATA_OWNER_CPYTHON_SOURCE_ONLY"},
      {label:"tracked",report:R,previous:parent,fixed:AF,input:sources.admission_input.pin,ownerInput:sources.tracked_input.object,units:sources.units.object,construction:K,schema:"heptatorch.public-logical-reductions.tracked-common-parent-source-admission.v1",ownerStatus:"PASS_ACTUAL_TRACKED_METADATA_OWNER_CPYTHON_SOURCE_ONLY"}
    ];
    for(const L of layerConfigs){
      const {label,report,previous,fixed,ownerInput,units,construction}=L,o=report.complete_owner_source_admission,by=new Map(o.complete_unit_routes.map(r=>[r.name,r]));
      rk(label+" complete report schema status",report.schema===L.schema&&report.status==="PASS_ACTUAL_CPYTHON_SOURCE_ONLY");
      rk(label+" independently checked whole owner source",o.status===L.ownerStatus&&same(o.source_input,fixed.owner_input)&&same(o.component,fixed.owner_component)&&same(o.candidate_owner,construction.owner_after)&&same(o.parent_owner,construction.owner_before)&&same(o.core_aggregate,core.candidate_source)&&same(o.candidate_owner_probe,construction.probe.owner_probe));
      sourceRows(label+" exact owner source input list",o.complete_source_inputs,ownerInput.files);
      rk(label+" all owner Python inputs",same(o.compiled_python_inputs,ownerInput.files.filter(p=>p.path.endsWith(".py")))&&o.compiled_python_input_count===o.compiled_python_inputs.length&&o.complete_source_input_count===ownerInput.files.length);
      rk(label+" complete64 current owner routes",by.size===64&&same(o.complete_unit_routes.map(r=>r.name),coreNames)&&same(report.complete_current_owner_routes,o.complete_unit_routes)&&o.unchanged_units===63);
      for(let i=0;i<64;i++){const r=o.complete_unit_routes[i],unit=units.complete_units[i];rk(label+" exact whole unit "+i,same(r,{name:unit.name,before:id(U[i].candidate),after:id(unit.candidate),whole_equal:unit.name!=="owners"}));}
      routeShape(label,report.whole_parent_routes,coreNames,true);
      const expectedRoutes=previous.whole_parent_routes.map(r=>({parent:r.parent,name:r.name,before:r.before,after:by.get(r.name).after,core_parent_after:label==="c7"?r.after:r.core_parent_after,...(label==="F64"?{c7_parent_after:r.after}:label==="tracked"?{F64_parent_after:r.after}:{}),exact_owner_patch_applied:r.name==="owners"}));
      for(let i=0;i<256;i++)rk(label+" exact four-parent whole route "+i,same(report.whole_parent_routes[i],expectedRoutes[i]));
      const directKey=label==="F64"?"complete_c7_to_metadata_unit_routes":label==="tracked"?"complete_F64_to_tracked_unit_routes":null;
      let direct=[];
      if(directKey){const prior=new Map(previous.complete_current_owner_routes.map(r=>[r.name,r]));direct=o.complete_unit_routes.map(r=>({name:r.name,before:prior.get(r.name).after,after:r.after,original_before:r.before,whole_equal:r.name!=="owners"}));rk(label+" direct exact64 route population",report[directKey].length===64);for(let i=0;i<64;i++)rk(label+" exact direct whole route "+i,same(report[directKey][i],direct[i]));}
      for(const k of ["actual_CPython","exact_owner_successor_verified","all63_non_owner_units_unchanged","whole_four_parent_inverses_and_owner_inverse_verified","numerical_comparators_and_Owner_predicates_unchanged"])rk(label+" true admission boundary "+k,report[k]===true);
      for(const k of ["actual_compiler","actual_native","actual_Torch","original_Owner_unchanged","full_PyTorch_qualification","native_qualification_transferred"])rk(label+" false admission boundary "+k,report[k]===false);
      for(const k of ["actual_CPython","original_trial_execution_and_complete_byte_equality_unchanged"])if(k in o)rk(label+" owner true "+k,o[k]===true);
      for(const k of ["actual_HIA_compiler","actual_native","actual_Torch","native_qualification_granted","full_PyTorch_qualification"])rk(label+" owner false "+k,o[k]===false);
      rk(label+" source graph remains bounded",o.complete_defined_functions===4047&&o.complete_exported_functions===4030&&o.global_source_counts.strict_limit===32768&&o.global_source_counts.actual_ELF_rows_received===false&&o.probe_source_counts.strict_limit===32768&&o.probe_source_counts.actual_ELF_rows_received===false);
      const mandatory=[L.input,fixed.parent_program,fixed.owner_program,fixed.construction,fixed.owner_component,fixed.complete_units];
      for(const pin of mandatory)rk(label+" direct reader requires "+pin.path,report.complete_successor_input_readbacks.some(r=>same(r.pin,pin)));
      inventory(label,report,previous,core.complete_input_pins);
      const override={schema:L.schema,candidate_component:previous.candidate_component,candidate_owner_component:fixed.owner_component,complete_owner_unit_inputs:fixed.complete_units,complete_owner_source_admission:o,owner_source_input:fixed.owner_input,source_construction:fixed.construction,whole_parent_routes:expectedRoutes,complete_current_owner_routes:o.complete_unit_routes,main:construction.main,probe:o.probe_source_counts,original_Owner_unchanged:false,exact_owner_successor_verified:true,all63_non_owner_units_unchanged:true,whole_four_parent_inverses_and_owner_inverse_verified:true,numerical_comparators_and_Owner_predicates_unchanged:true,complete_successor_input_readbacks:report.complete_successor_input_readbacks,complete_original_core_input_pins:core.complete_input_pins,complete_input_pins:report.complete_input_pins};
      if(label==="c7")Object.assign(override,{core_parent_source_program:fixed.parent_program,core_parent_source_input:fixed.parent_input,complete_original_four_parent_source_admission:previous});
      if(label==="F64")Object.assign(override,{core_parent_source_program:previous.core_parent_source_program,core_parent_source_input:previous.core_parent_source_input,complete_original_four_parent_source_admission:previous.complete_original_four_parent_source_admission,c7_parent_source_program:fixed.parent_program,c7_parent_source_input:fixed.parent_input,complete_c7_predecessor_source_admission:previous,complete_c7_to_metadata_unit_routes:direct,exact_c7_predecessor_verified:true,exact_F64_metadata_domain_successor_verified:true,complete_c7_predecessor_input_pins:previous.complete_input_pins});
      if(label==="tracked")Object.assign(override,{f64_parent_source_program:fixed.parent_program,f64_parent_source_input:fixed.parent_input,complete_F64_predecessor_source_admission:previous,complete_F64_to_tracked_unit_routes:direct,exact_F64_predecessor_verified:true,exact_tracked_metadata_successor_verified:true,complete_logical_SOURCE_composition:M.complete_current_source_relations,logical_source_fixture:fixed.logical_fixture,logical_source_profile:fixed.logical_profile,logical_report_boundary_source:fixed.logical_source_program,logical_report_boundary_derivation:fixed.logical_source_boundary_derivation,complete_tracked_owner_probe_source:fixed.current_owner_probe,current_native_constructor_enabled:false,current_native_image:null,current_actual_ELF_relocation_rows:null,current_native_admission:null,public_whole_call_refusal_Owner_equality_qualified:false,original_F64_seven_family_pipeline_unchanged:true,original_logical_finite_plan_unchanged:true,exact_ancestor_descriptor_readback:C.complete_ancestor_descriptor_readback,complete_F64_predecessor_input_pins:previous.complete_input_pins});
      const expected={...previous,...override};
      rk(label+" exact inherited whole report field population",same(Object.keys(report).sort(),Object.keys(expected).sort()));
      for(const key of Object.keys(expected))rk(label+" complete inherited or successor field "+key,same(report[key],expected[key]));
    }
    rk("whole direct F64 to tracked routes join independent owner verifier",same(R.complete_F64_to_tracked_unit_routes,owner.complete_f64_predecessor_unit_routes.map(row=>({...row,original_before:owner.complete_unit_routes.find(r=>r.name===row.name).before}))));
    return {sections,check_count:Object.values(sections).reduce((n,x)=>n+x.length,0),physical_input_count:phys.size,descriptor_callback_requests:dr.actual_decorated_request_count,readmission_input_count:R.complete_input_pins.length,ancestor_input_counts:{core:core.complete_input_pins.length,c7:c7.complete_input_pins.length,F64:parent.complete_input_pins.length,tracked:R.complete_input_pins.length},controls_disabled_owner_exact_field_count:Object.keys(expectedOwner).length,all_report_relations_complete:true,original_report_bytes_changed:false,physical_receipts_compared_as_reported_not_restatted:true};
  }
  function verify(A){
    const P=prepare(A),checks=[],need=(name,ok)=>{if(!ok)throw Error("common131 whole reports: "+name);checks.push({name,status:"PASS"});};
    const models={},parsed={},reports={};
    need("exact four complete report roles",same(Object.keys(A.reports).sort(),TARGETS.map(x=>x.role).sort()));
    for(const t of TARGETS){
      const r=A.reports[t.role];need("exact whole original report "+t.role,typeof r.raw==="string"&&isid(r.identity,t.identity)&&isid(H.identity(r.raw),t.identity));
      const value=Parse(r.raw);parsed[t.role]=value;models[t.role]=value.value;reports[t.role]={raw:r.raw,identity:t.identity,object:value.value};
    }
    need("all original bytes retained",TARGETS.reduce((n,r)=>n+r.identity.bytes,0)===11074369);
    const E=A.checkout;
    const source_path_binding={repository:SOURCE.repository,commit:SOURCE.commit,tree:SOURCE.tree,resolved_commit:E.resolved_commit,resolved_tree:E.resolved_tree,entries:[["logical_input",P.sources.logical_input],["tracked_input",P.sources.tracked_input],["original_source_validator",P.sources.logical_source_program]].map(([role,s])=>({role,pin:s.pin,tree_entry:E.entries.find(e=>same(e.pin,s.pin)).tree_entry,complete_body_identity:H.identity(s.raw)}))};
    const small=role=>({raw:P.visible[role].raw,identity:id(P.visible[role].pin),object:P.visible[role].object});
    const logical=VerifyLogical(H,{main:reports.logical,tracked:reports.tracked,logical_input:P.sources.logical_input,tracked_input:P.sources.tracked_input,boundary:small("logical-boundary-controls"),main_gate:small("logical-gate"),tracked_gate:small("tracked-gate"),emitter:small("logical-original-emitter-controls"),indexes:P.indices.map(x=>x.value),source_path_binding,original_source_validator:P.sources.logical_source_program});
    need("all5138 retained logical and tracked checks",logical.check_count===5138);
    const joint=modelChecks(P,models);
    const ns=Object.fromEntries(TARGETS.map(t=>[t.role,{original_identity:t.identity,complete_unsafe_integer_lexemes:parsed[t.role].unsafe_integer_lexemes,lexeme_count:parsed[t.role].unsafe_integer_lexemes.length,raw_preserved:parsed[t.role].raw_preserved}]));
    return {schema:"heptatorch.common131.complete-four-report-source-semantic-review.v1",status:"PASS_WHOLE_ACTUAL_COMMON131_FOUR_REPORT_SOURCE_RELATIONS_NATIVE_HELD",source:SOURCE,report_identities:TARGETS,complete_original_report_bytes:11074369,complete_report_count:4,complete_visible_output_count:26,original_INDEX_count:4,original_INDEX_status_not_rewritten:true,preparation:{check_count:P.preparation_checks.length,checks:P.preparation_checks,literal_routes:P.literalRoutes,coordinator_route:P.coordinatorRoute},whole_reports:{check_count:checks.length,checks},logical_and_tracked:logical,visible_outputs:P.visibleReview,descriptor_controls:P.descriptorReview,common_and_readmission:joint,exact_integer_custody:ns,total_check_count:P.preparation_checks.length+checks.length+logical.check_count+P.visibleReview.check_count+P.descriptorReview.check_count+joint.check_count,all_current_source_inputs_bound_to_original_tree:767,original_12_custody_definitions_preserved:true,source_only:true,hosted_JS_executed:true,CPython_reexecuted_by_this_reviewer:false,actual_HIA_compiler:false,actual_native:false,actual_Torch:false,current_native_activation_granted:false,native_qualification_granted:false,full_PyTorch_qualification:false,original_SOURCE_reports_or_gates_changed:false,prior_actual126_failure_reclassified:false};
  }
  return Object.freeze({verify,prepare,modelChecks,targets:clone(TARGETS),source:clone(SOURCE)});
}
