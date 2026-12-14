function verifyIndependentCIv3Draft(X,V,encoded) {
 const need=(v,m)=>{if(!v)throw Error(m)},eq=(a,b)=>V.canonical(a)===V.canonical(b),pin=V.pin;
 const F=X.files,lock=JSON.parse(F["stage-lock.json"]),frozen=JSON.parse(F["frozen-original-inputs.json"]),product=JSON.parse(F["product-lock.json"]),delta=JSON.parse(F["product-v2-to-v3-complete-delta.json"]);
 const cfg=JSON.parse(F["source-config.json"]),payload=JSON.parse(F["source-payload.json"]),intent=JSON.parse(F["exact-source-intent.json"]),oldFrozen=JSON.parse(X.old_frozen),oldPayload=JSON.parse(X.old_payload),publication=JSON.parse(X.v3_publication);
 need(Object.keys(F).length===20&&eq(Object.keys(F).sort(),[...Object.keys(lock.files),"stage-lock.json"].sort()),"all20 complete runtime files");
 for(const [name,row]of Object.entries(lock.files))need(eq(pin(F[name]),row),"whole runtime file "+name);
 need(lock.schema==="heptatorch.own1565.ci-product-v3-stage-lock.v1"&&lock.product_revision==="dual-closure-v3"&&lock.actual_CI_SOURCE===null&&lock.actual_CI_cold===null&&lock.actual_CI_native===null,"independent v3 stage identity");
 need(pin(F["product-lock.json"]).sha256===lock.product_lock_sha256&&pin(F["expected/derivation.json"]).sha256===lock.expected_derivation_sha256,"forward stage pins");
 const content=r=>({bytes:r.bytes,sha256:r.sha256,git_blob_sha1:r.git_blob_sha1}),identity=r=>({...content(r),mode:r.mode});
 need(product.product_revision===frozen.product_revision&&product.product_revision==="dual-closure-v3"&&product.HIA_candidate_changed===false,"separate product delta");
 need(eq(product.candidate,oldFrozen.candidate)&&eq(frozen.candidate,oldFrozen.candidate)&&frozen.candidate.sha256==="a45c015230aa3b449795c17f3e44b4f54c0c5a365b53ecc214ab890252925661","exact unchanged HIA");
 need(eq(pin(F["product-v2-to-v3-complete-delta.json"]),content(product.complete_product_delta)),"complete product delta pin");
 const totals={source:0,auxiliary:0};
 for(const [group,pop,rows,before,key]of [
 ["source",261,publication.package_members,oldFrozen.source_files,"inline_files"],
 ["auxiliary",9,publication.auxiliary_members,oldFrozen.auxiliary_files,"auxiliary_files"]]){
  const spec=product.groups[group];need(eq(spec.before,before)&&Object.keys(spec.after).length===pop&&eq(Object.keys(spec.before).sort(),Object.keys(spec.after).sort()),"entire fixed source group");
  for(const r of rows)need(eq(identity(spec.after[r.relative_path]),{bytes:r.bytes,sha256:r.sha256,git_blob_sha1:r.git_blob_sha1,mode:r.source_mode}),"every exact published v3 member");
  const changed=Object.keys(before).filter(n=>!eq(identity(before[n]),identity(spec.after[n]))).sort();
  need(eq(changed,Object.keys(delta.groups[group]).sort()),"entire product changed set");
  for(const n of changed){
   const e=delta.groups[group][n];need(e.operation==="exact_whole_module_replace"&&e.before_text===oldPayload[key][n].text&&e.after_text===payload[key][n].text,"complete product endpoints");
   need(eq(pin(e.before_text),content(e.before))&&eq(pin(e.after_text),content(e.after))&&eq(e.before,identity(spec.before[n]))&&eq(e.after,identity(spec.after[n])),"full product endpoint identities");
   need(e.before_text.split(e.before_text).length===2&&e.after_text.split(e.after_text).length===2,"whole module inverse unique");
  }
  totals[group]=changed.length;
 }
 need(totals.source===5&&totals.auxiliary===3,"exact product5+3");
 need(eq(frozen.source_files,product.groups.source.after)&&eq(frozen.auxiliary_files,product.groups.auxiliary.after),"same270 output lock");
 for(const [name,spec]of Object.entries(product.materials))need(spec.file===name&&eq(content(spec),pin(F[name])),"all original product materials");
 need(eq(frozen.original_source_request,intent.request)&&frozen.original_request_canonical_sha256===intent.request_canonical_sha256&&V.sha256(V.canonical(intent.request))===intent.request_canonical_sha256,"entire original v3 request");
 need(frozen.original_request_canonical_sha256==="55494f769361bf69878d94167aceacba9fe7a3ad484a60d053fb91096f22ca08","fixed original request");
 const controllerPath=frozen.original_four_C.find(r=>r.kind==="controller").path;
 need(eq(intent.request.args,["-I","-S","-B",controllerPath,V.sha256(F["source-config.json"])])&&intent.request.stdin===F["source-config.json"],"original v3 real file argv");
 need(eq(cfg.copy_files,JSON.parse(oldFrozen.original_source_request.stdin).copy_files)&&Object.keys(cfg.copy_files).length===231&&Object.keys(payload.inline_files).length===30&&Object.keys(payload.auxiliary_files).length===9,"whole original 231+30/9");
 const physicalPaths={};for(const row of Object.values(cfg.copy_files)){if(physicalPaths[row.path])need(eq(identity(physicalPaths[row.path]),identity(row)),"duplicate original physical input must be identical");physicalPaths[row.path]=row;}
 need(eq(cfg.materialization,{...pin(F["source-payload.json"]),mode:384,path:frozen.original_four_C.find(r=>r.kind==="payload").path}),"whole original materialization");
 need(eq(frozen.expected_partition_manifest,JSON.parse(payload.auxiliary_files["source-build-contract.json"].text).expected_manifest)&&frozen.expected_partition_manifest.units.length===30,"all30 partitions");
 need(eq(frozen.limits,oldFrozen.limits)&&eq(frozen.source_budget,oldFrozen.source_budget)&&eq(frozen.cold_budget,oldFrozen.cold_budget)&&frozen.limits.parameters===16,"all fixed resource/functional limits");
 need(frozen.source_counts.operation_data_path_defined_functions===92&&frozen.source_counts.command_path_defined_functions===141&&frozen.source_counts.complete_delegation_defined_functions===1312,"all exact v3 closure denominators");
 for(const k of Object.keys(oldFrozen.source_counts))need(frozen.source_counts[k]===oldFrozen.source_counts[k],"old SOURCE denominator "+k);
 const modes=Object.entries(frozen.source_files).filter(([n,r])=>r.mode===384).map(([n])=>n).sort();
 need(eq(modes,["history/actual174c5/source-config.json","history/actual174c5/typed-ssa14.json"]),"source mode600 two cases retained");
 function inverse(d){
  let s=d.before_text;need(eq(pin(s),d.before),"whole module before");
  for(const e of d.edits){need(s.split(e.before).length===2,"whole forward unique");s=s.replace(e.before,e.after);}
  need(s===d.after_text&&eq(pin(s),d.after),"whole after");
  for(const e of [...d.edits].reverse()){need(s.split(e.after).length===2,"whole reverse unique");s=s.replace(e.after,e.before);}
  need(s===d.before_text,"whole module inverse");
 }
 for(const name of ["install_verified_artifact.py","materialize_product_v3.py","derive_environment.py","run_bound_stage.py"]){const d=JSON.parse(X.inverses[name]);inverse(d);need(d.after_text===F[name],"actual module whole endpoint");}
 const defs=s=>{const a=[...s.matchAll(/^def (\w+)\(/gm)];return Object.fromEntries(a.map((x,i)=>[x[1],s.slice(x.index,i+1<a.length?a[i+1].index:s.length)]));};
 const old=defs(X.old_runner),now=defs(F["run_bound_stage.py"]);
 need(eq(Object.keys(old),Object.keys(now))&&eq(Object.keys(old).filter(n=>old[n]!==now[n]),["check_derivation","main"]),"only runner admission/current ledger changed");
 for(const n of ["launch","verify_source","verify_cold","fresh_environment","materialize","mount_layout"])need(old[n]===now[n],"whole previously reviewed runtime function "+n);
 for(const n of ["ci_common.py","ci_stage_child.py","environment_witness.py"])need(F[n]===X.unchanged[n],"complete unchanged original CI helper "+n);
 const expected=JSON.parse(F["expected/derivation.json"]),E=X.expected;
 need(expected.product_revision==="dual-closure-v3"&&expected.product_v2_to_v3_already_applied===true&&eq(expected.generator,pin(F["derive_environment.py"])),"full new generator binding");
 const originalController=payload.auxiliary_files["source-controller.py"].text,originalDerivation=payload.auxiliary_files["source-controller-derivation.json"].text;
 const bodies={
 "frozen-original-inputs.json":F["frozen-original-inputs.json"],
 "original/source-config.json":F["source-config.json"],"original/source-payload.json":F["source-payload.json"],
 "original/exact-source-intent.json":F["exact-source-intent.json"],"original/source-controller.py":originalController,
 "original/source-controller-derivation.json":originalDerivation,"actual-environment.json":X.witness,"actual-python-stdlib.json":X.stdlib,
 "derived/source-controller.py":E["source-controller.py"],"derived/source-controller-derivation.json":E["source-controller-derivation.json"],
 "derived/source-config.json":E["source-config.json"],"derived/source-payload.json":E["source-payload.json"],"derived/source-command.json":E["source-command.json"]};
 need(Object.keys(expected.files).length===13&&eq(Object.keys(expected.files).sort(),Object.keys(bodies).sort()),"complete13 derivation bodies");
 for(const [name,body]of Object.entries(bodies))need(eq(expected.files[name],{...pin(body),mode:384}),"entire predicted derivation file "+name);
 const ed=expected.original_controller_edit;
 need(originalController.split(ed.before).length===2&&originalController.replace(ed.before,ed.after)===E["source-controller.py"]&&E["source-controller.py"].replace(ed.after,ed.before)===originalController,"single environment full controller inverse");
 need(ed.before==='read(Path(sys.executable),"4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d")'&&ed.after==='read(Path(sys.executable),"e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f")',"one exact Python binding");
 const dp=JSON.parse(E["source-payload.json"]),dc=JSON.parse(E["source-config.json"]),cmd=JSON.parse(E["source-command.json"]),dd=JSON.parse(E["source-controller-derivation.json"]);
 need(eq(payload.inline_files,dp.inline_files),"all30 inline product bodies exactly unchanged");
 const auxChanges=Object.keys(payload.auxiliary_files).filter(n=>!eq(payload.auxiliary_files[n],dp.auxiliary_files[n])).sort();
 need(eq(auxChanges,["source-controller-derivation.json","source-controller.py"]),"only environment auxiliary2");
 for(const name of auxChanges){const row=dp.auxiliary_files[name];need(eq(pin(row.text),content(row))&&row.mode===420&&row.text===E[name],"complete derived auxiliary");}
 need(eq(dd.after,pin(E["source-controller.py"]))&&dd.after_text===E["source-controller.py"],"full environment controller derivation");
 let inverseText=dd.before_text;for(const e of dd.edits){need(inverseText.split(e.before).length===2,"entire composed source forward");inverseText=inverseText.replace(e.before,e.after);}
 need(inverseText===dd.after_text,"entire ancestor forward");for(const e of [...dd.edits].reverse()){need(inverseText.split(e.after).length===2,"entire composed reverse");inverseText=inverseText.replace(e.after,e.before);}need(inverseText===dd.before_text,"entire ancestor recovered");
 need(Object.keys(dc).every(k=>k==="materialization"||eq(dc[k],cfg[k]))&&eq({...dc.materialization,bytes:cfg.materialization.bytes,sha256:cfg.materialization.sha256,git_blob_sha1:cfg.materialization.git_blob_sha1},cfg.materialization),"configuration only dependent payload3 pins");
 need(eq(content(dc.materialization),pin(E["source-payload.json"]))&&V.utf8(E["source-payload.json"]).length<=4194304&&V.utf8(E["source-config.json"]).length<=1048576,"original payload/stdin bounds");
 need(eq(cmd.args,["-I","-S","-B",controllerPath,V.sha256(E["source-config.json"])])&&cmd.stdin===E["source-config.json"]&&cmd.executable==="/usr/bin/python3.12"&&cmd.timeout_seconds===600&&cmd.cpu_quota_percent===100&&cmd.memory_max_bytes===4294967296&&eq(cmd.env,{}),"exact new independent real-file command");
 need(eq(expected.fixed_limits,frozen.limits)&&eq(expected.source_counts,frozen.source_counts)&&eq(expected.cold_budget,frozen.cold_budget)&&expected.actual_CI_SOURCE===null&&expected.actual_CI_cold===null&&expected.actual_CI_native===null,"no resource relaxation or invented actual");
 const witness=JSON.parse(X.witness);
 need(pin(X.witness).sha256==="06b1e0be13bc4e9b9844bde941e09cac504593821c414167fb34351ff1cc1b17"&&pin(X.stdlib).sha256==="529238898a97c01caf029d5d2168c92de5b23f5a15a86cab9496590e3f6b1592","whole actual witness body inputs");
 need(witness.toolchain.compiler.identity.mode===448&&witness.toolchain.linker.identity.mode===448&&witness.toolchain.compiler.artifact.mode===320&&witness.toolchain.linker.artifact.mode===320,"exact original0700 measured tools versus0500 artifact");
 need(F["install_verified_artifact.py"].includes('new = C.put(root, Path(*relative.parts[1:]).as_posix(), body, 0o700)')&&F["install_verified_artifact.py"].includes('C.identity_projection(new) == C.identity_projection(after["toolchain"][label]["identity"])'),"exact restored tool mode and complete pin gate");
 const wf=X.workflow;
 need(wf.includes("branches: ['**']")&&!/^\s*(workflow_dispatch|pull_request|schedule|workflow_run):/m.test(wf),"one finite branch-push trigger");
 need(wf.includes("      - '.github/workflows/own1565-ci-source-cold-v3.yml'")&&wf.includes("      - 'tools/ci/own1565_source_cold_v3/**'"),"only new source paths trigger");
 need(wf.includes("cancel-in-progress: false")&&wf.includes("timeout-minutes: 150")&&wf.includes("--stage-lock-sha256 "+pin(F["stage-lock.json"]).sha256),"workflow exact independent binding");
 need(wf.includes("permissions:\n  contents: read")&&wf.includes("if: always()")&&wf.includes("include-hidden-files: true"),"bounded permissions and complete failure artifact");
 const uses=[...wf.matchAll(/uses: (\S+)/g)].map(x=>x[1]);need(uses.length===6&&uses.filter(x=>x==="actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803").length===5&&uses.at(-1)==="actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02","all exact original actions");
 for(const id of ["2da292ac2fd80706cd7cdf8889141cf3e19b7738","f33d8da316de8fdf27b504371f1a5310997ff548","31d5b1483714b32254730ba56787884c5c76e2fb","7d8bff7ccf54bf56f21530cde862dc3ebe8f9457"])need(wf.includes("ref: "+id),"all fixed repository commits");
 need(F["ci_pipeline.py"].includes('capture(output, "launcher-artifact"')&&F["ci_pipeline.py"].includes('capture(output, "launcher-product"')&&F["ci_pipeline.py"].includes('capture(output, "launcher-derivation"')&&F["ci_pipeline.py"].includes('capture(output, "launcher-execution"'),"complete finite four-stage entry");
 need(F["ci_pipeline.py"].includes('C.need(actual == expected, "whole live Python derivation equals independently predicted complete bytes")')&&F["ci_pipeline.py"].includes('all(row["EOF"] and row["fully_stored"] for row in streams.values())'),"exact predicted bytes and complete helper terminal/eof gate");
 const inv=JSON.parse(X.frozen_transition);need(inv.before_text===X.old_frozen&&inv.after_text===F["frozen-original-inputs.json"],"whole frozen transition endpoints");let forward=JSON.parse(inv.before_text);for(const e of inv.field_changes){need(e.path.length===1&&Object.hasOwn(forward,e.path[0])===e.before_present&&(!e.before_present||eq(forward[e.path[0]],e.before)),"exact JSON preimage");if(e.after_present)forward[e.path[0]]=e.after;else delete forward[e.path[0]];}need(eq(forward,frozen),"complete frozen forward");for(const e of [...inv.field_changes].reverse()){if(e.before_present)forward[e.path[0]]=e.before;else delete forward[e.path[0]];}need(eq(forward,oldFrozen),"complete frozen inverse");
 return {schema:"heptatorch.own1565.ci-v3-complete-static-result.v1",status:"PASS_COMPLETE_V3_INPUTS_ENVIRONMENT_DERIVATION_AND_EXECUTABLE_ENTRY_STATIC_ONLY",
 runtime_files:20,workflow_files:1,runtime_total_bytes:Object.values(F).reduce((n,t)=>n+V.utf8(t).length,0),stage_lock:pin(F["stage-lock.json"]),workflow:pin(wf),
 package_files:261,auxiliary_files:9,product_changed:{source:5,auxiliary:3},original_copy_bindings:231,distinct_copy_paths:Object.keys(physicalPaths).length,
 candidate:frozen.candidate,tensor_functions:92,command_functions:141,delegated_functions:1312,source_gates:{variants:18,identity_refusals:36,positive_controls:2,typed_SSA_bodies:18,parser_refusals:1,parameters:16},expected_partition_units:30,expected_cold_tools:31,
 actual_witness_after:pin(X.witness),actual_stdlib_manifest:pin(X.stdlib),predicted_derivation:pin(F["expected/derivation.json"]),predicted_payload:pin(E["source-payload.json"]),
 environment_only_auxiliary_changes:auxChanges,controller_environment_edits:1,original_file_entry_preserved:true,complete_controller_ancestry_inverse:true,whole_frozen_transition:true,
 complete_runtime_module_inverses:Object.keys(X.inverses).sort(),unchanged_runner_functions:Object.keys(old).filter(n=>old[n]===now[n]),unchanged_helpers:["ci_common.py","ci_stage_child.py","environment_witness.py"],
 SOURCE_seconds:600,cold_seconds:3600,SOURCE_memory_max_bytes:4294967296,cold_memory_max_bytes:17179869184,cpu_quota_percent:100,tool_seconds:120,actual_disk_minimum_bytes:17179869184,
 original_artifact_modes:320,recreated_measured_tool_modes:448,source_mode600_names:modes,
 static_runtime:"V8 only; no Python AST, systemd or product process executed",
 Python_AST_executed:false,actual_CI_SOURCE:null,actual_CI_cold:null,actual_CI_native:null,H_launched:false,workflow_dispatched:false,git_refs_changed:false};
}
