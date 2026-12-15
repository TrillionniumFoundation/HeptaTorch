return function(review,h){
 const fail=m=>{throw Error(m);};
 const need=(x,m)=>{if(!x)fail(m);};
 const canonical=x=>JSON.stringify(x,(k,v)=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.keys(v).sort().map(n=>[n,v[n]])):v);
 const same=(a,b)=>canonical(a)===canonical(b);
 const pin=(t,w,m)=>{need(typeof t==="string",m+" text");const p=h.pin(t);for(const k of["bytes","sha256","git_blob_sha1"])need(p[k]===w[k],m+" "+k);return p;};
 need(review.schema==="heptatorch.narrow60002.reference-ci-complete-review.v1","schema");
 const files=review.production_files,inputs=review.runtime_inputs;
 need(Object.keys(files).length===6&&Object.keys(inputs).length===24,"six own leaves and twenty-four inputs");
 for(const[name,v]of Object.entries(files))pin(v.text,v.pin,name);
 for(const[name,v]of Object.entries(inputs))pin(v.text,v.pin,name);
 const base="tools/ci/narrow_copy60002_reference_v1/";
 const lock=JSON.parse(files[base+"source-lock.json"].text);
 need(lock.schema==="heptatorch.narrow60002.reference-ci-sources.v1"
   &&lock.fixed_main==="7fbd4dc05fa0be49bd1658b52cfdf32a6bdabe88"
   &&lock.actual_reference===null&&lock.actual_comparison===null&&!lock.native_execution,"fixed unexecuted reference contract");
 need(same(Object.keys(lock.files).sort(),Object.keys(inputs).sort()),"exact24 contract population");
 for(const[name,v]of Object.entries(inputs))need(same(v.pin,lock.files[name]),"exact24 pin "+name);
 for(const name of["capture.py","verify.py","archive.py"])need(files[base+name].text===inputs[base+name].text,"same runtime source "+name);
 const legacy=JSON.parse(inputs["tests/rankn_narrow_copy60002_v1/reference-source-lock.json"].text);
 need(h.pin(inputs["tests/rankn_narrow_copy60002_v1/reference-source-lock.json"].text).sha256===lock.reference_source_lock,"original reference lock");
 for(const[group,prefix]of [["local","tests/rankn_narrow_copy60002_v1/"],["repository",""]])
  for(const[rel,p]of Object.entries(legacy[group])){const v=inputs[prefix+rel];need(v&&v.pin.bytes===p.bytes&&v.pin.sha256===p.sha256,"original whole reference "+prefix+rel);}
 need(Object.keys(legacy.local).length===7&&Object.keys(legacy.repository).length===6,"original7+6 plus lock=14");
 const deriv=review.capture_inverse;
 let s=deriv.before;
 for(const e of deriv.edits){need(s.split(e.before).length===2,"unique original wrapper edit");s=s.replace(e.before,e.after);}
 need(s===deriv.after&&s===files[base+"capture.py"].text,"two whole wrapper edits");
 for(const e of [...deriv.edits].reverse()){need(s.split(e.after).length===2,"unique wrapper inverse");s=s.replace(e.after,e.before);}
 need(s===deriv.before,"full original wrapper recovery");
 const parent=review.installer_reuse.parent_workflow;
 pin(parent.text,parent,"whole original fixed-main workflow");
 for(const[ordinal,b]of review.installer_reuse.blocks.entries()){
   need(parent.text.includes(b.before),"complete original workflow step");
   let expected=b.before.replaceAll("hia-typed-training","narrow-copy60002-reference-ci");
   const name=ordinal===0?"Install and verify the complete fixed Torch reference environment":"Recheck the official wheel members and private reference imports";
   expected=expected.replace("    - name: "+name+"\n","    - name: "+name+"\n      id: "+(ordinal===0?"install":"recheck")+"\n");
   need(expected===b.after&&files[".github/workflows/narrow-copy60002-reference.yml"].text.includes(expected),"complete original installer and verifier preservation");
   const back=expected.replace("\n      id: "+(ordinal===0?"install":"recheck")+"\n","\n").replaceAll("narrow-copy60002-reference-ci","hia-typed-training");
   need(back===b.before,"entire installer inverse");
 }
 const workflow=files[".github/workflows/narrow-copy60002-reference.yml"].text;
 need(workflow.includes(files[base+"source-lock.json"].pin.sha256)
    &&workflow.includes(files[base+"verify.py"].pin.sha256)
    &&workflow.includes(String(files[base+"verify.py"].pin.bytes)),"whole exact bootstrap and contract bindings");
 need(!workflow.includes("workflow_dispatch")&&workflow.includes("branches:\n    - '**'")
   &&workflow.includes("contents: read")&&workflow.includes("cancel-in-progress: false")
   &&workflow.includes("timeout-minutes: 120"),"actual branch push and resources");
 need(!workflow.includes("heptatorch\"")&&!workflow.includes("cold.py")
   &&workflow.includes("original")&&workflow.includes("reference-only:"),"no HIA cold/native commands");
 const correction=review.preliminary_archive_iteration;
 let a=correction.before;for(const e of correction.edits){need(a.split(e.before).length===2,"single preliminary archive iteration edit");a=a.replace(e.before,e.after);}
 need(a===correction.after&&a===files[base+"archive.py"].text,"original complete archive fix");
 for(const e of [...correction.edits].reverse())a=a.replace(e.after,e.before);
 need(a===correction.before,"full preliminary archive inverse");
 const actual=review.local_static_actual;
 need(actual.status==="PASS_EXACT24_AST_YAML_BASH_ONLY"&&actual.source_count===24&&actual.AST_count===19
  &&actual.workflow_steps===15&&actual.bash_count===11&&actual.workflow_sha256===h.pin(workflow).sha256
  &&actual.Torch_executed===false&&actual.native_executed===false&&!actual.CI_dispatched,"actual full static result");
 need(review.actual_reference===null&&review.actual_comparison===null&&review.actual_CI===null,"no invented execution result");
 return {schema:"heptatorch.narrow60002.reference-ci-independent-static-result.v1",
 status:"PASS_COMPLETE_SOURCES_AND_WHOLE_INVERSES_ONLY",production_leaves:6,exact_runtime_inputs:24,
 original_reference_local:7,original_reference_repository:6,original_reference_staged_files:14,
 original_wrapper_edits:2,original_installer_whole_blocks:2,actual_Python_AST:19,actual_shell_checks:11,
 actual_workflow_steps:15,planned_recipes:72,planned_lifecycles:144,planned_fields:19584,
 raw_fields_unchanged:true,actual_reference:null,actual_comparison:null,actual_CI:null,
 product_executed_by_this_checker:false};
};