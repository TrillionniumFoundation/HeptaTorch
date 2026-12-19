
return function reviewSaved6PublishedWorkflow(input,generated,U){
"use strict";
const id=U.identity,copy=x=>JSON.parse(JSON.stringify(x)),checks=[];
const norm=x=>Array.isArray(x)?x.map(norm):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])])):x;
const eq=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
const yes=(label,value,evidence)=>{checks.push({label,passed:!!value,evidence:evidence??null});if(!value)throw Error(label)};
const gate=JSON.parse(input.gate_workflow),old=JSON.parse(input.old_application_workflow),wf=generated.complete_workflow,prior=JSON.parse(input.provisional_contract),c=generated.complete_final_contract;
const ns="tests/rankn_f32_dag22_saved6_native3445_v1",path=".github/workflows/hia-saved6-prefix3445-native22.yml",g=gate.jobs.native.steps,o=old.jobs.native.steps,s=wf.jobs.native.steps;
yes("exact published gate",input.gate_publication_commit==="9032108337b80ec7e4123495d5a5622302b643a2");
yes("complete native workflow parent",eq(id(input.gate_workflow),{bytes:57661,sha256:"3cf5ea3a95dadcb673b4bcabb3798d807a4a2b6d42585566710339b0f7442d3c"}));
yes("complete application workflow parent",eq(id(input.old_application_workflow),{bytes:56591,sha256:"1c8e30ee95f4016930dc007532a0633d1028bc236dd9eda17641cabaed295499"}));
yes("complete provisional contract",eq(id(input.provisional_contract),{bytes:62516,sha256:"91a3f68440dbf413f24163d10bd4310afdaf91ad5495e00f8a813e7e2136ee61"}));
yes("complete29 original roster",eq(id(JSON.stringify(input.provisional_roster,null,2)+"\n"),{bytes:9813,sha256:"f56981d490ad58e092f424b2e564e04c1282e0248dce2ac49eca98643fb145ca"}));
yes("only two complete production outputs",eq(Object.keys(generated.files).sort(),[ns+"/contract.json",path].sort()));
yes("complete workflow encoding",JSON.stringify(wf,null,2)+"\n"===generated.files[path]);
const restored=copy(c);restored.native_gate.publication_commit=null;restored.native_gate.publication_pending=true;restored.shared_cold_execution.native_gate_publication=null;
yes("only three publication fields changed",eq(restored,prior));
yes("both publication pins agree",c.native_gate.publication_commit===input.gate_publication_commit&&c.shared_cold_execution.native_gate_publication===input.gate_publication_commit&&c.native_gate.publication_pending===false);
yes("runtime unknown and HOLD",c.qualification==="HOLD"&&c.runtime_qualified===false&&c.candidate_native===null&&c.actual_native_run===null&&c.actual_reference_run===null&&c.full_pytorch_rewrite_complete===false);
yes("new source identity",c.source.bytes===11342766&&c.source.sha256==="79ff500283b3ef68021f6a0b2839f809e7c875a5efcae0fd4f4cc8cc286f6932"&&c.source_functions===3445);
yes("new Owner identity",c.required_Owner.bytes===26483&&c.required_Owner.sha256==="09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19");
for(const key of ["original_limits","source_partition_limits","native_tool_timeout_seconds","outer_phase_timeout_seconds","original_toolchain_phase_timeout_seconds","complete_actual_Owner_paths"])yes("native contract unchanged "+key,eq(c.native_gate[key],prior.native_gate[key]));
for(const key of ["planned_population","reference","supervision_seconds","source_gate_timeout_seconds","archive","producer_inputs","local_inputs"])yes("application whole field unchanged "+key,eq(c[key],prior[key]));
yes("fresh63 objects twice and128 children",c.native_gate.units===63&&c.native_gate.cold_builds===2&&c.native_gate.compiler_linker_children===128&&c.native_gate.actual_image_identity_not_prebound===true);
yes("same job fresh actual image binding",c.shared_cold_execution.same_job_required===true&&generated.complete_scope.gate_previous_run_receipts_reused===false);
yes("44native22reference planned only",c.planned_population.native_processes===44&&c.planned_population.reference_trajectories===22&&c.planned_population.reference_supervised_numerical_processes===1);
yes("exact21 steps",s.length===21&&g.length===13&&o.length===21);
yes("original job machine shell budget",wf.jobs.native["runs-on"]===gate.jobs.native["runs-on"]&&wf.jobs.native["timeout-minutes"]===360&&eq(wf.jobs.native.defaults,gate.jobs.native.defaults));
yes("permissions unchanged",eq(wf.permissions,gate.permissions)&&wf.permissions.contents==="read");
yes("no masked failures or forbidden job env",!JSON.stringify(wf).includes("continue-on-error")&&!wf.env&&!wf.jobs.native.env);
yes("fixed branch/manual trigger",eq(wf.on.push.branches,gate.on.push.branches)&&eq(wf.on.workflow_dispatch,gate.on.workflow_dispatch));
yes("isolated trigger",eq(wf.on.push.paths,[ns+"/**","tools/current_runtime/saved6_prefix_native3445_v1/**","tools/current_runtime/saved6_prefix_partition3445_v1/**","tools/current_runtime/saved6_prefix_commit_v1/**",path]));
yes("isolated concurrency",wf.concurrency.group==="hia-saved6-prefix3445-native22-"+"$"+"{{ github.ref }}"&&wf.concurrency["cancel-in-progress"]===false);

