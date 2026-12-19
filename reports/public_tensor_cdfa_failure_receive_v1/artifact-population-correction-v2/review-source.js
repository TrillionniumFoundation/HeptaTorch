function reviewCdfaFailureReceivers(input,publication,U){
 const records=[],need=(x,n)=>{if(!x)throw Error("cdfa source: "+n);records.push(n)};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=s=>U.identity(s),ns=input.namespace;
 const all=publication.complete_files,profiles={};
 function wholeFunction(s,n){let m=new RegExp("^def "+n+"\\(","m").exec(s);need(!!m,"complete function "+n);let r=s.slice(m.index),e=/\n(?:def |if __name__ ==)/.exec(r);return e?r.slice(0,e.index+1):r;}
 function fixed(c,f,label){
  const r=JSON.parse(f["original-run.json"]),j=JSON.parse(f["original-jobs.json"]),a=JSON.parse(f["original-artifacts.json"]);
  need(c.original.run_id===r.id&&c.original.head===r.head_sha&&c.original.attempt===r.run_attempt&&c.original.workflow_id===r.workflow_id&&c.original.path===r.path&&c.original.event===r.event,label+" exact original run");
  need(r.status==="completed"&&r.conclusion==="failure"&&c.original.run_conclusion==="failure",label+" failure retained");
  need(j.total_count===1&&j.jobs.length===1&&j.jobs[0].id===c.original.job_id&&j.jobs[0].head_sha===r.head_sha&&j.jobs[0].run_id===r.id&&j.jobs[0].run_attempt===r.run_attempt,label+" exact complete original job");
  const fail=j.jobs[0].steps.filter(x=>x.conclusion==="failure");
  need(fail.length===1&&fail[0].number===44&&c.original.failure_step===44,label+" actual failed step44");
  need(a.total_count===2&&a.artifacts.length===2&&same(a.artifacts.map(x=>x.id),c.original.complete_original_artifact_ids),label+" both whole artifact records");
  const chosen=a.artifacts.filter(x=>x.id===c.artifact_id);need(chosen.length===1,label+" exact artifact target");
  need(chosen[0].name===c.artifact_name&&chosen[0].size_in_bytes===c.zip.bytes&&chosen[0].digest==="sha256:"+c.zip.sha256&&!chosen[0].expired&&chosen[0].workflow_run.id===r.id&&chosen[0].workflow_run.head_sha===r.head_sha,label+" exact artifact size/hash/origin");
  need(c.publication_native_build_artifact_excluded!==c.artifact_id&&a.artifacts.some(x=>x.id===c.publication_native_build_artifact_excluded),label+" wrong build artifact excluded");
  const lines=f["original-job.log"].split("\n").map(s=>s.replace(/^\d{4}-[^ ]+ /,"")).filter(s=>s.startsWith('{"archive_sha256":')&&s.includes("PASS_COMPLETE_MODE_PRESERVING_ARCHIVE_READBACK"));
  need(lines.length===1&&same(JSON.parse(lines[0]),JSON.parse(f["original-archive-stdout.json"])),label+" exact whole-log archive stdout");
  const ar=JSON.parse(lines[0]);need(ar.archive_sha256===c.tar_sha256&&ar.members===c.members&&ar.full_payload_bytes===c.original_regular_payload_bytes,label+" exact complete TAR tuple");
 }
 const limits={maximum_expanded_ZIP_total_bytes:8589934592,maximum_manifest_bytes:268435456,maximum_checksums_bytes:1024,maximum_selected_member_bytes:16777216,maximum_selected_total_bytes:67108864,maximum_export_files:256,maximum_export_raw_bytes:402653184,maximum_encoded_characters:4194304,raw_part_bytes:675000,maximum_stream_bytes:1048576,chunk_characters:16384,official_metadata_bytes:33554432};
 for(const name of ["autograd","tensor"]){
  const own=ns+"/"+name+"/",f=Object.fromEntries(Object.entries(all).filter(([k])=>k.startsWith(own)).map(([k,v])=>[k.slice(own.length),v])),c=JSON.parse(f["contract.json"]),s=f["receive.py"],parent=input.complete_profile_inputs[name];
  profiles[name]={f,c,s};
  need(Object.keys(f).length===28&&parent.namespace===ns+"/"+name,name+" all isolated28 files");
  fixed(c,f,name);
  for(const [leaf,text]of Object.entries(parent.complete_fixed_files)){need(f[leaf]===text,name+" exact whole original "+leaf);need(same(c.complete_fixed_inputs[own+leaf],id(text)),name+" whole original contract "+leaf);}
  const lock=JSON.parse(f["source-lock.json"]);
  need(lock.schema==="heptatorch.public.tensor-baseline-cdfa-source-lock.v1"&&lock.profile===c.profile_id&&lock.archived_code_executed===false,name+" exact source lock");
  need(Object.keys(lock.files).length===27,name+" all27 source pins");
  for(const[path,pin]of Object.entries(lock.files))need(path.startsWith(own)&&same(id(all[path]),pin),name+" complete locked body "+path);
  need(s.includes('CONTRACT_SHA256 = "'+id(f["contract.json"]).sha256+'"'),name+" executable whole contract pin");
  for(const[k,n]of Object.entries(limits))need(c.limits[k]===n,name+" unchanged bound "+k);
  need(c.limits.maximum_diagnostic_member_bytes===10485760&&c.limits.whole_ZIP_bytes===c.zip.bytes,name+" exact new artifact and stricter diagnostic cap");
  const wf=f["original-workflow.yml"],suffix=name==="autograd"?"/baseline_readback.py":"/readback.py";
  const maps=[...wf.matchAll(/^          pins = (\{[^\n]*\})$/gm)].map(x=>JSON.parse(x[1])).filter(x=>Object.keys(x).some(k=>k.startsWith("tests/public_tensor")&&k.endsWith(suffix)));
  need(maps.length===1&&Object.keys(maps[0]).length===(name==="autograd"?31:17),name+" complete workflow source population");
  for(const[path,pin]of Object.entries(maps[0]))need(same(c.source_pins["workspace/.tensor-source/"+path],pin),name+" whole original workflow source "+path);
  need(Object.keys(c.source_pins).length===Object.keys(maps[0]).length+2,name+" no hidden source binding additions");
  need(Object.keys(c.exact_selected_source_files).length===15,name+" exact15 full selected source bodies");
  for(const[path,v]of Object.entries(c.exact_selected_source_files))need(same(id(f[v.local_file]),v.identity)&&same(c.source_pins[path],v.identity),name+" entire selected archived source "+path);
  need(same(id(f["original-workflow.yml"]),c.complete_original_workflow)&&same(id(f["original-frontend-contract.json"]),c.complete_original_source_contract),name+" original full contract and workflow");
  need(wf.includes('includes += ["'+c.archive_prefix+'"]')&&f["original_archive_writer.py"].includes('format=tarfile.PAX_FORMAT')&&f["original_archive_writer.py"].includes('ARCHIVE = "native-evidence.tar"'),name+" actual original enclosing raw PAX writer scope");
  need(c.maximum_selected_original_count===57&&c.exact_dynamic_relative_paths.length===11,name+" finite full per-session originals");
  need(c.selection_mode===(name==="autograd"?"complete-three-observation":"partial-observation")&&c.exact_static_required_relative_paths.length===(name==="autograd"?9:8)&&c.exact_static_optional_relative_paths.length===(name==="autograd"?0:1),name+" exact independent complete or potentially partial policy");
  for(const path of [c.application_report_path,c.owner_path,c.owner_path+".request.json",c.baseline_prefix+"/a/process/stdout.raw",c.baseline_prefix+"/a/process/stderr.raw"])need(c.bootstrap_required_paths.includes(path),name+" required original diagnostic "+path);
  need(same(c.session_labels,["primary","secondary","returned"])&&same(c.session_sides,["a","b","a"]),name+" original exact session order");
  for(const n of ["identity","physical","stable","stable_digest","write_raw","save","frozen_module","main"])need(wholeFunction(s,n)===wholeFunction(parent.complete_parent_receiver,n),name+" entire unchanged parent helper "+n);
  const sel=wholeFunction(s,"select_baseline"),boot=wholeFunction(s,"bootstrap_observation"),recv=wholeFunction(s,"receive_archive"),ex=wholeFunction(s,"export_complete"),diag=wholeFunction(s,"baseline_diagnostic");
  need(boot.includes("return None, None, pins")&&boot.includes('write_raw(output / "bootstrap" / name, value)'),name+" missing observation is explicit and full Owner bootstrap survives");
  need(sel.includes("rows = None")&&sel.includes('contract["session_labels"][:len(rows)]')&&sel.includes('names_derived_from_complete_observation=report is not None'),name+" missing or incomplete observation not fabricated");
  need(sel.includes('original_relative(manifest, row["journal"], "runner-temp")')&&sel.includes('journal == base + "/secondary-journal"')&&sel.includes('relative.parent == parent'),name+" random names only from original complete row");
  const inverse=wholeFunction(s,"original_relative");need(inverse.includes('"\\0" not in absolute')&&inverse.includes('".." not in value.parts')&&inverse.includes("root in value.parents")&&inverse.includes("original_absolute(manifest, result) == absolute"),name+" complete canonical containment and inverse");
  const seq=["Z.zip_directory(","D.member_table(","Z.whole_zip(","bootstrap_observation(","select_baseline(","D.parse_tar(","stable_digest("].map(x=>recv.indexOf(x));
  need(seq.every(x=>x>=0)&&seq.every((x,i)=>!i||x>seq[i-1]),name+" complete archive validation ordering");
  need(recv.includes('whole_tar == tar_pin and set(visited) == set(by_terminal)')&&recv.includes("value == original")&&recv.includes("for name, pin in bootstrap_pins.items():"),name+" full TAR and source/body/bootstrap bindings");
  need(s.includes('and job == frozen[1]["jobs"][0] and artifacts == frozen[2]')&&s.includes('prefix + "/attempts/" + str(fixed["attempt"])'),name+" exact attempt and both official populations");
  const official=wholeFunction(s,"official"),control=f["source-controls.py"];
  need(official.includes('need(artifacts["total_count"] == len(artifacts["artifacts"]) == 2\n')&&official.includes('and [item["id"] for item in artifacts["artifacts"]] == fixed["complete_original_artifact_ids"]'),name+" actual emitted Python checks the complete two-ID population");
  need(!official.includes('the complete original one-artifact list')&&!official.includes('artifact = artifacts["artifacts"][0]'),name+" stale one-row gate and positional selection absent");
  need(official.includes('candidates = [item for item in artifacts["artifacts"] if item["id"] == contract["artifact_id"]]')&&official.includes('need(len(candidates) == 1')&&official.includes('artifact = candidates[0]'),name+" unique actual fixed-ID selection");
  need(official.includes('and job == frozen[1]["jobs"][0] and artifacts == frozen[2]')&&official.includes('complete_original_artifact_population=artifacts'),name+" complete original rows and full receipt preserved");
  need(control===input.complete_source_controls,name+" complete shared actual Python controls pinned");
  need(control.includes('code = compile(raw["receive.py"], module.__file__, "exec",')&&control.includes('exec(code, module.__dict__)')&&control.includes('types.ModuleType("_fixed_cdfa_official_source_control")'),name+" actual whole generated receiver compiled under non-main identity");
  need(control.includes('binding = module.official(api, contract, "SOURCE_CONTROL_NO_NETWORK"')&&control.includes('class FrozenMetadataAPI:'),name+" controls invoke actual official with only metadata API fixture");
  need(control.includes('need(selected_index == (0 if root.name == "autograd" else 1)'),name+" actual original row zero versus row one checked");
  for(const label of ["missing-selected-artifact","missing-excluded-build-artifact","replaced-selected-ID","replaced-excluded-ID","duplicate-selected-ID","selected-size-changed","selected-digest-changed","excluded-complete-row-changed","whole-population-reordered","wrong-total-count"])need(control.includes('changed("'+label+'"'),name+" actual Python refusal source "+label);
  need(control.includes('need(not refuse, "mutated actual official() unexpectedly accepted "')&&control.includes('need(refuse, "positive actual official() must accept frozen metadata: "'),name+" both positive and unexpected acceptance are fatal");
  need(control.includes('save(output / "failure.json"')&&control.includes('traceback=traceback.format_exc()')&&control.includes('complete_results=results'),name+" complete controls outcomes and actual failures persisted");
  need(control.includes('for name in needed:\n            need((root / name).read_bytes() == raw[name]')&&!control.includes('D.download(')&&!control.includes('parse_tar('),name+" complete inputs reread and no archive operations");
  need(ex.includes('paths = sorted(path for path in output.rglob("*")')&&ex.includes('if relative == "original-manifest.json"')&&ex.includes('total_encoded <= limits["maximum_encoded_characters"]'),name+" original Path-order whole manifest and encoded gate");
  need(ex.indexOf('write_raw(output / "transport-inventory.json", inventory_raw)')<ex.indexOf('total_encoded <= limits["maximum_encoded_characters"]'),name+" full inventory before budget refusal");
  need(!diag.includes("verify_completed(")&&diag.includes("actual_live_build_proof_recomputed=False")&&diag.includes("complete_original_Owner=owner")&&diag.includes("complete_original_owner_request=request"),name+" no new live proof, complete original Owner retained");
  need((s.match(/\b[DZ] = frozen_module\(/g)||[]).length===2&&!s.includes("subprocess.")&&!s.includes("os.system("),name+" no archived process execution");
  need(c.scope.original_runtime_or_session_modified===false&&c.scope.complete_application_qualified===false&&c.actual_new_receiver===null,name+" source-only scope");
  need(publication.complete_original_source_derivations[name].complete_forward_equal&&publication.complete_original_source_derivations[name].complete_coordinate_inverse_equal,name+" full source derivation verified");
 }
 const w=all[input.workflow_path];need(Object.keys(all).length===57,"complete57 production files");
 need((w.match(/^      - name:/gm)||[]).length===5&&w.includes("max-parallel: 1")&&w.includes("fail-fast: false")&&w.includes("timeout-minutes: 90"),"five original roles with sequential two-profile matrix");
 need(w.includes("  contents: read\n  actions: read")&&!w.includes("contents: write")&&(w.match(/GH_TOKEN:/g)||[]).length===1,"readonly token and single receive scope");
 need(w.includes('assert profile in ("autograd", "tensor")')&&w.includes('case "$RECEIVE_PROFILE" in autograd|tensor)'),"only two exact CLI choices");
 need((w.match(/if: always\(\)/g)||[]).length===2&&w.includes("if-no-files-found: error"),"complete failure archives and actual upload identities");
 need(w.includes('actual == set(lock["files"]) | {prefix + "source-lock.json"}')&&w.includes("compile(source")&&!w.includes("exec(compile("),"source exact census and complete compilation before actual official controls");
 for(const name of ["autograd","tensor"])need(w.includes(id(profiles[name].f["source-lock.json"]).sha256),name+" exact workflow source lock");
 need(w.includes('/$RECEIVE_PROFILE/source-controls.py"')&&w.includes('--source-root "$GITHUB_WORKSPACE/tools/public_tensor_baseline_cdfa_failure_receive_v1/$RECEIVE_PROFILE"'),"actual controls CLI uses same fixed profile");
 need(w.includes('--source-lock-sha256 "$SOURCE_LOCK_SHA256"')&&w.includes('/$RECEIVE_PROFILE/official-controls"'),"controls pin and separate always-archived sibling output");
 need(w.indexOf('/$RECEIVE_PROFILE/source-controls.py"')<w.indexOf("      - name: Receive complete fixed original ZIP"),"actual controls complete before any archive download");
 for(const key of ["producer-root","output","cache","source-lock-sha256"])need(w.includes("--"+key+" ")&&profiles.autograd.s.includes(key),"actual CLI "+key);
 need(w.includes("hia-public-tensor-cdfa-original-cache/$RECEIVE_PROFILE")&&w.includes("hia-public-tensor-cdfa-original/$RECEIVE_PROFILE/receipt"),"fresh separated cache and export roots");
 const norm=(s,n)=>s.replaceAll(ns+"/"+n,"@NAMESPACE@").replace(/^CONTRACT_SHA256 = "[a-f0-9]{64}"$/m,'CONTRACT_SHA256 = "@CONTRACT@"');
 need(norm(profiles.autograd.s,"autograd")===norm(profiles.tensor.s,"tensor"),"one complete receiver except isolated namespace and fixed contract");
 const negative=[];
 for(const[k,mutate]of [["run",x=>x.original.run_id++],["artifact",x=>x.artifact_id=x.publication_native_build_artifact_excluded],["zip",x=>x.zip.sha256="0".repeat(64)],["tar",x=>x.members++],["step",x=>x.original.failure_step=43]]){
  const c=JSON.parse(JSON.stringify(profiles.tensor.c));mutate(c);let error=null;try{fixed(c,profiles.tensor.f,"refusal "+k)}catch(e){error=e.message}
  need(error!==null,"independent original metadata refusal "+k);negative.push({label:k,actual_error:error});
 }
 return {schema:"heptatorch.public.tensor-cdfa.two-profile-source-review.v1",status:"PASS_FINITE_SOURCE_ONLY",check_count:records.length,complete_checks:records,complete_metadata_negative_controls:negative,complete_production_identities:Object.fromEntries(Object.entries(all).map(([k,v])=>[k,id(v)])),original_failure_reclassified:false,archive_received:false,Python_executed:false,native_executed:false,Torch_executed:false,individual_actual_failure_fields:"UNKNOWN_UNTIL_ORIGINAL_BYTES",live_build_proof_recomputed:false,actual_generated_Python_controls_executed:false,actual_generated_Python_controls_required_per_profile:{positive:1,refusals:10}};
}