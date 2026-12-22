function deriveMultiAxisMeanQualification(I, readWhole, H) {
  const checks=[],reads=[];
  function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
  const encode=x=>JSON.stringify(x,null,2)+"\n";
  const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
  const same=(a,b)=>eq(canonical(a),canonical(b));
  function verify(p,raw,label){const id=H.identity(raw);need(id.bytes===p.bytes&&id.sha256===p.sha256&&id.blob_sha===p.blob_sha,label);return raw;}
  function read(p){const raw=verify(p,readWhole(p),"whole actual input "+p.path);reads.push(p);return raw;}
  need(I.schema==="heptatorch.public-f32-multi-axis-mean.qualification-derivation-input.v1","fixed derivation schema");
  const fbefore=read(I.fixture.before),old=JSON.parse(fbefore),F=JSON.parse(fbefore);
  need(encode(old)===fbefore,"complete original fixture canonical serialization");
  for(const e of I.fixture.edits){
    need(Object.hasOwn(F,e.field)===e.before_present,"fixture field presence "+e.field);
    need(!e.before_present||eq(F[e.field],e.before),"whole fixture before field "+e.field);
    if(e.after_present)F[e.field]=e.after;else delete F[e.field];
  }
  const fafter=encode(F);
  verify(I.fixture.after,fafter,"whole expected new fixture");
  let inverse=JSON.parse(fafter);
  for(const e of I.fixture.edits.slice().reverse()){
    need(Object.hasOwn(inverse,e.field)===e.after_present&&(!e.after_present||eq(inverse[e.field],e.after)),
         "whole fixture reverse field "+e.field);
    if(e.before_present)inverse[e.field]=e.before;else delete inverse[e.field];
  }
  need(encode(inverse)===fbefore,"whole fixture inverse equals original Mean100 fixture");
  need(F.schema==="heptatorch.public-f32-multi-axis-mean.actual-fixture.v1"&&F.status===old.status,
       "isolated fixture grants no qualification");
  need(F.files.length===54&&new Set(F.files.map(p=>p.path)).size===54,"54 distinct whole actual file inputs");
  need(F.files.filter(p=>p.path.endsWith(".py")).length===35,"35 complete Python sources compiled by real preflight");
  const bodies={},byPath={};for(const p of F.files){bodies[p.path]=read(p);byPath[p.path]=p;}
  function present(p,label){need(p&&same(byPath[p.path],p),label);}
  for(const [role,p] of Object.entries(F.programs))present(p,"exact program "+role);
  for(const key of ["candidate","component","runtime_base","plan","source_contract","source_spec","public_contract",
    "native_contract","values_source","original_journal","mean_delta","multi_axis_delta","multi_axis_source_input","native_adapter_component"])present(F[key],"exact fixture role "+key);
  for(const [role,p] of Object.entries(F.sum_parent))present(p,"whole retained sum role "+role);
  for(const [role,p] of Object.entries(F.mean_parent))present(p,"whole retained mean role "+role);
  for(const key of ["source_snapshot","source_contract","source_spec","public_contract","native_contract","runtime_base",
    "values_source","original_roles","private_boundary","original_journal","native_observer","fixed_reference","sum_parent","mean_delta",
    "per_child_timeout_seconds","actual_reference_processes_planned","actual_native_Runtime_processes_planned",
    "canonical_installation_modified","candidate_installation_admitted","original_Runtime_admission_Owner_and_EventJournal_unchanged"])
    need(same(F[key],old[key]),"entire original authority and runtime boundary "+key);
  need(F.paired_cases===151&&F.native_only_controls===9&&F.full_comparisons_planned===302
    &&F.complete_empty_Owner_proofs_planned===22&&F.native_empty_Owner_proofs_per_cold_execution===11,
    "fixed two-cold numerical and complete Owner proof populations");
  need(F.dimensioned_sum_SOURCE_controls_planned===23&&F.mean_SOURCE_controls_planned===49
    &&F.multi_axis_SOURCE_controls_planned===34&&F.original_private_boundary_SOURCE_controls_planned===32
    &&F.actual_SOURCE_control_processes_planned===3&&F.actual_supervised_smoke_processes_planned===1,
    "separate original23 original49 new34 private32 and actual supervisor smoke");
  const controls=JSON.parse(bodies[F.multi_axis_source_input.path]);
  need(same(controls.program,F.programs.multi_axis_source_controls),"actual new SOURCE program identity");
  for(const [role,p] of Object.entries(controls.inputs))present(p,"actual SOURCE34 dependency "+role);
  need(controls.expected_check_names.length===34&&new Set(controls.expected_check_names).size===34,"fixed unique34 source groups");
  const plan=JSON.parse(bodies[F.plan.path]),sum=JSON.parse(bodies[F.sum_parent.plan.path]),mean=JSON.parse(bodies[F.mean_parent.plan.path]);
  need(plan.schema==="heptatorch.public-f32-multi-axis-mean.actual-cases.v1"&&plan.paired_cases.length===151,"whole root fixed151 plan");
  need(same(plan.retained_sum.plan,sum)&&same(plan.paired_cases.slice(0,54),sum.paired_cases)
    &&same(plan.paired_cases.slice(0,100),mean.paired_cases),"all original100 paired cases retained on new candidate");
  need(same(plan.retained_mean.suite,F.mean_parent.suite)&&same(plan.retained_mean.case_plan,F.mean_parent.plan)
    &&same(plan.retained_mean.paired_cases,mean.paired_cases.slice(54)),"complete original Mean46 source and plan bindings");
  need(same(plan.native_only_controls.slice(0,5),mean.native_only_controls.slice(0,5))
    &&same(plan.retained_mean.migration.map(r=>r.original),mean.native_only_controls.slice(5)),
    "exact two historical native refusal controls migrate by named new profile");
  const caseNames=new Set([...plan.paired_cases.map(r=>r.name),...plan.native_only_controls]);
  need(plan.retained_mean.migration.every(r=>r.reason&&r.replacements.length&&r.replacements.every(n=>caseNames.has(n))),
    "all migration targets are real named fixed cases");
  need(plan.paired_case_count===151&&plan.retained_sum_case_count===54&&plan.mean_case_count===97
    &&plan.multi_axis_case_count===51&&plan.native_only_controls.length===9&&plan.native_empty_owner_proofs_per_cold_execution===11,
    "actual plan populations join collector and adapter");
  const C=JSON.parse(bodies[F.component.path]),D=JSON.parse(bodies[F.multi_axis_delta.path]);
  need(same(C.canonical_before,F.runtime_base)&&same(C.candidate_after,F.candidate)
    &&same(C.base_mean_candidate,F.mean_parent.candidate)&&same(C.mean_component,F.mean_parent.component)
    &&same(C.multi_axis_delta,F.multi_axis_delta)&&same(C.source_contract,F.source_contract),"complete frontend component joins");
  need(same(D.before,F.mean_parent.candidate)&&same(D.after,F.candidate)
    &&D.complete_before_utf8===bodies[F.mean_parent.candidate.path]
    &&D.complete_after_utf8===bodies[F.candidate.path],"whole actual delta parent and candidate bodies");
  const A=JSON.parse(bodies[F.native_adapter_component.path]);
  need(same(A.after,F.programs.native_adapter)&&A.complete_after_utf8===bodies[F.programs.native_adapter.path]
    &&A.edits.length===2,"native adapter changes only fixed original population and description");
  verify(A.before,A.complete_before_utf8,"complete original native adapter embedded before");
  let adapterInverse=A.complete_after_utf8;
  for(const e of A.edits.slice().reverse()){
    const at=e.offset_in_current_after_bytes;
    need(adapterInverse.slice(at,at+e.after.length)===e.after,"whole native adapter reverse span");
    adapterInverse=adapterInverse.slice(0,at)+e.before+adapterInverse.slice(at+e.after.length);
  }
  need(adapterInverse===A.complete_before_utf8,"entire native adapter inverse");
  const wbefore=read(I.workflow.before);let wafter=wbefore;
  need(H.utf8(wbefore).length===wbefore.length,"fixed original workflow ASCII offsets");
  for(let n=0;n<I.workflow.edits.length;n++){
    const e=I.workflow.edits[n],at=e.offset_in_current_before_bytes;
    need(Number.isSafeInteger(at)&&at>=0&&at===e.offset_in_current_after_bytes,"exact workflow sequential offset "+n);
    need(e.before&&e.before!==e.after&&wafter.slice(at,at+e.before.length)===e.before,"whole workflow forward span "+n);
    wafter=wafter.slice(0,at)+e.after+wafter.slice(at+e.before.length);
  }
  verify(I.workflow.after,wafter,"whole expected new workflow");
  let winverse=wafter;
  for(let n=I.workflow.edits.length-1;n>=0;n--){
    const e=I.workflow.edits[n],at=e.offset_in_current_after_bytes;
    need(winverse.slice(at,at+e.after.length)===e.after,"whole workflow inverse span "+n);
    winverse=winverse.slice(0,at)+e.before+winverse.slice(at+e.after.length);
  }
  need(winverse===wbefore,"entire workflow inverse to published bounded-transport Mean100 donor");
  function steps(raw){const matches=Array.from(raw.matchAll(/^      - name: (.*)$/gm));return matches.map((m,i)=>({name:m[1],raw:raw.slice(m.index,i+1<matches.length?matches[i+1].index:raw.length)}));}
  const a=steps(wbefore),b=steps(wafter),unchanged=[];
  need(a.length===50&&b.length===50,"all50 original stage positions retained");
  for(let n=0;n<a.length;n++)if(a[n].raw===b[n].raw)unchanged.push({index:n+1,name:a[n].name,identity:H.identity(a[n].raw)});
  need(unchanged.length===46&&same(a.map((s,i)=>s.raw===b[i].raw?null:i+1).filter(v=>v!==null),[7,47,48,50]),
    "46 entire original steps retained including both bounded transports");
  for(const n of [2,3,4,6,11,12,34,39,46])need(a[n-1].raw===b[n-1].raw,"complete original checkout preparation transport or installation step "+n);
  need(wafter.startsWith("name: Unified4005 F64 MSE scalar view44 native\n"),"strict original activation workflow display name");
  need(wafter.includes("  native:\n")&&wafter.includes("timeout-minutes: 360")&&wafter.includes("cancel-in-progress: false"),
    "original native job deadline and noncancelling independent concurrency");
  const trigger=wafter.slice(wafter.indexOf("    paths:\n")+11,wafter.indexOf("  workflow_dispatch:")).trimEnd().split("\n").map(s=>s.slice(8));
  const expected=[I.workflow.after.path,...F.files.map(p=>p.path),I.fixture.after.path,...I.transport_paths].sort();
  need(same(trigger,expected)&&new Set(trigger).size===58&&trigger.every(p=>!p.includes("*")),
    "58 exact actual input and workflow paths only");
  need(wafter.split(F.programs.driver.sha256).length-1===2
    &&wafter.split(I.fixture.after.sha256).length-1===5
    &&wafter.includes("len(interface_fixture_raw) == "+I.fixture.after.bytes),"complete actual driver fixture checksum and archive joins");
  need(wafter.includes('len(report["complete_comparisons"])==302')
    &&wafter.includes('report["native_only_controls_passed"]==18 and report["complete_original_empty_Owner_proofs"]==22')
    &&wafter.includes("PASS_ISOLATED_F32_SUM_AND_MULTI_AXIS_MEAN_NATIVE_AND_FIXED_TORCH_151X2"),
    "final actual verdict joins all two-cold observations");
  const proof={schema:"heptatorch.public-f32-multi-axis-mean.qualification-forward-inverse.v1",
    fixture:{before:I.fixture.before,after:I.fixture.after,field_edits:I.fixture.edits,
      complete_before_utf8:fbefore,complete_after_utf8:fafter,complete_inverse:{restored_identity:H.identity(encode(inverse)),complete_before_equal:true}},
    workflow:{before:I.workflow.before,after:I.workflow.after,literal_edits:I.workflow.edits,
      complete_before_utf8:wbefore,complete_after_utf8:wafter,complete_inverse:{restored_identity:H.identity(winverse),complete_before_equal:true},
      complete_unchanged_steps:unchanged,exact_trigger_paths:trigger},
    actual_CPython:false,actual_native:false,actual_Torch:false};
  return {schema:"heptatorch.public-f32-multi-axis-mean.qualification-derivation-return.v1",
    fixture:I.fixture.after,workflow:I.workflow.after,complete_fixture_utf8:fafter,complete_workflow_utf8:wafter,
    proof,complete_whole_inputs:reads,checks,finite_checks:checks.length,
    actual_Hosted_JS:true,actual_CPython:false,actual_native:false,actual_Torch:false};
}
