function reviewSaved6ExactStagedCodeCorrection(input,U){
"use strict";
const PINS={
  "original_semantic": {
    "blob": "2a62be41c73bdb0c140cbebd6a3a0170a35916e5",
    "bytes": 26270,
    "sha256": "a34542a8b65993a7f8bba88ed4f08887030bfd8e5bed6c3430b1d194589fabdb"
  },
  "current_semantic": {
    "blob": "61988e1aa1333be4da380d62253d1eba5e4bf64c",
    "bytes": 34195,
    "sha256": "4f83fc972655c976665bf354c2b8ccef500ff0181004fdaddc6dd2f7e77bbeba"
  },
  "helper": {
    "blob": "1224246b3ccaa7fd92eea4b537134ff637cd3862",
    "bytes": 7526,
    "sha256": "a70f50a5565e1a3a5b81661a95a2bcee9c1f43eb92143a490b3876a072a238ab"
  },
  "semantic_ledger": {
    "blob": "6b97f757c2661f80b0401e239982b882c1d0bf26",
    "bytes": 11307,
    "sha256": "d189bdfa172b32c71d0723c45b8437709084dbf96c915fa8d356f2f37db08adc"
  },
  "original_manifest": {
    "blob": "7d314b96f1522cb49d308d4dba54aee0493e319e",
    "bytes": 21484,
    "sha256": "394771282847aab99cf7026ec6e26e82b340f570facc15a3e1dc0f5ed2427334"
  },
  "current_manifest": {
    "blob": "41e3eb5315b892f471443b2a67e7961fbcd5d7ab",
    "bytes": 21484,
    "sha256": "6f2bc5789f7d8f3bb3c55859b8d76214e8d5ddbb535d71a532dd2ae915426001"
  },
  "original_prepare": {
    "blob": "cfdb47dbe05a66d826aed502cb37e4989d29917f",
    "bytes": 4345,
    "sha256": "087223ef324d2587c1fed51d626aab35bb2e01a663e8eb3ff18132731a2352e2"
  },
  "current_prepare": {
    "blob": "5f542e2380c4f0211efefac03bd3ffe37bad059f",
    "bytes": 4345,
    "sha256": "0aa8fa05742b64d6c8af45b4e94b13d78bcfc8677829e3b54d14e76162f95259"
  },
  "prepare_ledger": {
    "blob": "470d0d073c63d14c6ad9e9a8d7abb365b731a54b",
    "bytes": 2185,
    "sha256": "915ec99c31f381f41d74f6090092ab4df2ff9b7cd9adaa6a7c1ce17add57f064"
  },
  "data_core": {
    "blob": "a1318ac2dc316b07d86766b1c78b368e0ecc81ea",
    "bytes": 10039,
    "sha256": "a1b830e6866b474d234ac5aa16b6d74461101ba471a0aa1a396c4791a4d3ab67"
  },
  "custody": {
    "blob": "ae118e08d53d0c75920d9d408a83abcf86b4b299",
    "bytes": 20746,
    "sha256": "b086f7dea0a6fd3a54e4bbbae9f26dbdb0290ec1c0ba95b54c5745a496791765"
  },
  "utf8": {
    "blob": "0818d7a67e16fccc0c25aef21639e698082bfe11",
    "bytes": 2921,
    "sha256": "8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb"
  },
  "json": {
    "blob": "851945886d191bd33ef28657c50041462abdf29b",
    "bytes": 2852,
    "sha256": "92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"
  },
  "contract": {
    "blob": "681d8451ce9f343c06e80ca9264ff6c7890e3b3d",
    "bytes": 62593,
    "sha256": "59796bdb7e81679cbaf926682beb5d759a199d8f4d958b6d73d7e20736f3d44f"
  },
  "original_common": {
    "blob": "f44fd9c828a35282d80af7c3e08fdf2eaf5b0cd9",
    "bytes": 9237,
    "sha256": "ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"
  },
  "application_common": {
    "blob": "8d88f3397525ea0553cb0908a367f34b98b7e24f",
    "bytes": 11754,
    "sha256": "92d487b5a44f47ac00a58bcd78616711ef3fd2be9fef7488bcceb8b451d76acf"
  },
  "application_check": {
    "blob": "2b990b304279fa7babdbf7696eff562861755022",
    "bytes": 25780,
    "sha256": "8a34db8e36cd70326f3e9a81f8b42755f09249209bf7ac6982805a5b68259fcb"
  },
  "application_native": {
    "blob": "0cc1225049d59257db5812d2ffc475ebd62a6710",
    "bytes": 17406,
    "sha256": "58be2b7dc1d191c45c38f834df97f0e1b252e6fdc0b8b6a9e46a97d128cdf316"
  },
  "runner": {
    "blob": "2ca0612efcddf719f00a31aa2908a82828e5c2db",
    "bytes": 15155,
    "sha256": "46fc0e34d248edc292291507efd775c2204178b46f866dffa332d6eeca105bab"
  },
  "protocol": {
    "blob": "89bae4e52991554e40824eb4abdafe2f6f9a29b7",
    "bytes": 4215,
    "sha256": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
  },
  "owner": {
    "blob": "be3c2f608bea3971be3e0bd72a1322f5f64f2106",
    "bytes": 9780,
    "sha256": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
  }
};
const checks=[],need=(value,label)=>{checks.push({check:label,passed:!!value});if(!value)throw Error("Saved6 staged-code source review: "+label);};
const id=raw=>U.identity(raw),pinSame=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
need(Object.keys(input.complete_sources).sort().join("|")===Object.keys(PINS).sort().join("|"),"all21 complete frozen source inputs");
for(const [name,p]of Object.entries(PINS))need(typeof input.complete_sources[name]==="string"&&pinSame(id(input.complete_sources[name]),{bytes:p.bytes,sha256:p.sha256}),"whole frozen source "+name);
const S=input.complete_sources;
need(pinSame(id(input.complete_diagnostic_raw),{bytes:939388,sha256:"971ea83158e8a005dce93d7efc3216e46a50e286cde7e66cbd60c20d5fa2b0e5"}),"entire root-replayed original metadata diagnosis");
need(pinSame(id(input.complete_first_failure_raw),{bytes:10037,sha256:"b34d85aa72fe286039a4f24877ba1ea6c370969fd24c3bee401f79c8433efc26"}),"whole original actual first semantic failure");
const UTF8=new Function(S.utf8+"\nreturn createStrictUtf8;")()(),J=new Function(S.json)();
const D=new Function(S.data_core)()(U,J,UTF8,Object.freeze({}));
const C=D.parse(UTF8.encode(S.contract)),Custody=new Function(S.custody)()(D,UTF8,{contract:C});
const same=D.same,eq=(label,a,b)=>need(same(a,b),label),clone=v=>{if(v===null||typeof v!=="object")return v;if(Array.isArray(v))return v.map(clone);const out=Object.create(null);for(const [k,x]of Object.entries(v))out[k]=clone(x);return out;};
const ledger=JSON.parse(S.semantic_ledger),prepareLedger=JSON.parse(S.prepare_ledger);
let forward=S.original_semantic;
need(ledger.complete_edits.length===3,"exact three semantic source edits");
for(const [i,e]of ledger.complete_edits.entries()){
 eq("entire semantic before edit "+i,id(forward),e.original);
 need(forward.split(e.before).length===2&&forward.indexOf(e.before)===e.source_offsets[0]&&e.count===1,"unique semantic source coordinate "+i);
 const after=forward.replace(e.before,e.after);eq("entire semantic after edit "+i,id(after),e.current);
 need(after.split(e.after).length===2&&after.indexOf(e.after)===e.target_offsets[0],"unique semantic target coordinate "+i);
 need(after.replace(e.after,e.before)===forward&&after.slice(0,e.target_offsets[0])+e.before+after.slice(e.target_offsets[0]+e.after.length)===forward,"whole global and coordinate inverse "+i);
 forward=after;
}
need(forward===S.current_semantic,"entire new semantic source regenerated");
let reverse=S.current_semantic;
for(const e of [...ledger.complete_edits].reverse())reverse=reverse.replace(e.after,e.before);
need(reverse===S.original_semantic,"entire semantic source inverse");
need(ledger.complete_edits[0].after===S.helper+ledger.complete_edits[0].before&&S.current_semantic.split(S.helper).length===2,"reviewed helper inserted exactly once without secondary copy");
const oldManifest=JSON.parse(S.original_manifest),newManifest=JSON.parse(S.current_manifest);
need(oldManifest.files.length===56&&newManifest.files.length===56&&new Set(newManifest.files.map(x=>x.blob)).size===56,"all original56 input roles remain unique");
const changed=[];
for(let i=0;i<56;i++){if(!same(oldManifest.files[i],newManifest.files[i]))changed.push(i);else need(true,"whole unchanged original input row "+i);}
need(changed.length===1&&oldManifest.files[changed[0]].role==="module:semantic-reader","only complete semantic reader input changes");
const row=newManifest.files[changed[0]];
eq("exact complete new semantic pin",{blob:row.blob,bytes:row.bytes,sha256:row.sha256},PINS.current_semantic);
const restoredManifest=clone(newManifest);restoredManifest.files[changed[0]]=clone(oldManifest.files[changed[0]]);
eq("all complete original manifest fields restored",restoredManifest,oldManifest);
const pe=prepareLedger.complete_prepare_edit;
need(S.original_prepare.split(pe.before).length===2&&S.current_prepare.split(pe.after).length===2&&S.original_prepare.replace(pe.before,pe.after)===S.current_prepare&&S.current_prepare.replace(pe.after,pe.before)===S.original_prepare,"whole prepare single-pin forward and inverse");
need(pe.before==="const expectedManifest="+JSON.stringify(id(S.original_manifest))+";"&&pe.after==="const expectedManifest="+JSON.stringify(id(S.current_manifest))+";","prepare binds exact complete old/new manifest identities");
need(S.original_prepare.slice(S.original_prepare.indexOf("const m=JSON.parse(manifestRaw);"))===S.current_prepare.slice(S.current_prepare.indexOf("const m=JSON.parse(manifestRaw);")),"all original56 admission logic and receive API byte-identical");
const tail='  stage="complete-native-pure-trajectories";';
need(S.original_semantic.indexOf(tail)>0&&S.original_semantic.slice(S.original_semantic.indexOf(tail))===S.current_semantic.slice(S.current_semantic.indexOf(tail)),"entire original22 numerical/Owner/refusal/reference/failure tail byte-identical");
need(S.current_semantic.includes('return Object.freeze({requirements,receive});'),"original receiver public API unchanged");
const sourceReadAt=S.current_semantic.indexOf('readCustody.ingest("source-admission",sourceAdmission.complete_source_reads);'),callAt=S.current_semantic.indexOf('  const originalCodeStaging=[];'),saveAt=S.current_semantic.indexOf('await save("complete-original-source-evidence.json"');
need(sourceReadAt>0&&callAt>sourceReadAt&&saveAt>callAt&&saveAt<S.current_semantic.indexOf(tail),"exact original custody precedes corrected comparison and durable evidence");
need(S.current_semantic.includes("native.captured_input_reads,processes.staged_repository")&&S.current_semantic.includes("original_CodeType_metadata_equal_without_staging:originalCodeStaging.every(row=>row.original_whole_proofs_equal_without_staging)")&&!S.current_semantic.includes("actual_CodeType_metadata_equal:true"),"actual path/physical inputs and original raw inequality are explicit");
for(const sourceText of[S.current_semantic,S.current_prepare])need(typeof new Function(sourceText)()==="function","complete JavaScript source factory compiles without calling receiver");
const fieldText=S.original_common.slice(S.original_common.indexOf("CODE_FIELDS = ("),S.original_common.indexOf("\n\n",S.original_common.indexOf("CODE_FIELDS = (")));
const fields=[...fieldText.matchAll(/"(co_[A-Za-z_]+)"/g)].map(x=>x[1]);
need(fields.length===19&&new Set(fields).size===19,"all nineteen original Python CodeType fields read from whole source");
need(S.application_check.includes('original, runner_code = G.load(baseline / G.RUNNER, "native22_original_runner_source_gate",')&&S.application_common.includes('runner, proof = load(ROOT / RUNNER, "smallreduce_original_runner", value[RUNNER])'),"actual source-gate baseline and native staged compile roles from complete original sources");
need(S.application_common.includes('compiled = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)')&&S.original_common.includes('compiled = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)'),"whole original compile uses the actual path as co_filename");
const diagnose=D.parse(UTF8.encode(input.complete_diagnostic_raw)),failure=D.parse(UTF8.encode(input.complete_first_failure_raw));
need(failure.status==="FAIL_COMPLETE_ORIGINAL_SEMANTIC_RECEPTION"&&failure.first_failure.message==="Saved6 semantic: entire actual original code runner"&&failure.completed_case_indexes.length===0,"original failed reception stays unchanged with no completed cases");
eq("complete original failure retained in diagnosis",failure,diagnose.original_failure_preserved);
eq("exact original CodeType field order",fields,diagnose.complete_original_19_CodeType_fields);
const roleRows=diagnose.complete_role_diagnostics;
eq("exact three original role rows",roleRows.map(x=>x.role),["runner","protocol","owner"]);
const make=new Function("need","eq","same","identity","UTF8","C","Custody","safe","bigint","canonical",S.helper+"\nreturn compareStagedOriginalCode;");
const compare=make(D.need,D.eq,D.same,D.identity,UTF8,C,Custody,D.safe,D.bigint,D.canonical);
const contexts=Object.create(null),reports=[];
function context(row){
 const r=row.complete_actual_staging_record;
 const suffix="/"+row.relative_source;need(r.current_path.endsWith(suffix),"whole original staged suffix "+row.role);
 return{role:row.role,expected:clone(row.complete_source_admission_CodeType_proof),actual:clone(row.complete_actual_native_CodeType_proof),
 staging:{files:{[row.relative_source]:clone(r)}},admissionReads:{[r.original_path]:clone(row.complete_actual_source_read)},
 nativeReads:{[r.current_path]:clone(row.complete_actual_native_read)},stagedRepository:r.current_path.slice(0,-suffix.length)};
}
function call(x){return compare(x.role,x.expected,x.actual,x.staging,x.admissionReads,x.nativeReads,x.stagedRepository);}
for(const row of roleRows){
 eq("full immutable original source bytes "+row.role,id(S[row.role]),row.source_identity);
 eq("source contract retains entire original source "+row.role,C.original_stage_inputs[row.relative_source],row.source_identity);
 const x=context(row),before=D.canonical(x),result=call(x);
 need(D.canonical(x)===before,"all original input metadata remains unmodified "+row.role);
 need(result.original_whole_proofs_equal_without_staging===false&&result.global_filename_normalization_applied===false&&result.original_metadata_modified===false,"actual original filename inequality retained "+row.role);
 eq("all nineteen fields stay represented "+row.role,result.complete_original_nineteen_CodeType_fields,fields);
 need(result.top_level_function_count===row.top_level_function_count&&result.complete_nested_CodeType_count===row.complete_nested_CodeType_count&&result.exact_staged_filename_values===row.difference_count,"entire original nested code census "+row.role);
 reports.push(result);contexts[row.role]=x;
}
const totals=reports.reduce((a,r)=>({functions:a.functions+r.top_level_function_count,codes:a.codes+r.complete_nested_CodeType_count,terminal_values:a.terminal_values+r.compared_terminal_values,unchanged:a.unchanged+r.unchanged_terminal_values,filenames:a.filenames+r.exact_staged_filename_values}),{functions:0,codes:0,terminal_values:0,unchanged:0,filenames:0});
eq("complete actual three-role47/51/3821/3770/51 metadata totals",totals,{functions:47,codes:51,terminal_values:3821,unchanged:3770,filenames:51});
for(const report of reports)for(const row of report.complete_exact_filename_comparisons){
 const original=diagnose.complete_terminal_differences.find(x=>x.role===report.role&&same(x.path,row.path));
 need(!!original&&original.expected===row.expected&&original.actual===row.actual,"every exact prior unequal filename retained "+report.role+" "+JSON.stringify(row.path));
 eq("complete expected filename bytes "+report.role,row.expected_UTF8_identity,original.expected_UTF8_identity);
 eq("complete actual filename bytes "+report.role,row.actual_UTF8_identity,original.actual_UTF8_identity);
}
const negatives=[];
function rejected(name,role,mutate){
 const x=clone(contexts[role]);mutate(x);
 const inputIdentity=id(D.canonical(x)),before=D.canonical(x);let message=null;
 try{call(x);}catch(error){message=String(error.message||error);}
 need(message!==null&&message.startsWith("Saved6 semantic:"),"reject exact metadata control "+name);
 need(D.canonical(x)===before,"rejected metadata remains unmodified "+name);
 negatives.push({name,role,complete_mutated_metadata_identity:inputIdentity,status:"REJECTED",complete_error_message:message});
}
function mutateFirst(v){
 if(v===null)return true;
 if(typeof v==="string")return v+"x";
 if(typeof v==="number")return v+1;
 if(typeof v==="bigint")return v+1n;
 if(typeof v==="boolean")return !v;
 if(Array.isArray(v)){if(v.length)v[0]=mutateFirst(v[0]);else v.push({type:"int",value:0});return v;}
 const keys=Object.keys(v);if(keys.length)v[keys[0]]=mutateFirst(v[keys[0]]);else v.extra=true;return v;
}
for(const field of fields.filter(x=>x!=="co_filename"))rejected("changed non-filename field "+field,"runner",x=>{const key=Object.keys(x.actual)[0];x.actual[key].code[field]=mutateFirst(x.actual[key].code[field]);});
rejected("expected filename not recorded original","runner",x=>{x.expected[Object.keys(x.expected)[0]].code.co_filename.value="/different/original.py";});
rejected("actual filename equals baseline instead of staged","runner",x=>{x.actual[Object.keys(x.actual)[0]].code.co_filename.value=x.expected[Object.keys(x.expected)[0]].code.co_filename.value;});
rejected("nested code filename not recorded staged","owner",x=>{const path=reports.find(r=>r.role==="owner").complete_CodeType_paths.find(r=>r.path.length>2).path;let v=x.actual;for(const k of path)v=v[k];v.co_filename.value="/different/nested.py";});
rejected("missing filename field from both proofs","protocol",x=>{const name=Object.keys(x.actual)[0];delete x.actual[name].code.co_filename;delete x.expected[name].code.co_filename;});
rejected("additional field in both CodeType bodies","protocol",x=>{const name=Object.keys(x.actual)[0];x.actual[name].code.co_extra={type:"int",value:0};x.expected[name].code.co_extra={type:"int",value:0};});
rejected("source-admission physical timestamp differs","runner",x=>{const path=Object.keys(x.admissionReads)[0];x.admissionReads[path].physical.st_ctime_ns+=1n;});
rejected("native physical inode differs","runner",x=>{const path=Object.keys(x.nativeReads)[0];x.nativeReads[path].physical.st_ino+=1;});
rejected("missing original captured read","runner",x=>{delete x.admissionReads[Object.keys(x.admissionReads)[0]];});
rejected("staging identity differs from fixed complete source","runner",x=>{x.staging.files["tests/rankn_expand_v1/run.py"].identity.sha256="0".repeat(64);});
rejected("staged process root not recorded source root","runner",x=>{x.stagedRepository="/different/staged-repository";});
rejected("original and staged point to same physical file","runner",x=>{const r=x.staging.files["tests/rankn_expand_v1/run.py"];r.current_physical=clone(r.original_physical);x.nativeReads[r.current_path].physical=clone(r.original_physical);});
rejected("actual top-level function omitted","runner",x=>{delete x.actual[Object.keys(x.actual)[0]];});
need(negatives.length===30,"eighteen non-filename fields and twelve exact custody/shape refusals");
return{
 schema:"heptatorch.saved622.exact-staged-code.source-and-actual-metadata-review.v1",
 status:"PASS_SOURCE_AND_NARROW_ACTUAL_CODE_METADATA_COMPARISON",
 check_count:checks.length,checks,
 complete_source_input_pins:PINS,
 complete_helper_comparisons:reports,
 complete_actual_metadata_population:totals,
 complete_negative_controls:negatives,
 complete_original_failure:failure,
 complete_original_diagnostic_identity:id(input.complete_diagnostic_raw),
 complete_semantic_source_edits:ledger.complete_edits,
 complete_prepare_derivation:prepareLedger,
 all_original22_numerical_Owner_and_error_logic_byte_identical:true,
 full_semantic_receiver_invoked:false,new_prepare_invoked:false,
 whole_ZIP_decoded:false,Owner_bytes_decoded:false,archived_code_executed:false,Python_executed:false,VM_executed:false,native_executed:false,Torch_executed:false,refs_written:false,
 qualification:"HOLD_PENDING_SEPARATELY_AUTHORIZED_COMPLETE_ORIGINAL_RECEPTION",
 first_actual_failure_preserved:true
};
}
return reviewSaved6ExactStagedCodeCorrection;
