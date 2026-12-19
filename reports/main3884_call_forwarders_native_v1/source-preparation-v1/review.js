function reviewMain3908IndependentNativeSources(I,U) {
 const checks=[],same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const ck=(ok,label)=>{if(!ok)throw Error("native source review: "+label);checks.push({label,ok:true});};
 const stable=v=>v&&typeof v==="object"?(Array.isArray(v)?v.map(stable):Object.fromEntries(Object.keys(v).sort().map(k=>[k,stable(v[k])]))):v;
 const eq=(a,b)=>same(stable(a),stable(b));
 const files=I.complete_candidate_files,old=I.complete_parent_controller.complete_files;
 const c=JSON.parse(files["contract.json"].complete_source),p=JSON.parse(I.complete_source_plan);
 const pc=JSON.parse(I.complete_parent_controller.whole_contract_raw);
 const pf=JSON.parse(I.complete_source_preflight_input_manifest);
 ck(I.schema==="heptatorch.main3908.complete-independent-native-source-input.v1","exact independent complete source input");
 ck(Object.keys(files).length===19,"all19 complete independent native files");
 for(const [name,row] of Object.entries(files)){
  ck(same(U.identity(row.complete_source),row.identity),"whole new source "+name);
  ck(row.locator.bytes===row.identity.bytes&&row.locator.sha256===row.identity.sha256,"immutable readback identity "+name);
  if(name!=="contract.json")ck(eq(c.local_inputs[name],row.identity),"complete contract local source "+name);
 }
 for(const [name,row] of Object.entries(old))ck(same(U.identity(row.complete_source),row.identity),"whole original native input "+name);
 const replay=(raw,ledger,label)=>{
  ck(eq(U.identity(raw),ledger.original),"whole original before "+label);let next=raw;
  for(const [ordinal,e] of ledger.edits.entries()){
   ck(eq(U.identity(next),e.before_source)&&next.indexOf(e.before)===e.at&&next.split(e.before).length===2,"exact before "+label+"/"+ordinal);
   next=next.slice(0,e.at)+e.after+next.slice(e.at+e.before.length);
   ck(eq(U.identity(next),e.after_source),"whole edited source "+label+"/"+ordinal);
  }
  ck(eq(U.identity(next),ledger.current),"whole current after "+label);
  let a=next,b=next;
  for(const e of ledger.edits.slice().reverse()){
   ck(a.split(e.after).length===2&&b.slice(e.at,e.at+e.after.length)===e.after,"both inverse contexts "+label);
   a=a.replace(e.after,e.before);b=b.slice(0,e.at)+e.before+b.slice(e.at+e.after.length);
  }
  ck(a===raw&&b===raw,"both whole inverses "+label);return next;
 };
 for(const [name,chain] of Object.entries(I.complete_derivation_chains)){
  let raw=name==="source_preflight.py"?I.complete_original_forwarder_source_verifier:old[name].complete_source;
  for(let i=0;i<chain.length;i++)raw=replay(raw,chain[i],name+":"+i);
  ck(raw===files[name].complete_source,"complete derived production "+name);
 }
 for(const name of ["linker.py","native_build.py","custody.py"]){
  const chain=I.complete_derivation_chains[name];
  ck(chain.length===1&&chain[0].edits.length===1&&chain[0].edits[0].before===old["common.py"].identity.sha256&&chain[0].edits[0].after===files["common.py"].identity.sha256,"only complete common pin changes "+name);
 }
 for(const name of ["native-build-edits.json","qualified-linker.json"])ck(files[name].complete_source===old[name].complete_source,"entire original source qualification or builder inverse unchanged "+name);
 const fn=(raw,name)=>{const a=raw.indexOf("def "+name+"(");ck(a>=0,"complete function found "+name);const b=raw.indexOf("\ndef ",a+4);return raw.slice(a,b<0?undefined:b);};
 for(const name of ["originals","complete_report"])ck(fn(old["source.py"].complete_source,name)===fn(files["source.py"].complete_source,name),"whole original source reader retained "+name);
 ck(fn(old["cold.py"].complete_source,"check_native_arguments").replace('need(len(report["processes"]) == 64, "all63 compiler invocations and one streamed linker")','need(len(report["processes"]) == 65, "all64 compiler invocations and one streamed linker")')===fn(files["cold.py"].complete_source,"check_native_arguments"),"whole original actual argument reader with exact current unit population only");
 ck(fn(old["run.py"].complete_source,"command")===fn(files["run.py"].complete_source,"command"),"all original phase argv/cwd/source phase interfaces retained");
 const safeFunctions=["need","identity","unique","decode","canonical","state","read","save","write_new"];
 for(const name of safeFunctions)ck(fn(old["common.py"].complete_source,name)===fn(files["common.py"].complete_source,name),"whole original common helper "+name);
 const d=I.complete_contract_derivation;
 ck(d.complete_before===I.complete_parent_controller.whole_contract_raw&&d.complete_after===files["contract.json"].complete_source,"both whole contract beforeimages");
 let forward=JSON.parse(d.complete_before),inverse=JSON.parse(d.complete_after);
 for(const row of d.changes){ck(Object.hasOwn(forward,row.key)===row.before_present&&(!row.before_present||eq(forward[row.key],row.before)),"complete original contract value "+row.key);if(row.after_present)forward[row.key]=row.after;else delete forward[row.key];}
 for(const row of d.changes.slice().reverse()){ck(Object.hasOwn(inverse,row.key)===row.after_present&&(!row.after_present||eq(inverse[row.key],row.after)),"complete current contract value "+row.key);if(row.before_present)inverse[row.key]=row.before;else delete inverse[row.key];}
 ck(eq(forward,c)&&eq(inverse,pc),"whole contract forward and inverse");
 for(const key of ["limits","source_partition_limits","source_packing_limits","compiler","linker","qualified_streamed_linker","recorded_builder","base_inputs","Owner_source","RNG_source","Owner_imports","native_tool_timeout_seconds","outer_phase_timeout_seconds","original_toolchain_phase_timeout_seconds","job_timeout_minutes"])ck(eq(c[key],pc[key]),"entire original bound "+key);
 ck(c.functions===3908&&c.units===64&&c.cold_builds===2&&c.expected_application_compiler_linker_children===130&&c.current_fresh_linker_native_children===8,"exact current build populations");
 ck(c.total_native_defined_functions===3936&&c.global_exports===3919&&c.import_declarations===6081&&c.Owner_imports===21,"whole ABI and scoped-source populations");
 ck(eq(c.original_global_source_prediction,{threshold:32768,predicate:"external_calls < 32768",external_calls:32732,accepted:true})&&eq(c.parent_original_global_source_prediction,pc.original_global_source_prediction),"original strict predicate and historical refusal both retained");
 ck(32732<32768&&32732+35<32768&&!(32732+36<32768),"strict full capacity boundary35, not36");
 ck(c.capacity_boundary.objects_used===c.limits.objects&&c.capacity_boundary.future_extension_capacity_qualified===false,"no unused object slots or future capacity qualification");
 ck(c.native_execution_enabled===false&&c.runtime_qualified===false&&c.current_runtime_image===null&&c.actual_native_identity===null,"disabled draft with no inherited native image");
 const q=JSON.parse(files["source-qualification.json"].complete_source);
 ck(eq(q,c.source_preflight_actual_receipt)&&q.status==="HOLD_COMPLETE_ACTUAL_SOURCE_REPORTS_NOT_YET_RECEIVED"&&!q.actual_CPython_source_report_qualification&&!q.complete_reports_independently_received,"real actual-source blocker remains explicit");
 ck(c.source_publication_commit===I.source_publication&&q.source_publication===I.source_publication,"exact published3908 source");
 ck(p.complete_function_count===3908&&p.total_native_defined_functions===3936&&p.units_planned===64&&p.global_exports===3919&&p.complete_import_declarations_checked===6081,"complete original plan fields consumed");
 ck(p.profile===c.partition_name&&p.prefix===c.partition_prefix&&eq(p.source,c.candidate),"all concrete partition interfaces");
 ck(eq(p.unchanged_original_builder_limits,c.source_partition_limits)&&eq(p.unchanged_original_packing_limits,c.source_packing_limits),"original planner and builder limits bound separately");
 ck(p.total_call_sites===43583&&p.predicted_external_call_sites===32732&&p.source_call_prediction.original_global_prediction_accepted===true,"source-call occurrence count distinct from unique call edges");
 ck(p.complete_grouping.local_clones_used===false&&p.whole_original_support_units_unchanged===true,"no private/duplicate/local-clone relaxation");
 ck(p.unit_roster.length===64&&p.complete_unit_call_metrics.length===64,"all units and full call rows");
 for(let i=0;i<p.unit_roster.length;i++){
  const row=p.unit_roster[i],m=p.complete_unit_call_metrics[i];
  ck(row.name===m.name&&row.signatures<=256&&row.blocks<=2560&&row.instructions<=8192&&row.source.bytes<=1048576,"unchanged hard source unit bounds "+i);
  ck(eq(row.source,c.repository_inputs[c.source_namespace+"/"+row.path]),"complete frozen unit path/pin "+i);
 }
 const repo={...pc.repository_inputs};for(const key of Object.keys(repo))if(key.startsWith("reports/main3884_step64_v1/actual-source-50495080374-v1/"))delete repo[key];
 for(const [name,pin] of Object.entries(pf.inputs))repo[name]=pin;
 repo[c.source_preflight_manifest_path]=U.identity(I.complete_source_preflight_input_manifest);
 repo[c.source_preflight_original_verifier_path]=U.identity(I.complete_original_forwarder_source_verifier);
 ck(Object.keys(pf.inputs).length===207&&Object.keys(c.repository_inputs).length===251&&eq(repo,c.repository_inputs),"complete251 source/tool inputs with all207 actual prepare inputs");
 const commonHash=files["common.py"].identity.sha256;
 for(const name of ["source.py","source_receipt.py","compose.py","cold.py","run.py","stage.py","archive.py","linker.py","native_build.py","custody.py","relocations.py"])ck(files[name].complete_source.includes(commonHash),"entire actual common-module import pin "+name);
 const src=files["source.py"].complete_source;
 for(const value of ["expected_edits","original_offset","candidate_offset","complete_call_edits","complete_parent_unit_bindings","expected_units","current_facts_raw","current_facts_canonical","complete_original_source_and_SSA_checks","highest_ssa_slot","2047","len(expected_rows) == 3936","complete_package_inputs","source_preflight_actual_receipt","strictly-less-than32768"])ck(src.includes(value),"complete source admission interface "+value);
 ck(files["compose.py"].complete_source.includes("common.apply_edits(original_verifier, context_ledger)")&&files["compose.py"].complete_source.includes('status = preparer.main()')&&files["compose.py"].complete_source.includes("finally:\n        sys.argv = original_argv"),"original whole verifier two inverses and actual same-process original prepare");
 ck(I.complete_derivation_chains["source_preflight.py"][0].edits.length===2,"exactly two original environment context reads");
 const receipt=files["source_receipt.py"].complete_source;
 for(const v of ["PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_SOURCE_REPORTS_ONLY","complete_reports_independently_received","original_required_job_steps","complete_artifact_metadata","whole_log","complete_reports","report_pins","complete_original_report_retained"])ck(receipt.includes(v),"full actual source receipt gate "+v);
 const cold=files["cold.py"].complete_source;
 for(const v of ["check_native(native, contract)","check_native_arguments(native, reports[side], contract)","ELF_MODULE.audit(native, ROOT, contract, audited_plan, reports[side])",'report["complete_actual_ELF_and_stack_audits"] = audits',"32732 < row[\"strict_limit\"] == 32768",'total == contract["expected_application_compiler_linker_children"] == 130','names += [row["name"] + suffix for row in left["units"] for suffix in (".hepta", ".o")]'])ck(cold.includes(v),"complete actual cold gate "+v);
 const elf=files["relocations.py"].complete_source;
 for(const v of ["GLOBAL_LIMIT = 32768","EXPECTED_ALL_CALLS = 43583","EXPECTED_EXTERNAL_CALLS = 32732","builder.CALL.findall(body)","collections.Counter()","detail[\"actual_relocation_count\"]","stack.inspect(source, raw)","stack.longest(inspected)","per_function_path_bytes","complete_relocation_rows=rows","readback(directory, contract, plan, original_report, expected)","actual_numeric_or_performance_claimed=False"])ck(elf.includes(v),"actual full ELF/stack evidence interface "+v);
 ck(I.complete_original_stack_adapter.includes(".hia.interface")&&I.complete_original_stack_adapter.includes(".hia.stack")&&elf.includes(".hia.interface")&&elf.includes(".hia.stack"),"canonical section names bind complete original compiler adapter");
 ck(elf.includes("kind == 4")&&elf.includes("addend == -4")&&elf.includes("raw[text_at + offset - 1] == 0xe8"),"original actual PLT32 call encoding");
 const append=I.complete_ELF_readback_append;
 ck(eq(U.identity(elf),append.current)&&elf.slice(append.at)===append.complete_append&&eq(U.identity(elf.slice(0,append.at)),append.original),"read-only full audit consumer exact append inverse");
 const archive=files["archive.py"].complete_source;
 for(const v of ["RAW_PART = 900000","MAX_ENCODED = 4 << 20","CHUNK = 16384","MAX_FILE = 16 << 20","MAX_SELECTED = 64 << 20",'intended.extend("cold/" + side + "/native/" + leaf for leaf in','("build.json", "complete-native-argument-derivation.json", "relocation-audit.json")'])ck(archive.includes(v),"complete native archive original gate or exact added report "+v);
 const wf=new Function("return ("+I.complete_workflow_program+");")()(I.complete_workflow_input,U);
 ck(eq(wf,I.complete_workflow_result),"complete independent workflow replay");
 ck(wf.native_steps===15&&wf.disabled&&wf.original_base_and_upstream_checkout_steps_unchanged,"whole independent15-step native gate; no early activation");
 const originalSteps=wf.complete_step_derivations.map(r=>r.original_ordinal);
 ck(eq(originalSteps,[1,2,3,5,7,8,9,10,11,12,14,15,16,17,18]),"every original native phase retained in original order");
 ck(eq(wf.complete_removed_application_steps.map(r=>r.original_ordinal),[4,6,13]),"only original application-specific steps deferred explicitly");
 for(const phase of ["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold","custody"])ck(wf.complete_workflow.includes("--phase "+phase+" "),"actual original CLI "+phase);
 ck(wf.complete_workflow.includes('if: "always()"')&&wf.complete_workflow.includes('if: "always() && steps.upload.outcome == \'failure\'"')&&wf.complete_workflow.includes("earlier_failure_conclusions_changed"),"always custody/archive and original single-upload retry/failure separation");
 ck(Object.keys(wf.complete_pins).length===270&&eq(wf.complete_pins[c.namespace+"/contract.json"],U.identity(files["contract.json"].complete_source)),"all270 complete current source pins and native contract");
 return {schema:"heptatorch.main3908.complete-independent-native-source-review.v1",status:"PASS_SOURCE_ONLY_NATIVE_GATE_DISABLED",check_count:checks.length,checks,complete_file_identities:Object.fromEntries(Object.entries(files).map(([n,r])=>[n,r.identity])),workflow:wf.identity,source:c.candidate,functions:3908,units:64,source_calls:43583,predicted_external_calls:32732,original_strict_limit:32768,current_runtime_children:130,separate_fresh_linker_children:8,behavior_qualification_pending:true,performance_qualification_pending:true,actual_source_receipt_pending:true,actual_ELF_received:false,Python_executed:false,HIA_executed:false,native_executed:false,qualification:"HOLD"};
}