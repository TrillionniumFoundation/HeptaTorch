async function reviewNative17Window4SeparateBridge(input,identity){
"use strict";
const NS="tools/rankn_double_matmul17_window4_recovery_host_v1",PRODUCER="tools/rankn_double_matmul17_window4_recovery_v1",PINS={
  "tools/explicit2492_short32_failure_recovery_v1/recover.py": {
    "bytes": 51045,
    "sha256": "b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507"
  },
  "tools/scoped_complete2487_binary_pure_values_v1/receive.py": {
    "bytes": 37225,
    "sha256": "8aa9b145e77f22bb600886982cdedb6c8023765df0b181a3bc4b49c60404e8c2"
  },
  "tools/current_f32_small_reduce_failure_recovery_v1/receive.py": {
    "bytes": 70540,
    "sha256": "090ecf3932305631fe95d73bca71017f346aa1581ec49e4222669c2f1f4ac0ab"
  },
  "tools/current_f32_small_reduce_failure_recovery_v1/source-contract.json": {
    "bytes": 67266,
    "sha256": "f5f6382cdf3ef99b9af33c1f2dce83caf4096a81a6c3792b18ac0041cd7d570b"
  },
  "tools/current_f32_small_reduce_failure_recovery_v1/README.md": {
    "bytes": 7364,
    "sha256": "f6d1194de439dfecd5a3ff2fb5b71579ad2d3e3d4ab67ebf188ae3aff7ed885d"
  },
  "tools/current_f32_small_reduce_failure_recovery_v1/actual-owner69-failure.json": {
    "bytes": 629105,
    "sha256": "071325bf4e5cf77f2bf9a38db3be2ddc891527074df6e187ede7fb15c715b448"
  },
  "tools/current_f32_small_reduce_failure_recovery_v1/source-edits.json": {
    "bytes": 165714,
    "sha256": "0a3105db049a3d668bbf3424521391542476b2765dd07cfb9e14421ceec1ed7a"
  },
  ".github/workflows/hia-current-f32-small-reduce-failure-recovery.yml": {
    "bytes": 10165,
    "sha256": "f2660dcfab327d6f88c3cb7f91f7116e973ca1c83f937692460c8b1cf2607b49"
  },
  "tools/whole_payload_host_v2/dependencies.json": {
    "bytes": 11642,
    "sha256": "88197775b17eb7910bb0636e9810b1ba33ae2a25f0d9f5fa5d77494b5c19761f"
  },
  "tools/whole_payload_host_v2/streaming-sha256.js": {
    "bytes": 2750,
    "sha256": "8885be89988acbe99a1cc0fd6d19b9bcf53e1c4eaa8e867e7756414a2d1a7934"
  },
  "tools/complete_original_job_logs_host_v1/strict-json.js": {
    "bytes": 2852,
    "sha256": "92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"
  },
  "tools/complete_original_job_logs_host_v1/utf8.js": {
    "bytes": 2921,
    "sha256": "8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb"
  },
  "tools/explicit2492_short32_failure_host_v1/transport.js": {
    "bytes": 54859,
    "sha256": "338aaaa42d552d2c99731463aec55b98e652c1c3d1f959a0dac9d6a4b427bb76"
  },
  "tools/rankn_double_matmul17_proof_parts_v2/receive.py": {
    "bytes": 93983,
    "sha256": "10f0054631d12a969e8f83ecd3dd54fde8603b7f3e640d6369e4aa45b776dab6"
  },
  "tools/rankn_double_matmul17_proof_parts_v2/source-contract.json": {
    "bytes": 68882,
    "sha256": "184b2cf0d165d37508c22ff5669a50b92d98c8b1c0c60406f8afc30edc74d8b7"
  },
  "tools/rankn_double_matmul17_proof_parts_v2/actual-failure.json": {
    "bytes": 211179,
    "sha256": "f1bd85b8225ec41521548e0f0aaf2dc0429c372e9ec569c4333a733f6e299330"
  },
  "tools/rankn_double_matmul17_proof_parts_v2/README.md": {
    "bytes": 3569,
    "sha256": "02adda1098bab9eb95439772e3579dc0546525d9c1e3e4871c737a1fffe34c9f"
  },
  "tools/rankn_double_matmul17_proof_parts_v2/original-window-receiver.py": {
    "bytes": 68324,
    "sha256": "75300eb6870e23bfa8941decd5cfafd39f54a1ffd514c1ad8a8a33834053fd95"
  },
  "tools/rankn_double_matmul17_proof_parts_v2/source-ledger.json": {
    "bytes": 259514,
    "sha256": "96aaf964faeea066b20a4b25043811b41c711742522e92fa1bfa81b3a2da889a"
  },
  ".github/workflows/hia-rankn-double-matmul17-proof-parts.yml": {
    "bytes": 24740,
    "sha256": "c5f0c6fdbd290ee5b15585c6fef572a5ba4d806790f8f104095c145c7c6c5baf"
  },
  "tools/rankn_double_matmul17_window4_recovery_v1/receive.py": {
    "bytes": 20937,
    "sha256": "43bfd1eac690c2aa71d1743a7c28f62c2d940db0816d295ef61a557c701782ce"
  },
  "tools/rankn_double_matmul17_window4_recovery_v1/derived-window.py": {
    "bytes": 94668,
    "sha256": "5667e2c6ced3a307e3964f793e8d51324b7cbb2c794b2e17606525e668ce4a8d"
  },
  "tools/rankn_double_matmul17_window4_recovery_v1/source-contract.json": {
    "bytes": 5274,
    "sha256": "d44ff42bec9a5d4114b2cd429ac4f18e3cd14149aa7a2392f5b61b3766417967"
  },
  "tools/rankn_double_matmul17_window4_recovery_v1/derived-window-ledger.json": {
    "bytes": 103422,
    "sha256": "b939ef702594828d71802d898d327e6a1acd757f7df46e5ec1e98cc626af006f"
  },
  "tools/rankn_double_matmul17_window4_recovery_v1/original-failure.json": {
    "bytes": 87135,
    "sha256": "157d70fdf412d29ec8833b0799b3a4c359518894ab8ae956f79fdfb1dddf5d52"
  },
  "tools/rankn_double_matmul17_window4_recovery_v1/README.md": {
    "bytes": 4268,
    "sha256": "0bf84271987281e5a5be31f0d41e6c73c91716cdbacca85b4963c0fd1f53f8ec"
  },
  "tools/rankn_double_matmul17_window4_recovery_v1/source-manifest.json": {
    "bytes": 2381,
    "sha256": "78968c196a71e8418626ae91b3c44c92b6b8a9ae4b5939724b29cb948a5ff2cc"
  },
  ".github/workflows/hia-native17-window4-recovery.yml": {
    "bytes": 10596,
    "sha256": "174add7f9bd3f748ece9ba152b63dfbfe7568431d9bad04bdb696a8e4b1d0eaf"
  },
  "tools/rankn_double_matmul17_window4_recovery_host_v1/receive.js": {
    "bytes": 123720,
    "sha256": "f019d3d34e5f055c979aa7be706725730cfea134b4c7c6344cb2e43f54de6af4"
  },
  "tools/rankn_double_matmul17_window4_recovery_host_v1/host-source-ledger.json": {
    "bytes": 159063,
    "sha256": "600bc191c7f9b74c8f2f46fbb47fe9952fde86fc75915d20d775b4397a5f38b7"
  },
  "tools/rankn_double_matmul17_window4_recovery_host_v1/identity.js": {
    "bytes": 2494,
    "sha256": "df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"
  },
  "tools/rankn_double_matmul17_window4_recovery_host_v1/original-host-receive.js": {
    "bytes": 91466,
    "sha256": "804e4ff04e74576d97fed8a0b25a45d42127b62930e369aeadca53f2fd59d8a6"
  },
  "tools/rankn_double_matmul17_window4_recovery_host_v1/original-semantic-review.js": {
    "bytes": 20943,
    "sha256": "bf1e07df5a42a8832626e5e00dea5b232634fb8c7c1b20f60e98920e630ab063"
  },
  "tools/rankn_double_matmul17_window4_recovery_host_v1/README.md": {
    "bytes": 5193,
    "sha256": "f783888275a26e09ce3b93c8c0f9a29c4409c4119f7008b880740653b5066b3b"
  },
  "tools/rankn_double_matmul17_window4_recovery_host_v1/dependencies.json": {
    "bytes": 12762,
    "sha256": "06c8c737d9077441deff41e816e388e8d469a95a5e4b2b36fdf258da447bb05b"
  },
  "tools/rankn_double_matmul17_window4_recovery_host_v1/load.js": {
    "bytes": 5543,
    "sha256": "95936c9bdae0c619b84d0c04fafc331851d57287cc78db32d3602f5b1d081e0c"
  }
};

 const result={schema:"heptatorch.native17.window4.separate-host-source-review.v1",checks:[],refusals:[]};
 const canon=x=>x&&typeof x==="object"?(Array.isArray(x)?x.map(canon):Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])]))):x;
 const equal=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 function check(label,ok,detail){if(!ok)throw Error(label);result.checks.push({label,passed:true,...(detail===undefined?{}:{detail})});}
 const raw=input.complete_sources;
 check("all36 complete static inputs",equal(Object.keys(raw).sort(),Object.keys(PINS).sort()));
 for(const[name,pin]of Object.entries(PINS))check("whole input "+name,equal(identity(raw[name]),pin));
 const old=raw[NS+"/original-host-receive.js"],now=raw[NS+"/receive.js"],ledger=JSON.parse(raw[NS+"/host-source-ledger.json"]);
 function inverse(rec,current){
  let v=rec.complete_original_source;check("complete original inverse input",equal(identity(v),rec.input));
  for(const e of rec.edits){
   check("whole edit starts at input",equal(identity(v),e.input));
   const positions=[];let at=0;while((at=v.indexOf(e.before,at))>=0){positions.push(at);at+=e.before.length;}
   check("all exact literal edit coordinates",positions.length===e.count&&equal(e.positions,positions.map((p,i)=>({before_byte_offset:p,after_byte_offset:p+i*(e.after.length-e.before.length)}))));
   v=v.split(e.before).join(e.after);check("complete literal edit result",equal(identity(v),e.output));
  }
  check("entire derived result",v===current&&equal(identity(v),rec.output));
  let global=v,coords=v;
  for(const e of [...rec.edits].reverse()){
   check("complete global reverse population",global.split(e.after).length-1===e.count);
   global=global.split(e.after).join(e.before);
   for(const p of [...e.positions].reverse()){
    check("complete coordinate reverse population",coords.slice(p.after_byte_offset,p.after_byte_offset+e.after.length)===e.after);
    coords=coords.slice(0,p.after_byte_offset)+e.before+coords.slice(p.after_byte_offset+e.after.length);
   }
   check("both entire inverse stage identities",equal(identity(global),e.input)&&equal(identity(coords),e.input));
  }
  check("both whole inverses restore every original byte",global===coords&&coords===rec.complete_original_source);
  return{input:rec.input,output:rec.output,edits:rec.edits.length,whole_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true};
 }
 result.whole_host_inverse=inverse(ledger.complete_host_derivation,now);
 const originalPrefix="function createNative17FailureReportWindows(identity){",newPrefix="function createNative17Window4SeparateRecovery(identity){";
 const oldReturn="return Object.freeze({admitSources,receivePreparation,receiveWindow,finish,receiveAll,controls});";
 const oldBody=old.slice(originalPrefix.length,old.indexOf(oldReturn));
 check("all original inner bytes remain one unchanged exact span",now.startsWith(newPrefix+oldBody));
 check("all old helpers and public APIs preserved",ledger.old_original_helpers_and_APIs_unchanged===true&&oldBody===now.slice(newPrefix.length,newPrefix.length+oldBody.length));
 result.function_inverses=[];
 for(const rec of[ledger.complete_window_function_derivation,ledger.complete_finish_function_derivation]){
  let v=rec.complete_original_source;for(const e of rec.edits)v=v.split(e.before).join(e.after);
  check("complete original function belongs to original host",old.includes(rec.complete_original_source));
  check("complete new function belongs to current host",now.includes(v));result.function_inverses.push(inverse(rec,v));
 }
 check("exact12 window origin edits",ledger.complete_window_function_derivation.edits.length===12);
 check("exact8 finalizer origin edits",ledger.complete_finish_function_derivation.edits.length===8);
 check("entire original semantic reader unchanged",equal(identity(raw[NS+"/original-semantic-review.js"]),ledger.original_semantic_reviewer)&&equal(identity(raw[NS+"/original-semantic-review.js"]),{bytes:20943,sha256:"bf1e07df5a42a8832626e5e00dea5b232634fb8c7c1b20f60e98920e630ab063"}));
 const dep=JSON.parse(raw[NS+"/dependencies.json"]);
 check("all34 immutable dependency locators",Object.keys(dep.sources).length===34&&Object.values(dep.sources).every(v=>v.repository==="TrillionniumFoundation/HeptaTorch"&&/^[0-9a-f]{40}$/.test(v.blob)));
 const roles={};for(const row of Object.values(dep.sources))roles[row.role]=(roles[row.role]??0)+1;
 check("20 original8 producer6 host complete sources",equal(roles,{original:20,recovery:8,host:6}));
 const reads=[];
 const load=new Function("return ("+raw[NS+"/load.js"]+");")();
 const loaded=await load(async(path,want,locator)=>{
  check("default loader immutable read "+path,typeof raw[path]==="string"&&equal(identity(raw[path]),want)&&locator.repository==="TrillionniumFoundation/HeptaTorch"&&/^[0-9a-f]{40}$/.test(locator.blob));
  reads.push({path,identity:want,blob:locator.blob});return raw[path];
 },identity);
 check("all35 default reads including manifest",reads.length===35&&new Set(reads.map(v=>v.path)).size===35);
 check("default load admits source only",loaded.actual_preparation_received===false&&loaded.actual_window_received===false&&loaded.original_generic_controls_reexecuted===false);
 const receiver=loaded.receiver,cap=loaded.recoveryAdmitted;
 const actual=receiver.inspectOriginalFailure(cap,{complete_original_official:input.complete_original_official});
 check("actual original failure accepted without reclassification",actual.status==="PASS_FIXED_ORIGINAL_FAILURE_ONLY_RECOVERY_PENDING"&&actual.complete_original_run.id===50358303128&&actual.complete_original_run.conclusion==="failure"&&actual.complete_original_failed_job.id===155408541971&&actual.complete_original_failed_job.conclusion==="failure"&&actual.original_window4_artifact_present===false&&actual.new_recovery_received===false&&actual.original_failure_reclassified===false);
 check("only five original successful jobs and7 real artifacts",actual.complete_successful_window_jobs.length===5&&actual.complete_original_artifacts.length===7);
 result.complete_default_reads=reads;result.complete_source_admission=cap;result.complete_actual_original_failure_inspection=actual;

 function reject(label,fn){
  let reason=null;try{fn();}catch(e){reason=String(e.message??e);}
  check("refused "+label,typeof reason==="string"&&reason.startsWith("Native17 complete report windows: "));
  result.refusals.push({label,reason,synthetic_metadata_mutation_only:true,Owner_data_constructed_or_modified:false,actual_new_execution:false});
 }
 function altered(kind,fn){const maps={...input.complete_original_official},value=JSON.parse(maps[kind]);fn(value);maps[kind]=JSON.stringify(value);return maps;}
 reject("old receiving failure cannot become success",()=>receiver.inspectOriginalFailure(cap,{complete_original_official:altered("run",x=>{x.conclusion="success";})}));
 reject("old window4 failure cannot become success",()=>receiver.inspectOriginalFailure(cap,{complete_original_official:altered("jobs",x=>{x.jobs.find(j=>j.id===155408541971).conclusion="success";})}));
 reject("failed original job cannot disappear",()=>receiver.inspectOriginalFailure(cap,{complete_original_official:altered("jobs",x=>{x.jobs=x.jobs.filter(j=>j.id!==155408541971);x.total_count=x.jobs.length;})}));
 reject("original handoff cannot be renamed attempt2",()=>receiver.inspectOriginalFailure(cap,{complete_original_official:altered("artifacts",x=>{x.artifacts.find(a=>a.id===17261616827).name="native17-complete-report-windows-50358303128-2";})}));
 reject("original failed origin is not a separate recovery",()=>receiver.inspectRecoveryOrigin(cap,{complete_recovery_official:input.complete_original_official,expected_recovery_run:50358303128,expected_recovery_head:"8fafa9b245784c34829e4a192eb52e045af1c456"}));
 const recoveryInputs=Object.fromEntries(Object.entries(dep.sources).filter(([,v])=>v.role==="recovery").map(([name])=>[name,raw[name]]));
 reject("changed complete recovery wrapper is not admitted",()=>receiver.admitRecoverySources(loaded.admitted,{...recoveryInputs,[PRODUCER+"/receive.py"]:recoveryInputs[PRODUCER+"/receive.py"]+"\n"}));
 for(const text of[
  'const recoveryAdmissions=new WeakMap(),recoverySessions=new WeakMap();',
  'm.windows.get(4).conclusion==="failure"&&recovery.run.conclusion==="success"',
  'run.status==="completed"&&run.conclusion==="success"',
  'run.id===expectedRun&&run.head_sha===expectedHead',
  'expectedRun!==50358303128&&expectedRun!==r.s.contract.run_id',
  'jobs.total_count===1&&jobs.jobs.length===1',
  'arts.total_count===1&&arts.artifacts.length===1',
  'completeJob({workflow:r.workflow},job,"recover_window4")',
  'proof.complete_original_source_proof',
  'Object.keys(all).length===Object.keys(originalRows).length+8',
  'pin(text,execution.source_proof,"whole executed source proof")',
  'completeOriginalTerminal(s,r,args.complete_original_official)',
  'custody.status==="PASS_COMPLETE_ORIGINAL_RUN_HANDOFF_CUSTODY"',
  'originalMetadata.artifacts.some(a=>eq(a,st.artifact))',
  'need(n===4&&n<info.groups.length',
  'complete_original_failed_job_log:r.evidence.complete_failed_job_log',
  'actual_total_jobs:8,actual_original_job_count:7,actual_recovery_job_count:1',
  'original_failed_job_replaced_or_reclassified:false',
  'whole_original_native_archive_received_in_host:false',
  'original_failure_reclassified:false,full_pytorch_rewrite_complete:false',
  'const initial=await args.final_metadata();',
  'received=await receiveRecoveryWindow(prepared.session',
  'received=await receiveWindow(prepared.session',
  'for(const i of[0,1,2,3,5])'
 ])check("strict bridge source interface "+text,now.includes(text));
 check("all original stream limits remain in untouched whole host",oldBody.includes('const pop=binaryPopulation(rows,allowed,4194304)')&&oldBody.includes('completeRaw<=201326592')&&oldBody.includes('names.length<=384')&&oldBody.includes('"exact complete original prepared encoding"'));
 check("original durable write readback and whole SHA preserved",oldBody.includes('await preservePart(st,part,got.bytes,args.persist_part)')&&oldBody.includes('"every original logical file byte through exact whole SHA256"'));
 result.status="PASS_STRICT_TWO_ORIGIN_SOURCE_AND_ORIGINAL_FAILURE_CONTROLS_ONLY";
 result.check_count=result.checks.length;result.refusal_count=result.refusals.length;
 result.complete_source_identities=PINS;result.original_generic_controls_rerun=false;
 result.complete_receiving_run=null;result.complete_new_recovery_metadata=null;
 result.preparation_received_here=false;result.original_window_payloads_received_here=false;result.new_window4_received_here=false;
 result.original_receiving_failure_reclassified=false;result.original_native_case15_expected7_actual9_unchanged=true;
 result.Python_executed=false;result.native_executed=false;result.Torch_executed=false;result.public_qualification="HOLD";
 return result;
}

