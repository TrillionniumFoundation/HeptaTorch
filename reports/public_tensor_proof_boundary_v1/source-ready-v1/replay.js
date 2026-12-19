async function replayTensorProofBoundaryRepair(input,read,U){
const checks=[],raws=new Map(),before={},after={};
const norm=v=>Array.isArray(v)?v.map(norm):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,norm(v[k])])):v;
const same=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
function need(v,s){if(!v)throw Error("proof boundary: "+s);checks.push(s);}
for(const[kind,out]of[["before",before],["after",after]])for(const row of input[kind]){
 const sha=row.blob||row.blob_sha;if(!raws.has(sha))raws.set(sha,await read(sha));const raw=raws.get(sha);
 need(typeof raw==="string"&&same(U.identity(raw),{bytes:row.bytes,sha256:row.sha256}),"whole "+kind+" "+row.path);
 need(!Object.hasOwn(out,row.path),"unique "+kind+" path");out[row.path]=raw;
}
need(input.before.length===58&&input.after.length===11,"exact complete populations");
const current={...before,...after},paths=Object.keys(input.comparison_edits);
need(paths.length===3,"all three source readers");
for(const path of paths){const e=input.comparison_edits[path];
 need(e.before==='           and runtime["complete_original_build_readback"] == build_proof'
  &&e.after==='           and c.canonical(runtime["complete_original_build_readback"]) == c.canonical(build_proof)',"only complete JSON proof equality");
 need(before[path].split(e.before).length===2&&before[path].indexOf(e.before)===e.offset,"one exact old comparison "+path);
 need(before[path].slice(0,e.offset)+e.after+before[path].slice(e.offset+e.before.length)===after[path],"entire forward reader "+path);
 need(after[path].slice(0,e.offset)+e.before+after[path].slice(e.offset+e.after.length)===before[path],"entire inverse reader "+path);
}
const dp="tools/public_tensor_autograd_frontend_v1/source-derivations.json",oldD=JSON.parse(before[dp]),newD=JSON.parse(after[dp]),undoD=JSON.parse(after[dp]);let derivationEdits=0;
for(const path of paths.filter(p=>p.includes("_autograd_"))){const a=oldD.complete_file_derivations[path],b=newD.complete_file_derivations[path],u=undoD.complete_file_derivations[path];
 need(a.complete_current===before[path]&&b.complete_current===after[path],"complete derivation endpoint "+path);
 need(b.complete_edits.length===a.complete_edits.length+1&&same(b.complete_edits.slice(0,-1),a.complete_edits)&&same(b.complete_edits.at(-1),input.comparison_edits[path]),"one appended lineage edit "+path);
 u.complete_current=a.complete_current;u.current_identity=a.current_identity;u.complete_edits.pop();
}
need(JSON.stringify(undoD,null,2)+"\n"===before[dp],"whole derivation inverse");
for(const[path,row]of Object.entries(newD.complete_file_derivations)){let f=row.complete_parent,b=row.complete_current;
 need(same(U.identity(f),row.parent_identity)&&same(U.identity(b),row.current_identity),"both full source lineage identities "+path);
 for(const e of row.complete_edits){need(f.slice(e.offset,e.offset+e.before.length)===e.before,"forward coordinate "+path);f=f.slice(0,e.offset)+e.after+f.slice(e.offset+e.before.length);derivationEdits++;}
 for(const e of [...row.complete_edits].reverse()){need(b.slice(e.offset,e.offset+e.after.length)===e.after,"inverse coordinate "+path);b=b.slice(0,e.offset)+e.before+b.slice(e.offset+e.after.length);}
 need(f===row.complete_current&&b===row.complete_parent&&current[path]===row.complete_current,"full current source and complete lineage inversion "+path);
}
for(const cp of ["tools/public_tensor_frontend_v1/contract.json","tools/public_tensor_autograd_frontend_v1/contract.json"]){
 const a=JSON.parse(before[cp]),b=JSON.parse(after[cp]),u=JSON.parse(after[cp]);
 need(same(Object.keys(a.production_files),Object.keys(b.production_files)),"same production population "+cp);
 for(const[path,pin]of Object.entries(b.production_files)){need(typeof current[path]==="string"&&same(U.identity(current[path]),pin),"whole contract dependency "+path);
  if(!same(pin,a.production_files[path])){need(Object.hasOwn(after,path)&&same(U.identity(before[path]),a.production_files[path]),"exact before-image pin "+path);u.production_files[path]=a.production_files[path];}}
 if(b.source_derivations){need(same(b.source_derivations,U.identity(after[dp])),"complete source derivation pin");u.source_derivations=a.source_derivations;}
 need(JSON.stringify(u,null,2)+"\n"===before[cp],"whole contract identity-only inverse "+cp);
}
let workflowEdges=0;
for(const[path,e]of Object.entries(input.workflow_edits)){
 const a=JSON.parse(e.before),b=JSON.parse(e.after);need(same(Object.keys(a),Object.keys(b)),"same complete workflow source population "+path);
 for(const[name,pin]of Object.entries(b)){need(typeof current[name]==="string"&&same(U.identity(current[name]),pin),"whole workflow dependency "+name);workflowEdges++;}
 for(const d of e.changes)need(same(a[d.path],d.before)&&same(b[d.path],d.after)&&same(U.identity(before[d.path]),d.before)&&same(U.identity(current[d.path]),d.after),"complete workflow identity delta "+d.path);
 if(path.endsWith("journal.yml")){const w=JSON.parse(after[path]),s=Object.values(w.jobs).flatMap(j=>j.steps).filter(s=>s.run&&s.run.includes("\npins="));
  need(s.length===1&&s[0].run.slice(e.start,e.start+e.after.length)===e.after,"one journal map interval");
  s[0].run=s[0].run.slice(0,e.start)+e.before+s[0].run.slice(e.start+e.after.length);need(JSON.stringify(w,null,2)+"\n"===before[path],"whole original journal workflow restored");
 }else need(after[path].slice(e.start,e.start+e.after.length)===e.after&&after[path].slice(0,e.start)+e.before+after[path].slice(e.start+e.after.length)===before[path],"whole existing workflow unchanged outside its pin map "+path);
}
const wf=JSON.parse(after[".github/workflows/hia-public-tensor-proof-boundary.yml"]),command=wf.jobs.controls.steps[1].run;
need(wf.jobs.controls.steps.length===3&&same(wf.permissions,{contents:"read"})&&wf.jobs.controls["timeout-minutes"]===10,"bounded isolated read-only control workflow");
const start=command.indexOf("\npins=")+6,end=command.indexOf("\nroot=",start);need(start>=6&&end>start,"whole control pin map");
const pins=JSON.parse(command.slice(start,end));need(same(pins,input.complete_dedicated_workflow_source_pins)&&Object.keys(pins).length===50,"exact fifty current control inputs");
for(const[path,pin]of Object.entries(pins))need(typeof current[path]==="string"&&same(U.identity(current[path]),pin),"whole isolated control input "+path);
need(command.includes("python3.12 -I -S -B tools/public_tensor_proof_boundary_v1/check.py")&&wf.jobs.controls.steps[2].if==="always()","isolated CPython invocation and retained failure");
return{schema:"heptatorch.public.tensor.JSON-proof-boundary-root-source-review.v1",status:"PASS_COMPLETE_SOURCE_REPAIR_AND_PIN_INVERSES",checks,check_count:checks.length,complete_before:input.before,complete_after:input.after,whole_unique_blobs:raws.size,source_lineage_edits:derivationEdits,current_workflow_edges:workflowEdges,control_dependencies:50,production_boundary_edits:3,Runtime_CLI_Owner_HIA_and_numerical_code_changed:false,actual_CPython_controls_executed:false,archive_received:false,actual_runtime_other_fields_not_inferred:true,full_Tensor_or_PyTorch_qualification:false};
}