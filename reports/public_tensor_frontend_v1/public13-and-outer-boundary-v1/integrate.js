function composeTensorRoutingAndOuterBoundary(input,U){
"use strict";
const before=input.complete_before_sources,files={...before},checks=[],outer=[],edges=[],contracts=[],historyRows=[];
const json=x=>JSON.stringify(x,null,2)+"\n",eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function need(ok,label){if(!ok)throw Error("Tensor integration: "+label);checks.push(label);}
for(const [p,s]of Object.entries(input.public13_source_files)){need(p in before&&!p.startsWith(".github/"),"bound public13 "+p);files[p]=s;}
for(const r of input.outer_changes){
 const p=r.path,e=r.complete_edit;need(before[p]===r.complete_before&&eq(U.identity(before[p]),r.before_identity)&&eq(U.identity(r.complete_after),r.after_identity),"whole outer candidate "+p);
 need(before[p].slice(e.offset,e.offset+e.old.length)===e.old&&before[p].slice(0,e.offset)+e.replacement+before[p].slice(e.offset+e.old.length)===r.complete_after,"peer exact edit "+p);
 const s=files[p],at=s.indexOf(e.old);need(at>=0&&s.indexOf(e.old,at+e.old.length)<0,"unique outer boundary "+p);
 const a=s.slice(0,at)+e.replacement+s.slice(at+e.old.length);need(a.slice(0,at)+e.old+a.slice(at+e.replacement.length)===s,"whole outer inverse "+p);
 files[p]=a;outer.push({path:p,offset:at,before:e.old,after:e.replacement,before_identity:U.identity(s),after_identity:U.identity(a)});
 if(p.includes("autograd_frontend"))need(a===r.complete_after,"peer final complete source "+p);
}
const hp="tools/public_tensor_autograd_frontend_v1/source-derivations.json",h0=JSON.parse(before[hp]),h=JSON.parse(before[hp]);
need(json(h0)===before[hp],"original history representation");
for(const e of outer.filter(e=>e.path.includes("autograd_frontend"))){const r=h.complete_file_derivations[e.path];need(r.complete_current===before[e.path],"old history current "+e.path);r.complete_edits.push({offset:e.offset,before:e.before,after:e.after});r.complete_current=files[e.path];r.current_identity=U.identity(files[e.path]);r.whole_inverse_equal=true;}
for(const [p,r]of Object.entries(h.complete_file_derivations)){
 let f=r.complete_parent;for(const e of r.complete_edits){need(f.slice(e.offset,e.offset+e.before.length)===e.before,"history forward "+p);f=f.slice(0,e.offset)+e.after+f.slice(e.offset+e.before.length);}
 let v=r.complete_current;for(const e of [...r.complete_edits].reverse()){need(v.slice(e.offset,e.offset+e.after.length)===e.after,"history inverse "+p);v=v.slice(0,e.offset)+e.before+v.slice(e.offset+e.after.length);}
 need(f===r.complete_current&&v===r.complete_parent&&f===files[p]&&eq(U.identity(f),r.current_identity)&&eq(U.identity(v),r.parent_identity),"whole historical source "+p);
 historyRows.push({path:p,edits:r.complete_edits.length,parent:r.parent_identity,current:r.current_identity,whole_forward_equal:true,whole_inverse_equal:true});
}
const hi=JSON.parse(json(h));for(const e of outer.filter(e=>e.path.includes("autograd_frontend")))hi.complete_file_derivations[e.path]=h0.complete_file_derivations[e.path];
need(json(hi)===before[hp],"whole history inverse");files[hp]=json(h);
if(input.complete_control_after!==null){const p="tools/public_tensor_proof_boundary_v1/check.py";need(typeof input.complete_control_after==="string"&&input.complete_control_after!==before[p],"new complete control source");files[p]=input.complete_control_after;}
for(const cp of ["tools/public_tensor_frontend_v1/contract.json","tools/public_tensor_autograd_frontend_v1/contract.json"]){
 const c0=JSON.parse(before[cp]),c=JSON.parse(before[cp]);need(json(c0)===before[cp],"contract representation "+cp);
 for(const [p,pin]of Object.entries(c.production_files)){need(eq(U.identity(before[p]),pin),"old complete production pin "+p);c.production_files[p]=U.identity(files[p]);if(!eq(pin,c.production_files[p]))contracts.push({contract:cp,path:p,before:pin,after:c.production_files[p]});}
 const pkg=cp.slice(0,-"contract.json".length)+"package/";
 for(const [p,pin]of Object.entries(c.installed_package)){need(eq(U.identity(before[pkg+p]),pin),"old installed pin "+p);c.installed_package[p]=U.identity(files[pkg+p]);}
 if(Object.hasOwn(c,"source_derivations"))c.source_derivations=U.identity(files[hp]);files[cp]=json(c);
 const ci=JSON.parse(files[cp]);ci.production_files=c0.production_files;ci.installed_package=c0.installed_package;if(Object.hasOwn(ci,"source_derivations"))ci.source_derivations=c0.source_derivations;need(json(ci)===before[cp],"whole contract inverse "+cp);
}
const changed=Object.keys(files).filter(p=>!p.startsWith(".github/")&&files[p]!==before[p]);
function pins(s,path,reverse){
 let maps=0;
 const next=s.replace(/^([ \t]*pins ?= ?)(\{[^\n]*\})(\r?)$/gm,(whole,prefix,raw,suffix)=>{
  let map;try{map=JSON.parse(raw);}catch{return whole;}
  const paths=changed.filter(p=>Object.hasOwn(map,p));if(!paths.length)return whole;maps++;const out={...map};
  for(const p of paths){const a=U.identity(reverse?files[p]:before[p]),b=U.identity(reverse?before[p]:files[p]);need(eq(map[p],a),"whole workflow "+(reverse?"after ":"before ")+path+" "+p);out[p]=b;if(!reverse)edges.push({workflow:path,path:p,before:a,after:b});}
  return prefix+JSON.stringify(out)+suffix;
 });return{next,maps};
}
function workflow(s,p,reverse){if(!s.startsWith("{"))return pins(s,p,reverse);const w=JSON.parse(s);need(json(w)===s,"JSON workflow representation "+p);let maps=0;for(const j of Object.values(w.jobs))for(const step of j.steps||[])if(typeof step.run==="string"){const r=pins(step.run,p,reverse);step.run=r.next;maps+=r.maps;}return{next:json(w),maps};}
for(const p of input.workflow_paths){const a=workflow(before[p],p,false),v=workflow(a.next,p,true);need(a.maps===1&&v.maps===1&&v.next===before[p],"whole workflow inverse "+p);files[p]=a.next;}
const out=Object.fromEntries(Object.keys(files).filter(p=>files[p]!==before[p]).map(p=>[p,files[p]]));
need(outer.length===3&&historyRows.length===Object.keys(h0.complete_file_derivations).length,"all three boundaries and all history retained");
return{files:out,proof:{schema:"heptatorch.public13-and-complete-outer-JSON-boundary-integration.v1",status:"PASS_COMPLETE_SOURCE_COMPOSITION_ONLY",complete_checks:checks,check_count:checks.length,complete_outer_edits:outer,complete_source_history:historyRows,complete_contract_pin_edges:contracts,complete_workflow_pin_edges:edges,complete_changed_source_pins:Object.fromEntries(Object.entries(out).map(([p,s])=>[p,{before:U.identity(before[p]),after:U.identity(s)}])),complete_unchanged_source_pins:Object.fromEntries(Object.keys(before).filter(p=>files[p]===before[p]).map(p=>[p,U.identity(before[p])])),CPython_control_source_integrated:input.complete_control_after!==null,CPython_executed:false,native_executed:false,original_native_images_Owner_limits_fixtures_and_observers_unchanged:true,full_frontend_qualified:false,global_coverage_counts_changed:false}};
}