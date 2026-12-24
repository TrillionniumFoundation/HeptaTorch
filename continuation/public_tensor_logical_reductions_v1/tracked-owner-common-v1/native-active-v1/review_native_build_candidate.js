function createNativeCandidateReviewHelpers(H){
 const checks=[];
 function ok(name,yes,detail={}){if(!yes)throw Error("common native candidate: "+name);checks.push({name,status:"PASS",detail});}
 function canon(v){if(Array.isArray(v))return"["+v.map(canon).join(",")+"]";if(v&&typeof v==="object")return"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";return JSON.stringify(v);}
 const eq=(a,b)=>canon(a)===canon(b);
 function steps(raw){const ms=[...raw.matchAll(/^      - name: (.*)$/gm)];return ms.map((m,i)=>({name:m[1],raw:raw.slice(m.index,ms[i+1]?.index??raw.length)}));}
 function embedded(raw){const ls=raw.split(/(?<=\n)/),out=[];for(let i=0;i<ls.length;i++)if(ls[i]==="          python3.12 -I -S -B - <<'PY'\n"){let body="";for(i++;i<ls.length&&ls[i]!=="          PY\n";i++){if(!ls[i].startsWith("          "))throw Error("whole heredoc indent");body+=ls[i].slice(10);}ok("complete embedded delimiter "+out.length,i<ls.length);out.push(body);}return out;}
 function replay(before,after,edits,label){
  let raw=before;const operations=[];
  for(let i=0;i<edits.length;i++){const e=edits[i],at=[];ok(label+" literal types "+i,typeof e.old==="string"&&e.old.length>0&&typeof e.new==="string");for(let p=raw.indexOf(e.old);p>=0;p=raw.indexOf(e.old,p+e.old.length))at.push(p);ok(label+" exact literal population "+i,at.length===e.count,{count:at.length});for(const p of at.reverse()){operations.push({p,old:e.old,next:e.new});raw=raw.slice(0,p)+e.new+raw.slice(p+e.old.length);}}
  ok(label+" complete forward",raw===after,{identity:H.identity(raw)});
  for(const op of operations.slice().reverse()){ok(label+" reverse whole segment "+op.p,raw.slice(op.p,op.p+op.next.length)===op.next);raw=raw.slice(0,op.p)+op.old+raw.slice(op.p+op.next.length);}
  ok(label+" complete inverse",raw===before,{identity:H.identity(raw)});
  return operations.length;
 }
 function regions(raw){const ms=[...raw.matchAll(/^(?:def|class) ([A-Za-z_]\w*)(?:\(|:)/gm)],out={};for(let i=0;i<ms.length;i++){let end=ms[i+1]?.index??raw.length;const last=raw.indexOf("\nif __name__",ms[i].index);if(last>=0&&last<end)end=last+1;out[ms[i][1]]=raw.slice(ms[i].index,end);}return out;}
 function constant(raw,name){return JSON.parse(raw.match(new RegExp("^"+name+" = json.loads\\(r'''([^\\n]*)'''\\)$","m"))?.[1]??"null");}
 return {checks,ok,eq,steps,embedded,replay,regions,constant};
}

async function reviewCommonNativeBuildCandidate(H,IO,G,inputPin){
 const {checks,ok,eq,steps,embedded,replay,regions,constant}=createNativeCandidateReviewHelpers(H);
 const I=JSON.parse(await IO.read(inputPin));ok("exact review schema",I.schema==="heptatorch.tracked-common.native-build-review-input.v1");
 const data={},originals={};
 for(const [group,target]of[[I.payloads,data],[I.originals,originals]])for(const [role,pin]of Object.entries(group)){
  const raw=await IO.read(pin);ok("whole complete source "+pin.path,eq(H.identity(raw),{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}));target[role]={pin,raw};
 }
 const F=JSON.parse(data.fixture.raw),A=JSON.parse(data.input.raw),oldF=JSON.parse(originals.fixture.raw),proof=JSON.parse(data.derivation.raw),closure=JSON.parse(data.closure.raw);
 const oldSourceEmbedded=embedded(originals.source_workflow.raw),newEmbedded=embedded(data.workflow.raw),oldNative=steps(originals.native_workflow.raw),currentSteps=steps(data.workflow.raw),routeCounts=[];
 const sourceMap={prepare:originals.prepare,build:originals.build,gate:originals.gate,fixture:originals.fixture,workflow:originals.source_workflow,archive:originals.archive_parent};
 for(const r of proof.routes){
  const before=r.role==="checker"?oldSourceEmbedded[1]:sourceMap[r.role].raw;
  if(r.role==="checker")ok("complete original checker embedded identity",eq(H.identity(before),r.before.embedded_identity)&&eq(r.before.workflow,originals.source_workflow.pin));
  else ok("exact original route pin "+r.role,eq(r.before,sourceMap[r.role].pin));
  ok("exact successor route pin "+r.role,eq(r.after,data[r.role].pin));
  const n=replay(before,data[r.role].raw,r.ordered_literal_edits,"route "+r.role);
  ok("complete route count "+r.role,n===r.literal_replacements);routeCounts.push({role:r.role,literals:n});
 }
 for(const r of proof.toolchain_step_routes){
  const before=oldNative[r.step_ordinal].raw,after=currentSteps.find(x=>x.name===oldNative[r.step_ordinal].name)?.raw;
  ok("whole toolchain ancestry "+r.phase,eq(r.workflow,originals.native_workflow.pin)&&eq(H.identity(before),r.original_step));
  ok("whole guarded toolchain step "+r.phase,typeof after==="string"&&eq(H.identity(after),r.current_step));
  routeCounts.push({role:"toolchain-"+r.phase,literals:replay(before,after,r.ordered_literal_edits,"toolchain "+r.phase)});
 }
 ok("all10 routes and45 full literals",routeCounts.length===10&&routeCounts.reduce((s,x)=>s+x.literals,0)===45,{routes:routeCounts});
 for(const r of proof.preserved_regions){
  const before=regions(originals[r.source_role].raw)[r.name],after=regions(data[r.target_role].raw)[r.name];
  ok("complete retained region "+r.target_role+"/"+r.name,after===before+r.following_added_separator&&eq(H.identity(before),r.identity),{following_added_separator:r.following_added_separator});
 }
 ok("all29 complete retained regions",proof.preserved_regions.length===29);
 const read=proof.complete_unchanged_original_pipeline_reader;
 ok("unchanged713 original strict reader",eq(read.source,originals.pipeline.pin)&&eq(H.identity(read.raw),read.identity)&&read.identity.bytes===713&&originals.pipeline.raw.split(read.raw).length===2&&data.guard.raw.split(read.raw).length===2);
 ok("four whole original embedded bodies",newEmbedded.length===4&&eq(newEmbedded.map(x=>H.identity(x)),proof.complete_preserved_current_workflow_embedded));
 for(const i of[4,6,8,20,21,22])ok("whole original native workflow step "+i,currentSteps.some(x=>x.raw===oldNative[i].raw),{name:oldNative[i].name});
 ok("whole24 current workflow steps",currentSteps.length===24);
 const changed=["status","programs","dependencies","files","source_only","native_execution_enabled","actual_logical_composition_SOURCE_gate","actual_tracked_common_SOURCE_gate","held_entry_contract","complete_fixed_file_count","complete_fixed_Python_file_count"];
 for(const key of Object.keys(oldF))if(!changed.includes(key))ok("complete unchanged fixture field "+key,eq(F[key],oldF[key]));
 ok("only3 explicit new fixture fields",eq(Object.keys(F).filter(k=>!(k in oldF)),["predecessor_held_fixture","predecessor_held_entry_contract","current_build_activation"]));
 ok("original HELD fixture retained",eq(F.predecessor_held_fixture,originals.fixture.pin)&&eq(F.predecessor_held_entry_contract,oldF.held_entry_contract));
 for(const role of["prepare","build","gate"]){
  ok("original whole HELD script "+role,originals[role].raw.includes('if __name__ == "__main__":\n    raise RuntimeError(HELD_REASON)\n')&&eq(proof.old_HELD_programs[role],originals[role].pin));
  ok("exact candidate program "+role,eq(F.programs[role],data[role].pin));
 }
 ok("whole new guard bindings",eq(F.dependencies.current_build_source_gate,data.guard.pin)&&eq(F.dependencies.current_build_source_controls,data.controls.pin)&&eq(F.current_build_activation.input,data.input.pin));
 ok("build permission without numeric admission",F.status==="PENDING_ACTUAL_SOURCE_AND_NATIVE"&&F.native_execution_enabled===true&&F.source_only===false&&F.current_build_activation.Runtime_admission_enabled===false&&F.current_build_activation.numerical_qualification_enabled===false&&F.numerical_bundle===null&&F.actual_native_admission===null&&F.actual_current_native_suite_binding===null&&F.actual_tracked_common_build===null);
 ok("whole actual SOURCE semantic gate",eq(A.complete_prior_actual_SOURCE_gate,originals.semantic_gate.pin)&&eq(A.prior_gate_expected,JSON.parse(originals.semantic_gate.raw))&&A.prior_gate_expected.complete_semantic_check_count===16894&&A.prior_gate_expected.targeted_refusal_control_count===30);
 ok("four original SOURCE identities and29parts",eq(A.prior_report_expected.map(x=>[x.role,x.expected_parts,x.identity.bytes]),[["common",4,1370140],["logical",7,2600070],["tracked",4,1563713],["readmission",14,5540446]]));
 ok("archive cannot replace same job SOURCE",A.same_job_required===true&&A.archive_evidence_grants_current_job_execution===false&&A.source_only_controls_before_HIA===true);
 ok("whole guard exact input",eq(constant(data.guard.raw,"FIXED_INPUT"),data.input.pin));
 ok("whole SOURCE exact guard",eq(constant(data.controls.raw,"GUARD"),data.guard.pin));
 ok("whole actual embedded compile identities",eq(constant(data.controls.raw,"EMBEDDED"),newEmbedded.map(x=>H.identity(x))));
 ok("exact64 actual SOURCE controls required",data.controls.raw.includes("len(results) == 64")&&data.guard.raw.includes('control_report["control_count"] == len(control_report["controls"]) == 64'));
 const registry=new Map();
 for(const p of F.files){
  ok("canonical unique fixed input "+p.path,eq(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"])&&!registry.has(p.path)&&!p.path.startsWith("/")&&!p.path.split("/").some(s=>s===".."||s==="."||s==="")&&/^[a-f0-9]{40}$/.test(p.blob_sha)&&/^[a-f0-9]{64}$/.test(p.sha256)&&Number.isInteger(p.bytes)&&p.bytes>=0&&p.bytes<=3145728);
  registry.set(p.path,p);
 }
 ok("all863 fixture files and330 Python",F.files.length===863&&F.complete_fixed_file_count===863&&F.complete_fixed_Python_file_count===330&&F.files.filter(x=>x.path.endsWith(".py")).length===330);
 ok("all854 initial inputs and322 Python",A.files.length===854&&A.complete_fixed_file_count===854&&A.complete_fixed_Python_file_count===322&&A.files.filter(x=>x.path.endsWith(".py")).length===322&&A.files.every(x=>eq(registry.get(x.path),x)));
 ok("all23 original baseline programs must compile",A.baseline.complete_compiled_sources23.length===23&&A.baseline.complete_compiled_sources23.every(x=>eq(registry.get(x.path),x))&&A.author_complete_old_23_programs_read===22&&A.author_unread_legacy_code_body.bytes===1242869&&A.unread_body_required_whole_CI_compile_and_three_identity_check===true);
 const context=JSON.parse(originals.baseline_context.raw);
 ok("unchanged baseline current job context",A.workflow_name===context.workflow_name&&A.job==="native"&&A.checkout_layout.legacy_commit===context.checkout_layout.legacy_commit&&A.checkout_layout.active_relative===".native-active"&&A.checkout_layout.immutable_relative===".frontend"&&data.workflow.raw.startsWith("name: "+context.workflow_name+"\n")&&data.workflow.raw.includes("\n  native:\n"));
 const main=data.build.raw.slice(data.build.raw.indexOf("def main():")),prep=data.prepare.raw.slice(data.prepare.raw.indexOf("def main():")),gate=data.gate.raw.slice(data.gate.raw.indexOf("def main():"));
 ok("complete source binder precedes all cold compiler calls",main.indexOf("bind_current_build_authorization(I, fixture_raw, inputs)")<main.indexOf("B.main(")&&data.build.raw.includes('def native(label, tool, raw, output, limit, inputs):\n    require_build_authorization()\n')&&data.build.raw.includes('def admit_candidate(I, fixture_raw, source, base, native, inputs):\n    require_build_authorization()\n'));
 ok("public native consumer binds full source authorization",data.build.raw.includes("def bind_current_build_authorization(I, fixture_raw, inputs):")&&data.build.raw.includes('current = activation.require_current_source(ROOT, I, fixture_raw)')&&data.build.raw.includes('BUILD_AUTHORIZATION is None or BUILD_AUTHORIZATION == current'));
 ok("prepare full authorization before and after materialization",prep.indexOf("activation.require_current_source(ROOT, I, fixture_raw)")<prep.indexOf("out.mkdir(")&&prep.match(/activation\.require_current_source/g)?.length===2);
 ok("outer full authorization before and after supervisor",gate.indexOf("admission.require_current_source")<gate.indexOf("supervisor.execute")&&gate.match(/admission\.require_current_source/g)?.length===2&&gate.includes("budget=1800"));
 ok("original cold count ELF and stack bounds",data.build.raw.includes("relocations == 31896 < 32768")&&data.build.raw.includes('actual_cold_processes=130')&&data.build.raw.includes('for side in ("a", "b"):')&&data.build.raw.includes('budget["maximum_path_bytes"] <= 8384512')&&data.build.raw.includes('budget["required_stack_bytes"] <= 8388608')&&data.build.raw.includes('budget["reserved_helper_and_startup_bytes"] == 4096')&&data.build.raw.includes('request = b"HIASTKR1" + struct.pack("<3Q", 64, 5, 0) + b"probe"'));
 ok("original2MiB emitter body unchanged",newEmbedded[3].includes("LIMIT=2097152")&&newEmbedded[3]===oldSourceEmbedded[2]);
 ok("all original supervision budgets",A.original_limits.toolchain_outer_seconds===1800&&A.original_limits.common_build_outer_seconds===1800&&A.original_limits.tool_process_seconds===120&&A.original_limits.bootstrap_phase_seconds===600);
 ok("whole original PAX plus full raw failure retention",data.archive.raw.includes('readback = readback_complete_archive(helper, target, roots, manifest)')&&data.workflow.raw.includes("complete-fallback-paths.txt")&&data.workflow.raw.includes("steps.common_archive.outputs.fallback_paths == ''")&&!data.workflow.raw.includes("continue-on-error"));
 const nmap=new Map(Object.values(data).map(x=>[x.pin.path,x.pin]));
 ok("exact current declared closure",closure.records.length===863&&closure.base_tree===I.base_tree&&closure.base_head===I.base_head&&closure.published_existing_paths===855&&closure.new_declared_paths===8);
 const commit=await G.getJSON("/git/commits/"+I.base_head);ok("exact base commit tree",commit.sha===I.base_head&&commit.tree.sha===I.base_tree);
 let existing=0,created=0;
 for(let i=0;i<closure.records.length;i+=4){
  const batch=closure.records.slice(i,i+4);
  const results=await Promise.allSettled(batch.map(r=>G.readPath(I.base_tree,r.pin.path)));
  for(let j=0;j<results.length;j++){
   const result=results[j];if(result.status!=="fulfilled")throw result.reason;
   const r=batch[j],e=result.value;ok("current exact closure row "+r.pin.path,eq(registry.get(r.pin.path),r.pin));
   if(r.kind==="new-immutable-payload"){ok("new absent fixed path "+r.pin.path,e===null&&eq(nmap.get(r.pin.path),r.pin));created++;}
   else {ok("current fixed original Git file "+r.pin.path,e?.type==="blob"&&e.mode==="100644"&&e.sha===r.pin.blob_sha&&eq(e,r.entry));existing++;}
  }
 }
 ok("all855 current and8 new dependencies",existing===855&&created===8);
 for(const role of["fixture","workflow"])ok("new separate operational path "+role,await G.readPath(I.base_tree,data[role].pin.path)===null);
 return {schema:"heptatorch.tracked-common.native-build-hosted-review.v1",status:"PASS_COMPLETE_NATIVE_BUILD_CANDIDATE_SOURCE_REVIEW_PENDING_ACTUAL_CPYTHON_AND_NATIVE",
  input:inputPin,base_head:I.base_head,base_tree:I.base_tree,payloads:I.payloads,originals:I.originals,complete_checks:checks,check_count:checks.length,
  complete_forward_inverse_routes:10,literal_replacements:45,complete_preserved_regions:29,original_pipeline_reader_bytes:713,whole_original_embedded_bodies:4,
  fixture_fixed_files:863,authorization_fixed_files_with_fixture:864,required_current_Python_sources:330,planned_actual_SOURCE_controls:64,
  planned_cold_builds:2,planned_units_per_cold:64,planned_compiler_session_linker_processes:130,planned_owner_probe_preparations:2,
  actual_CPython_executed_by_reviewer:false,actual_native_executed_by_reviewer:false,new_actual_SOURCE_required:true,new_actual_native_build_required:true,
  native_qualification_granted:false,numerical_qualification_granted:false,Runtime_admission_granted:false,full_PyTorch_qualification:false,
  old_HELD_files_modified:false,old_archive_or_log_requests:0,refs_changed:false};
}
