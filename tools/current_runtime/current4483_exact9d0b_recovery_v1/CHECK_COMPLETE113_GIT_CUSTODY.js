function checkComplete9d0bGitCustody(input, deps) {
  "use strict";
  function need(x,m){if(!x)throw Error(m);}
  function pin(raw){const b=deps.bytes(raw);return{bytes:b.length,sha256:deps.sha256(b),git_blob_sha:deps.gitBlobSHA1(b),CRC:deps.crc32(b)};}
  function match(raw,want,label){need(typeof raw==="string",label+": complete UTF-8 body");const got=pin(raw);for(const k of ["bytes","sha256","git_blob_sha","CRC"])if(want[k]!==undefined)need(got[k]===want[k],label+": "+k);return got;}
  const index=input.index,transport=input.transport;
  need(index.members.length===113&&new Set(index.members.map(x=>x.path)).size===113,"complete unique113 paths");
  need(transport.parts.length===30,"complete30 runtime fragments");
  const pieces=[];let offset=0;
  for(let i=0;i<30;i++){
    const row=transport.parts[i];
    need(row.index===i&&row.offset===offset,"ordered contiguous fragment "+i);
    need(row.name==="runtime-parts/part-"+String(i).padStart(3,"0")+".txt","exact fragment path "+i);
    const raw=input.bodies[row.git_blob_sha];match(raw,row,"complete Git fragment "+i);pieces.push(raw);offset+=row.bytes;
    need(row.bytes===(i===29?468051:524288),"exact original fragment length "+i);
  }
  need(offset===15672403,"complete runtime length");
  const runtime=pieces.join("");match(runtime,transport.runtime,"whole original runtime from all Git fragments");
  const runtimePath="source82/tools/current_runtime/source/runtime.hepta";
  const rows=[];
  for(const row of index.members){
    need(row.path&&!row.path.startsWith("/")&&!row.path.includes("\\")&&row.path.split("/").every(x=>x&&x!=="."&&x!==".."),"ordinary exact package member path");
    const raw=row.path===runtimePath?runtime:input.bodies[row.git_blob_sha];
    rows.push({path:row.path,...match(raw,row,"original complete package member "+row.path),custody:row.path===runtimePath?"all30_complete_Git_fragments_and_full_inverse":"complete_direct_Git_body"});
  }
  need(rows.reduce((s,x)=>s+x.bytes,0)===33004157,"exact complete original logical byte census");
  need(new Set(rows.map(x=>x.git_blob_sha)).size===102,"exact original unique body census");
  need(rows.filter(x=>x.path.includes("/source/units/")).length===64,"complete64 unit files");
  const profile=JSON.parse(input.bodies[index.members.find(x=>x.path==="PROFILE.json").git_blob_sha]);
  const parentProfile=input.parent_profile;
  const expectedFilePaths=index.members.map(x=>x.path).filter(x=>!["PROFILE.json","tools/current_runtime/build.py","tools/stack_budget/inspect_stack.py"].includes(x));
  need(Object.keys(profile.files).length===110&&expectedFilePaths.every(p=>Object.hasOwn(profile.files,p)),"complete110 profile source member roles");
  for(const path of expectedFilePaths){const original=index.members.find(x=>x.path===path);need(profile.files[path].bytes===original.bytes&&profile.files[path].sha256===original.sha256,"profile exact byte role "+path);}
  need(JSON.stringify(profile.original14_limits)===JSON.stringify(parentProfile.original14_limits),"original fourteen complete limits retained");
  need(profile.runtime_qualified===false&&profile.full_pytorch_rewrite_complete===false&&profile.source_origin_index===null&&profile.expected_native_sha256===null,"no transferred model or SOURCE/native admission");
  return{schema:"heptatorch.complete113-git-custody.whole-byte-check.v1",status:"PASS_ALL113_WHOLE_GIT_SOURCE_BODIES_AND_RUNTIME_FRAGMENT_INVERSE",files:113,logical_bytes:33004157,unique_bodies:102,units:64,profile_members:110,runtime:transport.runtime,rows,original14_limits:profile.original14_limits,full_SOURCE_admission:null,models_executed:false,native_executed:false,H_process_started:false};
}