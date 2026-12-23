function extractExactJSONRegions(raw, paths) {
 const requested=new Map(paths.map(p=>[JSON.stringify(p),p])),found=new Map();let at=0;
 function ws(){while(at<raw.length&&/[ \t\r\n]/.test(raw[at]))at++;}
 function str(){if(raw[at]!=='"')throw Error("string boundary");const start=at++;for(;;){if(at>=raw.length)throw Error("string EOF");const c=raw[at++];if(c==="\\"){at++;continue;}if(c==='"')return JSON.parse(raw.slice(start,at));}}
 function value(path){ws();const start=at,c=raw[at];
  if(c==='"'){str();}
  else if(c==="{"){at++;ws();if(raw[at]==="}")at++;else for(;;){ws();const k=str();ws();if(raw[at++]!==":")throw Error("object colon");value(path.concat(k));ws();const x=raw[at++];if(x==="}")break;if(x!==",")throw Error("object separator");}}
  else if(c==="["){at++;ws();if(raw[at]==="]")at++;else{let index=0;for(;;){value(path.concat(index++));ws();const x=raw[at++];if(x==="]")break;if(x!==",")throw Error("array separator");}}}
  else if(raw.startsWith("true",at))at+=4;else if(raw.startsWith("false",at))at+=5;else if(raw.startsWith("null",at))at+=4;
  else{const m=/^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/.exec(raw.slice(at));if(!m)throw Error("value token");at+=m[0].length;}
  const key=JSON.stringify(path);if(requested.has(key))found.set(key,{path,offset_utf16:start,end_utf16:at,raw:raw.slice(start,at)});
 }
 value([]);ws();if(at!==raw.length||found.size!==requested.size)throw Error("whole exact JSON regions");
 return paths.map(p=>found.get(JSON.stringify(p)));
}

