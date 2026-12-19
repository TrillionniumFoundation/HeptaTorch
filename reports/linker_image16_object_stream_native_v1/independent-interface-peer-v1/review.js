
return function reviewStreamedLinkerNativeInterfaces(input,U){
"use strict";
const id=U.identity,rows=[],norm=x=>Array.isArray(x)?x.map(norm):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])])):x;
const same=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
const must=(label,value,evidence)=>{rows.push({label,passed:!!value,evidence:evidence??null});if(!value)throw Error("stream linker peer: "+label)};
const subject=input.subject,old=input.previous,files=Object.fromEntries(subject.complete_files.map(x=>[x.path.split("/").pop(),x]));
const text=n=>files[n].content,original=n=>input.complete_original_sources[n].content;
const c=JSON.parse(text("contract.json")),wf=subject.complete_workflow_result.complete_document,steps=wf.jobs.native.steps;
must("fixed complete WIP2 subject",same(id(JSON.stringify(subject,null,2)+"\n"),{bytes:250890,sha256:"4c2c3d41b192248ef423f49997f5453b4e5995e14f51af37c823e88b262e76f4"}));
must("fixed complete WIP1 subject",same(id(JSON.stringify(old,null,2)+"\n"),{bytes:55432,sha256:"dd2a343d044dccbdee658d1a2489b9972405ebe48e1540e9278a6a5dc26b7120"}));
must("corrected exact derivative origin",same(id(JSON.stringify(input.exact_followup,null,2)+"\n"),{bytes:121977,sha256:"977a670f1d1a379fda093bbe5b223670397540b38994c7a1f9fc2d900dab408a"}));
for(const file of subject.complete_files)must("whole production source "+file.path,same(id(file.content),{bytes:file.bytes,sha256:file.sha256}));
for(const [name,file]of Object.entries(input.complete_original_sources)){
 must("complete original source "+name,same(id(file.content),{bytes:file.bytes,sha256:file.sha256}));
 must("original baseline source admitted "+name,same(c.baseline_inputs[name],{bytes:file.bytes,sha256:file.sha256}));
}
const oldfiles=Object.fromEntries(old.complete_new_sources.map(x=>[x.name,x.content]));
function transaction(raw,edits,label){
 const start=raw;
 for(const [i,e]of edits.entries()){
  must(label+" old whole "+i,same(id(raw),e.original));
  must(label+" exact span "+i,raw.slice(e.position,e.position+e.before.length)===e.before&&raw.split(e.before).length===2);
  const next=raw.slice(0,e.position)+e.after+raw.slice(e.position+e.before.length);
  must(label+" both inverses "+i,next.split(e.after).length===2&&next.replace(e.after,e.before)===raw&&next.slice(0,e.position)+e.before+next.slice(e.position+e.after.length)===raw);
  must(label+" new whole "+i,same(id(next),e.candidate));raw=next;
 }
 let inv=raw;for(const e of [...edits].reverse())inv=inv.slice(0,e.position)+e.before+inv.slice(e.position+e.after.length);
 must(label+" whole source inverse",inv===start);return raw;
}
let count=0;
for(const f of input.exact_followup.complete_files){
 must("exact frozen WIP1 donor "+f.name,f.complete_original===oldfiles[f.name]&&same(id(f.complete_original),f.original));
 const result=transaction(f.complete_original,f.complete_actual_edit_ledger,"WIP1 "+f.name);count+=f.complete_actual_edit_ledger.length;
 must("entire WIP2 recipient "+f.name,result===text(f.name)&&result===f.complete_candidate&&same(id(result),f.candidate));
}
must("ten actual WIP1 edits only",count===10);
const behaviorLedger=input.exact_followup.complete_files.find(x=>x.name==="behavior.py");
must("two historical behavior edits not counted twice",behaviorLedger.complete_actual_edit_ledger.length===3&&behaviorLedger.complete_earlier_draft_edits_already_present.length===2);
const boot=subject.complete_bootstrap_result;
const originalBuild=original("tools/current_runtime/linker_input32_v1/build.py");
const image16=transaction(originalBuild,boot.complete_original_image16_edits,"original image16");
must("whole original11 bootstrap source",image16===boot.complete_original_image16_derived_source&&same(id(image16),c.original_image16_derived_bootstrap)&&boot.complete_original_image16_edits.length===11);
const streamed=transaction(image16,boot.complete_streamed_edits,"streamed bootstrap");
must("whole isolated4 bootstrap source",streamed===boot.complete_new_derived_source&&same(id(streamed),c.streamed_derived_bootstrap)&&boot.complete_streamed_edits.length===4);
for(const [name,end,pin]of [["native","    def request(",boot.complete_original_native_helper_unchanged],["request","    try:",boot.complete_original_request_helper_unchanged]]){
 const at=originalBuild.indexOf("    def "+name+"("),stop=originalBuild.indexOf(end,at+1),body=originalBuild.slice(at,stop);
 must("full original "+name+" body unchanged",same(id(body),pin)&&image16.includes(body)&&streamed.includes(body),pin);
}
must("fixed base and upstream",c.baseline_commit==="6c31c2b753f923276a2e9138709f6cb3974bcfda"&&c.upstream_commit==="f33d8da316de8fdf27b504371f1a5310997ff548");
const originalContract=JSON.parse(input.complete_original_native_contract);
must("all215 original baseline pins preserved",Object.keys(c.baseline_inputs).length===215&&same(c.baseline_inputs,originalContract.base_inputs));
must("original native budgets preserved",same(c.limits,originalContract.limits)&&c.limits.objects===64&&c.limits.link_bytes===33554432&&c.limits.image_bytes===16777216);
must("original65/3600/1000 source caps",same(c.source_partition_limits,{functions:65,instructions:3600,blocks:1000,signatures:256,source_bytes:1048576}));
must("fixed compiler and historical image",same(c.compiler,{bytes:729088,sha256:"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"})&&same(c.old_linker,{bytes:450560,sha256:"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"}));
must("original tool linker known SHA only",c.original_tool_linker_sha256==="fa3065b5dc42bfe09fd29cf773c5adc5a9296c125a6a161daecf2fa885ea160b"&&c.tool_linker===undefined);
must("new executable remains unknown",c.candidate_native_identity_predeclared===null&&c.qualification==="HOLD_PENDING_ACTUAL_NATIVE_GATE");

