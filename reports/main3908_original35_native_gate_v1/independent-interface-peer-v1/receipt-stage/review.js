function reviewOriginal35ReceiptInterfaces(input,U,gitBlob){
 "use strict";
 const checks=[],rows=[];
 const id=raw=>U.identity(raw);
 const stable=x=>Array.isArray(x)?x.map(stable):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,stable(x[k])])):x;
 const same=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b));
 function need(ok,label,observed){const row={label,passed:!!ok,observed};checks.push(row);if(!ok){const e=new Error("original35 independent receipt peer: "+label);e.complete_failure={checks,read_roster:rows};throw e;}}
 need(input.schema==="heptatorch.main3908.original35.receipt-interface-peer-complete-input.v1","exact complete peer input schema",input.schema);
 const source={};
 for(const entry of input.complete_inputs){
  need(typeof entry.role==="string"&&!Object.prototype.hasOwnProperty.call(source,entry.role),"unique complete input role",entry.role);
  need(typeof entry.raw==="string","whole raw original/source is a string",entry.role);
  const observed={blob_sha:gitBlob(entry.raw),...id(entry.raw)};
  need(same(observed,entry.pin),"complete immutable identity "+entry.role,observed);
  source[entry.role]=entry.raw;rows.push({role:entry.role,...observed});
 }
 const expectedRoles=["new_source_receipts","activation_generator","activation_input","activation_pending","original_Generator_common","original402_checker","original402_contract","Generator64_complete_semantics"];
 need(same(Object.keys(source).sort(),expectedRoles.slice().sort()),"exact eight complete sources/results",Object.keys(source));
 const r=source.new_source_receipts,c=source.original402_checker,g=source.original_Generator_common,a=source.activation_generator;
 const P=JSON.parse(source.original402_contract),A=JSON.parse(source.activation_input),S=JSON.parse(source.Generator64_complete_semantics),pending=JSON.parse(source.activation_pending);
 const phrase=(s,text,label,count=1)=>{let n=0,at=-1;while((at=s.indexOf(text,at+1))>=0)n++;need(n===count,label,{exact_text:text,occurrences:n,expected:count});};
 const body=(s,name,next)=>{const start=s.indexOf("\ndef "+name+"(");const end=next?s.indexOf("\ndef "+next+"(",start+1):s.length;need(start>=0&&end>start,"full named source function "+name,{start,end});return s.slice(start,end);};
 const original=body(r,"admit_original402","admit_Generator64"),generator=body(r,"admit_Generator64"),originalGate=body(g,"actual_source_gate");
 const groups=JSON.parse("["+r.match(/^GROUPS = \(([\s\S]*?)\)\n/m)[1]+"]");
 const counts=JSON.parse("["+r.match(/^COUNTS = \(([\s\S]*?)\)\n/m)[1]+"]");
 need(same(groups,P.original_groups)&&groups.length===35&&new Set(groups).size===35,"all original35 groups remain ordered and distinct",groups);
 need(same(Object.fromEntries(groups.map((name,i)=>[name,counts[i]])),P.original_comparisons),"every original numerical population is unchanged",Object.fromEntries(groups.map((name,i)=>[name,counts[i]])));
 need(counts.length===35&&counts.reduce((a,b)=>a+b,0)===16365&&P.original_comparison_total===16365,"all original group comparisons sum to16365",{count:counts.length,total:counts.reduce((a,b)=>a+b,0)});
 need(P.separate_F64_view_comparisons===1124&&P.separate_F64_view_native_sessions===1175,"separate F64 retains1124 comparisons and1175 sessions",{comparisons:P.separate_F64_view_comparisons,sessions:P.separate_F64_view_native_sessions});
 const files={...P.original_files,...P.package_files};
 need(Object.keys(P.original_files).length===285&&Object.keys(P.package_files).length===117&&Object.keys(files).length===402,"frozen source manifest is285 original plus117 package without collisions",{original:Object.keys(P.original_files).length,package:Object.keys(P.package_files).length,total:Object.keys(files).length});
 need(Object.values(files).reduce((n,p)=>n+p.bytes,0)===39991408,"complete frozen402 source bytes",Object.values(files).reduce((n,p)=>n+p.bytes,0));
 const contractPath="tests/main3908_original35_candidate_v1/coordinator-contract.json",genPath="tools/current_runtime/main3908_generator131_v1/contract.json";
 need(!Object.prototype.hasOwnProperty.call(files,contractPath),"separate contract is not falsely inside the402 manifest",contractPath);
 need(new Set([...Object.keys(files),contractPath]).size===403,"actual403 checkout source paths include separate contract",403);
 need(A.complete_parent_coordinator_contract===source.original402_contract,"activation parent manifest is entire original frozen source",id(source.original402_contract));
 need(same(files[genPath],{blob_sha:gitBlob(A.complete_parent_generator_contract),...id(A.complete_parent_generator_contract)}),"the only proposed402-row replacement is the complete existing Generator contract",files[genPath]);
 for(const [text,label] of [
  ['q["source_publication"] == "31e2b01c57b1965f75beb2e89fbe2c5c35129cee"',"original402 source publication fixed"],
  ['q["run"] == 50580806652 and q["job"] == 156073327693 and q["attempt"] == 1',"original402 actual tuple fixed"],
  ['q["schema"] == SCHEMA and q["native_qualified"] is False',"source-only qualification cannot claim native"],
  ['run["workflow_id"] == q["workflow"]',"same complete workflow ID joined"],
  ['run["head_sha"] == q["source_publication"] and run["path"] == SOURCE_WORKFLOW',"whole official source/head/path joined"],
  ['run["status"] == "completed" and run["conclusion"] == "success"',"official terminal success required"],
  ['job["run_id"] == q["run"] and job["run_attempt"] == q["attempt"]',"job run and attempt joined"],
  ['job["head_sha"] == q["source_publication"]',"job source joined"],
  ['set(q["official_files"]) == {"run", "jobs", "artifacts", "whole_log"}',"all four original official roles required"],
  ['report_raw = original_parts(repository, q["complete_report"], inputs, 1048576)',"actual whole report retains the oneMiB producer bound"],
  ['len(exported) == 1 and canonical(exported[0]) == canonical(report)',"single complete original log payload and report exact-value join"],
  ['set(custody["complete_files"]) == set(expected)',"complete402 source population no missing paths"],
  ['set(compiled) == {path for path in expected if path.endswith(".py")}',"all and only complete Python inputs have compilation records"],
  ['set(value) == {"identity", "co_filename", "complete_compilation", "executed_by_compile"}',"complete compilation record fields"],
  ['value["co_filename"] == absolute and value["complete_compilation"] is True',"compilation path and complete-body association"],
  ['value["executed_by_compile"] is False',"compile-only does not run original program"],
  ['all_inputs[original_repository + "/" + NS + "/coordinator-contract.json"] == custody["contract"]',"separate403rd contract input is rechecked"],
  ['set(rechecks) == set(all_inputs)',"all actually bound source inputs rechecked"],
  ['{"process_starts", "Torch_imports", "network_connections", "FFI_calls"}',"exact four source audit counters"],
  ['all(type(value) is int and value == 0 for value in audit.values())',"all four counters integerzero"],
  ['"current_activation_same_bytes_claimed":False',"old receipt does not claim updated activation bytes"],
  ['"native_qualified":False, "numeric_qualified":False',"return keeps actual native and numerical qualification false"]
 ])phrase(original,text,label);
 for(const [text,label] of [
  ['sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)',"original actual checker enforces CPython3.12"],
  ['sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode',"original actual checker enforces isolated no-site no-bytecode"],
  ['and not sys.flags.optimize and __debug__',"original assertions remain enabled"],
  ['AUDIT = {"process_starts": 0, "Torch_imports": 0, "network_connections": 0, "FFI_calls": 0}',"consumer audit names are original producer names"],
  ['report["compiled_complete_sources"] = compiled',"compiled source map is actual producer output"],
  ['report["all_input_rechecks"] = inputs.recheck()',"input recheck map is actual producer output"],
  ['report["complete_inputs"] = inputs.rows',"complete input map is actual producer output"],
  ['need(len(raw) <= 1048576, "one unchanged one-MiB complete inline source report")',"producer's original inline oneMiB limit unchanged"],
  ['"MAIN3908_ORIGINAL35_COMPLETE_SOURCE_REPORT "',"producer exact report marker"]
 ])phrase(c,text,label);
 for(const [text,label] of [
  ['parse_constant=invalid',"nonfinite constants rejected by exact Python JSON decoder"],
  ['need(key not in result, "duplicate JSON key")',"duplicate JSON object keys rejected"],
  ['all(type(value[key]) is int for key in FIELDS)',"physical integers retain Python exactinteger semantics"],
  ['value["st_nlink"] == 1 and stat.S_ISREG(value["st_mode"])',"source regular-file and unique-link custody retained"],
  ['and part["byte_offset"] == len(output)',"stored parts contiguous by actualbyteoffset"],
  ['inputs, 900000)',"each stored originalpart retains900k bound"],
  ['need(identity(raw) == expected, "complete part reconstruction SHA and length")',"whole report SHA and EOF after storage assembly"]
 ])phrase(r,text,label);
 const beforefields=c.match(/^FIELDS = (.+)$/m)[1],afterfields=r.match(/^FIELDS = (.+)$/m)[1];
 need(beforefields===afterfields,"all seven physical fields match original producer exactly",beforefields);
 need(same({schema:S.schema,status:S.status,source:S.source_publication,run:S.original_run,job:S.original_job,workflow:S.workflow,attempt:S.attempt},{schema:"heptatorch.main3908.generator64.actual-independent-source-semantics.v1",status:"PASS_COMPLETE_ACTUAL_CPYTHON_GENERATOR64_SOURCE_SEMANTICS_ONLY",source:"f47a10a14a56d94739ee0e7d3570b08c2a1d01bf",run:50569940649,job:156039285540,workflow:460951084,attempt:1}),"new reader selects actual complete published Generator64 result and official tuple",{schema:S.schema,status:S.status,source:S.source_publication,run:S.original_run,job:S.original_job,workflow:S.workflow,attempt:S.attempt});
 need(same(id(source.Generator64_complete_semantics),{bytes:563510,sha256:"a9a2c66cc0d8a0c6ccd861b8abd84afa858fac7fab7259ec4fd228b2e148ef20"})&&gitBlob(source.Generator64_complete_semantics)==="cc135f4fbc651456f0faf4cf95dbceddf25722ac","whole independent result remains fixed563510bytes",id(source.Generator64_complete_semantics));
 phrase(generator,'git_blob(raw) == "cc135f4fbc651456f0faf4cf95dbceddf25722ac"',"new Generator consumer requires exact fixed complete result");
 phrase(generator,'result = common.actual_source_gate(repository, active, inputs)',"unchanged original eleven-report consumer is actually called");
 need(S.complete_audit.check_count===563950&&Object.keys(S.source_scope_qualified).length===7&&Object.values(S.source_scope_qualified).every(x=>x===true),"all original published source scopes and audit count",{count:S.complete_audit.check_count,scopes:S.source_scope_qualified});
 need(same(S.source_call_prediction,{actual_ELF_rows_received:false,all_calls:43591,external_calls:32739,strict_limit:32768}),"joint64 prediction is43591/32739 under original strictlimit",S.source_call_prediction);
 need(same(S.complete_original64_audit.source_call_prediction,{actual_ELF_rows_received:false,all_calls:43583,external_calls:32732,strict_limit:32768}),"original64 remains43583/32732 distinct",S.complete_original64_audit.source_call_prediction);
 need(S.complete_original64_audit.total_native_defined_functions===3936&&S.complete_joint64_audit.total_native_defined_functions===3937,"one complete joint definition added",{original:S.complete_original64_audit.total_native_defined_functions,joint:S.complete_joint64_audit.total_native_defined_functions});
 need(same(S.complete_joint_source,{bytes:28887,sha256:"871ca32819110c51542ae339976ca52d6bbc335303ab0d2f7141acdff55a869d"}),"whole jointHIA identity bound",S.complete_joint_source);
 const names=["syntax.json","input-custody-before.json","restoration.json","original-source.json","composition.json","qualification-plan.json","controls.json","source-check.json","input-custody-after.json","result.json","workflow-context.json"];
 need(same(S.complete_original_reports.map(x=>x.name),names),"all11 actual report names and original sequence",S.complete_original_reports.map(x=>x.name));
 need(S.complete_original_reports.reduce((n,row)=>n+row.bytes,0)===14349252,"complete original11 report population bytes",14349252);
 for(const report of S.complete_original_reports){
  need(Number.isSafeInteger(report.bytes)&&report.bytes>=0&&report.bytes<=16*1048576&&/^[0-9a-f]{64}$/.test(report.sha256),"complete actual report bound/identity "+report.name,{bytes:report.bytes,sha256:report.sha256});
 }
 phrase(generator,'qualification["complete_original_files"][row["name"]]["identity"]',"all11 consumed whole report identities joined to published semantics");
 phrase(originalGate,'need(needed == set(raw_files)',"unchanged consumer requires exact eleven original names");
 phrase(originalGate,'and all(len(value) <= 16 << 20 for value in raw_files.values())',"unchanged consumer keeps16MiB perreport");
 phrase(originalGate,'and sum(map(len, raw_files.values())) <= 64 << 20',"unchanged consumer keeps64MiB total");
 phrase(originalGate,'and 0 < part["bytes"] <= 900000',"unchanged consumer keeps900k complete storageparts");
 const B=S.qualification_boundaries;
 for(const key of ["native_qualified","compiler_executed","linker_executed","HIA_executed","Torch_executed","original_generator131_qualified","original64_cold_objects_reused_or_modified","Generator131_activation_performed_here","actual_ELF_or_stack_rows_received_here","original11_or71_processes_executed_here"])
  need(B[key]===false,"actual Generator source boundary remains false: "+key,B[key]);
 for(const key of ["actual_object_bytes","actual_image","actual_ELF_relocations","actual_stack"])need(B[key]===null,"actual native observation remains absent: "+key,B[key]);
 for(const key of ["HIACGS01_launcher_is_not_a_probe_ABI","original_probe_compile_required","original11_compile_ledger_preserved","original71_tool_probe_ledger_preserved","joint_compile_requires_separate_preparation_ledger","reordered_service_uses_original64_objects"])need(B[key]===true,"future original obligation preserved: "+key,B[key]);
 need(B.required_future_probe_protocol==="HIASTKR1"&&B.future_image16_probe_tool_qualification==="HOLD","future protocol qualification is not source success",{protocol:B.required_future_probe_protocol,status:B.future_image16_probe_tool_qualification});
 const derive=new Function(a+"; return deriveOriginal35ReceiptActivation;")();
 const observed=derive(A,id,gitBlob),observedRaw=JSON.stringify(observed,null,2)+"\n";
 need(observedRaw===source.activation_pending,"complete actual pending generator output byte-for-byte",id(observedRaw));
 need(observed.native_execution_enabled===false&&observed.active_files===null&&observed.active_contract_identities===null,"missing actual402 cannot emit active contract",observed);
 need(input.actual_original402_report_received===false&&input.active_contracts_received===false&&input.latest_native_entry_received===false,"partial receipt review does not invent pending inputs",{actual402:input.actual_original402_report_received,active_contracts:input.active_contracts_received,native_entry:input.latest_native_entry_received});
 phrase(a,'active402_CPython_source_preflight_required_before_native:true',"new activated402 must be revalidated before native");
 phrase(a,'old402_receipt_claims_active_contract_bytes:false',"activation cannot transfer old byte qualification");
 phrase(a,'complete_other401_inputs_unchanged:true',"only one402 manifest row planned for activation");
 phrase(a,'changed_Python_or_HIA_source_files:0',"twoJSON activation declares no code/sourcebody mutations");
 phrase(a,'need(reversed===before,"whole ordered reverse")',"whole ordered reverse beforeimage guard");
 phrase(a,'need(replay===raw,"second whole forward")',"whole second-forward guard");
 phrase(a,'need(equal(reconstructed,G),"every other Generator contract field preserved")',"all other Generator contract fields preserved");
 phrase(a,'need(equal(restored,P),"every other coordinator manifest field preserved")',"all other coordinator fields preserved");
 return {schema:"heptatorch.main3908.original35.receipt-interface-independent-source-review.v1",status:"PASS_FINITE_RECEIPT_SOURCE_AND_PENDING_ACTIVATION_INTERFACES_ONLY",complete_input_read_roster:rows,check_count:checks.length,checks,
  complete_pending_result:observed,
  reviewed_data_bindings:{original402_manifest_files:402,checkout_paths_including_separate_contract:403,original35_comparisons:16365,F64_view_comparisons:1124,F64_view_sessions:1175,Generator64_reports:11,Generator64_original_report_bytes:14349252,actual_Generator64_semantic_result:id(source.Generator64_complete_semantics)},
  boundaries:{Python_executed:false,native_executed:false,Torch_executed:false,original_job_log_read:false,archive_decoded:false,original_generator_semantics_reexecuted:false,actual_original402_report_received:false,active_two_JSON_outputs_generated:false,active_branch_executed:false,latest_native_entry_reviewed:false,original14_byte_preservation_in_final_package_pending:true,whole_Python_source_compilation_pending:true},
  unresolved_interface_to_check:{caller_serializes_Generator_joint_source_bytes:"Original common returns raw bytes under complete_original_admission.joint_source; final caller must preserve these bytes explicitly before any JSON serialization. No caller received in this partial input; this is not a confirmed production defect."}
 };
}
