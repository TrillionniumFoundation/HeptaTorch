function rebaseMatmulAfterDtypeRoute(I,R,Dinput,D,published,U,assemble,review){
 const T="tools/public_tensor_autograd_frontend_v1/",C=T+"contract.json",W=".github/workflows/hia-public-tensor-autograd-frontend.yml",checks=[],edits=[];
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),need=(x,m)=>{if(!x)throw Error(m);checks.push(m);},id=x=>U.identity(x);
 need(/^[0-9a-f]{40}$/.test(published.commit)&&published.complete_after_files_read_from_commit===true,"actual immutable dtype publication and complete beforeimage reads");
 need(published.commit!==I.parent_publication,"new parent commit distinct from original signedzero parent");
 need(D.schema==="heptatorch.public-dtype-route.signature-repair.composition.v1","exact complete dtype derivation schema");
 const before={};for(const[p,row]of Object.entries(Dinput.complete_before_files)){
  need(typeof row.raw==="string"&&eq(id(row.raw),{bytes:row.bytes,sha256:row.sha256}),"whole dtype before source "+p);before[p]=row.raw;
 }
 const f={...before};
 for(const e of D.complete_edits){
  need(eq(id(f[e.path]),e.whole_before)&&f[e.path].slice(e.offset,e.offset+e.before.length)===e.before,"whole dtype exact edit before "+e.reason);
  f[e.path]=f[e.path].slice(0,e.offset)+e.after+f[e.path].slice(e.offset+e.before.length);
  need(eq(id(f[e.path]),e.whole_after),"whole dtype exact edit after "+e.reason);
 }
 need(Object.keys(f).length===8&&Object.keys(D.complete_files).length===8,"exact eight dtype files");
 for(const[p,raw]of Object.entries(f))need(raw===D.complete_files[p]&&raw===published.complete_current_files[p],"all full dtype outputs equal exact published sources "+p);
 for(const e of [...D.complete_edits].reverse()){
  need(f[e.path].slice(e.offset,e.offset+e.after.length)===e.after,"dtype complete reverse coordinate "+e.reason);
  f[e.path]=f[e.path].slice(0,e.offset)+e.before+f[e.path].slice(e.offset+e.after.length);
 }
 for(const[p,raw]of Object.entries(f))need(raw===before[p],"whole eight original dtype inputs recovered "+p);
 const overlaps=Object.keys(D.complete_files).filter(p=>Object.hasOwn(I.complete_parent_sources,p));
 need(eq(overlaps,[C,W]),"only current autograd contract and workflow overlap");
 for(const p of overlaps)need(before[p]===I.complete_parent_sources[p],"entire overlapping original parent equals "+p);
 const parent={...I.complete_parent_sources},staged={...I.complete_staged_files};
 for(const p of overlaps){parent[p]=D.complete_files[p];staged[p]=D.complete_files[p];}
 const next={...I,complete_parent_sources:parent,complete_staged_files:staged,parent_publication:published.commit};
 const current=assemble(next,U),finite=review(next,current,U);
 need(Object.keys(current.complete_files).length===33&&current.complete_changes.length===19,"exact new33 production and19 complete parent deltas");
 for(const[p,raw]of Object.entries(current.complete_files))if(!overlaps.includes(p))need(raw===R.complete_files[p],"all31 nonoverlapping matmul production byte-identical "+p);
 for(const[p,raw]of Object.entries(parent))if(!overlaps.includes(p))need(raw===I.complete_parent_sources[p],"all30 remaining parent files byte-identical "+p);
 const oldContract=JSON.parse(R.complete_files[C]),currentContract=JSON.parse(current.complete_files[C]),dtypeContract=JSON.parse(D.complete_files[C]),oldPrereqs=oldContract.complete_original_dtype_files,newPrereqs=dtypeContract.complete_original_dtype_files;
 const expectedPaths=["tests/public_dtype_frontend_v1/route.py","tests/public_dtype_frontend_v1/check.py","tools/public_dtype_frontend_v1/source-contract.json",".github/workflows/hia-public-dtype-frontend.yml"],changed=[];
 need(eq(Object.keys(oldPrereqs),Object.keys(newPrereqs))&&Object.keys(newPrereqs).length===15,"same complete fifteen dtype prerequisites");
 for(const p of Object.keys(newPrereqs)){
  if(!eq(oldPrereqs[p],newPrereqs[p]))changed.push(p);
  if(expectedPaths.includes(p))need(eq(newPrereqs[p],id(D.complete_files[p])),"exact repaired source identity "+p);
  else need(eq(oldPrereqs[p],newPrereqs[p]),"all unchanged dtype prerequisites "+p);
 }
 need(eq(changed,expectedPaths),"only four declared prerequisite identities changed");
 oldContract.complete_original_dtype_files=newPrereqs;
 need(oldContract.matmul_ownership_extension.signed_zero_parent_publication===I.parent_publication,"old matmul exact original parent");
 oldContract.matmul_ownership_extension.signed_zero_parent_publication=published.commit;
 const contractAfter=JSON.stringify(oldContract,null,2)+"\n";
 need(contractAfter===current.complete_files[C],"matmul-first then dtype yields same whole contract as dtype-first assembly");
 const oldW=R.complete_files[W],lines=oldW.split("\n"),pinRows=[];
 for(let i=0;i<lines.length;i++)if(lines[i].startsWith("          pins = ")&&(lines[i].includes(JSON.stringify("tests/public_dtype_frontend_v1/route.py")+":")||lines[i].includes(JSON.stringify(C)+":"))){
  const pins=JSON.parse(lines[i].slice("          pins = ".length));
  if(Object.hasOwn(pins,"tests/public_dtype_frontend_v1/route.py")){
   need(Object.keys(pins).length===14,"same complete dtype14 workflow map");
   const prior={...pins};
   for(const p of expectedPaths.filter(p=>p!==".github/workflows/hia-public-dtype-frontend.yml")){
    need(eq(pins[p],JSON.parse(R.complete_files[C]).complete_original_dtype_files[p]),"original dtype workflow identity "+p);pins[p]=id(D.complete_files[p]);
   }
   need(Object.keys(pins).filter(p=>!eq(pins[p],prior[p])).length===3,"only three dtype workflow pins updated");
   lines[i]="          pins = "+JSON.stringify(pins);pinRows.push({kind:"dtype14",line:i});
  }else if(Object.hasOwn(pins,C)){
   need(Object.keys(pins).length===32&&eq(pins[C],id(R.complete_files[C])),"same complete32 matmul workflow map");
   pins[C]=id(contractAfter);lines[i]="          pins = "+JSON.stringify(pins);pinRows.push({kind:"autograd32",line:i});
  }
 }
 need(eq(pinRows.map(x=>x.kind),["dtype14","autograd32"]),"exact two workflow pin maps");
 const workflowAfter=lines.join("\n");
 need(workflowAfter===current.complete_files[W],"matmul-first then dtype yields same whole workflow as dtype-first assembly");
 function delta(a,b,label){let o=0;while(o<a.length&&o<b.length&&a[o]===b[o])o++;let n=0;while(n<a.length-o&&n<b.length-o&&a[a.length-1-n]===b[b.length-1-n])n++;return{label,offset:o,before:a.slice(o,a.length-n),after:b.slice(o,b.length-n)};}
 for(const p of overlaps){
  const a=R.complete_files[p],b=current.complete_files[p],e=delta(a,b,"whole dtype rebase "+p);
  need(a.slice(e.offset,e.offset+e.before.length)===e.before&&a.slice(0,e.offset)+e.after+a.slice(e.offset+e.before.length)===b,"whole post-matmul rebase forward "+p);
  need(b.slice(e.offset,e.offset+e.after.length)===e.after&&b.slice(0,e.offset)+e.before+b.slice(e.offset+e.after.length)===a,"whole post-matmul rebase inverse "+p);
  edits.push({path:p,parent_identity:id(a),current_identity:id(b),complete_edit:e});
 }
 const steps=x=>x.slice(x.indexOf("    steps:\n")).split(/(?=^      -(?: |$))/m).slice(1),s0=steps(oldW),s1=steps(workflowAfter),changedSteps=[];
 need(s0.length===57&&s1.length===57,"same57 workflow steps");
 for(let k=0;k<s0.length;k++)if(s0[k]!==s1[k])changedSteps.push(k+1);else need(s0[k]===s1[k],"unchanged whole step "+(k+1));
 need(eq(changedSteps,[9,14]),"only dtype9 and autograd14 source pin steps change from old matmul candidate");
 for(const k of ["source","native","Owner","planned_complete_execution","unchanged_native_limits","unchanged_public_frame_limits","qualification_seconds","cleanup_seconds","process_owner","environment","planned_reference","planned_finite_application","canonical_publication_scope"])
  need(eq(JSON.parse(R.complete_files[C])[k],currentContract[k]),"whole unchanged matmul behavior and limits "+k);
 return{input:next,assembly:current,finite_review:finite,review:{schema:"heptatorch.public-tensor-matmul.dtype-rebase-source-review.v1",status:"PASS_COMPLETE_TWO_ORDER_SOURCE_COMPOSITION_ONLY",original_signedzero_parent:I.parent_publication,current_parent:published.commit,checks,check_count:checks.length,complete_post_matmul_edits:edits,whole_overlap_paths:overlaps,whole_nonoverlapping_production:31,complete_dtype_changes:4,workflow_pin_map_changes:{dtype14:3,autograd32:1},changed_workflow_steps_from_previous_matmul:changedSteps,complete_dtyperoute_publication_inputs:published.origins,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,original_failures_preserved:true,refs_written:false}};
}