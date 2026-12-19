function diagnoseSaved6OriginalCodeMetadata(input,U){
"use strict";
const SOURCE_PINS={"semantic_reader":{"bytes":26270,"sha256":"a34542a8b65993a7f8bba88ed4f08887030bfd8e5bed6c3430b1d194589fabdb"},"application_native":{"bytes":17406,"sha256":"58be2b7dc1d191c45c38f834df97f0e1b252e6fdc0b8b6a9e46a97d128cdf316"},"application_check":{"bytes":25780,"sha256":"8a34db8e36cd70326f3e9a81f8b42755f09249209bf7ac6982805a5b68259fcb"},"application_common":{"bytes":11754,"sha256":"92d487b5a44f47ac00a58bcd78616711ef3fd2be9fef7488bcceb8b451d76acf"},"original_common":{"bytes":9237,"sha256":"ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"},"runner":{"bytes":15155,"sha256":"46fc0e34d248edc292291507efd775c2204178b46f866dffa332d6eeca105bab"},"protocol":{"bytes":4215,"sha256":"7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"},"owner":{"bytes":9780,"sha256":"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"},"contract":{"bytes":62593,"sha256":"59796bdb7e81679cbaf926682beb5d759a199d8f4d958b6d73d7e20736f3d44f"}},checks=[];
function check(value,label){checks.push({check:label,passed:!!value});if(!value)throw Error("Saved6 code metadata diagnosis: "+label);}
function canonical(v){if(v===null||typeof v!=="object")return JSON.stringify(v);if(Array.isArray(v))return"["+v.map(canonical).join(",")+"]";return"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";}
const same=(a,b)=>canonical(a)===canonical(b),pin=raw=>U.identity(raw),clone=x=>JSON.parse(JSON.stringify(x));
const RAW_PINS={native:{bytes:2375697,sha256:"f9b7516ead9d10692fcdaf89dfae11194681d7af9e2149c6a0e0d568aa8b5bee"},admission:{bytes:4063229,sha256:"95d1213c5fe840579bf6848b24ddc7d9f15776d4b2eb36d4dabf4cd43b937567"},staging:{bytes:46749,sha256:"08dd9accf72ec7a04a54c5650c5ba3cc89872ee57a4f68770a38781848cc441b"},failure:{bytes:10037,sha256:"b34d85aa72fe286039a4f24877ba1ea6c370969fd24c3bee401f79c8433efc26"}};
check(same(pin(input.complete_lossless_parser_source),{bytes:2852,sha256:"92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"}),"whole fixed lossless JSON parser");
const parse=new Function(input.complete_lossless_parser_source)(),parsed={};
for(const [name,identity]of Object.entries(RAW_PINS)){const raw=input.complete_original_reports[name];check(typeof raw==="string"&&same(pin(raw),identity),"entire original "+name+" bytes");parsed[name]=parse(raw);check(parsed[name].stats.complete_parse&&parsed[name].stats.all_unsafe_numeric_lexemes_preserved&&parsed[name].stats.duplicate_keys_rejected,"complete lossless "+name+" object");}
for(const [name,identity]of Object.entries(SOURCE_PINS))check(typeof input.complete_frozen_sources[name]==="string"&&same(pin(input.complete_frozen_sources[name]),identity),"entire fixed source "+name);
const native=parsed.native.value,admission=parsed.admission.value,stage=parsed.staging.value,failure=parsed.failure.value,contract=parse(input.complete_frozen_sources.contract).value;
const source=input.complete_frozen_sources;
check(failure.status==="FAIL_COMPLETE_ORIGINAL_SEMANTIC_RECEPTION"&&failure.first_failure.stage==="original-source-admission-and-staging"&&failure.first_failure.message==="Saved6 semantic: entire actual original code runner"&&Array.isArray(failure.completed_case_indexes)&&failure.completed_case_indexes.length===0,"complete original first failure / no case comparison reached");
check(stage.original_inputs_unchanged===true&&stage.status==="PASS_EXACT_INDEPENDENT_STAGE"&&stage.baseline_commit===contract.baseline_commit,"original independent baseline and staged source custody");
const fields=["co_argcount","co_posonlyargcount","co_kwonlyargcount","co_nlocals","co_stacksize","co_flags","co_code","co_consts","co_names","co_varnames","co_filename","co_name","co_qualname","co_firstlineno","co_lnotab","co_linetable","co_exceptiontable","co_freevars","co_cellvars"];
const fieldText=source.original_common.slice(source.original_common.indexOf("CODE_FIELDS = ("),source.original_common.indexOf("\n\n",source.original_common.indexOf("CODE_FIELDS = (")));
check(same([...fieldText.matchAll(/"(co_[A-Za-z_]+)"/g)].map(m=>m[1]),fields),"all original nineteen CodeType fields including co_filename");
const sourceWitnesses=[];
function witness(name,needle){const start=source[name].indexOf(needle);check(start>=0,"whole source contains "+name+" witness");sourceWitnesses.push({source:name,whole:SOURCE_PINS[name],start_utf16:start,end_utf16:start+needle.length,complete_exact_text:needle});}
witness("semantic_reader",'for(const role of["runner","protocol","owner"])eq(native.complete_actual_code[role],sourceAdmission.complete_actual_original_code[role],"entire actual original code "+role);');
witness("application_check",'original, runner_code = G.load(baseline / G.RUNNER, "native22_original_runner_source_gate",');
witness("application_check",'protocol_code = G.verify_actual(original.wire, baseline / G.PROTOCOL,');
witness("application_check",'owner_code = G.verify_actual(original.wire.transport, baseline / G.OWNER,');
witness("application_common",'runner, proof = load(ROOT / RUNNER, "smallreduce_original_runner", value[RUNNER])');
witness("application_common",'protocol_proof = verify_actual(wire, ROOT / PROTOCOL, value[PROTOCOL],');
witness("application_common",'owner_proof = verify_actual(wire.transport, ROOT / OWNER, value[OWNER])');
witness("application_common",'compiled = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)');
witness("original_common",'compiled = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)');
witness("application_native",'original, wire, cas, original_code = G.runner_modules()');
witness("application_native",'**original_code');
const roles={runner:"tests/rankn_expand_v1/run.py",protocol:"tests/differentiable_view_native_review/protocol.py",owner:"tests/differentiable_view_native_review/owner_client.py"};
let comparedLeaves=0,matchedLeaves=0,totalCodeObjects=0,totalTopLevelFunctions=0;
function compare(a,b,path,differences){
 if(a===null||b===null||typeof a!=="object"||typeof b!=="object"){comparedLeaves++;if(Object.is(a,b))matchedLeaves++;else differences.push({path,expected:a,actual:b});return;}
 if(Array.isArray(a)!==Array.isArray(b)){differences.push({path,expected:a,actual:b,kind:"container-kind"});return;}
 const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
 if(!same(ak,bk)){differences.push({path,expected_keys:ak,actual_keys:bk,kind:"complete-key-census"});return;}
 for(const k of ak)compare(a[k],b[k],path.concat(Array.isArray(a)?Number(k):k),differences);
}
function visitCodes(value,path,rows){
 if(value===null||typeof value!=="object")return;
 if(!Array.isArray(value)&&Object.hasOwn(value,"code")){
  check(same(Object.keys(value),["code"]),"typed complete CodeType wrapper "+JSON.stringify(path));
  check(same(Object.keys(value.code).sort(),[...fields].sort()),"all nineteen exact CodeType fields "+JSON.stringify(path));
  rows.push({path:path.concat("code"),value:value.code});
 }
 for(const [k,v]of Object.entries(value))visitCodes(v,path.concat(Array.isArray(value)?Number(k):k),rows);
}
function at(root,path){let v=root;for(const k of path)v=v[k];return v;}
function replace(root,path,oldValue,newValue){let v=root;for(let i=0;i<path.length-1;i++)v=v[path[i]];check(same(v[path.at(-1)],oldValue),"diagnostic exact prior metadata value");v[path.at(-1)]=newValue;}
function hex(s){return Array.from(U.utf8(s),v=>v.toString(16).padStart(2,"0")).join("");}
const roleRows=[],allDifferences=[];
for(const [role,relative]of Object.entries(roles)){
 const before=admission.complete_actual_original_code[role],after=native.complete_actual_code[role],custody=stage.files[relative],expectedSource=contract.original_stage_inputs[relative];
 check(custody&&typeof custody.original_path==="string"&&typeof custody.current_path==="string"&&custody.original_path!==custody.current_path,"exact two distinct recorded compile paths "+role);
 check(custody.original_path.endsWith("/"+relative)&&custody.current_path.endsWith("/"+relative),"same fixed relative source path "+role);
 check(same(expectedSource,SOURCE_PINS[role])&&same(pin(source[role]),expectedSource)&&same(custody.identity,expectedSource),"full fixed original source bytes / contract / staging "+role);
 const originalRead=admission.complete_source_reads[custody.original_path],currentRead=native.captured_input_reads[custody.current_path];
 check(originalRead&&currentRead&&same(originalRead.identity,expectedSource)&&same(currentRead.identity,expectedSource),"actual source and native complete source identities "+role);
 check(same(originalRead.physical,custody.original_physical)&&same(currentRead.physical,custody.current_physical),"separate original and staged physical custody stays exact "+role);
 check(same(Object.keys(before).sort(),Object.keys(after).sort()),"complete actual source/native top-level code census "+role);
 check(!same(before,after),"unmodified original direct proof equality actually rejects "+role);
 const expectedCodes=[],actualCodes=[],differences=[];visitCodes(before,[],expectedCodes);visitCodes(after,[],actualCodes);
 check(same(expectedCodes.map(x=>x.path),actualCodes.map(x=>x.path)),"complete nested CodeType paths "+role);
 compare(before,after,[],differences);
 const forward=clone(before),reverse=clone(after),codeRows=[];
 for(let i=0;i<expectedCodes.length;i++){
  const e=expectedCodes[i],a=actualCodes[i],path=e.path.concat("co_filename","value");
  check(same(e.value.co_filename,{type:"str",value:custody.original_path})&&same(a.value.co_filename,{type:"str",value:custody.current_path}),"exact recorded original and staged co_filename "+role+" "+i);
  check(same(e.value.co_code,a.value.co_code),"complete original/native bytecode bytes "+role+" "+i);
  const fieldEquality=fields.map(field=>({field,unchanged_without_any_mapping:same(e.value[field],a.value[field])}));
  codeRows.push({code_path:e.path,qualname:e.value.co_qualname,complete_field_equality:fieldEquality,exact_original_filename:e.value.co_filename,exact_native_filename:a.value.co_filename});
  replace(forward,path,custody.original_path,custody.current_path);replace(reverse,path,custody.current_path,custody.original_path);
 }
 check(differences.length===expectedCodes.length,"one terminal filename difference per complete CodeType "+role);
 for(const d of differences){
  check(d.path.slice(-2).join(".")==="co_filename.value"&&d.expected===custody.original_path&&d.actual===custody.current_path,"all terminal differences are exact staged filenames "+role);
  const row={role,relative_source:relative,...d,expected_UTF8_identity:pin(d.expected),actual_UTF8_identity:pin(d.actual),expected_UTF8_hex:hex(d.expected),actual_UTF8_hex:hex(d.actual)};
  allDifferences.push(row);
 }
 check(same(forward,after)&&same(reverse,before),"diagnostic-only exact staged-path mapping / inverse covers the whole proof "+role);
 totalCodeObjects+=expectedCodes.length;totalTopLevelFunctions+=Object.keys(before).length;
 roleRows.push({role,relative_source:relative,source_identity:expectedSource,complete_actual_staging_record:custody,complete_actual_source_read:originalRead,complete_actual_native_read:currentRead,complete_source_admission_CodeType_proof:before,complete_actual_native_CodeType_proof:after,original_whole_proofs_equal:false,top_level_function_count:Object.keys(before).length,complete_nested_CodeType_count:expectedCodes.length,complete_original_nineteen_field_comparisons:codeRows,difference_count:differences.length,diagnostic_forward_path_mapping_exact:true,diagnostic_reverse_path_mapping_exact:true});
}
check(totalCodeObjects===51&&totalTopLevelFunctions===47&&allDifferences.length===51,"actual full three-role population 47 functions / 51 code objects / 51 filename values");
return{schema:"heptatorch.saved622.actual-original-code-metadata-diagnosis.v1",status:"CONFIRMED_HOST_CODE_METADATA_COMPARISON_MISMATCH_ONLY",check_count:checks.length,checks,complete_original_report_identities:RAW_PINS,complete_lossless_parse_statistics:Object.fromEntries(Object.entries(parsed).map(([k,v])=>[k,v.stats])),complete_frozen_source_identities:SOURCE_PINS,complete_source_path_witnesses:sourceWitnesses,original_failure_preserved:failure,complete_role_diagnostics:roleRows,complete_terminal_differences:allDifferences,complete_original_19_CodeType_fields:fields,total_top_level_functions:totalTopLevelFunctions,total_CodeType_objects:totalCodeObjects,compared_terminal_values:comparedLeaves,unchanged_terminal_values:matchedLeaves,different_terminal_values:allDifferences.length,all_terminal_differences_are_exact_baseline_to_staged_co_filename_values:true,all_original_source_bytes_equal_fixed_contract:true,diagnostic_mapping_only:true,semantic_checker_modified:false,semantic_checker_rerun:false,numeric_or_Owner_case_checks_rerun:false,archived_code_executed:false,Python_executed:false,native_executed:false,VM_executed:false,Torch_executed:false,refs_written:false,original_application_conclusion_not_reclassified:true,full_application_semantic_qualification:"FAIL_BEFORE_CASE_COMPARISONS_PRESERVED",proposed_future_review_boundary:"A future receiver correction must retain all nineteen fields, bind each exact source/staged filename to the complete unchanged file and original staging custody, recursively compare all code constants, and retain the first failed attempt. This diagnostic does not implement or run that correction."};
}
return diagnoseSaved6OriginalCodeMetadata;
