function createFourComponentSourceConstruction(H,F,G) {
 "use strict";
 const SOURCE="tools/current_runtime/source/",RUNTIME=SOURCE+"runtime.hepta",MANIFEST=SOURCE+"manifest.json";
 const U19=SOURCE+"units/scan3920v1_19.hepta",ALPHA=SOURCE+"units/alpha_view_partition_r40_v1_extra_1.hepta";
 const canonical=x=>x&&typeof x==="object"?(Array.isArray(x)?x.map(canonical):Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])]))):x;
 const equal=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const encode=x=>JSON.stringify(canonical(x),null,2)+"\n";
 const id=x=>({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256});
 const need=(s,x,m)=>{s.checks++;if(!x)throw Error("four-component SOURCE: "+m);};
 const functionName=raw=>/^fn ([A-Za-z_][A-Za-z_0-9]*)\(/.exec(raw)?.[1];
 const own=(x,k)=>Object.prototype.hasOwnProperty.call(x,k);
 const one=(s,raw,before,after,label)=>{
  need(s,typeof before==="string"&&typeof after==="string"&&before.length>0&&before!==after,"nontrivial whole literal "+label);
  need(s,raw.split(before).length===2,"unique whole before "+label);
  const out=raw.replace(before,after);
  need(s,out.split(after).length===2&&out.replace(after,before)===raw,"unique complete reverse "+label);
  return out;
 };
 async function readPin(IO,s,p,label){
  need(s,p&&typeof p.path==="string"&&!p.path.startsWith("/")&&!p.path.split("/").includes("..")
       &&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=1048576,"bounded fixed physical locator "+label);
  const raw=await IO.read(p);
  need(s,typeof raw==="string"&&equal(H.identity(raw),id(p)),"complete three-identity read "+label);
  s.reads.push({role:label,pin:p});
  return raw;
 }
 async function readJSON(IO,s,p,label){return JSON.parse(await readPin(IO,s,p,label));}
 async function readLogical(IO,s,row,domain){
  need(s,row&&typeof row.path==="string"&&row.identity&&row.physical,"complete logical descriptor");
  const label=domain+":"+row.path,ph=row.physical;
  let raw;
  if(ph.kind==="whole"){
   need(s,equal(id(ph.pin),row.identity),"whole carrier equals logical identity "+label);
   raw=await readPin(IO,s,ph.pin,label);
  }else{
   need(s,ph.kind==="parts"&&Array.isArray(ph.parts)&&ph.parts.length>0,"explicit complete parts "+label);
   let cm=s.carrier_manifests[ph.manifest.blob_sha];
   if(!cm){cm=await readJSON(IO,s,ph.manifest,"physical-manifest:"+label);s.carrier_manifests[ph.manifest.blob_sha]=cm;}
   const prior=cm.schema==="heptatorch.complete-utf8-parts.v1"
    ?{identity:cm.original,parts:cm.parts.map(p=>({ordinal:p.ordinal,byte_offset:p.byte_offset,pin:p.pin}))}
    :{identity:id(cm.domains?.parent82?.[row.path]?.original||{}),parts:cm.domains?.parent82?.[row.path]?.parts?.map((p,n)=>({ordinal:n,byte_offset:p.offset,pin:id(p)}))};
   need(s,equal(prior.identity,row.identity)&&prior.parts?.length===ph.parts.length,"complete logical carrier authority "+label);
   const pieces=[];let offset=0;
   for(let n=0;n<ph.parts.length;n++){
    const p=ph.parts[n],old=prior.parts[n];
    need(s,p.ordinal===n&&p.byte_offset===offset&&old.ordinal===n&&old.byte_offset===offset&&equal(id(old.pin),id(p.pin)),"complete part order and authority "+label);
    pieces.push(await readPin(IO,s,p.pin,label+"/part-"+n));offset+=p.pin.bytes;
   }
   raw=pieces.join("");need(s,offset===row.identity.bytes,"complete logical part byte count "+label);
  }
  need(s,equal(H.identity(raw),row.identity),"complete logical three identities "+label);
  if(domain==="source82")s.source_read[row.path]=row.identity;
  else if(domain==="client14")s.client_read[row.path]=row.identity;
  return raw;
 }
 function aggregate(s,raw,label){
  need(s,/^[\x00-\x7f]*$/.test(raw),"all aggregate bytes ASCII "+label);
  const p=F.parseCompleteHIA(raw,false,true);
  need(s,p.stats.instructions===raw.split(" = ").length-1&&p.stats.blocks===(raw.match(/^block /gm)||[]).length,"original builder assignment and block census "+label);
  return {order:p.order,offsets:p.offsets,lengths:Object.fromEntries(p.order.map(n=>[n,p.definitions[n].length])),
   signatures:p.signatures,headers:Object.fromEntries(p.order.map(n=>[n,p.definitions[n].split("\n")[0]])),
   stats:p.stats,call_instructions:Object.values(p.callSites).reduce((n,v)=>n+v.length,0)};
 }
 function wholeBody(raw,meta,name){return raw.slice(meta.offsets[name],meta.offsets[name]+meta.lengths[name]);}
 function append(s,raw,body,label){
  const name=functionName(body);
  need(s,name&&raw.endsWith("end\n")&&body.endsWith("end\n")&&!new RegExp("^fn "+name+"\\(","m").test(raw),"new whole helper append "+label);
  return raw+body;
 }

 function pinOccurs(value,p){
  if(!value||typeof value!=="object")return false;
  if(value.blob_sha&&value.bytes!==undefined&&value.sha256&&equal(id(value),id(p)))return true;
  return Object.values(value).some(v=>pinOccurs(v,p));
 }
 async function prepare(IO,I){
  const s={checks:0,reads:[],source_read:{},client_read:{},carrier_manifests:{},rows:[],I,unit_ops:[],aggregate_ops:[],component_stage_units:[]};
  need(s,I.schema==="heptatorch.four-fixed-components-complete-source-construction-input.v1"&&I.source82.length===82&&I.client14.length===14,"fixed constructor input and populations");
  need(s,I.expected_after_runtime===null&&I.expected_after_counts===null,"no guessed final source identity or census");
  const PI=await readJSON(IO,s,I.parent.input,"parent-input"),PD=await readJSON(IO,s,I.parent.derivation,"parent-derivation"),PR=await readJSON(IO,s,I.parent.ready,"parent-READY");
  s.PI=PI;s.PD=PD;
  need(s,PI.files.length===843&&I.original_parent_dependency_descriptors_to_retain===843,"all original dependency descriptors retained");
  need(s,equal(PI.source82,PD.source82_after)&&equal(PR.source82_after,PI.source82)&&equal(PR.client14,PI.client14),"all complete parent source/client authorities");
  need(s,equal(PI.source_runtime,I.parent.runtime)&&equal(PI.source_counts,I.parent.counts)&&equal(PD.after_counts,I.parent.counts),"exact current SOURCE4397 authority");
  need(s,pinOccurs(PR,I.parent.input)&&pinOccurs(PR,I.parent.derivation)&&equal(id(PI.program),id(I.parent.program)),"original program and READY binding");
  const limits={source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64,link_bytes:33554432,image_bytes:16777216,stack_path_bytes:8384512,stack_bytes:8388608,stack_reserve_bytes:4096};
  need(s,equal(I.original14_limits,limits)&&equal(PI.original14_limits,limits)&&equal(PD.original14_limits,limits),"all original fourteen limits unchanged");
  const sourceMap=Object.fromEntries(I.source82.map(r=>[r.path,r.identity])),clientMap=Object.fromEntries(I.client14.map(r=>[r.path,r.identity]));
  need(s,Object.keys(sourceMap).length===82&&Object.keys(clientMap).length===14&&equal(sourceMap,PI.source82)&&equal(clientMap,PI.client14),"complete source82/client14 identity maps");
  s.before_source82=sourceMap;s.client14=clientMap;
  need(s,equal(id(I.authorities.builder),sourceMap["tools/current_runtime/build.py"])&&equal(id(I.authorities.stack_inspector),sourceMap["tools/stack_budget/inspect_stack.py"]),"fixed builder and stack inspector are exact source82 originals");
  await readPin(IO,s,I.parent.program,"unmodified-parent-producer");
  for(const k of ["builder","parser","graph_and_domain","stack_inspector"])await readPin(IO,s,I.authorities[k],"fixed-authority:"+k);
  s.contract=await readJSON(IO,s,I.authorities.original_object_contract,"original52-object-contract");
  need(s,equal(s.contract.limits,limits),"fixed original object-domain limits");
  s.parent_graph=await readJSON(IO,s,I.parent.graph,"original4397-complete-source-graph");
  const CD={};
  for(const name of ["bn","nll","gather","affine"]){
   const pins=I.components[name],rd=await readJSON(IO,s,pins.ready,name+"-READY");
   CD[name]=await readJSON(IO,s,pins.derivation,name+"-complete-derivation");
   need(s,pinOccurs(rd,pins.derivation),"component READY binds exact derivation "+name);
  }
  if(I.components.affine.peer)await readPin(IO,s,I.components.affine.peer,"finite-affine-peer-source");
  const byPath=Object.fromEntries(I.source82.map(r=>[r.path,r]));
  s.before_runtime=await readLogical(IO,s,byPath[RUNTIME],"source82");
  s.before_manifest_raw=await readLogical(IO,s,byPath[MANIFEST],"source82");
  s.before_manifest=JSON.parse(s.before_manifest_raw);
  need(s,s.before_manifest_raw===encode(s.before_manifest),"canonical whole original manifest");
  need(s,s.before_manifest.schema==="heptatorch.complete-runtime-source.v1"&&s.before_manifest.units.length===64,"complete64 original manifest");
  s.before_units={[U19]:await readLogical(IO,s,byPath[U19],"source82"),[ALPHA]:await readLogical(IO,s,byPath[ALPHA],"source82")};
  s.after_units={...s.before_units};s.after_runtime=s.before_runtime;

  function replace(path,b,a,stage){
   s.after_units[path]=one(s,s.after_units[path],b,a,stage+" unit");
   const op={kind:"replace",stage,path,before:b,after:a};s.unit_ops.push(op);
   if(b.startsWith("fn ")){
    need(s,functionName(b)===functionName(a),"unchanged original function name "+stage);
    s.after_runtime=one(s,s.after_runtime,b,a,stage+" aggregate");s.aggregate_ops.push(op);
   }
  }
  function add(path,body,stage){
   const op={kind:"append",stage,path,name:functionName(body),body};
   s.after_units[path]=append(s,s.after_units[path],body,stage+" unit");
   s.after_runtime=append(s,s.after_runtime,body,stage+" aggregate");
   s.unit_ops.push(op);s.aggregate_ops.push(op);
  }
  async function stageUnit(path,p,label){
   const expected=await readPin(IO,s,p,label);
   need(s,s.after_units[path]===expected,"entire component unit equals fixed original candidate "+label);
   s.component_stage_units.push({stage:label,source_path:path,pin:p});
  }
  const b=CD.bn,br=b.application.complete_function_replacement;
  need(s,equal(id(b.complete_source_files.before_unit),sourceMap[U19]),"BN whole original unit");
  let bn=br.before;need(s,b.complete_literal_edits.length===7,"all seven original BN literals");
  for(const e of b.complete_literal_edits)bn=one(s,bn,e.before,e.after,"BN seven-literal");
  need(s,bn===br.after,"complete BN function forward matches fixed original");
  replace(U19,br.before,br.after,"BN-dead-parameters");
  await stageUnit(U19,b.complete_source_files.after_unit,"BN-after-unit");
  const n=CD.nll;
  need(s,equal(id(n.complete_source_files["before/units/scan3920v1_19.hepta"]),H.identity(s.after_units[U19]))
   &&equal(id(n.complete_source_files["before/units/alpha_view_partition_r40_v1_extra_1.hepta"]),sourceMap[ALPHA]),"NLL exact two-unit prestate");
  for(const e of n.complete_forward_edits){
   const path=SOURCE+"units/"+e.owner+".hepta";need(s,path===U19||path===ALPHA,"NLL actual original owner");
   if(e.kind==="append_complete_function_to_final_LF")add(path,e.body,"NLL-helper");
   else {need(s,["unique_complete_function_replacement","unique_complete_exports_line_replacement"].includes(e.kind),"known complete NLL edit");replace(path,e.before,e.after,"NLL-"+(e.name||"exports"));}
  }
  await stageUnit(U19,n.complete_source_files["after/units/scan3920v1_19.hepta"],"NLL-after-unit19");
  await stageUnit(ALPHA,n.complete_source_files["after/units/alpha_view_partition_r40_v1_extra_1.hepta"],"NLL-after-alpha");
  const g=CD.gather;
  need(s,equal(id(g.complete_units.before),H.identity(s.after_units[U19])),"Gather exact NLL plus BN prestate");
  for(const e of g.full_forward_literals)replace(U19,e.before,e.after,"Gather-"+e.name);
  add(U19,g.helper_append.raw,"Gather-helper");
  await stageUnit(U19,g.complete_units.after,"Gather-after-unit19");
  const a=CD.affine;
  need(s,equal(id(a.complete_units.before),H.identity(s.after_units[U19])),"Affine exact Gather plus NLL plus BN prestate");
  for(const e of a.complete_unit_literal_edits)replace(U19,e.before,e.after,"Affine-"+e.role);
  add(U19,a.complete_helper_append,"Affine-helper");
  await stageUnit(U19,a.complete_units.after,"Affine-after-unit19");
  for(const path of [U19,ALPHA]){
   const expected=await readPin(IO,s,I.expected_final_units[path],"final-fixed-unit:"+path);
   need(s,expected===s.after_units[path],"entire requested final unit");
  }
  const added=s.aggregate_ops.filter(e=>e.kind==="append").map(e=>e.name);
  const changed=[...new Set(s.aggregate_ops.filter(e=>e.kind==="replace").map(e=>functionName(e.before)))].sort();
  need(s,equal(added,I.expected_new_helpers)&&equal(changed,I.expected_changed_functions.slice().sort()),"exact ten old functions and three complete helpers");
  s.added_functions=added;s.changed_functions=changed;

  function reverse(raw,ops,label){
   for(const e of [...ops].reverse())if(e.kind==="append"){
    need(s,raw.endsWith(e.body)&&raw.split(e.body).length===2,"exact final appended helper "+label);raw=raw.slice(0,-e.body.length);
   }else raw=one(s,raw,e.after,e.before,"full inverse "+label);
   return raw;
  }
  for(const path of [U19,ALPHA])need(s,reverse(s.after_units[path],s.unit_ops.filter(e=>e.path===path),path)===s.before_units[path],"entire unit strict reverse "+path);
  need(s,reverse(s.after_runtime,s.aggregate_ops,"runtime")===s.before_runtime,"complete aggregate reverse");
  s.global_before=aggregate(s,s.before_runtime,"before");s.global_after=aggregate(s,s.after_runtime,"after");
  need(s,equal(s.global_after.order,[...s.global_before.order,...added]),"every original aggregate definition and appended helper order");
  for(const name of s.global_before.order){
   need(s,equal(s.global_before.signatures[name],s.global_after.signatures[name])&&s.global_before.headers[name]===s.global_after.headers[name],"every original complete ABI and effects "+name);
   const old=wholeBody(s.before_runtime,s.global_before,name),now=wholeBody(s.after_runtime,s.global_after,name);
   need(s,changed.includes(name)?old!==now:old===now,"all complete original function-body preservation "+name);
  }
  need(s,s.global_before.stats.functions===I.parent.counts.functions&&s.global_before.stats.blocks===I.parent.counts.blocks&&s.global_before.stats.instructions===I.parent.counts.instructions,"fresh parent census binds fixed SOURCE4397");
  s.after_manifest=JSON.parse(s.before_manifest_raw);s.after_manifest.name+=I.manifest_name_suffix;
  for(const k of ["functions","blocks","instructions"])s.after_manifest.runtime[k]=s.global_after.stats[k];
  s.after_manifest.runtime.sha256=H.identity(s.after_runtime).sha256;
  for(const u of s.after_manifest.units)if(own(s.after_units,SOURCE+u.path))u.sha256=H.identity(s.after_units[SOURCE+u.path]).sha256;
  s.after_manifest_raw=encode(s.after_manifest);
  s.after_source82={...sourceMap,[RUNTIME]:H.identity(s.after_runtime),[MANIFEST]:H.identity(s.after_manifest_raw),[U19]:H.identity(s.after_units[U19]),[ALPHA]:H.identity(s.after_units[ALPHA])};
  need(s,equal(Object.keys(sourceMap).filter(p=>!equal(sourceMap[p],s.after_source82[p])).sort(),[RUNTIME,MANIFEST,U19,ALPHA].sort()),"exact four changed physical SOURCE paths");
  const inv=JSON.parse(s.after_manifest_raw);inv.name=inv.name.slice(0,-I.manifest_name_suffix.length);inv.runtime={...s.before_manifest.runtime};
  for(const u of inv.units)u.sha256=sourceMap[SOURCE+u.path].sha256;
  need(s,encode(inv)===s.before_manifest_raw,"entire manifest inverse");
  return s;
 }

 async function inspectUnit(IO,s,index){
  need(s,Number.isInteger(index)&&index===s.rows.length&&index<64,"one ordered full-unit construction record");
  const entry=s.before_manifest.units[index],path=SOURCE+entry.path;
  const row=s.I.source82.find(r=>r.path===path);need(s,row,"exact manifest unit in source82");
  const before=await readLogical(IO,s,row,"source82"),after=own(s.after_units,path)?s.after_units[path]:before;
  need(s,/^[\x00-\x7f]*$/.test(before)&&/^[\x00-\x7f]*$/.test(after),"complete ASCII HIA unit");
  need(s,H.identity(before).sha256===entry.sha256&&H.identity(after).sha256===s.after_manifest.units[index].sha256,"both actual whole manifest unit identities");
  const old=F.parseCompleteHIA(before,true,true),next=before===after?old:F.parseCompleteHIA(after,true,true);
  const expectedAdds=path===U19?s.added_functions:[];
  need(s,equal(next.order,[...old.order,...expectedAdds])&&equal(next.exports,[...old.exports,...expectedAdds]),"all original unit function and export order "+entry.name);
  need(s,equal(next.imports,old.imports)&&equal(Object.keys(next.imports),Object.keys(old.imports)),"all original import ABIs and order "+entry.name);
  need(s,(before.match(/^fn .* external\(\)\n/gm)||[]).join("")===(after.match(/^fn .* external\(\)\n/gm)||[]).join(""),"every entire import declaration unchanged "+entry.name);
  for(const name of s.added_functions)need(s,!own(old.signatures,name)&&!old.exports.includes(name)&&!Object.values(old.callSites).some(v=>v.includes(name)),"new name absent from all original64 definitions/imports/exports/calls "+entry.name+" "+name);
  for(const name of old.order){
   need(s,equal(old.signatures[name],next.signatures[name])&&old.definitions[name].split("\n")[0]===next.definitions[name].split("\n")[0],"every original unit ABI/header/effects "+name);
   need(s,s.changed_functions.includes(name)?old.definitions[name]!==next.definitions[name]:old.definitions[name]===next.definitions[name],"all original unit bodies at their actual owners "+name);
  }
  if(path!==U19&&path!==ALPHA)need(s,after===before,"all62 other units complete bytes unchanged");
  need(s,old.stats.instructions===before.split(" = ").length-1&&next.stats.instructions===after.split(" = ").length-1,"unit assignments use original builder convention");
  const tracked=[...s.changed_functions,...s.added_functions];
  function pack(parsed,raw,kind){
   const meta=kind==="before"?s.global_before:s.global_after,aggregateRaw=kind==="before"?s.before_runtime:s.after_runtime;
   const support=["owners","rng03"].includes(entry.name);
   if(!support){
    need(s,equal(parsed.exports.slice().sort(),parsed.order.slice().sort()),"every core definition is exported");
    for(const n of parsed.order)need(s,own(meta.offsets,n)&&wholeBody(aggregateRaw,meta,n)===parsed.definitions[n],"whole core function equals aggregate "+n);
   }
   const signatureOrder=Object.keys(parsed.signatures),ordinal=Object.fromEntries(signatureOrder.map((n,i)=>[n,i]));
   let external=0;const callers=Object.fromEntries(tracked.map(n=>[n,{}])),logical={};
   for(const name of parsed.order){
    const counts={};for(const target of parsed.callSites[name]){
     if(own(parsed.imports,target))external++;
     (logical[target]??=new Set()).add(name);
     if(tracked.includes(target))counts[target]=(counts[target]||0)+1;
    }
    for(const [target,count]of Object.entries(counts))callers[target][entry.name+"::"+name]={function:H.identity(parsed.definitions[name]),call_count:count,typed_ABI:parsed.signatures[name]};
   }
   return {record:{name:entry.name,path:entry.path,identity:H.identity(raw),counts:parsed.stats,external_calls:external},
    definitions:parsed.order,signatures:parsed.signatures,exports:parsed.exports,imports:parsed.imports,
    graph:{signature_order:signatureOrder,local_calls:Object.fromEntries(parsed.order.map(n=>[n,[...parsed.calls[n]].map(t=>ordinal[t])]))},
    detailed_callers:callers,logical_callers:Object.fromEntries(Object.entries(logical).map(([k,v])=>[k,[...v].sort()])),
    tracked_bodies:Object.fromEntries(tracked.filter(n=>own(parsed.definitions,n)).map(n=>[n,H.identity(parsed.definitions[n])]))
   };
  }
  const record={index,name:entry.name,before:pack(old,before,"before"),after:pack(next,after,"after")};
  s.rows.push(record);
  return record;
 }

 async function finish(IO,s){
  need(s,s.rows.length===64&&s.rows.every((r,i)=>r.index===i),"all64 complete ordered unit records");
  for(const row of s.I.source82)if(!own(s.source_read,row.path))await readLogical(IO,s,row,"source82");
  for(const row of s.I.client14)await readLogical(IO,s,row,"client14");
  need(s,equal(s.source_read,s.before_source82)&&equal(s.client_read,s.client14),"whole82 source and14 client bytes actually read");
  const owners={before:{},after:{}},providers={before:{},after:{}},dependencies={before:{},after:{}},callers={before:{},after:{}},logical={before:{},after:{}};
  for(const row of s.rows)for(const kind of ["before","after"]){
   const p=row[kind],support=["owners","rng03"].includes(row.name);
   if(!support)for(const name of p.definitions){need(s,!own(owners[kind],name),"unique complete core owner "+name);owners[kind][name]=row.name;}
   for(const name of p.exports){need(s,!own(providers[kind],name),"unique global export "+name);providers[kind][name]={owner:row.name,signature:p.signatures[name]};}
   for(const [target,v]of Object.entries(p.detailed_callers)){const prior=callers[kind][target]??={};for(const [caller,e]of Object.entries(v)){need(s,!own(prior,caller),"unique full caller record");prior[caller]=e;}}
   for(const [target,from]of Object.entries(p.logical_callers))for(const caller of from)(logical[kind][target]??=new Set()).add(row.name+"::"+caller);
  }
  need(s,equal(Object.keys(owners.before).sort(),s.global_before.order.slice().sort())&&equal(Object.keys(owners.after).sort(),s.global_after.order.slice().sort()),"complete unit coverage equals both whole aggregates");
  for(const [name,owner]of Object.entries(owners.before))need(s,owners.after[name]===owner,"all original function owner assignments unchanged");
  for(const name of s.added_functions)need(s,owners.after[name]==="scan3920v1_19","all three new helpers have explicit unit19 owner");
  for(const kind of ["before","after"])for(const row of s.rows){
   const ds=new Set();for(const [name,sig]of Object.entries(row[kind].imports)){
    const p=providers[kind][name];need(s,p&&p.owner!==row.name&&equal(p.signature,sig),"every imported full parameter/result/effect ABI resolves");
    ds.add(p.owner);
   }dependencies[kind][row.name]=[...ds].sort();
  }
  need(s,equal(dependencies.before,dependencies.after)&&equal(dependencies.before,s.PD.module_plan.dependencies),"entire original module dependency graph retained");
  const done=new Set(),layers=[];
  while(done.size<64){const layer=s.rows.map(r=>r.name).filter(n=>!done.has(n)&&dependencies.after[n].every(d=>done.has(d)));need(s,layer.length>0,"full module DAG acyclic");layers.push(layer);layer.forEach(n=>done.add(n));}
  need(s,equal(layers,s.PD.module_plan.topological_layers),"all original module layers retained");
  const graphBefore=G.graph(s.rows,"before"),graphAfter=G.graph(s.rows,"after");
  need(s,equal(graphBefore,s.parent_graph),"fresh complete original graph equals fixed parent graph");
  for(const graph of [graphBefore,graphAfter]){
   need(s,graph.mode_specialization_used_for_graph===false&&graph.compiled_frames_or_stack_bytes_supplied===false,"no branch pruning or fabricated physical stack");
   need(s,graph.complete_acyclic_topological_resolution.length===graph.node_count,"complete callgraph topological resolution");
   const at=Object.fromEntries(graph.complete_acyclic_topological_resolution.map((n,i)=>[n,i]));
   for(const [name,row]of Object.entries(graph.nodes))for(const target of row[2])need(s,own(at,target)&&at[target]<at[name],"every full static edge resolves acyclically");
  }
  const counts={};
  for(const kind of ["before","after"]){
   const g=kind==="before"?s.global_before:s.global_after;
   counts[kind]={functions:g.stats.functions,blocks:g.stats.blocks,instructions:g.stats.instructions,units:64,
    external_calls:s.rows.reduce((n,r)=>n+r[kind].record.external_calls,0)};
  }
  need(s,equal(counts.before,s.I.parent.counts)&&equal(counts.before,s.PD.after_counts),"all original whole-source counts freshly reproduced");
  need(s,counts.after.functions===counts.before.functions+s.added_functions.length,"actual complete core population with exactly three additions");
  const objectBefore=G.deriveDomain(s.contract,s.before_source82,s.before_manifest,(x,m)=>need(s,x,m));
  const objectAfter=G.deriveDomain(s.contract,s.after_source82,s.after_manifest,(x,m)=>need(s,x,m));
  need(s,equal(objectBefore,s.PD.original_object_domain_after),"complete original52 descriptor domain equals fixed parent");
  const edgeChanges={};
  for(const name of [...new Set([...Object.keys(logical.before),...Object.keys(logical.after)])].sort()){
   const b=[...(logical.before[name]||[])].sort(),a=[...(logical.after[name]||[])].sort();
   if(!equal(b,a))edgeChanges[name]={before:b,after:a,added:a.filter(x=>!b.includes(x)),removed:b.filter(x=>!a.includes(x))};
  }
  const changedFunctions=s.changed_functions.map(name=>({
   name,owner:owners.after[name],source_path:SOURCE+"units/"+owners.after[name]+".hepta",
   before:H.identity(wholeBody(s.before_runtime,s.global_before,name)),after:H.identity(wholeBody(s.after_runtime,s.global_after,name)),
   original_ABI:s.global_before.signatures[name],current_ABI:s.global_after.signatures[name]
  }));
  const addedFunctions=s.added_functions.map(name=>({
   name,owner:owners.after[name],source_path:U19,identity:H.identity(wholeBody(s.after_runtime,s.global_after,name)),
   ABI:s.global_after.signatures[name],complete_callers:callers.after[name]
  }));

  const logicalReads=Object.entries(s.source_read).map(([path,identity])=>({domain:"source82",path,identity}))
   .concat(Object.entries(s.client_read).map(([path,identity])=>({domain:"client14",path,identity})));
  const uniquePhysical={};for(const r of s.reads)uniquePhysical[r.pin.blob_sha]=id(r.pin);
  const finding={
   schema:"heptatorch.four-fixed-components-complete-source-construction.v1",
   status:"PASS_COMPLETE_HOSTED_SOURCE_CONSTRUCTION_ONLY",profile:s.I.profile,
   parent:s.I.parent,components:s.I.components,original14_limits:s.I.original14_limits,
   before_counts:counts.before,after_counts:counts.after,
   before_runtime:s.before_source82[RUNTIME],after_runtime:s.after_source82[RUNTIME],
   source82_before:s.before_source82,source82_after:s.after_source82,client14:s.client14,
   changed_source_paths:[RUNTIME,MANIFEST,U19,ALPHA].sort(),unchanged_source_files:78,
   changed_units:["scan3920v1_19","alpha_view_partition_r40_v1_extra_1"],unchanged_units:62,
   changed_functions:changedFunctions,added_functions:addedFunctions,
   unchanged_original_core_functions:counts.before.functions-s.changed_functions.length,
   source_deltas:{runtime_bytes:s.after_source82[RUNTIME].bytes-s.before_source82[RUNTIME].bytes,
    functions:counts.after.functions-counts.before.functions,blocks:counts.after.blocks-counts.before.blocks,
    instructions:counts.after.instructions-counts.before.instructions,external_calls:counts.after.external_calls-counts.before.external_calls,
    call_instructions:s.global_after.call_instructions-s.global_before.call_instructions},
   count_convention:{functions:"Complete aggregate definition count; support units remain separate.",
    blocks:"Whole source /^block / count.",instructions:"The fixed builder raw.count(b' = '); terminators are excluded.",
    external_calls:"Every call instruction targeting an actual local import, including all64 units."},
   component_stage_units:s.component_stage_units,
   complete_forward_and_inverse:{unit_edits:s.unit_ops,aggregate_edits:s.aggregate_ops,
    whole_original_unit19_restored:true,whole_original_alpha_restored:true,whole_original_runtime_restored:true,
    whole_original_manifest_restored:true,all82_identity_map_restored:true},
   complete_original_and_current_ABI_headers_preserved:true,complete_old_function_owners_preserved:true,
   complete_new_names_absent_from_all_old64_definition_import_export_call_domains:true,
   module_plan:{units:s.rows.map(r=>r.after.record),dependencies:dependencies.after,topological_layers:layers},
   current_complete_callers:{before:callers.before,after:callers.after},full_logical_call_edge_changes:edgeChanges,
   graph_summaries:{before:{nodes:graphBefore.node_count,edges:graphBefore.edge_count,self:graphBefore.source_direct_self_calls_excluded_by_original_inspector},
    after:{nodes:graphAfter.node_count,edges:graphAfter.edge_count,self:graphAfter.source_direct_self_calls_excluded_by_original_inspector}},
   original_object_domain_before:objectBefore,original_object_domain_after:objectAfter,
   original52_domain_is_source_descriptor_comparison_only:true,
   retained_parent_input:{pin:s.I.parent.input,all843_descriptors_retained:true,files:s.PI.files,
    fresh_whole_read_of_all843_runtime_dependencies_performed:false},
   retained68:s.PD.retained68,
   original_capsules_and_history:{complete_parent_derivation:s.I.parent.derivation,
    original_nested_bindings_remain_fixed:true,original_closed_entries_reexecuted:false,
    original_proof_engines_or_typed_opaque_programs_executed:false},
   actual_reads:{logical_source_and_client:logicalReads,physical_roles:s.reads,
    unique_physical_count:Object.keys(uniquePhysical).length,
    unique_physical_bytes:Object.values(uniquePhysical).reduce((n,p)=>n+p.bytes,0)},
   checks:s.checks,
   completed_checks:["All82 original SOURCE and all14 client complete-byte identity reads.",
    "Four exact component prestates and final two-unit originals; every full forward/reverse.",
    "Complete aggregate and canonical manifest regeneration using the fixed builder assignment convention.",
    "All64 unit envelopes and original source/signature/block/parameter/result caps.",
    "Every complete core body, original ABI/effect/header/owner, all imports/exports and module DAG.",
    "All-branch call graph with only the original inspector direct-self exclusion; complete acyclic resolution.",
    "Every current caller of each changed function and new helper, and all original52 object descriptor gates."],
   pending_checks:["Root independent new complete SOURCE admission.",
    "Actual fixed CPython builder/check_sources execution and all physical custody/live readback gates.",
    "Original component scope/typed/opaque engines against this combined physical SOURCE where required.",
    "Fresh64 compiled object bodies and original inspect(source,object) stack metadata.",
    "Original weighted longest path using decoded frames, tool limits, two cold builds and whole product equality.",
    "Physical RELA/link image limits and all native/runtime/numerical/Owner acceptance.",
    "Any downstream profile/Batch/M/Q/outer binding and actual workflow activation."],
   original_affine_full_scope_caller_not_relabelled_as_current:true,
   raw_HIA_I64_lexemes_never_numeric_normalized:true,
   modes_or_branches_pruned:false,physical_stack_frames_inferred:false,
   independent_machine_code_savings_transferred:false,
   actual_CPython_executed:false,actual_compile_executed:false,actual_native_executed:false,
   protocol_population_changed:false,memory_population_changed:false,numerical_population_changed:false,
   workflow_activated:false,qualification_transferred:false,full_PyTorch_acceptance_claimed:false
  };
  return {finding,artifacts:{runtime:s.after_runtime,manifest:s.after_manifest_raw,units:s.after_units,
    graph_before:JSON.stringify(canonical(graphBefore))+"\n",graph_after:JSON.stringify(canonical(graphAfter))+"\n",
    complete_unit_records:encode(s.rows)}};
 }
 return {prepare,inspectUnit,finish,encode};
}
