function reviewIndependentActive122Workflow(input, built, identity, H) {
  const checks=[], same=(a,b)=>JSON.stringify(a)===JSON.stringify(b), clone=x=>JSON.parse(JSON.stringify(x));
  const dump=x=>JSON.stringify(x,null,2)+"\n";
  function ok(value,label){checks.push({label,pass:!!value});if(!value)throw Error("active122 workflow review: "+label);}
  const prefix="tests/legacy_f32_leaf202_active122_native3434_v1";
  const wf=".github/workflows/hia-affinity3434-active122-application.yml";
  const common="tools/current_runtime/current_f32_small_reduce_validation_v1/common.py";
  const parent=JSON.parse(input.parent_workflow), gate=JSON.parse(input.native_workflow), w=built.complete_workflow, s=w.jobs.native.steps;
  const oldFiles=input.profile.complete_files, files={...oldFiles,"README.md":built.files[prefix+"/README.md"],"contract.json":built.files[prefix+"/contract.json"]};
  const oldContract=JSON.parse(oldFiles["contract.json"]), c=JSON.parse(files["contract.json"]);
  ok(same(identity(input.parent_workflow),{bytes:77633,sha256:"5d46a3fcdb184d44f9beab35d11089074d6f33dc51effaa3e045065f21c795bd"}),"complete immutable39a parent workflow");
  ok(same(identity(input.native_workflow),{bytes:26697,sha256:"38d52a2dbd6dacd3e4df5085bb37b10902e5b4b0782a183dad17b7e23915848e"}),"complete immutable7dc9 native workflow");
  ok(input.production_publication==="926fc8f70accee049e52c4db54fd5d1fafe41ac7","published25-file input");
  const roster=input.profile.complete_roster.files;
  ok(roster.length===25 && Object.keys(oldFiles).length===25,"complete original25-file set");
  for(const row of roster){
    const name=row.path.slice(prefix.length+1);
    ok(row.path===prefix+"/"+name && same(identity(oldFiles[name]),{bytes:row.bytes,sha256:row.sha256}),"whole original source "+name);
  }
  for(const [name,raw] of Object.entries(files)){
    if(name!=="contract.json")ok(same(identity(raw),c.local_inputs[name]),"whole current local pin "+name);
    if(!["README.md","contract.json"].includes(name))ok(raw===oldFiles[name],"entire unchanged profile file "+name);
  }
  ok(Object.keys(c.local_inputs).length===24 && same(Object.keys(c.local_inputs).sort(),Object.keys(files).filter(n=>n!=="contract.json").sort()),"same closed24 local inputs plus contract");
  const exact=clone(oldContract);
  exact.application_workflow_path=wf;exact.workflow_integration.status="SOURCE_ONLY_INDEPENDENT_WORKFLOW_PREPARED";exact.local_inputs["README.md"]=identity(files["README.md"]);
  ok(same(exact,c),"whole contract differs only by path/status/README pin");
  ok(files["contract.json"]===dump(c),"canonical complete contract");
  ok(c.qualification==="HOLD" && c.runtime_qualified===false && c.full_pytorch_rewrite_complete===false,"qualification remains HOLD");
  for(const key of ["candidate_native","actual_native_run","actual_reference_run"])ok(c[key]===null,"future actual identity stays unset "+key);
  ok(c.scope.specific202_rejection_covered===false && c.scope.same_object_multiple_public_acquire_covered===false,"202 rejection and repeated acquisition scope not invented");
  ok(c.native_gate.units===62 && c.native_gate.cold_builds===2 && c.native_gate.compiler_linker_children===126
     && c.native_gate.complete_base_pin_count===215 && c.native_gate.complete_repository_pin_count===29 && c.native_gate.complete_local_pin_count===11,"same62×2/126/215/29/11 native contract");
  ok(c.native_gate.existing_images_only===true && c.native_gate.compiler_or_linker_reexecution_by_profile===false,"profile consumes two existing gate images");
  ok(c.source_gate_timeout_seconds===900 && same(c.supervision_seconds,{private_venv:120,each_original_installation_or_materialization:900,cold_binding:900,actual_reference:300,actual_native:1800,pure_replay:900,qualification:900}),"all original application timeouts");
  ok(c.planned_population.per_cold.public_commands===122 && c.planned_population.per_cold.refusals===16
     && c.planned_population.native_processes===2 && c.planned_population.public_frames===246
     && c.planned_population.whole_owner_reads===310 && c.planned_population.complete_tensor_comparisons===58,"unchanged122/16/246/310/58 populations");
  for(const key of ["fixtures.json","cases.py","torch_case.py","source-public-events.json","source-contract.json","source-model-origin.json","source-provenance.json"])ok(files[key]===oldFiles[key],"entire approved mathematical/wire/source basis "+key);
  for(const [path,pin] of Object.entries(c.producer_inputs))
    ok(typeof input.producer.complete_files[path]==="string" && same(identity(input.producer.complete_files[path]),pin),"same complete original producer pin "+path);
  const inverse=[];
  for(const d of built.whole_source_derivations){
    const original=d.file===wf?input.parent_workflow:oldFiles[d.file.slice(prefix.length+1)];
    ok(original===d.complete_original && d.current===built.files[d.file],"whole source ledger endpoints "+d.file);
    inverse.push(H.replay(original,d.ledger,d.current));
  }
  ok(same(built.whole_source_derivations.map(d=>d.ledger.edits.length),[1,3,9]),"README1/contract3/workflow9 transactions all whole inverses");
  ok(same(Object.keys(built.files).sort(),[wf,prefix+"/README.md",prefix+"/contract.json"].sort()),"exact three changed production paths");
  ok(dump(w)===built.files[wf] && s.length===21 && same(Object.keys(w.jobs),["native"]),"one complete21-step JSON workflow");
  ok(same(w.permissions,{contents:"read"}) && same(w.permissions,parent.permissions),"original read-only repository permissions");
  ok(!("env" in w) && !("env" in w.jobs.native),"no invalid top/job runner.temp environment contexts");
  ok(w.jobs.native["runs-on"]==="ubuntu-24.04" && w.jobs.native["timeout-minutes"]===360
     && same(w.jobs.native.defaults,gate.jobs.native.defaults),"unchanged runner/360-minute job/shell defaults");
  ok(same(w.on,{push:{branches:["hia/continuation-20261215"],paths:[prefix+"/**",wf]},workflow_dispatch:{}}),"independent trigger only");
  ok(w.concurrency["cancel-in-progress"]===false && w.concurrency.group==="hia-affinity3434-active122-application-"+"$"+"{{ github.ref }}","separate noncancelling group");
  const map=[0,1,2,3,4,7,12,13,14,15,16,17,18,21,23,24,25,26,33,34,35];
  ok(same(map,built.selected_original_step_map),"entire36-to21 selection");
  for(const i of [1,2,3,4,8,9,10,11,12,14,15,16,17])ok(same(s[i],parent.jobs.native.steps[map[i]]),"whole original parent step "+map[i]+"→"+i);
  const nativeMap={1:1,2:2,3:4,4:8,5:9,6:10,7:11,8:12,9:14,10:15,11:16,12:17};
  for(const [oi,ni] of Object.entries(nativeMap)){
    const current=clone(s[ni]);if(+oi===8)delete current.id;
    ok(same(current,gate.jobs.native.steps[+oi]),"whole original native step "+oi);
  }
  const checkout=clone(gate.jobs.native.steps[0]);
  checkout.name=s[0].name;checkout.with["sparse-checkout"]+="\n"+prefix+"\n"+common+"\n"+wf;
  ok(same(checkout,s[0]),"checkout exactly old gate plus profile/common/newWF");
  ok(s[0].with["persist-credentials"]===false && s[0].with["sparse-checkout-cone-mode"]===false && s[0].with["fetch-depth"]===1,"unchanged exact checkout policy");
  ok(s[1].with.ref===c.native_gate.baseline_commit && s[1].with.path===".toolchain/public32-fixed-base" && s[2].with.ref===c.native_gate.upstream_commit && s[2].with.path===".toolchain/hepta","immutable base215 and original bootstrap roots");
  const rp=s[3].with["sparse-checkout"].split("\n").filter(Boolean);
  ok(s[3].with.ref===c.baseline_commit && s[3].with.path===".toolchain/affinity3434-reference-base"
     && rp.length===17 && rp.every(x=>x.startsWith("/")&&!x.startsWith("//"))
     && same(rp.map(x=>x.slice(1)).sort(),Object.keys(c.original_stage_inputs).sort()),"all17 immutable original reference/transport inputs with original root-anchored sparse patterns");
  function pins(step){const m=/\nexpected = ([^\n]+)\nfields = /.exec(step.run);ok(!!m,"complete pin literal "+step.name);return JSON.parse(m[1]);}
  const ap=pins(s[5]),np=pins(s[4]);
  ok(Object.keys(ap).length===26 && Object.keys(np).length===16,"profile26 and original native16 complete receiving pins");
  for(const [name,raw] of Object.entries(files))ok(same(ap[prefix+"/"+name],identity(raw)),"whole workflow profile pin "+name);
  ok(same(ap[common],{bytes:9237,sha256:"ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"}),"unchanged original custody common");
  for(const [name,pin] of Object.entries(np))ok(same(identity(input.producer.complete_files[name]),pin),"whole original gate preflight "+name);
  const strip=raw=>raw.replace(/\nexpected = [^\n]+\nfields = /,"\nexpected = COMPLETE_PINS\nfields = ");
  ok(strip(s[5].run)===strip(parent.jobs.native.steps[7].run).replaceAll("NORMAL99","ACTIVE122"),"original stable canonical full-read/fstat/compile predicates");
  const normalize=x=>JSON.stringify(x).replaceAll("legacy_f32_leaf202_active122_native3434_v1","legacy_f32_leaf202_catstack99_native3434_v1").replaceAll("ACTIVE122","NORMAL99").replaceAll("active122","normal99");
  for(const [ni,oi] of [[6,12],[18,33],[19,34],[20,35]])ok(normalize(s[ni])===JSON.stringify(parent.jobs.native.steps[oi]),"entire original scaffold only profile rebinding "+ni);
  const expectedSource=parent.jobs.native.steps[13].run.replaceAll("legacy_f32_leaf202_catstack99_native3434_v1","legacy_f32_leaf202_active122_native3434_v1").replaceAll("NORMAL99","ACTIVE122").replaceAll("normal99","active122").replace('{"bytes":11580,"sha256":"445944c50c0cce465e11df1e6ce6623e8b476dcee8c463d077027ef1f3359c4f"}',JSON.stringify(identity(files["common.py"])));
  ok(s[7].run===expectedSource,"whole original source900 step plus exact published active122 common pin");
  ok(s[7].run.includes("argv, 900)") && s[7].run.includes(c.source_check_status)
     && s[7].run.includes('report["qualification"] == "HOLD"')
     && s[7].run.includes('("HIA_executed", "compiler_executed", "native_executed", "Torch_executed", "runtime_qualified")'),"source gate exact timeout/status/false-execution fields");
  ok(s[7].run.includes('workflow_path = producer / value["application_workflow_path"]')
     && s[7].run.includes('complete_workflow_source=workflow_raw.decode("ascii")')
     && s[7].run.includes("original_gate_workflow_is_a_pinned_input_not_the_application_workflow=True"),"actual complete application workflow custody kept separate from fixed gate source");
  ok(!oldFiles["common.py"].includes('value["application_workflow_path"] is None') && !oldFiles["check.py"].includes('application_workflow_path')
     && files["check.py"].includes("value = G.source_inventory(reads)")
     && files["common.py"].includes('for name, expected in value["local_inputs"].items():')
     && files["common.py"].includes('reads.bind(HERE / "contract.json")'),"unchanged published source gate accepts metadata path through whole contract/local pins");
  ok(!files["source-provenance.json"].includes("README.md"),"unchanged source provenance imposes no obsolete README content");
  ok(files["stage.py"].includes('parser.add_argument("--baseline", type=Path, required=True)')
     && files["stage.py"].includes('parser.add_argument("--output", type=Path, required=True)')
     && s[6].run.includes('/stage.py --baseline "$GITHUB_WORKSPACE/.toolchain/affinity3434-reference-base" --output "$AFFINITY3434_ACTIVE122_ROOT/staged-repository"'),"exact published stage CLI");
  ok(files["check.py"].includes('for name in ("baseline", "producer-root", "output"):')
     && s[7].run.includes('"--baseline", str(baseline)') && s[7].run.includes('"--producer-root", str(producer)')
     && s[7].run.includes('"--output", str(root / "source-admission")'),"exact published source-check CLI");
  const args=["producer-root","native-baseline","upstream","source","cold","private-root","output"];
  ok(files["run.py"].includes('for name in ("'+args.join('", "')+'"):'),"complete published seven-argument application parser");
  for(const a of args)ok((s[13].run.match(new RegExp("--"+a+" ","g"))||[]).length===1,"application CLI once "+a);
  ok(s[13].run.includes('--source "$LEGACY3434_AFFINITY_ROOT/admission" --cold "$LEGACY3434_AFFINITY_ROOT/cold"'),"same original admission/cold sibling roots");
  ok(s[13].run.includes('--producer-root "$GITHUB_WORKSPACE" --native-baseline "$GITHUB_WORKSPACE/.toolchain/public32-fixed-base" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta"'),"same producer/base/upstream arguments");
  ok(s[13].run.includes('--private-root "$AFFINITY3434_ACTIVE122_PRIVATE" --output "$AFFINITY3434_ACTIVE122_ROOT/application"'),"private environment/evidence separate from staged immutable source");
  ok(s[13].if==="always() && steps.affinity_cold.outcome == 'success' && steps.active122_source.outcome == 'success'","require actual source and actual cold completion");
  const appOld=clone(parent.jobs.native.steps[21]);appOld.name=s[13].name;
  ok(normalize(s[13])===JSON.stringify(appOld),"original application command and condition otherwise unchanged");
  const base="tools/current_runtime/legacy_f32_leaf202_affinity_native3434_v1";
  for(const phase of ["source","toolchain","linker32","linker16","cold","custody"])
    ok(s.filter(x=>x.run&&x.run.includes(base+"/run.py --phase "+phase+" ")).length===1,"original native phase once "+phase);
  const env=s[6].env;
  ok(Object.keys(env).length===4 && env.LEGACY3434_AFFINITY_ROOT===s[12].env.LEGACY3434_AFFINITY_ROOT,"one shared producer root");
  for(const [key,suffix] of [["ROOT",""],["PRIVATE","-private"],["ARTIFACT","-artifact"]])
    ok(env["AFFINITY3434_ACTIVE122_"+key]==="$"+"{{ runner.temp }}/hia-affinity3434-active122"+suffix,"fresh step-local application path "+key);
  for(const i of [6,7,13,18])ok(same(s[i].env,env),"complete same app step environment "+i);
  for(const i of [14,15,16,17,18,19,20])ok(s[i].if==="always()","unconditional complete attempted/failure custody "+i);
  ok(s[18].run.includes('source_report_exists=(root/"source-admission/report.json").is_file()')
     && s[18].run.includes('application_report_exists=(root/"application/report.json").is_file()')
     && s[18].run.includes("success_inferred=False"),"archive reports actual existence without inferring success");
  for(const arg of ["root","private-root","output"])ok(files["archive.py"].includes('parser.add_argument("--'+arg+'", type=Path, required=True)') && s[18].run.includes("--"+arg+" "),"exact archive CLI "+arg);
  for(const i of [16,19]){
    ok(s[i].uses==="actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02","fixed upload action "+i);
    ok(s[i].with["if-no-files-found"]==="error" && s[i].with["include-hidden-files"]===true && s[i].with["retention-days"]===30 && s[i].with["compression-level"]===6,"all original upload policies "+i);
    ok(s[i].with.path.startsWith("$"+"{{ runner.temp }}/") && !s[i].with.path.includes("env."),"direct allowed runner.temp upload path "+i);
  }
  const ids=s.filter(x=>x.id).map(x=>x.id);ok(new Set(ids).size===ids.length,"unique workflow step ids");
  for(const [i,step] of s.entries())for(const m of JSON.stringify(step).matchAll(/steps\.([A-Za-z_][A-Za-z0-9_]*)\./g))
    ok(ids.includes(m[1])&&s.findIndex(x=>x.id===m[1])<i,"reference only to prior existing step "+i+":"+m[1]);
  ok(!built.files[wf].includes("secrets.")&&!built.files[wf].includes("github.token")&&!built.files[wf].includes("continue-on-error"),"no secret export or failure suppression");
  ok(!built.files[wf].includes(".github/workflows/hia-affinity3434-original-applications.yml"),"frozen36-step workflow untouched");
  ok(!("application_workflow_identity" in c)&&!("application_workflow_sha256" in c),"no circular workflow pin");
  return {schema:"heptatorch.active122.independent-workflow-source-review.v1",status:"PASS_SOURCE_ONLY_INDEPENDENT_ACTIVE122_WORKFLOW_INTERFACES",
    checks_count:checks.length,checks,whole_source_inverses:inverse,
    complete_output_identities:Object.fromEntries(Object.entries(built.files).map(([path,raw])=>[path,identity(raw)])),
    original36_parent_selected_steps:map,whole_unmodified_profile_files:23,
    complete_profile_preflight_pins:26,complete_original_native_preflight_pins:16,
    complete_original_reference_inputs:17,complete_base_inputs:215,complete_repository_inputs:29,complete_local_inputs:11,
    original_cold_builds:2,original_units_per_cold:62,original_compiler_linker_children:126,
    original122_requests_and16_refusals_unchanged:true,queued_three_application_workflow_unchanged:true,no_circular_pin:true,
    actual_Python_execution:false,actual_HIA_execution:false,actual_native_execution:false,actual_Torch_execution:false,actual_workflow_execution:false,
    actual_runtime_qualification_transferred:false,qualification:"HOLD"};
}