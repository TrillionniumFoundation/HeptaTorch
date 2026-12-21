async function reviewMse3991SourceInterfaces(U,Git,input,readSourceRaw,capture){
"use strict";
const result={schema:"heptatorch.mse3991.finite-source-interface-peer.v1",status:"STARTED_SOURCE_ONLY",
scope:"whole Python SOURCE and declared metadata interfaces; no execution of Python, HIA or the source graph",
complete_input_reads:[],checks:[],complete_function_cuts:[],findings:[],confirmed_blockers:[],
actual_CPython:false,Python_compile:false,actual_native:false,actual_Torch:false,
whole64_graph_replayed:false,SSA_replayed:false,physical_plan_parts_read:false,refs_written:false};
const raw={}; const values={};
const canonical=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(canonical).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";
const equal=(a,b)=>canonical(a)===canonical(b);
const ident=s=>({blob_sha:Git(s,U),...U.identity(s)});
const pin=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
const check=(ok,label)=>{result.checks.push({label,passed:!!ok});if(!ok)throw new Error("Finite SOURCE assertion: "+label);};
function cut(role,name,keep=false){
 const text=raw[role], re=new RegExp("^def "+name+"\\(","gm"),matches=[...text.matchAll(re)];
 check(matches.length===1,"one complete top-level function "+role+"."+name);
 const begin=matches[0].index,tail=text.slice(begin),endMatch=/\n(?:def |if __name__)/.exec(tail);
 const end=endMatch?begin+endMatch.index+1:text.length,body=text.slice(begin,end);
 if(keep)result.complete_function_cuts.push({role,name,source:input.inputs[role],start:begin,end_exclusive:end,identity:ident(body),complete_raw:body});
 return body;
}
function ordered(body,tokens,label){let at=-1;for(const token of tokens){const next=body.indexOf(token,at+1);check(next>at,label+" :: "+token);at=next;}}
function pathPins(value,role,out){if(!value||typeof value!=="object")return;
 if(typeof value.path==="string"&&typeof value.sha256==="string"&&typeof value.bytes==="number")out.push({role,path:value.path,identity:{bytes:value.bytes,sha256:value.sha256},...(value.blob_sha?{blob_sha:value.blob_sha}:{})});
 for(const [k,v] of Object.entries(value))if(v&&typeof v==="object")pathPins(v,role+"."+k,out);}
try{
 check(input.schema==="heptatorch.mse3991.finite-source-peer-input.v1","exact finite input schema");
 for(const [role,p]of Object.entries(input.inputs)){
  check(p.blob_sha!=="f2590ef1403e28a1f97aefae860924d0046a3e45","fenced object excluded "+role);
  const text=await readSourceRaw(p,role);
  check(typeof text==="string"&&equal(ident(text),pin(p)),"whole EOF/SHA/Git "+role);
  raw[role]=text;result.complete_input_reads.push({role,pin:p});
  if(role.endsWith("contract")||["input_map","production_roster","reconstruction","source_interface","plan_manifest","manifest"].includes(role))values[role]=JSON.parse(text);
 }
 const M=values.input_map,R=values.production_roster,C=values.contract,N=values.native_contract,
       P=values.parent_contract,A=values.ancestor_contract,D=values.reconstruction,
       I=values.source_interface,S=values.plan_manifest,F=values.manifest,W=raw.workflow;
 check(R.production_count===32&&R.complete_production.length===32&&new Set(R.complete_production.map(x=>x.path)).size===32,"32 exact new production paths");
 check(R.all_paths_new===true&&R.complete_production.every(x=>x.before===null),"new namespace; no replacement of current parents");
 const roster=new Map(R.complete_production.map(p=>[p.path,p]));
 for(const role of ["checker","contract","lineage","lineage_controls","native_contract","common","prepare","build","consumer","workflow","typed_calls","reconstruction","plan_manifest","manifest"]){
  const p=input.inputs[role];check(equal(pin(roster.get(p.path)||{}),pin(p)),"complete production roster join "+role);
 }
 for(const [a,b,label]of [[M.source_contract,input.inputs.contract,"map contract"],[M.source_checker,input.inputs.checker,"map checker"],
 [M.lineage,input.inputs.lineage,"map lineage"],[M.SOURCE_workflow,input.inputs.workflow,"map workflow"],
 [N.source_contract,input.inputs.contract,"native contract to SOURCE contract"],[N.source_checker,input.inputs.checker,"native contract to checker"],
 [C.typed_calls,input.inputs.typed_calls,"typed-call source"],[C.original_builder,input.inputs.builder,"original builder"],
 [C.immediate_parent_checker,input.inputs.parent_checker,"immutable parent checker"],[C.immediate_parent_contract,input.inputs.parent_contract,"immutable parent contract"],
 [P.immediate_parent_checker,input.inputs.ancestor_checker,"immutable ancestor checker"],[P.immediate_parent_contract,input.inputs.ancestor_contract,"immutable ancestor contract"],
 [C.source_interface,input.inputs.source_interface,"source interface"],[C.aggregate_reconstruction,input.inputs.reconstruction,"strict reconstruction"],
 [C.complete_plan_manifest,input.inputs.plan_manifest,"physical plan manifest"]]){
  check(equal(pin(a),pin(b)),label+" full identity");
 }
 check(C.native_execution_enabled===false&&C.native_image===null&&N.native_execution_enabled===false&&N.actual_source_qualification===null&&N.native_qualification===null&&N.actual_native_image===null,"no native qualification in immutable templates");
 check(equal(C.source,N.candidate_source)&&equal(C.source,{bytes:I.source.bytes,sha256:I.source.sha256}),"complete current source identity across public map/consumers");
 check(equal(C.complete_source_identity,I.source)&&equal(D.source,I.source),"logical full source identity remains exact");
 check(equal(C.complete_counts,M.complete_counts)&&equal(C.qualification_only_counts,M.qualification_only_counts),"separate main and probe declared populations");
 check(C.complete_counts.core_functions===3991&&C.complete_counts.native_definitions===4019&&C.complete_counts.global_exports===4002&&C.complete_counts.all_calls===44969&&C.complete_counts.external_calls===32313,"current declared main counts");
 check(C.qualification_only_counts.native_definitions===4020&&C.qualification_only_counts.global_exports===4003&&C.qualification_only_counts.all_calls===44977&&C.qualification_only_counts.external_calls===32320,"current declared probe counts");
 check(C.limits.strict_external_calls===32768&&N.strict_external_call_limit===32768&&C.limits.stack_path_bytes===8384512&&C.limits.stack_bytes===8388608&&C.limits.stack_reserve_bytes===4096,"unchanged hard external-call and stack limits");
 check(C.complete_units.length===64&&equal(C.complete_units,D.complete_units)&&equal(C.complete_units,I.complete_units),"64 complete physical unit pins agree without reading their bodies");
 check(new Set(C.complete_units.map(x=>x.name)).size===64&&new Set(C.complete_units.map(x=>x.path)).size===64,"unique complete physical unit names and paths");
 check(equal(C.complete_units.map(x=>x.name),F.units.map(x=>x.name)),"materializer and manifest exact unit order");
 check(I.complete_topological_function_order.length===3991&&new Set(I.complete_topological_function_order).size===3991,"declared reconstruction order contains each current function once");
 check(D.storage==="exact-core-bodies-from-complete64-units"&&D.fixed_header==="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"&&D.core_function_order_field==="whole_current_aggregate_definition_order"&&D.core_functions===3991,"strict unit reconstruction mode/header/order");
 check(equal(D.excluded_support_units,["rng03","owners"])&&D.logical_aggregate_GET_permitted===false&&D.logical_aggregate_blob_created===false&&D.any_stream_decoder_called===false,"no logical aggregate read or decoder fallback");
 check(equal(pin(D.plan_manifest),pin(input.inputs.plan_manifest))&&equal(D.plan,S.whole)&&equal(D.plan,C.complete_plan_identity),"exact logical plan identity through its physical manifest");
 check(S.complete_ordered_parts.length===7&&S.physical_part_max_bytes===675000&&S.logical_aggregate_GET_permitted===false&&S.logical_aggregate_blob_created===false,"seven bounded plan parts; no logical GET");
 let offset=0;
 for(const [n,p]of S.complete_ordered_parts.entries()){
  check(p.ordinal===n&&p.start===offset&&p.end_exclusive===offset+p.bytes&&p.bytes>0&&p.bytes<=675000,"plan metadata offset/length "+n);
  check(equal(pin(roster.get(p.path)||{}),pin(p)),"plan physical path in exact production roster "+n);offset=p.end_exclusive;
 }
 check(offset===S.whole.bytes&&S.logical_path===C.complete_plan_logical_path&&S.logical_path===D.plan_logical_path,"complete plan EOF and same logical path");
 check(C.complete_inverse_layers.current_to3963.replacements===6&&C.complete_inverse_layers.current_to3963.additions===28&&C.complete_inverse_layers.current_to3963.unchanged_body_moves===1&&C.complete_inverse_layers.current_to3963.exact_edits===8,"new inverse declarations preserve six replacements/28 additions/one move");
 check(C.complete_inverse_layers.original3963_to3960_and3940_checker_unchanged===true,"original two inverse layers retained");
 check(equal(pin(C.parent3963_binding.parent_checker),pin(input.inputs.parent_checker))&&equal(pin(C.parent3963_binding.parent_contract),pin(input.inputs.parent_contract))&&equal(C.parent3963_binding.current_units,C.complete_units),"immediate parent binding and all current physical inputs");
 check(N.regression_population.native_cases_per_cold_image===55&&N.regression_population.cold_images===2&&N.regression_population.pinned_reference_cases===41&&N.regression_population.complete_cross_execution_comparisons===82&&N.regression_population.state_copy_cases===50&&N.regression_population.AD_lifetime_cases===5,"original 55x2/41/82 numerical and lifetime obligations declared unchanged");
 check(Object.keys(N.local_inputs).length===14,"all fourteen native local dependency entries retained");
 for(const [name,p]of Object.entries(N.local_inputs)){
  const full=input.inputs.native_contract.path.replace(/contract\.json$/,name);
  check(equal(pin(roster.get(full)||{}),pin(p)),"native local dependency full pin "+name);
 }
 const declared=[];
 for(const role of ["contract","native_contract","parent_contract","ancestor_contract","reconstruction","source_interface","plan_manifest"])pathPins(values[role],role,declared);
 const directories=["tools/","reports/","tests/","continuation/","compatibility/","validation/","heptatorch/"];
 check(declared.every(p=>directories.some(x=>p.path.startsWith(x))),"all declared current/parent/ancestor dependency paths are included in the broad checkout");
 for(const dir of directories)check(W.includes("            /"+dir+"\n"),"workflow includes declared source prefix "+dir);
 result.declared_checkout_paths=[...new Set(declared.map(x=>x.path))].sort();
 result.declared_checkout_path_occurrences=declared.length;
 check((W.match(/^      - name:/gm)||[]).length===3,"exact three workflow steps");
 check(W.includes("ref: \${{ github.sha }}")&&W.includes("sparse-checkout-cone-mode: false")&&W.includes("cancel-in-progress: false"),"exact checkout head and non-cone semantics");
 check(W.includes("runs-on: ubuntu-24.04")&&W.includes("timeout-minutes: 15"),"explicit official runner and source timeout");
 for(const role of ["contract","checker","native_contract","consumer"]){const p=input.inputs[role];check(W.includes(p.sha256+"  "+p.path),"workflow SHA256 preflight "+role);}
 ordered(W,["set -euo pipefail","python3.12 -I -S -B "+input.inputs.consumer.path,"--contract-sha256 "+input.inputs.native_contract.sha256,
 "--output build/unified3991-source/consumer","python3.12 -I -S -B "+input.inputs.checker.path,"--output build/unified3991-source/current",
 "if: always()","path: build/unified3991-source/"],"SOURCE workflow command/complete-report ordering");
 check(!/python3\.12[^\n]*(?:prepare|build|run)\.py/.test(W),"three-step SOURCE workflow invokes no native entry");
 const runblock=W.slice(W.indexOf("        run: |\n")+15,W.indexOf("      - name: Preserve"));
 const runtext=runblock.split("\n").map(x=>x.startsWith("          ")?x.slice(10):x).join("\n");
 check(runtext.length<21000,"actual run scalar below GitHub 21000-character bound");
 result.workflow_run_characters=runtext.length;
 const exec=cut("lineage","execute_parent",true);
 ordered(exec,["validate_inverse_proof(","whole(parent_context[\"raw\"]","whole(bind(PARENT_CHECKER)","directory.mkdir","status=\"ENTERED_ONCE\"","returned = original.run(directory)",
 "attempt[\"complete_original_return\"] = returned","raw = stable_report(directory / \"source-report.json\")","attempt[\"complete_report_identity\"] = identity(raw)",
 "report = original.decode(raw)","attempt[\"complete_report\"] = report","need(returned is None and canonical","original.validate_two_layer_source_report(report, parent)",
 "for name, row in report[\"complete_inputs\"].items()","actual = bind(dict(path=name, **row[\"identity\"]))","info = relative(name).lstat()"],"actual parent None/report/preflight/input propagation sequence");
 check((exec.match(/original\.run\(directory\)/g)||[]).length===1&&exec.includes("report_capture_secondary")&&exec.includes("complete_original_failure_report_utf8"),"single parent call and original failure/secondary retention");
 const validate=cut("lineage","validate_three_layer_source_report",true);
 for(const token of ["original.validate_two_layer_source_report(prior[\"complete_report\"], parent)","prior[\"complete_original_return\"] is None","value[\"complete_inputs_after\"] == value[\"complete_inputs\"]","value[\"actual_native_qualification\"] == \"HOLD\"","\"actual_current_native\"","\"old_image_qualification_transferred\""])check(validate.includes(token),"three-layer validator retains "+token);
 const deps=cut("checker","report_dependencies",true);
 ordered(deps,["validate_contract(C)","C[\"lineage\"]","C[\"immediate_parent_checker\"]","C[\"immediate_parent_contract\"]","original.validate_contract(parent)","L.validate_binding("],"complete report dependencies");
 const valid=cut("checker","validate_complete_source_report",true);
 check(valid.includes("L.validate_three_layer_source_report")&&valid.includes('"complete_failure" not in value')&&valid.includes("len(value[\"complete_typed_calls\"]) == 4019")&&valid.includes('original_functions_bound"] == 35'),"new validator delegates old report and enforces current count/35 originals");
 check(raw.typed_calls.includes('need(len(done) == 4019, "all3991+18+10 complete scoped functions")'),"actual scoped typed-call helper uses 4019, matching current caller");
 for(const role of ["checker","parent_checker","ancestor_checker"]){
  const body=cut(role,"run");
  check(body.includes("finally:")&&body.includes('(output / "source-report.json").open("xb")')&&body.includes("os.fsync(stream.fileno())")&&body.includes("complete source report readback"),"whole "+role+" writes finally report with full readback");
 }
 const old=cut("parent_checker","execute_original_parent_source",true);
 check(old.includes("original.run(directory)")&&old.includes("source-report.json"),"unchanged parent retains original3960 run and saved report path");
 const prepare=cut("prepare","prepare",true);
 ordered(prepare,["checker.run(checked)",'inputs.bind(checked / "source-report.json")',"report = C.decode(report_raw)","checker.validate_complete_source_report","checker.read_saved_parts","checker.reconstruct_current_aggregate","B.check_sources"],"real prepare uses saved report and unchanged materializer");
 check(prepare.includes('complete_parent3963_source_report=report["complete_parent3963_source"]["complete_report_identity"]')&&prepare.includes("all_three_source_inverse_layers_completed=True"),"prepare preserves exact parent field and full inverse declaration");
 const admission=cut("build","source_admission",true);
 ordered(admission,['spec["native_execution_enabled"] is True','q = spec["actual_source_qualification"]',"source_checker.validate_contract","source_checker.validate_complete_source_report","source_checker.compare_complete_source_reports","prepared = C.decode","facts = C.decode"],"native admission strict qualification/report/materialization ordering");
 for(const token of ['"whole_parent3960_and3940_SOURCE_reports_compared"','"excluded_only_per_run_physical_fields_and_derived_report_identities"','"old_image_qualification_transferred"','facts == current["complete_main_source_graph"]'])check(admission.includes(token),"future native admission retains "+token);
 const compare=cut("lineage","compare_complete_source_reports",true);
 check((compare.match(/validate_three_layer_source_report\(/g)||[]).length===2&&compare.includes('a, b = left["complete_parent3963_source"], right["complete_parent3963_source"]')&&compare.includes('a, b = a["complete_parent3960_source"], b["complete_parent3960_source"]')&&compare.includes('compare_report_inputs(a, b, "original3960-report")')&&compare.includes("HOLD"),"whole report comparator validates both ancestors then compares every report layer explicitly and keeps native HOLD");
 const consumer=cut("consumer","run");
 check(consumer.includes("ast.parse(raw,filename=name)")&&consumer.includes("compile(tree,name,")&&consumer.includes("checker.report_dependencies(source,bind)")&&consumer.includes("finally:")&&consumer.includes('C.write(output/"consumer-source-report.json",report)'),"real consumer compiles full local source and writes complete failure report");
 check(raw.common.includes("ROOT = HERE.parents[2]")&&raw.checker.includes("ROOT = Path(__file__).resolve().parents[3]"),"repository roots derived at exact directory depth");
 check(raw.build.includes(input.inputs.common.sha256)&&raw.prepare.includes(input.inputs.common.sha256)&&raw.consumer.includes(input.inputs.common.sha256),"all selected native entrypoints bind the actual common source");
 result.findings=[
 {id:"parent-report",conclusion:"No confirmed blocker: actual parent run is called once, its None return is retained, and its finally-written complete report is read and validated before success; errors retain primary and secondary evidence."},
 {id:"ancestry",conclusion:"No confirmed blocker: current inverse precedes the original3963 checker, which retains original3960 and3940 validation and complete report propagation."},
 {id:"storage-path",conclusion:"Declared seven-part plan and64-unit reconstruction identities and checkout prefixes are consistent. This is a metadata/interface review; no whole plan or unit bodies were replayed here."},
 {id:"consumer",conclusion:"New typed-call count4019 matches the new caller. Prepare and build consume the new report schema while preserving the parent3963 field and strict native qualification predicates."},
 {id:"workflow",conclusion:"Three actual workflow steps preserve exact HEAD checkout, hash preflight, isolated CPython commands, fresh output directories and always-upload failure evidence. No native command is invoked in this SOURCE workflow."},
 {id:"qualification",conclusion:"No patch is required by this finite review. Actual CPython/CI parsing, full graph execution, compiler, native, Torch and numerical qualification remain outside this peer."}
 ];
 result.status="PASS_FINITE_SOURCE_INTERFACE_REVIEW_NO_CONFIRMED_BLOCKER";
}catch(primary){result.status="FAIL_FINITE_SOURCE_PEER";result.complete_primary_failure={name:primary?.name,message:primary?.message,stack:primary?.stack};}
result.check_count=result.checks.length;result.full_source_callback_count=result.complete_input_reads.length;
result.full_source_callback_bytes=result.complete_input_reads.reduce((n,r)=>n+r.pin.bytes,0);
capture(result);return result;
}