const nativeMap=[0,1,2,4,8,9,10,11,12,14,15,16,17],back=copy(gate);back.jobs.native.steps=[];
for(let n=0;n<13;n++){
 const step=copy(s[nativeMap[n]]);
 if(n===0){step.name=g[0].name;for(const suffix of ["/tools/current_runtime/current_f32_small_reduce_validation_v1/common.py","/"+path,"/"+ns]){yes("exact sparse suffix "+suffix,step.with["sparse-checkout"].endsWith(suffix+"\n"));step.with["sparse-checkout"]=step.with["sparse-checkout"].slice(0,-suffix.length-1);}}
 if(n===8){yes("single added cold id",step.id==="saved6_affinity_cold");delete step.id;}
 yes("complete native step preserved "+n,eq(step,g[n]),{candidate_index:nativeMap[n],original_identity:id(JSON.stringify(g[n]))});
 back.jobs.native.steps.push(step);
}
yes("whole native workflow inverse",JSON.stringify(back,null,2)+"\n"===input.gate_workflow);
yes("full17 reference checkout unchanged",eq(s[3],o[3])&&s[3].with.ref==="efc7dff6c52bcc0021f2aaa618b54f226c55f02d"&&s[3].with["sparse-checkout"].trimEnd().split("\n").length===17);
yes("seven application step derivations",eq(generated.complete_application_step_derivations.map(x=>x.original_step),[5,6,7,13,18,19,20]));
for(const row of generated.complete_application_step_derivations){
 yes("complete new application step "+row.original_step,eq(s[row.original_step],row.candidate_complete));
 let raw=JSON.stringify(row.candidate_complete);
 for(const edit of generated.complete_ledger.slice(row.ledger_start,row.ledger_end).reverse()){
  yes("full after "+edit.label,eq(id(raw),edit.after_whole));
  const inverse=raw.split(edit.after).join(edit.before);let coordinate=raw;
  for(const off of [...edit.target_offsets].reverse()){
   if(coordinate.slice(off,off+edit.after.length)!==edit.after)throw Error("precise inverse span "+edit.label);
   coordinate=coordinate.slice(0,off)+edit.before+coordinate.slice(off+edit.after.length);
  }
  yes("both full inverses "+edit.label,inverse===coordinate&&eq(id(inverse),edit.before_whole));
  raw=inverse;
 }
 yes("whole old application step restored "+row.original_step,raw===JSON.stringify(o[row.original_step]));
}
let contractBack=generated.files[ns+"/contract.json"];
for(const e of generated.complete_ledger.slice(0,3).reverse()){yes("contract after "+e.label,eq(id(contractBack),e.after_whole));contractBack=contractBack.split(e.after).join(e.before);yes("contract inverse "+e.label,eq(id(contractBack),e.before_whole));}
yes("whole provisional contract inverse",contractBack===input.provisional_contract);
yes("all47 source edits",generated.complete_ledger.length===47);
const match=s[5].run.match(/^expected = (\{[^\n]*\})$/m);yes("complete pin row",!!match);
const pins=JSON.parse(match[1]);yes("all29 application files plus original shared common",Object.keys(pins).length===30);
for(const row of input.provisional_roster.files)yes("whole source pin "+row.name,eq(pins[row.path],row.name==="contract.json"?id(generated.files[ns+"/contract.json"]):{bytes:row.bytes,sha256:row.sha256}));
yes("original shared helper pin",eq(pins["tools/current_runtime/current_f32_small_reduce_validation_v1/common.py"],{bytes:9237,sha256:"ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"}));
yes("unchanged complete source read stability and compile",s[5].run.includes('states = [{key: getattr(value, key) for key in fields}')&&s[5].run.includes('compile(raw, str(path), "exec", dont_inherit=True, optimize=0)'));

