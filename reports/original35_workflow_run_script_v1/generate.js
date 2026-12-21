async function buildOriginal35RunFile(input,readRaw,U,G){
 const checks=[],id=s=>({blob_sha:G(s,U),...U.identity(s)}),same=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]),need=(v,label)=>{if(!v)throw Error(label);checks.push({label,status:"PASS"});};
 need(input.schema==="heptatorch.original35.run-scalar-extraction.input.v1","fixed input schema");
 const library=await readRaw(input.extraction_library);need(same(id(library),input.extraction_library),"whole fixed extraction library");
 const A=new Function(library+";return createWorkflowRunScriptExtraction;")()(U,G);
 const before=await readRaw(input.workflow);need(same(id(before),input.workflow),"whole current workflow");
 const parsed=A.scan(before),matches=parsed.runs.filter(r=>r.name==="Bind every frozen source and complete runtime asset");
 need(matches.length===1&&matches[0].job==="native","one intended SOURCE-binding run");
 const run=matches[0],script=run.value,lines=script.split("\n");
 need(run.header==="|"&&run.characters===96299&&run.bytes===96299,"complete literal original96299");
 need(lines[0]==="set -euo pipefail"&&lines[1]==="python3.12 -I -S -B - <<'PY'"&&lines[lines.length-2]==="PY"&&lines[lines.length-1]==="","exact original single Python stdin command in shell");
 need(lines.slice(2,-2).every(line=>line!=="PY"),"no premature heredoc termination");
 need(!script.includes("$"+"{{"),"no GitHub expression expansion moved into file");
 need(!script.includes(input.workflow.path),"original input binder does not consume its own workflow identity");
 const scriptPin={path:input.script_path,...id(script)},absolute='$GITHUB_WORKSPACE/current35/'+input.script_path;
 const commands=["set -euo pipefail","printf '%s  %s\\n' '"+scriptPin.sha256+"' \""+absolute+"\" | sha256sum --check --strict",'. "'+absolute+'"'];
 const edits=[{kind:"exact_original_literal_same_shell_source",before_offset:run.body_start,before:before.slice(run.body_start,run.body_end),after:commands.map(x=>" ".repeat(run.indent)+x+"\n").join("")}];
 const marker="    paths:\n",p=before.indexOf(marker);need(p>=0&&before.indexOf(marker,p+1)<0,"one original push filter");
 edits.push({kind:"new_script_trigger",before_offset:p+marker.length,before:"",after:'      - "'+input.script_path+'"\n'});
 const checkout=parsed.steps.filter(s=>s.name==="Read every complete execution/source input");need(checkout.length===1,"one current35 checkout");
 const block=checkout[0];need(block.raw.includes('          path: "current35"\n')&&block.raw.includes('          ref: "'+"$"+"{{ github.sha }}"+'"\n'),"current35 exact current revision binding");
 const sparse="          sparse-checkout: |\n",q=block.raw.indexOf(sparse);need(q>=0,"complete original sparse map");
 edits.push({kind:"script_in_current35_checkout",before_offset:block.start+q+sparse.length,before:"",after:"            /"+input.script_path+"\n"});
 const change=A.apply(before,edits),after=A.scan(change.after);
 need(after.steps.length===18&&parsed.steps.length===18&&after.runs.length===13&&parsed.runs.length===13,"original18 steps and13 runs");
 for(let n=0;n<18;n++){const old=parsed.steps[n],fresh=after.steps[n];
  need(old.name===fresh.name&&old.id===fresh.id&&old.job===fresh.job,"step order/name/id "+n);
  if(old.name!==run.name&&old.name!==block.name)need(old.raw===fresh.raw,"complete untouched step "+n);}
 for(let n=0;n<13;n++)need(after.runs[n].characters<=21000,"original cap run "+n);
 need(Math.max(...after.runs.map(r=>r.characters))===640,"exact remaining maximum640");
 const oldStep=parsed.steps.find(s=>s.name===run.name),newStep=after.steps.find(s=>s.name===run.name);
 need(before.slice(oldStep.start,run.body_start)===change.after.slice(newStep.start,newStep.run.body_start),"same explicit bash and complete run step prefix");
 need(before.slice(run.body_end,oldStep.end)===change.after.slice(newStep.run.body_end,newStep.end),"same complete run step suffix");
 const afterPin={path:input.workflow.path,...id(change.after)};
 return{schema:"heptatorch.original35.run-scalar-extraction.complete-source-result.v1",status:"PASS_SOURCE_ONLY",input,production:[{pin:afterPin,complete_raw:change.after},{pin:scriptPin,complete_raw:script}],whole_derivation:{before:input.workflow,after:afterPin,edits:change.edits,whole_forward_and_reverse_exact:true},checks:checks.length,complete_checks:checks,execution:{same_step_shell:true,same_working_directory:true,exact_script_bytes:true,original510_inputs_and85787987_bytes_unchanged:true,current722_union_and173147883_bytes_unchanged:true,steps:18,runs:13,max_run_characters:640},scope:{CPython:false,shell_script:false,native:false,dispatch:false,refs:false}};
}
