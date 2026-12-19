function reviewStreamedLinkerNativePreparation(input,identity){
"use strict";
const checks=[], sections={};
function need(value,name,detail){if(!value){const e=new Error("SOURCE_REVIEW_REFUSED: "+name);e.completed_checks=checks;throw e;}checks.push({name,pass:true,...(detail===undefined?{}:{detail})});}
function canonical(x){if(x===null||typeof x!=="object")return JSON.stringify(x);if(Array.isArray(x))return "["+x.map(canonical).join(",")+"]";return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";}
function equal(a,b,name){need(canonical(a)===canonical(b),name);}
function pin(raw,wanted,name){equal(identity(raw),{bytes:wanted.bytes,sha256:wanted.sha256},name);}
function contains(raw,items,prefix){for(const item of items)need(raw.includes(item),prefix+": "+item);}
function fullEdits(original,ledger,wanted,label){
 let out=original;
 for(let i=0;i<ledger.length;i++){const e=ledger[i],a=e.before,b=e.after;need(typeof a==="string"&&typeof b==="string"&&a!==b,label+" edit text "+i);
 const at=out.indexOf(a);need(at>=0&&out.indexOf(a,at+a.length)<0,label+" unique before "+i);
 if(e.position!==undefined)need(at===e.position,label+" actual position "+i);
 if(e.original)pin(out,e.original,label+" original whole "+i);
 const next=out.slice(0,at)+b+out.slice(at+a.length);
 need(next.indexOf(b)===at&&next.indexOf(b,at+b.length)<0,label+" unique after "+i);
 need(next.replace(b,a)===out&&next.slice(0,at)+a+next.slice(at+b.length)===out,label+" global and coordinate inverse "+i);
 if(e.candidate)pin(next,e.candidate,label+" candidate whole "+i);
 out=next;
 }
 need(out===wanted,label+" complete forward bytes");
 let inverse=out;
 for(let i=ledger.length-1;i>=0;i--){const e=ledger[i],at=e.position===undefined?inverse.indexOf(e.after):e.position;need(inverse.slice(at,at+e.after.length)===e.after,label+" reverse current interval "+i);inverse=inverse.slice(0,at)+e.before+inverse.slice(at+e.after.length);}
 need(inverse===original,label+" complete reverse bytes");
 return{original:identity(original),candidate:identity(wanted),edits:ledger.length,whole_forward_and_two_inverse_methods:true};
}
const s=input.subject;
need(s.schema==="heptatorch.streamed-linker.complete-native-gate-source.v1","new independent subject schema");
need(s.Python_executed===false&&s.native_executed===false&&s.Torch_executed===false,"no source review promoted to execution");
need(s.candidate_source_publication==="e23830d671b219505f39a862f71fafe02044a6ea","exact published HIA layer");
const files={};for(const row of s.complete_files){need(!files[row.path],"unique whole production path "+row.path);pin(row.content,row,"complete production identity "+row.path);files[row.path]=row.content;}
need(Object.keys(files).length===10,"ten complete production files");
const ns="tools/current_runtime/linker_image16_object_stream_native_v1",src="tools/current_runtime/linker_image16_object_stream_v1",wf=".github/workflows/hia-linker-image16-object-stream-native.yml";
const cfg=JSON.parse(files[ns+"/contract.json"]),old=JSON.parse(input.architecture.complete_current_native_contract);
need(cfg.namespace===ns&&cfg.source_namespace===src&&cfg.workflow_path===wf,"exact independent namespaces and workflow path");
equal(cfg.baseline_inputs,old.base_inputs,"all original215 baseline source pins retained");
need(Object.keys(cfg.baseline_inputs).length===215,"exact215 original input population");
equal(cfg.limits,old.limits,"all original native compiler and image16 hard limits retained");
equal(cfg.source_partition_limits,{functions:65,instructions:3600,blocks:1000,signatures:256,source_bytes:1048576},"conservative fixture packing thresholds, distinct from hard compiler limits");
need(cfg.baseline_commit==="6c31c2b753f923276a2e9138709f6cb3974bcfda"&&cfg.upstream_commit==="f33d8da316de8fdf27b504371f1a5310997ff548","both fixed source commits");
need(cfg.candidate_native_identity_predeclared===null,"new binary identity is not invented");
need(cfg.old_f5_global_capacity_inclusive===32768&&cfg.original_application_planner_external_call_predicate==="strictly less than 32768","inclusive linker format vs strict application planner separated");
equal(cfg.new_profile,{per_object_nonzero_relocations_maximum_inclusive:32768,total_nonzero_relocations_upper_bound:"floor(actual request bytes / 24)",maximum_at_original_input32_cap:1398101,global_bitmap_retained_across_objects:true,two_pass_full_count_equality_required:true},"new explicit per-object streaming capacity contract");
const original={};
for(const [path,row]of Object.entries(input.architecture.complete_fixed_sources)){pin(row.content,row,"whole original architecture source "+path);original[path]=row.content;if(cfg.baseline_inputs[path])pin(row.content,cfg.baseline_inputs[path],"original source matches baseline contract "+path);}
for(const row of input.additional.complete_additional_fixed_sources){pin(row.content,row,"whole additional original source "+row.path);pin(row.content,cfg.baseline_inputs[row.path],"additional source matches fixed215 "+row.path);original[row.path]=row.content;}
const published={};
need(input.published.publication===s.candidate_source_publication,"whole source publication custody");
for(const row of input.published.complete_sources){pin(row.content,row,"published whole source "+row.path);const path=src+"/"+row.path;pin(row.content,cfg.current_inputs[path],"published source pin used by native admission "+row.path);published[row.path]=row.content;}
need(Object.keys(published).length===4,"all four published HIA source files");
need(Object.keys(cfg.current_inputs).length===12,"eight native sources plus four HIA source inputs");
for(const [path,wanted]of Object.entries(cfg.current_inputs)){const raw=files[path]??published[path.slice(src.length+1)];need(typeof raw==="string","complete current input available "+path);pin(raw,wanted,"complete current input pin "+path);}
need(!(ns+"/contract.json" in cfg.current_inputs)&&!(wf in cfg.current_inputs),"no circular contract or workflow pin");
const common=files[ns+"/common.py"],build=files[ns+"/build.py"],cases=files[ns+"/cases.py"],behavior=files[ns+"/behavior.py"],run=files[ns+"/run.py"],evidence=files[ns+"/evidence.py"],readme=files[ns+"/README.md"];
contains(common,['sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode','sys.version_info[:2] == (3, 12)','os.O_RDONLY | os.O_NOFOLLOW','physical(os.fstat(fd)) == physical(before)','physical(path.lstat()) == physical(before)','len(raw) == before.st_size','key not in result','parse_constant=','compile(raw, module.__file__, "exec"','records["current-contract"]','records["current-workflow"]','records["upstream-contract"]','receipt["stdout_EOF"] and receipt["stderr_EOF"]','not receipt["forced_cleanup"]','not receipt["running_descendants_after_cleanup"]'],"complete admission and original supervisor calls");
contains(original["tests/current_runtime_process.py"],['def execute(command, directory, timeout_seconds, *, cwd, mirror_stderr=True):','runner.stdout','runner.stderr','running_descendants_after_cleanup','stdout_EOF','stderr_EOF'],"unchanged actual supervisor interface");
const derived=new Function("return ("+s.complete_bootstrap_generator+");")()(original["tools/current_runtime/linker_input32_v1/build.py"],identity);
equal(derived,s.complete_bootstrap_result,"entire eleven-plus-four bootstrap generator result");
pin(derived.complete_original_image16_derived_source,cfg.original_image16_derived_bootstrap,"exact original image16 derived source");
pin(derived.complete_new_derived_source,cfg.streamed_derived_bootstrap,"exact new derived source");
sections.bootstrap=[
fullEdits(original["tools/current_runtime/linker_input32_v1/build.py"],derived.complete_original_image16_edits,derived.complete_original_image16_derived_source,"original image16 eleven edits"),
fullEdits(derived.complete_original_image16_derived_source,derived.complete_streamed_edits,derived.complete_new_derived_source,"new streamed four edits")
];
need(derived.complete_original_image16_edits.length===11&&derived.complete_streamed_edits.length===4,"original eleven and new four edits");
const nativeBody=raw=>raw.slice(raw.indexOf("    def native("),raw.indexOf("    def request("));
const requestBody=raw=>raw.slice(raw.indexOf("    def request("),raw.indexOf("    try:\n        bind(Path(__file__))"));
const initial=original["tools/current_runtime/linker_input32_v1/build.py"];
need(nativeBody(initial)===nativeBody(derived.complete_new_derived_source)&&requestBody(initial)===requestBody(derived.complete_new_derived_source),"complete original four-child helper and request construction unchanged");
contains(build,['_IMAGE16_EXPECTED_SHA=None, _IMAGE16_EXPECTED_BYTES=None','_IMAGE16_SUCCESS_STATUS="PASS_UNPINNED_OBJECT_STREAMED_IMAGE16_BUILD"','module.__file__ = str(image16.ORIGINAL)','image16.snapshot_inputs(a.output.resolve(strict=True))','candidate, stream_proof = composer.compose_bytes(parent, literal)','complete_function_edits','new_native_pin_predeclared=False'],"source-bound candidate bootstrap exact API");
contains(original["tools/current_runtime/linker_image16_v1/build.py"],['def snapshot_inputs(output):','report["complete_input_snapshots"] = snapshots','"input-snapshots/" + fact["sha256"] + ".bin"','_IMAGE16_SUCCESS_STATUS','PASS_NATIVE_IMAGE16_LINKER_BUILD_ONLY'],"original image16 report and snapshot producer fields");
contains(published["compose.py"],['def compose_bytes(parent, literal):','"candidate": identity(output)','"changed_functions": list(CHANGED)','"complete_function_edits": edits','CHANGED = ("f0", "f4")','len(unchanged) == 42 and before["f5"] == after["f5"]'],"entire published composition interface and exact f5 scope");
sections.wip_delta=[];
const wipFiles=Object.fromEntries(input.wip1.complete_new_sources.map(row=>[row.name,row.content]));
need(input.delta.complete_files.length===5,"five original WIP1 complete files");
for(const row of input.delta.complete_files){need(row.complete_original===wipFiles[row.name]&&row.complete_candidate===files[ns+"/"+row.name],"full WIP1 and final delta endpoints "+row.name);sections.wip_delta.push(fullEdits(row.complete_original,row.complete_actual_edit_ledger,row.complete_candidate,"actual WIP1 delta "+row.name));for(const e of row.complete_earlier_draft_edits_already_present)need(row.complete_original.includes(e.after),"earlier already-applied draft edit retained as history "+row.name);}
equal(sections.wip_delta.map(r=>r.edits),[1,2,0,3,4],"actual ten WIP1-to-final edits; two earlier behavior edits are not reapplied");
const fixture=new Function("return ("+s.complete_fixture_generator+");")()(identity);
equal(fixture,input.fixture,"entire independent18-source fixture generator replay");
const expected=JSON.parse(files[ns+"/fixtures.json"]),trim={...fixture};delete trim.complete_sources;
equal(trim,expected,"complete independently pinned fixture population equals production JSON");
const fixtureRows=[];
for(const [name,raw]of Object.entries(fixture.complete_sources)){
const expectedRow=fixture.source_identities_and_metrics[name];pin(raw,expectedRow.source,"entire compiler input "+name);
const lines=raw.trimEnd().split("\n"),headers=lines.filter(l=>l.startsWith("fn ")),names=headers.map(h=>h.slice(3,h.indexOf("("))),imports=headers.filter(h=>h.endsWith("external()")).map(h=>h.slice(3,h.indexOf("("))).sort(),callRows=[...raw.matchAll(/\{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(m=>m[1]),instructions=lines.filter(l=>l.startsWith("  ")&&l.includes(" = ")).length,terminators=lines.filter(l=>/^  (ret\(|jump |branch )/.test(l)).length,blocks=lines.filter(l=>l.startsWith("block ")).length;
need(new Set(names).size===headers.length,"all actual fixture function names unique "+name);
need(callRows.every(n=>names.includes(n)),"all actual fixture calls have an exact declared signature "+name);
equal({functions:headers.length,imports,blocks,assignment_instructions:instructions,terminators,conservative_instructions:instructions+terminators,all_call_sites:callRows.length,external_call_sites:callRows.filter(n=>imports.includes(n)).length},expectedRow.source_metrics,"independent full fixture metric recount "+name);
need(headers.length<=65&&instructions+terminators<=3600&&blocks<=1000&&identity(raw).bytes<=1048576,"all unchanged conservative unit budgets "+name);
need(headers.length<=256&&instructions<=8192&&blocks<=2560,"all unchanged compiler hard budgets "+name);
fixtureRows.push({name,...expectedRow});
}
need(fixtureRows.length===18,"all18 ordinary source inputs");
contains(fixture.complete_sources.entry,['fn step(s:readbuf,o:mutbuf,state:buffer,entropy:readbuf) -> (buffer,u32) effects(alloc,read,write,trap) entry(b0)','ret(state,size)','fn close(state:buffer) -> () effects(alloc,trap) entry(b0)','owner.drop(state)'],"current four-parameter entropy session ABI and original empty Owner");
contains(original["tools/current_runtime/entropy_linker/source/startup-authoring.txt"],["int.from_bytes(REQUEST_MAGIC,'little')","int.from_bytes(RESPONSE_MAGIC,'little')"],"original startup consumes its exact protocol constants");
contains(original["tools/current_runtime/entropy_linker/frozen_generator_build.py"],["REQUEST_MAGIC=b'HTOWNR01'","RESPONSE_MAGIC=b'HTOWNS01'"],"complete fixed caller binds both public session magic constants");
contains(original["tools/compiler-profile/adapt.py"],['"instructions": 8192','"relative_relocations": 14336','expanded_layout = layout(256, 2560, 14336, 256)'],"fixed compiler makes per-object32768 unreachable in this ordinary corpus");
const specs=fixture.complete_specifications;
need(specs.length===8&&specs.every(x=>x.objects.length<=64),"complete eight requests and unchanged object bound");
let linkChildren=0,applicationChildren=0;
const specChecks=[];
for(const row of specs){const count=row.objects.reduce((a,n)=>a+fixture.source_identities_and_metrics[n].source_metrics.external_call_sites,0);linkChildren+=3;applicationChildren+=Number(row.old_accept)+2*Number(row.candidate_accept);if(row.relocation_count!==undefined){need(row.objects.length===15&&count===row.relocation_count,"complete15 actual-source predicted relocation population "+row.name);need(row.executed_additions===count-37,"independent worker arithmetic count "+row.name);}specChecks.push({name:row.name,objects:row.objects.length,source_external_calls:count,old_accept:row.old_accept,candidate_accept:row.candidate_accept,expected_two_frame_payload_bytes:row.candidate_accept?96:null});}
need(linkChildren===24&&applicationChildren===11&&2*applicationChildren===22,"exact24 linker11 application22 response-frame expectations");
equal(specs.slice(0,3).map(x=>[x.relocation_count,x.old_accept,x.candidate_accept]),[[32767,true,true],[32768,true,true],[32769,false,true]],"original inclusive global boundary and new cross-object acceptance");
equal(specs[3].objects,specs[1].objects.slice().reverse(),"reversed ordinary object order preserves whole population");
need(specs.slice(4).every(x=>x.old_accept===false&&x.candidate_accept===false),"four ordinary request/interface refusals remain strict");
contains(cases,['raw = (b"HIASTKS1" + struct.pack("<3Q", len(objects), 4, 0) + b"step"','len(raw) <= 32 << 20','b"HTOWNR01"','b"HTOWNS01"','bytes(31)','len(functions) == len(set(functions)) <= 65','instructions + terminals <= 3600','all(0 < len(obj) <= MIB for obj in objects)'],"entire finite Python fixture/request interface");
contains(behavior,['original_inspector.inspect(source, raw)','inspector.longest([inspections[name] for name in spec["objects"]])','independent_stack["required_stack_bytes"] <= 8388608','independent_stack["maximum_path_bytes"] <= 8384512'],"original complete machine and stack oracle reuse");
contains(behavior,['header[11] == 9 and header[12] == 4','at + 9 * 64 == len(raw)','kind == 4 and addend == -4','flags == 18 and other == section == value == size == 0','Counter(row["name"] for row in observed) == wanted','len(observed) == metrics["external_call_sites"] <= 8192','all(a[1] <= b[0] for a, b in zip(ordered, ordered[1:]))','child.communicate(payload, timeout=120)','tool_physical_after=physical_after','complete_tool_bytes_unchanged=after == before','receipt["exit_code"] == (0 if wanted else 2)','raw == b""','observed == F.expected(spec["executed_additions"])','images["cold-a"] == images["cold-b"]','images["old"] == images["cold-a"]','report["processes"] = actual','per_object32768_native_extreme_executed=False','internal_workspace_counters_directly_observed"] = False'],"complete native ELF/process/result predicates");
need(!behavior.includes("raw[")||!/\braw\[[^\n]*\]\s*=(?!=)/.test(behavior),"host never patches actual ELF bytes");
contains(run,['BUILD_NAMES = ("compile-bootstrap", "link-bootstrap", "compile-entropy", "link-entropy")','complete_fixed_inputs=fixed','F.specifications() == expected["complete_specifications"]','report["all_inputs_unchanged"] is True','(32 << 20, 16 << 20, 32 << 20, 8 << 20)','row["argv"] == [str(tool)]','row["stdout_EOF"] and row["stderr_EOF"]','complete_input_snapshots','C.read(folder / snapshot["path"])[0] == contents','pa["st_ino"] != pb["st_ino"]','original_control_native_children=4','candidate_native_children=8','source_record["complete_fixed_inputs"]','--phase-timeout", "600"','earlier_evidence_unchanged=True'],"full cold/workspace/EOF/input/custody interfaces");
contains(run,['C.fixed(folder / "linker.hepta", source_pin)','complete_streamed_source_composition"]["changed_functions"] == ["f0", "f4"]','all_42_other_image16_bodies_unchanged','reports["cold-a"]["native"] != cfg["old_linker"]'],"candidate source and newly discovered binary separation");
contains(evidence,['RAW_PART = 900000','MAX_STREAM = 1 << 20','MAX_ENCODED = 4 << 20','CHUNK = 16384','MAX_FILE = 16 << 20','MAX_SELECTED = 64 << 20','return [(0, 0, b"")]','b"".join(part for _, _, part in result) == raw','decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail','total_encoded <= MAX_ENCODED','manifest = archiver.pack(artifact / "bundle", roots, includes)','supervisor.execute(command, process_directory, 1800','export_reports(root, artifact)'],"whole archive and bounded lossless report transport");
need(evidence.indexOf('total_encoded <= MAX_ENCODED')<evidence.indexOf('for member, role, raw, compressed, encoded in streams:'),"complete global cap checked before any chunk emission");
need(evidence.indexOf('manifest = archiver.pack(')<evidence.indexOf('    export_reports(root, artifact)'),"complete immutable archive exists before inline report export");
const chunkFields=["status","original_member","role","complete_identity","compressed_identity","encoding","chunk_index","chunk_count","text_offset","encoded","chunk_text_sha256","complete_zlib_EOF_and_byte_roundtrip"];
const chunkSource=evidence.slice(evidence.indexOf("def chunks("),evidence.indexOf("def export_reports("));
for(const key of chunkFields)need(new RegExp("\\b"+key+"=").test(chunkSource),"original complete chunk metadata field "+key);
contains(original["tools/archive_evidence.py"],['def pack(output, roots, includes):','format=tarfile.PAX_FORMAT','identity(os.fstat(stream.fileno())) != identity(before)','"missing_inputs": missing','staging.rename(output)'],"whole unchanged original archive writer API");
contains(original["tools/current_runtime/nested_options_logical_v1/archive_check.py"],['--bundle','--root','--member','--output','observed_archive == dict(bytes=manifest["archive"]["size"], sha256=manifest["archive"]["sha256"])','seen == set(rows) and set(binaries) == set(selected)','not original.exists() and not original.is_symlink()'],"whole unchanged original archive readback and incomplete-run API");
const wfResult=new Function("return ("+s.complete_workflow_generator+");")()(cfg,files[ns+"/contract.json"],identity);
equal(wfResult,s.complete_workflow_result,"entire deterministic native workflow generation replay");
need(wfResult.complete_workflow===files[wf],"complete actual workflow bytes");
sections.workflow_generator=fullEdits(s.complete_original_workflow_generator,s.complete_workflow_generator_edits,s.complete_workflow_generator,"YAML scalar-array and empty-map correction");
const doc=wfResult.complete_document,steps=doc.jobs.native.steps;
need(steps.length===15&&!Object.prototype.hasOwnProperty.call(doc.jobs.native,"env"),"fifteen steps and no invalid job-level runner context");
equal(doc.on.push.branches,["main","hia/continuation-20261215"],"real workflow branch list");
equal(doc.on.push.paths,[ns+"/**",src+"/**",wf],"only isolated source/workflow trigger paths");
need(files[wf].includes("workflow_dispatch: {}")&&files[wf].includes('- "main"')&&!files[wf].includes('0: "m"'),"valid serialized mapping and scalar list forms");
need(doc.permissions.contents==="read"&&doc.jobs.native["timeout-minutes"]===360,"read-only permissions and unchanged finite job budget");
equal(steps.slice(3,10).map(x=>x.id),["source","toolchain","old","cold_a","cold_b","compare","behavior"],"exact source and execution phase order");
for(const [i,name]of [[3,"source"],[4,"toolchain"],[5,"old"],[6,"cold-a"],[7,"cold-b"],[8,"compare"],[9,"behavior"],[10,"custody"]])contains(steps[i].run,["--phase "+name,'--baseline "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline"','--upstream "$GITHUB_WORKSPACE/.toolchain/hepta"','--root "$RUNNER_TEMP/hia-linker-object-stream"'],"phase "+name+" actual CLI");
need(steps[10].if==="always()"&&steps[11].if==="always()"&&steps[12].if==="always()"&&steps[14].if==="always()","partial failures preserve custody/archive/upload");
need(steps[13].if==="always() && steps.upload.outcome == 'failure'","one failed-upload-only retry");
need(steps[0].with.ref==="$"+"{{ github.sha }}"&&steps[1].with.ref===cfg.baseline_commit&&steps[2].with.ref===cfg.upstream_commit,"exact current and fixed source checkouts");
const checkoutRoots=steps[1].with["sparse-checkout"].split("\n");
for(const path of Object.keys(cfg.baseline_inputs))need(checkoutRoots.some(root=>path===root||path.startsWith(root+"/")),"fixed baseline path included in checkout "+path);
const pinKeys=Object.keys(wfResult.complete_preflight_pins);
need(pinKeys.length===13,"all twelve current inputs plus complete native contract preflight");
for(const path of pinKeys)pin(files[path]??published[path.slice(src.length+1)],wfResult.complete_preflight_pins[path],"actual workflow full preflight pin "+path);
equal(cfg.execution,{shared_fixed_toolchain_bootstraps:1,original_control_native_children:4,independently_cold_compiled_candidate_builds:2,candidate_native_children:8,finite_native_compiler_children:18,finite_native_linker_children:24,finite_generated_application_children:11,finite_response_frames:22,native_tool_timeout_seconds:120,outer_phase_timeout_seconds:1800,original_toolchain_phase_timeout_seconds:600,job_timeout_minutes:360,Torch_executed_this_gate:false},"actual planned process/timeout contract");
equal(cfg.report_transport,{raw_part_bytes:900000,raw_stream_cap:1048576,chunk_characters:16384,total_encoded_characters:4194304,whole_selected_member_bytes:16777216,whole_selected_bytes:67108864},"all original transport caps and lossless part size");
need(Object.values(cfg.coverage_exclusions).every(x=>x===false),"all unexecuted exclusions remain false");
contains(readme,["not claimed as a native test","No hand-crafted overlapping relocation","does not qualify main3727","no predeclared new executable SHA","same independently rebuilt and fixed compiler"],"truthful source-only and finite qualification documentation");
sections.fixture_sources=fixtureRows;sections.complete_specifications=specChecks;
return{schema:"heptatorch.streamed-linker.complete-native-preparation-review.v1",status:"PASS_SOURCE_PREPARATION_REPLAY_ONLY",qualification:"HOLD_PENDING_UNIQUE_NATIVE_EXECUTION",checks:checks.length,complete_checks:checks,complete_source_derivations:sections,complete_production_files:s.complete_files.map(({path,bytes,sha256})=>({path,bytes,sha256})),complete_current_input_count:12,complete_baseline_input_count:215,complete_physical_source_records_expected:230,expected_build_children:{old:4,"cold-a":4,"cold-b":4},expected_finite_behavior_children:{compiler:18,linker:24,application:11,response_frames:22},new_native_identity:null,Python_executed:false,HIA_compiler_executed:false,native_executed:false,Torch_executed:false,manual_ELF_objects:false,unreachable_per_object_extreme_executed:false,limits_and_old_profile_unchanged:true};
}