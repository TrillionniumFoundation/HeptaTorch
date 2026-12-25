async function reviewActualF64Case14(IO,H) {
 const FIXED={"capture":{"path":"continuation/actual_collector_terminal_recovery_v1/activation-v691/9a65d59e708e627c96979840550597aaa5921bdd/159835252329capture.json","blob_sha":"59dd0b3089347c957d1b6693c9b800b657008c66","bytes":8228,"sha256":"a4fd53bc844393c69ec72a25eda7dc19938fc4036d020387be723542e07c5002"},"decoder":{"path":"continuation/actual_collector_terminal_recovery_v1/whole-binary-frame-v1/decode.js","blob_sha":"c68f14a0fbaecd5320ea9d30a325b64d85ce5265","bytes":4185,"sha256":"6f8ed4009b8f6f57a17681369bafbfbbf29a74e8ea6eb9e1950740bef5dd43b8"},"codec":{"blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"},"metadata":{"path":"continuation/actual_collector_terminal_recovery_v1/strict-terminal-metadata-v1/read_metadata.js","blob_sha":"245991b2ea3f21d6c48d242f0256fbf18853de04","bytes":713,"sha256":"b7a41db5615a7dc1974277a82f846ab62998046bbc74d76c4763f2e0bdfbaa4a"},"cases_source":{"blob_sha":"0e7c7995a148ef176d83c7976a3e38522d693ed7","bytes":13332,"path":"continuation/public_backward_retain_none_v1/native-v1/cases.py","sha256":"6918eb54889ad46afc5e19e95e51eda46f7c18ddfb8b14032c1b2cd2546ed1e1"}};
 const EXTRACTS=[{"path":"continuation/actual_collector_terminal_recovery_v1/actual-f64-v867/original-native-a-case14-comparison.json","blob_sha":"755a2e459e11059baa0db2e07f8ff534476170b0","bytes":15677,"sha256":"d7fe7e0cc28c7791ee5c03853fa4625afd75e0fde2db1c1e8ecdf6574f67b7ce","role":"native-a-after-comparison-at-failure"},{"path":"continuation/actual_collector_terminal_recovery_v1/actual-f64-v867/original-native-b-case14-comparison.json","blob_sha":"d86511a8e14f7cc14a604336fe2a15782fe9b8b9","bytes":15677,"sha256":"d2a7c1e26e4668a0b3ca28f1f83d45f865b55c0ef1eb4f00ff968d68897904fd","role":"native-b-after-comparison-at-failure"},{"path":"continuation/actual_collector_terminal_recovery_v1/actual-f64-v867/original-reference-case14.json","blob_sha":"6c4543c63f077456592e8db01befde4949d466a6","bytes":2307,"sha256":"e73c22f6f78cbb07ec128b9be24c83d6fc523c0f4d4cee02d8ed2de062cd468e","role":"reference-case-14"},{"path":"continuation/actual_collector_terminal_recovery_v1/actual-f64-v867/original-reference-case27.json","blob_sha":"26c192d669fae94f57c3574b7cad645b82fe8955","bytes":3485,"sha256":"8511a7580bc1f11eb28a4b15d5c12df475882d3e9915bafb77f1334a77f51db3","role":"reference-case-27"}];
 const COMPARABLE_SOURCE="def comparable(record):\n    need(record[\"status\"] == \"PASS_ACTUAL_PUBLIC_BACKWARD_CASE\", \"complete actual public case\")\n    return {name: record[name] for name in (\"case\", \"status\", \"snapshots\", \"steps\")}\n\n\n";
 const checks=[],whole_inputs=[];
 function need(ok,name){if(!ok)throw Error(name);checks.push(name);}
 function canonical(v){if(Array.isArray(v))return v.map(canonical);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])]));return v;}
 const equal=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 function sameIdentity(got,pin){return ["blob_sha","bytes","sha256"].every(k=>pin[k]===undefined||got[k]===pin[k]);}
 async function batch(pins){
  const rs=await Promise.allSettled(pins.map(pin=>IO.read(pin))),out=[];
  for(let i=0;i<rs.length;i++){if(rs[i].status!=="fulfilled")throw rs[i].reason;
   const raw=rs[i].value,id=H.identity(raw);need(sameIdentity(id,pins[i]),"whole external identity "+(pins[i].path||pins[i].blob_sha));
   whole_inputs.push({path:pins[i].path||null,...id});out.push(raw);}
  return out;
 }
 const [captureRaw]=await batch([FIXED.capture]);
 const capture=JSON.parse(captureRaw);
 need(capture.run===51705019262&&capture.job===159835252329&&capture.head==="9a65d59e708e627c96979840550597aaa5921bdd","fixed actual run job and source head");
 need(capture.log_GET_count===1&&capture.maximum_log_GETs===1&&capture.original_job_conclusion==="failure","one retained original failed terminal");
 need(capture.workflow_path===".github/workflows/hia-f64-shared-leaf-installed.yml"&&capture.job_name==="f64-leaf-version","original workflow and job");
 const helperPins=[FIXED.decoder,FIXED.codec,FIXED.metadata,FIXED.cases_source];
 const [decoderRaw,codecRaw,metadataRaw,casesSource]=await batch(helperPins);
 need(casesSource.split(COMPARABLE_SOURCE).length===2,"complete original comparison projection body");
 const codec=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder")()(H);
 const decode=Function(decoderRaw+";return decoderFactory")()(H);
 const exactMetadata=Function(metadataRaw+";return readExactTerminalMetadata")();
 const parts=capture.terminal.parts;
 need(parts.length===6&&parts.every((p,i)=>p.ordinal===i),"all six contiguous terminal parts");
 const [manifestRaw,...partBodies]=await batch([capture.terminal.manifest,...parts.map(p=>p.pin)]);
 const manifest=JSON.parse(manifestRaw);
 need(equal(manifest.whole_identity,capture.terminal.identity)&&equal(manifest.parts,parts),"complete terminal manifest and capture agree");
 let offset=0;for(let i=0;i<parts.length;i++){need(parts[i].byte_offset===offset,"whole byte offset "+i);offset+=H.identity(partBodies[i]).bytes;}
 const terminal=partBodies.join(""),terminalIdentity=H.identity(terminal);
 need(sameIdentity(terminalIdentity,capture.terminal.identity)&&terminalIdentity.bytes===2208886,"complete exact original terminal rejoined");
 const decoded=decode.decode(terminal,"OWNED_LEAF"),metadata=exactMetadata(terminal,"OWNED_LEAF",H,codec);
 need(decoded.rows.length===169&&decoded.binary.length===0&&metadata.indexes.length===54&&metadata.missing.length===117,"original complete/indexed/missing availability census");
 need(decoded.indexes.length===metadata.indexes.length&&decoded.missing.length===metadata.missing.length,"byte decoder and exact integer metadata census agree");
 const byRole=new Map(decoded.rows.map(r=>[r.role,r]));
 need(byRole.size===decoded.rows.length,"complete roles are unique");
 const parsed=new Map();let unsafeIntegerLexemes=0;
 function json(role){
  if(parsed.has(role))return parsed.get(role);
  const row=byRole.get(role);need(!!row,"whole role available "+role);
  const p=codec.parseBody(row.raw);unsafeIntegerLexemes+=p.unsafe_integer_lexemes.length;
  parsed.set(role,p.value);return p.value;
 }
 function comparable(record){need(record.status==="PASS_ACTUAL_PUBLIC_BACKWARD_CASE","original complete actual case status");return Object.fromEntries(["case","status","snapshots","steps"].map(k=>[k,record[k]]));}
 function differences(a,b,path="$"){
  if(equal(a,b))return [];
  if(a!==null&&b!==null&&typeof a==="object"&&typeof b==="object"&&Array.isArray(a)===Array.isArray(b)){
   return [...new Set([...Object.keys(a),...Object.keys(b)])].sort().flatMap(k=>differences(a[k],b[k],path+"."+k));
  }return [{path,actual:a,expected:b}];
 }
 const job=json("current-job"),workflow=json("workflow-report"),summary=json("workflow-summary");
 need(job.GITHUB_SHA===capture.head&&job.GITHUB_RUN_ID===String(capture.run)&&job.GITHUB_RUN_ATTEMPT==="1"&&job.GITHUB_JOB===capture.job_name,"actual public job context");
 need(equal(job,workflow.current_job),"whole original report uses same actual job");
 need(workflow.status==="FAIL_ACTUAL_F64_PRIVATE_LEAF_PRESERVED"&&workflow.native_numeric_qualification===false&&workflow.full_PyTorch_qualification===false,"original failure and no numerical qualification");
 need(equal(summary,codec.parseBody(byRole.get("workflow-stdout").raw).value),"original whole summary equals actual stdout");
 need(workflow.retention_failures.length===0&&workflow.native_failures.length===2,"both actual image failures retained");
 const reference=json("reference-child-report");
 need(reference.status==="PASS_ACTUAL_FIXED_TORCH_BACKWARD28_46_CHILD"&&reference.actual_Torch_executed===true&&reference.cases.length===28,"complete actual reference child has original28 cases");
 need(reference.source_semantics_commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"&&reference.actual_oracle_build_commit==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","frozen source semantics and actual original wheel build stay distinct");
 const expectedCases=[];
 for(let i=0;i<28;i++){
  const role="reference-case-"+String(i).padStart(2,"0"),value=json(role);
  need(equal(value,reference.cases[i]),"entire original reference case "+i);
  need(sameIdentity(byRole.get(role).identity,reference.case_files[i]),"original reference case file binding "+i);
  expectedCases.push(value);
 }
 const attempts=expectedCases.flatMap(v=>v.case.steps).filter(s=>s.kind==="backward");
 need(attempts.length===46&&attempts.filter(s=>s.expected==="success").length===34&&attempts.filter(s=>s.expected==="released-graph-error").length===8&&attempts.filter(s=>s.expected==="saved-version-error").length===4,"original46 reference backward census");
 const source="7073fb42fc692ebf2df9babd335efb6173a2eb09d8639fa7cf132c48fe254584",native="c9e09d424c33d8f330b754d69bf8ca9ba0207b0f1b17192aea16264305230164";
 for(const image of ["a","b"]){
  const cold=json("profile-cold-"+image+"-runner.stdout");
  need(cold.status==="PASS_NATIVE_BUILD_ONLY"&&cold.source_sha256===source&&cold.native_sha256===native&&cold.functions===4230&&cold.units_planned===53&&cold.runtime_qualified===false,"original cold summary "+image);
 }
 const build=json("stage-build-runner.stdout"),read=json("stage-read-runner.stdout");
 need(equal(build,read)&&build.status==="PASS_COMPLETE_STOPPED_OPERATOR_PROFILE_BUILD_ONLY"&&build.binary.sha256===native&&build.binary.bytes===16232448,"whole profile build/read summaries agree without reading indexed profile");
 const runnerFacts=[];
 for(const row of decoded.rows.filter(r=>r.role.endsWith("-runner.json"))){
  const value=json(row.role),prefix=row.role.slice(0,-5),stdout=byRole.get(prefix+".stdout"),stderr=byRole.get(prefix+".stderr");
  need(!!stdout&&!!stderr,"both complete original supervisor streams "+row.role);
  need(value.started===true&&value.stdout_EOF===true&&value.stderr_EOF===true&&value.forced_cleanup===false&&value.cleanup_errors.length===0&&value.running_descendants_after_cleanup.length===0&&value.terminated_process_groups.length===0,"original stopped supervisor "+row.role);
  need(value.stdout_bytes===stdout.identity.bytes&&value.stdout_sha256===stdout.identity.sha256&&value.stderr_bytes===stderr.identity.bytes&&value.stderr_sha256===stderr.identity.sha256,"whole supervisor stream identities "+row.role);
  const failed=/^stage-native-[ab]-runner.json$/.test(row.role);
  need(value.exit_code===(failed?1:0),"original exit code retained "+row.role);
  runnerFacts.push({role:row.role,exit_code:value.exit_code,timeout_seconds:value.timeout_seconds,stdout:stdout.identity,stderr:stderr.identity});
 }
 const failedComparisons=[],matchedComparisons=[],transport=[];
 for(const image of ["a","b"]){
  const before=json("native-"+image+"-before-report");
  need(before.status==="PASS_COMPLETE_ACTUAL_BACKWARD_SESSION"&&before.cases.length===2&&before.primary_failure===null,"original before2 complete report "+image);
  const failure=json("native-"+image+"-after-failure");
  need(failure.type==="ValueError"&&failure.message==="all complete actual public results, gradients, layout, version and lifecycle equal fixed Torch","original comparison failure "+image);
  for(const phase of ["before","after"]){
   const t=json("native-"+image+"-"+phase+"-transport");
   need(t.binary_before.sha256===native&&t.binary_after.sha256===native&&t.binary_before.bytes===16232448&&t.binary_after.bytes===16232448,"transport image identities "+image+"/"+phase);
   need(t.attempted_frames===t.completed_frames&&t.completed_frames===(phase==="before"?21:750)&&t.exit_code===0&&t.clean_eof===true&&t.process_stopped===true&&t.automatic_request_retry===false&&t.cleanup_errors.length===0&&t.error===null,"original stopped complete transport "+image+"/"+phase);
   transport.push({image,phase,frames:t.completed_frames,binary:t.binary_before,frames_body_read:false});
  }
  const primary=json("native-"+image+"-after-comparison-at-failure");
  need(primary.ordinal===14&&primary.case.id==="float64/implicit-default"&&primary.original_assertion_unchanged===true,"actual failed ordinal14 and unchanged original assertion "+image);
  need(equal(primary.expected,expectedCases[14])&&equal(primary.expected_comparable,comparable(expectedCases[14])),"entire failed expected case matches original reference "+image);
  need(equal(primary.actual_comparable,comparable(primary.actual))&&primary.complete_comparable_equality===false,"entire actual comparable is original projection "+image);
  const delta=differences(primary.actual_comparable,primary.expected_comparable);
  need(equal(delta,[{path:"$.steps.0.gradients.x.version",actual:0,expected:1}]),"only complete comparison difference is first F64 gradient version "+image);
  const g=primary.actual.steps[0].gradients.x;
  need(g.logical_hex==="0000000000001040"&&g.physical_hex===g.logical_hex&&g.shape.length===0&&g.strides.length===0&&g.dtype===4&&g.width===8,"actual exact F64 scalar gradient4 and geometry "+image);
  need(primary.native_numeric_qualification===false&&primary.full_PyTorch_qualification===false,"failure observation grants no qualification "+image);
  failedComparisons.push({image,role:"native-"+image+"-after-comparison-at-failure",identity:byRole.get("native-"+image+"-after-comparison-at-failure").identity,ordinal:14,case:primary.case.id,differences:delta,gradient_value_hex:g.logical_hex});
  for(let i=0;i<=14;i++){
   const role="native-"+image+"-after-comparison-"+String(i).padStart(2,"0");
   if(!byRole.has(role))continue;
   const c=json(role);need(c.ordinal===i&&c.original_assertion_unchanged===true&&equal(c.expected,expectedCases[i]),"whole original comparison and reference "+role);
   need(equal(c.actual_comparable,comparable(c.actual))&&equal(c.expected_comparable,comparable(c.expected)),"complete original projections "+role);
   const ds=differences(c.actual_comparable,c.expected_comparable);
   need(c.complete_comparable_equality===(ds.length===0),"declared equality matches full recursive comparison "+role);
   if(i===14)need(equal(c,primary),"saved ordinal14 is same original precomparison "+image);
   else{need(ds.length===0,"available original successful comparison "+role);matchedComparisons.push({role,ordinal:i,case:c.case.id,identity:byRole.get(role).identity});}
  }
 }
 const last=expectedCases[27];
 need(last.case.id==="float64/shared-leaf-add-mul"&&last.steps[0].gradients.x.version===0&&last.steps[0].gradients.z.version===0,"original shared-leaf reference has zero versions and is not overwritten by scalar-square expectation");
 const extractBodies=await batch(EXTRACTS);
 for(let i=0;i<EXTRACTS.length;i++)need(extractBodies[i]===byRole.get(EXTRACTS[i].role).raw,"published extraction equals entire terminal original "+EXTRACTS[i].role);
 need(metadata.indexes.some(r=>r.role==="profile-profile-report")&&metadata.indexes.some(r=>r.role==="native-a-after-report"),"indexed large reports remain distinct from whole evidence");
 need(metadata.missing.some(r=>r.role==="native-a-after-case-14")&&metadata.missing.some(r=>r.role==="installed-workflow-summary"),"post-assertion case and skipped installation bodies remain unavailable");
 return {schema:"heptatorch.actual-f64-case14-observation-review.v1",status:"PASS_COMPLETE_OBSERVATION_OF_ORIGINAL_FAILED_RUN",
  actual_run:{run:capture.run,job:capture.job,head:capture.head,conclusion:"failure",log_GET_count:1},capture:FIXED.capture,terminal:terminalIdentity,
  check_count:checks.length,checks,whole_input_count:whole_inputs.length,whole_input_bytes:whole_inputs.reduce((n,p)=>n+p.bytes,0),whole_inputs,
  availability:{whole_utf8:decoded.rows.length,whole_binary:decoded.binary.length,indexed:metadata.indexes.length,missing:metadata.missing.length,whole_roles:decoded.rows.map(r=>({role:r.role,...r.identity})),indexed_roles:metadata.indexes.map(r=>r.role),missing_roles:metadata.missing.map(r=>r.role)},
  original_reference:{cases:28,backward_attempts:46,source_semantics_commit:reference.source_semantics_commit,actual_oracle_build_commit:reference.actual_oracle_build_commit},
  original_build_summaries:{source_sha256:source,functions:4230,units:53,native_sha256:native,native_bytes:16232448,complete_cold_product_bodies_independently_read:false},
  stopped_supervisors:runnerFacts,supervisor_count:runnerFacts.length,transport,
  complete_failed_comparisons:failedComparisons,available_matching_comparisons:matchedComparisons,matching_comparison_count:matchedComparisons.length,
  distinct_shared_leaf_reference:{case:last.case.id,x_version:0,z_version:0,actual_later_case_not_reached:true},
  exact_unsafe_integer_lexemes_in_parsed_whole_bodies:unsafeIntegerLexemes,
  whole_index_metadata_preserved_with_exact_integer_codec:true,original_failure_assertions_unchanged:true,
  qualification:{new_actual_execution:false,native_numeric_pass:false,installed_successor_pass:false,full_PyTorch_pass:false,new_kernel_fix_executed:false},
  limitations:["Only complete emitted bodies are independently reread.54 INDEX_ONLY bodies remain unread, including full profile and after reports.","Both original cold summaries bind the same native image, but complete native ELF/object/frame/Owner bodies were not downloaded.","This review establishes the actual ordinal14 version mismatch. It does not establish the unexecuted correction or later14 F64 cases.","The actual original oracle wheel buildd0f2 remains distinct from frozen source semantics31a; the new exact-source CPU producer is not qualified by this run."]};
}
