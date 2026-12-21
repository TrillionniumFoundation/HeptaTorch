function reviewImportsQuoteDelta(U,input,raws){
const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),checks=[],need=(v,s)=>{if(!v)throw Error(s);checks.push(s);},J=k=>JSON.parse(raws[k]);
for(const[k,p]of Object.entries(input.sources))need(eq(id(U.identity(raws[k])),id(p)),"whole "+k);
const before=J("prior_roster"),after=J("roster"),oldInput=J("prior_input"),newInput=J("input"),proof=J("proof"),base=J("baseline"),fresh=J("fresh");
need(base.check_count===319&&base.status==="PASS_FINITE_SOURCE_AFTER_EXPLICIT_SELECTOR_FIX","bind completed319 SOURCE");
need(fresh.complete_original_return_utf8===raws.baseline&&fresh.captured_before_comparison,"bind entire previously frozen fresh return");
need(before.rows.length===24&&after.rows.length===24,"all24 production paths");
const changed=[];
for(const r of after.rows){const old=before.rows.find(x=>x.path===r.path);need(!!old,"same path "+r.path);if(!eq(id(old.after),id(r.after)))changed.push(r.path);}
need(eq(changed,[input.workflow_path]),"23 bodies unchanged; workflow only");
for(const[k,p]of Object.entries(oldInput.sources))need(eq(newInput.sources[k],p),"prior input unchanged "+k);
need(Object.keys(newInput.sources).length===Object.keys(oldInput.sources).length+1&&eq(id(newInput.sources.shell_quote_patch),id(input.sources.proof)),"one new fixed quote proof");
const line=proof.whole_unique_before_context,n=line+"\n",old=raws.prior_workflow,now=raws.workflow,at=old.indexOf(n)+line.length;
need(old.split(n).length===2,"single actual missing quote");
need(old.slice(0,at)+'"'+old.slice(at)===now,"entire workflow one quote forward");
need(now.slice(0,at)+now.slice(at+1)===old,"entire workflow exact inverse");
need(proof.edit.before===""&&proof.edit.after==='"',"one quote edit");
need(proof.complete_step_before.slice(0,proof.edit.offset)+'"'+proof.complete_step_before.slice(proof.edit.offset)===proof.complete_step_after,"complete original126 step exact inverse");
need(proof.unchanged_previous_assignment===line+'"'&&old.includes(proof.unchanged_previous_assignment+"\n"),"same complete getter already correctly quoted in previous step");
const steps=t=>{let j=null,r={};for(const l of t.split("\n")){const m=/^  (source|native|source_receipts|source_admission):$/.exec(l);if(m){j=m[1];r[j]=[];}if(j&&/^      - /.test(l))r[j].push(l);}return r;},oldSteps=steps(old),newSteps=steps(now);
need(eq(oldSteps,newSteps),"unchanged full job/step order");
const counts=Object.fromEntries(Object.entries(newSteps).map(([k,v])=>[k,v.length]));
need(eq(counts,{source:3,native:43,source_receipts:5,source_admission:5}),"actual3/43/5/5 steps");
need(newInput.sources.regression_controls.blob_sha==="cd264107fa1a3889cf285f71e311126ab869b3de"&&now.includes(newInput.sources.regression_controls.sha256),"corrected check(args) control remains");
return{schema:"heptatorch.imports-report-peer.final-one-quote-delta.v1",status:"PASS_FINITE_SOURCE_DELTA",check_count:checks.length,checks,complete_inputs:input.sources,final_roster:input.sources.roster,prior319_not_repeated:true,whole_workflow_forward:true,whole_workflow_inverse:true,changed_paths:changed,unchanged_bodies:23,actual_step_counts:counts,complete_original126_step_before:proof.complete_step_before,complete_original126_step_after:proof.complete_step_after,baseline_input_counts:base.new_input_counts,existing3991:base.existing3991,old_AST_failure_preserved:base.historical_blocker,actual_CPython:false,actual_Bash:false,actual_native:false,actual_Torch:false,refs_written:0};
}
