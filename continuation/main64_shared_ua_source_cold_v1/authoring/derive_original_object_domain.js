function deriveOriginalObjectDomain(C, source82, manifest) {
 "use strict";
 const need=(x,m)=>{if(!x)throw Error(m);};
 const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
 const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const exact=(o,k)=>o&&typeof o==="object"&&!Array.isArray(o)&&same(Object.keys(o).sort(),[...k].sort());
 const root="tools/current_runtime/source",prefix=root+"/units/",runtime=root+"/runtime.hepta";
 const relative=s=>need(typeof s==="string"&&s.length&&!s.startsWith("/")&&!s.includes("\\")&&s.split("/").every(x=>x&&x!=="."&&x!==".."),"exact relative path");
 const id2=p=>{need(p&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),"whole2ID");return{bytes:p.bytes,sha256:p.sha256};};
 const pin3=p=>{const v=id2(p);need(/^[0-9a-f]{40}$/.test(p.blob_sha),"whole Git ID");return{blob_sha:p.blob_sha,...v};};
 need(same(C.build_counts,{complete_core_bodies_matched:4211,functions:4211,units_planned:52}),"original4211/52");
 need(Object.keys(C.after_source70).length===70&&Object.keys(C.products).length===56,"whole original70/56");
 for(const table of[C.after_source70,C.products])for(const[p,v]of Object.entries(table)){relative(p);need(exact(v,["bytes","sha256"])&&same(v,id2(v)),"whole original identity");}
 const original={};
 for(const[path,source]of Object.entries(C.after_source70)){
  if(!path.startsWith(prefix))continue;
  need(path.endsWith(".hepta"),"hepta unit");
  const name=path.slice(prefix.length,-6);
  need(/^[A-Za-z_][A-Za-z0-9_]*$/.test(name)&&!Object.hasOwn(original,name),"unique original unit");
  original[name]={source_path:path,source,object:C.products[name+".o"]};
 }
 need(Object.keys(original).length===52&&same(Object.keys(C.products).sort(),Object.keys(original).map(n=>n+".o").concat(["heptatorch","link.request.bin","manifest.json","runtime.hepta"]).sort()),"whole52 object bijection");
 need(Object.keys(C.limits).length===14&&C.limits.objects===64,"original14/64 cap");
 for(const k of["compiler","linker"])need(exact(C[k],["bytes","sha256"])&&same(C[k],id2(C[k])),"original whole tool");
 need(Object.keys(source82).length===82,"whole82");
 for(const[p,v]of Object.entries(source82)){relative(p);need(exact(v,["blob_sha","bytes","sha256"])&&same(v,pin3(v)),"whole current3ID");}
 need(exact(manifest,["name","schema","runtime","units"])&&manifest.schema==="heptatorch.complete-runtime-source.v1"&&typeof manifest.name==="string"&&manifest.name&&Array.isArray(manifest.units)&&manifest.units.length===64,"whole64 manifest");
 const rt=manifest.runtime;
 need(exact(rt,["blocks","functions","instructions","path","sha256"])&&rt.path==="runtime.hepta"&&rt.sha256===source82[runtime].sha256&&["functions","blocks","instructions"].every(k=>Number.isSafeInteger(rt[k])&&rt[k]>0),"aggregate/census identity");
 const names=new Set(),paths=new Set(),rows=[];
 for(const u of manifest.units){
  need(exact(u,["name","path","sha256"])&&/^[A-Za-z_][A-Za-z0-9_]*$/.test(u.name)&&!names.has(u.name)&&u.path==="units/"+u.name+".hepta","unique unit manifest");
  relative(u.path);const path=root+"/"+u.path;
  need(source82[path]&&!paths.has(path)&&source82[path].sha256===u.sha256,"unit descriptor matches manifest");
  names.add(u.name);paths.add(path);rows.push({name:u.name,source_path:path,source:source82[path]});
 }
 need(same([...paths].sort(),Object.keys(source82).filter(p=>p.startsWith(prefix)).sort()),"all and only64 source units");
 need(Object.keys(original).every(n=>names.has(n)),"no original52 omitted");
 need(same(Object.keys(source82).filter(p=>!p.startsWith(prefix)).sort(),Object.keys(C.after_source70).filter(p=>!p.startsWith(prefix)).sort()),"exact original18 nonunit paths");
 const unchanged={},changed={},added={};
 for(const row of rows){
  const n=row.name,p=row.source_path,source=row.source;
  if(!Object.hasOwn(original,n)){added[n]={source_path:p,source,original_object_expectation:null};continue;}
  const prior=original[n];need(p===prior.source_path,"original unit exact path");
  if(same(id2(source),prior.source))unchanged[n]={source_path:p,source,object:prior.object};
  else changed[n]={source_path:p,source,original_source:prior.source,historical_original_object:prior.object,original_object_expectation:null};
 }
 const changed_units=rows.filter(r=>!Object.hasOwn(unchanged,r.name)).map(r=>r.name);
 need(Object.keys(unchanged).length+Object.keys(changed).length===52&&Object.keys(unchanged).length+changed_units.length===64&&Object.keys(changed).length+Object.keys(added).length===changed_units.length,"exhaustive disjoint domain");
 return{manifest_unit_order:rows.map(r=>r.name),all_original_source52:original,unchanged_original_objects:unchanged,changed_original_units:changed,new_units:added,original_object_names:rows.filter(r=>Object.hasOwn(unchanged,r.name)).map(r=>r.name),changed_units,counts:{original_units:52,current_units:64,unchanged_original_objects:Object.keys(unchanged).length,changed_original_units:Object.keys(changed).length,new_units:Object.keys(added).length,without_original_object_equality:changed_units.length,omitted_original_units:0},all_eligible_original_object_gates_retained:true,original_compiler:C.compiler,original_linker:C.linker,original14_limits:C.limits,new_object_sizes_inferred:false,native_image_size_inferred:false,compiled_objects_observed:false,qualification_transferred:false};
}