"use strict";
function verifyActual125RetainedSource(H,A) {
 const checked=[];
 function need(ok,label){if(!ok)throw Error("actual125 peer: "+label);checked.push(label);}
 function stable(x){if(Array.isArray(x))return "["+x.map(stable).join(",")+"]";if(x&&typeof x==="object")return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+stable(x[k])).join(",")+"}";return JSON.stringify(x);}
 function eq(a,b,label){need(stable(a)===stable(b),label);}
 const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 for(const [k,f]of Object.entries(A.files))eq(H.identity(f.raw),id(f.pin),"complete supplied file "+k);
 need(A.files.decoder.pin.blob_sha==="6caf18efee947f5803cc4da3525c9ec77396ae80","fixed strict decoder");
 const D=Function("H",A.files.decoder.raw+";return {parse:createStoppedDiagnosticSourceDecoder(H).parseBody,reader:createRetainedCompleteSourceReader(H)}")(H);
 const parse=s=>D.parse(s),get=k=>parse(A.files[k].raw).value;
 const C=get("capture"),intent=get("intent"),run=51449552333,job=158987268617,head="fbd0484d3e34f295ee254c87cec4964917cb9bf4";
 need(A.files.capture.pin.blob_sha==="3bf0eca86888da0481e7007635d3a6c6b6ace26c"&&A.files.workflow.pin.blob_sha==="0a66ac04982ef76ab71102ee0507d5eec21ffa00","fixed capture and current workflow");
 for(const [name,x]of [["capture",C],["intent",intent]])need(x.run===run&&x.job===job&&x.head===head&&x.workflow_path===A.files.workflow.pin.path&&x.maximum_log_GETs===1&&x.qualification_claimed===false,"whole run job head and scope "+name);
 need(C.log_GET_count===1&&C.transport_stop_reason===null&&C.original_run_conclusion==="success"&&C.original_job_conclusion==="success"&&C.original_failure_steps.length===0,"original successful run and bounded one-log capture");
 need(intent.run_metadata.id===run&&intent.run_metadata.head_sha===head&&intent.run_metadata.run_attempt===1&&intent.run_metadata.path===C.workflow_path&&intent.run_metadata.conclusion==="success","original full run metadata");
 need(intent.job_metadata.id===job&&intent.job_metadata.run_id===run&&intent.job_metadata.head_sha===head&&intent.job_metadata.conclusion==="success"&&intent.job_metadata.steps.every(x=>["success","skipped"].includes(x.conclusion)),"original full job metadata and step outcomes");
 function join(kind){const entry=C[kind],m=get(kind+"Manifest");eq(m.parts,entry.parts,"all physical part pins "+kind);eq(m.whole_identity,entry.identity,"whole manifest identity "+kind);let at=0,raw="";for(let n=0;n<entry.parts.length;n++){const p=entry.parts[n],f=A.parts[p.pin.blob_sha];need(p.ordinal===n&&p.byte_offset===at,"contiguous capture part "+kind+"/"+n);eq(f.pin,p.pin,"whole capture part declaration "+kind+"/"+n);eq(H.identity(f.raw),id(p.pin),"whole capture part body "+kind+"/"+n);raw+=f.raw;at+=p.pin.bytes;}need(entry.parts.length===6&&at===entry.identity.bytes,"whole six-part extent "+kind);eq(H.identity(raw),entry.identity,"whole rejoined capture "+kind);return raw;}
 const wrapperRaw=join("wrapper"),terminal=join("terminal"),wrapper=parse(wrapperRaw).value;
 need(wrapper.isError===false&&wrapper.structuredContent.content===terminal,"whole original tool body equals complete captured terminal");
 const wf=A.files.workflow.raw,start=wf.indexOf("          names=("),end=wf.indexOf("          names=names+additional",start);
 need(start>=0&&end>start,"whole original workflow role list");
 const roles=Array.from(wf.slice(start,end).matchAll(/"([^"]+)"/g),m=>m[1]);need(roles.length===19&&new Set(roles).size===19,"nineteen distinct original output roles");roles.push("complete-readback.json");
 const d=D.reader.decode(terminal,C.terminal.identity,roles),whole=new Map(d.rows.map(r=>[r.role,r])),index=new Map(d.indexes.map(r=>[r.role,r]));
 need(d.rows.length===14&&d.indexes.length===6&&d.missing.length===0,"fourteen complete six INDEX zero missing");
 need(d.frame_count===165&&d.part_count===131&&d.protocol_bytes===2029372&&d.protocol_bytes<=2097152&&d.whole_bytes===1485883,"complete protocol identities order and byte budget");
 const raw=role=>{need(whole.has(role),"whole console body "+role);return whole.get(role).raw;},objects=new Map(d.rows.filter(r=>r.role.endsWith(".json")).map(r=>[r.role,parse(r.raw)])),obj=role=>objects.get(role).value;
 const M=obj("complete36-controls/source-report.json"),O=obj("transport-controls/source-report.json"),B=obj("retained-controls/source-report.json"),R=obj("complete-readback.json"),initial=obj("bootstrap-report.json");
 const unsafeExpected={"complete36-controls/source-report.json":966,"transport-controls/source-report.json":536,"retained-controls/source-report.json":74},ledger=[];
 for(const [role,p]of objects){need(p.unsafe_integer_lexemes.length===(unsafeExpected[role]||0),"all original unsafe integer tokens "+role);need(p.unsafe_integer_lexemes.every(t=>/^-?[0-9]+$/.test(t.lexeme)&&raw(role).slice(t.offset_utf16,t.offset_utf16+t.lexeme.length)===t.lexeme),"unsafe integer raw slices preserved "+role);ledger.push({role,identity:whole.get(role).identity,tokens:p.unsafe_integer_lexemes});}
 need(ledger.reduce((n,r)=>n+r.tokens.length,0)===1576,"all1576 exact integer lexemes retained");
 eq(R.files.map(r=>r.role),roles.slice(0,-1),"complete terminal readback role order");for(const r of R.files){need(r.complete_file_retained===true,"original full local file retained "+r.role);eq(r.identity,(whole.get(r.role)||index.get(r.role)).identity,"final readback three identity "+r.role);}
 need(R.schema==="heptatorch.retained-upstream.complete36-source-readback.v1"&&R.status==="PASS_ACTUAL_COMPLETE36_RETAINED_SOURCE88_AND_ORIGINAL48_ONLY"&&R.complete_error===null,"successful complete stopped source readback");
 need(R.original35===true&&R.retained13===true&&R.complete36===true&&R.complete36_controls===8&&R.actual_materialized_source_files===88&&R.actual_source_pairs===44&&R.unique_complete_source_bodies===36&&R.actual_source_bytes===2627098&&R.original_verifiers===3&&R.original900s_supervisor===true,"entire stopped readback source population");
 need(R.console_budget===2097152&&R.console_bytes_before_final===2021799,"fixed original console budget");
 for(const f of ["actual_HTTP","actual_native","actual_Torch","numerical_qualification","production_materialization_admitted"])need(R[f]===false,"final readback source-only "+f);
 for(const stage of ["transport-controls","retained-controls","complete36-controls"])need(raw(stage+".exit")==="0\n"&&raw(stage+".stderr")==="","whole zero exit and empty stderr "+stage);
 const I=get("input"),OI=get("oldInput"),BI=get("blockedInput"),closure=get("closure"),inventory=get("inventory"),der=get("derivation"),loader=A.files.loader.raw,previous=A.files.blockedLoader.raw,checker=A.files.checker.raw;
 function constant(s,name){const line=s.split("\n").find(x=>x.startsWith(name+" = json.loads("));need(!!line,"whole original source constant "+name);return JSON.parse(JSON.parse(line.slice((name+" = json.loads(").length,-1)));}
 const names=constant(checker,"NAMES"),V=constant(loader,"VERIFY"),policy=constant(loader,"POLICY"),originalPins=constant(loader,"ORIGINAL"),inventoryPin=constant(loader,"INVENTORY"),registry=new Map(I.files.map(p=>[p.path,p]));
 eq(I.program,A.files.checker.pin,"exact current checker");eq(I.loader,A.files.loader.pin,"exact current loader");eq(I.original_controls_program,A.files.oldChecker.pin,"exact original35 checker");eq(I.blocked_controls_program,A.files.blockedChecker.pin,"exact original13 checker");
 need(I.file_count===50&&I.files.length===50&&registry.size===50&&I.compiled_python_count===13,"fixed50 source inputs13 Python");
 need(M.schema==="heptatorch.fixed-upstream.complete36-source.v1"&&M.status==="PASS_ACTUAL_COMPLETE36_SOURCE88_AND_ORIGINAL48_CONTROLS_ONLY"&&M.status===I.expected_status&&M.actual_CPython===true&&M.complete_primary===null&&M.retention_errors.length===0,"successful actual current SOURCE");
 for(const f of ["actual_HTTP","actual_HIA_compiler","actual_native","actual_Torch","numerical_qualification","production_activation","production_materialization_admitted"])need(M[f]===false,"current report source-only "+f);
 function fact(v,p,label,explicitEOF=true){if(explicitEOF)need(v&&v.complete_EOF===true,"complete EOF "+label);else need(v&&!("complete_EOF" in v)&&stable(Object.keys(v).sort())===stable(["identity","physical"]),"original bounded whole-read fact without invented EOF field "+label);eq(v.identity,id(p),"three fixed identities "+label);const s=v.physical;need(s&&s.st_nlink===1&&s.st_size===p.bytes&&(s.st_mode&61440)===32768&&Number.isSafeInteger(s.st_ino)&&s.st_ino>0,"regular single-link physical file "+label);for(const k of ["st_mtime_ns","st_ctime_ns"])need(s[k]&&typeof s[k].__exact_decimal_integer__==="string"&&/^[0-9]+$/.test(s[k].__exact_decimal_integer__),"exact original nanosecond "+label+"/"+k);}
 fact(M.complete_source_input,A.files.input.pin,"complete current input");fact(M.complete_current_workflow,A.files.workflow.pin,"complete current workflow");eq(M.current_loader,I.loader,"actual loader binding");
 need(M.complete_input_count===50&&Object.keys(M.complete_inputs).length===50,"all50 actual input receipts");eq(M.complete_inputs_after,M.complete_inputs,"all50 actual content and physical facts unchanged");for(const p of I.files)fact(M.complete_inputs[p.path],p,"input "+p.path);
 eq(M.compiled_python,I.files.filter(p=>p.path.endsWith(".py")),"all13 actual full Python bodies compiled");
 const lines=wf.match(/[^\n]*\n|[^\n]+$/g)||[],programs=[];
 for(let n=0;n<lines.length;n++)if(lines[n]==="          python3.12 -I -S -B - <<'PY'\n"){let body="";while(++n<lines.length&&lines[n]!=="          PY\n"){need(lines[n]==="\n"||lines[n].startsWith("          "),"complete embedded indentation");body+=lines[n].startsWith("          ")?lines[n].slice(10):lines[n];}need(n<lines.length,"whole embedded end");programs.push(H.identity(body));}
 need(programs.length===2,"two complete workflow Python programs");eq(programs,M.compiled_workflow_python,"actual complete embedded Python identities");eq(programs,I.workflow_python.map(r=>r.identity),"fixed complete embedded Python identities");

 eq(der.before,I.blocked_loader,"whole loader predecessor");eq(der.after,I.loader,"whole loader successor");need(der.edits.length===2,"two complete loader literals");let fwd=previous,rev=loader;
 for(const e of der.edits){need(fwd.split(e.old).length===2,"unique complete forward literal");fwd=fwd.replace(e.old,e.new);}for(const e of [...der.edits].reverse()){need(rev.split(e.new).length===2,"unique complete inverse literal");rev=rev.replace(e.new,e.old);}need(fwd===loader&&rev===previous,"entire loader positive and inverse bytes");
 const tail=loader.slice(loader.indexOf("\ndef need("));need(tail===previous.slice(previous.indexOf("\ndef need(")),"all original21 functions and entry tail unchanged");eq(H.identity(tail),der.unchanged_function_tail,"original full function tail identity");eq(M.complete_loader_literal_replay,{before:I.blocked_loader,after:I.loader,complete_literal_edits:2,whole_forward:true,whole_inverse:true,unchanged_function_tail:H.identity(tail)},"actual whole loader replay record");
 const verifyFiles=[A.files.upstreamReference,A.files.upstreamProperties,A.files.upstreamObject],verifyRegions=[];
 for(const v of V){const f=verifyFiles.find(x=>x.pin.path===v.parent.path);need(!!f,"whole original verify source");eq(f.pin,v.parent,"whole original verifier source pin");eq(H.identity(v.complete_body),v.identity,"original full verify body identity");need(f.raw.split(v.complete_body).length===2,"one complete original verify body");
  const a=f.raw.indexOf("def verify("),b=f.raw.indexOf("\ndef ",a+1);need(f.raw.slice(a,b<0?undefined:b)===v.complete_body,"entire verifier equals its original loader-fixed boundary; next-definition separator excluded");
  verifyRegions.push({parent:v.parent,function:v.function,identity:v.identity});
 }
 eq(M.original_verify_functions,verifyRegions,"all three actual original verifier functions");eq(B.original_whole_verify_functions,verifyRegions,"blocked original verifier functions unchanged");eq(M.original_HTTP_policy_unchanged,policy,"current original HTTP policy unchanged");eq(B.original_HTTP_policy_unchanged,policy,"blocked original HTTP policy unchanged");
 need(closure.files.length===39&&closure.physical_files_including_this_input===40&&closure.unique_source_files===36&&closure.logical_pairs===44&&closure.original_physical_source_files===88&&closure.supervisor_seconds===900&&closure.maximum_output_bytes===4194304,"complete39 plus closure900s4MiB contract");for(const p of closure.files)eq(registry.get(p.path),p,"fixed complete loader dependency "+p.path);
 need(M.unchanged_loader_input_count===38&&M.original35_passed===true&&M.blocked13_passed===true,"complete loader38 and both prior SOURCE scopes");
 need(O.schema==="heptatorch.fixed-upstream.transport-source-controls.v1"&&O.status==="PASS_BOUNDED_HTTP_TRANSPORT_SOURCE_CONTROLS"&&O.actual_CPython===true&&O.complete_primary_error===null&&O.process_globals_restored===true&&O.controlled_HTTP_opener===true,"complete actual original35 source result");
 need(O.complete_checks===35&&O.passed_checks===35&&O.checks.length===35,"all original35 controls");eq(O.checks.map(r=>r.name),OI.expected_case_names,"all fixed original35 names");
 for(const r of O.checks){need(r.status==="PASS"&&r.observed&&Object.keys(r.observed).length>0&&!r.complete_original_error&&!r.retention_errors,"original35 full status and evidence "+r.name);need(r.complete_console_files.stdout&&r.complete_console_files.stderr,"original35 complete console receipts "+r.name);}
 for(const f of ["actual_network","native_executed","Torch_executed","HIA_compiler_executed","numerical_tensor_math_performed","actual_tensor_objects_used","original_source_programs_modified","original_transport_policy_modified"])need(O[f]===false,"original35 source-only "+f);
 eq(O.complete_inputs_after,O.complete_inputs,"original35 all physical inputs unchanged");for(const p of [I.original_controls_program,I.original_controls_input,...originalPins])fact(O.complete_inputs[p.path],p,"original35 "+p.path,false);
 const blockedSource=A.files.blockedChecker.raw,na=blockedSource.indexOf("NAMES = ("),nb=blockedSource.indexOf("\n)",na),blockedNames=Array.from(blockedSource.slice(na,nb).matchAll(/"([^"]+)"/g),m=>m[1]);
 need(blockedNames.length===13&&B.checks.length===13,"all original13 blocked controls");eq(B.checks.map(r=>r.name),blockedNames,"all fixed original13 names");
 need(B.schema==="heptatorch.fixed-upstream.retained-loader-blocked-source.v1"&&B.status==="PASS_BLOCKED_RETAINED_SOURCE33_AND_MISSING_BODY_CONTROLS_ONLY"&&B.actual_CPython===true&&B.complete_primary===null&&B.retention_errors.length===0,"actual original33 remains blocked-only SOURCE");
 need(B.materialization_admitted===false&&B.materialized_original_files===0&&Object.keys(B.all33_complete_source_bodies).length===33,"old33 source did not become admitted");eq(B.missing_complete_bodies,BI.missing_complete_bodies,"original three missing bodies retained");for(const f of ["actual_HTTP","actual_native","actual_Torch","actual_HIA_compiler","numerical_qualification"])need(B[f]===false,"original13 source-only "+f);
 for(const p of BI.files)fact(B.complete_inputs[p.path],p,"original13 "+p.path);for(const r of B.checks)need(r.status==="PASS"&&r.details,"complete original13 evidence "+r.name);
 eq(M.complete_original35_controls,O.checks,"all35 entire original control rows preserved");eq(M.complete_original13_controls,B.checks,"all13 entire original control rows preserved");eq(M.original_reports.transport.identity,whole.get("transport-controls/source-report.json").identity,"complete original35 report identity");eq(M.original_reports.blocked.identity,whole.get("retained-controls/source-report.json").identity,"complete original13 report identity");eq(B.original_control_report.fact.identity,whole.get("transport-controls/source-report.json").identity,"blocked controls consumed same whole original35");
 eq(M.checks.map(r=>r.name),names,"all current8 ordered names");eq(names,I.expected_complete36_controls,"declared current8 names");for(const r of M.checks)need(r.status==="PASS"&&r.evidence,"complete current control evidence "+r.name);
 const profiles={},expectedBodies=new Map(),expectedOutputs=[];
 for(const [kind,name,count,prefix]of [["reference","profileReference",15,"original/"],["properties","profileProperties",23,"properties/"],["object","profileObject",6,"object-sources/"]]){
  const p=get(name);profiles[kind]=p;need(p.files.length===count&&p.source_commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"&&p.wheel_git_commit==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","complete original agreement "+kind);
  for(const r of p.files){const e={bytes:r.bytes,sha256:r.sha256};if(expectedBodies.has(r.path))eq(expectedBodies.get(r.path),e,"overlapping source agreement "+r.path);else expectedBodies.set(r.path,e);for(const label of ["source","wheel-git"])expectedOutputs.push({path:prefix+label+"/"+r.path,upstream:r.path,expected:e});}
 }
 need(expectedBodies.size===36&&Array.from(expectedBodies.values()).reduce((s,r)=>s+r.bytes,0)===1234365&&expectedOutputs.length===88,"entire36 bodies44pairs88 source output obligation");
 eq(inventoryPin,A.files.inventory.pin,"whole complete36 inventory pin");need(inventory.status==="COMPLETE_RETAINED_SOURCE_INVENTORY"&&inventory.materialization_admitted===true&&inventory.fixed_sources.length===36&&inventory.available_unique_files===36&&inventory.available_unique_bytes===1234365,"complete current inventory admission");
 for(const r of inventory.fixed_sources){eq(r.expected,expectedBodies.get(r.upstream_path),"inventory original source expectation "+r.upstream_path);eq(M.all36_complete_source_bodies[r.upstream_path],r.source.body_identity,"actual complete source body receipt "+r.upstream_path);}
 need(Object.keys(M.all36_complete_source_bodies).length===36,"all36 actual source receipts");
 const e=M.checks.map(r=>r.evidence);eq(e[0].complete_bodies,M.all36_complete_source_bodies,"first control all36 body identities");eq(e[0].original_verify_functions,verifyRegions,"first control complete original verifiers");need(e[0].actual_HTTP===false&&e[0].loader_input_count===38&&e[0].original_pair_count===44&&e[0].original_physical_source_files===88,"first complete36 control counts and scope");
 function refusal(v,type,fragment,label){need(v&&v.type===type&&typeof v.message==="string"&&v.message.includes(fragment)&&typeof v.traceback==="string"&&v.traceback.includes(v.message),"entire exact refusal "+label);}
 refusal(e[1].error,"ValueError","all36 complete immutable source bodies","missing complete body");need(e[1].output_created===false&&e[1].forged_true_inventory_did_not_admit===true&&expectedBodies.has(e[1].missing_original_path),"missing source refuses before output");
 refusal(e[2].error,"ValueError","explicit complete retained inventory admission","false admission");need(e[2].output_created===false&&e[2].complete_bodies===36,"false admission rejects even with36 bodies");
 refusal(e[5].error,"ValueError","fresh separate retained output and original supervisor evidence","existing successful output");need(e[5].existing_output_overwritten===false&&e[5].new_evidence_created===false,"existing complete output never overwritten");
 need(e[6].original_outputs_modified===false&&e[7].original_outputs_modified===false&&e[6].copied_original_path===e[7].copied_original_path,"mutated and missing controls use copies only");
 need(e[6].original_identity.bytes===e[6].changed_identity.bytes&&e[6].original_identity.sha256!==e[6].changed_identity.sha256&&e[6].original_identity.blob_sha!==e[6].changed_identity.blob_sha,"same-length complete source mutation");
 for(const n of [6,7]){eq(e[n].original_verifier_rejections.map(r=>r.kind),["reference","properties","object"],"all original verifier refusals "+n);for(const r of e[n].original_verifier_rejections)refusal(r.error,n===6?"ValueError":"FileNotFoundError",n===6?"all complete original upstream source bytes":"No such file",r.kind+"/"+n);}

 const S=M.actual_supervision,W=S.complete_worker,P=M.complete_materialization_provenance,runner=S.complete_runner;
 need(M.complete36_supervised_materialization===true&&M.materialized_original_files===88&&S.status==="PASS_ORIGINAL900S_SUPERVISION_AND_RETAINED_SOURCE_ONLY"&&S.complete_primary===null&&S.retention_errors.length===0,"actual complete36 source materialization supervision");
 need(S.original_supervisor_timeout_seconds===900&&runner.timeout_seconds===900&&runner.started===true&&runner.exit_code===0&&runner.stdout_EOF===true&&runner.stderr_EOF===true&&runner.forced_cleanup===false&&runner.cleanup_errors.length===0&&runner.running_descendants_after_cleanup.length===0&&!runner.timed_out&&!runner.execution_error,"original900s zero-exit dual-EOF clean-stopped actual worker");
 need(S.original_process_termination_and_drain_unchanged===true&&S.original_closed_HTTP_sessions_reclassified===false,"original process termination drain and closed HTTP unchanged");eq(S.original_supervisor,OI.original_supervisor,"whole original supervisor pin");
 need(W.status==="PASS_RETAINED_SOURCE_CUSTODY_ONLY"&&W.materialized_original_files===88&&W.available_source_bodies===36&&W.missing_complete_bodies.length===0&&W.complete_error===null,"actual worker whole36 and88 success");
 eq(W.result,P,"whole worker result equals complete provenance");eq(S.source_inventory,inventoryPin,"supervisor whole inventory");eq(W.inventory,inventoryPin,"worker whole inventory");eq(P.source_inventory,inventoryPin,"provenance whole inventory");
 need(Object.keys(W.complete_inputs).length===38,"all38 actual worker inputs");for(const [path,f]of Object.entries(W.complete_inputs)){need(registry.has(path),"worker input in fixed closure "+path);eq(f,M.complete_inputs[path],"worker and coordinator identical physical inputs "+path);}
 need(P.status==="PASS_RETAINED_GIT_SOURCE88_AND_UNCHANGED_THREE_VERIFIERS_ONLY"&&P.physical_source_files===88&&P.unique_source_bodies===36&&P.logical_pairs===44&&P.complete_source_bytes===2627098&&P.fresh_HTTP_requests===0&&P.closed_107_109_retried===false&&P.failed_capture_statuses_reclassified===false,"complete retained source provenance with no new HTTP claims");
 need(P.original_URL_fields_are_agreement_addresses_not_new_HTTP_receipts===true&&P.original_legacy_report_names_preserved===true&&P.original_live_capture_programs_modified===false,"original report semantics and explicit retained Git provenance");
 eq(P.retrieval_provenance,inventory.retrieval_provenance,"exact retained retrieval provenance");eq(P.original_HTTP_policy,policy,"whole unchanged original HTTP policy");eq(P.original_verify_functions,verifyRegions,"whole unchanged three verifier bodies");
 for(const [name,v]of [["supervisor",S],["worker",W]])for(const f of ["actual_HTTP","actual_native","actual_Torch","numerical_qualification"])need(v[f]===false,"embedded "+name+" nonqualification "+f);
 for(const f of ["actual_native","actual_Torch","numerical_qualification"])need(P[f]===false,"provenance nonqualification "+f);
 eq(M.complete_materialized_source_files.map(r=>r.path),expectedOutputs.map(r=>r.path),"all88 complete original output paths and order");
 const inodes=new Set();
 for(let n=0;n<expectedOutputs.length;n++){const expected=expectedOutputs[n],r=M.complete_materialized_source_files[n],p=M.all36_complete_source_bodies[expected.upstream];fact(r,p,"actual source output "+r.path);eq({bytes:r.identity.bytes,sha256:r.identity.sha256},expected.expected,"whole original output agreement "+r.path);const inode=r.physical.st_dev+":"+r.physical.st_ino;need(!inodes.has(inode),"distinct actual single-link output "+r.path);inodes.add(inode);eq(P.source_files[n],{path:r.path,identity:r.identity},"whole provenance output receipt "+r.path);}
 need(P.source_files.length===88&&M.complete_materialized_source_files.reduce((n,r)=>n+r.identity.bytes,0)===2627098,"all88 complete physical output receipts and total bytes");
 need(e[4].actual_verify_functions===3&&e[4].actual_complete_original_files===88&&e[4].actual_complete_original_bytes===2627098,"three unchanged verifiers and88 full output readbacks");eq(e[4].original_verify_function_identities,verifyRegions,"output readback original verifier bindings");
 need(e[3].original_timeout_seconds===900&&e[3].exit_code===0&&e[3].stdout_EOF===true&&e[3].stderr_EOF===true&&e[3].actual_original_files===88&&e[3].actual_HTTP===false&&e[3].actual_native===false&&e[3].actual_Torch===false,"actual materialization control values");
 function rows(kind,prefix){const p=profiles[kind];return p.files.map(r=>({path:r.path,whole_bytes_equal:true,files:[["source","source_commit"],["wheel-git","wheel_git_commit"]].map(([label,key])=>({path:prefix+label+"/"+r.path,bytes:r.bytes,sha256:r.sha256,url:"https://raw.githubusercontent.com/pytorch/pytorch/"+p[key]+"/"+r.path}))}));}
 function agreement(name){const p=A.files[name].pin;return {bytes:p.bytes,sha256:p.sha256};}
 const commits={source_commit:profiles.reference.source_commit,wheel_git_commit:profiles.reference.wheel_git_commit};
 const reference={schema:"heptatorch.public-dtype.source-capture.v1",status:"PASS_COMPLETE_TWO_COMMIT_DTYPE_SOURCES",...commits,agreement:agreement("profileReference"),files:rows("reference",""),complete_files:30,complete_equal_pairs:15,native_executed:false,Torch_executed:false};
 const properties={schema:"heptatorch.dtype-properties.source-capture.v1",status:"PASS_COMPLETE_PROPERTY_AND_ORIGINAL_SOURCE_PAIRS",...commits,agreement:agreement("profileProperties"),complete_original_source_capture:reference,files:rows("properties","properties/"),property_complete_files:46,property_complete_equal_pairs:23,complete_files:76,complete_equal_pairs:38,unique_upstream_paths:34,native_executed:false,Torch_executed:false,runtime_qualified:false,public_qualification:"HOLD"};
 const object={schema:"heptatorch.public-dtype-object.source-capture.v1",status:"PASS_COMPLETE_ORIGINAL38_AND_OBJECT6_SOURCE_PAIRS",...commits,agreement:agreement("profileObject"),complete_original_property_source_capture:properties,files:rows("object","object-sources/"),added_complete_source_pairs:6,added_complete_files:12,complete_source_pairs:44,complete_files:88,native_executed:false,Torch_executed:false,runtime_qualified:false,public_qualification:"HOLD"};
 eq(M.complete_original_verifier_results,{reference,properties,object},"all three entire nested verifier reports independently recomputed from whole agreements");eq(P.actual_original_verification_results,{reference,properties,object},"entire actual provenance three verifier results");
 const paths=[["actual_supervision"],["actual_supervision","complete_worker"],["complete_materialization_provenance"],["complete_original_verifier_results","reference"],["complete_original_verifier_results","properties"],["complete_original_verifier_results","object"]];
 const regions=extractExactJSONRegions(raw("complete36-controls/source-report.json"),paths),joins=[];
 for(let n=0;n<regions.length;n++){const r=regions[n],i=d.indexes[n],actual=H.identity(r.raw+"\n");eq(actual,i.identity,"complete embedded raw plus original LF matches INDEX identity "+i.role);joins.push({role:i.role,complete_main_report_region:r.path,offset_utf16:r.offset_utf16,end_utf16:r.end_utf16,complete_embedded_plus_LF_identity:actual,independent_INDEX_body_read:false,original_numeric_lexemes_unchanged:true});}
 eq(e[3].supervised_report.identity,index.get("complete36-controls/actual-supervision/supervised-report.json").identity,"actual supervisor full-read fact and INDEX identity");eq(e[3].provenance.identity,index.get("complete36-controls/actual-source88/retained-provenance.json").identity,"actual provenance full-read fact and INDEX identity");
 eq(S.retained_files["worker/loader-report.json"].identity,index.get("complete36-controls/actual-supervision/worker/loader-report.json").identity,"actual retained worker receipt and INDEX identity");
 need(checker.includes('raw == state["targets"][row["path"]] and fact ==')&&checker.includes('"original successful88 outputs remain unchanged through rejection controls"'),"full original checker compares all88 source bytes and physical facts after mutation controls");
 need(initial.status==="PASS_COMPLETE_BLOCKED_SOURCE_INPUTS_AND_ALL13_PYTHON","whole original bootstrap succeeded");
 const bd=B.checks[1].details;need(bd.complete_bodies===33&&bd.complete_bytes===1216288&&bd.planned_original_pairs===44&&bd.planned_original_files===88&&bd.materialized_original_files===0&&bd.placeholder_bytes_created===false,"original33 exact blocked population without placeholders");eq(bd.missing,BI.missing_complete_bodies,"original33 precise three missing paths");
 need(B.checks[2].details.no_output_created===true,"old blocked source creates no legacy output");
 const sm=B.checks[7].details;need(sm.equal_length===true&&sm.before.bytes===sm.after.bytes&&sm.before.sha256!==sm.after.sha256,"original same-length mutation refusal");
 for(const n of [3,4,5,6,8,9,11])refusal(B.checks[n].details,"ValueError","",B.checks[n].name);for(const kind of ["reference","properties","object"])refusal(B.checks[10].details[kind],"FileNotFoundError","No such file","blocked missing verifier "+kind);
 const br=B.checks[12].details,rr=br.complete_runner;need(br.output_absent===true&&br.actual_original_supervisor===true&&br.actual_HTTP===false&&rr.exit_code===1&&rr.timeout_seconds===900&&rr.stdout_EOF===true&&rr.stderr_EOF===true&&rr.forced_cleanup===false&&rr.cleanup_errors.length===0&&rr.running_descendants_after_cleanup.length===0,"original blocked900s worker remains rejected with no source output");
 eq(O.checks[32].observed.complete_input_readbacks,O.complete_inputs,"all original35 final input readbacks unchanged");
 const good=O.checks[33].observed.complete_original_runner,bad=O.checks[34].observed.complete_original_runner;
 need(good.exit_code===0&&good.started===true&&good.stdout_EOF===true&&good.stderr_EOF===true&&good.forced_cleanup===false&&good.cleanup_errors.length===0&&good.running_descendants_after_cleanup.length===0,"original actual source supervisor success control");
 need(bad.timed_out===true&&bad.timeout_seconds===2&&bad.exit_code!==0&&bad.forced_cleanup===true&&bad.stdout_EOF===true&&bad.stderr_EOF===true&&bad.cleanup_errors.length===0&&bad.running_descendants_after_cleanup.length===0,"original intentional short-timeout control retains its expected failed-child scope");
 return {schema:"heptatorch.retained36.actual125-independent-peer-review.v1",status:"PASS_INDEPENDENT_COMPLETE_RETAINED36_SOURCE_REVIEW_ONLY",run,job,head,
  capture:A.files.capture.pin,strict_decoder:A.files.decoder.pin,executed_workflow:A.files.workflow.pin,source_checker:A.files.checker.pin,source_input:A.files.input.pin,
  whole_wrapper:C.wrapper.identity,whole_terminal:C.terminal.identity,whole_capture_parts:12,
  whole_emitted_roles:d.rows.map(r=>({role:r.role,identity:r.identity,part_count:r.part_count,unsafe_integer_tokens:objects.get(r.role)?.unsafe_integer_lexemes.length||0})),
  INDEX_only_roles:d.indexes.map(r=>({role:r.role,identity:r.identity,independent_body_read:false})),missing_roles:0,
  complete_protocol:{whole_roles:14,INDEX_roles:6,frames:d.frame_count,parts:d.part_count,protocol_bytes:d.protocol_bytes,console_limit:2097152,whole_body_bytes:d.whole_bytes},
  complete_embedded_raw_identity_joins:joins,unsafe_integer_ledger:ledger,unsafe_integer_tokens:1576,original_report_bytes_never_reserialized:true,
  checks:checked.map(label=>({label,status:"PASS"})),check_count:checked.length,
  complete_control_statuses:{original35:O.checks.map(r=>({name:r.name,status:r.status})),blocked13:B.checks.map(r=>({name:r.name,status:r.status})),current8:M.checks.map(r=>({name:r.name,status:r.status})),total:56},
  unchanged_original_verifier_functions:verifyRegions,actual_fixed_inputs:50,actual_Python_compilations:13,actual_embedded_Python_compilations:2,unchanged_loader_inputs:38,
  complete_source_bodies:36,unique_source_bytes:1234365,logical_pairs:44,actual_source_files:88,actual_source_bytes:2627098,
  complete_original_output_receipts:M.complete_materialized_source_files.map(r=>({path:r.path,identity:r.identity,complete_EOF:r.complete_EOF})),
  three_original_nested_verifier_results_independently_recomputed:true,
  actual_CI_supervision:{timeout_seconds:900,exit_code:0,stdout_EOF:true,stderr_EOF:true,forced_cleanup:false,cleanup_errors:[],running_descendants_after_cleanup:[]},
  original33_scope:{materialization_admitted:false,materialized_files:0,retained_bodies:33,missing_complete_bodies:BI.missing_complete_bodies,supervised_worker_exit:1},
  peer_execution:{actual_hosted_JS:true,actual_CPython:false,actual_HIA_compiler:false,actual_native:false,actual_Torch:false,new_log_GETs:0,new_archive_GETs:0,new_upstream_GETs:0,source_outputs_modified:false},
  actual_CI_scope:{actual_CPython:true,actual_HTTP:false,actual_HIA_compiler:false,actual_native:false,actual_Torch:false,numerical_qualification:false,production_activation:false,production_materialization_admitted:false},
  read_scope:"Fourteen emitted bodies were completely reconstructed from twelve new immutable capture parts. Six standalone outputs remain INDEX-only; their complete raw embedded objects in the main report plus the original LF match all three declared identities without number reserialization. This peer read all88 output receipts, not the independent88 source body files. No native or numerical qualification is granted."};
}

function compactActual125PeerReview(review){
 const result={...review};
 delete result.unsafe_integer_ledger;
 const counts=new Map();
 for(const row of result.checks){if(row.status!=="PASS")throw Error("non-PASS check");counts.set(row.label,(counts.get(row.label)||0)+1);}
 result.checks=[...counts].map(([label,occurrences])=>({label,occurrences,status:"PASS"}));
 result.distinct_check_labels=result.checks.length;
 result.check_instance_count=review.checks.length;
 return result;
}
function actual125ExactIntegerLedger(review){
 const main=review.whole_emitted_roles.find(row=>row.role==="complete36-controls/source-report.json");
 if(!main)throw Error("main report absent");
 return {schema:"heptatorch.actual-source.exact-integer-lexeme-ledger.v1",capture:review.capture,main_report_identity:main.identity,
 complete_roles:review.unsafe_integer_ledger,token_count:review.unsafe_integer_tokens,raw_JSON_bodies_reserialized:false,numeric_conversion_performed:false};
}
