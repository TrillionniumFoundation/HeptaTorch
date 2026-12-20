async function reviewOriginal402ContinuationSources(I){
"use strict";
const U=new Function(I.complete_sources.util_identity)(),T=new Function(I.complete_sources.util_utf8+";return createStrictUtf8;")()(),G=new Function("return ("+I.complete_sources.util_git_identity+");")()(T),git=raw=>G.gitBlob(T.encode(raw));
const checks=[],reads=[];function need(ok,name){checks.push({check:name,passed:!!ok});if(!ok)throw Error("original402 continuation SOURCE peer: "+name);}
function eq(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&eq(a[k],b[k]));}
function id(raw){return{blob_sha:git(raw),...U.identity(raw)};}
const s=I.complete_sources,p=I.complete_pins;
for(const [role,pin]of Object.entries(p)){need(typeof s[role]==="string"&&eq(id(s[role]),pin),"complete immutable source "+role);reads.push({role,...pin});}
const fixed=JSON.parse(s.fixed_input),iface=JSON.parse(s.host_interface),base=JSON.parse(s.base),oldC=JSON.parse(s.old_contract),oldW=JSON.parse(s.old_workflow),deriv=JSON.parse(s.consumer_derivation),genInput=JSON.parse(s.pending_activation),parent=JSON.parse(base.parent_coordinator.raw);
need(fixed.original402_qualification===null&&fixed.original402_success_object_supplied===false,"fixed actual original402 input remains absent");
need(fixed.base_publication==="20d0af1e44fb44a4b0e3aeb1c641d9b57f2d56ce"&&oldC.complete_contract.execution_enabled===false&&oldW.execution_enabled===false,"whole published disabled base retained");
for(const [role,pin]of Object.entries(fixed.utilities))need(eq(pin,p["util_"+role]),"entire utility mapping "+role);
for(const [role,pin]of Object.entries(fixed.generators))need(eq(pin,p["gen_"+role]),"entire generator mapping "+role);
for(const [field,role]of [["complete_base_generation_input","base"],["complete_before_contract_generation","old_contract"],["complete_before_workflow_generation","old_workflow"],["complete_pending_activation_input","pending_activation"],["complete_receipt_consumer_derivation","consumer_derivation"],["complete_program","continuation"],["complete_expected_pending_result","expected_hold"]])need(eq(fixed[field],p[role]),"whole final loader dependency "+field);
need(iface.semantic_ready_field_count===38&&iface.current_semantic_ready===null&&iface.current_qualification===null,"complete interface preserves absent real receipt");
need(eq(iface.complete_host_producer,p.host)&&eq(deriv.complete_host_source,p.host)&&deriv.complete_host_receipt_definition_unchanged===true,"final corrected host and unchanged complete receipt interface");
need(eq(iface.consumer_source_candidate,p.consumer)&&eq(iface.full_consumer_derivation,p.consumer_derivation),"full consumer and inverse ledger match interface");
const hostStart=s.host.indexOf("const receipt={schema:"),hostEnd=s.host.indexOf("};",hostStart);
need(hostStart>=0&&hostEnd>hostStart,"whole fixed producer receipt literal located");
const hostFields=[...s.host.slice(hostStart,hostEnd+1).matchAll(/(?:^|[,{\n])\s*([A-Za-z_][A-Za-z0-9_]*)\s*:/g)].map(x=>x[1]);
const jsStart=s.continuation.indexOf("const semanticFields="),jsEnd=s.continuation.indexOf("];",jsStart);
const jsFields=JSON.parse(s.continuation.slice(jsStart+"const semanticFields=".length,jsEnd+1));
const pyStart=s.consumer.indexOf("    fields = {",s.consumer.indexOf("def admit_original402_semantic(")),pyEnd=s.consumer.indexOf("\n    }",pyStart);
const pyFields=[...s.consumer.slice(pyStart,pyEnd).matchAll(/"([^"]+)"/g)].map(x=>x[1]);
need(hostFields.length===38&&new Set(hostFields).size===38&&eq(hostFields,iface.semantic_ready_required_fields),"all38 actual host producer keys equal full interface");
need(eq(jsFields,hostFields)&&eq(pyFields,hostFields),"all38 consumer and continuation keys correspond exactly");
for(const key of hostFields)need(s.continuation.includes(key)&&s.consumer.includes('"'+key+'"'),"complete joined semantic field "+key);
const original=base.sources["source_receipts.py"],before=deriv.complete_before,after=deriv.complete_after;
need(before===original.raw&&eq(id(before),original.pin)&&eq(deriv.before,original.pin)&&after===s.consumer&&eq(id(after),deriv.after),"entire original and new Python consumer");
need(deriv.complete_edits.length===4&&deriv.whole_forward&&deriv.whole_reverse&&deriv.whole_second_forward,"only four complete consumer edits");
let text=before;
for(const [i,e]of deriv.complete_edits.entries()){
need(eq(U.identity(text),e.complete_input)&&e.byte_offset===T.encode(text.slice(0,e.character_offset)).length&&text.slice(e.character_offset,e.character_offset+e.before.length)===e.before,"actual exact source edit input/coordinates "+i);
text=text.slice(0,e.character_offset)+e.after+text.slice(e.character_offset+e.before.length);
need(eq(U.identity(text),e.complete_output),"whole consumer output identity "+i);
}
need(text===after,"complete four-edit forward equals frozen Python");
for(const e of deriv.complete_edits.slice().reverse()){need(text.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"complete ordered consumer inverse span");text=text.slice(0,e.character_offset)+e.before+text.slice(e.character_offset+e.after.length);}
need(text===before,"whole original Python recovered byte for byte");
const tail=raw=>raw.slice(raw.indexOf("\ndef admit_Generator64("));
need(tail(before)===tail(after)&&deriv.Generator64_complete_function_unchanged===true,"complete original Generator64 consumer is byte unchanged");
function signature(raw,name){const m=new RegExp("^def "+name+"\\(([\\s\\S]*?)\\):","m").exec(raw);need(!!m,"complete Python signature "+name);return m[1].split(",").map(x=>x.trim());}
need(eq(signature(after,"admit_original402"),["repository","qualification","parent_contract_raw","inputs"]),"existing original402 callable ABI unchanged");
need(eq(signature(after,"admit_original402_semantic"),["semantic_raw","q","parent_contract_raw","spec","report_raw","report","officials","original_repository"]),"new full semantic join receives every original byte view");
need(after.includes("semantic_ready = admit_original402_semantic(semantic_ready_raw, q, parent_contract_raw,\n        spec, report_raw, report, officials, original_repository)")&&after.includes('"complete_independently_published_semantic_ready":semantic_ready'),"new join is actually called and its whole result retained");
const joins=[
["exact official tuple","same complete official tuple",['["source_publication","run","job","workflow","attempt"].every(k=>semantic[k]===Q[k])','("source_publication", "run", "job", "workflow", "attempt")']],
["all official bytes","all four complete raw identities",['Object.fromEntries(Object.entries(officials).map(([k,v])=>[k,U.identity(v)]))','{name:identity(raw) for name,raw in officials.items()}']],
["complete original parent","full bytes and Git source identity",['parentRaw===base.parent_coordinator.raw','{"blob_sha":git_blob(parent_contract_raw), **identity(parent_contract_raw)}']],
["whole pretty Git","original report Git identity",['semantic.original_pretty_git_blob===gitBlob(reportRaw)','semantic["original_pretty_git_blob"] == git_blob(report_raw)']],
["whole compact SHA","entire compact identity",['equal(semantic.complete_original_compact_report,U.identity(compact))','semantic["complete_original_compact_report"] == identity(compact)']],
["lossless whole view","entire nested lossless report",['equal(semantic.complete_original_report_lossless_view,report)','semantic["complete_original_report_lossless_view"] == expected_lossless']],
["producer terminal","whole terminal result identity",['equal(terminal.complete_report,Q.complete_report.identity)','terminal["complete_report"] == identity(report_raw)']],
["artifact metadata","same complete descriptor only",['equal(semantic.artifact_descriptor,ar[0])','semantic["artifact_descriptor"] == selected[0]']]
];
for(const [label,scope,parts]of joins)need(s.continuation.includes(parts[0])&&after.includes(parts[1]),label+" cross-language join: "+scope);
const numberChecks=[
'return number if abs(number) <= (1 << 53) - 1 else {"exact_integer":token}',
'return {"exact_decimal":token}',
'parse_int=exact_integer',
'parse_float=exact_decimal',
'parse_constant=invalid',
'semantic["all_number_and_string_lexemes_preserved"] is True',
'payload(lines[first-1]) == prefix + compact.decode("ascii")'
];
for(const x of numberChecks)need(after.includes(x),"Python exact numeric/log boundary "+x);
need(after.indexOf('semantic["complete_original_compact_report"] == identity(compact)')<after.indexOf("expected_lossless = json.loads("),"canonical Python view is admitted only with the complete original compact identity");
need(after.includes('compact = canonical(report).encode("ascii", "strict")')&&s.checker.includes('separators=(",", ":")')&&s.checker.includes('sort_keys=True')&&s.checker.includes('ensure_ascii=True'),"consumer uses the exact original producer serializer; raw stored bytes remain separate");
for(const field of ["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"])need(after.includes('"'+field+'"'),"all original physical integers retained "+field);
need(after.includes('all(type(value[key]) is int for key in FIELDS)')&&after.includes('set(value) == set(FIELDS)')&&after.includes('value["st_nlink"] == 1')&&after.includes('stat.S_ISREG(value["st_mode"])'),"full seven-field Python physical record remains exact");
const scopes=["artifact_ZIP_downloaded","artifact_ZIP_custody_claimed","CPython_executed_by_host","native_executed_by_host","Torch_executed_by_host","archive_decoded_by_host","old402_receipt_qualifies_active402","native_qualified","numeric_qualified"];
for(const x of scopes)need(s.continuation.includes('"'+x+'"')&&after.includes('"'+x+'"'),"original host false scope retained "+x);
need(s.continuation.includes('need(semantic[key]===false')&&after.includes('need(semantic[key] is False')&&s.continuation.includes('semantic.whole_project_status==="HOLD"')&&after.includes('semantic["whole_project_status"] == "HOLD"'),"whole SOURCE qualification boundary remains strict");
need(s.continuation.includes('name.startsWith("reports/")')&&s.loader.includes('pin.path.startsWith("reports/")')&&s.continuation.includes('"actual parent contract is not the future active path"'),"old402 originals use historical reports paths, not the active coordinator path");
need(s.continuation.includes('equal(Object.keys(actual.complete_original_bytes).sort(),Array.from(used).sort())'),"all complete supplied original bodies are used without hidden substitutes");
need(s.continuation.includes("row.index===i&&row.byte_offset===offset")&&s.continuation.includes("!partPaths.has(row.path)")&&s.continuation.includes('equal(U.identity(reportRaw),Q.complete_report.identity)')&&s.continuation.includes('"report part "+i,900000'),"entire report storage is contiguous, unique and whole-hashed");
need(after.includes('part["byte_offset"] == len(output)')&&after.includes('identity(raw) == expected')&&after.includes("inputs, 900000"),"same bounded original-part API in Python");
need(s.continuation.includes('parsed(reportRaw,"whole original pretty report",1048576)')&&s.continuation.includes('parsed(semanticRaw,"whole actual semantic Ready",1048576)')&&s.continuation.includes('"official "+name,16*1048576'),"original1MiB reports/semantic and16MiB official bounds unchanged");
const run=base.sources["run.py"].raw,act=base.sources["activation.py"].raw,common=base.sources["common.py"].raw,sourcecheck=base.sources["check_source.py"].raw;
need(run.includes('R.admit_original402(args.repository, lineage["original402_qualification"],\n                                A["parent_coordinator_raw"], inputs)')&&act.includes('"parent_coordinator_raw":rows[COORDINATOR]["complete_before"].encode("ascii")'),"real caller supplies complete historical parent bytes");
need(sourcecheck.includes('"admit_original402":["repository","qualification","parent_contract_raw","inputs"]')&&common.includes('return raw')&&after.includes("raw = inputs.bind(filename, expected[\"sha256\"])"),"actual source-check/Inputs/consumer callable interfaces agree");
need(run.includes('checkpoint(args, "receipts", inputs)')&&run.includes('admit_fresh_active402(')&&act.includes('interfaces["Generator_contract_native_enabled"] is True')&&s.checker.includes('"Generator_contract_native_enabled": generator_contract["native_execution_enabled"]'),"new active402 is freshly produced and admitted, never the original402 result reused");
need(genInput.original402_qualification===null&&genInput.Generator64_qualification!==null&&genInput.Generator64_semantic!==null,"the actual missing prerequisite is original402 only");
for(const role of ["activation","contract","workflow"])need(typeof new Function(s["gen_"+role]+";return "+({activation:"deriveOriginal35ReceiptActivation",contract:"deriveOriginal35ExecutionContract",workflow:"deriveOriginal35ExecutionWorkflow"}[role])+";")()==="function","complete unchanged generator parses "+role);
need(s.gen_activation.includes("if (pending) return")&&s.gen_activation.includes("active_files:null,active_contract_identities:null,native_execution_enabled:false"),"activation generator has exact null HOLD before all changes");
need(s.gen_activation.includes('reversed===before')&&s.gen_activation.includes('replay===raw')&&s.gen_activation.includes('equal(reconstructed,G)')&&s.gen_activation.includes('equal(restored,P)'),"all three future source transformations retain complete inverse images");
need(s.gen_activation.includes('complete_active_files:{[generatorPath]:newGenerator,[f64Path]:newF64,[coordinatorPath]:newCoordinator}')&&s.gen_activation.includes('complete_other400_inputs_unchanged:true')&&s.gen_activation.includes('changed_HIA_source_files:0'),"future activation has exactly three sources,400 unchanged inputs and no HIA changes");
need(s.continuation.includes('for(const [path,row]of Object.entries(parent.original_files))include(path,row,"original402 historical source")')&&s.continuation.includes('for(const [path,row]of Object.entries(activeCoordinator.package_files))include(path,row,"active402 package source")'),"original and active source roles independently enumerated");
need(s.continuation.includes('if(own(fixed,path))need(equal(fixed[path],core),"no silent conflicting fixed input: "+path)')&&s.continuation.includes('(roleLists[path]||(roleLists[path]=[])).push(role)'),"duplicate paths require all three whole pin fields equal and retain every role");
need(s.continuation.includes('equal(Object.keys(fixed).sort(),Object.keys(C.complete_workflow_input_pins).sort())')&&s.continuation.includes('equal(W.complete_source_pins[path],identity(row))'),"independent full path/pin map closes generated contract and workflow");
need(s.continuation.includes('const core={blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256}')&&s.continuation.includes('pin(core,"fixed "+path)'),"path merge preserves complete Git/length/SHA pins");
need(s.continuation.includes('changes.length===8&&unchanged.length===9')&&s.continuation.includes('now.slice(0,at)+left+now.slice(at+right.length)===old')&&s.continuation.includes('whole_reverse_removes_new_file:true'),"future complete cascade guards all source changes and both new evidence files");
need(oldC.complete_contract.active402_CPython_preflight_required===true&&oldC.complete_contract.original402_source_receipt_reused_as_active402===false,"fresh current source preflight required by immutable disabled contract");
need(oldC.complete_contract.original_groups===35&&oldC.complete_contract.original_comparisons===16365&&oldC.complete_contract.separate_F64_view_comparisons===1124&&oldC.complete_contract.separate_F64_view_sessions===1175,"all original35 and separate F64 obligations unchanged");
need(oldC.complete_contract.Generator_preparation_process_obligations===9&&oldC.complete_contract.Generator_original_compile_obligations===11&&oldC.complete_contract.Generator_original_process_obligations===71&&oldC.complete_contract.Generator_original_comparison_obligations===131,"nine preparation and original11/71/131 scopes stay separate");
need(oldC.complete_contract.candidate_units===64&&oldC.complete_contract.candidate_calls===43583&&oldC.complete_contract.candidate_actual_relocations===32732&&oldC.complete_contract.strict_global_relocation_limit===32768,"real3908 source/native count contracts retained");
need(oldC.complete_contract.original_runtime_children===130&&oldC.complete_contract.original_streamed_linker_children===8&&oldC.complete_contract.original_cold_products===132,"complete original double-cold process and file census retained");
need(eq(oldC.complete_contract.private_Torch_run_flags,["-B"])&&eq(oldC.complete_contract.isolated_source_preparation_reader_flags,["-I","-S","-B"])&&oldC.complete_contract.original_Generator_run_timeout_seconds===600&&oldC.complete_contract.preparation_aggregate_timeout_invented===false,"original run-only Torch bridge and preparation limits unchanged");
need(oldW.exact_step_count===18&&oldW.source_pin_count===469&&(oldW.complete_source.match(/^      - name:/gm)||[]).length===18&&oldW.complete_source.includes("    if: false"),"complete original disabled18-step workflow and469 input pins");
const oldPinMap=Object.fromEntries(Object.entries(oldC.complete_workflow_input_pins).map(([path,pin])=>[path,{bytes:pin.bytes,sha256:pin.sha256}]));
need(eq(oldPinMap,oldW.complete_source_pins),"all469 actual disabled contract/workflow input identities agree");
need(s.gen_workflow.includes("spec.execution_enabled?'true':'false'")&&s.gen_workflow.includes("' --contract-sha256 '+contract.sha256")&&s.gen_workflow.includes("path,complete_source:raw"),"one enable flag and all entry/archive contract pins derive from whole new contract");
for(const phase of ["receipts","active-source","reference","cold","inputs","generator-source","generator-prepare","f64","original35"])need(s.gen_workflow.includes('"'+phase+'"'),"unchanged workflow phase "+phase);
need(s.gen_workflow.includes('deriveOriginal35ExecutionWorkflow')&&s.gen_workflow.includes("d23441a48e516b6c34aea4fa41551a30e30af803")&&s.gen_workflow.includes("ea165f8d65b6e75b540449e92b4886f43607fa02")&&s.gen_workflow.includes('if(always)lines.push'),"complete pinned checkout/upload and failure preservation remain");
const byBlob=new Map(Object.entries(p).map(([role,pin])=>[pin.blob_sha,s[role]])),requested=[];
const reader=async blob=>{need(byBlob.has(blob),"pending reads only complete fixed source "+blob);requested.push(blob);return byBlob.get(blob);};
const loader=new Function(s.loader+";return prepareOriginal35ExecutionContinuation;")();
const pending=await loader(fixed,reader,null);
need(JSON.stringify(pending,null,2)+"\n"===s.expected_pending_wrapper,"whole independently received pending wrapper is byte equal");
need(JSON.stringify(pending.complete_source_result,null,2)+"\n"===s.expected_hold,"whole20884-byte original HOLD result is byte equal");
const hold=pending.complete_source_result;
for(const key of ["complete_active_files","complete_active_identities","complete_execution_contract","complete_workflow","complete_fixed_execution_inputs"])need(hold[key]===null,"no active output without actual original402: "+key);
for(const key of ["actual_original402_received","execution_enabled","active_branch_executed","Python_executed","native_executed","Torch_executed","refs_changed","workflow_dispatched"])need(hold[key]===false,"pending boundary remains false: "+key);
need(hold.complete_pending_activation.active_files===null&&hold.complete_pending_activation.active_contract_identities===null&&hold.complete_pending_activation.native_execution_enabled===false&&eq(hold.missing_complete_receipts,["original402"]),"nested activation also contains no active files or permission");
need(requested.length===14&&pending.unique_whole_blobs_read===14,"complete14 fixed source reads only, no actual logs or archives");
return{schema:"heptatorch.main3908.original35.continuation-independent-SOURCE-peer.v1",status:"PASS_LIMITED_SOURCE_AND_EXACT_PENDING_BRANCH_ONLY",checks:checks.length,complete_checks:checks,complete_source_reads:reads,complete_host_semantic_fields:hostFields,complete_four_edit_consumer_inverse:true,complete_Generator64_consumer_unchanged:true,complete_pending_result:pending,complete_pending_result_identity:U.identity(JSON.stringify(pending,null,2)+"\n"),actual_original402_qualification:null,actual_original402_log_read:false,current402_success_object_created:false,active_branch_executed:false,active_files_generated:false,Python_executed:false,native_executed:false,Torch_executed:false,refs_changed:false,qualification_scope:"Future real-receipt active generation and runtime remain required; this review executes only the real absent-input HOLD branch."};
}