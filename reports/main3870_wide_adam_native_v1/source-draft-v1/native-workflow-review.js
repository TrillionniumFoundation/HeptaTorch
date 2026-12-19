function reviewWide3870InactiveWorkflow(input,U){
 const id=typeof U==="function"?U:U.identity,checks=[];const need=(ok,label)=>{checks.push({label,pass:!!ok});if(!ok)throw Error(label);};
 const c=input.native.contract,w=input.workflow.workflow,old=input.workflow.complete_original;
 need(c.native_execution_enabled===false&&c.source_preflight_actual_receipt===null,"contract remains inactive before actual source receipt");
 need(w.includes("\n  native:\n    if: false\n"),"workflow explicitly inactive");
 const steps=w.split("\n      -\n").slice(1),prior=old.split("\n      -\n").slice(1);
 need(steps.length===15&&prior.length===15,"complete fifteen-step lineage");
 need(steps[1]===prior[1]&&steps[2]===prior[2],"both fixed baseline/upstream full checkout objects unchanged");
 need(c.baseline_commit==="6c31c2b753f923276a2e9138709f6cb3974bcfda"&&c.upstream_commit==="f33d8da316de8fdf27b504371f1a5310997ff548","exact baseline/upstream ancestry");
 need(w.includes("timeout-minutes: "+c.job_timeout_minutes)&&c.job_timeout_minutes===360,"unchanged job limit");
 need(!/^    env:\r?$/m.test(w),"all dynamic env kept in individual steps");
 const start=w.indexOf("          pins = "),end=w.indexOf("\n          for name, pin",start),raw=w.slice(start+"          pins = ".length,end).replace(/^          /gm,""),pins=JSON.parse(raw);
 need(Object.keys(pins).length===165&&Object.keys(c.repository_inputs).length===149&&Object.keys(input.native.files).length===16,"complete precise pin populations");
 for(const[path,pin]of Object.entries(c.repository_inputs))need(JSON.stringify(pins[path])===JSON.stringify(pin),"whole repository input "+path);
 for(const[name,source]of Object.entries(input.native.files))need(JSON.stringify(pins[c.namespace+"/"+name])===JSON.stringify(id(source)),"whole local source "+name);
 const phases=[...w.matchAll(/\/run\.py --phase ([a-z-]+) --base/g)].map(m=>m[1]);
 need(JSON.stringify(phases)===JSON.stringify(["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold","custody"]),"same real seven normal phases then custody");
 for(const step of steps.slice(3,11)){need(step.includes("python3.12 -I -S -B"),"isolated CPython in "+step.split("\n")[0]);need(step.includes('--root "$RUNNER_TEMP/hia-main3870-wide-adam"'),"same fresh current workspace root");}
 need(steps[10].includes('if: "always()"')&&steps[11].includes('if: "always()"'),"custody and full archive always retained");
 need(steps[11].includes("--contract-sha256 "+id(input.native.files["contract.json"]).sha256),"whole new archive contract CLI");
 need(steps[12].includes('continue-on-error: true')&&steps[13].includes('continue-on-error: true'),"only original upload retry may tolerate intermediate upload failure");
 need((w.match(/continue-on-error: true/g)||[]).length===2,"no compile/source/native failure suppressed");
 need(steps[13].includes("steps.upload.outcome == 'failure'")&&steps[13].includes("overwrite: true"),"one upload retry only");
 need(steps[14].includes('selected = "FIRST" if os.environ["FIRST_OUTCOME"] == "success" else "RETRY"')&&steps[14].includes('assert os.environ[selected + "_OUTCOME"] == "success"'),"final actual artifact outcome retained");
 need(input.workflow.whole_original_inverse===true,"full original workflow inverse already complete");
 let reverse=w;for(const row of [...input.workflow.complete_edits].reverse()){for(const p of [...row.after_character_offsets].reverse()){need(reverse.slice(p,p+row.after.length)===row.after,"exact complete coordinate undo "+row.name+" "+p);reverse=reverse.slice(0,p)+row.before+reverse.slice(p+row.after.length);}}
 need(reverse===old,"independent whole original reverse exact");
 return{schema:"heptatorch.wide3870.inactive-workflow.finite-source-review.v1",status:"PASS_INACTIVE_SOURCE_INTERFACES_ONLY",checks:checks.length,complete_checks:checks,workflow:id(w),source:c.candidate,source_publication:c.source_preparation_publication_commit,repository_inputs:149,local_files:16,pins:165,steps:15,normal_phases:7,fresh_linker_children:8,planned_runtime_children:128,actual_source_receipt:null,actual_native_image:null,Python_executed:false,native_executed:false,workflow_dispatched:false,original_failures_preserved:true};
}