async function reviewFinalOuterDraft(IO,H) {
"use strict";
const INPUTS={
  "original_controller": {
    "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/workflow.py",
    "blob_sha": "8f77b58fb256bfcccfd6274e1c587d14b7377e40",
    "bytes": 23480,
    "sha256": "6745a59642bf310a7e3fc9c000bca78c5fe3e56db578a3a6a756eea11ffb85f2"
  },
  "original_preflight": {
    "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/preflight.py",
    "blob_sha": "15decc1b76c7de274bd2a7a23c5c9490cd2a307e",
    "bytes": 7680,
    "sha256": "f37da56bb5abd1765428117912763dbaa186188b0e5492523d56e45f91d2c2a2"
  },
  "original_input": {
    "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/workflow-input.json",
    "blob_sha": "4f2ba1b204df12059fc35784fbf2ef89c3d8d584",
    "bytes": 230349,
    "sha256": "4c1c9ce54fc1dd3a4c4094ead1677c0a7a2f4af2f2a07cc963315c572eb317b1"
  },
  "draft_controller": {
    "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/draft-interface-v1/workflow.py",
    "blob_sha": "c363b369ce345fe0873322dd2ba0b023c4d859b9",
    "bytes": 42831,
    "sha256": "1ed29d8a30511d8f5af4367588f3fe50e51aeb045d65025f2f4338b0967ff9bb"
  },
  "draft_preflight": {
    "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/draft-interface-v1/preflight.py",
    "blob_sha": "6139af77e1399e855497136bba918bad0c7ee347",
    "bytes": 17223,
    "sha256": "1a4afaff2775d8071c57027f0e741973bd8b1c315a4b08999508a6cf259baa9c"
  },
  "input_plan": {
    "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/draft-interface-v1/workflow-input-plan.json",
    "blob_sha": "01d47458ed6b772b3e8eb18053fbb85a97a6bcb4",
    "bytes": 86912,
    "sha256": "6edf274a76f7e56d9f2b07f3ef0827227264bea0b47852793bc45b15d9b41a60"
  },
  "derivation": {
    "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/draft-interface-v1/complete-program-derivation.json",
    "blob_sha": "5e62799edf40d642743ee685a896ee524c7aa6fe",
    "bytes": 226571,
    "sha256": "93e3a0bb59fc2fb2f070ac8d9f45438f6d04bffb1c06eb62b69e0c3efac7e300"
  },
  "Q_draft": {
    "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/draft-interface-v1/qualify_two_cold.py",
    "blob_sha": "221c094dc0c0295e34ce6161b0dde14ae8c9ff24",
    "bytes": 48829,
    "sha256": "3e897a4d92f9758411decf64903257751d87b184fae67abf93ad73ac602f6988"
  },
  "M_draft": {
    "path": "continuation/main64_final_source_cold_v1/observing-source-v1/draft-interface-v1/materialize_source.py",
    "blob_sha": "427f24429514830658f7ac61d314745525693c22",
    "bytes": 35220,
    "sha256": "0db3b0b19ae335403f683abca5a5ef69e5bfd10c73a0dc1a3332b15b7a69272e"
  },
  "utilities": {
    "blob_sha": "65b261e0e5d5ca121a974bd6c77d16839705ff46",
    "bytes": 82855,
    "path": "continuation/integrated_root_seed_profile_v1/build.py",
    "sha256": "487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"
  },
  "supervisor": {
    "blob_sha": "d4341ebeaea9423433f92b1ea19807445a843724",
    "bytes": 9586,
    "path": "tests/current_runtime_process.py",
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
  },
  "parent_supervisor": {
    "blob_sha": "d975e931c43657e1a88d7eb772d8b8f7d3ab5e9a",
    "bytes": 12929,
    "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/parent_supervisor.py",
    "sha256": "c8c2898edae55f2aeb98a254129e4aedfb03cd579775816165904ac74d6be684"
  },
  "emitter": {
    "blob_sha": "64e56fb15d933d104233e480540e03350797e108",
    "bytes": 17618,
    "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/whole-file-gzip-emission-v1/emit_outputs.py",
    "sha256": "f298954b43c1dec8d88f64101bfaa876bd1414e794829682803e674707e7fbac"
  },
  "gzip_decoder": {
    "blob_sha": "004596938dc3331a1357e644cb56e78acadb3e8a",
    "bytes": 10717,
    "path": "continuation/installed_profile_isolated_reader_v1/actual-workflow-v1/read_common_profile.js",
    "sha256": "31f87d8ad87cacbaa458e03754d320d323df27479d3a54d965202ea7bc0aa29f"
  },
  "parser_donor": {
    "blob_sha": "89b4c0281376a77a4e8b98659b19db34934304fe",
    "bytes": 34127,
    "path": "continuation/main_f32_current86_pool_rank4_v1/review_source.js",
    "sha256": "4c539251f3aff11a06e3d015cfa78d268d16473e8b37e1c756b0cf83a9253ec2"
  }
};
const checks=[],facts=[],raws={};
function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
function equal(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object")return false;
 if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>equal(x,b[i]));
 const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return equal(ak,bk)&&ak.every(k=>equal(a[k],b[k]));}
