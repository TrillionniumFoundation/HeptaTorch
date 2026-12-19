const FIXED = [
  {
    "path": "tools/current_runtime/main3908_performance_v1/metrics.py",
    "blob_sha": "e81910c979359c65e720efdf814fef57cc15c86b",
    "bytes": 6618,
    "sha256": "837821d7459f033005e3c36351615894a5fccd671ee49c5e502b63852e91f7bc"
  },
  {
    "path": "tools/current_runtime/main3908_performance_v1/run.py",
    "blob_sha": "93a6bd87b36c923a738adcd5d3ecd59e828f106a",
    "bytes": 26148,
    "sha256": "36e3abec3ce66965c775105d25fb5b472887a67afba99bc745dc7be9e62efd02"
  },
  {
    "path": "tools/current_runtime/main3908_performance_v1/archive.py",
    "blob_sha": "3357aa511f26994cc9ab4e47b9eeb8a27122d51f",
    "bytes": 5583,
    "sha256": "e97452f9e1bc969db98384ae38f6bcbcd8330f421342200a9d763e32e4cb8a17"
  },
  {
    "path": "tools/current_runtime/main3908_performance_v1/check_source.py",
    "blob_sha": "8fa2b92f5f59f098c94b9d9a179e890bd30778bb",
    "bytes": 14288,
    "sha256": "8f157d25bc17ace77a1d6dd63bcc95c6f7befa21e2267e5b63df9c51e1593100"
  },
  {
    "path": "tools/current_runtime/main3908_performance_v1/README.md",
    "blob_sha": "45487600afccb445a40e5dcc394f9d996b3c9501",
    "bytes": 8290,
    "sha256": "eb886577881e34f9e0614c2b7e5afc1204334e7e2e48e46f67ada8f99f19c77a"
  },
  {
    "path": "tools/current_runtime/main3908_performance_v1/contract.json",
    "blob_sha": "fc2d8b35f4abd39a283be9559eed7a43a082f41f",
    "bytes": 37254,
    "sha256": "6b2d7152cbf1b9f990362a1ff4f4a4eed8fe616501508469d9bda1a47125369a"
  },
  {
    "path": ".github/workflows/hia-main3908-same-host-performance.yml",
    "blob_sha": "f651d9eb9160653508124435298dc562ae4eda4d",
    "bytes": 14078,
    "sha256": "5a971a464970dc747261c93a104a2a2208de10e9bb96226360f33188051a3006"
  }
];

