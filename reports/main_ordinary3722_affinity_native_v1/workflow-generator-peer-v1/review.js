function reviewMain3722NativeWorkflowGenerator(i,U){
"use strict";
const rows=[],canonical=x=>Array.isArray(x)?"["+x.map(canonical).join(",")+"]":x&&typeof x==="object"?"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}":JSON.stringify(x);
function ck(label,ok,evidence){const r={ordinal:rows.length,label,pass:ok===true,evidence};rows.push(r);if(!r.pass)throw Error(JSON.stringify(r));}
function eq(label,a,b){ck(label,canonical(a)===canonical(b),{actual:a,expected:b});}
const g=i.generator,w=JSON.parse(i.original_workflow),c=JSON.parse(i.original_contract),s=w.jobs.native.steps,f=JSON.parse(i.correction);
eq("complete final generator",U.identity(g),{bytes:7361,sha256:"c43135e94f4f087fa5d981b4ba7058c83a93c670cedf16be29a8f4ffbdf11732"});
eq("complete original workflow",U.identity(i.original_workflow),{bytes:49874,sha256:"14207576794a99f96559c6c2aa1d95f27a57bb8be4ecbe1019870bae8e691b84"});
eq("complete original contract",U.identity(i.original_contract),{bytes:65024,sha256:"de5c371292fa3daaa8b9184cf3b2ff2bb83679002f162ca01f3c3b1faa0bce47"});
ck("one corrected expression",g.split(f.after).length===2&&g.split(f.before).length===1,f);
const old=g.replace(f.after,f.before);eq("complete earlier generator restored",U.identity(old),f.original);ck("complete forward correction",old.replace(f.before,f.after)===g,f.derived);
eq("correction before output or dispatch",[f.generator_invoked_before_correction,f.workflow_generated,f.workflow_dispatched],[false,false,false]);
eq("original 13 steps",s.length,13);
eq("fixed base commit",c.baseline_commit,"6c31c2b753f923276a2e9138709f6cb3974bcfda");
eq("fixed Hepta commit",c.upstream_commit,"f33d8da316de8fdf27b504371f1a5310997ff548");
eq("original complete native limits",c.limits,{source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64,link_bytes:33554432,image_bytes:16777216,stack_path_bytes:8384512,stack_bytes:8388608,stack_reserve_bytes:4096});
eq("distinct original source linker budget",c.source_partition_limits.link_bytes,8388608);
eq("original 120/1800/600 timeouts",[c.native_tool_timeout_seconds,c.outer_phase_timeout_seconds,c.original_toolchain_phase_timeout_seconds],[120,1800,600]);
const preserved=["base_inputs","baseline_commit","upstream_commit","compiler","linker","limits","source_partition_limits","native_tool_timeout_seconds","outer_phase_timeout_seconds","original_toolchain_phase_timeout_seconds"];
ck("whole preserved-field list and equality",g.includes(JSON.stringify(preserved))&&g.includes('need(same(contract[key],oldContract[key])'),preserved);
for(const x of [
'contract.functions===3722&&contract.candidate.bytes===11977298',
'contract.candidate.sha256==="ebefba25924a7b1e169ff2e83b5d22778a869b2ee9fe19751ce658691095a0be"',
'Number.isInteger(contract.units)&&contract.units>=3&&contract.units<=64',
'contract.cold_builds===2&&contract.expected_application_compiler_linker_children===2*(contract.units+1)',
'contract.source_call_prediction.external_calls<32768',
'contract.source_call_prediction.linker_original_relocation_limit===32768',
'contract.source_call_prediction.actual_ELF_rows_received===false',
'same(contract.Owner_source,contract.original_Owner_source)',
'contract.Owner_source.bytes===19708',
'contract.Owner_source.sha256==="eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"'
])ck("source and count gate: "+x,g.includes(x),x);
eq("original Owner pin",c.original_Owner_source,{bytes:19708,sha256:"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"});
for(const n of [0,1,2]){eq("pinned checkout "+n,s[n].uses,"actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803");eq("no persisted credential "+n,s[n].with["persist-credentials"],false);}
eq("fixed base checkout",s[1].with.ref,c.baseline_commit);eq("fixed Hepta checkout",s[2].with.ref,c.upstream_commit);
ck("whole toolchain checkouts required unchanged",g.includes("same(steps[1],oldSteps[1])&&same(steps[2],oldSteps[2])"),null);
const table=/^expected = (\{[^\n]*\})\n/m.exec(s[3].run);ck("complete original source table",!!table,null);eq("original table population",Object.keys(JSON.parse(table[1])).length,112);
for(const x of [
'Object.entries(contract.repository_inputs)',
'Object.hasOwn(localFiles,name)&&same(identity(localFiles[name]),id)',
'need(!Object.hasOwn(expected,path),"unique source inventory path")',
'expected[namespace+"/contract.json"]=pin;',
'Number.isSafeInteger(id.bytes)&&id.bytes>=0',
'[...new Set([...Object.keys(sorted),workflowPath])]',
'preflight.replace(newTable,m[0]).replace(newStatus,oldStatus)===before'
])ck("whole preflight derivation: "+x,g.includes(x),x);
for(const x of ['path.resolve(strict=True) != path','opened = os.fstat(stream.fileno())','closed = os.fstat(stream.fileno())','if any(value != states[0] for value in states[1:]) or len(raw) != before.st_size:','{"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()} != wanted','compile(raw, str(path), "exec", dont_inherit=True, optimize=0)'])ck("original preflight retained: "+x,s[3].run.includes(x),x);
eq("original workflow envelope",{permissions:w.permissions,os:w.jobs.native["runs-on"],timeout:w.jobs.native["timeout-minutes"],cancel:w.concurrency["cancel-in-progress"]},{permissions:{contents:"read"},os:"ubuntu-24.04",timeout:360,cancel:false});
for(const x of ['same(workflow.permissions,original.permissions)','workflow.concurrency["cancel-in-progress"]===false','workflow.jobs.native["runs-on"]===original.jobs.native["runs-on"]','workflow.jobs.native["timeout-minutes"]===original.jobs.native["timeout-minutes"]','workflow.jobs.native["timeout-minutes"]===360'])ck("envelope guard: "+x,g.includes(x),x);
for(const n of [4,5,6,7,8,9,10]){ck("original shell/Python/stack "+n,s[n].run.startsWith("set -euo pipefail\nulimit -s 8192\npython3.12 -I -S -B "),U.identity(s[n].run));ck("step-local temp environment "+n,Object.values(s[n].env).every(x=>x.startsWith("${{ runner.temp }}/")),s[n].env);}
eq("original normal phases",s.slice(4,9).map(x=>/--phase ([a-z0-9]+)/.exec(x.run)[1]),["source","toolchain","linker32","linker16","cold"]);
for(const n of [9,10,11,12])eq("always evidence step "+n,s[n].if,"always()");
ck("generator retains always guards",g.includes('for(const i of [9,10,11,12])need(steps[i].if==="always()"'),null);
ck("no ignored failures",!g.includes("continue-on-error")&&!s.some(x=>Object.hasOwn(x,"continue-on-error")),null);
eq("original upload action",s[11].uses,"actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02");
eq("complete artifact policy",{none:s[11].with["if-no-files-found"],hidden:s[11].with["include-hidden-files"],days:s[11].with["retention-days"],compression:s[11].with["compression-level"]},{none:"error",hidden:true,days:30,compression:6});
ck("original archive CLI complete contract pin",s[10].run.includes("--contract-sha256 "+U.identity(i.original_contract).sha256)&&s[10].run.includes("--base ")&&s[10].run.includes("--root ")&&s[10].run.includes("--output "),U.identity(s[10].run));
ck("one new archive contract pin",g.includes('steps[10].run.split(oldPin).length===2')&&g.includes('steps[10].run=steps[10].run.replace(oldPin,pin.sha256)'),null);
for(const x of ["artifact-id","artifact-digest","artifact-url"])ck("official artifact field: "+x,Object.values(s[12].env).some(v=>v.includes("steps.evidence.outputs."+x)),x);
ck("official identity logic only replaces marker",g.includes("steps[12].run=steps[12].run.replace(oldArtifactStatus,newArtifactStatus)"),null);
for(const x of ['actual_workflow_dispatched:false','native_executed:false','Torch_executed:false','qualification:"HOLD"'])ck("limited source claim: "+x,g.includes(x),x);
eq("existing updated controller review",i.controller_report.checks,205);eq("existing archive review",i.archive_report.checks,120);
return {schema:"heptatorch.main3722.native-workflow-generator.limited-source-peer.v1",status:"PASS_SOURCE_INTERFACES_ONLY_LEGAL_PARTITION_PENDING",checks:rows.length,complete_checks:rows,complete_inputs:Object.fromEntries(Object.entries(i).map(([k,v])=>[k,U.identity(typeof v==="string"?v:JSON.stringify(v,null,2)+"\n")])),original_complete_step_identities:s.map((x,n)=>({ordinal:n,name:x.name,identity:U.identity(JSON.stringify(x,null,2)+"\n")})),all_original_budget_fields_preserved:true,original_Owner_bytes:19708,original_Owner_import_validation_inherited_from_source_review_not_reexecuted:true,actual_generator_invoked:false,actual_current_contract_available:false,actual_legal_partition_available:false,workflow_generated:false,workflow_dispatched:false,Python_executed:false,native_executed:false,Torch_executed:false,actual_process_counts:null,archive_risk:{oversized_JSON:"separate complete120-check ordered-parts revision",encoded_total:"original4MiB bound still refuses actual excess",actual_sizes:null},no_confirmed_source_interface_blocker:true,pending:["legal final frozen partition and actual contract","complete final source/plan/manifest pins","actual generator invocation and exact output review","original Python source gate and native cold builds","complete actual attempted archive"],qualification:"HOLD"};
}