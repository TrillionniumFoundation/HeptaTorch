function assemble(raw,h) {
  const need=(ok,m)=>{if(!ok)throw Error(m);};
  const pin=s=>{need(typeof s==="string","UTF8 source string");const b=h.utf8(s);return{bytes:b.length,sha256:h.sha256(b),git_blob_sha1:h.gitBlob(b)};};
  const equalPin=(s,w,label)=>{const p=pin(s);need(p.bytes===w.bytes&&p.sha256===w.sha256&&p.git_blob_sha1===w.git_blob_sha1,label);return p;};
  const corePin={bytes:2275136,sha256:"b7762bc242841907147e52530c8a63239fd50ddc4762ff31c81dd2f252270f11",git_blob_sha1:"4dd8e5a147e654f3cecfcba2ff191b4ca7380431"};
  const smallPin={bytes:1569004,sha256:"913e08ea75a237db46f205535ec02cffec68a39848d7a6c1cd6aa5751fad8720",git_blob_sha1:"03c5f86a236b7c0de904981c6dd83fe8e0c4f2d0"};
  equalPin(raw.core,corePin,"complete core");
  equalPin(raw.small,smallPin,"complete73 source carrier");
  const core=JSON.parse(raw.core),small=JSON.parse(raw.small);
  need(small.schema==="heptatorch.bool2044.integrated-complete-small-sources.v1","small source schema");
  need(Object.keys(small.inline_files).length===73&&Object.keys(small.external_whole_files).length===4,"complete73+4 source bodies");
  need(small.source_order.length===77&&new Set(small.source_order).size===77&&small.source_manifest.length===78,"whole source order and full78 manifest");
  const externalIds=Object.values(small.external_whole_files).map(v=>v.actual_git).sort();
  need(JSON.stringify(Object.keys(raw.external_by_git).sort())===JSON.stringify(externalIds),"exact four complete external UTF8 bodies");
  const sources={};
  for(const path of small.source_order){
    const inside=small.inline_files[path],outside=small.external_whole_files[path];
    need(Boolean(inside)!==Boolean(outside),"exclusive whole body role "+path);
    const row=inside||outside,s=inside?inside.text:raw.external_by_git[outside.actual_git];
    equalPin(s,row,"complete source "+path);
    const want=core.expected[path];
    need(want&&want[0]===row.bytes&&want[1]===row.sha256,"frozen source manifest "+path);
    sources[path]=s;
  }
  need(Object.keys(core.expected).length===78,"exact78 source inputs");
  const manifestPaths=new Set();
  for(const row of small.source_manifest){
    need(!manifestPaths.has(row.path),"duplicate source manifest path");manifestPaths.add(row.path);
    const want=core.expected[row.path];need(want&&want[0]===row.bytes&&want[1]===row.sha256,"whole catalog binding "+row.path);
    if(row.body_kind==="UTF8"){
      const body=small.inline_files[row.path]||small.external_whole_files[row.path];
      need(body&&row.git_blob_sha1===body.git_blob_sha1,"catalog actual Git "+row.path);
    }else{
      need(row.body_kind==="binary_archive"&&row.bytes===6960672&&row.sha256==="8891371c9f7415b4a954e619d44b635675a3c592c9fd6798ddc3e98f975dfad7"&&row.git_blob_sha1==="1f1f0f3bc710ffa9ff97f6d21751c6f8dd6d2ace","sole historical binary archive boundary");
      need(!Object.prototype.hasOwnProperty.call(sources,row.path),"do not fabricate archive UTF8");
    }
  }
  need(manifestPaths.size===78,"entire78 exact catalog");
  const restored={};
  for(const [key,value]of Object.entries(core)){
    need(key!=="sources","core intentionally excludes only whole source text map");
    restored[key]=value;
    if(key==="expected")restored.sources=sources;
  }
  need(Object.keys(restored.sources).length===77,"complete assembled static input");
  return restored;
}
