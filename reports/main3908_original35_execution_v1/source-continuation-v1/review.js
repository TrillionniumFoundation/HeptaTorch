function reviewOriginal35SourceContinuation(input,U,UTF8,gitBlob,parseLossless) {
  "use strict";
  const checks=[];
  function need(ok,label){if(!ok)throw Error("original35 continuation source review: "+label);checks.push(label);}
  const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
  const object=o=>o!==null&&typeof o==="object"&&!Array.isArray(o);
  function equal(a,b){
    if(a===b)return true;
    if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>equal(v,b[i]));
    if(!object(a)||!object(b))return false;
    const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
    return equal(ak,bk)&&ak.every(k=>equal(a[k],b[k]));
  }
  const id=raw=>({blob_sha:gitBlob(raw),...U.identity(raw)});
  need(input.schema==="heptatorch.main3908.original35.continuation-source-review-input.v1"&&
    input.actual_original402_qualification===null,"explicit absent original402, no positive fixture");
  const sources=input.complete_sources,sourcePins={};
  function read(name){
    const row=sources[name];
    need(row&&typeof row.raw==="string"&&equal(id(row.raw),row.pin),"complete source "+name);
    sourcePins[name]=row.pin;return row.raw;
  }
  const program=read("program"),loader=read("loader"),fixedRaw=read("loader-input"),
    candidate=read("receipt-consumer"),derivationRaw=read("receipt-consumer-derivation"),
    pendingRaw=read("pending-result"),interfaceRaw=read("receipt-interface"),
    priorHost=read("prior-host"),host=read("final-host"),syntaxRaw=read("loader-syntax-history");
  const fixed=JSON.parse(fixedRaw),d=JSON.parse(derivationRaw),expected=JSON.parse(pendingRaw),
    api=JSON.parse(interfaceRaw),history=JSON.parse(syntaxRaw);
  for(const name of ["identity","utf8","git_identity","exact_json"]){
    const raw=read("utility:"+name);
    need(equal(id(raw),fixed.utilities[name]),"exact utility "+name);
  }
  const complete={schema:"heptatorch.main3908.original35.source-continuation-input.v1",
    base_publication:fixed.base_publication,generators:{},original402:null};
  for(const role of ["activation","contract","workflow"]){
    const raw=read("generator:"+role),pin=fixed.generators[role];
    need(equal(id(raw),pin),"unchanged full generator "+role);
    complete.generators[role]={raw,pin};
  }
  for(const role of ["complete_base_generation_input","complete_before_contract_generation",
    "complete_before_workflow_generation","complete_pending_activation_input"]){
    const raw=read(role),pin=fixed[role];
    need(equal(id(raw),pin),"complete fixed generation beforeimage "+role);
    complete[role]={raw,pin};
  }
  complete.complete_receipt_consumer_derivation={raw:derivationRaw,pin:sources["receipt-consumer-derivation"].pin};
  need(equal(fixed.complete_program,sources.program.pin)&&
    equal(fixed.complete_receipt_consumer_derivation,sources["receipt-consumer-derivation"].pin)&&
    equal(fixed.complete_expected_pending_result,sources["pending-result"].pin),"all fixed loader joins");
  need(fixed.base_publication==="20d0af1e44fb44a4b0e3aeb1c641d9b57f2d56ce"&&
    fixed.original402_qualification===null&&fixed.original402_success_object_supplied===false,
    "same published disabled snapshot and no actual input");
  need(equal(Object.keys(sources).sort(),Object.keys(sourcePins).sort()),"all complete source inputs reviewed without hidden extras");
  need(d.complete_after===candidate&&equal(id(d.complete_before),d.before)&&
    equal(id(candidate),d.after)&&d.complete_edits.length===4,"entire four-edit consumer before and after");
  let forward=d.complete_before;
  for(let i=0;i<d.complete_edits.length;i++){
    const edit=d.complete_edits[i];
    need(equal(U.identity(forward),edit.complete_input)&&
      UTF8.encode(forward.slice(0,edit.character_offset)).length===edit.byte_offset&&
      forward.slice(edit.character_offset,edit.character_offset+edit.before.length)===edit.before,
      "consumer ordered complete before span "+i);
    forward=forward.slice(0,edit.character_offset)+edit.after+forward.slice(edit.character_offset+edit.before.length);
    need(equal(U.identity(forward),edit.complete_output),"consumer entire intermediate after "+i);
  }
  need(forward===candidate,"complete consumer positive edit sequence");
  for(let i=d.complete_edits.length-1;i>=0;i--){
    const edit=d.complete_edits[i];
    need(forward.slice(edit.character_offset,edit.character_offset+edit.after.length)===edit.after,"consumer exact reverse span "+i);
    forward=forward.slice(0,edit.character_offset)+edit.before+forward.slice(edit.character_offset+edit.after.length);
    need(equal(U.identity(forward),edit.complete_input),"consumer entire reverse intermediate "+i);
  }
  need(forward===d.complete_before,"consumer full inverse equals original");
  for(const edit of d.complete_edits)forward=forward.slice(0,edit.character_offset)+edit.after+forward.slice(edit.character_offset+edit.before.length);
  need(forward===candidate,"consumer full second positive equals candidate");
  function definitions(raw){
    const matches=[...raw.matchAll(/^def (\w+)\(/gm)],result={};
    for(let i=0;i<matches.length;i++)result[matches[i][1]]=raw.slice(matches[i].index,i+1<matches.length?matches[i+1].index:raw.length).trimEnd()+"\n";
    return result;
  }
  const oldDefs=definitions(d.complete_before),newDefs=definitions(candidate),unchanged=[];
  need(Object.keys(oldDefs).length===13&&Object.keys(newDefs).length===14,"exact original13 and one additional Python definition");
  for(const name of Object.keys(oldDefs).filter(x=>x!=="admit_original402")){
    need(oldDefs[name]===newDefs[name],"complete original function "+name+" unchanged, excluding inter-definition blank lines");
    unchanged.push({name,identity:U.identity(oldDefs[name])});
  }
  need(d.complete_before.slice(d.complete_before.indexOf("def admit_Generator64("))===
    candidate.slice(candidate.indexOf("def admit_Generator64("))&&
    d.Generator64_complete_function_unchanged===true,"entire Generator64 function and file suffix byte-identical");
  const semanticBody=newDefs.admit_original402_semantic,admitBody=newDefs.admit_original402;
  need(admitBody.indexOf("semantic_ready = admit_original402_semantic(")>0&&
    admitBody.indexOf("semantic_ready = admit_original402_semantic(")<admitBody.indexOf('return {"schema"')&&
    admitBody.includes('"complete_independently_published_semantic_ready":semantic_ready'),
    "all original admission precedes full semantic join and original result preserves full host data");
  need(admitBody.includes('and q["workflow"] == 461018680 and q["attempt"] == 1,'),
    "actual workflow and attempt are explicit");
  const hostAt=host.indexOf("    const receipt={"),priorAt=priorHost.indexOf("    const receipt={");
  need(hostAt>=0&&priorAt>=0&&host.slice(hostAt)===priorHost.slice(priorAt)&&
    api.complete_host_receipt_definition_unchanged===true,"final host two fixes leave entire receipt definition unchanged");
  need(equal(id(host),api.complete_host_producer)&&equal(id(priorHost),api.complete_prior_host_producer)&&
    equal(id(host),d.complete_host_source),"both complete host versions and consumer derivation origins");
  const hostEnd=host.indexOf("    return {receipt,",hostAt);
  const hostKeys=[...host.slice(hostAt,hostEnd).matchAll(/(?:\{|,)\s*([A-Za-z_]\w*)\s*:/g)].map(x=>x[1]);
  const pySet=semanticBody.slice(semanticBody.indexOf("    fields = {")+14,semanticBody.indexOf("\n    need(type(semantic)"));
  const pyKeys=[...pySet.matchAll(/"([A-Za-z_]\w*)"/g)].map(x=>x[1]);
  const jsAt=program.indexOf("  const semanticFields="),jsEnd=program.indexOf(";",jsAt);
  const jsKeys=JSON.parse(program.slice(jsAt+"  const semanticFields=".length,jsEnd));
  need(hostKeys.length===38&&new Set(hostKeys).size===38,"exact38 actual producer receipt keys");
  need(equal(hostKeys.slice().sort(),api.semantic_ready_required_fields.slice().sort())&&
    equal(pyKeys.slice().sort(),hostKeys.slice().sort())&&
    equal(jsKeys.slice().sort(),hostKeys.slice().sort()),"all38 host, Python, JS and declared interface fields coincide");
  for(const key of hostKeys){
    need(program.includes(key)&&semanticBody.includes('"'+key+'"'),"both full consumers bind host field "+key);
  }
  need(api.qualification_required_fields.length===12&&api.semantic_ready_field_count===38&&
    api.current_semantic_ready===null&&api.current_qualification===null&&
    api.host_receipt_is_not_another_wrapper===true,"exact12 qualification fields and direct complete actual host receipt");
  need(api.fixed_actual_tuple.source_publication==="31e2b01c57b1965f75beb2e89fbe2c5c35129cee"&&
    api.fixed_actual_tuple.run===50580806652&&api.fixed_actual_tuple.job===156073327693&&
    api.fixed_actual_tuple.workflow===461018680&&api.fixed_actual_tuple.attempt===1,"fixed original402 official tuple");
  for(const [label,text]of [
    ["all four official identities",'semantic["complete_official_identities"] =='],
    ["whole source origin",'{"blob_sha":git_blob(parent_contract_raw), **identity(parent_contract_raw)}'],
    ["pretty whole Git",'semantic["original_pretty_git_blob"] == git_blob(report_raw)'],
    ["canonical compact",'compact = canonical(report).encode("ascii", "strict")'],
    ["unsafe integers",'return number if abs(number) <= (1 << 53) - 1 else {"exact_integer":token}'],
    ["decimal lexeme",'return {"exact_decimal":token}'],
    ["strict decimal view",'parse_float=exact_decimal, parse_constant=invalid'],
    ["entire lossless value",'semantic["complete_original_report_lossless_view"] == expected_lossless'],
    ["complete compact original line",'payload(lines[first-1]) == prefix + compact.decode("ascii")'],
    ["physical count",'len(report["complete_inputs"])'],
    ["loaded count",'len(report["complete_loaded_repository_modules"])'],
    ["all host checks",'semantic["check_count"] == len(semantic["complete_checks"])']
  ])need(semanticBody.includes(text),"Python exact semantic boundary: "+label);
  need(program.includes('name.startsWith("reports/")')&&
    program.includes('parentRaw===base.parent_coordinator.raw')&&
    loader.includes('pin.path.startsWith("reports/")'),"historical parent and all evidence retain separate reports paths");
  need(program.includes('equal(Object.keys(actual.complete_original_bytes).sort(),Array.from(used).sort())')&&
    program.includes('no silent conflicting fixed input: '),"no unused substituted originals or conflicting path pins");
  need(program.includes('equal(report.audit_counts,{process_starts:0,Torch_imports:0,network_connections:0,FFI_calls:0})'),
    "exact four original source audit categories");
  for(const boundary of ["artifact_ZIP_downloaded","artifact_ZIP_custody_claimed","CPython_executed_by_host",
    "native_executed_by_host","Torch_executed_by_host","archive_decoded_by_host",
    "old402_receipt_qualifies_active402","native_qualified","numeric_qualified"])
    need(semanticBody.includes('"'+boundary+'"')&&program.includes('"'+boundary+'"'),"explicit original false host boundary "+boundary);
  need(api.maximum_storage_part_bytes===900000&&api.maximum_original_report_bytes===1048576&&
    api.maximum_semantic_ready_bytes===1048576&&api.maximum_each_official_input_bytes===16777216&&
    program.includes('"report part "+i,900000')&&loader.includes('"actual original report part "+i,900000'),
    "original storage and report bounds retained");
  const compactStart=program.indexOf('  let compact="",inside=false,escaped=false;');
  const compactEnd=program.indexOf("  need(!inside&&!escaped",compactStart);
  need(compactStart>=0&&compactEnd>compactStart,"actual continuation string-preserving compact loop located");
  const compactOnly=new Function("reportRaw",'"use strict";\n'+program.slice(compactStart,compactEnd)+"\nreturn {compact,inside,escaped};");
  const example='{ \n "safe":9007199254740991, "large":9223372036854775807, "negative":-9223372036854775808, "decimal":1.2300e+04, "text":"a b \\" c \\\\ d" \n}';
  const exact='{"safe":9007199254740991,"large":9223372036854775807,"negative":-9223372036854775808,"decimal":1.2300e+04,"text":"a b \\" c \\\\ d"}';
  const minified=compactOnly(example),parsed=parseLossless(example),short=parseLossless(minified.compact);
  need(minified.compact===exact&&!minified.inside&&!minified.escaped,"pure tiny JSON preserves number and escaped-string lexemes");
  need(equal(parsed.value,short.value)&&parsed.value.safe===9007199254740991&&
    parsed.value.large.exact_integer==="9223372036854775807"&&
    parsed.value.negative.exact_integer==="-9223372036854775808"&&
    parsed.value.decimal.exact_decimal==="1.2300e+04","pure tiny JSON exact unsafe-integer and decimal tags");
  let duplicate=null;try{parseLossless('{"a":1,"a":2}');}catch(error){duplicate={name:error.name,message:error.message};}
  need(duplicate!==null,"the existing strict parser refuses duplicate keys");
  need(history.complete_after===loader&&history.original_error.name==="SyntaxError"&&
    history.original_error.message==="Illegal 'use strict' directive in function with non-simple parameter list"&&
    history.actual_receiver_or_generator_called===false&&history.remote_IO_during_failure===0,
    "original loader syntax failure remains complete and did not execute an entry");
  let replay=history.complete_before;
  need(history.complete_edits.length===1&&equal(id(replay),history.before),"whole original invalid loader beforeimage");
  for(const edit of history.complete_edits){
    need(replay.slice(edit.character_offset,edit.character_offset+edit.before.length)===edit.before,"exact failed-loader header before");
    replay=replay.slice(0,edit.character_offset)+edit.after+replay.slice(edit.character_offset+edit.before.length);
  }
  need(replay===loader&&equal(id(replay),history.after),"exact explicit undefined-to-null corrected loader");
  for(const edit of history.complete_edits.slice().reverse())replay=replay.slice(0,edit.character_offset)+edit.before+replay.slice(edit.character_offset+edit.after.length);
  need(replay===history.complete_before,"loader header whole inverse");
  need(typeof new Function(loader+"\nreturn prepareOriginal35ExecutionContinuation;")()==="function"&&
    typeof new Function(program+"\nreturn deriveOriginal35ExecutionContinuation;")()==="function",
    "complete corrected JavaScript source compiles without invoking any actual branch");
  need(!/\b(?:create_blob|exec_command|write_stdin|workflow_dispatch|update_ref)\s*\(/.test(program+loader)&&
    loader.includes("readBlobRawString")&&loader.includes("complete_source_read_identities:reads"),
    "only explicit read callback, no execution or mutation capability");
  const derive=new Function(program+"\nreturn deriveOriginal35ExecutionContinuation;")();
  const pending=derive(complete,U,UTF8,gitBlob,parseLossless),pendingResultRaw=JSON.stringify(pending,null,2)+"\n";
  need(pendingResultRaw===pendingRaw&&equal(id(pendingResultRaw),sources["pending-result"].pin),"whole current HOLD result byte-identical");
  need(pending.status==="HOLD_COMPLETE_PUBLISHED_ORIGINAL402_SOURCE_RECEIPT_REQUIRED"&&
    equal(pending.missing_complete_receipts,["original402"]),"actual current missing source receipt only");
  for(const name of ["complete_active_files","complete_active_identities","complete_execution_contract",
    "complete_workflow","complete_fixed_execution_inputs"])need(pending[name]===null,"no active output while pending: "+name);
  for(const name of ["actual_original402_received","execution_enabled","active_branch_executed","Python_executed",
    "native_executed","Torch_executed","refs_changed","workflow_dispatched"])need(pending[name]===false,"pending false scope: "+name);
  const base=JSON.parse(complete.complete_base_generation_input.raw),
    oldC=JSON.parse(complete.complete_before_contract_generation.raw),
    oldW=JSON.parse(complete.complete_before_workflow_generation.raw),
    oldA=JSON.parse(complete.complete_pending_activation_input.raw);
  need(oldC.complete_contract.execution_enabled===false&&oldW.execution_enabled===false&&
    oldW.source_pin_count===469&&oldW.exact_step_count===18&&
    Object.keys(pending.complete_disabled_before_identities).length===12,"all existing disabled production preserved");
  for(const [path,pin]of Object.entries(pending.complete_disabled_before_identities)){
    const old=path===oldW.path?oldW.identity:oldC.complete_identities[path];
    need(equal(pin,old),"exact disabled whole file retained "+path);
  }
  need(oldA.original402_qualification===null&&
    oldA.Generator64_qualification.publication==="a8b6407fea42c129ba1ddadbfb778d7a87bc7835"&&
    oldA.Generator64_semantic.publication==="1c841c659a2c95dd944c1e2703ce4dea126af606",
    "real published Generator64 is retained while original402 remains absent");
  const parent=JSON.parse(base.parent_coordinator.raw);
  need(parent.complete_source_file_count===402&&Object.keys(parent.original_files).length===285&&
    Object.keys(parent.package_files).length===117&&parent.original_groups.length===35&&
    parent.original_comparison_total===16365,"all original35/402 source obligations");
  for(const [name,value]of Object.entries({original_groups:35,original_comparisons:16365,
    separate_F64_view_comparisons:1124,separate_F64_view_sessions:1175,
    Generator_preparation_process_obligations:9,Generator_original_compile_obligations:11,
    Generator_original_process_obligations:71,Generator_original_comparison_obligations:131,
    candidate_units:64,candidate_calls:43583,candidate_actual_relocations:32732,
    Generator_joint_source_calls:43591,Generator_joint_external_calls:32739,
    original_runtime_children:130,original_streamed_linker_children:8,original_cold_products:132,
    strict_global_relocation_limit:32768}))
    need(oldC.complete_contract[name]===value,"unchanged execution contract obligation "+name);
  for(const text of ['C.complete_contract.active402_CPython_preflight_required===true',
    'C.complete_contract.original402_source_receipt_reused_as_active402===false',
    'equal(Object.keys(fixed).sort(),Object.keys(C.complete_workflow_input_pins).sort())',
    'equal(W.complete_source_pins[path],identity(row))',
    'changes.length===8&&unchanged.length===9',
    'whole_forward:true,whole_reverse:true,whole_second_forward:true',
    'active402_CPython_executed:false,native_qualified:false,numeric_qualified:false'])
    need(program.includes(text),"future source cascade explicit complete boundary "+text);
  const negatives=[];
  for(const [name,override]of [["wrong_base",{base_publication:"0000000000000000000000000000000000000000"}],
    ["missing_explicit_nullable_receipt",{original402:undefined}]]){
    let observed=null;try{derive({...complete,...override},U,UTF8,gitBlob,parseLossless);}
    catch(error){observed={name:error.name,message:error.message};}
    need(observed&&observed.message.includes("published disabled base and explicit nullable actual qualification"),
      "source entry rejects "+name+" before source or actual branch");
    negatives.push({name,complete_error:observed});
  }
  return {schema:"heptatorch.main3908.original35.continuation-source-review.v1",
    status:"PASS_SOURCE_AND_MISSING_RECEIPT_HOLD_ONLY",checks:checks.length,complete_checks:checks,
    complete_source_identities:sourcePins,complete_unchanged_Python_definitions:unchanged,
    complete_actual_host_field_names:hostKeys,qualification_field_count:12,
    semantic_ready_field_count:38,consumer_exact_edits:4,loader_syntax_exact_edits:1,
    tiny_JSON_controls:{input:example,complete_compact:exact,complete_lossless_value:parsed.value,
      duplicate_key_error:duplicate,actual402_success_report_created:false},
    complete_precondition_refusals:negatives,complete_pending_result_identity:id(pendingResultRaw),
    current_actual_original402_qualification:null,current_active_sources:null,
    active_source_branch_executed:false,actual_original402_received:false,
    Python_executed:false,native_executed:false,Torch_executed:false,
    archive_decoded:false,refs_changed:false,workflow_dispatched:false,
    original_disabled_author_or_peer_review_reexecuted:false,
    source_scope:"Full actual-host/consumer/generator interfaces, exact inverses and current null/HOLD branch only. The real published receipt branch remains unexecuted until that receipt exists."};
}