function reviewMain3908PerformanceInterfaces(subject,U){
"use strict";
const checks=[];
function need(ok,scope,predicate,evidence){if(!ok)throw Error("performance interface peer: "+scope+": "+predicate);checks.push({ordinal:checks.length,scope,predicate,evidence:evidence??null});}
function canonical(v){if(v===null||typeof v!=="object")return JSON.stringify(v);if(Array.isArray(v))return "["+v.map(canonical).join(",")+"]";return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";}
function eq(a,b){return canonical(a)===canonical(b);}
function has(source,words,scope){for(const word of words)need(source.includes(word),scope,word);}
function fn(source,name){const hits=[...source.matchAll(new RegExp("^def "+name+"\\(","gm"))];need(hits.length===1,"complete-function",name);const tail=source.slice(hits[0].index),end=/\n(?:def |class |if __name__)/.exec(tail);return end?tail.slice(0,end.index+1):tail;}
const ip={bytes:1360056,sha256:"f614806aa85a95a8044a2603c6c70e8b29d4fb3d6011b5e34fbfbed8ed6bc60c"};
need(eq(U.identity(subject.complete_assembly_input_raw),ip),"whole-input","immutable complete original-input container",ip);
const A=JSON.parse(subject.complete_assembly_input_raw),F=subject.complete_production_files,src=A.complete_original_component_sources;
need(eq(Object.keys(F).sort(),FIXED.map(x=>x.path).sort()),"whole-input","seven final files only");
for(const r of FIXED)need(eq(U.identity(F[r.path]),{bytes:r.bytes,sha256:r.sha256}),"whole-input",r.path,r);
const originalRead=[];
need(Object.keys(src).length===24,"whole-input","all twenty-four embedded original component sources");
for(const key of Object.keys(src).sort()){const r=src[key];need(eq(U.identity(r.complete_source),r.identity),"whole-input",key,r.identity);originalRead.push({key,path:r.path,publication:r.publication,blob_sha:r.original_blob,identity:r.identity,read_from_verified_whole_container:true});}
const n="tools/current_runtime/main3908_performance_v1/",M=F[n+"metrics.py"],R=F[n+"run.py"],E=F[n+"archive.py"],S=F[n+"check_source.py"],W=F[".github/workflows/hia-main3908-same-host-performance.yml"],C=JSON.parse(F[n+"contract.json"]);
need(C.namespace===n.slice(0,-1),"contract","independent performance namespace");
need(C.execution_enabled===false&&C.required_current_behavior_qualification===null,"activation","no measurement permission or fabricated actual prerequisite");
need(C.performance_measured===false&&C.native_executed===false&&C.application_executed===false,"activation","preparation has no actual result");
need(C.original_components_modified===false,"contract","original components unchanged");
need(eq(C.sampling,{samples_per_variant:1,warmup_runs:0,build_order:["main3884","main3908"],application_order:["main3908","main3884"]}),"sampling","one sample and opposite fixed phase orders");
need(eq(C.expected_populations,{cases:96,cycles:768,fields:226560,frames:75968,snapshots:18880}),"application","complete original48 on both images");
need(C.timing_scope.faster_conclusion===false&&C.timing_scope.statistical_significance_assessed===false&&C.timing_scope.isolated_HIA_call_cost_measured===false,"sampling","bounded descriptive observations only");
has(fn(src.current_common.complete_source,"environment"),["sys.flags.isolated","sys.flags.no_site","sys.flags.dont_write_bytecode","sys.version_info[:2] == (3, 12)","not sys.flags.optimize"],"original-interpreter");
for(const file of [R,E,S])has(file,["ROOT = HERE.parents[2]"],"source-owned-root");
const normal='("source", "linker-source", "toolchain", "streamed-a", "streamed-b", "linker-bind", "cold")';
has(R,["NORMAL = "+normal],"original-phases");
for(const name of ["main3884","main3908"]){
 const v=C.variants[name],p=name==="main3884"?"parent":"current",N=JSON.parse(A.complete_native_contracts[name]),P=JSON.parse(A.complete_application_contracts[name]);
 need(eq(U.identity(A.complete_native_contracts[name]),v.native_contract)&&eq(U.identity(A.complete_application_contracts[name]),v.application_contract),"contracts",name+" full original contract identities");
 need(eq(N.candidate,v.source)&&eq(N.candidate,P.source)&&eq(N.Owner_source,C.Owner_source)&&eq(P.Owner_source,C.Owner_source),"contracts",name+" exact source and Owner");
 need(eq(N.compiler,C.compiler)&&eq(N.linker,C.linker)&&eq(N.limits,C.native_limits)&&eq(N.source_partition_limits,C.source_partition_limits),"limits",name+" original toolchain and every native/source budget");
 need(eq(P.original_resource_limits,C.application_resource_limits)&&eq(P.combined_expected_populations.both_images,C.expected_populations),"limits",name+" all application resource/population predicates");
 need(eq(P.native_producer.contract,v.native_contract)&&P.native_producer.namespace===v.native_namespace,"entry",name+" application refers to its own actual native contract");
 need(N.units===v.units&&v.actual_build_children_expected===2*(v.units+1)&&v.actual_fresh_linker_children_expected===8,"population",name+" runtime/linker separation",{objects:v.units,runtime_children:2*(v.units+1),fresh_linker_children:8});
 has(src[p+"_run"].complete_source,["NORMAL = "+normal,"def execute(phase, root, base, upstream, contract):"],name+" native API");
 has(fn(src[p+"_app_controller"].complete_source,"main"),['for key in ("producer-root","gate-root","base","upstream","historical-root","output"):','p.add_argument("--contract-sha256",required=True)','HERE==producer/"'+v.application_namespace+'"','output==gate/"applications/step16x2" and not output.exists()','outer=G.context()'],name+" unchanged application API");
 has(src[p+"_admission"].complete_source,['registry["context"]==current_context','[r["phase"] for r in registry["phases"]]==list(R.NORMAL) and len(R.NORMAL)==7'],name+" pre-custody admission");
}
const binding=fn(R,"bind_variants"),call=fn(R,"run_application"),active=fn(R,"activation");
has(binding,['ROOT / ".toolchain/object-stream-baseline"','ROOT / ".toolchain/hepta"','ROOT / ".toolchain/step3884-historical-reference"','R.NORMAL == NORMAL and R.workflow_context() == context()','for path in ("original16/cases.json", "f32step16/cases.json", "f64step16/cases.json"):','external_calls=40265, accepted=False','external_calls=32732, accepted=True'],"complete original binding");
has(call,["--producer-root","--gate-root","--base","--upstream","--historical-root","--output","--contract-sha256",'return variant["application"].main()',"finally:\n        sys.argv = previous"],"same-process unchanged application CLI");
need(active.indexOf('contract["execution_enabled"] is True')<active.indexOf("inputs.read("),"activation","disabled gate before prerequisite access");
has(active,['q["status"] == "PASS_COMPLETE_ORIGINAL48_ACTUAL_RECEIPT"','q["complete_original_report_bytes_received"] is True','q["all_original_numeric_and_resource_predicates_passed"] is True','q["official_success_alone_used"] is False','q["runtime_image"] == row["runtime_image"]','{"original_application_report", "host_input",','"host_program", "host_result"}','body = inputs.read(C.relative(ROOT, item["path"]), item["identity"])'],"full actual qualification prerequisite");
for(const [key,count] of [["actual_total_native_case_processes",96],["actual_cycles",768],["actual_snapshots",18880],["actual_public_fields",226560],["actual_frames",75968]])has(active,['actual["'+key+'"] == '+count],"actual prerequisite census");
const vc=fn(R,"verify_cold"),va=fn(R,"verify_application");
has(vc,['cold["independently_produced_objects"] == 2 * units','cold["application_compiler_linker_children"] == 2 * (units + 1)','cold["separately_recorded_fresh_linker_children"] == 8','len(cold["complete_compared_files"]) == 4 + 2 * units','build["limits"] == variant["native"]["limits"]','len(build["processes"]) == units + 1','cold["actual_ELF_relocation_rows_independently_counted_here"] is True','cold["actual_ELF_relocation_rows_per_cold"] == 32732','cold["unchanged_strict_global_relocation_limit"] == 32768','cold["native"] == required_image','inputs.raw[images["a"]["path"]] == inputs.raw[images["b"]["path"]]','images["a"]["physical"]["stat"]["st_ino"]'],"complete cold verification");
has(va,['code == 0','actual["all_inputs_unchanged"] is True','actual["historical_reference_reexecuted"] is False','actual["Torch_executed"] is False','actual["old_image_qualification_inherited"] is False','values == tuple(expected[key] for key in COUNT_KEYS)','actual["images"][side]["identity"] == cold["native"]'],"complete application verification");
const doc=A.complete_CPython_resource_documentation;
need(eq(U.identity(doc.complete_source),doc.identity)&&doc.ref==="v3.12.3"&&doc.path==="Doc/library/resource.rst","primary-doc","complete CPython3.12.3 resource documentation",doc.identity);
has(doc.complete_source,["which have been terminated and waited for.","which is the sum of resources used by all threads in the process."],"resource semantics");
has(fn(M,"snapshot"),["time.monotonic_ns()","usage(resource.RUSAGE_SELF)","usage(resource.RUSAGE_CHILDREN)","monotonic_ns=str(wall)","threading.active_count() == 1"],"actual endpoint APIs");
has(fn(M,"delta"),['str(int(point["monotonic_ns"])) == point["monotonic_ns"]','elapsed = int(after["monotonic_ns"]) - int(before["monotonic_ns"])','wall_nanoseconds=str(elapsed)','need(elapsed >= 0','math.isfinite(left) and math.isfinite(right)','0 <= left <= right','for who in ("self", "waited_children"):','current["cpu_seconds"] = current["ru_utime"] + current["ru_stime"]','result["self"]["cpu_seconds"] + result["waited_children"]["cpu_seconds"]','"cumulative OS high-water counters; not a per-sample peak or delta"'],"lossless endpoint and separate CPU definitions");
has(fn(M,"describe_pair"),['baseline["accepted"] is True and candidate["accepted"] is True','candidate_over_baseline=None if left == 0 else right/left','fixed_order_is_a_possible_confounder=True','statistical_significance_assessed=False','faster_conclusion=False','isolated_HIA_call_cost_measured=False'],"descriptive ratios only");

const observe=fn(R,"observe"),execute=fn(R,"execute");
for(const field of ["complete_failure","measurement_failure","verification_failure"])has(observe,['row["'+field+'"] = traceback.format_exc()'],"separate complete failure channel");
need(observe.indexOf('row["raw_before"] = metrics.snapshot()')<observe.indexOf("value = action()")&&observe.indexOf("value = action()")<observe.indexOf('row["raw_after"] = metrics.snapshot()'),"measurement","original action lies between complete endpoints");
need(observe.indexOf('row["verification"] = verify(value)')<observe.indexOf('row["accepted"] = True'),"failure","full original verification precedes acceptance");
has(observe,['if row["action_returned"] and row["measurement_failure"] is None:'],"failure retains refusal");
need(execute.indexOf('report["activation"] = activation(inputs, contract)')<execute.indexOf("variants = bind_variants("),"activation","prerequisite before original native/application entry");
has(execute,['for phase in NORMAL[:-1]:','inputs.raw[left] == inputs.raw[right]','lambda: variant["run"].execute("cold", target, base, upstream, variant["native"])','lambda: run_application(variant, target, base, upstream, historical)','len(report["observations"]) == 4','all(row["accepted"] for row in report["observations"])','variant["run"].execute("custody", target, base, upstream, variant["native"])','report["complete_unchanged_bound_inputs"] = inputs.finish()','and report["complete_failure"] is None and not report["cleanup_failures"]','interpretation="Pinned original component source; this is not the executing workflow."'],"exact pipeline and final custody");
const archive=fn(E,"main"),ow=src.window_archive.complete_source;
for(const key of ["base","root","output","contract-sha256","transport-contract-sha256"])has(ow,['parser.add_argument("--'+key+'"'],"actual original archive CLI");
has(archive,['component.main()',"finally:\n        sys.argv = previous",'archive["independent_every_payload_readback"] is True','archive["all_original_payloads_unchanged"] is True','archive["earlier_failure_conclusions_changed"] is False','C.read(root / "run.json") == (observed, physical)','C.save(output / "performance-scope.json", receipt)'],"entire archive and failure custody");
need(C.archive_component.window_encoded_character_cap===4194304&&C.archive_component.whole_file_bytes===16777216&&C.archive_component.whole_selected_bytes===67108864&&C.archive_component.raw_stream_bytes===1048576,"archive","original4MiB/16MiB/64MiB/1MiB boundaries");
need(C.archive_component.old_global_cap_changed===false&&C.archive_component.old_global_cap_refusal_reclassified===false,"archive","no global refusal reclassification");
const measurement=W.slice(W.indexOf("\n  measurement:\n"));
has(W,['  contents: "read"',"  cancel-in-progress: false"],"workflow permissions");
has(measurement,['    needs: "source"\n    if: "false"',"ulimit -s 8192","    timeout-minutes: 360"],"disabled original bounded measurement");
need((W.match(/python3\.12 -I -S -B/g)||[]).length===7,"workflow","all seven Python invocations isolated");
for(const pin of [C.baseline_commit,C.upstream_commit,C.historical_reference_commit])has(measurement,['ref: "'+pin+'"'],"fixed historical checkout");
has(W,["run.py --base","archive.py --base","check_source.py --output",'if: "always() && steps.upload.outcome == \'failure\'"'],"real CLI and upload-only retry");
need((W.match(/if: "always\(\)"/g)||[]).length===4,"workflow","source evidence, archive, upload and artifact finalization always");
const pinMaps=[...W.matchAll(/          pins = (\{[\s\S]*?\n          \})/g)].map(x=>JSON.parse(x[1]));
need(pinMaps.length===2&&eq(pinMaps[0],pinMaps[1]),"workflow","equal complete source/measurement pin maps");
need(Object.keys(pinMaps[0]).length===6,"workflow","all six non-workflow production sources pinned");
for(const [path,pin] of Object.entries(pinMaps[0]))need(eq(U.identity(F[path]),pin),"workflow",path,pin);
const ctl=fn(S,"controls"),sm=fn(S,"main");
has(sm,['compile(body, str(path), "exec", dont_inherit=True, optimize=0)','report["finite_controls"] = controls(M, R, contract)'],"source-only compile and bounded protocol controls");
has(ctl,["class FakeMetrics:","class NoRead:","original_native_executed=False, original_application_executed=False"],"explicit non-native controls");
need(!ctl.includes("run_application(")&&!ctl.includes('.execute("cold"'),"source-only","controls do not call native/application entries");
return {schema:"heptatorch.main3908.performance.independent-interface-peer.v1",status:"PASS_FINITE_SOURCE_INTERFACE_REVIEW_ONLY",
check_count:checks.length,complete_checks:checks,confirmed_production_blockers:[],
complete_input_identity:ip,complete_production_roster:FIXED,complete_embedded_original_source_read_roster:originalRead,
production_modified:false,Python_executed:false,native_executed:false,application_executed:false,archive_executed:false,performance_measured:false,actual_receipt_received:false,author_protocol_controls_reexecuted:false,
findings:[
"The final seven files call both unchanged original controllers in the same producer workspace. All seven normal build phases precede each application and original custody stays last.",
"Runtime children remain 128 for 63 baseline objects and 130 for 64 candidate objects. Each pipeline separately builds 8 linker children before the timed cold phase.",
"Wall time retains canonical decimal monotonic nanoseconds. CPU retains observer and terminated, waited children separately, plus an explicit sum. Original child rows receive no invented per-child CPU.",
"One sample per variant, zero warmups and opposite fixed phase orders permit descriptive ratios only. Shared caches and other host work remain possible confounders; maxrss is a cumulative high-water endpoint.",
"Action, measurement and verification errors remain distinct. Final custody/input reread failures prevent success. Always archive/upload preserve attempted output and the original global export refusals.",
"Contract and measurement job are both disabled. A complete original 96-case report and independent host input/program/result under whole-file pins are required before future activation; official success alone is insufficient."
],limits_of_review:[
"Finite source/API review only. No Python compilation, OS counter sampling, native/application process, archive or workflow was executed here.",
"No future actual qualification receipt was available or substituted. The old workflow source is explicitly distinct from the executing performance workflow.",
"No prior author control suite, generic controls or whole HIA source replay was repeated."
]};
}