const fixture=JSON.parse(text("fixtures.json")),specs=fixture.complete_specifications,metrics=fixture.source_identities_and_metrics;
must("exact source population",Object.keys(metrics).length===18&&specs.length===8);
for(const [name,fact]of Object.entries(metrics)){
 const m=fact.source_metrics;
 must("ordinary compiler source budget "+name,m.functions<=65&&m.blocks<=1000&&m.conservative_instructions<=3600&&fact.source.bytes<=1048576&&m.assignment_instructions<=8192);
}
let links=0,applications=0;const arithmetic=[];
for(const spec of specs){
 links+=3;applications+=(spec.old_accept?1:0)+(spec.candidate_accept?2:0);
 const n=spec.objects.reduce((sum,name)=>sum+metrics[name].source_metrics.external_call_sites,0);
 if(spec.relocation_count!==undefined){
  must("positive exact compiler call population "+spec.name,n===spec.relocation_count&&spec.objects.length===15&&spec.executed_additions===n-37);
  must("old and new boundary outcomes "+spec.name,spec.old_accept===(n<=32768)&&spec.candidate_accept===true);
  arithmetic.push({case:spec.name,relocations:n,increment_calls:n-37,expected_output_bytes_for_5a_a3:[(0x5a+n-37)&255,(0xa3+n-37)&255],old_accept:spec.old_accept,new_accept:spec.candidate_accept});
 }else must("original refusal spec kept "+spec.name,spec.old_accept===false&&spec.candidate_accept===false&&spec.objects.every(n=>metrics[n]));
}
must("complete18+24+11 children planned",links===24&&applications===11&&Object.keys(metrics).length+links+applications===53);
must("22 response frames planned",applications*2===22&&fixture.expected_public_response_frames===22);
for(const [k,v]of Object.entries({finite_native_compiler_children:18,finite_native_linker_children:24,finite_generated_application_children:11,finite_response_frames:22,candidate_native_children:8,original_control_native_children:4,independently_cold_compiled_candidate_builds:2,shared_fixed_toolchain_bootstraps:1}))must("explicit separate count "+k,c.execution[k]===v);
must("inclusive old32768 distinct from original planner strict bound",c.old_f5_global_capacity_inclusive===32768&&c.original_application_planner_external_call_predicate==="strictly less than 32768");
const entrySignature='fn step(s:readbuf,o:mutbuf,state:buffer,entropy:readbuf) -> (buffer,u32) effects(alloc,read,write,trap) entry(b0)';
must("four parameter session step",text("cases.py").includes(entrySignature)&&text("cases.py").includes('fn close(state:buffer) -> () effects(alloc,trap)')&&text("cases.py").includes('"  ret(state,size)"'));
const startup=original("tools/current_runtime/entropy_linker/source/startup-authoring.txt");
must("exact original startup current four parameter ABI",startup.includes("'parameters':['readbuf','mutbuf','buffer','readbuf']")&&startup.includes("'normal_step_always_returns_one_owner':True"));
must("two complete normal frames and full96 responses",text("cases.py").includes('for value in (0x5a, 0xa3)')&&text("cases.py").includes('b"HTOWNR01" + struct.pack("<Q", 1)')&&text("cases.py").includes('b"HTOWNS01" + struct.pack("<Q", 32)'));
must("all objects supplied by actual compiler",text("behavior.py").includes('run_native(output, "compile-" + name, compiler, raw, 1 << 20)')&&text("behavior.py").includes('objects[name] = obj')&&text("behavior.py").includes('selected = [objects[name] for name in spec["objects"]]'));
must("runtime source multiset equals all actual external relocations",text("behavior.py").includes('Counter(row["name"] for row in observed) == wanted')&&text("behavior.py").includes('len(observed) == metrics["external_call_sites"] <= 8192'));
must("nine actual ELF sections and whole EOF",text("behavior.py").includes('header[11] == 9 and header[12] == 4')&&text("behavior.py").includes('at + 9 * 64 == len(raw)')&&text("behavior.py").includes('rel[6:8] == (2, 1) and rel[9] == 24'));
must("actual relocation symbol/call/addend",text("behavior.py").includes('kind == 4 and addend == -4')&&text("behavior.py").includes('flags == 18 and other == section == value == size == 0')&&text("behavior.py").includes('== 0xe8'));
must("original machine-frame/source inspector API",original("tools/stack_budget/inspect_stack.py").includes('def inspect(source, raw):')&&text("behavior.py").includes('original_inspector.inspect(source, raw)')&&text("behavior.py").includes('inspector.longest([inspections[name] for name in spec["objects"]])'));
must("original stack-path upper bounds",text("behavior.py").includes('independent_stack["required_stack_bytes"] <= 8388608')&&text("behavior.py").includes('independent_stack["maximum_path_bytes"] <= 8384512'));
must("same exact whole ELF for old accepted profiles",text("behavior.py").includes('images["old"] == images["cold-a"]')&&text("behavior.py").includes('images["cold-a"] == images["cold-b"]'));
must("actual acceptance/refusal and public arithmetic",text("behavior.py").includes('receipt["exit_code"] == (0 if wanted else 2)')&&text("behavior.py").includes('if wanted else raw == b""')&&text("behavior.py").includes('execution["exit_code"] == 0 and observed == F.expected(spec["executed_additions"])'));
must("actual empty PATH and120 timeout",text("behavior.py").includes('env={"PATH": ""}')&&text("behavior.py").includes('child.communicate(payload, timeout=120)')&&text("behavior.py").includes('child.kill()'));
must("complete stdout stderr and tool stability",text("behavior.py").includes('receipt["stdin_EOF_sent"] and receipt["stdout_EOF"] and receipt["stderr_EOF"]')&&text("behavior.py").includes('and not receipt["timed_out"]')&&text("behavior.py").includes('and receipt["tool_physical_unchanged"] and len(stdout) <= maximum and not stderr'));
must("actual failures saved before acceptance checks",text("behavior.py").indexOf('C.save(directory / "receipt.json", receipt)')<text("behavior.py").indexOf('return stdout, receipt')&&text("behavior.py").includes('actual.append(C.parse(C.read(path)[0]))')&&text("behavior.py").includes('report["processes"] = actual'));
must("scope excludes unreachable synthetic object domain",c.coverage_exclusions.per_object32768_native_extreme===false&&c.coverage_exclusions.manual_ELF_objects===false&&c.coverage_exclusions.private_workspace_counters_directly_observed===false&&c.coverage_exclusions.main3727_application_executed===false);

