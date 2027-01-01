function checkPrepared(input,H){
 const need=(v,m)=>{if(!v)throw Error(m)},same=(a,b,m)=>need(JSON.stringify(a)===JSON.stringify(b),m);
 const P="tools/current_runtime/adagrad_state_bind_alpha_ci_v1",V6="tools/current_runtime/adam_lowp96c6_native65_machine64_v1";
 const oldTemplate=JSON.parse(input.oldTemplate),newTemplate=JSON.parse(input.newTemplate),workflow=JSON.parse(input.workflow),manifest=JSON.parse(input.manifest),oldManifest=JSON.parse(input.oldManifest),trigger=JSON.parse(input.trigger),relation=JSON.parse(input.own["frozen/COMPLETE_ALPHA_RELATION.json"]);
 let checks=0;const check=(v,m)=>{need(v,m);checks++};
 check(manifest.file_count===139&&manifest.files.length===139,"complete139 inputs");
 check(new Set(manifest.files.map(x=>x.path)).size===139,"unique139 paths");
 const ownRows=manifest.files.filter(x=>x.path.startsWith(P+"/"));
 check(ownRows.length===11&&Object.keys(input.own).length===11,"all11 complete own inputs");
 for(const r of ownRows){const raw=input.own[r.path.slice(P.length+1)];check(typeof raw==="string","complete own body");for(const k of ["bytes","sha256","git_blob_sha"])check(H(raw)[k]===r[k],"whole input "+k);}
 const deps=manifest.files.filter(x=>x.path.startsWith(V6+"/")),prior=oldManifest.files.filter(x=>x.path.startsWith(V6+"/"));
 check(deps.length===128&&prior.length===128,"all128 frozen v6 dependencies");
 same([...deps].sort((a,b)=>a.path.localeCompare(b.path)),[...prior].sort((a,b)=>a.path.localeCompare(b.path)),"all original dependencies byte identities unchanged");checks++;
 for(const r of deps){const known=input.v6Rows.find(x=>x.install_target===r.path);check(Boolean(known),"original installed v6 role");for(const k of ["bytes","sha256","git_blob_sha"])check(known[k]===r[k],"exact prior dependency "+k);}
 check(deps.filter(x=>/\/part-\d{4}\.json$/.test(x.path)).length===123,"complete123 parts");
 const oldJob=oldTemplate.jobs.alpha,newJob=newTemplate.jobs.alpha;
 check(oldJob.steps.length===6&&newJob.steps.length===7,"one additive export step");
 const stripped=JSON.parse(JSON.stringify(newTemplate));const added=stripped.jobs.alpha.steps.splice(5,1)[0];
 same(stripped,oldTemplate,"all old workflow fields and every old step unchanged");checks++;
 check(added.if==="$"+"{{ always() }}"&&added["timeout-minutes"]===2,"always independently bounded export");
 check(added.run.includes("--cpu 30 --wall 45 --as-bytes 268435456")&&added.run.includes("/EMIT_RESULT_LOG.py"),"explicit independent export budget");
 const mh=H(input.manifest);
 check(input.newTemplate.split("__MANIFEST_BYTES__").join(String(mh.bytes)).split("__MANIFEST_SHA256__").join(mh.sha256)===input.workflow,"complete template final manifest binding");
 same(workflow.on,{push:{branches:["main"],paths:[P+"/TRIGGER.json"]}},"only exact one push trigger");checks++;
 same(workflow.permissions,{actions:"read",contents:"read"},"no writable Git credentials");checks++;
 check(workflow.concurrency["cancel-in-progress"]===false&&workflow.jobs.alpha["if"].includes("github.run_attempt == 1"),"once without cancellation");
 check(workflow.jobs.alpha.steps.at(-1).if==="$"+"{{ always() }}"&&workflow.jobs.alpha.steps.at(-1).with.path==="$"+"{{ env.ADAGRAD_ALPHA_ROOT }}","entire unchanged root artifact always uploaded");
 same(trigger.checkout_manifest,mh,"trigger complete manifest");same(trigger.workflow,H(input.workflow),"trigger complete workflow");checks+=2;
 check(trigger.expected_new_compiler_invocations===2&&trigger.original_failed_identities_reexecuted===false,"two new probes only");
 check(input.own["RUN_ALPHA_PROBES_CI.py"]===input.oldRunner&&input.own["CHECK_PREFLIGHT.py"]===input.oldPreflight,"original entire runner and preflight unchanged");
 const before=relation.before.text,after=relation.after.text,ob=relation.complete_before_block,nb=relation.complete_after_block;
 const occurrences=(s,q)=>s.split(q).length-1;
 for(const [side,raw]of[["before",before],["after",after]])for(const k of["bytes","sha256","git_blob_sha"])check(H(raw)[k]===relation[side][k],"whole alpha"+side+k);
 check(occurrences(before,ob)===1&&occurrences(after,nb)===1&&before.replace(ob,nb)===after&&after.replace(nb,ob)===before,"whole single block inverse");
 check(ob.replace(/\bcs\b/g,"complete_s").replace(/\bck\b/g,"complete_key")===nb,"only two local bijective names");
 check(before.split("\n")[0]===after.split("\n")[0],"complete entry header unchanged");
 for(const n of["frozen/ORIGINAL_UNIT26.hepta","frozen/ORIGINAL_ISOLATED_BIND.hepta"]){
   const old=input.own[n];check(occurrences(old,before)===1,"entire original refused body");
   const next=old.replace(before,after);check(occurrences(next,after)===1&&next.replace(after,before)===old,"whole unit source inverse");
 }
 const worker=input.oldRunner;
 for(const s of["timeout=120","signal.alarm(600)","4294967296",'need(len(records)==2','cgroup_snapshot(a.unit)','"whole64_or_link_executed":False','"runtime_qualification":False'])check(worker.includes(s),"unchanged exact runner bound "+s);
 const emitter=input.own["EMIT_RESULT_LOG.py"];
 for(const s of["CAP=8388608","CHUNK=24576","len(ALLOWLIST)==25","total+len(census_bytes)<=CAP",'record("TRANSPORT_END"','record("TRANSPORT_FAILURE"','"missing_roles_are_not_success":True','"stage_qualification_inherited":False',"os.O_NOFOLLOW",'source,sp=whole(Path(__file__),65536)'])check(emitter.includes(s),"explicit log boundary "+s);
 check(!emitter.includes("os.environ")&&!emitter.includes("getenv(")&&!emitter.includes("rglob(")&&!emitter.includes("subprocess"),"no environment crawl or process launch");
 const allow=emitter.match(/ALLOWLIST=\(([\s\S]*?)\n\)/);check(Boolean(allow),"literal role list");
 const names=[...allow[1].matchAll(/"([^"]+)"/g)].map(x=>x[1]);
 check(names.length===25&&new Set(names).size===25,"all25 distinct literal output roles");
 check(names.every(x=>!x.includes("..")&&!x.endsWith(".hepta")&&!x.endsWith(".zip")&&!x.includes("toolchain")),"no source/compiler/archive emission");
 return{schema:"heptatorch.adagrad.alpha-ci.cloud-static-construction-check.v1",status:"PASS_COMPLETE_STATIC_INPUT_AND_WORKFLOW_RELATIONS_ONLY",checks,files:manifest.file_count,v6_dependencies:128,v6_parts:123,own_complete_files:11,new_native_calls_predeclared:2,workflow:H(input.workflow),manifest:mh,log_allowlist:names,decoded_transport_cap:8388608,original_runner_unchanged:true,original_preflight_unchanged:true,old_workflow_fields_and_steps_unchanged:true,all_source_forward_reverse:true,Python_AST_executed:false,Bash_syntax_executed:false,original_builder_executed:false,native_compiler_executed:false,CI_job_observed:false,qualifications_unchanged:true};
}