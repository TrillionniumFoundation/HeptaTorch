function createWorkflowRunScriptExtraction(U,G) {
 "use strict";
 const need=(value,message)=>{if(!value)throw new Error(message);};
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const check=(raw,pin)=>{const got=identity(raw);for(const key of ["blob_sha","bytes","sha256"])if(pin[key]!==undefined)need(got[key]===pin[key],"whole source identity "+key+" "+pin.blob_sha);return got;};
 const unquote=s=>{s=s.trim();if(s.startsWith('"'))return JSON.parse(s);if(s.startsWith("'")&&s.endsWith("'"))return s.slice(1,-1).replace(/''/g,"'");return s;};
 function scan(raw) {
  need(typeof raw==="string"&&!raw.includes("\r"),"complete LF workflow");
  const lines=raw.match(/[^\n]*\n|[^\n]+$/g)||[];
  need(lines.join("")===raw,"complete line decomposition");
  let at=0;const offsets=lines.map(line=>{const p=at;at+=line.length;return p;});
  const jobs=[],steps=[],runs=[];let inJobs=false,job=null,inSteps=false,current=null;
  function close(end){if(current){current.end=end;current.raw=raw.slice(current.start,end);steps.push(current);current=null;}}
  for(let i=0;i<lines.length;i++){
   const text=lines[i].replace(/\n$/,"");
   if(text==="jobs:"){inJobs=true;continue;}
   if(!inJobs)continue;
   if(text.trim()&&/^\S/.test(text)){close(offsets[i]);inJobs=false;job=null;continue;}
   const jm=/^  ([A-Za-z0-9_-]+):[ \t]*(?:#.*)?$/.exec(text);
   if(jm){close(offsets[i]);job=jm[1];jobs.push({name:job,start:offsets[i]});inSteps=false;continue;}
   if(/^    steps:[ \t]*$/.test(text)){inSteps=true;continue;}
   if(inSteps&&/^    [A-Za-z0-9_-]+:/.test(text)){close(offsets[i]);inSteps=false;}
   if(inSteps&&/^      -(?:[ \t]|$)/.test(text)){close(offsets[i]);current={job,start:offsets[i],line:i+1};}
  }
  close(raw.length);
  for(const step of steps){
   const local=step.raw.split("\n");
   const named=local.find(line=>/^      -[ \t]+name:|^        name:/.test(line));
   step.name=named?unquote(named.replace(/^      -[ \t]+name:|^        name:/,"")):null;
   const idline=local.find(line=>/^        id:/.test(line));step.id=idline?unquote(idline.slice(11)):null;
   const working=local.find(line=>/^        working-directory:/.test(line));step.working_directory=working?unquote(working.slice(27)):null;
   const runMatches=[...step.raw.matchAll(/^        run:[ \t]*([^\n]*)\n?/gm)];
   need(runMatches.length<=1,"at most one run key in fixed step");
   if(!runMatches.length)continue;
   const match=runMatches[0],header=match[1].trim(),headerOffset=step.start+match.index,bodyStart=headerOffset+match[0].length;
   const bodyLines=raw.slice(bodyStart,step.end).match(/[^\n]*\n|[^\n]+$/g)||[];
   let consumed=0,indent=null;const selected=[];
   for(const line of bodyLines){
    const content=line.replace(/\n$/,""),blank=!content.trim(),leading=/^ */.exec(content)[0].length;
    if(!blank&&leading<=8)break;
    if(!blank&&indent===null)indent=leading;
    if(!blank&&indent!==null)need(leading>=indent,"fixed literal content indentation");
    selected.push(line);consumed+=line.length;
   }
   const bodyEnd=bodyStart+consumed;
   const row={job:step.job,name:step.name,id:step.id,line:raw.slice(0,headerOffset).split("\n").length,header,header_offset:headerOffset,body_start:bodyStart,body_end:bodyEnd,indent,working_directory:step.working_directory};
   if(/^\|[+-]?$/.test(header)){
    need(indent!==null,"nonempty literal run");
    let value=selected.map(line=>{const end=line.endsWith("\n")?"\n":"",s=end?line.slice(0,-1):line;return(!s.trim()&&s.length<indent?"":s.slice(indent))+end;}).join("");
    if(header==="|")value=value.replace(/\n+$/,"\n");
    else if(header==="|-")value=value.replace(/\n+$/,"");
    row.value=value;row.characters=[...value].length;row.code_units=value.length;row.bytes=U.utf8(value).length;row.identity=identity(value);row.kind="literal";
   }else if(!/^[|>]/.test(header)){
    row.kind="inline";row.encoded_characters=[...header].length;row.value_encoded=header;
   }else{row.kind="unsupported_block";row.complete_body=raw.slice(bodyStart,bodyEnd);}
   runs.push(row);step.run=row;
  }
  return {jobs,steps,runs};
 }
 function apply(before,edits) {
  const sorted=edits.slice().sort((a,b)=>a.before_offset-b.before_offset);
  let previousEnd=0,shift=0;
  for(const edit of sorted){
   need(edit.before_offset>=previousEnd,"disjoint exact workflow edits");
   need(before.slice(edit.before_offset,edit.before_offset+edit.before.length)===edit.before,"whole edit before "+edit.kind);
   edit.after_offset=edit.before_offset+shift;
   edit.before_identity=identity(edit.before);edit.after_identity=identity(edit.after);
   previousEnd=edit.before_offset+edit.before.length;shift+=edit.after.length-edit.before.length;
  }
  let after=before;
  for(const edit of sorted.slice().reverse())after=after.slice(0,edit.before_offset)+edit.after+after.slice(edit.before_offset+edit.before.length);
  let restored=after;
  for(const edit of sorted.slice().sort((a,b)=>b.after_offset-a.after_offset)){
   need(restored.slice(edit.after_offset,edit.after_offset+edit.after.length)===edit.after,"whole edit after "+edit.kind);
   restored=restored.slice(0,edit.after_offset)+edit.before+restored.slice(edit.after_offset+edit.after.length);
  }
  need(restored===before,"whole inverse exact");
  return {after,edits:sorted};
 }
 const scriptSpecifications=[
  {key:"source_controls",path:".github/scripts/main3908-exp/source-controls.sh",job:"source_controls",id:"native_source",expected_characters:170762},
  {key:"native_source",path:".github/scripts/main3908-exp/native-source.sh",job:"native",id:"source",expected_characters:172535},
  {key:"historical_source",path:".github/scripts/main3908-exp/historical-source.sh",job:"native",id:"historical",expected_characters:30633}
 ];
 async function build(input,readRaw){
  need(input.schema==="heptatorch.workflow-run-script-extraction.fixed-input.v1","fixed extraction input schema");
  need(input.limit_characters===21000,"unchanged official run scalar cap");
  const workflows={};
  for(const key of ["exp","cumsum"]){const raw=await readRaw(input.workflows[key]);check(raw,input.workflows[key]);workflows[key]={before:raw,parsed:scan(raw)};}
  const scripts=scriptSpecifications.map(spec=>{
   const matches=workflows.exp.parsed.runs.filter(row=>row.job===spec.job&&row.id===spec.id);
   need(matches.length===1,"one original run "+spec.key);const run=matches[0];
   need(run.kind==="literal"&&run.header==="|"&&run.characters===spec.expected_characters,"exact original literal "+spec.key);
   need(run.bytes===run.characters&&!run.value.includes("$"+"{{"),"ASCII and no GitHub expression expansion "+spec.key);
   need(!/\$0|\$\{0\}|BASH_SOURCE|BASH_LINENO|BASH_ARGC|BASH_ARGV|FUNCNAME|BASH_COMMAND|\bLINENO\b|^[ \t]*trap\b|^[ \t]*return\b/gm.test(run.value),"no shell source-context dependency "+spec.key);
   return {...spec,pin:{path:spec.path,...identity(run.value)},complete_raw:run.value,origin:{workflow:input.workflows.exp,job:run.job,id:run.id,name:run.name,line:run.line,body_start:run.body_start,body_end:run.body_end,scalar_identity:run.identity}};
  });
  const output=[],derivations=[],checks=[];
  const record=(label,value)=>{need(value,label);checks.push({label,status:"PASS"});};
  for(const key of ["exp","cumsum"]){
   const wf=workflows[key],edits=[],used=key==="exp"?scripts:[scripts[1]];
   for(const script of used){
    const matches=wf.parsed.runs.filter(row=>row.job===script.job&&row.id===script.id);
    need(matches.length===1,"unique extracted use "+key+" "+script.key);
    const run=matches[0];record(key+" complete original scalar equals extracted file "+script.key,run.value===script.complete_raw);
    const prefix=" ".repeat(run.indent);
    const commands=["set -euo pipefail","printf '%s\\n' '"+script.pin.sha256+"  ./"+script.path+"' | sha256sum --check --strict",'. "./'+script.path+'"'];
    const after=commands.map(command=>prefix+command+"\n").join("");
    edits.push({kind:"exact_literal_to_same_shell_source",script:script.pin,before_offset:run.body_start,before:wf.before.slice(run.body_start,run.body_end),after});
   }
   const pathsMarker="    paths:\n",p=wf.before.indexOf(pathsMarker);
   need(p>=0&&wf.before.indexOf(pathsMarker,p+1)===-1,"one push paths block");
   const pathText=used.map(script=>'      - "'+script.path+'"\n').join("");
   edits.push({kind:"trigger_new_exact_script_paths",before_offset:p+pathsMarker.length,before:"",after:pathText});
   const currentCheckouts=wf.parsed.steps.filter(step=>step.raw.includes('uses: "actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"')&&step.raw.includes('ref: "'+"$"+"{{ github.sha }}"+'"'));
   need(currentCheckouts.length===2,"source and native current checkout pair "+key);
   for(const step of currentCheckouts){
    const marker="          sparse-checkout: |\n",n=step.raw.indexOf(marker);
    need(n>=0&&step.raw.indexOf(marker,n+1)===-1,"one complete current sparse checkout "+key+" "+step.job);
    const selected=key==="cumsum"?[scripts[1]]:step.job==="source_controls"?[scripts[0]]:[scripts[1],scripts[2]];
    const after=selected.map(script=>"            /"+script.path+"\n").join("");
    edits.push({kind:"current_checkout_contains_extracted_scripts",job:step.job,before_offset:step.start+n+marker.length,before:"",after});
   }
   const changed=apply(wf.before,edits),parsed=scan(changed.after);
   record(key+" same job names and order",JSON.stringify(parsed.jobs.map(j=>j.name))===JSON.stringify(wf.parsed.jobs.map(j=>j.name)));
   record(key+" same step count",parsed.steps.length===wf.parsed.steps.length);
   record(key+" same step names ids and ordering",JSON.stringify(parsed.steps.map(s=>[s.job,s.name,s.id]))===JSON.stringify(wf.parsed.steps.map(s=>[s.job,s.name,s.id])));
   record(key+" same run count",parsed.runs.length===wf.parsed.runs.length);
   for(let n=0;n<parsed.steps.length;n++){
    const before=wf.parsed.steps[n],after=parsed.steps[n];
    const overlap=changed.edits.filter(edit=>edit.before_offset>=before.start&&edit.before_offset<before.end);
    if(!overlap.length)record(key+" untouched complete step "+n+" "+before.name,before.raw===after.raw);
    else{
     record(key+" exact working-directory unchanged "+n,before.working_directory===after.working_directory);
     const runBefore=before.run,runAfter=after.run;
     if(runBefore){
      const oldPrefix=wf.before.slice(before.start,runBefore.body_start),newPrefix=changed.after.slice(after.start,runAfter.body_start);
      record(key+" complete affected step prefix unchanged "+n,oldPrefix===newPrefix);
      record(key+" complete affected step suffix unchanged "+n,wf.before.slice(runBefore.body_end,before.end)===changed.after.slice(runAfter.body_end,after.end));
     }
    }
   }
   for(let n=0;n<parsed.runs.length;n++){
    const run=parsed.runs[n];record(key+" bounded literal run "+n,run.kind==="literal"&&run.characters<=input.limit_characters);
   }
   const pin={path:input.workflows[key].path,...identity(changed.after)};
   output.push({pin,complete_raw:changed.after});
   derivations.push({schema:"heptatorch.workflow-run-script-extraction.exact-derivation.v1",workflow:key,complete_before:input.workflows[key],complete_after:pin,edits:changed.edits,whole_forward_and_reverse_exact:true,before_run_scalars:wf.parsed.runs.map(({value,complete_body,...row})=>row),after_run_scalars:parsed.runs.map(({value,complete_body,...row})=>row),steps_before:wf.parsed.steps.map(s=>({job:s.job,name:s.name,id:s.id,identity:identity(s.raw)})),steps_after:parsed.steps.map(s=>({job:s.job,name:s.name,id:s.id,identity:identity(s.raw)}))});
  }
  output.push(...scripts.map(script=>({pin:script.pin,complete_raw:script.complete_raw})));
  record("only five production paths",output.length===5&&new Set(output.map(x=>x.pin.path)).size===5);
  record("Cumsum retains all32 dtype steps by complete unaffected original step identities",derivations[1].steps_before.length===57&&derivations[1].steps_after.length===57);
  return {schema:"heptatorch.workflow-run-script-extraction.complete-source-result.v1",status:"PASS_SOURCE_ONLY",limit_characters:input.limit_characters,complete_input:input,production:output,complete_derivations:derivations,complete_checks:checks,checks:checks.length,original_scripts:scripts.map(({complete_raw,...row})=>row),scope:{workflow_execution:false,CPython_execution:false,native_execution:false,permission_changes:false,ref_writes:false},new_files_mode:"100644",execution_semantics:"Exact original YAML literal values sourced in the same step shell with existing env, working directory and options; complete script SHA256 checked before sourcing."};
 }
 return {scan,build,identity,check,apply};
}
