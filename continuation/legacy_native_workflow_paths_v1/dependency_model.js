function classifyLegacyLiteral(row,plans) {
 const p=row.path,s=row.source,context=row.contexts.map(x=>x.exact_source_line).join("\n");
 const out=(category,paths,reason)=>({ordinal:row.ordinal,path:p,source:s,line:row.line,category,physical_current_paths:paths,reason,contexts:row.contexts});
 if(p.includes("NON_NATIVE_static_")||p.endsWith("/not_bound.py"))return out("explicit-negative-fixture-name",[],"The original SOURCE control fabricates this rejected name; no repository file is opened at this name.");
 if(p.startsWith("torch/"))return out("installed-reference-wheel-member",[],"The path is a member of the fixed independent Torch installation or an embedded upstream-source label, not a HeptaTorch checkout path. The repository wheel/lock carriers remain dependencies.");
 if(p.startsWith("_optimizer/")||p.startsWith("heptatorch/"))return out("installed-package-relative-name",[],"This literal names an installed/generated public package member. The installer, complete source-package manifest and their physical current source carriers are retained separately; current heptatorch is included only where the workflow reads/archives .frontend/heptatorch.");
 if(p==="tests/signbit/reference.py")return out("unreachable-alternative-under-current-script-guard",[],"read_reference_custody first requires the exact own state_copy_reference.py path. Its later signbit comparison cannot be true for the bound callers.");
 if(p==="tools/hia_selfhost_process_owner.py")return out("fixed-external-Hepta-checkout",[],"The importing runner inserts the separately checked out fixed upstream Hepta root and verifies this upstream helper; this is not a current HeptaTorch tools dependency.");
 if(/^tests\/public_dtype_(?:object|arguments|shared_linker)_v1\//.test(p)||p==="tools/current_runtime/public_dtype_sysv_v1/build.py"||p==="tools/current_runtime/public_dtype_object_v1/exports.hepta"||p==="tools/public_dtype_object_v1/bridge.py")return out("fixed-670904-or-installed-legacy-root",[],"The public dtype route loads these files from legacy_root, or from the package installed into that same fixed legacy root. The .frontend package source is independently retained.");
 if(s.endsWith("/check_source_nesterov_successor.py")&&p.endsWith("/optimizer_cases.py"))return out("historical-dictionary-role",[],"These are historical_complete_sources dictionary keys. The function reads the separately fixed old_pin/new_pin/proof_pin physical paths, already declared by the current contract.");
 if(p.startsWith("basis/"))return out("HERE-relative-native-basis",[s.slice(0,s.lastIndexOf("/")+1)+p],"The native toolchain resolves this literal below its own HERE directory, not below a repository-root basis directory.");
 const at=s.indexOf("/basis/parent-public/");
 if(at>=0&&/^(tools|tests)\//.test(p))return out("rebased-complete-parent-public",[s.slice(0,at+"/basis/parent-public/".length)+p],"The complete parent module executes with its original HERE/ROOT under basis/parent-public. Preserve the physical rebased component, rather than a root-level historical alias.");
 const logical=plans.find(x=>(x.value.logical_path||"")===p || (p.endsWith("/complete-plan.json")&&x.pin.path.startsWith(p)));
 if(logical){const a=logical.value.complete_ordered_parts||logical.value.ordered_parts;return out("logical-plan-rebuilt-from-parts",[logical.pin.path,...a.map(x=>x.path.startsWith("tools/")?x.path:logical.pin.path.slice(0,logical.pin.path.lastIndexOf("/")+1)+x.path)],"The checker reconstructs the complete logical plan from the exact ordered physical manifest and parts; the logical path is not a substituted current file.");}
 if(p==="tests/rankn_views/observer.py"||p==="tests/rankn_views/owner_cas.py"||p==="tests/rankn_shape_views/native_replay.py"||p==="tests/rankn_fill/")return out("bounded-original-helper-component",[p],"The complete helper contains this ordinary native entry path. Its optional standalone main is not claimed to run here; the finite helper component is conservatively kept while the actual imported mutation predicate and top-level imports are separately bound.");
 return out("current-source-or-finite-component",[p],"A repository-relative source/component declaration in a complete current carrier. Exact declared files and bounded component coverage are retained; this does not assert every function or optional branch executes in every job.");
}
function legacyDependencyModels(R,C,WF,extra,lit,broadcast,view44) {
 const nativeDecl=Object.keys(Object.fromEntries(R.pins.flatMap(r=>r.declaring_files.map(s=>[s,true])))).filter(s=>!s.startsWith("tools/public_tensor_training4005_view44_workflow_v1/"));
 const rootsByWorkflow=[
  nativeDecl.filter(s=>!s.includes("scalar_view44")),
  nativeDecl,
  [...nativeDecl,"tools/public_tensor_training4005_view44_workflow_v1/downstream-inputs.json"]
 ];
 const knownRoster=new Set(R.pins.map(r=>r.pin.path));
 const commonExtra=C.whole_reads.filter(p=>!knownRoster.has(p.path)&&!p.path.includes("scalar_view44_native_v1")&&!p.path.includes("scalar_broadcast_native_v1")&&p.path!=="tests/signbit/reference.py");
 const common=commonExtra.map(p=>p.path);
 common.push(...extra.filter(p=>!p.path.includes("scalar_broadcast_native_v1")&&!p.path.includes("scalar_view44_native_v1")).map(p=>p.path));
 common.push("compatibility/pytorch-official-wheel-members.json");
 const planPhysical=m=>(m.value.complete_ordered_parts||m.value.ordered_parts).map(p=>p.path.startsWith("tools/")?p.path:m.pin.path.slice(0,m.pin.path.lastIndexOf("/")+1)+p.path);
 const models=[];
 for(let wi=0;wi<3;wi++){
  const dependencies=new Map();
  const add=(path,kind,source,detail=null)=>{if(!path||path.includes("*"))return;path=path.replace(/\/$/,"");const row=dependencies.get(path)||{path,witnesses:[]};const w={kind,source,...(detail===null?{}:{detail})};if(!row.witnesses.some(x=>JSON.stringify(x)===JSON.stringify(w)))row.witnesses.push(w);dependencies.set(path,row);};
  const declarations=rootsByWorkflow[wi];
  for(const r of R.pins)for(const s of r.declaring_files)if(declarations.includes(s))add(r.pin.path,"complete-declared-pin-roster",s,{bytes:r.pin.bytes,sha256:r.pin.sha256,...(r.pin.blob_sha?{blob_sha:r.pin.blob_sha}:{})});
  for(const s of declarations)add(s,"actual-root-contract",WF[wi].pin.path);
  for(const p of common)add(p,"complete-shared-bootstrap-or-reference-input",C.whole_reads.find(x=>x.path===p)?.path||"explicit-supplement");
  if(wi===0){add("tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_native_v1/contract.json","whole-native-contract",WF[0].pin.path);for(const r of broadcast)add(r.pin.path,"whole-broadcast-native-declaration",r.source,r.pointer);}
  if(wi!==0){add("tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/contract.json","whole-current-native-contract",WF[wi].pin.path);for(const r of view44)add(r.pin.path,"whole-current-view44-native-declaration",r.source,r.pointer);}
  const retainedHistorical=wi===1?["continuation/f64_mse_scalar_view44_v1/corrective-saved-sub-v1/complete-composition-input.json","continuation/f64_mse_scalar_view44_v1/forward-parameter-composition-v1/complete-composition-input.json","continuation/f64_sub_mse_joint_v1/source-composition-v2/complete-composition-input.json"]:wi===2?["reports/public_tensor_optimizer_typed_main3908_v1/source/READY.json","reports/public_tensor_training_main3908_reference_custody_fix_v1/READY.json"]:[];
  for(const p of retainedHistorical)add(p,"retained-narrow-historical-trigger",WF[wi].pin.path,"Retain this pre-existing exact historical-metadata trigger without claiming a current executable read; no broad parent pattern is introduced.");
  for(const pkg of R.bootstrap_packages){add(pkg.manifest.path,"complete-bootstrap-manifest","tools/current_runtime/rankn_toolchain/bootstrap.py");for(const p of pkg.entries)add(p.path,"complete-bootstrap-manifest-member",pkg.manifest.path,{sha256:p.sha256});}
  for(const m of R.plan_manifests.filter(x=>wi!==0||!x.pin.path.includes("scalar_view44"))){add(m.pin.path,"whole-plan-parts-manifest","executed-source-ancestor");for(const p of planPhysical(m))add(p,"complete-ordered-physical-plan-part",m.pin.path);}
  const raw=WF[wi].raw,lines=raw.split("\n"),body=wi<2?raw.slice(raw.indexOf("jobs:")):lines.slice(205,890).join("\n");
  for(const m of body.matchAll(/(?:tools|tests|compatibility|validation|reports|continuation)\/[A-Za-z0-9_./-]+/g))add(m[0],"explicit-current-workflow-stage",WF[wi].pin.path);
  if(wi===2){
   for(const p of ["heptatorch","tools/public_dtype_frontend_v1","tests/public_dtype_frontend_v1",".github/workflows/hia-public-dtype-frontend.yml","tools/public_tensor_training3997_workflow_v1","tools/public_tensor_training4005_view44_workflow_v1","tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1","tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1"])add(p,"complete-current-archive-root",WF[wi].pin.path);
  }
  // Exact source rows and finite source components also cover the current files
  // reached by their inspected cross-module relative paths.
  function component(path){const a=path.split("/");if(a[0]==="tools"&&a[1]==="current_runtime"&&a.length>3)return a.slice(0,3).join("/");if(["tools","tests"].includes(a[0])&&a.length>2)return a.slice(0,2).join("/");return null;}
  const components=new Set([...dependencies.keys()].map(component).filter(Boolean));
  for(const r of lit)if(dependencies.has(r.source)||components.has(component(r.source)))for(const p of r.physical_current_paths)add(p,"inspected-cross-module-path",r.source,{line:r.line,classification:r.category});
  add(WF[wi].pin.path,"workflow-self",WF[wi].pin.path);
  const rows=[...dependencies.values()].sort((a,b)=>a.path.localeCompare(b.path));
  const patterns=new Set();
  for(const row of rows){const p=row.path,a=p.split("/");let pattern;
   if(row.witnesses.every(w=>w.kind==="retained-narrow-historical-trigger"))pattern=p;
   else if(wi===2&&p==="heptatorch")pattern="heptatorch/**";
   else if(a[0]==="tools"&&a[1]==="current_runtime"&&a.length>=3)pattern=a.slice(0,3).join("/")+"/**";
   else if(["tools","tests"].includes(a[0])&&a.length>=2&&!a[1].includes("."))pattern=a.slice(0,2).join("/")+"/**";
   else if(["continuation","reports"].includes(a[0])&&a.length>=4)pattern=a.slice(0,3).join("/")+"/**";
   else pattern=p;
   patterns.add(pattern);
  }
  const sorted=[...patterns].sort();
  const minimized=sorted.filter(p=>!sorted.some(q=>q!==p&&q.endsWith("/**")&&(p===q.slice(0,-3)||p.startsWith(q.slice(0,-2)))));
  models.push({workflow:WF[wi].pin.path,original:WF[wi].pin,declaring_sources:declarations,checkout_domains:wi===2?["current:.native-active","current:.frontend","fixed670904:workspace","fixedHepta:upstream"]:["current:workspace","fixedHepta:upstream"],dependencies:rows,patterns:minimized});
 }
 return models;
}

function legacyCovered(path, patterns) {
 return patterns.some(p=>p.endsWith("/**") ? path===p.slice(0,-3)||path.startsWith(p.slice(0,-2)) : path===p);
}
function legacyPinDeclarations(value, source) {
 const rows=[];
 function walk(v,pointer) {
  if(!v||typeof v!=="object")return;
  if(typeof v.path==="string"&&Number.isInteger(v.bytes)&&typeof v.sha256==="string")
   rows.push({pin:{path:v.path,bytes:v.bytes,sha256:v.sha256,...(v.blob_sha?{blob_sha:v.blob_sha}:{})},source,pointer});
  for(const [key,child] of Object.entries(v))if(child&&typeof child==="object")
   walk(child,pointer+"/"+key.replace(/~/g,"~0").replace(/\//g,"~1"));
 }
 walk(value,"");
 const base=source.slice(0,source.lastIndexOf("/")+1);
 for(const [name,pin] of Object.entries(value.local_inputs||{}))
  rows.push({pin:{path:base+name,...pin},source,pointer:"/local_inputs/"+name});
 return rows;
}
function legacyClassifyUncovered(row) {
 const p=row.path,s=row.source;
 if(p==="tests/signbit/reference.py"&&(s==="tests/pinned_reference_custody.py"||s.endsWith("/state_copy_join.py")))
  return {category:"bound-own-reference-precludes-signbit",physical_current_paths:[]};
 if(p==="tools/current_runtime/rankn_clone_common_v1/upstream/ExpandUtils.cpp"&&s==="tests/rankn_expand_v1/reference.py")
  return {category:"standalone-expand-main-not-called-by-layout-helper",physical_current_paths:[]};
 if(s==="tools/stack_budget/qualify_application.py"&&["validation/owned-tensor-package.json","tools/owned_tensors","tests/owned_tensor_review/candidate-03-review/executed-sources"].includes(p))
  return {category:"manifest-bound-application-qualifier-not-executed-by-bootstrap",physical_current_paths:[]};
 if(p==="tests/entries.py"&&s==="tools/owned_sessions/qualify.py")
  return {category:"owned-sessions-spec-relative",physical_current_paths:["tools/owned_sessions/tests/entries.py"]};
 if(["tools/generate_hia_selfhost.py","tools/generate_hia_elf_linker.py","tools/generate_hia_native_filter.py"].includes(p)&&
    ["tools/current_runtime/entropy_linker/build_tool.py","tools/modules/build_module_linker.py","tools/owned_modules/build_module_linker.py"].includes(s))
  return {category:"fixed-f33d-Hepta-generated-source",physical_current_paths:[]};
 if(p==="tools/hia_selfhost_process_owner.py"&&s==="tests/public_dtype_frontend_v1/run.py")
  return {category:"fixed-f33d-Hepta-process-helper",physical_current_paths:[]};
 if((/^tests\/public_dtype_(?:object|arguments|shared_linker)_v1\//.test(p)||p==="tools/current_runtime/public_dtype_sysv_v1/build.py"||
     p==="tools/current_runtime/public_dtype_object_v1/exports.hepta"||p==="tools/public_dtype_object_v1/bridge.py")&&
    ["heptatorch/values.py","tools/public_dtype_frontend_v1/profile.py","tests/public_dtype_frontend_v1/common.py","tests/public_dtype_frontend_v1/check.py","tests/public_dtype_frontend_v1/route.py"].includes(s))
  return {category:"fixed-670904-legacy-root",physical_current_paths:[]};
 if(s.endsWith("/check_source_nesterov_successor.py")&&p==="tests/public_tensor_training_f64_cumsum_main3908_v1/optimizer_cases.py")
  return {category:"historical-dictionary-role-physical-pins-separate",physical_current_paths:[]};
 const at=s.indexOf("/basis/parent-public/");
 if(at>=0&&/^(tools|tests)\//.test(p))
  return {category:"rebased-complete-parent-public",physical_current_paths:[s.slice(0,at+"/basis/parent-public/".length)+p]};
 throw new Error("Unclassified complete-source literal: "+JSON.stringify(row));
}
function legacyQuoteScan(whole, bodies, models) {
 const selected=whole.filter(p=>p.path.endsWith(".py"));
 return models.map(model=>{
  const rows=[];
  for(const pin of selected.filter(p=>legacyCovered(p.path,model.patterns))) {
   const lines=bodies.get(pin.path+"@"+pin.blob_sha).split("\n");
   for(let i=0;i<lines.length;i++)
    for(const m of lines[i].matchAll(/["']((?:tools|tests|compatibility|validation|reports|continuation)\/[A-Za-z0-9_.\/-]+)["']/g)){
     if(legacyCovered(m[1],model.patterns))continue;
     const row={source:pin.path,source_pin:pin,line:i+1,path:m[1]};
     rows.push({...row,...legacyClassifyUncovered(row)});
    }
  }
  return rows;
 });
}
function legacyWorkflowScan(WF,models) {
 return WF.map((wf,index)=>{
  const lines=wf.raw.split("\n"),first=wf.raw.slice(0,wf.raw.indexOf("jobs:")).split("\n").length,rows=[];
  for(let i=first-1;i<lines.length;i++)
   for(const m of lines[i].matchAll(/(?:\.github\/workflows|tools|tests|compatibility|validation|reports|continuation|heptatorch)\/[A-Za-z0-9_./-]+/g)){
    if(legacyCovered(m[0],models[index].patterns))continue;
    const line=i+1;
    let category;
    if(index===2&&line>=98&&line<=152)category="fixed-670904-sparse-checkout";
    else if(index===2&&line>=891&&line<=1227)category="fixed-670904-dtype-execution";
    else if(index===2&&line>=1765&&line<=1921)category="fixed-670904-archive-or-fixed-Hepta";
    else throw new Error("Unclassified complete workflow path: "+JSON.stringify({index,line,path:m[0]}));
    rows.push({line,path:m[0],category});
   }
  return rows;
 });
}
function legacyPushPaths(raw) {
 const marker="    paths:\n",end="  workflow_dispatch: {}";
 const start=raw.indexOf(marker),stop=raw.indexOf(end,start);
 if(start<0||stop<start||raw.indexOf(marker,start+marker.length)!==-1)
  throw new Error("One exact push path block required");
 return {start,stop,text:raw.slice(start,stop),
  patterns:raw.slice(start+marker.length,stop).trimEnd().split("\n").map(line=>{
   const m=/^      - (.+)$/.exec(line);
   if(!m)throw new Error("Exact original positive path syntax");
   return m[1];
  })};
}