const build=text("build.py"),run=text("run.py"),common=text("common.py"),evidence=text("evidence.py");
must("candidate exact composer transform interface",build.includes('parent, image_proof = helper.transform(entropy)')&&build.includes('candidate, stream_proof = composer.compose_bytes(parent, literal)')&&build.includes('C.identity(candidate) == cfg["candidate_source"]'));
must("old Python parse argv retained",build.includes('sys.argv = [str(Path(__file__).resolve()), "--upstream", str(a.upstream),')&&build.includes('"--stack-build", str(a.stack_build), "--output", str(a.output)')&&build.includes('module.__file__ = str(image16.ORIGINAL)'));
must("original input snapshot API used after actual build",build.includes('module.main()\n        image16.snapshot_inputs(a.output.resolve(strict=True))')&&original("tools/current_runtime/linker_image16_v1/build.py").includes('report["complete_input_snapshots"] = snapshots'));
must("exact actual same-workspace tools",run.includes('C.need(tool == expected_tool_path')&&run.includes('root / "toolchain/hepta-stack-budget/native/stack-module-compiler"')&&run.includes('root / "toolchain/hepta-stack-budget/native/stack-linker-linker"'));
must("old tool linker whole SHA and new bridge whole bytes",run.includes('C.identity(tool_raw)["sha256"] == cfg["original_tool_linker_sha256"]')&&run.includes('tool_raw == C.read(folder / "link-bootstrap/tool")[0]'));
must("all four actual build child receipts checked",run.includes('["compile-bootstrap", "link-bootstrap", "compile-entropy", "link-entropy"]')||run.includes('BUILD_NAMES = ("compile-bootstrap", "link-bootstrap", "compile-entropy", "link-entropy")'));
must("four-child receipts bind every full stream EOF",run.includes('row["stdout_EOF"] and row["stderr_EOF"] and not row["timed_out"]')&&run.includes('C.read(product)[0] == stdout')&&run.includes('stdin == wanted')&&run.includes('stdin == C.read(wanted_path)[0]'));
must("actual final executable source pins and mode",run.includes('native_raw == C.read(folder / "link-entropy/tool")[0]')&&run.includes('report["native_bytes"] == len(native_raw)')&&run.includes('stat.S_IMODE(native.stat().st_mode) == 0o700')&&run.includes('cfg["candidate_source"]'));
must("whole original inputs and real snapshots checked",run.includes('for path, fact in report["inputs"].items():')&&run.includes('report["complete_input_snapshots"].get(path)')&&run.includes('C.read(folder / snapshot["path"])[0] == contents'));
must("two fresh cold native identities bound dynamically",run.includes('reports = {label: build_receipt(root, label, cfg) for label in ("old", "cold-a", "cold-b")}')&&run.includes('reports["cold-a"]["native"] == reports["cold-b"]["native"]')&&run.includes('reports["cold-a"]["native"] != cfg["old_linker"]'));
must("whole source/object/bridge/native and snapshots compared",run.includes('common.extend("input-snapshots/" + name for name in snapshots[0])')&&run.includes('a == b and pa["st_ino"] != pb["st_ino"]')&&run.includes('"generator-session-linker-object-stream"'));
must("actual fresh identity used by behavior",text("behavior.py").includes('C.fixed(tools[label], comparison["candidate_native"])')&&text("behavior.py").includes('"PASS_EXACT_INDEPENDENT_STREAMED_LINKER_COLD_BUILDS"'));
must("original process tree supervisor preserved",common.includes('cfg["baseline_inputs"]["tests/current_runtime_process.py"]')&&common.includes('module.execute([str(part) for part in command], destination, timeout,')&&common.includes('not receipt["forced_cleanup"]')&&common.includes('not receipt["running_descendants_after_cleanup"]'));
must("phase errors preserved and re-raised",run.includes('status="FAIL_OR_INCOMPLETE", error=traceback.format_exc()')&&run.includes('earlier_evidence_unchanged=True))\n        raise'));
must("whole archive original API and full sequential reader",evidence.includes('manifest = archiver.pack(artifact / "bundle", roots, includes)')&&original("tools/archive_evidence.py").includes('def pack(output, roots, includes):')&&evidence.includes('tools/current_runtime/nested_options_logical_v1/archive_check.py'));
must("source and whole attempted run in archive",evidence.includes('includes = ["run/" + name for name in actual]')&&evidence.includes('"current/" + cfg["workflow_path"]')&&evidence.includes('"baseline/" + name for name in sorted(cfg["baseline_inputs"])'));
must("archive reader full member hashes EOF and real binaries",original("tools/current_runtime/nested_options_logical_v1/archive_check.py").includes('every archived native byte equals its original')&&evidence.includes('for relative in ("toolchain/hepta-stack-budget/native/stack-module-compiler",')&&evidence.includes('not receipt["running_descendants_after_cleanup"]'));
must("full archive precedes bounded inline export",evidence.indexOf('manifest = archiver.pack(')<evidence.indexOf('    export_reports(root, artifact)')&&evidence.indexOf('complete original sequential archive')<evidence.indexOf('    export_reports(root, artifact)'));
must("unchanged bounded report export",same(c.report_transport,{raw_part_bytes:900000,raw_stream_cap:1048576,chunk_characters:16384,total_encoded_characters:4194304,whole_selected_member_bytes:16777216,whole_selected_bytes:67108864}));
must("whole UTF8 and explicit empty file transport",evidence.includes('return [(0, 0, b"")]')&&evidence.includes('part.decode("utf-8", errors="strict")')&&evidence.includes('b"".join(part for _, _, part in result) == raw')&&evidence.includes('decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail'));
must("entire selected bound checked before any chunk",evidence.indexOf('C.need(total_encoded <= MAX_ENCODED')<evidence.indexOf('for member, role, raw, compressed, encoded in streams:'));
must("no original failure promoted",evidence.includes('earlier_failures_unchanged=True, qualification="TRANSPORT_ONLY"')&&evidence.includes('original_execution_outcomes_unchanged=True'));

