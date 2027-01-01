function reconstructManifests(parentIndex, currentIndex, profiles, relation, deps) {
  "use strict";
  function stable(x) { if (Array.isArray(x)) return x.map(stable); if(x&&typeof x==="object") return Object.fromEntries(Object.keys(x).sort().map(k=>[k,stable(x[k])])); return x; }
  function need(x,m){if(!x)throw Error(m);}
  need(parentIndex.members.length===113&&currentIndex.members.length===113&&relation.units.length===64,"fixed complete populations");
  need(new Set(relation.units.map(x=>x.name)).size===64,"unique ordered unit population");
  const out={};
  for (const [role,index,profile] of [["parent",parentIndex,profiles.parent],["candidate",currentIndex,profiles.candidate]]) {
    const runtime=index.members.find(x=>x.path==="source82/tools/current_runtime/source/runtime.hepta");
    const expected=index.members.find(x=>x.path==="source82/tools/current_runtime/source/manifest.json");
    need(runtime&&expected,"fixed manifest and runtime identities");
    const value={schema:"heptatorch.complete-runtime-source.v1",name:profile.name,
      runtime:{path:"runtime.hepta",sha256:runtime.sha256,functions:profile.source_counts.functions,blocks:profile.source_counts.blocks,instructions:profile.source_counts.instructions},
      units:relation.units.map(u=>{const p=index.members.find(x=>x.path==="source82/tools/current_runtime/source/units/"+u.name+".hepta");need(p,"fixed unit identity "+u.name);return{name:u.name,path:"units/"+u.name+".hepta",sha256:p.sha256};})};
    const raw=JSON.stringify(stable(value),null,2)+"\n";
    const pin=deps.pin(raw);for(const k of ["bytes","sha256","git_blob_sha","CRC"])need(pin[k]===expected[k],"exact original manifest "+role+"/"+k);
    out[role]={raw,pin};
  }
  return out;
}