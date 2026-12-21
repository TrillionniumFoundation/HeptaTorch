function build3991RepairContractWorkflow(input, bodies, U, G) {
  const checks=[];const need=(ok,l)=>{if(!ok)throw Error(l);checks.push(l);};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const read=p=>{const raw=bodies[p.blob_sha];need(typeof raw==="string"&&G(raw,U)===p.blob_sha
      &&same(U.identity(raw),{bytes:p.bytes,sha256:p.sha256}),"whole input "+p.blob_sha);return raw;};
  const before=read(input.activation_contract), old=JSON.parse(before), value=JSON.parse(before);
  need(JSON.stringify(old,null,2)+"\n"===before,"whole original contract encoding");
  const core=JSON.parse(read(input.core_result));
  const changes=[];
  for(const pin of input.core_after){
    read(pin);const name=pin.path.split("/").pop(),prior=value.local_inputs[name];
    need(prior.path===pin.path,"same local production role "+name);
    const row=core.rows.find(x=>x.path===pin.path);
    need(row.before.blob_sha===prior.blob_sha&&row.after.blob_sha===pin.blob_sha
      &&row.after.complete_utf8===bodies[pin.blob_sha],"complete core before after "+name);
    changes.push({path:["local_inputs",name],before:prior,after:pin});
    value.local_inputs[name]=pin;
  }
  for(const [role,pin] of [["original3963_reports",input.ancestor_reports],
                          ["original3963_activation_contract",input.ancestor_contract]]){
    read(pin);const prior=value.dependencies[role],after={path:prior.path,
      blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256};
    changes.push({path:["dependencies",role],before:prior,after});
    value.dependencies[role]=after;
  }
  read(input.archive_helper);
  need(!Object.hasOwn(value.dependencies,"original_archive_helper"),"new explicit unchanged archive helper dependency");
  value.dependencies.original_archive_helper=input.archive_helper;
  changes.push({path:["dependencies","original_archive_helper"],before_present:false,after:input.archive_helper});
  const after=JSON.stringify(value,null,2)+"\n", afterPin={path:input.activation_contract.path,blob_sha:G(after,U),...U.identity(after)};
  const inverse=JSON.parse(after);
  for(const change of changes.slice().reverse()){
    const [group,key]=change.path;
    need(same(inverse[group][key],change.after),"contract inverse after "+key);
    if(change.before_present===false)delete inverse[group][key];else inverse[group][key]=change.before;
  }
  need(JSON.stringify(inverse,null,2)+"\n"===before,"whole activation contract inverse");
  const workflowBefore=read(input.workflow), archive=JSON.parse(read(input.archive_derivation));
  need(archive.complete_before===workflowBefore,"same original archive workflow before");
  let workflow=workflowBefore;const edits=[];
  function edit(label,from,to,offset){
    need(workflow.slice(offset,offset+from.length)===from,"workflow exact offset "+label);
    workflow=workflow.slice(0,offset)+to+workflow.slice(offset+from.length);
    edits.push({ordinal:edits.length,label,offset,before:from,after:to});
  }
  for(const e of archive.ordered_edits)edit(e.label,e.before,e.after,e.offset);
  need(workflow===archive.complete_after&&archive.remaining_selections.length===27,
    "unchanged original four-line archive fix");
  const substitutions=input.core_after.map(p=>[old.local_inputs[p.path.split("/").pop()].sha256,p.sha256,p.path]);
  substitutions.push([input.activation_contract.sha256,afterPin.sha256,input.activation_contract.path]);
  for(const [from,to,path]of substitutions){
    let offset=workflow.indexOf(from),count=0;
    need(offset>=0&&from.length===64&&to.length===64,"workflow bound digest exists "+path);
    while(offset>=0){edit("exact bound digest "+path,from,to,offset);count++;offset=workflow.indexOf(from,offset+to.length);}
    need(count>0,"all workflow digest uses "+path);
  }
  let workflowInverse=workflow;
  for(const e of edits.slice().reverse()){
    need(workflowInverse.slice(e.offset,e.offset+e.after.length)===e.after,"workflow inverse "+e.label);
    workflowInverse=workflowInverse.slice(0,e.offset)+e.before+workflowInverse.slice(e.offset+e.after.length);
  }
  need(workflowInverse===workflowBefore,"whole workflow inverse");
  function job(raw,name){
    const start=raw.indexOf("\n  "+name+":\n");
    need(start>=0,"workflow job "+name);
    const rest=raw.slice(start+1),m=/\n  [A-Za-z_][A-Za-z0-9_]*:\n/.exec(rest);
    return m?rest.slice(0,m.index+1):rest;
  }
  const jobCounts={};
  for(const name of ["source","native","source_receipts","source_admission"]){
    const a=job(workflowBefore,name),b=job(workflow,name);
    const count=x=>(x.match(/^      - name:/gm)||[]).length;
    need(count(a)===count(b),"same complete step population "+name);
    jobCounts[name]=count(b);
    if(name==="source")need(a===b,"whole unchanged SOURCE job");
    if(name==="source_receipts")need(b.split(afterPin.sha256).join(input.activation_contract.sha256)===a,
      "whole receipt job unchanged after exact activation-contract digest inverse");
  }
  function runs(raw){
    const lines=raw.split("\n"),out=[];
    for(let i=0;i<lines.length;i++){
      const m=/^(\s+)run:\s*\|([+-]?)\s*$/.exec(lines[i]);if(!m)continue;
      const base=m[1].length,body=[];let j=i+1;
      while(j<lines.length&&(!lines[j].trim()||lines[j].match(/^ */)[0].length>base)){body.push(lines[j]);j++;}
      const indentation=Math.min(...body.filter(x=>x.trim()).map(x=>x.match(/^ */)[0].length));
      let value=body.map(x=>x.trim()?x.slice(indentation):"").join("\n")+"\n";
      if(m[2]!="+")value=value.replace(/\n+$/,"")+(m[2]==="-"?"":"\n");
      out.push(value);i=j-1;
    }
    return out;
  }
  const originalRuns=runs(workflowBefore), finalRuns=runs(workflow);
  need(originalRuns.length===finalRuns.length,"same run scalar population");
  need(finalRuns.every(x=>x.length<=21000),"all complete run scalars at most 21000 characters");
  const originalHia=JSON.parse(read(input.ancestor_contract));
  need(originalHia.local_inputs["reports.py"].blob_sha===input.ancestor_reports.blob_sha,
    "final ancestor reports and ancestor contract cohere");
  const rows=[
    {path:input.activation_contract.path,before:{...input.activation_contract,complete_utf8:before},
      after:{...afterPin,complete_utf8:after},complete_field_edits:changes,whole_inverse:true},
    {path:input.workflow.path,before:{...input.workflow,complete_utf8:workflowBefore},
      after:{path:input.workflow.path,blob_sha:G(workflow,U),...U.identity(workflow),complete_utf8:workflow},
      complete_edits:edits,whole_inverse:true}];
  return {schema:"heptatorch.unified3991.actual-failure-contract-workflow-repair.v1",
    source_only:true,actual_Python:false,actual_native:false,complete_inputs:input,
    rows,checks,check_count:checks.length,job_steps:jobCounts,run_scalars:finalRuns.length,
    maximum_run_characters:Math.max(...finalRuns.map(x=>x.length)),
    complete_archive_selections:archive.remaining_selections,
    original_source_job_byte_equal:true,receipt_job_equal_after_exact_contract_digest_inverse:true,
    public_contract_Runtime_HIA_unchanged:true,refs_written:false};
}