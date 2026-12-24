"use strict";
async function verifyCanonicalHeldReaderConstruction(H,F,inputPin,inputRaw){
 const checks={},seen=new Map();
 const need=(v,s)=>{if(!v)throw Error("canonical-reader: "+s);checks[s]=(checks[s]||0)+1;};
 const equal=(a,b)=>{if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const x=Object.keys(a).sort(),y=Object.keys(b).sort();return x.length===y.length&&x.every((k,i)=>k===y[i]&&equal(a[k],b[k]));};
 const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 function read(p){const f=F[p.path];need(f&&equal(f.pin,p),"exact physical file pin");need(equal(H.identity(f.raw),id(p)),"whole body all three identities");seen.set(p.path,p);return f.raw;}
 need(equal(H.identity(inputRaw),id(inputPin)),"whole review input identity");
 const M=JSON.parse(inputRaw);need(M.schema==="heptatorch.canonical-held.reader.review-inputs.v1","review input schema");
 for(const p of [...Object.values(M.inputs),...M.existing_ancestry])read(p);
 need(M.existing_ancestry.length===42&&new Set(M.existing_ancestry.map(p=>p.path)).size===42,"all42 distinct retained paths");
 const R=JSON.parse(read(M.inputs.request)),code=read(M.inputs.program),wf=read(M.inputs.workflow),decoder=read(M.inputs.decoder);
 const D=JSON.parse(read(M.inputs.derivation)),P=JSON.parse(read(M.inputs.provenance)),C=JSON.parse(read(M.inputs.path_closure));
 const routes=[];
 for(const r of D.routes){
  const before=read(r.before),after=read(r.after);let raw=before,literals=0;const replay=[];
  for(const e of r.groups){
   need(typeof e.old==="string"&&e.old.length>0&&typeof e.new==="string","full literal endpoints");
   const positions=[];let i=-1;while((i=raw.indexOf(e.old,i+1))>=0)positions.push(i);
   need(positions.length===e.count&&equal(positions,e.before_offsets_chars),"full literal population and exact before offsets");
   for(const x of [...positions].reverse())raw=raw.slice(0,x)+e.new+raw.slice(x+e.old.length);
   const afterOffsets=positions.map((x,j)=>x+j*(e.new.length-e.old.length));
   need(equal(afterOffsets,e.after_offsets_chars),"exact inverse offsets");
   replay.push({...e,afterOffsets});literals+=positions.length;
  }
  need(raw===after,"whole forward literal route");
  for(const e of [...replay].reverse())for(const x of [...e.afterOffsets].reverse()){
   need(raw.slice(x,x+e.new.length)===e.new,"whole inverse literal context");
   raw=raw.slice(0,x)+e.old+raw.slice(x+e.new.length);
  }
  need(raw===before,"whole inverse literal endpoint");
  routes.push({before:r.before,after:r.after,groups:r.groups.length,literals,whole_forward:true,whole_inverse:true});
 }
 need(routes.length===5&&routes.reduce((n,r)=>n+r.groups,0)===71&&routes.reduce((n,r)=>n+r.literals,0)===113,"all5 routes71 groups113 literals");
 function regions(raw){const a=[...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)(?:\(|:)/gm)],out={};for(let i=0;i<a.length;i++){const b=i+1<a.length?a[i+1].index:raw.indexOf('\nif __name__ == "__main__":',a[i].index);out[a[i][1]]=raw.slice(a[i].index,b<0?raw.length:b);}return out;}
 const before=regions(read(R.derivation.base_reader)),after=regions(code);
 need(equal(Object.keys(before),Object.keys(after))&&Object.keys(after).length===33,"all33 complete original definition regions");
 need(equal(D.original_top_level_regions.map(r=>r.name),Object.keys(after)),"complete ordered region inventory");
 for(const r of D.original_top_level_regions){
  need(equal(H.identity(before[r.name]),r.before)&&equal(H.identity(after[r.name]),r.after),"region whole endpoint identities");
  need((before[r.name]===after[r.name])===r.whole_unchanged,"region byte equality");
 }
 const changed=Object.keys(before).filter(n=>before[n]!==after[n]);
 need(equal(changed,["request_input","unpack_zip","download_once","checked_exact_members","unpack_exact_targets","report_parts_plan","completed_manifest","source_all_controls","capture"]),"exact9 modified whole regions");
 need(D.original_top_level_regions.filter(r=>r.whole_unchanged).length===24,"24 complete original regions unchanged");
 for(const n of ["source_controls","whole","save","storage_request","bounded_response","NoRedirect","safe_error","split_blob_parts","blob_api_request","blob_api_response","immutable_blob_roundtrip","manifest_frames","main"])need(before[n]===after[n],"unchanged critical whole definition "+n);
 need(equal(JSON.parse(code.match(/REQUEST_PIN = json.loads\(r'''([^]*?)'''\)/)[1]),M.inputs.request),"embedded current request exact pin");
 need(equal(JSON.parse(code.match(/FIXED_REQUEST = json.loads\(r'''([^]*?)'''\)/)[1]),R),"embedded complete current request");
 const target={role:"canonical",member:"source-report.json",identity:{blob_sha:"c2857c8acb36876f66a1fec7978823ece9bc4d58",bytes:1578694,sha256:"8ac6e92724520f755b683613237410992050641523a580cf1fb9728779181a6a"},expected_parts:4};
 need(equal(R.targets,[target]),"one fixed actual original report and four parts");
 need(R.source_run_id===51464788138&&R.source_job_id===159038872579&&R.source_head==="37a66463081cfd802235af8078690268ab5cdab7","fixed successful canonical SOURCE run job head");
 need(R.artifact.id===17717153294&&R.artifact.name==="logical-tracked-canonical-held-source-51464788138-1"&&R.artifact.archive_bytes===1630694&&R.artifact.archive_sha256==="5d5730969e6180030c0c700917ad6c49f8db11e2e52e9ebfd246c917676c1e31","fixed exact artifact identity");
 for(const[k,v]of Object.entries({archive_bytes:1630694,target_total_bytes:1578694,legacy_SOURCE_archive_bytes:3580346,legacy_SOURCE_member_bytes:2097152,blob_parts:4,blob_part_bytes:400000,blob_API_reply_bytes:800000,zip_entries:8192,member_name_UTF8_bytes:4096,part_bytes:16384,console_rendered_bytes:2097152,console_reserve_bytes:65536,network_wall_seconds:240,network_socket_seconds:30,outer_kill_after_seconds:30}))need(R.limits[k]===v,"fixed bounded limit "+k);
 need(equal(R.limits.target_member_bytes,{canonical:1578694}),"current per-role byte cap");
 for(const[k,v]of Object.entries({api_requests_max:1,storage_redirect_requests_max:1,immutable_blob_POSTs_max:4,immutable_blob_GETs_max:4,automatic_retries:0,fuzzy_suffix_or_basename_fallback:false,extract_only_exact_one_target_member:true,common131_reader_session_unmodified:true,original_canonical_source_job_logs_remain_closed:true,no_other_session_budget_consumed:true,refs_or_trees_or_commits_written:false}))need(R.policy[k]===v,"single independent session policy "+k);
 need(code.includes("MAX_ARCHIVE = 1630694\n")&&code.includes("LEGACY_SOURCE_MAX_ARCHIVE = 3580346  # Only legacy unpack_zip in unchanged SOURCE18; never production capture.\n")&&code.includes("MAX_TARGET_TOTAL = 1578694\n")&&code.includes("MAX_BLOB_PARTS = 4\n"),"exact separated module bounds");
 need(after.unpack_zip===before.unpack_zip.replace("len(raw) <= MAX_ARCHIVE","len(raw) <= LEGACY_SOURCE_MAX_ARCHIVE"),"legacy helper only archive-bound literal changed");
 const legacyCallers=Object.keys(after).filter(n=>n!=="unpack_zip"&&/\bunpack_zip\(/.test(after[n]));
 need(equal(legacyCallers,["source_controls"])&&(after.source_controls.match(/\bunpack_zip\(/g)||[]).length===3,"all3 legacy helper calls confined to original SOURCE18");
 need(!after.capture.includes("unpack_zip(")&&after.capture.includes("unpack_exact_targets(raw, zexpected, request[\"targets\"])")&&!after.unpack_exact_targets.includes("LEGACY_SOURCE_MAX_ARCHIVE"),"production capture never enters legacy helper");
 need(after.bounded_response.includes("MAX_ARCHIVE")&&after.unpack_exact_targets.includes("len(raw) <= MAX_ARCHIVE"),"network and exact-target production bounds current");
 need(after.main.includes('source_all_controls(request, output, program_identity)')&&after.main.includes('return capture(request, raw, fact, args, output, program_identity)'),"actual main source and production call graph");
 need(after.download_once.includes("/actions/artifacts/17717153294/zip")&&!after.download_once.includes("17715734938"),"only current artifact endpoint");
 need(after.checked_exact_members.includes('len(names) == len(set(names)) == 1')&&after.unpack_exact_targets.includes('len(reports) == len(selected_rows) == 1')&&after.unpack_exact_targets.includes('[row["role"] for row in targets] == EXACT_MEMBER_ROLES'),"one exact role and one exact member");
 const names=JSON.parse(code.match(/^NEW_SOURCE_NAMES = tuple\(json.loads\(r'''([^]*?)'''\)\)/m)[1]);
 need(names.length===22&&new Set(names).size===22&&names[4]==="exact-target-and-current-archive-size-bounds"&&names[8]==="four-parts-reconstruct-complete-original-body-at-exact-current-cap","22 current controls without renamed multi-target promises");
 const sourceCalls=[...after.source_all_controls.matchAll(/check\(NEW_SOURCE_NAMES\[(\d+)\]/g)].map(x=>Number(x[1]));
 need(equal(sourceCalls,Array.from({length:22},(_,i)=>i)),"all22 ordered executed SOURCE checks");
 for(const s of ['len(overflow_zip) == MAX_ARCHIVE + 1','archive_refusal = reject(lambda: zexpect(overflow_zip, [overflow_body]), "WHOLE_ARCHIVE_IDENTITY_MISMATCH")','values[index] = b"x" * (EXACT_MEMBER_LIMITS[role]+1)','"SIZE_OR_COMPRESSION"','len(bodies[0]) == EXACT_MEMBER_LIMITS["canonical"] == MAX_TARGET_TOTAL','compression_modes_exercised=["ZIP_STORED", "ZIP_DEFLATED"]','len(requests) == 8 and counts["blob_POSTs"] == counts["blob_GETs"] == 4','original18_count=18','new_control_count=22','total_control_count=40'])need(after.source_all_controls.includes(s),"meaningful complete SOURCE40 boundary "+s);
 const guardAt=after.capture.indexOf('"ALL40_REAL_OFFLINE_SOURCE_CONTROLS_BEFORE_SESSION"'),tokenAt=after.capture.indexOf('token = os.environ.pop("HEPTA_ARTIFACT_BLOB_TOKEN"');
 need(guardAt>0&&tokenAt>guardAt&&after.capture.includes('source["legacy_SOURCE18"] == dict(')&&after.capture.includes('source["production_contract"] == dict('),"all40 and separate scope checks before token");
 need(after.capture.indexOf('prospective_stream, prospective_facts = manifest_frames')<after.capture.indexOf('checked = immutable_blob_roundtrip('),"complete console preflight before first POST");
 need(wf.includes(JSON.stringify(M.inputs.program))&&wf.includes(JSON.stringify(M.inputs.request)),"workflow whole exact source pins");
 need(wf.includes("github.run_attempt == 1")&&wf.includes("persist-credentials: false")&&wf.includes("if: steps.source.outcome == 'success'")&&wf.includes("timeout --signal=TERM --kill-after=30s 120s")&&wf.includes("timeout --signal=TERM --kill-after=30s 240s"),"first-attempt bounded SOURCE before capture");
 need(wf.split("HEPTA_ARTIFACT_BLOB_TOKEN:").length===2&&wf.indexOf("HEPTA_ARTIFACT_BLOB_TOKEN:")>wf.indexOf("id: capture")&&wf.includes("  actions: read\n  contents: write\n"),"capture-only token explicit minimal action permissions");
 need(wf.includes("if: always()")&&wf.includes("include-hidden-files: true")&&wf.includes("if-no-files-found: error")&&!wf.includes("workflow_dispatch:")&&!wf.includes("schedule:"),"always retained complete diagnostics no automatic rerun trigger");
 need(equal(P.fixed_exact_members,R.targets)&&P.original_reports_whole_read===false&&P.original_INDEX_promoted_to_whole===false,"original INDEX remains unread");
 const cap=JSON.parse(read(P.original_capture)),term=read(P.complete_terminal),sourceWf=read(P.source_workflow);
 need(equal(H.identity(term),P.complete_terminal_identity)&&equal(cap.terminal.identity,P.complete_terminal_identity),"whole retained terminal chain");
 need(cap.log_GET_count===1&&cap.maximum_log_GETs===1&&cap.original_failure_steps.length===0&&cap.original_run_conclusion==="success"&&cap.original_job_conclusion==="success"&&cap.run===R.source_run_id&&cap.job===R.source_job_id&&cap.head===R.source_head,"actual successful closed original log session");
 const decoder0=read(P.strict_INDEX_JSON_decoder),needle=P.decoder_adaptation.old;
 need(decoder0.split(needle).length===2&&P.decoder_adaptation.new==="OWNED_LEAF"&&P.decoder_adaptation.count===1,"one exact original protocol marker adaptation");
 const adapted=decoder0.replace(needle,P.decoder_adaptation.new);
 need(equal(H.identity(adapted),P.decoder_adaptation.whole_adapted_identity),"complete adapted original strict decoder identity");
 const module=Function(adapted+";return createStoppedDiagnosticSourceDecoder")()(H);
 const decoded=module.decode(term,H.identity(term),P.complete_stopped_console_roles.map(x=>x.role));
 need(decoded.frame_count===15&&decoded.part_count===7&&decoded.protocol_bytes===26667&&decoded.complete_count===7&&decoded.index_only_count===1&&decoded.missing_count===0&&decoded.complete_bytes===17220,"complete current original terminal seven whole one INDEX");
 for(const o of P.complete_original_visible_outputs){const row=decoded.rows.find(x=>x.role===o.role);need(row&&row.mode==="complete"&&row.raw===read(o.pin)&&equal(row.identity,o.original_identity),"whole original visible output "+o.role);}
 const index=P.original_INDEX_frames[0],packets=JSON.parse(read(P.original_INDEX_packets)).complete_original_INDEX_packets;
 need(P.original_INDEX_frames.length===1&&packets.length===1&&index.original_raw_packet===packets[0]&&term.split("\n").filter(l=>l.endsWith(index.original_raw_packet)).length===1,"one exact retained original INDEX packet");
 const ix=module.parseBody(index.original_raw_JSON);
 need(equal(H.identity(index.original_raw_JSON),index.original_raw_JSON_identity)&&index.original_raw_packet==="OWNED_LEAF-INDEX_ONLY "+index.original_raw_JSON&&equal(ix.value.fact.identity,target.identity)&&ix.value.fact.path===P.exact_uploaded_directory+"/"+target.member&&equal(ix.unsafe_integer_lexemes,index.unsafe_integer_lexemes_preserved)&&ix.unsafe_integer_lexemes.length===2,"exact original path identity and large integer lexemes");
 const gate=decoded.rows.find(x=>x.role==="logical-canonical-held-source-gate");
 need(equal(module.parseBody(gate.raw).unsafe_integer_lexemes,P.source_gate_unsafe_integer_lexemes_preserved)&&P.source_gate_unsafe_integer_lexemes_preserved.length===8,"all8 original gate integer lexemes retained");
 need(sourceWf.includes(P.complete_upload_step)&&P.complete_upload_step.includes("actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02")&&P.complete_upload_step.includes("path: ${{ runner.temp }}/hia-logical-canonical-held-${{ github.run_id }}-${{ github.run_attempt }}")&&P.complete_upload_step.includes("compression-level: 0"),"whole exact producer upload root and explicit compression");
 const meta=JSON.parse(read(P.artifact_metadata));
 need(meta.id===R.artifact.id&&meta.name===R.artifact.name&&meta.size_in_bytes===R.artifact.archive_bytes&&meta.digest==="sha256:"+R.artifact.archive_sha256&&meta.expired===false&&meta.workflow_run.id===R.source_run_id&&meta.workflow_run.head_sha===R.source_head,"retained metadata exact artifact run and head");
 for(const l of P.artifact_metadata_verified_against_complete_terminal.matching_complete_lines)need(term.split("\n").includes(l),"whole original upload metadata line");
 const lines=P.artifact_metadata_verified_against_complete_terminal.matching_complete_lines.join("\n");
 need(lines.includes("Uploaded bytes 1630694")&&lines.includes("SHA256 digest of uploaded artifact zip is "+R.artifact.archive_sha256)&&lines.includes("Artifact ID 17717153294"),"actual terminal size digest and artifact ID");
 const primary={};for(const r of P.member_layout_ancestry.whole_primary_source_files)primary[r.role]=read(r.pin);
 need(Object.keys(primary).length===10,"all10 complete primary layout sources");
 need(primary["upload-artifact-search.ts"].includes("rootDirectory: searchPaths[0]")&&primary.toolkit_zip_specification.includes("const uploadPath = file.replace(rootDirectory, '')")&&primary.toolkit_zip_stream.includes("name: file.destinationPath")&&primary.archiver_core.includes("data.name = util.sanitizePath(data.name)"),"complete primary root subtraction to ZIP member chain");
 need(JSON.parse(primary.toolkit_package).version==="2.3.2","exact toolkit artifact version");
 const lock=JSON.parse(primary.action_package_lock);
 need(lock.packages["node_modules/@actions/artifact"].version==="2.3.2"&&lock.packages["node_modules/archiver"].version==="7.0.1"&&lock.packages["node_modules/archiver-utils"].version==="5.0.2","pinned Action exact layout dependency versions");
 const visibleEntry=JSON.parse(read(P.visible_review_input)),headers=term.split("\n").filter(l=>/^\d{4}-.*Z OWNED_LEAF-COMPLETE /.test(l)).map(l=>module.parseBody(l.slice(l.indexOf("OWNED_LEAF-COMPLETE ")+"OWNED_LEAF-COMPLETE ".length)).value);
 const Dv={rows:decoded.rows.filter(r=>r.mode==="complete").map(r=>{const h=headers.filter(x=>x.role===r.role);need(h.length===1,"one complete declared original header");return {...r,declared_identity:h[0].identity};}),indexes:decoded.rows.filter(r=>r.mode==="index-only"),missing:decoded.rows.filter(r=>r.mode==="missing")};
 const visible=Function(read(P.original_visible_verifier)+";return reviewCanonicalHeldActualVisible")()(H,Dv,module.parseBody,JSON.parse(read(visibleEntry.source_input)),JSON.parse(read(P.visible_replay_component)),JSON.parse(read(visibleEntry.source_wrapper_READY)),cap,[{packet:index.original_raw_packet,exact:ix}]);
 need(visible.checks===72&&equal(visible,JSON.parse(read(P.original_visible_review)))&&equal(visible,P.actual_hosted_visible_replay),"all72 actual visible SOURCE predicates reproduce exact retained root finding");
 need(C.retained.length===42&&C.new_candidate_paths.length===14&&C.future_original_part_paths.length===4&&equal(C.observed_base,M.observed_base),"full current path closure populations");
 need(equal(C.retained.map(r=>r.pin),M.existing_ancestry),"complete retained exact path order");
 for(const r of C.retained)need(r.entry.type==="blob"&&r.entry.mode==="100644"&&r.entry.sha===r.pin.blob_sha,"retained path exact observed immutable tree");
 for(const r of [...C.new_candidate_paths,...C.future_original_part_paths])need(r.entry===null,"new and future path absent");
 need(equal(C.future_original_part_paths.map(x=>x.path),Array.from({length:4},(_,i)=>R.retained_parts_prefix+"canonical/part-"+String(i).padStart(3,"0")+".txt")),"only four exact future original paths");
 const run=Function(read(M.inputs.hosted_controls)+";return runManifestDecoderSOURCE")();
 const actual=await run(H,decoder,R,M.inputs.request),expected=JSON.parse(read(M.inputs.hosted_result));
 need(equal(actual,expected)&&actual.status==="PASS_28_HOSTED_DECODER_SOURCE_CONTROLS"&&actual.checks.length===28&&actual.checks.every(x=>x.status==="PASS")&&actual.actual_CPython===false&&actual.actual_artifact_or_log_GETs===0&&actual.production_report_bytes_read===0,"all28 current hosted controls reproduce exact full result");
 return {schema:"heptatorch.canonical-held.reader.complete-construction-review.v1",status:"PASS_FIVE_COMPLETE_ROUTES_SEPARATED_SOURCE18_PRODUCTION_SOURCE22_AND_HOSTED28",reviewed_inputs:inputPin,checks,check_instances:Object.values(checks).reduce((a,b)=>a+b,0),check_labels:Object.keys(checks).length,complete_read_pins:[...seen.values()],complete_read_bytes:[...seen.values()].reduce((n,p)=>n+p.bytes,0),complete_routes:routes,complete_regions:D.original_top_level_regions,complete_actual_visible_replay:visible,complete_hosted_controls:actual,observed_base:M.observed_base,scope:{actual_CPython:false,hosted_JS:true,actual_original_report_bytes_read:0,actual_archive_GETs:0,actual_storage_GETs:0,actual_job_log_GETs:0,CI_triggers:0,ref_mutations:0,native_qualification:false},next_required:"Root review and new first publication; actual SOURCE40 then R142 one API/storage and four POST/GET pairs; root whole-read all4 parts and original3ID before semantic admission."};
}
