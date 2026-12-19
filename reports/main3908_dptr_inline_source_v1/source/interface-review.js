async function review3908DptrSourceInterfaces(input,readBlob,U){
"use strict";
const checks=[],received=[],raws={},N=(v,m)=>{checks.push({name:m,pass:!!v});if(!v)throw Error(m);},lex=(a,b)=>a<b?-1:a>b?1:0,stable=x=>Array.isArray(x)?x.map(stable):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort(lex).map(k=>[k,stable(x[k])])):x,same=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b)),id=p=>({bytes:p.bytes,sha256:p.sha256}),dollar=String.fromCharCode(36);
for(const[name,p]of Object.entries(input.complete_files)){const raw=await readBlob(p.blob);N(typeof raw==="string"&&same(U.identity(raw),id(p)),"complete fixed source "+name);raws[name]=raw;received.push({path:name,...p});}
const C=raws["compose.py"],A=raws["prepare.py"],P=raws["partition.py"],V=raws["verify.py"],L=JSON.parse(raws["source-lock.json"]),M=JSON.parse(raws["input-pins.json"]),Q=JSON.parse(raws["parent-inputs.json"]),I=JSON.parse(raws["source-index.json"]),plan=JSON.parse(raws["plan.json"]),oldPlan=JSON.parse(raws["original/plan.json"]),manifest=JSON.parse(raws["manifest.json"]),W=JSON.parse(raws["workflow.yml"]),OW=JSON.parse(raws["original/workflow.yml"]);
function fn(raw,name){const at=raw.indexOf("\ndef "+name+"(");N(at>=0,"whole Python function present "+name);const end=raw.indexOf("\ndef ",at+1);return raw.slice(at,end<0?raw.length:end);}
function has(raw,text,label){N(raw.includes(text),label);}
for(const name of ["need","pin","encode","unique","document","read","write","module","scoped_calls","write_report_parts","fact","emitted"])N(fn(C,name)===fn(raws["original/compose.py"],name),"complete original composer helper "+name);
N(fn(P,"partition")===fn(raws["original/partition.py"],"partition"),"whole original partition function unchanged");
for(const name of ["need","pin","read","module","physical","check_parent_sources"])N(fn(A,name)===fn(raws["original/prepare.py"],name),"complete original preparation helper "+name);
for(const name of ["identity","unique","decode","physical","read","write","context"])N(fn(V,name)===fn(raws["original/verify.py"],name),"complete original preflight helper "+name);
const exportOld=fn(raws["original/verify.py"],"export").split("heptatorch.main3884-call-forwarders.").join("heptatorch.main3908.dptr-inline.").split("COMPLETE_MAIN3908_").join("COMPLETE_MAIN3908_DPTR_INLINE_");
N(fn(V,"export")===exportOld,"entire original bounded export algorithm unchanged except schema labels");
N(same(L.source,input.source)&&same(L.parent,input.parent)&&L.functions===3908&&L.units===64&&L.actual_native_image===null&&L.qualification==="HOLD","complete distinct source-lock scope");
N(same(I.source,input.source)&&same(I.parent_source,input.parent)&&I.functions===3908&&I.units===64&&I.actual_native_image===null&&I.qualification==="HOLD","whole source index scope");
const pnames=Object.keys(input.complete_source_package).sort(lex),lnames=[...Object.keys(L.files),"source-lock.json"].sort(lex);
N(pnames.length===87&&same(pnames,lnames),"all87 exact complete production source files");
for(const n of Object.keys(L.files))N(same(L.files[n],id(input.complete_source_package[n])),"whole source-lock identity "+n);
for(const[k,file]of [["MODEL","model.json"],["CURRENT_PLAN","complete-plan.json"],["CURRENT_FACTS","facts.json"],["SOURCE_INDEX","source-index.json"],["PARENT_FACTS","parent-facts.json"],["PARENT_PLAN","parent-plan.json"]]){
 const p=input.complete_source_package[file];has(C,k+" = dict(bytes="+p.bytes+', sha256="'+p.sha256+'")',"literal complete composer pin "+k);
}
has(A,"COMPOSER = dict(bytes="+input.complete_files["compose.py"].bytes+', sha256="'+input.complete_files["compose.py"].sha256+'")',"preparer authenticates entire actual composer before import");
has(A,"PARENT_INPUTS = dict(bytes="+input.complete_files["parent-inputs.json"].bytes+', sha256="'+input.complete_files["parent-inputs.json"].sha256+'")',"whole parent input manifest pin");
N(Q.fixed_ref===input.fixed_parent_ref&&Q.namespace==="tools/current_runtime/main3884_call_forwarders_source_v1"&&Q.preparer_path===Q.namespace+"/prepare.py"&&Object.keys(Q.files).length===207,"fixed207 complete original parent/ancestor paths");
N(same(Q.preparer,id(input.complete_files["original/prepare.py"]))&&same(Q.source,input.parent),"whole original parent preparer identity");
N(M.complete_inputs===294&&Object.keys(M.inputs).length===294&&M.input_bytes===144788780&&M.input_bytes===Object.values(M.inputs).reduce((n,p)=>n+p.bytes,0)&&M.Python_source_count===26,"complete actual candidate plus parent input census");
for(const[n,p]of Object.entries(Q.files))N(same(M.inputs[n],p),"complete original parent custody pin "+n);
for(const[n,p]of Object.entries(input.complete_source_package))N(same(M.inputs[input.source_namespace+"/"+n],id(p)),"complete candidate custody pin "+n);
N(same(M.source,input.source)&&same(M.parent,input.parent)&&M.source_namespace===input.source_namespace&&M.original_parent_inputs===207&&M.original_parent_external_calls===32732&&M.old_global_prediction_accepted===true,"new source with exact prior3908 boundary");
N(same(M.limits,{single_report_bytes:8388608,total_report_bytes:33554432,part_bytes:900000,chunk_characters:16384,total_encoded_characters:16777216}),"all original source export numeric limits unchanged");
has(V,"MANIFEST_PIN = "+JSON.stringify(id(input.complete_files["input-pins.json"])),"exact preflight controller manifest pin");
has(P,'len(PLAN_RAW) == '+input.complete_files["plan.json"].bytes+' and build.sha(PLAN_RAW) == "'+input.complete_files["plan.json"].sha256+'"',"entire current partition plan pin");
has(P,"external_calls == 31671 and original_global_prediction_accepted","complete new external call census");
has(P,"original_global_prediction_accepted = external_calls < 32768","original strict global boundary");
N(same(plan.source,input.source)&&same(plan.parent_source,input.parent)&&plan.predicted_external_call_sites===31671&&plan.total_call_sites===43583&&plan.units_planned===64&&plan.global_exports===3919&&plan.total_native_defined_functions===3936,"whole complete current plan metrics");
N(same(plan.manifest,manifest)&&plan.manifest_raw===raws["manifest.json"]&&same(plan.manifest_identity,U.identity(raws["manifest.json"])),"entire manifest value and canonical raw bytes");
N(same(plan.unchanged_original_builder_limits,oldPlan.unchanged_original_builder_limits)&&same(plan.unchanged_original_packing_limits,oldPlan.unchanged_original_packing_limits),"all original builder and packing limits unchanged");
const changed=[],positions=new Map(plan.whole_original_topological_function_order.map((n,i)=>[n,i]));
N(positions.size===3908&&plan.complete_grouping.complete_groups.length===62&&plan.complete_grouping.local_clones_used===false,"complete original group population without clones");
for(let j=0;j<64;j++){
 const p=plan.unit_roster[j],o=oldPlan.unit_roster[j],pin=input.complete_source_package[p.path];
 N(p.name===o.name&&p.path===o.path&&same(p.source,id(pin)),"entire unit identity and original path "+j);
 N(same([...p.complete_defined_function_order].sort(lex),[...o.complete_defined_function_order].sort(lex)),"entire original group member set "+j);
 N(p.functions===o.functions&&p.signatures<=256&&p.blocks<=2560&&p.instructions<=8192&&p.source.bytes<=1048576,"all exact original hard source unit limits "+j);
 if(j>0&&j<63){N(p.functions<=65&&p.blocks<=1000&&p.instructions<=3600,"all unchanged packing limits "+j);const group=plan.complete_grouping.complete_groups[j-1];N(same(group,p.complete_defined_function_order)&&same(group,[...group].sort((a,b)=>positions.get(a)-positions.get(b))),"unchanged exact original group ordering predicate "+j);}
 if(!same(p.source,o.source))changed.push(j);else N(same(p,o),"whole original unchanged unit row "+j);
}
N(changed.length===23&&64-changed.length===41,"all23 changed and41 unchanged complete units");
N(plan.complete_packing_order_adjustment.unit==="main_callforward_3908_v1_26"&&plan.complete_packing_order_adjustment.changed_group_membership===false,"exact whole-body order correction only");
N(same(plan.unit_roster[0],oldPlan.unit_roster[0])&&same(plan.unit_roster[63],oldPlan.unit_roster[63])&&Object.keys(plan.unit_roster[63].imports).length===21,"whole original RNG and21-import Owner interfaces");
for(const text of ['template == model["complete_dptr_source"].encode("ascii")','len(template_instructions) == 11','substitution == item["complete_substitution"]','translated == item["after"].encode("ascii")','coordinate == literal == before_body','header + b"".join(coordinate_bodies) == header + b"".join(literal_bodies) == old','S.check_function(name, raw)','highest <= 2047','facts == current_facts["core"]','rebuilt == current_facts and encode(rebuilt) == inputs["facts.json"]','raw == inputs[row["path"]] and pin(raw) == row["source"]','changed_units == 23 and len(unit_bindings) == 64','b"".join(source_parts) == current and offset == len(current)'])has(C,text,"complete Python composition invariant: "+text);
has(C,'len(aliases) == 24 and all(after["definitions"][n] == before["definitions"][n] for n in aliases)',"all original local wrappers remain byte-identical");
has(C,'after["definitions"]["dptr"] == template and after["definitions"]["getw"] == before["definitions"]["getw"]',"dptr/getw full-body preservation");
for(const text of ['parent_report["status"] == "PASS_COMPLETE3908_CPYTHON_SOURCE_AND64_CHECK_ONLY"','parent_report["source_external_calls"] == 32732','parent_report["strict_global_prediction_accepted"] is True','source_report["status"] == "PASS_COMPLETE3908_DPTR_INLINE_SOURCE_ONLY"','partition_report["predicted_external_source_call_sites"] == 31671','P.build.main(build_argv)','actual == inputs[row["path"]]','actual == read(independent_output / (row["name"] + ".hepta"))','check_parent_sources(parent_capture)'])has(A,text,"complete preparation interface: "+text);
N(A.includes('status="PASS_COMPLETE3908_DPTR_INLINE_CPYTHON_SOURCE_AND64_CHECK_ONLY"')&&V.includes('preparation["status"] == "PASS_COMPLETE3908_DPTR_INLINE_CPYTHON_SOURCE_AND64_CHECK_ONLY"'),"producer and consumer exact final status");
for(const text of ['parent["status"] == "PASS_COMPLETE3908_CPYTHON_SOURCE_AND64_CHECK_ONLY"','parent["source_external_calls"] == manifest["original_parent_external_calls"] == 32732','historical["source_external_call_prediction"] == 40265','historical["original_global_prediction_accepted"] is False','sum(len(row["complete_edits"]) for row in admission["complete_body_edits"])','composition["complete_candidate_units"] == admission["complete_candidate_unit_bindings"]','composition["complete_packing_order_adjustment"] == admission["complete_packing_order_adjustment"]','frozen == emitted == independent','bytes(assembled) == raws[name]'])has(V,text,"complete actual preflight after interface: "+text);
N(same(W.permissions,OW.permissions)&&W.jobs.source_preflight["runs-on"]===OW.jobs.source_preflight["runs-on"]&&W.jobs.source_preflight["timeout-minutes"]===30,"unchanged read-only workflow runner and budget");
const steps=W.jobs.source_preflight.steps,oldSteps=OW.jobs.source_preflight.steps;
N(steps.length===7&&same(W.on.push.branches,OW.on.push.branches)&&same(W.on.push.paths,[input.source_namespace+"/**",input.preflight_namespace+"/**",input.workflow_path]),"only independent namespace/workflow triggers");
N(steps[0].uses===oldSteps[0].uses&&steps[0].with["persist-credentials"]===false&&steps[0].with.ref===dollar+"{{ github.sha }}","fixed original checkout action and current exact source");
const sparse=steps[0].with["sparse-checkout"].split("\n").map(x=>x.slice(1));
N(same(sparse,[...Object.keys(M.inputs),input.preflight_namespace+"/input-pins.json",input.preflight_namespace+"/verify.py"].sort(lex)),"all296 exact complete checkout paths");
const pinLine=steps[1].run.split("\n").find(x=>x.startsWith("expected = "));
N(pinLine&&same(JSON.parse(pinLine.slice(11)),{[input.preflight_namespace+"/verify.py"]:id(input.complete_files["verify.py"]),[input.preflight_namespace+"/input-pins.json"]:id(input.complete_files["input-pins.json"])}),"workflow binds complete current controller and manifest");
for(let j=1;j<=4;j++)N(steps[j].shell==="bash"&&steps[j].run.includes("set -euo pipefail\nulimit -s 8192\npython3.12 -I -S -B"),"original shell, stack and isolated Python "+j);
has(steps[2].run,input.source_namespace+'/prepare.py --producer-root "$GITHUB_WORKSPACE" --output "$RUNNER_TEMP/hia-main3908-dptr-inline-source-preflight/prepared"',"exact original prepare CLI");
for(const[j,phase]of [[1,"before"],[3,"after"],[4,"export"]])has(steps[j].run,input.preflight_namespace+'/verify.py --phase '+phase+' --output "$RUNNER_TEMP/hia-main3908-dptr-inline-source-preflight"',"exact preflight CLI "+phase);
N(steps[4].if===oldSteps[4].if&&steps[5].if===oldSteps[5].if&&steps[5].uses===oldSteps[5].uses&&steps[5].with["include-hidden-files"]===true&&steps[5].with["if-no-files-found"]==="error"&&steps[5].with["retention-days"]===30&&steps[5].with["compression-level"]===6,"complete original always-export and failure artifact preservation");
N(steps[5].with.path===dollar+"{{ runner.temp }}/hia-main3908-dptr-inline-source-preflight/"&&same(steps[6].env,oldSteps[6].env)&&steps[6].if===oldSteps[6].if,"complete output archive and original artifact identity interface");
N(M.actual_native_image===null&&M.native_executed===false&&M.actual_ELF_relocation_rows_received===false&&M.qualification==="HOLD"&&plan.native_linker_requirement.actual_binary_identity===null,"no inherited native image or unreceived actual qualification");
return {schema:"heptatorch.main3908.dptr-inline.complete-source-interface-review.v1",status:"PASS_SOURCE_ONLY",complete_received_inputs:received,complete_checks:checks,summary:{checks:checks.length,source_files:87,whole_input_pins:294,parent_inputs:207,workflow_steps:7,functions:3908,units:64,inline_sites:1061,changed_functions:642,source_calls:43583,external_calls:31671,strict_margin:1096,actual_Python_executed:false,actual_native_executed:false},scope:"Complete frozen source/interface and whole metadata review only. Original CPython compile/source-check, actual compiler/linker, ELF/stack and original48x2 behavior remain pending.",qualification:"HOLD"};
}