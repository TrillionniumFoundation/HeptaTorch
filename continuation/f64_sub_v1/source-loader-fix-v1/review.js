function reviewSub12SourceLoaderFix(input,bodies,H) {
  const checks=[],reads=[],models=[];
  function need(ok,label){if(!ok)throw Error("Sub12 loader review: "+label);checks.push(label);}
  function stable(x){return Array.isArray(x)?x.map(stable):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,stable(x[k])])):x;}
  const same=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b));
  const triple=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  function read(p){const raw=bodies[p.path];need(typeof raw==="string"&&same(H.identity(raw),triple(p)),"whole input "+p.path);reads.push(p);return raw;}
  need(input.schema==="heptatorch.f64-sub.loader-fix-review-input.v1","fixed review schema");
  const proof=JSON.parse(read(input.roles.inverse)),D=JSON.parse(read(input.roles.old_diagnostic)),T=JSON.parse(read(input.roles.old_typed));
  const base=read(input.roles.original_physical_common),changed={};
  for(const row of proof.changes){
    need(same(H.identity(row.complete_before),triple(row.before)),"whole before "+row.role);
    need(same(H.identity(row.complete_after),triple(row.after)),"whole after "+row.role);
    let f=row.complete_before,r=row.complete_after;
    for(const e of row.edits){need(f.split(e.before).length===2,"unique forward "+row.role);f=f.replace(e.before,e.after);}
    for(const e of [...row.edits].reverse()){need(r.split(e.after).length===2,"unique inverse "+row.role);r=r.replace(e.after,e.before);}
    need(f===row.complete_after&&r===row.complete_before,"entire forward and inverse "+row.role);changed[row.role]=row;
  }
  need(same(Object.keys(changed).sort(),["builder","check_source","common","protocol"]),"four source successors only");
  const oldP=JSON.parse(changed.protocol.complete_before),newP=JSON.parse(changed.protocol.complete_after);
  function fixed(raw){return JSON.parse(raw.slice("const FIXED=".length,raw.indexOf(";\n")));}
  const oldF=fixed(changed.builder.complete_before),newF=fixed(changed.builder.complete_after);
  need(same(oldF,oldP.fixed)&&same(newF,newP.fixed),"whole builder/protocol fixed maps");
  const restored=JSON.parse(JSON.stringify(newF));
  for(const role of ["common","check_source"]){
    const index=restored.production.findIndex(p=>p.path===changed[role].path);
    need(same(restored.production[index],changed[role].after),"new fixed code pin "+role);
    restored.production[index]=changed[role].before;
  }
  need(same(restored,oldF),"all other fixed sources unchanged");
  need(changed.builder.complete_after.slice(changed.builder.complete_after.indexOf(";\n"))===
       changed.builder.complete_before.slice(changed.builder.complete_before.indexOf(";\n")),"entire diagnostic builder function unchanged");
  const after=changed.common.complete_after;
  need(after.includes('return env["inputs"].module(requested_path,pins[role],name)'),"actual requested Path reaches physical module loader");
  const tail=raw=>raw.slice(raw.indexOf('    prior=sys.modules.get("common")\n'),raw.indexOf("\ndef dependencies"));
  need(tail(after).replace("module(requested_path,pins[role],name)","module(path,pins[role],name)")===tail(changed.common.complete_before),
       "alias restoration and original exception propagation unchanged");
  need(base.includes('wanted = dict(bytes=expected["bytes"], sha256=expected["sha256"])')&&
       base.includes('need(self.read(path, expected) == raw, "entire imported source remains stable")'),
       "original whole reader projects strong pair and rereads full source");
  const src=changed.check_source.complete_after;
  need(src.includes('module_controls(env,report)\n        pin=d["module_roles"]["worker"]')&&src.includes("C.need(len(rows)==18"),
       "18 targeted controls precede actual worker import");
  need(src.includes('len(report["complete_controls"])==6')&&src.includes('worker.source_inputs(diagnostic_sha,backend)')&&
       src.includes('for backend in ("native","reference"):'),"six original refusals and both real source branches preserved");
  for(const p of input.unchanged_production){read(p);need(same(newF.production.find(x=>x.path===p.path),p),"unchanged numerical/procedure source "+p.path);}
  need(D.population===12&&D.comparisons===24&&D.processes===4&&same(D.timeouts,{source:600,native:600,reference:600}),"12/24/4/600 unchanged");
  need(T.combined_population.cases===126&&T.combined_population.total_comparisons===252&&T.combined_population.fresh_supervised_processes===10,"original126 unchanged");
  const env={config:T,diagnostic:D},copy=x=>JSON.parse(JSON.stringify(x));
  function merge(v){
    const result={};
    for(const origin of ["config","diagnostic"])for(const group of ["basis_files","production_files"]){
      const map=v[origin][group];
      if(!map||Array.isArray(map)||typeof map!=="object")throw Error("map");
      for(const [path,p] of Object.entries(map)){
        if(typeof path!=="string"||!path||path[0]==="/"||path.includes("\\")||path.split("/").some(x=>!x||x==="."||x===".."))throw Error("path");
        if(!p||Array.isArray(p)||typeof p!=="object"||!Number.isSafeInteger(p.bytes)||p.bytes<0)throw Error("size");
        for(const [field,width] of [["sha256",64],["blob_sha",40]])if(field==="sha256"||Object.hasOwn(p,field))
          if(typeof p[field]!=="string"||p[field].length!==width||!/^[0-9a-f]+$/.test(p[field]))throw Error(field);
        if(Object.hasOwn(p,"path")&&p.path!==path)throw Error("pin path");
        if(Object.hasOwn(p,"name")&&(typeof p.name!=="string"||!p.name))throw Error("name");
        const q={...p,path};
        if(Object.hasOwn(result,path)){
          for(const [k,x] of Object.entries(q))if(Object.hasOwn(result[path],k)&&!same(result[path][k],x))throw Error("conflict "+k);
          Object.assign(result[path],q);
        }else result[path]=q;
      }
    }
    return result;
  }
  function pass(name,detail){models.push({name,passed:true,classification:"NON_NATIVE_JS_DECLARATION_MODEL",detail});}
  function reject(name,v){try{merge(v);}catch(e){pass(name,{error:{type:e.name,message:e.message}});return;}throw Error("missing rejection "+name);}
  const typed={...T.basis_files,...T.production_files},diag={...D.basis_files,...D.production_files};
  const overlap=Object.keys(diag).filter(p=>Object.hasOwn(typed,p)).sort();
  const overlapRows=overlap.map(path=>({path,complete_typed_pin:typed[path],complete_diagnostic_pin:diag[path],
    same_strong_identity:same(triple(typed[path]),triple(diag[path])),old_dict_equal:same(typed[path],diag[path])}));
  need(overlapRows.length===3&&overlapRows.every(x=>x.same_strong_identity&&!x.old_dict_equal),"actual three representation-only collisions");
  const original=JSON.stringify(env),merged=merge(env),selected=overlap[0],group=Object.hasOwn(D.basis_files,selected)?"basis_files":"production_files";
  need(Object.keys(merged).length===45,"complete actual45 union");
  for(const origin of ["config","diagnostic"])for(const g of ["basis_files","production_files"])
    for(const [path,p] of Object.entries(env[origin][g]))need(Object.entries(p).every(([k,x])=>same(merged[path][k],x)),"all fields retained "+path);
  pass("actual45-union",{paths:45});
  let v=copy(env);delete v.diagnostic[group][selected].path;delete v.diagnostic[group][selected].blob_sha;
  need(same(merge(v),merged),"missing optional duplicate fields preserve existing strong identity");pass("optional-fields",{});
  v=copy(env);for(const o of ["config","diagnostic"])for(const g of ["basis_files","production_files"])v[o][g]=Object.fromEntries(Object.entries(v[o][g]).reverse());
  need(same(merge(v),merged),"order-independent maps");pass("reordered",{});
  for(const field of ["bytes","sha256","blob_sha","path"]){
    v=copy(env);const p=v.diagnostic[group][selected];
    if(field==="bytes")p[field]++;else if(field==="path")p[field]+=".wrong";else p[field]=(p[field][0]==="0"?"1":"0")+p[field].slice(1);
    reject("conflict-"+field,v);
  }
  for(const [label,edit] of [["missing-size",p=>delete p.bytes],["bad-sha",p=>p.sha256="bad"],["bad-git",p=>p.blob_sha="bad"],["bool-size",p=>p.bytes=true]]){
    v=copy(env);edit(v.diagnostic[group][selected]);reject(label,v);
  }
  v=copy(env);let key=Object.keys(v.config.basis_files)[0];v.config.production_files[key]={...v.config.basis_files[key],bytes:v.config.basis_files[key].bytes+1};reject("internal-original-conflict",v);
  v=copy(env);const [path,pin]=Object.entries(v.diagnostic.basis_files).find(([,p])=>p.name);v.config.basis_files[path]={...pin,name:pin.name+".wrong"};reject("unit-name-conflict",v);
  v=copy(env);v.diagnostic[group]["../outside.py"]={...v.diagnostic[group][selected],path:"../outside.py"};delete v.diagnostic[group][selected];reject("bad-map-path",v);
  need(JSON.stringify(env)===original,"complete original declarations unmodified");
  const requested=D.module_roles.worker.path,oldShadow=Object.keys(D.production_files).at(-1);
  need(oldShadow==="tests/public_tensor_f64_sub_v1/check_source.py"&&requested.endsWith("/worker.py")&&oldShadow!==requested,"actual shadowed path differs from worker");
  return {schema:"heptatorch.f64-sub.loader-fix-review-return.v1",status:"PASS_FINITE_SOURCE_REVIEW_ONLY",
    actual_CPython:false,actual_native:false,actual_Torch:false,python_controls_authored_not_executed:18,original_refusals:6,
    checks:checks.length,complete_checks:checks,complete_inputs:reads,complete_model_results:models,
    complete_actual_overlap:overlapRows,complete_merged_source_pins:merged,
    actual_shadow:{requested,oldShadow},actual_new_diagnostic_generated:false};
}
