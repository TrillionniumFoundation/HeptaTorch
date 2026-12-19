function correctBoolReceiptStepEnvironment(input,identity){
 const checks=[];function check(label,ok,evidence){checks.push({label,ok:ok===true,...(evidence===undefined?{}:{evidence})});if(!ok)throw Error(label);}
 function canon(v){return v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(canon).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";}
 const same=(a,b)=>canon(a)===canon(b),old=input.original_workflow;
 check("exact published original workflow",same(identity(old),{bytes:5828,sha256:"67899418f3e3d867eeb6058db438df6b8adbd8b2e1998b9e14ddfbd539be9cbe"}));
 check("exact published original blob",input.original_workflow_blob==="4671fb0fb0588c037e9b2a9206eb2d1f4d115b90");
 const run=JSON.parse(input.complete_official.run),jobs=JSON.parse(input.complete_official.jobs),cr=JSON.parse(input.complete_official.checks),arts=JSON.parse(input.complete_official.artifacts);
 check("original actual failure fixed tuple",run.id===50425491670&&run.head_sha==="1275d5e9495b410dc03ced98a0719c243e9269bb"&&run.run_attempt===1&&run.status==="completed"&&run.conclusion==="failure");
 check("no original jobs created",jobs.total_count===0&&jobs.jobs.length===0);
 check("no original check runs exposed",cr.total_count===0&&cr.check_runs.length===0);
 check("no original artifacts",arts.total_count===0&&arts.artifacts.length===0);
 check("no false annotation claim",input.annotation_limit.official_annotation_text_received===false&&input.annotation_limit.check_suite_endpoint_supported_by_connector===false);
 check("full official contexts document",same(identity(input.complete_contexts_document),input.contexts_source.identity));
 check("contexts immutable source blob",input.contexts_source.blob==="0721e2f445919a3cfa87743a9d8cc1dd67099645");
 const lines=input.complete_contexts_document.split("\n");
 const jobRow=lines.filter(s=>s.startsWith("| `jobs.<job_id>.env` |"));
 const stepRow=lines.filter(s=>s.startsWith("| `jobs.<job_id>.steps.env` |"));
 check("one official job-env and step-env table row",jobRow.length===1&&stepRow.length===1);
 check("runner unavailable in job env",!jobRow[0].includes("runner"));
 check("runner available in step env",stepRow[0].includes("runner"));
 const oldObj=JSON.parse(old),env=oldObj.jobs.receive.env;
 check("exact two original job variables",same(env,{BOOL_RECEIPT_ROOT:"${{ runner.temp }}/hia-bool25-original-receipt",BOOL_RECEIPT_CACHE:"${{ runner.temp }}/hia-bool25-original-receipt-cache"}));
 check("original four steps",oldObj.jobs.receive.steps.length===4);
 const edits=[
 {label:"remove unsupported job-level runner context",before:'      "env": {\n        "BOOL_RECEIPT_ROOT": "${{ runner.temp }}/hia-bool25-original-receipt",\n        "BOOL_RECEIPT_CACHE": "${{ runner.temp }}/hia-bool25-original-receipt-cache"\n      },\n',after:""},
 {label:"set identical variables on source run step",before:'          "id": "source",\n',after:'          "id": "source",\n          "env": {\n            "BOOL_RECEIPT_ROOT": "${{ runner.temp }}/hia-bool25-original-receipt",\n            "BOOL_RECEIPT_CACHE": "${{ runner.temp }}/hia-bool25-original-receipt-cache"\n          },\n'},
 {label:"set identical variables on archive run step",before:'            "GH_TOKEN": "${{ secrets.GITHUB_TOKEN }}"\n',after:'            "GH_TOKEN": "${{ secrets.GITHUB_TOKEN }}",\n            "BOOL_RECEIPT_ROOT": "${{ runner.temp }}/hia-bool25-original-receipt",\n            "BOOL_RECEIPT_CACHE": "${{ runner.temp }}/hia-bool25-original-receipt-cache"\n'}
 ];
 let raw=old;const ledger=[];
 for(const e of edits){
  check(e.label+" unique whole-source input",raw.split(e.before).length===2);
  const at=raw.indexOf(e.before),beforeSource=raw;raw=raw.slice(0,at)+e.after+raw.slice(at+e.before.length);
  check(e.label+" coordinate inverse",raw.slice(0,at)+e.before+raw.slice(at+e.after.length)===beforeSource);
  if(e.after)check(e.label+" global inverse",raw.split(e.after).length===2&&raw.replace(e.after,e.before)===beforeSource);
  ledger.push({...e,at,before_source:identity(beforeSource),after_source:identity(raw),coordinate_inverse:true,global_inverse:e.after?true:"empty-deletion inverse uses exact coordinate"});
 }
 const current=JSON.parse(raw),a=oldObj.jobs.receive,b=current.jobs.receive;
 check("job env absent",!("env" in b));
 check("source variables identical",same(b.steps[1].env,env));
 check("receiver variables identical",Object.keys(env).every(k=>b.steps[2].env[k]===env[k]));
 check("secret expression original",b.steps[2].env.GH_TOKEN===a.steps[2].env.GH_TOKEN);
 check("four steps preserved",b.steps.length===4);
 for(let i=0;i<4;i++){
  const x={...a.steps[i]},y={...b.steps[i]};delete x.env;delete y.env;
  check("complete original step excluding explicit env migration "+i,same(x,y));
  if(a.steps[i].run)check("entire original script exact "+i,a.steps[i].run===b.steps[i].run);
 }
 const x={...a},y={...b};delete x.steps;delete x.env;delete y.steps;
 check("complete original other job options",same(x,y));
 const oo={...oldObj},nn={...current};delete oo.jobs;delete nn.jobs;
 check("complete original workflow remaining top level",same(oo,nn));
 const restored=JSON.parse(JSON.stringify(current));delete restored.jobs.receive.steps[1].env;restored.jobs.receive.steps[2].env={...a.steps[2].env};
 restored.jobs.receive=Object.fromEntries(Object.entries(restored.jobs.receive).flatMap(([k,v])=>k==="steps"?[["env",env],[k,v]]:[[k,v]]));
 check("full structured inverse to complete original raw",JSON.stringify(restored,null,2)+"\n"===old);
 let inv=raw;for(const e of [...ledger].reverse()){check(e.label+" reverse expected span",inv.slice(e.at,e.at+e.after.length)===e.after);inv=inv.slice(0,e.at)+e.before+inv.slice(e.at+e.after.length);}
 check("whole coordinate inverse",inv===old);
 check("source-lock raw original",same(identity(input.original_source_lock),{bytes:1944,sha256:"05bade9ef0973bd494867c32d214a1e963d1f6d5e852cd084465b16aa3858ec6"}));
 check("eleven production files unchanged by scope",input.original_unmodified_production.length===11);
 check("readonly permissions unchanged",same(current.permissions,{contents:"read",actions:"read"}));
 check("same30minute budget",b["timeout-minutes"]===30);
 check("sameubuntu24.04",b["runs-on"]==="ubuntu-24.04");
 check("always complete failure artifact unchanged",same(a.steps[3],b.steps[3])&&b.steps[3].if==="always()");
 const contextExpressions=[];function visit(v,p){if(typeof v==="string"){for(const match of v.matchAll(/\$\{\{([\s\S]*?)\}\}/g))contextExpressions.push({path:p,expression:match[1].trim()});}else if(v&&typeof v==="object")for(const [k,w]of Object.entries(v))visit(w,p.concat(k));}visit(current,[]);
 check("no runner expression at job env scope",contextExpressions.filter(x=>x.expression.startsWith("runner.")).every(x=>x.path[0]==="jobs"&&x.path[2]==="steps"));
 return{schema:"heptatorch.bool25.original-receipt.step-env-correction.v1",status:"PASS_MINIMAL_WORKFLOW_SOURCE_CORRECTION_ONLY",original:identity(old),candidate:identity(raw),workflow_path:run.path,complete_workflow:raw,complete_edits:ledger,complete_context_rows:{job:jobRow[0],step:stepRow[0]},checks,check_count:checks.length,original_official_failure:run,official_raw_identities:Object.fromEntries(Object.entries(input.complete_official).map(([k,v])=>[k,identity(v)])),context_expressions:contextExpressions,unmodified_production:input.original_unmodified_production,original_failure_preserved:true,new_workflow_executed:false,receiver_executed:false,native_executed:false,Torch_executed:false,official_validation_annotation_received:false,qualification:"HOLD"};
}
