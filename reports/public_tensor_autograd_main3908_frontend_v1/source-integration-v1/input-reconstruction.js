function assembleAutograd3908Input(raw,coreReady,corePin,referencePin){
 const O="tools/public_tensor_autograd_frontend_v1",P="tools/public_tensor_autograd_main3908_frontend_v1";
 const core=raw.core,provided=raw.parent,parent={...provided};
 const d=JSON.parse(parent[O+"/source-derivations.json"]),c=JSON.parse(parent[O+"/contract.json"]);
 const cd=JSON.parse(core[P+"/package-derivations.json"]);
 for(const[p,row]of Object.entries(d.complete_file_derivations)){if(parent[p]!==undefined&&parent[p]!==row.complete_current)throw Error("different corrected parent "+p);parent[p]=row.complete_current;}
 for(const p of Object.keys(c.production_files))if(parent[p]===undefined){
  if(p===O+"/current-ABI.json")parent[p]=cd.complete_parent_ABI;
  else if(p.startsWith(O+"/package/")&&core[p.replace(O,P)]!==undefined)parent[p]=core[p.replace(O,P)];
  else throw Error("complete parent missing "+p);
 }
 return {parent_files:parent,core_files:core,ordinary_files:raw.ordinary,core_ready:coreReady,
   core_ready_pin:corePin,reference_ready_pin:referencePin,
   source_lineage:raw.authored["source_lineage.py"],integration_readme:raw.authored["INTEGRATION.md"]};
}