"use strict";
/* Replays only the 1472 already-executed immutable declaration joins.
   This is hosted JavaScript review, not CPython SOURCE or native execution.
   IO.read must verify complete blob_sha/bytes/sha256 before returning raw UTF-8.
   Input body custody checks are IO preconditions, not added substantive predicates. */
async function reviewZCrossContracts(H, IO, inputPin) {
  const inputRaw = await IO.read(inputPin);
  const I = JSON.parse(inputRaw);
  if (I.schema !== "heptatorch.current-z.cross-process-peer-inputs.v1")
    throw Error("one fixed complete peer replay input");
  const checkpoint = JSON.parse(await IO.read(I.checkpoint));
  const P = Object.fromEntries(checkpoint.files.map(row => [row.role, row.pin]));
  Object.assign(P, I.latest_pins);
  const bodies = {};
  for (const role of I.checker_whole_roles) bodies[role] = await IO.read(P[role]);
  const get = role => JSON.parse(bodies[role]);
  function binding(raw,name) {
    const line=raw.split("\n").find(l=>l.startsWith(name+" = json.loads("));
    if(!line)throw Error("missing binding "+name);
    let a=line.slice((name+" = json.loads(").length,-1);
    if(a.startsWith("r'''")&&a.endsWith("'''"))return JSON.parse(a.slice(4,-3));
    if(a.startsWith('r"""')&&a.endsWith('"""'))return JSON.parse(a.slice(4,-3));
    return JSON.parse(JSON.parse(a));
  }
  const AF = binding(bodies.activation_guard, "FIXED");

const F=get("fixture"),NI=get("native_input"),W=get("workflow_input"),FI=get("finite_source_input"),C=get("native_contract");
const stable=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(stable).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+stable(x[k])).join(",")+"}";
const rows=[];const ck=(name,a,b=true)=>{let pass=stable(a)===stable(b);rows.push({name,pass});if(!pass)throw Error(name+"\n"+stable(a).slice(0,600)+"\n"+stable(b).slice(0,600))};
for (const [name,want] of [["canonical_fixture",P.fixture],["canonical_wrapper_input",P.workflow_input],["activation_guard",P.activation_guard],["numeric_driver",P.finite_driver],["numeric_source_input",P.finite_source_input],["source_contract",P.source_contract]])ck("native_input."+name,NI[name],want);
for(const name of ["common_fixture","common_build","common_gate","common_source_guard","common_admission_input"])ck("native common."+name,NI[name],AF[name]);
ck("execution contract input",C.execution_input,P.native_input);
ck("context execution input",C.execution_context.execution_input,P.native_input);
ck("source contract registry967",F.files.length,967);
ck("source compile362",F.files.filter(p=>p.path.endsWith(".py")).length,362);
ck("wrapper registry1001",W.files.length,1001);
ck("wrapper unique1001",new Set(W.files.map(p=>p.path)).size,1001);
ck("wrapper original967 prefix",W.files.slice(0,967),F.files);
ck("wrapper additional Python5",W.files.slice(967).filter(p=>p.path.endsWith(".py")).length,5);
ck("current canonical wrapper count13",W.expected_postprocess_gate_controls,13);
ck("distinct finite gate8",W.finite_postprocess_rejections,8);
ck("finite source counts", [FI.control_count,FI.complete_file_count,FI.complete_python_count],[81,996,364]);
ck("finite source expectedcomposition",FI.expected_current_composition,NI.composition);
ck("finite canonical pin",FI.canonical_fixture,P.fixture);
ck("finite activation pin",FI.activation_guard,P.activation_guard);
const WR=Object.fromEntries(W.files.map(p=>[p.path,p]));
for(const pin of FI.files)ck("finite complete wrapper member:"+pin.path,WR[pin.path],pin);
ck("finite input in wrapper",WR[P.finite_source_input.path],P.finite_source_input);
const keys=Object.keys(NI.numeric_fixtures);
ck("eight family count",keys.length,8);ck("command order",C.finite_commands.map(c=>c.key),keys);
const sameFields=["candidate","component","runtime_loading_component","common_build_fixture","source_construction","union_source_inputs","complete_core_unit_inputs","owner_source","owner_component","profile_contract","public_contract","values_source","public_binding","native_observer","original_journal","fixed_reference","private_boundary","original_roles","logical_frontend_component","tracked_metadata_source"];
const sameRoles=["runtime_candidate","qualifier","package_verifier","initializer","stage_package","bind_public_package","logical_reductions"];
const args=a=>{const q={};for(let i=6;i<a.length;i+=2){if(!a[i]?.startsWith("--")||a[i+1]===undefined||q[a[i]]!==undefined)throw Error("argv malformed at "+i);q[a[i]]=a[i+1]}return q};
for (let k=0;k<keys.length;k++){
 const key=keys[k],I=get("numeric:"+key),pin=P["numeric:"+key],plan=P["plan:"+key],cmd=C.finite_commands[k],op=key.split("/")[0],family=key.split("/")[1];
 ck(key+":pin input",NI.numeric_fixtures[key],pin);ck(key+":pin finite source",FI.numeric_fixtures[key],pin);
 ck(key+":current composition",I.composition,NI.composition);ck(key+":canonical fixture",I.public_source_fixture,P.fixture);
 ck(key+":plan identity",I.plan,plan);ck(key+":contract plan",cmd.complete_original_plan,plan);
 ck(key+":contract fixture",cmd.current_fixture,pin);ck(key+":operation/family",[I.operation,I.family,cmd.operation,cmd.family],[op,family,op,family]);
 for(const f of sameFields)ck(key+":role "+f,I[f],F[f]);
 for(const r of sameRoles)ck(key+":program "+r,I.programs[r],F.programs[r]);
 ck(key+":numeric driver",I.programs.driver,P.finite_driver);
 ck(key+":source argv prefix",cmd.source_argv.slice(0,6),[C.variables.system_python,"-I","-B","-S",C.variables.canonical_root+"/"+P.finite_driver.path,"source"]);
 ck(key+":collect argv prefix",cmd.collect_argv.slice(0,6),[C.variables.system_python,"-I","-B","-S",C.variables.canonical_root+"/"+P.finite_driver.path,"collect"]);
 const a=args(cmd.collect_argv),s=args(cmd.source_argv);
 ck(key+":source input SHA",s["--fixture-sha256"],P.finite_source_input.sha256);
 ck(key+":source cwd",s["--repository"],C.variables.canonical_root);ck(key+":source output",s["--output"],cmd.fresh_family_directory+"/source-preflight");
 ck(key+":whole source path",a["--source-report"],cmd.complete_source_report);
 ck(key+":numeric SHA",a["--fixture-sha256"],pin.sha256);ck(key+":finite source SHA",a["--source-input-sha256"],P.finite_source_input.sha256);
 ck(key+":actual execution SHA",a["--native-execution-input-sha256"],P.native_input.sha256);
 ck(key+":operation/family argv",[a["--operation"],a["--family"]],[op,family]);
 ck(key+":native argv root",a["--native-repository"],C.variables.native_root);
 ck(key+":canonical argv root",a["--repository"],C.variables.canonical_root);
 ck(key+":canonical source report",a["--admission-source-report"],C.variables.canonical_scope+"/source-report.json");
 ck(key+":dtype CLI",["--dtype-a","--dtype-b","--dtype-package","--installation","--qualification"].every(x=>typeof a[x]==="string"),true);
 ck(key+":original child bounds",[I.child_timeout_seconds,I.native_children,I.reference_children,cmd.per_original_child_seconds],[600,2,1,600]);
 ck(key+":source bounds",[cmd.source_timeout_seconds,cmd.source_kill_after_seconds],[600,30]);
 ck(key+":torch flags",cmd.three_children.reference.flags,["-I","-B"]);
 ck(key+":native flags A",cmd.three_children.native_a.flags,["-I","-S","-B"]);
 ck(key+":native flags B",cmd.three_children.native_b.flags,["-I","-S","-B"]);
 ck(key+":pending actual",cmd.actual_executed,false);
}
return {scope:"independent current Z immutable cross-process declaration joins only",checks:rows.length,all_passed:rows.every(x=>x.pass),checks_detail:rows,actual_CPython_execution:false,actual_SOURCE:false,actual_native:false,source_workflow:P.workflow,native_execution_input:P.native_input,native_contract:P.native_contract};

}
