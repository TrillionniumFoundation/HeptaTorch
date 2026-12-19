function reviewRetained3439NativeGate(input,identity){
"use strict";
const checks=[];
const stable=v=>Array.isArray(v)?"["+v.map(stable).join(",")+"]":v&&typeof v==="object"?"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+stable(v[k])).join(",")+"}":JSON.stringify(v);
const need=(ok,label)=>{if(!ok)throw Error("retained3439 native source review: "+label);checks.push(label);};
const equal=(a,b,label)=>need(stable(a)===stable(b),label);
const pin=(raw,wanted,label)=>equal(identity(raw),{bytes:wanted.bytes,sha256:wanted.sha256},label);
const parse=(raw)=>JSON.parse(raw);
const files=input.complete_files,c=parse(files["contract.json"]),old=parse(input.complete_derivation.complete_original_contract),d=input.complete_derivation,b=input.complete_builder_recording;
const ns=input.namespace,WF=input.complete_workflow;
need(ns==="tools/current_runtime/retained_bool_ordinary57_affinity_native3439_v1","independent production namespace");
need(Object.keys(files).length===13,"all thirteen complete production modules");
function wholeSource(row,name){
 pin(row.complete_original,row.original,name+" complete original");
 pin(row.complete_current,row.current,name+" complete candidate");
 let current=row.complete_original;
 for(const e of row.edits){
  pin(current,e.before_source,name+" original stage "+e.label);
  const positions=[];let at=0;while((at=current.indexOf(e.before,at))>=0){positions.push(at);at+=e.before.length;}
  equal(positions,e.positions,name+" all complete original intervals "+e.label);
  need(positions.length===e.before_count&&e.after_count===e.before_count,name+" exact original occurrence counts "+e.label);
  current=current.split(e.before).join(e.after);
  pin(current,e.after_source,name+" complete forward stage "+e.label);
 }
 need(current===row.complete_current,name+" entire forward derivation");
 let global=current,coordinate=current;
 for(const e of [...row.edits].reverse()){
  need(global.split(e.after).length-1===e.after_count,name+" all global inverse intervals "+e.label);
  global=global.split(e.after).join(e.before);
  const pos=e.positions.map((at,i)=>at+i*(e.after.length-e.before.length));
  for(const at of pos.reverse()){need(coordinate.slice(at,at+e.after.length)===e.after,name+" exact coordinate inverse interval "+e.label);coordinate=coordinate.slice(0,at)+e.before+coordinate.slice(at+e.after.length);}
  need(global===coordinate,name+" both whole intermediate inverses "+e.label);
  pin(coordinate,e.before_source,name+" complete inverse identity "+e.label);
 }
 need(global===row.complete_original&&coordinate===row.complete_original,name+" entire old source restored twice");
}
let sourceEdits=0;
for(const [name,row]of Object.entries(d.complete_derivations)){
 need(row.complete_original===input.complete_original_files[name].content&&row.complete_original===d.complete_original_files[name],name+" full immutable original source");
 pin(row.complete_original,input.complete_original_files[name],name+" whole original published pin");
 need(files[name]===row.complete_current,name+" actual publication bytes equal whole derived module");
 wholeSource(row,name);sourceEdits+=row.edits.length;
}
need(sourceEdits===27&&Object.keys(d.complete_derivations).length===7,"all seven whole modules and27 exact source edits");
for(const [name,row]of Object.entries(input.complete_original_files))pin(row.content,{bytes:row.bytes,sha256:row.sha256},"all eleven complete parent files "+name);
function uniqueLedger(original,ledger,label){
 pin(original,ledger.original,label+" complete initial source");let current=original;
 for(const e of ledger.edits){pin(current,e.before_source,label+" whole forward before "+e.at);need(current.indexOf(e.before)===e.at&&current.split(e.before).length-1===1,label+" unique forward interval "+e.at);current=current.replace(e.before,e.after);pin(current,e.after_source,label+" whole forward after "+e.at);}
 pin(current,ledger.current,label+" full candidate source");let global=current,coordinate=current;
 for(const e of [...ledger.edits].reverse()){need(global.split(e.after).length-1===1&&coordinate.slice(e.at,e.at+e.after.length)===e.after,label+" inverse complete contexts "+e.at);global=global.replace(e.after,e.before);coordinate=coordinate.slice(0,e.at)+e.before+coordinate.slice(e.at+e.after.length);need(global===coordinate,label+" two full inverse bytes "+e.at);pin(global,e.before_source,label+" full inverse identity "+e.at);}
 need(global===original,label+" complete original restored");return current;
}
pin(b.complete_original_input32,c.base_inputs["tools/current_runtime/linker_input32_v1/portable.py"],"whole fixed baseline input32 native builder");
pin(b.complete_original_image16_wrapper,c.base_inputs["tools/current_runtime/linker_image16_v1/portable.py"],"whole fixed baseline image16 adapter");
equal(b.complete_original_recording_ledger,parse(input.complete_original_files["native-build-edits.json"].content),"whole published original four-edit recording ledger");
pin(b.complete_original_recorded,old.recorded_builder,"whole original contract recorded native builder");
const image16Ledger={original:identity(b.complete_original_input32),current:identity(b.complete_original_image16),edits:b.complete_image16_edits};
need(uniqueLedger(b.complete_original_input32,image16Ledger,"original5 image16 transformations")===b.complete_original_image16,"complete original image16 reproduction");
need(uniqueLedger(b.complete_original_image16,b.complete_original_recording_ledger,"original4 real-argv recording transformations")===b.complete_original_recorded,"complete original recorded image16 source");
need(uniqueLedger(b.complete_original_image16,b.complete_current_recording_ledger,"current5 recording+Owner identity transformations")===b.complete_candidate_recorded,"complete current recorded image16 source");
equal(b.complete_current_recording_ledger.edits.slice(0,4),b.complete_original_recording_ledger.edits,"all four original recording edits unchanged");
need(b.complete_current_recording_ledger.edits.length===5,"only one additional actual native builder edit");
const e=b.complete_current_recording_ledger.edits[4];
need(e.before==='"owners": "'+c.original_Owner_source.sha256+'"'&&e.after==='"owners": "'+c.Owner_source.sha256+'"',"only native SUPPORT Owner identity changed");
need(b.complete_original_recorded.replace(e.before,e.after)===b.complete_candidate_recorded,"entire actual native builder differs only at whole Owner pin");
pin(b.complete_candidate_recorded,c.recorded_builder,"contract selects exact recorded native builder");
need(files["native-build-edits.json"]===JSON.stringify(b.complete_current_recording_ledger,null,2)+"\n","complete native5 edit ledger publication");
need(files["source-derivations.json"]===JSON.stringify(d,null,2)+"\n","entire source derivation publication");
need(files["compose.py"]===d.complete_new_composer,"complete new composition implementation");
const contractLedger=new Function("return ("+input.complete_contract_deriver+");")()(d.complete_original_contract,files["contract.json"],identity);
equal(contractLedger,input.complete_contract_derivation,"complete28 contract edits forward and reverse");
need(contractLedger.edits.length===28,"exact contract metadata delta");
for(const key of ["baseline_commit","upstream_commit","compiler","linker","limits","source_partition_limits","native_tool_timeout_seconds","outer_phase_timeout_seconds","original_toolchain_phase_timeout_seconds","units","cold_builds","expected_application_compiler_linker_children","partition_prefix","base_inputs"])equal(c[key],old[key],"entire original contract unchanged "+key);
need(Object.keys(c.base_inputs).length===215&&Object.keys(c.repository_inputs).length===76&&Object.keys(c.local_inputs).length===12,"215/76/12 complete fixed input census");
for(const [path,value]of Object.entries(old.repository_inputs))equal(c.repository_inputs[path],value,"entire unchanged original repository dependency "+path);
need(Object.keys(old.repository_inputs).length===56,"original56 repository dependencies preserved");
for(const [name,row]of Object.entries(input.complete_original_files))equal(c.repository_inputs[c.original3435_gate_namespace+"/"+name],{bytes:row.bytes,sha256:row.sha256},"complete original3435 gate input "+name);
for(const [name,value]of Object.entries(c.local_inputs))pin(files[name],value,"complete actual local source pin "+name);
equal(Object.keys(c.local_inputs).sort(),Object.keys(files).filter(n=>n!=="contract.json").sort(),"every own file pinned without contract hash cycle");
need(c.workflow_path===".github/workflows/hia-retained-bool-ordinary57-affinity3439-native.yml"&&!Object.hasOwn(c.local_inputs,"contract.json")&&!Object.hasOwn(c.repository_inputs,c.workflow_path),"independent captured workflow without circular hash");
equal(c.candidate,{bytes:11299471,sha256:"e4c81b5cb6a2483aa82779ec85f02ef919bd1a6905d672f1f936ec4cd8851894"},"exact current3439 whole source");
equal(c.Owner_source,{bytes:23247,sha256:"4e0ee386d17eb8fcc08a1549cc14131a666be8dc9aea0fba987eff9e2796119d"},"entire literal Owner");
need(c.functions===3439&&c.units===62&&c.cold_builds===2&&c.expected_application_compiler_linker_children===126,"exact target and original cold population");
need(c.source_preparation_publication_commit==="b873d92939ec96e78bd48a1a08613064b5362177"&&c.source_publication_commit==="bf1772c55ff1570befaeae525362a3ad15b74296","exact source and partition publications");
const lock=parse(files["retained-source-lock.json"]);
equal(lock.source,c.candidate,"source lock candidate");equal(lock.parent,c.parent,"source lock complete parent");equal(lock.Owner,c.Owner_source,"source lock complete Owner");
need(Object.keys(lock.complete_retained_closure).length===532&&lock.helper_names.length===4&&Object.keys(lock.Owner_imports).length===20,"all532 retained bodies/fourhelpers/twenty Owner ABIs bound");
need(lock.highest_ssa_slot_limit===2047,"original whole-function SSA limit");
for(const row of lock.source_parts)equal(c.repository_inputs[row.path],{bytes:row.bytes,sha256:row.sha256},"every full literal source part "+row.path);
equal(c.repository_inputs[c.retained_helpers_path],lock.helpers,"all literal helper bytes selected");
const plan=parse(input.complete_plan);
pin(input.complete_plan,c.repository_inputs[c.source_plan_path],"complete published62 source plan");
pin(input.complete_partitioner,c.repository_inputs[c.partitioner_path],"complete published current partitioner");
pin(input.complete_source_builder,c.repository_inputs[c.affinity_builder_path],"complete published candidate-support source builder");
pin(input.complete_Owner,c.repository_inputs[c.owners_path],"entire published literal Owner input");
equal(plan.source,c.candidate,"plan whole current source");equal(plan.candidate_Owner_source,c.Owner_source,"plan whole candidate Owner");
need(plan.complete_function_count===3439&&plan.total_native_defined_functions===3467&&plan.global_exports===3450&&plan.units_planned===62&&plan.prefix===c.partition_prefix,"complete3439/3467/3450/62 plan and module names");
need(plan.manifest.name===c.partition_name&&plan.unit_roster.length===62&&plan.manifest.units.length===62,"actual manifest profile and all complete units");
const ownerRow=plan.unit_roster.find(x=>x.name==="owners");
need(ownerRow&&ownerRow.functions===10,"ten literal Owner definitions in the actual plan");equal(ownerRow.source,c.Owner_source,"whole emitted Owner source");equal(ownerRow.imports,lock.Owner_imports,"all20 actual imported Owner ABIs");
need(input.complete_source_builder.includes('"owners": "'+c.Owner_source.sha256+'"')&&input.complete_partitioner.includes("total_definitions == 3467 and total_calls == 38699")&&input.complete_partitioner.includes("external_calls == 32127 and external_calls < 32768"),"original parser support pin and entire current call-census gates");
function defs(raw){const matches=[...raw.matchAll(/^def ([A-Za-z_]\w*)\(/gm)],result={};for(let i=0;i<matches.length;i++)result[matches[i][1]]=raw.slice(matches[i].index,i+1<matches.length?matches[i+1].index:raw.indexOf('\nif __name__ == "__main__":',matches[i].index)>=0?raw.indexOf('\nif __name__ == "__main__":',matches[i].index):raw.length);return result;}
const unchanged={
 "common.py":["need","identity","unique","decode","canonical","state","read","relative","save","write_new","environment","apply_edits"],
 "source.py":["originals"],
 "cold.py":["execute"],
 "stage.py":["main"],
 "run.py":["command","workflow_context","main"],
 "archive.py":["files_below"]
};
for(const [name,names]of Object.entries(unchanged)){const a=defs(input.complete_original_files[name].content),z=defs(files[name]);for(const n of names)need(a[n]&&a[n]===z[n],"complete original function byte-preserved "+name+":"+n);}
const commonHash=identity(files["common.py"]).sha256;
for(const name of ["source.py","compose.py","native_build.py","cold.py","stage.py","run.py","archive.py"])need(files[name].includes('!= "'+commonHash+'":')&&files[name].includes("_common_path.read_bytes() != _common_raw"),"whole module imports same fixed common twice "+name);
for(const fragment of ["previous = builder.parse_source(parent)","current = builder.parse_source(source)","current[\"definitions\"][name] == original","structure.check_function(name, current[\"definitions\"][name])","calls.check_calls(","ssa.highest_slot(body)","literal == source","owner_inverse(original_owner, owner, lock)","parsed_owner[\"exports\"] == parsed_original_owner[\"exports\"] == [\"step\", \"close\"]","current[\"signatures\"][name] == signature"])need(files["compose.py"].includes(fragment),"whole composer required original interface "+fragment);
for(const fragment of ["parent.admit(parent_output, base, parent_contract)","parent.bind(admission / \"original3435\", base, parent_contract)","(\"retained-compose\",","\"--base\", str(base), \"--output\", str(output / \"retained-composition\")","if phase == \"retained-compose\":","common.write_new(output / \"complete-source/composed.hepta\", raw)","\"--owners\", str(common.relative(common.ROOT, contract[\"owners_path\"]))","\"--check-only\"","receipt[\"timeout_seconds\"] == 1800","complete_original_source_check=source_fields","\"predicted_external_source_call_sites\"] == 32127"])need(files["source.py"].includes(fragment),"complete parent/current source admission interface "+fragment);
for(const fragment of ["for side in (\"a\", \"b\"):","check_native_arguments(native, reports[side], contract)","check_native(native, contract)","SOURCE_MODULE.bind(admission, ROOT, contract) == (proof, source_binding)","total == contract[\"expected_application_compiler_linker_children\"] == 126","independently_produced_objects=124","(fa[\"stat\"][\"st_dev\"], fa[\"stat\"][\"st_ino\"])","read(output / \"complete-recorded-image16-builder.py\", contract[\"recorded_builder\"])"])need(files["cold.py"].includes(fragment),"entire original native acceptance interface "+fragment);
for(const fragment of ["implementation.LIMITS == contract[\"limits\"]","implementation.SUPPORT[\"owners\"] == contract[\"Owner_source\"][\"sha256\"]","implementation.SUPPORT[\"rng03\"] == contract[\"repository_inputs\"][contract[\"rng_path\"]][\"sha256\"]","result = implementation.main(forwarded)","inputs.finish()","complete-original-image16-builder.py","complete-recorded-image16-builder.py"])need(files["native_build.py"].includes(fragment),"exact actual native builder interface "+fragment);
need(files["run.py"].includes('NORMAL = ("source", "toolchain", "linker32", "linker16", "cold")'),"no application/Torch phase added");
need(files["run.py"].includes("PASS_RETAINED_BOOL_ORDINARY57_3439_AFFINITY_SOURCE_ADMISSION_ONLY")&&files["source.py"].includes("PASS_RETAINED_BOOL_ORDINARY57_3439_AFFINITY_SOURCE_ADMISSION_ONLY"),"actual source phase producer/consumer match");
need(files["run.py"].includes("PASS_EXACT_RETAINED_BOOL_ORDINARY57_3439_AFFINITY_DOUBLE_COLD_BUILD_ONLY")&&files["cold.py"].includes("PASS_EXACT_RETAINED_BOOL_ORDINARY57_3439_AFFINITY_DOUBLE_COLD_BUILD_ONLY"),"actual cold phase producer/consumer match");
for(const fragment of ["need(len(raw) <= 1048576","need(total <= 4194304","index * 16384","zlib.decompress(compressed) == raw","admission/retained-composition/source-admission.json","admission/processes/retained-compose/","all_original_payloads_unchanged=True","earlier_failure_conclusions_changed=False"])need(files["archive.py"].includes(fragment),"whole archive and original bounded export interface "+fragment);
const rebuilt=new Function("return ("+input.complete_workflow_generator+");")()(WF.complete_original,c,files,identity);
equal(rebuilt,WF,"whole native-only workflow generation and every original field inverse");
const w=parse(WF.complete_current),w0=parse(WF.complete_original),steps=w.jobs.native.steps;
need(steps.length===13&&w.jobs.native["timeout-minutes"]===360&&w.jobs.native["runs-on"]==="ubuntu-24.04","unchanged original13 steps/360min/runner");
need(!Object.hasOwn(w,"env")&&!Object.hasOwn(w.jobs.native,"env"),"no runner.temp in workflow/job environment");
equal(w.permissions,{contents:"read"},"unchanged read-only GitHub permissions");need(w.concurrency["cancel-in-progress"]===false,"no cancellation of another run");
equal(steps[1],w0.jobs.native.steps[1],"all215 fixed baseline paths and commit unchanged");equal(steps[2],w0.jobs.native.steps[2],"whole upstream source checkout unchanged");
const sparse=new Set(steps[0].with["sparse-checkout"].trim().split("\n").map(x=>x.slice(1)));
for(const path of Object.keys(c.repository_inputs))need(sparse.has(path),"whole receiving sparse path "+path);
need(sparse.has(ns)&&sparse.has(c.workflow_path),"own controller and whole workflow checkout");
equal(JSON.parse(steps[3].run.match(/expected = ([^\n]+)\n/)[1]),WF.complete_expected_pins,"all actual preflight89 whole pins");
for(const [path,expected]of Object.entries(WF.complete_expected_pins)){
 if(path.startsWith(ns+"/"))pin(files[path.slice(ns.length+1)],expected,"whole workflow-local pin "+path);
 else equal(c.repository_inputs[path],expected,"whole workflow-repository pin "+path);
}
need(steps[3].run.includes('compile(raw, str(path), "exec", dont_inherit=True, optimize=0)')&&steps[3].run.includes("path.resolve(strict=True) != path"),"original CPython syntax and full physical custody preflight retained");
const phases=["source","toolchain","linker32","linker16","cold","custody"];
for(let i=0;i<phases.length;i++){
 const s=steps[4+i],phase=phases[i];
 need(s.run.includes(ns+"/run.py --phase "+phase+" --base ")&&s.run.includes('--root "$RETAINED3439_AFFINITY_ROOT"'),"exact public native phase CLI "+phase);
 need(s.env.RETAINED3439_AFFINITY_ROOT==="${{ runner.temp }}/hia-retained3439-affinity-native","valid step-scoped runner root "+phase);
 need(s.run.includes("python3.12 -I -S -B")&&s.run.includes("ulimit -s 8192"),"unchanged interpreter/stack invocation "+phase);
 if(i===5)need(s.if==="always()","failure custody always executes");
}
need(steps[10].if===steps[11].if&&steps[11].if===steps[12].if&&steps[12].if==="always()","archive/upload/identity retain failed runs");
need(steps[10].run.includes("--contract-sha256 "+identity(files["contract.json"]).sha256),"archive pins whole final contract");
need(steps[11].with.path===steps[10].env.RETAINED3439_AFFINITY_ARTIFACT+"/","upload and archive exact same output directory");
need(steps[11].uses===w0.jobs.native.steps[11].uses&&steps[11].with["if-no-files-found"]==="error"&&steps[11].with["include-hidden-files"]===true,"original whole-evidence upload behavior");
need(!WF.complete_current.includes("bool25")&&!WF.complete_current.includes("--phase application")&&!WF.complete_current.includes("torch_case.py"),"independent native-only workflow excludes historical Bool application observer");
for(const key of ["application_executed","Torch_executed","runtime_qualified","full_pytorch_rewrite_complete"])need(c[key]===false,"no transferred execution qualification "+key);
return{schema:"heptatorch.retained3439.native-gate-source-review.v1",status:"PASS_COMPLETE_SOURCE_ONLY_NATIVE_GATE_REVIEW",
 candidate:c.candidate,Owner_source:c.Owner_source,parent:c.parent,source_checks:checks.length,complete_checks:checks,
 seven_whole_source_derivations:27,complete_contract_edits:28,complete_workflow_structural_edits:14,
 original_image16_edits:5,original_recording_edits:4,current_recording_edits:5,production_files:Object.fromEntries(Object.entries(files).map(([name,raw])=>[name,identity(raw)])),
 workflow:identity(WF.complete_current),base_inputs:215,repository_inputs:76,local_inputs:12,workflow_preflight_pins:89,
 complete_native_defined_functions:3467,global_exports:3450,units_per_cold:62,cold_builds:2,expected_native_children:126,
 source_predicted_external_calls:32127,unchanged_linker_relocation_limit:32768,actual_ELF_received:false,
 Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,application_executed:false,
 historical_Bool25_CI_application_failure_preserved:true,full_pytorch_rewrite_complete:false,qualification:"HOLD"};
}
