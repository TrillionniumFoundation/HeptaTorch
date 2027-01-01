function derive8b83V2ManifestAndWorkflow(base,old,C,H,S){
 const need=C.need,stable=x=>Array.isArray(x)?x.map(stable):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,stable(x[k])])):x,enc=x=>JSON.stringify(stable(x),null,2)+"\n";
 const pin=s=>H(C.bytes(s));function git(s){const b=C.bytes(s),p=C.bytes("blob "+b.length+"\0"),z=new Uint8Array(p.length+b.length);z.set(p);z.set(b,p.length);const h=S(z);return typeof h==="string"?h:h.sha1;}
 const out={...base.files},prefix=base.prefix,oldPrefix=base.original_prefix;
 const mf=JSON.parse(old["CONTROL_INPUTS.json"]);need(mf.files.length===88,"original88 inputs");
 mf.schema="heptatorch.current8b83-mov32-f64-rank64.release-ci.complete-inputs.v2";
 mf.all64_imported_call_occurrences=26770;
 mf.original_failed_attempt={run_id:53180933313,attempt:1,head:"3823ffe62e87fa49dc7927f10a61f1add3d62112",native_execution:false,first_failure:"assert imported_calls==26768",failure_custody_ledger:"032dca42f7b2418652bbab1b099198e607f2a2c4"};
 let newRows=0;
 for(const r of mf.files)if(r.path.startsWith(oldPrefix+"/")){const rel=r.path.slice(oldPrefix.length+1);need(typeof out[rel]==="string","complete new input "+rel);const q=pin(out[rel]);r.path=prefix+"/"+rel;r.bytes=q.bytes;r.sha256=q.sha256;r.git_blob_sha=git(out[rel]);newRows++;}
 need(newRows===30,"new30 and unchanged58");
 out["CONTROL_INPUTS.json"]=enc(mf);
 const oldWorkflow=".github/workflows/heptatorch-current8b83-mov32-f64-rank64-release-four-stage-once-v1.yml",workflow=".github/workflows/heptatorch-current8b83-mov32-f64-rank64-release-four-stage-once-v2.yml";
 const before=old[oldWorkflow],oldM=pin(old["CONTROL_INPUTS.json"]),newM=pin(out["CONTROL_INPUTS.json"]);let after=before;
 const edits=[
  {before:oldPrefix,after:prefix,count:before.split(oldPrefix).length-1},
  {before:"heptatorch-current8b83-mov32-f64-rank64-release-four-stage-once-v1",after:"heptatorch-current8b83-mov32-f64-rank64-release-four-stage-once-v2",count:before.split("heptatorch-current8b83-mov32-f64-rank64-release-four-stage-once-v1").length-1},
  {before:"TRIGGER.v1.json",after:"TRIGGER.v2.json",count:1},
  {before:"heptatorch-current8b83-mov32-f64-rank64-release-v1-",after:"heptatorch-current8b83-mov32-f64-rank64-release-v2-",count:1},
  {before:"--manifest-bytes "+oldM.bytes+" --manifest-sha256 "+oldM.sha256,after:"--manifest-bytes "+newM.bytes+" --manifest-sha256 "+newM.sha256,count:before.split("--manifest-bytes "+oldM.bytes+" --manifest-sha256 "+oldM.sha256).length-1},
  {before:"Exact8b83 MOV32 F64 rank64 release four original stages and complete fresh image once",after:"Exact8b83 MOV32 F64 rank64 release four original stages once v2 exact26770",count:1},
  {before:"current8b83-mov32-f64-rank64-four-original-stages-complete-${{ github.run_id }}",after:"current8b83-mov32-f64-rank64-four-original-stages-v2-complete-${{ github.run_id }}",count:1}
 ];
 for(const e of edits){need(e.count>0&&after.split(e.before).length-1===e.count,"workflow forward count");after=after.split(e.before).join(e.after);}
 let rev=after;for(const e of [...edits].reverse()){need(rev.split(e.after).length-1===e.count,"workflow reverse count");rev=rev.split(e.after).join(e.before);}need(rev===before,"whole workflow inverse");
 out[workflow]=after;delete out[oldWorkflow];
 out["COMPLETE_WORKFLOW_RELATION.json"]=enc({schema:"heptatorch.current8b83.complete-workflow-v1-v2-relation.v1",before:pin(before),after:pin(after),before_utf8:before,after_utf8:after,edits,whole_forward_equal:true,whole_reverse_equal:true,old_path:oldWorkflow,new_path:workflow,old_failed_run:53180933313,old_workflow_or_trigger_changed:false,all_stage_commands_and_caps_preserved_except_fixed_identity_and_pins:true});
 const tr=JSON.parse(old["TRIGGER.v1.json"]);tr.schema="heptatorch.current8b83-mov32-f64-rank64.release-four-original-stages.once-trigger.v2";tr.identity="current8b83-mov32-f64-rank64-release-four-original-stages-v2-exact26770";tr.previous_failed_attempt=mf.original_failed_attempt;tr.repair={native_supervisor:"exact existing26768->26770 assertion",final_admission:"exact existing26768->26770 imported-call equality",all64_imported_call_occurrences:26770,all_original14_caps_and_budgets_unchanged:true,previous_run_reexecuted:false};out["TRIGGER.v2.json"]=enc(tr);delete out["TRIGGER.v1.json"];
 return {files:out,prefix,workflow,manifest:mf,manifest_pin:newM,input_population:{new_controls:30,unchanged_dependency_bodies:58,total:88},all_original113_source_package_bodies_and_image_and_client_unchanged:true,new_Python_preflight_executed:false,new_stage_or_native_executed:false};
}
