return function reviewGateReportReceiver(p, identity) {
const checks=[], ns="tools/affinity3434_application_reports_gate_v1", wfPath=".github/workflows/hia-affinity3434-gate-report-receipt.yml";
const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
const equal=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
const ok=(v,label,detail=null)=>{if(!v)throw Error("gate source peer: "+label);checks.push({label,detail});};
const pin=(s,id,label)=>{const got=identity(s);ok(equal(got,id),label,got);};
const fn=(s,n)=>{let a=s.indexOf("def "+n+"(");ok(a>=0,"complete definition "+n);let b=s.indexOf("\ndef ",a+1);if(b<0)b=s.indexOf("\n\nif __name__",a+1);return s.slice(a,b<0?s.length:b).trimEnd()+"\n";};
const F=p.complete_files,O=p.complete_original_inputs,C=p.complete_source_construction;
ok(p.schema==="heptatorch.affinity3434.finalized-gate-receiver.source-capsule.v1","complete source capsule");
ok(Object.keys(F).length===17&&p.production_roster.length===17&&new Set(p.production_roster.map(r=>r.path)).size===17,"exact17 complete production files");
for(const r of p.production_roster){pin(F[r.path],{bytes:r.bytes,sha256:r.sha256},"whole production "+r.path);ok(r.mode==="100644"&&(r.path.startsWith(ns+"/")||r.path===wfPath),"only new namespace/workflow "+r.path);}
const originals=[
["original_zip_receiver.py","zip",37225,"8aa9b145e77f22bb600886982cdedb6c8023765df0b181a3bc4b49c60404e8c2"],
["original_download_codec.py","download",51045,"b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507"],
["original_archive.py","archive",8722,"56987dfdd33abf224291d6a43d6376ced00cdfdfceae7066022e01adc8771580"],
["original_archive_common.py","archive_common",6136,"b18faa8ca7aee08517f4854a93590800990594999705a79359e87f131ccc1b55"],
["original_join.py","join",32871,"d8cc34b9d04b13ddd19dd57c57b08d64f62b0f76f640bffddd978b22e5658037"],
["original_workflow.json","workflow",77633,"5d46a3fcdb184d44f9beab35d11089074d6f33dc51effaa3e045065f21c795bd"],
["original_gate_contract.json","gate_contract",47589,"5d2468b6b513979dc6c03d07088b9ca3ec332cd883218a8b0cc491c6d1ea8f11"],
["original-run.json","run",13820,"ad610a6229d09ce7af90142ef4e62bfca79758963e8262b5b6203324eb83c078"],
["original-jobs.json","jobs",9378,"2064e3b8e186f6d88b429b61625854a05273bd06855bae723e4dbd302b22d857"],
["original-artifacts.json","artifacts",794,"2ede61e6bd83194a0657dcdd71e5929b7c6cdb728649393392958960d39c9573"]];
for(const [name,key,bytes,sha256] of originals){pin(O[key],{bytes,sha256},"independent whole original "+name);ok(F[ns+"/"+name]===O[key],"unchanged full original "+name);}
const receive=F[ns+"/receive.py"], ledger=JSON.parse(F[ns+"/archive-derivation.json"]);
ok(C.header+C.copied_helpers.map(x=>x.source+"\n").join("")+C.compact_projection+"\n"+C.complete_new_literal===receive,"complete new producer reconstructed");
ok(equal(C.copied_helpers.map(x=>x.name),["need","identity","read_stable"]),"exact original bootstrap set");
for(const r of C.copied_helpers)ok(r.source===fn(O.zip,r.name)&&r.source===fn(receive,r.name),"whole original bootstrap "+r.name);
ok(C.compact_projection===fn(O.join,"compact_summary")&&C.compact_projection===fn(receive,"compact_summary"),"whole unchanged original pure summary projection");
let body=ledger.complete_original_source;pin(body,{bytes:15662,sha256:"b13e7ec3417f0ea1da9e50218af7b0de9f16e06a7a7583d90e3e6fb220245333"},"whole original TAR reader");
ok(body===O.archive_reader&&ledger.edits.length===2,"same whole donor and exactly two schema edits");
for(const e of ledger.edits){pin(body,e.input,"whole archive stage input");ok(body.split(e.before).length-1===e.count,"exact before multiplicity");const next=body.split(e.before).join(e.after);pin(next,e.output,"whole archive stage output");ok(next.split(e.after).length-1===e.count&&next.split(e.after).join(e.before)===body,"whole global inverse");const positions=[];let at=0,delta=0;while((at=body.indexOf(e.before,at))!==-1){positions.push({before_byte_offset:at,after_byte_offset:at+delta});delta+=e.after.length-e.before.length;at+=e.before.length;}ok(equal(positions,e.positions),"all exact edit positions");let inverse=next;for(const r of [...positions].reverse()){ok(inverse.slice(r.after_byte_offset,r.after_byte_offset+e.after.length)===e.after,"exact coordinate interval");inverse=inverse.slice(0,r.after_byte_offset)+e.before+inverse.slice(r.after_byte_offset+e.after.length);}ok(inverse===body,"whole coordinate inverse");body=next;}
ok(body===F[ns+"/archive_reader.py"]&&body.includes("MAXIMUM_TAR_BYTES = 8589934592"),"entire final archive reader and original8GiB cap");
const c=JSON.parse(F[ns+"/source-contract.json"]),lock=JSON.parse(F[ns+"/source-lock.json"]),wf=JSON.parse(F[wfPath]);
ok(c.run_id===50383691952&&c.job_id===155442972568&&c.artifact_id===17268435533&&c.run_head==="39a1718248241ca58634e7f2abaada5dd75f2bfc","fixed actual original run/job/head/artifact");
ok(equal(c.zip,{bytes:171068066,sha256:"4f85307bcaa75b3722192a2c96b724115c400542bcf7daaed1ea2d98422861b7"}),"whole fixed original ZIP");
ok(equal(c.zip_members,["complete-evidence.tar.gz","complete-archive.json"]),"exact two ZIP members");
ok(equal(JSON.parse(O.gate_contract).candidate,c.source)&&JSON.parse(O.gate_contract).functions===3434,"actual gate candidate field and3434 body identity");
ok(Object.keys(lock.files).length===15,"all15 non-lock namespace files");
for(const [path,id] of Object.entries(lock.files))pin(F[path],id,"whole source-lock member "+path);
const expectedLock=Object.fromEntries(Object.entries(F).filter(([k])=>k!==wfPath&&!k.endsWith("/source-lock.json")).map(([k,v])=>[k,identity(v)]));
ok(equal(lock.files,expectedLock),"exact complete source-lock coverage");
const run=JSON.parse(O.run),jobs=JSON.parse(O.jobs),a=JSON.parse(O.artifacts),j=jobs.jobs[0],oldW=JSON.parse(O.workflow);
ok(run.status==="in_progress"&&run.conclusion===null&&j.status==="in_progress"&&j.conclusion===null,"actual frozen parent and job are unfinished");
ok(run.run_attempt===1&&j.run_attempt===1&&run.workflow_id===459720014&&run.repository.id===1458991568,"actual attempt/workflow/repository");
ok(a.total_count===1&&a.artifacts.length===1&&equal(a.artifacts[0],c.complete_fixed_artifact),"entire artifact object from complete raw list");
ok(a.artifacts[0].size_in_bytes===c.zip.bytes&&a.artifacts[0].digest==="sha256:"+c.zip.sha256&&!a.artifacts[0].expired,"already finalized gate ZIP");
ok(c.already_completed_steps.length===28&&equal(c.already_completed_steps,j.steps.filter(x=>x.number<=28)),"all28 completed original records including timestamps");
for(const [n,out] of [[20,"success"],[21,"failure"],[22,"failure"],[23,"success"],[24,"failure"],[25,"success"],[26,"success"],[27,"success"],[28,"success"]])ok(j.steps.find(x=>x.number===n).conclusion===out,"original step "+n+" outcome "+out);
ok(equal(c.original_core_step_names,["Set up job",...oldW.jobs.native.steps.map(x=>x.name)]),"all37 core step names from whole original workflow");
const artNames=oldW.jobs.native.steps.filter(x=>x.uses?.startsWith("actions/upload-artifact@")).map(x=>x.with.name.replace(/[$][{][{] github[.]run_id [}][}]/g,"50383691952").replace(/[$][{][{] github[.]run_attempt [}][}]/g,"1"));
ok(equal(artNames,c.possible_original_artifact_names),"four allowed siblings from actual original workflow");
ok(c.parent_terminal_required===false&&c.gate_artifact_must_be_finalized===true&&c.final_all_application_certification==="UNKNOWN","finished selected artifact distinct from final certification");
ok(equal(c.limits,{maximum_outer_member_bytes:536870912,maximum_manifest_bytes:16777216,maximum_original_file_count:32768,maximum_tar_bytes:8589934592,maximum_selected_file_count:128,maximum_member_bytes:16777216,maximum_selected_original_bytes:67108864,maximum_total_export_bytes:100663296,maximum_new_proof_bytes:16777216,maximum_encoded_characters:16777216,chunk_characters:16384}),"all fixed read-only limits");
const fragments=['read_stable(zip_path, contract["zip"])','P.whole_zip(zip_raw, contract["zip_members"], {},','archive["archive"] == members["complete-evidence.tar.gz"]["identity"]','name.startswith("application-join/")','all(name.endswith(".json") for name in selected)','A.materialize_and_receive(P, archive,','summary == compact_summary(report, identity(report_raw))','sorted(expected_copies) == actual_copies','identity(payload) == row["identity"]','app["actual_qualification"] == q','q["binding_identity"] == bindings[b_name]["complete_identity"]','row.get("actual_counts") is None','before["artifact"] == after["artifact"] == contract["complete_fixed_artifact"]','parent_terminal_required=False, parent_success_claimed=False','snapshot_registry_not_conflated_with_later_custody_registry=True','all_encoded <= contract["limits"]["maximum_encoded_characters"]','write_new(output / "failure.txt", traceback.format_exc().encode("utf-8"))'];
for(const fragment of fragments)ok(receive.includes(fragment),"production interface: "+fragment);
ok(!receive.includes("receiver_controls(")&&!receive.includes(".controls("),"no old generic control reexecution");
ok(!receive.includes("subprocess")&&!receive.includes("os.system")&&!receive.includes("Popen"),"new source launches no archived/native/application process");
for(const [n,s] of [["whole_zip",O.zip],["api_json",O.download],["download",O.download],["binary_chunks",O.download],["rows_and_extent",body],["materialize_and_receive",body]])ok(fn(s,n).startsWith("def "+n+"("),"whole original callee interface "+n);
ok(equal(wf.permissions,{contents:"read",actions:"read"})&&Object.keys(wf.jobs).length===1,"read-only workflow permissions");
const st=wf.jobs.receive.steps,sha=identity(F[ns+"/source-lock.json"]).sha256;
ok(st.length===5&&wf.jobs.receive["runs-on"]==="ubuntu-24.04"&&wf.jobs.receive["timeout-minutes"]===30,"bounded five-step receiver workflow");
ok(st[0].with["persist-credentials"]===false&&st[0].with["sparse-checkout"]===ns+"\n"+wfPath,"only fixed new source checkout");
ok(equal(wf.on.push.paths,[wfPath,ns+"/**"]),"no original workflow source or trigger edit");
ok(st[1].run.includes("--check-only")&&st[1].run.includes("--source-lock-sha256 "+sha)&&st[2].run.includes("--source-lock-sha256 "+sha),"same source lock before syntax check and receipt");
ok(st[1].run==="set -euo pipefail\npython3.12 -I -S -B - <<'PY'\n"+C.workflow_pin_python+"PY\npython3.12 -I -S -B "+ns+'/receive.py --source-lock-sha256 '+sha+' --check-only --output "$RUNNER_TEMP/affinity3434-gate-reports/source"\n',"complete source bootstrap reconstructed");
ok(C.workflow_pin_python.includes("pins="+JSON.stringify(p.complete_workflow_pins,null,2)),"all16 complete workflow source pins");
for(const [path,id] of Object.entries(p.complete_workflow_pins))pin(F[path],id,"complete workflow pin "+path);
ok(st[2].run.includes('--cache "$RUNNER_TEMP/affinity3434-gate-only-cache"')&&st[3].with.path===String.fromCharCode(36)+"{{ runner.temp }}/affinity3434-gate-reports","large archive cache outside retained report upload");
ok(st[3].if==="always()"&&st[3].with["include-hidden-files"]===true&&st[3].with["if-no-files-found"]==="error","all original reports and failures always uploaded");
ok(st[4].if==="always()"&&st[4].run==="set -euo pipefail\npython3.12 -I -S -B - <<'PY'\n"+C.workflow_finalize_python+"PY\n","complete official upload finalizer reconstructed");
ok(p.Python_executed===false&&p.original_artifact_bytes_received===false&&p.native_executed===false,"source evidence does not invent Python/ZIP/native execution");
return {schema:"heptatorch.affinity3434.finalized-gate-receiver.source-review.v1",status:"PASS_COMPLETE_GATE_ONLY_RECEIVER_SOURCE_RECONSTRUCTION_AND_INTERFACES",checks,check_count:checks.length,complete_production_file_count:17,complete_production_bytes:p.production_roster.reduce((n,r)=>n+r.bytes,0),original_official_snapshot:{run_status:run.status,job_status:j.status,artifact_id:a.artifacts[0].id,native22:"failure",retained:"failure",normal99:"success",join:"failure"},complete_source_reconstruction:true,whole_archive_schema_forward_global_and_coordinate_inverse:true,old_ZIP_download_and_codec_complete_sources_unchanged:true,original_workflow_unchanged:true,actual_current_Python_executed:false,actual_original_ZIP_received:false,generic_controls_reexecuted:false,archived_code_executed:false,native_executed:false,Torch_executed:false,final_all_application_certification:"UNKNOWN",runtime_qualified:false,qualification:"HOLD"};
}