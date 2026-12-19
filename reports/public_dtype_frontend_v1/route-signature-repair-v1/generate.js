function composePublicDtypeLoaderSignatureRepair(input,U){
  const checks=[],ledger=[],files={},id=U.identity,canon=x=>JSON.stringify(x);
  function need(ok,label){checks.push({check:label,pass:!!ok});if(!ok)throw Error(label);}
  function same(a,b){return canon(a)===canon(b);}
  function occurrences(s,part){if(!part)return 0;return s.split(part).length-1;}
  need(input.schema==="heptatorch.public-dtype-route.signature-repair.input.v1","exact complete repair input schema");
  need(input.baseline_commit==="56e7b9f5063ebb21828f9084cea124304e77ad0b"&&input.failed_source_commit==="c4f1a0488f6a2093b6b2c2ac7ac4f39620f1d280","current and actual failing source ancestors fixed");
  const expected={
    "tests/public_dtype_frontend_v1/route.py":{bytes:8436,sha256:"35d2259efa02c0f97566cd0dfb25db0d496d2187f6b8878e0ecaf51e839d7c2b"},
    "tests/public_dtype_frontend_v1/check.py":{bytes:7349,sha256:"e3189110a4f4e7050ec46874306cd68cc2c01dabcb6d58e420839ae09ecca572"},
    "tools/public_dtype_frontend_v1/source-contract.json":{bytes:29348,sha256:"b0d035b715254bb5000f870a5c4f33a2d9d62daf3edb75fae724a0de1318545b"},
    ".github/workflows/hia-public-dtype-frontend.yml":{bytes:78407,sha256:"03dbf28fc3460eededeae74215866cf63dc5c8a99a9b92e0d7207df646cdf746"},
    "tools/public_tensor_frontend_v1/contract.json":{bytes:14386,sha256:"a3b2f480d058a3ceceb7df398c3f63099df1128e2602e31e13b4ede0c45f05d6"},
    ".github/workflows/hia-public-tensor-frontend.yml":{bytes:133051,sha256:"105ebb45a57d35fab0f92ea5fb35c4bd5cf142409ab8d1f3c75196bc0e4bf847"},
    "tools/public_tensor_autograd_frontend_v1/contract.json":{bytes:22396,sha256:"f8b7f4cde91bf64457199ad70861bfc160fc9c153b71309b10fd2ba43a5b85ad"},
    ".github/workflows/hia-public-tensor-autograd-frontend.yml":{bytes:141512,sha256:"59c3542f0967a4270e8b4d07e7238b7544908d715fd06ac2eed0d8484c73c0b2"}
  };
  need(same(Object.keys(input.complete_before_files).sort(),Object.keys(expected).sort()),"only eight explicit production before-images");
  for(const [path,pin] of Object.entries(expected)){const f=input.complete_before_files[path];need(typeof f.raw==="string"&&same(id(f.raw),pin),"complete fixed before-image "+path);files[path]=f.raw;}
  for(const [path,f] of Object.entries(input.complete_same_sources)){need(typeof f.raw==="string"&&same(id(f.raw),{bytes:f.bytes,sha256:f.sha256}),"complete unmodified dependency "+path);}
  function change(path,next,reason){
    const old=files[path];need(typeof old==="string"&&typeof next==="string"&&next!==old,"nonempty exact edit "+reason);
    let a=0,s=0;while(a<old.length&&a<next.length&&old[a]===next[a])a++;
    while(s<old.length-a&&s<next.length-a&&old[old.length-1-s]===next[next.length-1-s])s++;
    let lo=Math.max(0,a-80),oe=Math.min(old.length,old.length-s+80),ne=Math.min(next.length,next.length-s+80);
    while(occurrences(old,old.slice(lo,oe))!==1||occurrences(next,next.slice(lo,ne))!==1){lo=Math.max(0,lo-80);oe=Math.min(old.length,oe+80);ne=Math.min(next.length,ne+80);}
    const before=old.slice(lo,oe),after=next.slice(lo,ne);
    need(old.slice(0,lo)+after+old.slice(oe)===next,"complete forward "+reason);
    need(next.replace(after,before)===old,"complete global inverse "+reason);
    need(next.slice(0,lo)+before+next.slice(ne)===old,"complete coordinate inverse "+reason);
    ledger.push({path,reason,offset:lo,before,after,before_identity:id(before),after_identity:id(after),whole_before:id(old),whole_after:id(next)});
    files[path]=next;
  }
  const rp="tests/public_dtype_frontend_v1/route.py",cp="tests/public_dtype_frontend_v1/check.py";
  for(const [path,edits] of [[rp,[input.route_edit]],[cp,input.check_edits]]){
    for(const e of edits){const old=files[path];need(occurrences(old,e.before)===1&&old.slice(e.offset,e.offset+e.before.length)===e.before,"authored exact source anchor "+path);change(path,old.slice(0,e.offset)+e.after+old.slice(e.offset+e.before.length),"whole original source derivation "+path);}
  }
  need(same(id(files[rp]),{bytes:8959,sha256:"7a83895d8e9703c59278f2c29a2b7b23564591118328a09bcf5db0ecbb2f7a21"}),"exact repaired dual-hook route");
  need(same(id(files[cp]),{bytes:12960,sha256:"468c74059e755d1544bb30a1d9e03b5bdbb34545c99c3b84720d5a67cafe33a8"}),"exact original-signature regression source");
  const dp="tools/public_dtype_frontend_v1/source-contract.json";
  const dc=JSON.parse(files[dp]),dcBefore=JSON.parse(files[dp]);
  need(JSON.stringify(dc,null,2)+"\n"===files[dp],"dtype contract existing serialization exact");
  need(Object.keys(dc.production_files).length===13,"all thirteen original dtype production members retained");
  for(const [path,pin] of Object.entries(dc.production_files)){
    const raw=input.complete_before_files[path]?.raw??input.complete_same_sources[path]?.raw;
    need(typeof raw==="string"&&same(id(raw),pin),"whole original dtype production source "+path);
  }
  dc.production_files[rp]=id(files[rp]);dc.production_files[cp]=id(files[cp]);
  change(dp,JSON.stringify(dc,null,2)+"\n","dtype contract only route and source-check whole identities");
  for(const [key,value] of Object.entries(dcBefore))if(key!=="production_files")need(same(dc[key],value),"original dtype contract field unchanged "+key);
  for(const [path,pin] of Object.entries(dcBefore.production_files))if(![rp,cp].includes(path))need(same(dc.production_files[path],pin),"unmodified dtype production pin "+path);
  function patchWorkflow(path,updates,label){
    const old=files[path],lines=old.split("\n"),candidates=[];
    for(let i=0;i<lines.length;i++){
      const match=lines[i].match(/^(\s+pins = )(\{.*\})$/);
      if(!match)continue;
      const value=JSON.parse(match[2]);
      if(Object.keys(updates).every(k=>Object.hasOwn(value,k)))candidates.push({i,match,value});
    }
    need(candidates.length===1,"one exact workflow whole pin map "+label);
    const x=candidates[0];need(JSON.stringify(x.value)===x.match[2],"original compact pin-map representation "+label);
    const before=JSON.parse(x.match[2]);
    for(const [key,pin] of Object.entries(updates)){need(same(x.value[key],expected[key]),"old direct workflow pin "+label+" "+key);x.value[key]=pin;}
    need(same(Object.keys(x.value),Object.keys(before)),"unchanged complete pin-map domain "+label);
    for(const [key,pin] of Object.entries(before))if(!Object.hasOwn(updates,key))need(same(x.value[key],pin),"unchanged workflow pin "+label+" "+key);
    lines[x.i]=x.match[1]+JSON.stringify(x.value);
    change(path,lines.join("\n"),"whole existing workflow pin map "+label);
  }
  const dw=".github/workflows/hia-public-dtype-frontend.yml";
  patchWorkflow(dw,{[rp]:id(files[rp]),[cp]:id(files[cp]),[dp]:id(files[dp])},"dtype");
  const maps=[];
  for(const kind of ["tensor","tensor_autograd"]){
    const contract="tools/public_"+kind+"_frontend_v1/contract.json";
    const workflow=".github/workflows/hia-public-"+kind.replaceAll("_","-")+"-frontend.yml";
    const before=JSON.parse(files[contract]),after=JSON.parse(files[contract]);
    need(JSON.stringify(before,null,2)+"\n"===files[contract],"original "+kind+" contract exact format");
    need(Object.keys(before.complete_original_dtype_files).length===15,"all fifteen original dtype prerequisites "+kind);
    for(const path of [rp,cp,dp,dw]){need(same(before.complete_original_dtype_files[path],expected[path]),"old full dtype prerequisite "+kind+" "+path);after.complete_original_dtype_files[path]=id(files[path]);}
    for(const [key,value] of Object.entries(before))if(key!=="complete_original_dtype_files")need(same(after[key],value),"unchanged entire "+kind+" contract field "+key);
    for(const [path,pin] of Object.entries(before.complete_original_dtype_files))if(![rp,cp,dp,dw].includes(path))need(same(after.complete_original_dtype_files[path],pin),"unchanged "+kind+" dtype prerequisite "+path);
    change(contract,JSON.stringify(after,null,2)+"\n","only four complete "+kind+" dtype prerequisite identities");
    patchWorkflow(workflow,{[rp]:id(files[rp]),[cp]:id(files[cp]),[dp]:id(files[dp])},kind+" dtype");
    patchWorkflow(workflow,{[contract]:id(files[contract])},kind+" own contract");
    maps.push({kind,contract,workflow,complete_dtype_prerequisites:after.complete_original_dtype_files});
  }
  const inverse={...files};
  for(const e of [...ledger].reverse()){
    need(same(id(inverse[e.path]),e.whole_after),"full final inverse stage identity "+e.reason);
    need(occurrences(inverse[e.path],e.after)===1,"unique final global inverse anchor "+e.reason);
    const a=inverse[e.path].replace(e.after,e.before),b=inverse[e.path].slice(0,e.offset)+e.before+inverse[e.path].slice(e.offset+e.after.length);
    need(a===b&&same(id(a),e.whole_before),"full final inverse both forms "+e.reason);inverse[e.path]=a;
  }
  for(const path of Object.keys(files))need(inverse[path]===input.complete_before_files[path].raw,"whole final recovered original file "+path);
  const workflows=[];
  for(const [path,count] of [[dw,32],[".github/workflows/hia-public-tensor-frontend.yml",52],[".github/workflows/hia-public-tensor-autograd-frontend.yml",57]]){
    function steps(raw){const s=raw.indexOf("    steps:\n");need(s>=0,"original steps marker "+path);return [...raw.slice(s).matchAll(/^      -(?:$| name: .*$)/gm)].map(m=>m.index+s);}
    const old=input.complete_before_files[path].raw,oa=steps(old),na=steps(files[path]);need(oa.length===count&&na.length===count,"all original workflow steps preserved "+path);
    workflows.push({path,steps:count,before:id(old),after:id(files[path]),only_source_pin_maps_changed:true});
  }
  return {schema:"heptatorch.public-dtype-route.signature-repair.composition.v1",status:"PASS_SOURCE_COMPOSITION_ONLY",source_only:true,baseline_commit:input.baseline_commit,actual_original_failure:input.actual_original_failure,complete_files:files,complete_edits:ledger,complete_workflow_bindings:workflows,complete_tensor_prerequisite_bindings:maps,checks,check_count:checks.length,original_objects_arguments_pickle_assertions_modified:false,original_observer_modules_modified:false,normal_values_or_Runtime_modified:false,original_native_or_Owner_modified:false,actual_CPython_regression_controls_executed:false,actual_new_workflow_executed:false,original_failure_reclassified:false};
}