const workflowReconstructed=new Function("return ("+subject.complete_workflow_generator+");")()(c,text("contract.json"),id);
must("complete YAML generator ties whole text to exact step document",same(workflowReconstructed,subject.complete_workflow_result));
must("whole produced workflow equals bound complete result",files["hia-linker-image16-object-stream-native.yml"].content===subject.complete_workflow_result.complete_workflow&&same(wf,subject.complete_workflow_result.complete_document));
must("fifteen source build behavior evidence steps",steps.length===15);
must("unchanged job budget Linux/read-only",wf.jobs.native["runs-on"]==="ubuntu-24.04"&&wf.jobs.native["timeout-minutes"]===360&&wf.permissions.contents==="read"&&!wf.env&&!wf.jobs.native.env);
for(let i=0;i<3;i++)must("fixed checkout action "+i,steps[i].uses==="actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"&&steps[i].with["persist-credentials"]===false);
must("current immutable GitHub head checkout",steps[0].with.ref==="$"+"{{ github.sha }}");
must("exact fixed source checkout roots",steps[1].with.ref===c.baseline_commit&&steps[1].with.path===".toolchain/object-stream-baseline"&&steps[2].with.ref===c.upstream_commit&&steps[2].with.repository==="TrillionniumFoundation/Hepta"&&steps[2].with.path===".toolchain/hepta");
const sparse=steps[1].with["sparse-checkout"].split("\n");
for(const path of Object.keys(c.baseline_inputs))must("fixed checkout covers whole "+path,sparse.some(prefix=>path===prefix||path.startsWith(prefix+"/")));
const preflight=steps[3].run.match(/pins = (\{[\s\S]*?\})\nfor name, pin/);must("complete preflight map",!!preflight);
const wfPins=JSON.parse(preflight[1]);
must("entire original new source and Python pins",same(wfPins,{...c.current_inputs,[c.namespace+"/contract.json"]:id(text("contract.json"))}));
const phases=["source","toolchain","old","cold-a","cold-b","compare","behavior","custody"];
for(let i=0;i<phases.length;i++){
 const step=steps[i+3],phase=phases[i];
 must("actual phase interface "+phase,step.run.includes('/run.py --phase '+phase+' --baseline "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --root "$RUNNER_TEMP/hia-linker-object-stream"')&&step.run.includes("python3.12 -I -S -B"));
 if(i<7)must("no masked source or native phase "+phase,step["continue-on-error"]===undefined&&step.if===undefined);
}
must("original600 bootstrap phase budget",run.includes('"--output", root / "toolchain", "--phase-timeout", "600"')&&original("tools/current_runtime/rankn_toolchain/bootstrap.py").includes('parser.add_argument("--phase-timeout", type=int, default=600)'));
must("original600/1800/120 contract limits",c.execution.original_toolchain_phase_timeout_seconds===600&&c.execution.outer_phase_timeout_seconds===1800&&c.execution.native_tool_timeout_seconds===120);
for(const i of [10,11,12,14])must("always complete failed evidence "+i,steps[i].if==="always()");
must("archive exact API",steps[11].run.includes('/evidence.py --baseline "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --root "$RUNNER_TEMP/hia-linker-object-stream" --artifact "$RUNNER_TEMP/hia-linker-object-stream-artifact"'));
must("only upload may retry once",steps[13].if==="always() && steps.upload.outcome == 'failure'"&&steps[12]["continue-on-error"]===true&&steps[13]["continue-on-error"]===true&&steps[13].with.overwrite===true);
must("upload retry same actual complete artifact",steps[12].uses==="actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"&&steps[13].uses===steps[12].uses&&steps[12].with.name===steps[13].with.name&&steps[12].with.path===steps[13].with.path&&steps[12].with["if-no-files-found"]==="error"&&steps[13].with["if-no-files-found"]==="error");
must("final artifact outcome required",steps[14].run.includes('assert os.environ[selected + "_OUTCOME"] == "success"')&&steps[14].run.includes('earlier_failure_conclusions_changed')&&!steps[14]["continue-on-error"]);
return {schema:"heptatorch.streamed-linker.native-gate-independent-source-peer.v1",status:"PASS_FINITE_SOURCE_INTERFACES_ONLY",checks:rows.length,complete_checks:rows,complete_checked_production:subject.complete_files.map(x=>({path:x.path,bytes:x.bytes,sha256:x.sha256})),complete_boundary_arithmetic:arithmetic,scope:{complete_current_files:10,original_source_files:10,compiler_children_planned:18,linker_children_planned:24,generated_application_children_planned:11,control_and_cold_build_children_planned_separately:12,original_bootstrap_count_planned:1,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,new_ELF_authored_by_peer:false,qualification:"HOLD_PENDING_ACTUAL_NATIVE_GATE"},findings:{confirmed_production_interface_defects:[],provenance_correction:"WIP1 already contained ordinal and complete process-finally recording; exact 10-edit correction separately preserves them and updates only3 behavior contexts.",native_bodies_reviewed:false,full_HIA_parse:false},remaining:["Actual native compiler/linker/generated-image results and complete recorded process population","Actual new two-cold image identities","Actual complete archive/inline export within original caps","Separate complete main/application qualification"]};
};