const root="$"+"{{ runner.temp }}/hia-saved6-prefix3445-native",appRoot="$"+"{{ runner.temp }}/hia-saved6-prefix3445-native22";
const env={SAVED6_PREFIX3445_NATIVE22_ROOT:appRoot,SAVED6_PREFIX3445_NATIVE22_PRIVATE:appRoot+"-private",SAVED6_PREFIX3445_NATIVE22_ARTIFACT:appRoot+"-artifact",SAVED6_PREFIX3445_NATIVE_ROOT:root};
for(const n of [6,7,13,18])yes("step-local complete roots "+n,eq(s[n].env,env));
yes("native build and application same root",s[12].env.SAVED6_PREFIX3445_NATIVE_ROOT===s[13].env.SAVED6_PREFIX3445_NATIVE_ROOT);
yes("reference staging interface",s[6].run.includes('--baseline "$GITHUB_WORKSPACE/.toolchain/affinity3434-reference-base" --output "$SAVED6_PREFIX3445_NATIVE22_ROOT/staged-repository"'));
yes("original900 supervision",s[7].run.includes('G.C.stage(supervisor, staged, root, "source-admission", argv, 900)'));
yes("complete current common identity",s[7].run.includes(JSON.stringify(c.local_inputs["common.py"])));
yes("source-only flags and full actual workflow recording",s[7].run.includes('("HIA_executed", "compiler_executed", "native_executed", "Torch_executed", "runtime_qualified")')&&s[7].run.includes('complete_workflow_source=workflow_raw.decode("ascii")')&&s[7].run.includes("actual_saved6_3445_gate_and_application_share_this_workflow=True"));
yes("source plus cold actual success needed",s[13].if==="always() && steps.saved6_affinity_cold.outcome == 'success' && steps.saved6_native22_source.outcome == 'success'");
const call=s[13].run;
yes("original seven application arguments",eq([...call.matchAll(/ (--[a-z-]+)/g)].map(x=>x[1]),["--producer-root","--native-baseline","--upstream","--source","--cold","--private-root","--output"]));
yes("actual source and image arguments",call.includes('--source "$SAVED6_PREFIX3445_NATIVE_ROOT/admission" --cold "$SAVED6_PREFIX3445_NATIVE_ROOT/cold"'));
yes("separate private and output",call.includes('--private-root "$SAVED6_PREFIX3445_NATIVE22_PRIVATE" --output "$SAVED6_PREFIX3445_NATIVE22_ROOT/application"'));
for(const n of [14,15,16,17,18,19,20])yes("always evidence step "+n,s[n].if==="always()");
yes("archive failure remains HOLD no inference",s[18].run.includes('qualification="HOLD",success_inferred=False')&&s[18].run.includes('application_report_exists=(root/"application/report.json").is_file()'));
yes("two complete original upload interfaces",s[16].uses==="actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"&&s[19].uses===s[16].uses&&s[16].with["if-no-files-found"]==="error"&&s[19].with["if-no-files-found"]==="error"&&s[16].with["include-hidden-files"]===true&&s[19].with["include-hidden-files"]===true&&s[16].with["compression-level"]===6&&s[19].with["compression-level"]===6);
yes("distinct actual artifacts",s[16].with.name!==s[19].with.name&&s[16].with.path!==s[19].with.path);
const ids=s.filter(x=>x.id).map(x=>x.id);yes("unique step ids",new Set(ids).size===ids.length,ids);
for(const step of s)for(const m of JSON.stringify(step).matchAll(/steps\.([a-zA-Z_][a-zA-Z_0-9]*)\./g))yes("local actual step reference "+m[1],ids.includes(m[1]));
return {schema:"heptatorch.saved6-prefix3445.complete22-published-workflow-source-review.v1",status:"PASS_FINITE_PUBLISHED_WORKFLOW_SOURCE_ONLY",checks:checks.length,complete_checks:checks,complete_candidate_identities:generated.complete_file_identities,complete_scope:generated.complete_scope,remaining:{fresh_cold_native_build:true,actual22_Torch_and_native:true,actual_image_Owner_binding:true,actual_complete_artifact_receipt:true}};
};
