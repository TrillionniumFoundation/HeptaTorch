function reviewOriginal16Current3884Relay(input,readers,publication,U){
"use strict";
const checks=[],refusals=[],norm=v=>Array.isArray(v)?v.map(norm):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,norm(v[k])])):v;
const same=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
function need(v,m){if(!v)throw Error("original16 relay source review: "+m);checks.push({label:m,pass:true});}
const factory=raw=>new Function("return ("+raw+");")();
const rebuilt=factory(input.complete_reader_generator)(input.complete_reader_input,U);
need(JSON.stringify(rebuilt)===JSON.stringify(readers),"all complete authored Python sources and full forward/inverse ledgers reproduce");
const pub=factory(input.complete_publication_generator)(input.complete_publication_input,U);
need(JSON.stringify(pub)===JSON.stringify(publication),"every complete publication source and all contract/workflow field inverses reproduce");
const NS=input.complete_publication_input.scope.namespace+"/",WF=input.complete_publication_input.scope.workflow;
const f=publication.complete_files,by=n=>f[NS+n],contract=JSON.parse(by("source-contract.json")),lock=JSON.parse(by("source-lock.json")),wf=JSON.parse(f[WF]);
need(Object.keys(f).length===36&&same(Object.keys(lock.files).map(n=>NS+n).concat(NS+"source-lock.json",WF).sort(),Object.keys(f).sort()),"exact complete36 source population and no undeclared file");
for(const[path,raw]of Object.entries(f))need(same(U.identity(raw),publication.complete_identities[path]),"whole publication source identity "+path);
for(const[name,want]of Object.entries(lock.files))need(same(U.identity(by(name)),want),"whole namespace source-lock pin "+name);
need(same(contract.files,Object.fromEntries(Object.entries(lock.files).filter(([n])=>n!=="source-contract.json"))),"all contract file identities cover complete locked sources");
const oldc=JSON.parse(input.complete_publication_input.old_contract),oldwf=JSON.parse(input.complete_publication_input.old_workflow);
for(const[key,v]of Object.entries(oldc.limits))need(contract.limits[key]===v,"unchanged original numeric limit "+key);
need(same(contract.limits,oldc.limits)&&same(contract.windows,[0,1])&&contract.limits.maximum_encoded_characters===4194304,"explicit two windows preserve one original4MiB cap each");
need(contract.part_bytes===675000&&same(contract.planned_part_lengths,[675000,675000,675000,675000,323805])&&contract.planned_part_lengths.reduce((a,b)=>a+b,0)===3023805,"all five raw gzip intervals cover original byte extent");
need(4*Math.ceil(3023805/3)===4031740&&4194304-4031740===162564,"standalone raw-base64 size bound does not pretend complete metadata fits one original window");
need(contract.previous_failed_original16.run_id===50498695624&&contract.previous_failed_original16.original_complete_file_count===310&&contract.previous_failed_original16.reclassified===false&&contract.previous_failed_original16.original_profile_modified===false,"original failed310-file profile retained separately");
function definitions(raw){const out={};const re=/^def ([A-Za-z_][A-Za-z0-9_]*)\(/gm;let m,starts=[];while((m=re.exec(raw)))starts.push({name:m[1],at:m.index});for(let i=0;i<starts.length;i++){let end=i+1<starts.length?starts[i+1].at:raw.length;const tail=raw.indexOf('\nif __name__',starts[i].at);if(tail>=0&&tail<end)end=tail;out[starts[i].name]=raw.slice(starts[i].at,end).trimEnd();}return out;}
const oldPy=definitions(input.complete_reader_input.sources["old-receive"].raw),newPy=definitions(by("receive.py"));
need(same(Object.keys(oldPy),Object.keys(newPy)),"the original15 driver definitions retained with exact names");
for(const name of ["require","identity","parse_json","stable","encoded","save_raw","save","module","finish_sources","official"])
 need(oldPy[name]===newPy[name],"entire original driver helper unchanged "+name);
const oldAR=definitions(input.complete_reader_input.sources["old-archive-reader"].raw);
for(const path of ["outer_archive_reader.py","inner_archive_reader.py"]){
 const defs=definitions(by(path));
 need(same(Object.keys(defs),Object.keys(oldAR)),"entire original archive definition population "+path);
 for(const name of Object.keys(oldAR).filter(n=>!["rows_and_extent","controls"].includes(n)))need(defs[name]===oldAR[name],"complete original archive binary function unchanged "+path+"/"+name);
 const parent=readers.complete_edits.find(v=>v.path===path);
 need(parent.edits.length===2&&parent.whole_inverse_exact,"only metadata gate and matching synthetic fixture change "+path);
 for(const name of ["member.tobuf(tarfile.PAX_FORMAT, \"utf-8\", \"surrogateescape\")","MAXIMUM_TAR_BYTES = 8589934592","inflate_gzip(gzip_raw, target, expected)","stream.read(1) == b\"\"","whole original header, including all PAX records: ","every original payload, including unselected bytes: ","same entire physical TAR during independent hash readback"])
  need(by(path).includes(name),"preserved complete archive invariant "+path+"/"+name);
}
for(const name of ["original_download_codec.py","original_zip_receiver.py"])need(by(name)===input.complete_reader_input.sources[name].raw,"entire original fixed network/ZIP implementation "+name);
for(const[name,raw]of Object.entries(input.complete_unchanged_host_sources))need(by(name)===raw,"entire original hosted dependency "+name);
let tar=input.complete_js_tar_parent;
for(const e of input.complete_js_tar_edits){need(tar.slice(e.offset,e.offset+e.before.length)===e.before,"exact original TAR metadata source before offset "+e.offset);tar=tar.slice(0,e.offset)+e.after+tar.slice(e.offset+e.before.length);}
need(tar===by("gzip-tar.js")&&input.complete_js_tar_edits.length===8,"only eight declared complete host TAR metadata edits");
for(const e of [...input.complete_js_tar_edits].reverse()){need(tar.slice(e.offset,e.offset+e.after.length)===e.after,"exact host TAR inverse offset "+e.offset);tar=tar.slice(0,e.offset)+e.before+tar.slice(e.offset+e.after.length);}
need(tar===input.complete_js_tar_parent,"entire original hosted gzip/TAR source restored");
need(by("case-wire.js")===input.complete_original_wire,"entire original seven-file wire reader unchanged");
const py=by("receive.py"),host=by("receive.js"),outer=by("outer_archive_reader.py"),inner=by("inner_archive_reader.py");
for(const token of [
'parser.add_argument("--window", type=int, choices=(0, 1), required=True)',
'R.download(contract, token, zip_path)',
'zip_raw, zip_physical = stable(zip_path, contract["zip"])',
'Z.whole_zip(zip_raw, contract["outer_zip_names"]',
'O.materialize_and_receive(Z, outer',
'I.materialize_and_receive(Z, inner',
'contract["inner_count"], ["run.json"]',
'before == after and metadata == metadata_after',
'original_case_availability(inner, raws["original-cases.json"])',
'complete_metadata_export_bindings=bindings',
'stable(output / name, expected["identity"] if expected else None)',
'physical == expected["current_received_physical"]',
'save(output / "export-population-diagnostic.json", diagnostic)',
'diagnostic["raw_within_original_bound"] and diagnostic["encoded_within_original_bound"]',
'complete_ledger=ledger_pin, complete_population=ledger',
'historical_failed_run_reclassified=False'
])need(py.includes(token),"producer complete source interface "+token);
need(py.indexOf('save(output / "export-population-diagnostic.json", diagnostic)')<py.indexOf('require(diagnostic["raw_within_original_bound"]'),"complete diagnostic persists before either export cap rejects");
need(py.includes('except BaseException:')&&py.includes('traceback.format_exc()')&&py.includes('save_raw(output / "failure.txt"')&&py.includes('save(output / "result.json", report)'),"every producer exception preserved with complete traceback and actual failure");
need(py.includes('limits["maximum_part_bytes"] == 900000')&&py.includes('limits["maximum_original_stream_bytes"] == 1048576')&&py.includes('limits["chunk_characters"] == 16384'),"all original raw/chunk stream sizes retained");
need(py.includes('token = os.environ.get("GITHUB_TOKEN", "")')&&!py.includes('print(token')&&!py.includes('print(zip_raw'),"only fixed artifact networking and no printed credential or original binary");
need(outer.includes('archive["runtime_qualified"] is False and archive["qualification"] == "HOLD"')&&inner.includes('archive["original_application_qualification"] == "ORIGINAL_ADAM16_PUBLIC_SCOPE_ONLY"'),"outer build-only and inner original application scopes kept distinct");
const shared=["gzip-plan.json","receipt-summary.json","source-admission.json",...["official-before","official-after"].flatMap(s=>["run","jobs","artifacts","artifact"].map(n=>s+"/"+n+".json"))];
const meta=["complete-members/complete-archive.json","complete-members/complete-export-plan.json","complete-members/export-result.json","outer-ZIP-readback.json","outer-TAR-readback.json","inner-TAR-readback.json","original-case-file-availability.json","inner-selected/run.json",...contract.outer_selected_paths.filter(n=>n!==contract.inner_gzip_path).map(n=>"selected-originals/"+n)];
need(shared.length===11&&meta.length===14&&new Set(meta.concat(shared)).size===25,"exact metadata-window25 population and no overlapping original paths");
need(contract.planned_whole_files_per_window["0"]===5+shared.length&&contract.planned_whole_files_per_window["1"]===meta.length+shared.length,"fixed16 and25 complete file populations");
for(const name of contract.outer_selected_paths)need(py.includes(JSON.stringify(name))||name===contract.inner_gzip_path||name===contract.inner_manifest_path,"each selected original path bound "+name);
for(const token of [
'encoded<=4194304','maximumPayloadBytes:1048576,maximumEncodedCharacters:1048576','p.end-at<=900000',
'same(ledger.complete_streams.slice(1),expectedParts)',
'Object.keys(receipt.complete_metadata_export_bindings).sort()',
'originalMetadata(before.run,before.jobs,before.artifacts,before.artifact)',
'same(before,after)','frozenCopy({window,path:f.path',
'same(pin(copy),wanted)&&same(pin(full),wanted)',
'complete_outer_ZIP_bytes_received_in_host:false','outer_payload_SHA_checks_reexecuted_in_host:false',
'whole_original_gzip:c.inner_gzip','independent_standalone_member_blob_claimed:false',
'new_mathematical_comparison_executed:false','historical_c55d_original16_failure_reclassified:false',
'const phases=["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold","custody"]',
'pre_custody_run_bytes_reconstructed_here:false',
'same(config.production.resource_report,initial.current_run)',
'same(initial.current_cold,pin(b.files.get("selected-originals/cold/result.json")))',
'same(admission,initial)','W.receive({request_bytes:',
'same(detailed.complete_original_case_report.spec,fixture.cases[ordinal])',
'complete_original_case_report:json(UTF8.decode(files["report.json"]))',
'same(pin(files[n]),want)&&same(pin(callbackFiles[n]),want)',
'caseResults.reduce((n,v)=>n+v.complete_request_frames,0)===25024',
'comparison.counters.field_comparisons===37248',
'same(comparison.policy,app.comparison)','same(comparison.audit,{process_attempts:0,Torch_import_attempts:0})'
])need(host.includes(token),"host complete-byte/protocol boundary "+token);
need(!host.includes('same(initial.current_run,pin(b.files.get("selected-originals/run.json")))'),"no false equality between pre- and post-custody complete run files");
for(const name of ["requests.frames.bin","responses.frames.bin","stderr.bin","stdout-after-eof.bin","transport.json","frames.json","report.json"])
 need(py.includes('"'+name+'"')&&host.includes('"'+name+'"'),"each complete original case file transferred and parsed "+name);
const origRun=by("original_native_controller.py"),appRun=by("original_application_controller.py"),admit=by("original_build_admission.py");
need(origRun.includes('registry["phases"].append(row)')&&origRun.includes('save(registry_path, registry)')&&origRun.includes('if phase in NORMAL:'),"whole original native controller writes per-phase run state");
need(appRun.includes('B.verify(gate,producer,config)')&&appRun.includes('production=dict(resource_report=binding["current_run"],paired_report=binding["current_cold"])')&&admit.includes('current_run=pin(C.read(build_root/"run.json")[0])'),"whole original application preserves the exact seven-phase current run identity");
need(appRun.includes('C.save(side_root/"initial-binding.json",binding)')&&admit.includes('C.save(Path(output)/"production-admission.json",result)'),"complete original initial and inner binding sources");
const oldNative=input.complete_original_native.split("\n"),newNative=by("original_native.py").split("\n"),nativeDiff=[];
need(oldNative.length===newNative.length,"original observer line count unchanged");
for(let i=0;i<oldNative.length;i++)if(oldNative[i]!==newNative[i])nativeDiff.push({line:i+1,before:oldNative[i],after:newNative[i]});
need(same(nativeDiff.map(v=>v.line),[14,225,230]),"current original16 observer changes only source identity/schema/build label");
need(definitions(input.complete_original_native).observe===definitions(by("original_native.py")).observe,"entire original observation/state/default-step mathematics retained");
const app=JSON.parse(by("original_application_contract.json"));
need(same(app.comparison,{f32_tolerance:0,f64_tolerance:0,policy:"exact_complete_finite_words_and_all_public_metadata",signed_zero_exact:true}),"complete original zero-tolerance/signed-zero comparator policy retained");
need(app.planned_per_image.cases===16&&app.planned_per_image.cycles===128&&app.planned_per_image.snapshots===3104,"all original sixteen cases and finite per-image population");
need(same(wf.permissions,oldwf.permissions)&&same(wf.on.push.branches,oldwf.on.push.branches)&&wf.jobs.relay["timeout-minutes"]===30&&wf.jobs.relay["runs-on"]==="ubuntu-24.04","unchanged original receiving permissions/branches/job timeout/runtime");
const steps=wf.jobs.relay.steps;
need(steps.length===4&&same(wf.jobs.relay.strategy,{ "fail-fast":false,"max-parallel":1,matrix:{window:[0,1]}})&&wf.jobs.relay.name==="window-${{ matrix.window }}","explicit two windows sequential in one matrix");
need(steps[0].uses===oldwf.jobs.relay.steps[0].uses&&steps[0].with.ref==="${{ github.sha }}"&&steps[0].with["persist-credentials"]===false&&steps[0].with["sparse-checkout"]===NS.slice(0,-1)+"\n"+WF,"exact immutable source checkout and both namespace/workflow paths");
const inline=steps[1].run.match(/pins=([\s\S]*?)\nfields=/);need(!!inline,"entire inline exact-source table");const pins=JSON.parse(inline[1]);
need(same(Object.keys(pins).sort(),Object.keys(f).filter(n=>n!==WF).sort()),"every producer and host source covered by inline table");
for(const[path,want]of Object.entries(pins))need(same(want,U.identity(f[path])),"workflow entire source hash "+path);
need(steps[1].run.includes(' --check-only --window "${{ matrix.window }}" --output "$RUNNER_TEMP/main3884-original16-inner/window-${{ matrix.window }}/check"')
 &&steps[2].run.includes(' --window "${{ matrix.window }}" --output "$RUNNER_TEMP/main3884-original16-inner/window-${{ matrix.window }}/actual"'),"exact source and actual CLI window separation");
need(same(steps[2].env,oldwf.jobs.relay.steps[2].env)&&steps.every((v,i)=>i===2||!v.env),"credential only at original fixed receiving step");
need(steps[3].if==="always()"&&steps[3].uses===oldwf.jobs.relay.steps[3].uses&&steps[3].with.path==="${{ runner.temp }}/main3884-original16-inner/window-${{ matrix.window }}"&&steps[3].with.name==="main3884-original16-inner-${{ github.run_id }}-${{ github.run_attempt }}-${{ matrix.window }}","entire independent actual window and failures uploaded");
const UTF8=factory(by("utf8.js"))(),codec=factory(by("codec.js"))(),parseJSON=new Function(by("json.js"))(),SHA=factory(by("stream-sha.js"))();
const api=factory(by("receive.js"))(U,UTF8,codec,parseJSON,SHA,factory(by("chunk-receiver.js")),factory(by("gzip-tar.js")),factory(by("case-wire.js")),f);
const original={run:JSON.parse(by("original-run.json")),jobs:JSON.parse(by("original-jobs.json")),artifacts:JSON.parse(by("original-artifacts.json"))};
api.originalMetadata(original.run,original.jobs,original.artifacts,contract.complete_fixed_artifact);
need(true,"actual frozen original official pages pass exact source-only metadata validator");
function reject(label,fn){try{fn();}catch(e){refusals.push({label,error:String(e)});return;}throw Error("source refusal accepted "+label);}
reject("receiving tuple remains unknown",()=>api.official({},null));
reject("old failure cannot be reclassified as this source",()=>api.originalMetadata({...original.run,conclusion:"failure"},original.jobs,original.artifacts,contract.complete_fixed_artifact));
reject("wrong original producing head",()=>api.originalMetadata({...original.run,head_sha:"0".repeat(40)},original.jobs,original.artifacts,contract.complete_fixed_artifact));
reject("wrong original artifact digest",()=>api.originalMetadata(original.run,original.jobs,original.artifacts,{...contract.complete_fixed_artifact,digest:"sha256:"+"0".repeat(64)}));
const altered={...f,[NS+"case-wire.js"]:by("case-wire.js")+"\n"};
reject("complete immutable original wire cannot change",()=>factory(by("receive.js"))(U,UTF8,codec,parseJSON,SHA,factory(by("chunk-receiver.js")),factory(by("gzip-tar.js")),factory(by("case-wire.js")),altered));
need(refusals.length===5,"five source/official metadata refusals only; no archive controls reexecuted");
return {schema:"heptatorch.main3884.original-adam16.actual50519250634.source-review.v1",
 status:"PASS_COMPLETE_SOURCE_TRANSFORM_AND_FIXED_INTERFACE_REVIEW_ONLY",checks:checks.length,complete_checks:checks,
 complete_refusals:refusals,complete_publication_identities:publication.complete_identities,
 complete_original_observer_line_changes:nativeDiff,
 exact_window_files:{0:[...contract.planned_part_lengths.map((_,i)=>"gzip/part-"+String(i).padStart(3,"0")+".bin"),...shared],1:[...meta,...shared]},
 actual_archive_received:false,Python_executed:false,original_codec_or_archive_controls_executed:false,native_executed:false,Torch_executed:false,
 complete_reported_native_protocol_pending:true,new_numeric_comparison_executed:false,qualification:"SOURCE_ONLY"};
}