function id3(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function has(raw,token,label){need(raw.includes(token),label);}
function replace(raw,a,b,label){need(raw.split(a).length===2,label+": unique whole preimage");return raw.replace(a,b);}
const roles=Object.keys(INPUTS),reads=await Promise.allSettled(roles.map(role=>IO.read(INPUTS[role])));
for(let i=0;i<roles.length;i++){const role=roles[i],r=reads[i];need(r.status==="fulfilled","whole read "+role);
 need(typeof r.value==="string"&&equal(H.identity(r.value),id3(INPUTS[role])),"whole three identities "+role);raws[role]=r.value;facts.push({role,...INPUTS[role]});}
const D=JSON.parse(raws.derivation),plan=JSON.parse(raws.input_plan),W0=JSON.parse(raws.original_input);
const parse=Function(raws.parser_donor+";return completePythonDefinitions")();
const defs=raw=>Object.fromEntries(parse(raw).filter(r=>r.indent===0).map(r=>[r.name,r.body]));
const before={controller:defs(raws.original_controller),preflight:defs(raws.original_preflight)};
const after={controller:defs(raws.draft_controller),preflight:defs(raws.draft_preflight)};
const Q=defs(raws.Q_draft),M=defs(raws.M_draft),P=Object.fromEntries(parse(raws.utilities).map(r=>[r.name,r.body]));
const custodyReadPrefix="    def read(self, path, expected=None, limit=32 << 20):\n";
need(raws.utilities.split(custodyReadPrefix).length===2,"one complete actual Custody.read method");
const custodyReadStart=raws.utilities.indexOf(custodyReadPrefix);
const custodyReadEnd=raws.utilities.indexOf("    def stable(self):\n",custodyReadStart);
need(custodyReadEnd>custodyReadStart&&raws.utilities.slice(custodyReadEnd-2,custodyReadEnd)==="\n\n","exact Custody.read next-method boundary");
P.read=raws.utilities.slice(custodyReadStart,custodyReadEnd-1);

need(equal(D.before.controller,INPUTS.original_controller)&&equal(D.before.preflight,INPUTS.original_preflight)&&equal(D.before.input,INPUTS.original_input),"whole predecessor pins");
need(equal(D.after.controller,INPUTS.draft_controller)&&equal(D.after.preflight,INPUTS.draft_preflight)&&equal(D.after.input_plan,INPUTS.input_plan)&&D.after.runtime_input===null,"whole successor draft pins and absent runtime input");
for(const role of ["controller","preflight"]){
 const record=D.complete_programs[role],b=raws["original_"+role],a=raws["draft_"+role];
 need(record.before===b&&record.after===a,"whole "+role+" bodies retained");
 let forward=b;for(const [i,e]of record.ordered_exact_replacements.entries())forward=replace(forward,e.before,e.after,role+" forward "+i);
 need(forward===a,"whole "+role+" forward exact");
 let backward=a;for(const [i,e]of record.ordered_exact_replacements.slice().reverse().entries())backward=replace(backward,e.after,e.before,role+" inverse "+i);
 need(backward===b,"whole "+role+" inverse exact");
 need(equal(D.functions[role].original_names,Object.keys(before[role]))&&equal(D.functions[role].new_names,Object.keys(after[role])),"every "+role+" definition mapped");
 for(const row of D.functions[role].original_map){
  need(equal(H.identity(before[role][row.name]),row.before)&&equal(H.identity(after[role][row.name]),row.after),"complete definition identities "+role+"."+row.name);
  need(row.whole_unchanged===(before[role][row.name]===after[role][row.name]),"whole definition preservation "+role+"."+row.name);
 }
 for(const name of D.functions[role].preserved)need(before[role][name]===after[role][name],"byte-identical "+role+"."+name);
}
need(equal(D.functions.controller.preserved,["require","identity","initial_read","module","child_command","retain_failed_tool","seal_common_report"]),"seven complete original controller definitions preserved");
need(equal(D.functions.preflight.preserved,["need","identity","read_complete","decode","save"]),"five original preflight helper definitions preserved");
need(equal(D.functions.controller.new_functions,["require_bound","workflow_contract"])&&equal(D.functions.preflight.new_functions,["require_bound","validate_workflow_contract"]),"only explicit refusal and whole input-contract helpers added");
for(const role of ["draft_controller","draft_preflight"]){
 for(const name of ["SOURCE_PROFILE","COLD","COLD_INPUT","EXECUTION_STEP_MINUTES","JOB_MINUTES"])need(new RegExp("^"+name+" = None$","m").test(raws[role]),role+" refuses until "+name+" bound");
 need(!/^(?:WORKFLOW_INPUT|WI) = \{/.test(raws[role]),role+" has no circular self-WI hash binding");
}
for(const role of ["controller","preflight"])has(after[role].main,"def main():\n    require_bound()\n","first main guard "+role);
has(after.controller.setup,"def setup(repository, input_path, input_sha256, scope):\n    require_bound()\n","first setup guard before any input");
for(const field of ["final_Q","final_Q_input","final_WORKFLOW_input","final_profile","final_runtime_union","final_runtime_census","final_source_census","final_step_minutes","final_job_minutes"])need(plan[field]===null,"unavailable final value remains null: "+field);

need(equal(plan.exact_original_role_prefixes.emission_roles,W0.emission_roles)
 &&equal(plan.exact_original_role_prefixes.priority_roles,W0.priority_roles)
 &&equal(plan.exact_original_role_prefixes.required_success_whole_roles,W0.required_success_whole_roles),
 "all three complete original ordered role lists retained");
need(W0.emission_roles.length===508&&W0.priority_roles.length===181&&W0.required_success_whole_roles.length===23,
 "actual predecessor role counts508/181/23");
const stages=["source-cascade","remaining","parameters","pool","dropout","gather","pure-shrink","batchnorm","closed-round"];
const added=[];
for(const stage of ["source-batch","source-batch-read"])
 for(const [file,suffix] of [["runner.json","runner-json"],["runner.stdout","runner-stdout"],["runner.stderr","runner-stderr"],["supervisor-mirror.stdout","supervisor-mirror-stdout"]])
  added.push({path:"build/processes/"+stage+"/"+file,role:"build-"+stage+"-"+suffix});
for(const stage of stages){
 added.push({path:"build/"+stage+"/REPORT.json",role:stage+"-complete-source-report"});
 added.push({path:"build/"+stage+"/FAILURE.json",role:stage+"-source-failure"});
}
need(equal(added,plan.added_emission_roles),"exact two new process directories and nine report/failure directory pairs");
const addedRequired=["build-source-batch-runner-json","build-source-batch-read-runner-json"];
need(equal(addedRequired,plan.added_required_success_whole_roles),"only two independently supervised batch receipts appended to required");
need(plan.added_priority_roles.length===26&&new Set(plan.added_priority_roles).size===26
 &&equal(plan.added_priority_roles.slice().sort(),added.map(r=>r.role).sort()),"all and only26 new roles receive appended priority");
need(new Set(W0.emission_roles.concat(added).map(r=>r.role)).size===534,"complete534 roles unique");
need(equal(plan.planned_role_counts,{original:508,added:26,final:534,original_priority:181,added_priority:26,final_priority:207,original_required:23,added_required:2,final_required:25}),"complete additive role accounting");
for(const role of ["draft_controller","draft_preflight"]){
 for(const [name,expected]of [["ADDED_ROLES",added],["ADDED_PRIORITIES",plan.added_priority_roles],["ADDED_REQUIRED",addedRequired]]){
  const match=raws[role].match(new RegExp("^"+name+" = (.*)$","m"));
  need(!!match&&equal(JSON.parse(match[1]),expected),role+" complete constant "+name);
 }
}
need(W0.file_count===442&&W0.files.length===442&&new Set(W0.files.map(p=>p.path)).size===442,
 "complete original442 path descriptors");
need(W0.files.reduce((a,p)=>a+p.bytes,0)===W0.full_file_bytes&&W0.full_file_bytes===74821866,
 "complete old runtime byte census");
need(W0.files.filter(p=>p.path.endsWith(".py")).length===W0.python_count&&W0.python_count===77,
 "complete original77 Python descriptors");
need(W0.retained_files.length===68,"complete original68 retained descriptors");
for(const name of ["utilities","supervisor","parent_supervisor","emitter"])
 need(equal(W0.programs[name],INPUTS[name]),"exact original supervision program "+name);
for(const [name,value]of [["JOB","main4396-source-cold"],["CURRENT",".main4396-source-cold-current"],["RETAINED",".main4396-source-cold-retained"]]){
 need(raws.original_controller.includes(name+' = "'+value+'"')&&raws.draft_controller.includes(name+' = "'+value+'"'),
 "real original context constant "+name);
}
const ctxBegin='    context = {key: os.environ[key] for key in FIELDS}';
const ctxEnd='    path = Path(input_path).resolve(strict=True)';
need(before.controller.setup.slice(before.controller.setup.indexOf(ctxBegin),before.controller.setup.indexOf(ctxEnd))
 ===after.controller.setup.slice(after.controller.setup.indexOf(ctxBegin),after.controller.setup.indexOf(ctxEnd)),
 "whole parent environment, cwd, HEAD and current-job gates unchanged");
const pyBegin='    names = [pin["path"] for pin in W["files"]]';
const pyEnd='    I = P.decode(bodies[COLD_INPUT["path"]])';
need(before.controller.setup.slice(before.controller.setup.indexOf(pyBegin),before.controller.setup.indexOf(pyEnd))
 ===after.controller.setup.slice(after.controller.setup.indexOf(pyBegin),after.controller.setup.indexOf(pyEnd)),
 "whole controller runtime census and complete Python compile block unchanged");
const pfBegin='        rows = W["files"]',pfEnd='        report["status"] = "PASS_ACTUAL_COMPLETE_OPERATOR_PROFILE_PREFLIGHT"';
need(before.preflight.main.slice(before.preflight.main.indexOf(pfBegin),before.preflight.main.indexOf(pfEnd))
 ===after.preflight.main.slice(after.preflight.main.indexOf(pfBegin),after.preflight.main.indexOf(pfEnd)),
 "whole preflight runtime file/compile/failure block unchanged");
for(const [raw,token,label]of [
 [after.controller.workflow_contract,'for pin in donor["files"] + I["files"]:',"controller full original plus final runtime union"],
 [after.preflight.validate_workflow_contract,'for pin in donor["files"] + I["files"]:',"preflight full original plus final runtime union"],
 [after.controller.workflow_contract,'for pin in (*previous.values(), *W["programs"].values(), COLD_INPUT):',"controller all program and historical pins"],
 [after.preflight.validate_workflow_contract,'for pin in (*previous.values(), *W["programs"].values(), COLD_INPUT):',"preflight all program and historical pins"],
 [after.controller.workflow_contract,'[pin["path"] for pin in W["files"]] == sorted(expected)',"controller exact complete sorted union"],
 [after.preflight.validate_workflow_contract,'[pin["path"] for pin in W["files"]] == sorted(expected)',"preflight exact complete sorted union"],
 [after.controller.workflow_contract,'Q.require_bound()',"actual fixed Q bound gate"],
 [after.controller.workflow_contract,'Q.PHASE_COUNT == 16',"actual fixed Q16 phases"],
 [after.controller.workflow_contract,'Q.RUN_PHASE_SECONDS == 10500',"actual fixed Q phase sum"],
 [after.controller.workflow_contract,'Q.CONTROLLER_SECONDS == CONTROLLER_SECONDS',"same Q and outer envelope"],
 [after.controller.workflow_contract,'MI["final_census_paths"]',"explicit final D census locations"],
 [after.controller.workflow_contract,'type(value) is int and value > 0',"strict final integer counts"],
 [after.controller.workflow_contract,'P.same(FI["source82"], FD["source82_after"])',"all actual final82 sources"],
 [after.controller.workflow_contract,'P.same(FI["original14_limits"], FR["original14_limits"])',"whole final original14 limits"],
 [after.controller.workflow_contract,'W["build_scope"]["original_whole_unit_objects"] == len(I["unchanged_original_objects"])',"original object count derives from complete fixed final mapping"],
 [after.controller.workflow_contract,'P.same(W["qualification"], donor["qualification"])',"original qualification contract preserved"],
 [after.controller.workflow_contract,'P.same(W["retained_files"], donor["retained_files"])',"original retained68 contract preserved"]])has(raw,token,label);
for(const token of ["== 24247","== 25","== 44831","== 208993"])
 need(!after.controller.complete_result.includes(token),"no obsolete Conv result census comparison "+token);
for(const key of ["original_SOURCE_state","observing_SOURCE_admission","final_SOURCE_authority","complete_final_SOURCE","original_object_admission","original_object_domain","object_domain_transfer","source_root","source82","original_object_names","final_counts","complete_merged_client14"]){
 has(Q.source_state,key+"=","actual Q return field "+key);
 has(after.controller.complete_result,'source["'+key+'"]',"outer consumes actual Q field "+key);
}
for(const token of [
 "PASS_COMPLETE_STOPPED_FINAL_MAIN64_OBSERVING_TWO_COLD_READBACK",
 "PASS_COMPLETE_FINAL_MAIN64_OBSERVING_SOURCE_AND_TWO_COLD_ONLY",
 "heptatorch.main64-final-observing-two-cold.report.v1"])
 need(raws.Q_draft.includes(token)&&after.controller.complete_result.includes(token),"same Q and outer result "+token);
for(const [raw,token,label]of [
 [after.controller.complete_result,'row["report"]["path"] == str(path)',"exact child report path"],
 [after.controller.complete_result,'custody.read(path, row["report"], 64 << 20)',"whole Q report at original64MiB reader"],
 [after.controller.complete_result,'len(value["terminals"]) == 16',"all sixteen stopped phase records"],
 [after.controller.complete_result,'["source-batch", "source-batch-read", "cold-a", "cold-b"]',"last four actual phases ordered"],
 [after.controller.complete_result,'P.same(final_authority["input"], FI)',"complete final SOURCE input inside Q"],
 [after.controller.complete_result,'P.same(final_authority["derivation"], authority["derivation"])',"complete final SOURCE derivation inside Q"],
 [after.controller.complete_result,'P.same(final_authority["ready"], authority["ready"])',"complete final SOURCE READY inside Q"],
 [after.controller.complete_result,'P.same(final_authority["complete_authority_facts"], authority["final_source_pins"])',"all actual final source authority pins"],
 [after.controller.complete_result,'P.same(source["original_SOURCE_state"], admission["original_source_state"])',"original Conv domain not relabeled"],
 [after.controller.complete_result,'str(scope / "build/closed-round/client14")',"final actual client14 location"],
 [after.controller.complete_result,'object_admission["candidate_root"] == str(scope / "build/closed-round/source82")',"actual O domain root"],
 [after.controller.complete_result,'helper_invoked_on_observing_root=False, pure_authority_substituted=False',"no O authority substitution"],
 [after.controller.complete_result,'changed_paths=["tools/current_runtime/build.py"], unchanged_file_count=81',"exact builder-only observing transfer"],
 [after.controller.complete_result,'whole_manifest_equal=True, all64_units_equal=True, complete_domain_equal=True',"complete64 unit and object-domain preservation"],
 [after.controller.complete_result,'admission["report"]["fact"]["identity"]',"actual nested M fact identity shape"],
 [after.controller.complete_result,'P.same(custody.files[str(admission_path)], admission["report"]["fact"])',"full M physical fact equality"],
 [after.controller.complete_result,'admission_raw == P.encode(admission_value)',"whole encoded M report bytes"],
 [after.controller.complete_result,'admission_value["complete_independent_batch_readback"]["independent_batch_report_recomputed"] is True',"independent full batch reread retained"],
 [after.controller.complete_result,'value["all68_products_equal"] is True',"all68 complete products equal retained"],
 [after.controller.complete_result,'custody.stable()',"whole-file stability after full result checks"]])has(raw,token,label);
need(raws.M_draft.includes("PASS_COMPLETE_STOPPED_FINAL_OBSERVING_SOURCE_READBACK")
 &&after.controller.complete_result.includes("PASS_COMPLETE_STOPPED_FINAL_OBSERVING_SOURCE_READBACK"),
 "actual M read status consumed exactly");

const runRestored=after.controller.run_workflow.replace(
 'heptatorch.main64-final-observing-two-cold.workflow-report.v1',
 'heptatorch.main4396-observing-two-cold.workflow-report.v1');
need(runRestored===before.controller.run_workflow,"whole original run workflow except explicit schema");
let superviseRestored=after.controller.supervise_workflow.replace(
 'heptatorch.main64-final-observing-two-cold.stopped-workflow.v1',
 'heptatorch.main4396-observing-two-cold.stopped-workflow.v1');
need(superviseRestored.split("CONTROLLER_SECONDS").length===3,"two exact parent supervisor timeout arguments");
superviseRestored=superviseRestored.split("CONTROLLER_SECONDS").join("11162");
need(superviseRestored===before.controller.supervise_workflow,"whole original parent supervision except explicit schema and two aligned caps");
need(after.controller.emit_workflow.split("CONTROLLER_SECONDS").length===2
 &&after.controller.emit_workflow.replace("CONTROLLER_SECONDS","11162")===before.controller.emit_workflow,
 "whole original emission except aligned parent stop timeout");
for(const body of [after.controller.supervise_workflow,after.controller.emit_workflow])
 need(!body.includes("11162"),"no stale parent timeout in original stopped receipt validation");
has(after.controller.child_command,'[interpreter, "-I", "-S", "-B"',"actual Q child isolated no-site bytecode-disabled command");
has(after.controller.run_workflow,'{0,1}, False)',"original cold child permitted exits retained");
has(after.controller.run_workflow,'reports[0], reports[1]',"entire independent run/read results equality");
has(after.controller.supervise_workflow,'returned, {0,1}, False)',"original stopped parent exit rule");
for(const token of ['value["stdout_EOF"] is True','value["stderr_EOF"] is True',
 'value["forced_cleanup"] is False','value["running_descendants_after_cleanup"] == []',
 '"exact-PID-starttime-and-pidfd-signals"','now["start_ticks"] != row["start_ticks"]',
 'value["timeout_seconds"] == seconds','complete_streams=streams'])
 has(P.stopped,token,"preserved original whole stop gate "+token);
for(const token of ['value["stdout_EOF"] is True','value["stderr_EOF"] is True',
 'value["forced_cleanup"] is False','value["timeout_seconds"] == seconds',
 'mirror_raw == custody.read(directory / "runner.stdout")'])
 has(P.run_process,token,"preserved original complete child gate "+token);
has(after.controller.emit_workflow,'E.LIMIT == W["console_bytes"] == 2 << 20',"single original2MiB console cap");
has(after.controller.emit_workflow,'raise stop_error',"stop or retention failure cannot be swallowed");
has(after.controller.emit_workflow,'modes.get(role) == "complete" for role in W["required_success_whole_roles"]',
 "required INDEX or MISSING remains failure");
need(equal(D.capacity_code_sources.utilities,INPUTS.utilities)&&D.capacity_code_sources.put===P.put
 &&D.capacity_code_sources.put_report===P.put_report&&D.capacity_code_sources.custody_read===P.read,
 "whole actual put/report/Custody-read capacity source bodies");
need(D.capacity_code_sources.outer_seal_common_report===before.controller.seal_common_report
 &&D.capacity_code_sources.preflight_save===before.preflight.save,
 "whole original common gzip and preflight save capacity bodies");
has(P.read,'limit=32 << 20',"Custody default32MiB");
has(P.put,'check.read(path, identity(raw))',"plain put effective default32MiB readback");
has(P.put,'stream.write(raw) == len(raw)',"plain put writes whole bytes before bounded readback");
has(P.put_report,'len(raw) <= REPORT_LIMIT',"report prewrite64 bound retained");
has(P.put_report,'check.read(path, identity(raw), REPORT_LIMIT)',"report explicit64MiB readback");
has(raws.utilities,'REPORT_LIMIT = 64 << 20',"actual report64MiB constant");
has(M.run_source,'P.put(output / REPORT, P.encode(value))',"M original admission plain put retained");
has(M.run_source,'P.put(output / "FAILURE.json", P.encode(failure))',"M failure plain put retained");
has(after.controller.seal_common_report,'P.put(scope / "complete-cold-report.json.gz", body)',"compressed common report effective32MiB writeback");
has(after.controller.seal_common_report,'gzip.decompress(actual) == raw',"full common gzip inverse retained");
has(after.preflight.main,'read_complete(input_path, 1 << 20)',"original preflight1MiB input gate");
has(after.preflight.main,'0 <= pin["bytes"] <= 32 << 20',"original preflight32MiB each runtime gate");
has(after.preflight.save,'len(raw) <= 2 << 20',"original preflight2MiB report gate");
has(raws.emitter,'LIMIT=2*1024*1024',"original emitter2MiB buffer and console constant");
has(raws.emitter,'blocks=[] if before.st_size<=LIMIT else None',"oversized original file is not completely buffered");
has(raws.emitter,'type(raw) is bytes and len(raw) <= LIMIT',"whole-file encoding requires original body within buffer");
has(raws.gzip_decoder,'expected.bytes<=(64<<20)',"fixed decoder expanded64MiB gate");
const cap={
 M_P_put_write_then_default_read_bytes:33554432,M_explicit_read_bytes:67108864,
 Q_and_outer_P_put_report_bytes:67108864,preflight_input_read_bytes:1048576,
 preflight_runtime_file_maximum_bytes:33554432,preflight_report_bytes:2097152,
 common_compressed_file_P_put_readback_bytes:33554432,emitter_body_buffer_bytes:2097152,
 total_console_bytes:2097152,gzip_decoder_expanded_bytes:67108864,
 final_actual_report_lengths:null,fit_proven:false,required_index_or_missing_is_failure:true};
need(equal(D.capacity,cap)&&equal(plan.capacity,cap),"complete distinct unchanged capacity table and unknown actual lengths");
need(equal(D.budget,plan.budget),"same explicit budget plan and complete derivation");
need(D.budget.phases===16&&D.budget.inner_phase_cap_sum===10500
 &&D.budget.run===10500+16*31+528&&D.budget.run===11524
 &&D.budget.independent_read===600&&D.budget.controller===11524+600+300,
 "16-phase caps, explicit waits, original528 IO reserve and controller arithmetic");
need(D.budget.per_tool===120&&D.budget.per_cold===330
 &&D.budget.old_preflight_shell===270&&D.budget.old_emission_shell===270
 &&D.budget.old_kill_after===30,"all original separate tool/cold/ancillary caps retained");
need(W0.budget.execution_step_margin_seconds===178
 &&W0.job_minutes-W0.budget.total_step_minutes===2,
 "original execution and job cleanup margins derived from whole donor");
const stepMin=Math.ceil((12424+178)/60),other=W0.budget.step_minutes.reduce((a,n,i)=>a+(i===4?0:n),0);
need(stepMin===211&&other===36&&stepMin+other+2===249
 &&D.budget.derived_step_minutes_minimum_if_all_original_margins_retained===stepMin
 &&D.budget.derived_job_minutes_minimum_if_other_steps_unchanged===249,
 "derived211/249 lower bounds, not fabricated final budgets");
need(D.budget.final_step_and_job_binding===null&&D.budget.actual_elapsed_measured===false
 &&D.budget.IO_margin_proven_sufficient===false,"no unmeasured timing fit asserted");
has(after.controller.workflow_contract,'budget["actual_runtime_pending"] is True and budget["actual_duration_pending"] is True',
 "actual budget fit remains pending after future binding");
need(Object.values(D.qualification).every(v=>v===false)&&equal(D.qualification,plan.qualification),
 "all execution, qualification and workflow creation claims false");
need(D.after.runtime_input===null&&plan.final_WORKFLOW_input===null,"no fake runnable W is produced");
const unique=Object.values(Object.fromEntries(facts.map(p=>[p.blob_sha,p])));
return{
 schema:"heptatorch.main64-final-observing-outer.unbound-static-review.v1",
 status:"PASS_COMPLETE_SMALL_UNBOUND_OUTER_DERIVATION_ONLY",
 assertions:checks.length,whole_logical_files:facts.length,whole_unique_files:unique.length,
 whole_logical_bytes:facts.reduce((a,p)=>a+p.bytes,0),whole_unique_bytes:unique.reduce((a,p)=>a+p.bytes,0),
 inputs:facts,checks,
 complete_inverse:{controller_replacements:D.complete_programs.controller.ordered_exact_replacements.length,
 preflight_replacements:D.complete_programs.preflight.ordered_exact_replacements.length,entire_forward_and_inverse:true},
 preserved_controller_functions:D.functions.controller.preserved,
 preserved_preflight_functions:D.functions.preflight.preserved,
 original_role_counts:[508,181,23],added_role_counts:[26,26,2],planned_role_counts:[534,207,25],
 capacity:cap,budget:D.budget,
 runtime_input_present:false,final_SOURCE_census_present:false,actual_final_object_domain_present:false,
 complete_runtime_descriptor_union_bound:false,full_runtime_bodies_read:false,
 original442_descriptors_checked:true,original68_retained_descriptors_preserved:true,
 qualification:D.qualification,
 scope:"Small whole-program derivation and fixed interfaces only. Original runtime descriptors are checked, not all runtime bodies. No CPython, SOURCE, compiler, linker, native, numeric tests, Actions, ref writes or final input binding. New capacity and IO fit remain unknown."
};
}
