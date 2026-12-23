function buildMeanOrderUnionSuccessor(I,B,H){
 let checked=0;
 const need=(ok,message)=>{checked++;if(!ok)throw Error(message);};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const enc=x=>JSON.stringify(x,null,2)+"\n",verified=new Map(),prefix=I.candidate_prefix.replace(/\/$/,""),files=[];
 const raw=p=>{need(p&&typeof p.blob_sha==="string","explicit immutable pin");let v=verified.get(p.blob_sha);if(!v){const s=B[p.blob_sha];need(typeof s==="string","whole body "+(p.path||p.blob_sha));v={identity:H.identity(s),raw:s};verified.set(p.blob_sha,v);}need(same(v.identity,id(p)),"whole fixed byte/Git/SHA256 "+(p.path||p.blob_sha));return v.raw;};
 function emit(path,s){const p={path,...H.identity(s)};need(p.bytes<=1048576,"unchanged one MiB physical file bound");files.push({pin:p,raw:s});return p;}
 const emitJSON=(path,x)=>emit(path,enc(x));
 function forward(s,es,label){for(const e of es){need(Number.isInteger(e.offset)&&e.offset>=0&&s.slice(e.offset,e.offset+e.before.length)===e.before,"exact forward "+label);s=s.slice(0,e.offset)+e.after+s.slice(e.offset+e.before.length);}return s;}
 function inverse(s,es,label){for(const e of [...es].reverse()){need(s.slice(e.offset,e.offset+e.after.length)===e.after,"exact inverse "+label);s=s.slice(0,e.offset)+e.before+s.slice(e.offset+e.after.length);}return s;}
 const editsOf=c=>c.literal_edits||(c.literal_edit?[c.literal_edit]:[]);
 function checkChange(c,label){need(same(H.identity(c.before.source),id(c.before))&&same(H.identity(c.after.source),id(c.after)),"whole endpoints "+label);const e=editsOf(c);need(e.length>0&&forward(c.before.source,e,label)===c.after.source&&inverse(c.after.source,e,label)===c.before.source,"whole function forward/inverse "+label);}
 need(I.schema==="heptatorch.f64-mean-avx2-order-union.constructor-input.v1","closed successor input");
 const P=JSON.parse(raw(I.parent_construction)),PC=JSON.parse(raw(I.parent_component)),PU=JSON.parse(raw(I.parent_unit_inputs)),PD=JSON.parse(raw(I.parent_function_delta)),F=JSON.parse(raw(I.fix_plan)),S=JSON.parse(raw(I.base_source));
 raw(I.parent_constructor);raw(I.parent_source_program);raw(I.parent_source_input);
 need(same(P.component,I.parent_component)&&same(P.complete_unit_inputs,I.parent_unit_inputs)&&same(P.complete_function_forward_inverse,I.parent_function_delta)&&same(PU.component,I.parent_component)&&same(PD.component,I.parent_component),"complete immutable parent joins");
 need(same(PC.base_source,I.base_source)&&PC.moves.length===0&&same(P.base_SOURCE_snapshot,I.base_SOURCE_snapshot),"same original base without inherited moves");
 need(PU.complete_units.length===64&&same(PU.complete_units.map(x=>x.name),S.complete_units.map(x=>x.name)),"same complete ordered 64-unit population");
 need(F.schema==="heptatorch.f64-mean-avx2-order-union.authored-fix-plan.v1"&&same(F.parent_component,I.parent_component)&&same(F.parent_construction,I.parent_construction),"fixed numerical fix ancestry");
 need(F.changes.length===2&&same(F.changes.map(x=>x.name).sort(),["f64mean_ad_reduce_v1","f64mean_noad_reduce_v1"]),"only the two complete mean reducers change");
 need(F.additions.length===7&&F.additions.every(a=>a.unit==="main_callforward_3908_v1_57")&&F.changes.every(c=>c.unit==="main_callforward_3908_v1_58"),"explicit two-unit placement");
 const changes=F.changes.map(c=>({...c,before:{...id(c.before),source:raw(c.before)},after:{...id(c.after),source:raw(c.after)}}));
 for(const c of changes)checkChange(c,c.name);
 const additions=F.additions.map(a=>({...a,...H.identity(raw(a.source)),raw:raw(a.source)}));
 need(new Set(additions.map(a=>a.name)).size===additions.length&&additions.every(a=>a.exported===true)&&additions.some(a=>a.name===F.sum_entry),"unique helpers, all seven core definitions exported");
 for(const p of F.fixed_torch_inputs)raw(p);
 raw(F.authored_bundle);raw(F.source_generator);raw(F.original_failure_projection);


function parse(t){const header=t.match(/^hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z_][A-Za-z_0-9]*\n/);need(!!header,"full unit header");let at=header[0].length;const ex=/^exports\(([^\n]*)\)\n/.exec(t.slice(at));need(!!ex,"whole exports");at+=ex[0].length;const exports=ex[1].split(","),defs={},names=[],imports=[],external={},signatures={};while(at<t.length){const h=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\([A-Za-z_][A-Za-z_0-9]*\))\n/.exec(t.slice(at));need(!!h,"whole function envelope");const n=h[1];need(!(n in signatures),"unique full signature");const params=h[2]?h[2].split(",").map(x=>x.split(":")[1]):[],results=h[3]?h[3].split(","):[],effects=h[4]?h[4].split(",").sort():[];signatures[n]=[params,results,effects];need(params.length<=16&&results.length<=3,"original function ABI limits");if(h[5]==="external()"){imports.push(n);external[n]=h[0];at+=h[0].length;}else{const end=t.indexOf("\nend\n",at+h[0].length);need(end>=0,"complete function end");defs[n]=t.slice(at,end+5);names.push(n);at=end+5;}}

 const blocks=(t.match(/^block /gm)||[]).length,instructions=(t.match(/ = /g)||[]).length;need(H.utf8(t).length<=1048576&&Object.keys(signatures).length<=256&&blocks<=2560&&instructions<=8192,"all original whole unit limits");for(const body of Object.values(defs)){const bc=(body.match(/^block /gm)||[]).length;need(bc>0&&bc<=256,"original per-function blocks");}
 return {header:header[0],exports,defs,names,imports,external,signatures,blocks,instructions};}
function shape(s){
    const h=/^fn ([^(]+)\(([^)]*)\) -> \(([^)]*)\) effects\([^)]*\) entry\(([^)]+)\)/.exec(s),bs=[...s.matchAll(/^block ([^(]+)\(([^)]*)\)/gm)];
    need(!!h&&bs.length>0,"function header and blocks");
    const blockMap=new Map(),defs=new Set();
    for(const m of bs){need(!blockMap.has(m[1]),"unique block "+h[1]+"/"+m[1]);blockMap.set(m[1],m[2]);for(const p of m[2].split(",").filter(Boolean)){const n=p.split(":")[0];need(!defs.has(n),"unique parameter "+h[1]+"/"+n);defs.add(n);}}
    need(blockMap.get(h[4])===h[2],"exact header-entry parameters "+h[1]);
    for(const m of s.matchAll(/^\s{2}([A-Za-z0-9_]+):[A-Za-z0-9_]+ =/gm)){need(!defs.has(m[1]),"unique SSA "+h[1]+"/"+m[1]);defs.add(m[1]);}
    for(const line of s.split("\n")){const m=/^\s{2}(?:jump |branch [^ ]+ )(.+)$/.exec(line);if(!m)continue;for(const t of m[1].matchAll(/([^ ()]+)\(([^)]*)\)/g)){need(blockMap.has(t[1]),"defined target "+h[1]+"/"+t[1]);const actual=t[2]?t[2].split(","):[],expected=blockMap.get(t[1])?blockMap.get(t[1]).split(","):[];need(actual.length===expected.length&&actual.length<=16,"exact edge arity "+h[1]+"/"+t[1]);for(const a of actual)need(defs.has(a),"defined edge value "+h[1]+"/"+a);}}
    return {blocks:bs.length,SSA:defs.size};
  }
function completeShape(s){
    const h=/^fn ([^(]+)\(([^)]*)\) -> \(([^)]*)\) effects\([^)]*\) entry\(([^)]+)\)/.exec(s),bs=[...s.matchAll(/^block ([^(]+)\(([^)]*)\)/gm)];
    need(!!h&&bs.length>0,"function header and blocks");
    const blockMap=new Map(),defs=new Set();
    for(const m of bs){need(!blockMap.has(m[1]),"unique block "+h[1]+"/"+m[1]);blockMap.set(m[1],m[2]);for(const p of m[2].split(",").filter(Boolean)){const n=p.split(":")[0];need(!defs.has(n),"unique parameter "+h[1]+"/"+n);defs.add(n);}}
    need(blockMap.get(h[4])===h[2],"exact header-entry parameters "+h[1]);
    for(const line of s.split("\n")){const m=/^\s{2}(.+?) = /.exec(line);if(!m||m[1]==="_")continue;let lhs=m[1];if(lhs.startsWith("(")){need(lhs.endsWith(")"),"whole multi-result SSA");lhs=lhs.slice(1,-1);}for(const part of lhs.split(",")){const d=/^([A-Za-z_][A-Za-z_0-9]*):([A-Za-z_][A-Za-z_0-9]*)$/.exec(part);need(!!d&&!defs.has(d[1]),"unique complete SSA "+h[1]+"/"+part);defs.add(d[1]);}}
    for(const line of s.split("\n")){const m=/^\s{2}(?:jump |branch [^ ]+ )(.+)$/.exec(line);if(!m)continue;for(const t of m[1].matchAll(/([^ ()]+)\(([^)]*)\)/g)){need(blockMap.has(t[1]),"defined target "+h[1]+"/"+t[1]);const actual=t[2]?t[2].split(","):[],expected=blockMap.get(t[1])?blockMap.get(t[1]).split(","):[];need(actual.length===expected.length&&actual.length<=16,"exact edge arity "+h[1]+"/"+t[1]);for(const a of actual)need(defs.has(a),"defined edge value "+h[1]+"/"+a);}}
    return {blocks:bs.length,SSA:defs.size};
  }
function typedCalls(body,p,scope,name){
  const types={},declare=text=>{
   if(!text||text==="_")return;
   if(text.startsWith("(")){need(text.endsWith(")"),"whole multi-result declaration");text=text.slice(1,-1);}
   for(const part of text.split(",")){const m=/^([A-Za-z_][A-Za-z_0-9]*):([A-Za-z_][A-Za-z_0-9]*)$/.exec(part);need(!!m,"whole typed value declaration");need(!(m[1]in types)||types[m[1]]===m[2],"consistent source value type");types[m[1]]=m[2];}
  };
  const lines=body.split("\n");
  for(const line of lines){if(line.startsWith("fn ")||line.startsWith("block ")){const m=/^[^(]+\(([^)]*)\)/.exec(line);need(!!m,"whole typed header");declare(m[1]);}else if(line.startsWith("  ")&&line.includes(" = "))declare(line.slice(2,line.indexOf(" = ")));}
  const targets=[],counts={};
  for(const line of lines)if(line.includes(" = call(")){
   const m=/^  (.+) = call\(([^)]*)\) \{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}$/.exec(line);
   need(!!m,"entire actual call instruction "+scope+":"+name);
   const callee=m[3],signature=p.signatures[callee],args=m[2]?m[2].split(","):[],outs=m[1].split(",").map(x=>x.split(":")[1]);
   need(!!signature&&args.every(x=>x in types),"all actual callee and argument declarations "+scope+":"+name);
   need(same(args.map(x=>types[x]),signature[0])&&same(outs,signature[1]),"exact actual call/result ABI "+scope+":"+name+" -> "+callee);
   targets.push(callee);counts[callee]=(counts[callee]||0)+1;
  }
  need(targets.length===body.split(" = call(").length-1,"all actual calls parsed "+scope+":"+name);
  return {targets,counts};
 }
function scopedDFS(edges,label){const active=new Set(),done=new Set(),order=[];function visit(k){if(done.has(k))return;need(k in edges&&!active.has(k),"complete resolved acyclic "+label+" graph "+k);active.add(k);for(const to of edges[k])visit(to);active.delete(k);done.add(k);order.push(k);}for(const k of Object.keys(edges))visit(k);need(done.size===Object.keys(edges).length,"complete "+label+" scoped definition population");return order;}

 const parsed_cache=new Map();
 function record(p){const s=raw(p);let q=parsed_cache.get(p.blob_sha);if(!q){q=parse(s);parsed_cache.set(p.blob_sha,q);}return {pin:p,raw:s,parsed:q};}
 if(H.checkpoint)H.checkpoint({stage:"immutable-inputs",checked});
 const beforeDefs=new Map(),parentRecords=PU.complete_units.map(u=>record(u.candidate));
 if(H.checkpoint)H.checkpoint({stage:"parsed-parent-64",checked});
 const oldProviders={},ordinal=Object.fromEntries(PU.complete_units.map((u,i)=>[u.name,i]));
 for(let j=0;j<parentRecords.length;j++){
  const p=parentRecords[j].parsed,scope=PU.complete_units[j].name,metric=P.complete_unit_metrics.find(m=>m.name===scope);
  need(metric&&same(id(metric.pin),id(PU.complete_units[j].candidate)),"complete parent unit "+scope);
  for(const n of p.names)if(!["rng03","owners"].includes(scope)){need(!beforeDefs.has(n),"unique original core definition "+n);beforeDefs.set(n,{unit:scope,source:p.defs[n]});}
  for(const n of p.exports){need(n in p.defs&&!(n in oldProviders),"unique original exported provider "+n);oldProviders[n]={unit:scope,source:p.defs[n],ABI:p.signatures[n]};}
 }
 for(const c of changes){const d=beforeDefs.get(c.name);need(d&&d.unit===c.unit&&d.source===c.before.source,"exact numerical predecessor "+c.name);}
 for(const a of additions)need(!beforeDefs.has(a.name)&&!(a.name in oldProviders),"helper absent from entire parent "+a.name);
 const desired=parentRecords.map((r,j)=>{const defs={...r.parsed.defs};for(const c of changes.filter(c=>c.unit===PU.complete_units[j].name))defs[c.name]=c.after.source;for(const a of additions.filter(a=>a.unit===PU.complete_units[j].name))defs[a.name]=a.raw;return defs;});
 function oneHeader(body,name){const m=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(([A-Za-z_][A-Za-z_0-9]*)\)\n/.exec(body);need(m&&m[1]===name,"whole function header "+name);return m;}
 function signature(body,name){const h=oneHeader(body,name);return [h[2]?h[2].split(",").map(x=>x.split(":")[1]):[],h[3]?h[3].split(","):[],h[4]?h[4].split(",").sort():[]];}
 const providers={...oldProviders};
 for(const a of additions.filter(a=>a.exported))providers[a.name]={unit:a.unit,source:a.raw,ABI:signature(a.raw,a.name)};
 for(const c of changes)if(c.name in providers)providers[c.name]={unit:c.unit,source:c.after.source,ABI:signature(c.after.source,c.name)};
 for(const c of changes)need(same(signature(c.before.source,c.name),signature(c.after.source,c.name)),"unchanged reducer ABI "+c.name);
 const selected=new Set(changes.map(c=>c.unit).concat(additions.map(a=>a.unit))),fresh=new Map(),records=[];
 for(let j=0;j<parentRecords.length;j++){
  const parent=parentRecords[j],scope=PU.complete_units[j].name;
  if(!selected.has(scope)){records.push(parent);continue;}
  const defs=desired[j],local=new Set(Object.keys(defs)),roots=parent.parsed.names.concat(additions.filter(a=>a.unit===scope).map(a=>a.name)),targets={},active=new Set(),done=new Set(),order=[];
  for(const n of roots){oneHeader(defs[n],n);targets[n]=[...defs[n].matchAll(/ = call\([^\n]*\) \{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(m=>m[1]);need(targets[n].length===defs[n].split(" = call(").length-1,"all packing calls parsed "+n);}
  function visit(n){if(done.has(n))return;need(!active.has(n)&&n in defs,"complete acyclic packing "+scope+":"+n);active.add(n);for(const t of targets[n])if(local.has(t))visit(t);active.delete(n);done.add(n);order.push(n);}
  for(const n of roots)visit(n);
  const imports=[...new Set(roots.flatMap(n=>targets[n]).filter(n=>!local.has(n)))].sort();
  const external=imports.map(n=>{const p=providers[n];need(p&&ordinal[p.unit]<j,"earlier exported dependency "+scope+":"+n);return oneHeader(p.source,n)[0].replace(/entry\([^)]+\)\n$/,"external()\n");});
  const exports=parent.parsed.exports.concat(additions.filter(a=>a.unit===scope&&a.exported).map(a=>a.name));
  const output=parent.parsed.header+"exports("+exports.join(",")+")\n"+external.join("")+order.map(n=>defs[n]).join("");
  const p=emit(prefix+"/units/"+scope+".hepta",output),parsed=parse(output);fresh.set(scope,p);records.push({pin:p,raw:output,parsed});
 }
 need(fresh.size===2,"exactly two materialized successor units");
 for(let j=0;j<records.length;j++)if(!["rng03","owners"].includes(PU.complete_units[j].name)){const p=records[j].parsed,e=new Set(p.exports);need(e.size===p.names.length&&p.names.every(n=>e.has(n)),"complete core unit exports every defined function "+PU.complete_units[j].name);}
 if(H.checkpoint)H.checkpoint({stage:"two-successor-units-packed",checked});
 const unitInputs=PU.complete_units.map((u,j)=>({...u,parent_union:u.candidate,candidate:records[j].pin,changed_from_union:records[j].raw!==parentRecords[j].raw,changed_from_typed:records[j].raw!==raw(u.typed_parent),changed_from_mean:records[j].raw!==raw(u.mean_parent)}));
 const newByName=new Map(changes.map(c=>[c.name,c]));
 const cumulativeAdditions=PC.added_functions.map(a=>{const c=newByName.get(a.name);return c?{...a,...id(c.after),raw:c.after.source,structure:shape(c.after.source),numerical_parent_function:c.before}:{...a};}).concat(additions.map(a=>({...a,structure:shape(a.raw)})));
 const cumulativeChanges=PC.changed_functions.map(c=>({...c,after_unit:records[ordinal[c.unit]].pin}));
 const candidateUnits=S.complete_units.filter(p=>records[ordinal[p.name]].raw!==raw(p)).map(p=>({name:p.name,production_path:p.path,before:p,after:records[ordinal[p.name]].pin}));
 const C={schema:"heptatorch.f64-mean-avx2-order-union.complete-composed-component.v1",status:"SOURCE_COMPOSED_NUMERICAL_SUCCESSOR_NOT_NATIVE_QUALIFIED",base_source:I.base_source,base_SOURCE_snapshot:I.base_SOURCE_snapshot,typed_parent_component:PC.typed_parent_component,mean_parent_component:PC.mean_parent_component,typed_parent_construction:PC.typed_parent_construction,mean_parent_construction:PC.mean_parent_construction,parent_union_component:I.parent_component,parent_union_construction:I.parent_construction,authored_fix:I.fix_plan,changed_functions:cumulativeChanges,added_functions:cumulativeAdditions,moves:[],candidate_units:candidateUnits,numerical_changes:changes,new_helpers:additions,source_scope:{opcode116_typed_noad:[2,5,6],typed_root_release_guard_preserved:true,retained_permute_bodies_preserved:true,mean_reducer_ABIs_preserved:true,only_prior_union_changed_functions:changes.map(c=>c.name),shared_sum_entry:F.sum_entry,new_helper_unit:"main_callforward_3908_v1_57",fixed_torch_inputs:F.fixed_torch_inputs},actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,baseline_qualification_transferred:false};
 const componentPin=emitJSON(prefix+"/complete-component.json",C);
 const routes={base:{changes:cumulativeChanges,additions:cumulativeAdditions},typed_parent:{changes:PD.typed_parent_route.changed_functions,additions:cumulativeAdditions},mean_parent:{changes:PD.mean_parent_route.changed_functions.concat(changes),additions},parent_union:{changes,additions}};
 for(const [label,r]of Object.entries(routes))for(const c of r.changes)checkChange(c,label+"/"+c.name);
 const deltaPin=emitJSON(prefix+"/complete-function-forward-inverse.json",{schema:"heptatorch.f64-mean-avx2-order-union.complete-function-forward-inverse.v1",component:componentPin,parent_union_component:I.parent_component,parent_union_function_routes:I.parent_function_delta,authored_fix:I.fix_plan,routes,source_only:true});
 const inputPin=emitJSON(prefix+"/complete-64-unit-inputs.json",{schema:"heptatorch.f64-mean-avx2-order-union.complete-unit-inputs.v1",component:componentPin,parent_union_inputs:I.parent_unit_inputs,complete_units:unitInputs});


 function ssaSlots(body){
  const header=oneHeader(body,/^fn ([^(]+)/.exec(body)[1]),all=new Set(),declared=new Set();
  const add=(text,unique)=>{if(!text||text==="_")return;if(text.startsWith("(")){need(text.endsWith(")"),"whole multi-result");text=text.slice(1,-1);}for(const part of text.split(",")){const m=/^([A-Za-z_][A-Za-z_0-9]*):([A-Za-z_][A-Za-z_0-9]*)$/.exec(part.trim());need(m,"whole typed SSA declaration");if(unique){need(!declared.has(m[1]),"unique complete SSA including multi-results "+m[1]);declared.add(m[1]);}all.add(m[1]);}};
  add(header[2],false);
  for(const line of body.split("\n")){
   if(line.startsWith("block ")){const m=/^block ([^(]+)\(([^)]*)\)$/.exec(line);need(m&&(!m[2]||m[2].split(",").length<=16),"whole block and original argument bound");add(m[2],true);}
   else if(line.startsWith("  ")&&line.includes(" = "))add(line.slice(2,line.indexOf(" = ")),true);
  }
  const high=Math.max(0,all.size-1);need(high<=2047,"original per-function SSA slot bound");return high;
 }
 const populations={parent_union:parentRecords,candidate:records};
 for(const k of ["base","typed_parent","mean_parent"])populations[k]=unitInputs.map(u=>record(u[k]));
 if(H.checkpoint)H.checkpoint({stage:"parsed-all-parent-populations",unique_units:parsed_cache.size,checked});
 const cores={};
 for(const [label,rs]of Object.entries(populations)){const c={};for(let j=0;j<rs.length;j++)if(!["rng03","owners"].includes(unitInputs[j].name))for(const n of rs[j].parsed.names){need(!(n in c),"unique complete "+label+" core "+n);c[n]=rs[j].parsed.defs[n];}cores[label]=c;}
 need(Object.keys(cores.parent_union).length===P.main.core_functions&&Object.keys(cores.candidate).length===Object.keys(cores.parent_union).length+additions.length,"derived successor core population");
 for(const [n,body]of Object.entries(cores.parent_union))need(cores.candidate[n]===(newByName.has(n)?newByName.get(n).after.source:body),"every whole prior union body retained or explicitly replaced "+n);
 for(const a of additions)need(cores.candidate[a.name]===a.raw,"every complete new helper");
 const allProviders={};
 for(let j=0;j<records.length;j++)for(const n of records[j].parsed.exports){need(!(n in allProviders)&&n in records[j].parsed.defs,"unique successor exported provider "+n);allProviders[n]={unit:unitInputs[j].name,ABI:records[j].parsed.signatures[n]};}
 const functionEdges={},unitEvidence=[],metrics=[];
 let allCalls=0,externalCalls=0,signatureCount=0,nativeDefinitions=0,externalDeclarations=0;
 for(let j=0;j<records.length;j++){
  const r=records[j],p=r.parsed,q=parentRecords[j].parsed,scope=unitInputs[j].name,importBindings=[];
  for(const n of p.imports){const pr=allProviders[n];need(pr&&ordinal[pr.unit]<j&&same(pr.ABI,p.signatures[n]),"whole exact earlier provider ABI "+scope+":"+n);importBindings.push({name:n,provider:pr.unit,ABI:p.signatures[n]});}
  const local=new Set(p.names),rows=[],targetMap={};let localCalls=0,localExternal=0,maxSSA=0;
  for(const n of p.names){const sh=completeShape(p.defs[n]),slots=ssaSlots(p.defs[n]),c=typedCalls(p.defs[n],p,scope,n);maxSSA=Math.max(maxSSA,slots);targetMap[n]=c.targets;localCalls+=c.targets.length;localExternal+=c.targets.filter(t=>!local.has(t)).length;
   functionEdges[scope+":"+n]=c.targets.map(t=>local.has(t)?scope+":"+t:allProviders[t].unit+":"+t);
   rows.push({name:n,whole_body:H.identity(p.defs[n]),blocks:sh.blocks,highest_ssa_slot:slots,call_sites:c.targets.length,callees:Object.keys(c.counts).sort().map(t=>({name:t,unit:local.has(t)?scope:allProviders[t].unit,call_sites:c.counts[t]}))});
  }
  const roots=q.names.concat(additions.filter(a=>a.unit===scope).map(a=>a.name)),active=new Set(),done=new Set(),order=[];
  need(roots.length===p.names.length&&roots.every(n=>local.has(n)),"whole local root population "+scope);
  function visit(n){if(done.has(n))return;need(!active.has(n),"strict local acyclic graph "+scope+":"+n);active.add(n);for(const t of targetMap[n])if(local.has(t))visit(t);active.delete(n);done.add(n);order.push(n);}
  for(const n of roots)visit(n);
  need(done.size===p.names.length,"complete local DFS "+scope);
  if(selected.has(scope)){
   const imports=[...new Set(roots.flatMap(n=>targetMap[n]).filter(n=>!local.has(n)))].sort(),exports=q.exports.concat(additions.filter(a=>a.unit===scope&&a.exported).map(a=>a.name));
   need(same(order,p.names)&&same(imports,p.imports)&&same(exports,p.exports),"complete changed-unit DFS, sorted imports and exact exports "+scope);
   need(q.header+"exports("+exports.join(",")+")\n"+imports.map(n=>p.external[n]).join("")+order.map(n=>p.defs[n]).join("")===r.raw,"whole canonical changed unit "+scope);
  }else need(r.raw===parentRecords[j].raw,"every other whole unit preserved "+scope);
  nativeDefinitions+=p.names.length;signatureCount+=Object.keys(p.signatures).length;externalDeclarations+=p.imports.length;allCalls+=localCalls;externalCalls+=localExternal;
  metrics.push({name:scope,pin:r.pin,definitions:p.names.length,signatures:Object.keys(p.signatures).length,imports:p.imports.length,exports:p.exports.length,blocks:p.blocks,instructions:p.instructions,all_calls:localCalls,external_calls:localExternal,highest_ssa_slot:maxSSA,local_acyclic_DFS_nodes:done.size});
  unitEvidence.push({name:scope,pin:r.pin,signatures:p.signatures,imports:importBindings,functions:rows,local_DFS:order,source_definition_order:p.names,strict_changed_unit_order:selected.has(scope)?true:null});
  if(H.checkpoint&&(j+1)%16===0)H.checkpoint({stage:"typed-graph",units:j+1,checked});
 }
 const globalOrder=scopedDFS(functionEdges,"successor");
 need(globalOrder.length===nativeDefinitions&&externalCalls<32768,"whole resolved population and unchanged strict external-call budget");


 if(H.checkpoint)H.checkpoint({stage:"complete-64-typed-graph",checked});
 const unitInverses=[],aggregateInverses=[];
 function routeUnit(parent,target,route,scope,label){
  const pp=parent.parsed,tp=target.parsed,advance={...pp.defs},restore={...tp.defs};
  for(const c of route.changes.filter(c=>c.unit===scope)){need(advance[c.name]===c.before.source&&restore[c.name]===c.after.source,"complete "+label+" unit endpoints "+c.name);advance[c.name]=c.after.source;restore[c.name]=c.before.source;}
  for(const a of route.additions.filter(a=>a.unit===scope)){need(!(a.name in advance)&&restore[a.name]===a.raw,"exact new "+label+" helper "+a.name);advance[a.name]=a.raw;delete restore[a.name];}
  need(Object.keys(advance).length===tp.names.length&&tp.names.every(n=>n in advance)&&Object.keys(restore).length===pp.names.length&&pp.names.every(n=>n in restore),"whole forward/inverse function populations "+label+"/"+scope);
  const moved=tp.header+"exports("+tp.exports.join(",")+")\n"+tp.imports.map(n=>tp.external[n]).join("")+tp.names.map(n=>advance[n]).join("");
  const restored=pp.header+"exports("+pp.exports.join(",")+")\n"+pp.imports.map(n=>pp.external[n]).join("")+pp.names.map(n=>restore[n]).join("");
  need(moved===target.raw&&restored===parent.raw,"whole unit forward and inverse "+label+"/"+scope);
  return {before:parent.pin,after:target.pin,restored:H.identity(restored),whole_forward:true,whole_inverse:true};
 }
 for(let j=0;j<records.length;j++){const row={name:unitInputs[j].name};for(const [label,route]of Object.entries(routes))row[label]=routeUnit(populations[label][j],records[j],route,unitInputs[j].name,label);unitInverses.push(row);}
 if(H.checkpoint)H.checkpoint({stage:"four-complete-unit-inverses",checked});
 const planManifest=JSON.parse(raw(S.complete_plan_manifest)),planRaw=planManifest.complete_ordered_parts.map(p=>raw(p)).join("");
 need(same(H.identity(planRaw),id(S.complete_plan_identity)),"complete fixed aggregate-order plan");
 const baseOrder=JSON.parse(planRaw).whole_current_aggregate_definition_order;
 need(Array.isArray(baseOrder)&&baseOrder.length===Object.keys(cores.base).length&&new Set(baseOrder).size===baseOrder.length,"whole original aggregate order");
 const header=S.complete_aggregate_reconstruction_descriptor.fixed_header,parentOrder=baseOrder.concat(PC.added_functions.map(a=>a.name)),candidateOrder=parentOrder.concat(additions.map(a=>a.name));
 const orders={base:baseOrder,typed_parent:baseOrder,mean_parent:parentOrder,parent_union:parentOrder,candidate:candidateOrder},aggregates={};
 for(const [label,order]of Object.entries(orders)){need(order.length===Object.keys(cores[label]).length&&order.every(n=>n in cores[label]),"complete "+label+" aggregate population");aggregates[label]=header+order.map(n=>cores[label][n]).join("");}
 for(const [label,want]of Object.entries({base:S.complete_source_identity,typed_parent:P.typed_parent_source,mean_parent:P.mean_parent_source,parent_union:P.candidate_source}))need(same(H.identity(aggregates[label]),id(want)),"whole exact "+label+" aggregate identity");
 for(const [label,route]of Object.entries(routes)){
  const advance={...cores[label]},restore={...cores.candidate};
  for(const c of route.changes){need(advance[c.name]===c.before.source&&restore[c.name]===c.after.source,"whole aggregate endpoints "+label+"/"+c.name);advance[c.name]=c.after.source;restore[c.name]=c.before.source;}
  for(const a of route.additions){need(!(a.name in advance)&&restore[a.name]===a.raw,"whole aggregate helper "+label+"/"+a.name);advance[a.name]=a.raw;delete restore[a.name];}
  need(Object.keys(advance).length===candidateOrder.length&&candidateOrder.every(n=>n in advance)&&Object.keys(restore).length===orders[label].length&&orders[label].every(n=>n in restore),"whole aggregate forward/inverse populations "+label);
  need(header+candidateOrder.map(n=>advance[n]).join("")===aggregates.candidate&&header+orders[label].map(n=>restore[n]).join("")===aggregates[label],"complete aggregate forward/inverse "+label);
  aggregateInverses.push({parent:label,restored:H.identity(aggregates[label]),whole_forward:true,whole_inverse:true});
 }
 if(H.checkpoint)H.checkpoint({stage:"four-complete-aggregate-inverses",checked});
 const aggregateIdentity=H.identity(aggregates.candidate),ownerIndex=unitInputs.findIndex(u=>u.name==="owners"),owner=records[ownerIndex];
 need(ownerIndex===records.length-1&&owner.raw===parentRecords[ownerIndex].raw&&records[0].raw===parentRecords[0].raw,"whole original Owner and RNG support retained");
 const probeRaw=raw(I.owner_probe),jp=parse(probeRaw),probeEdges={};
 need(same(H.identity(probeRaw),id(P.probe.owner_probe)),"same original separate qualification Owner source");
 for(const [key,edges]of Object.entries(functionEdges))if(!key.startsWith("owners:"))probeEdges[key]=edges;
 for(const n of jp.imports){const pr=allProviders[n];need(pr&&pr.unit!=="owners"&&ordinal[pr.unit]<ownerIndex&&same(pr.ABI,jp.signatures[n]),"exact earlier qualification probe provider "+n);}
 let probeOwnerCalls=0,probeOwnerExternal=0;const probeFunctionRows=[];
 for(const n of jp.names){completeShape(jp.defs[n]);ssaSlots(jp.defs[n]);const c=typedCalls(jp.defs[n],jp,"owners",n);probeOwnerCalls+=c.targets.length;probeOwnerExternal+=c.targets.filter(t=>!(t in jp.defs)).length;probeEdges["owners:"+n]=c.targets.map(t=>t in jp.defs?"owners:"+t:allProviders[t].unit+":"+t);probeFunctionRows.push({name:n,whole_body:H.identity(jp.defs[n]),call_sites:c.targets.length,callees:Object.keys(c.counts).sort().map(t=>({name:t,unit:t in jp.defs?"owners":allProviders[t].unit,call_sites:c.counts[t]}))});}
 const probeOrder=scopedDFS(probeEdges,"qualification probe"),ownerMetrics=metrics[ownerIndex],probeCalls=allCalls-ownerMetrics.all_calls+probeOwnerCalls,probeExternal=externalCalls-ownerMetrics.external_calls+probeOwnerExternal;
 need(probeExternal<32768&&probeOrder.length===nativeDefinitions-owner.parsed.names.length+jp.names.length,"derived qualification probe population and original strict call budget");
 const graph={schema:"heptatorch.f64-mean-avx2-order-union.complete-source-graph.v1",component:componentPin,complete_unit_inputs:inputPin,all_actual_calls_typed:true,all_exact_earlier_provider_ABIs:true,complete_local_DFS_nodes:unitEvidence.reduce((n,u)=>n+u.local_DFS.length,0),units:unitEvidence,global_exports:allProviders,global_DFS:globalOrder,qualification_probe:{pin:I.owner_probe,signatures:jp.signatures,functions:probeFunctionRows,global_DFS:probeOrder,all_calls:probeCalls,external_calls:probeExternal}};
 if(H.checkpoint)H.checkpoint({stage:"complete-main-and-probe-graphs",checked});
 const graphRaw=enc(graph),graphIdentity=H.identity(graphRaw),graphParts=[];
 for(let at=0;at<graphRaw.length;at+=600000){const part=graphRaw.slice(at,at+600000);need(H.utf8(part).length===part.length,"ASCII graph byte slicing");graphParts.push({ordinal:graphParts.length,start:at,end_exclusive:at+part.length,...emit(prefix+"/source-graph.json.parts/part-"+String(graphParts.length).padStart(3,"0")+".json.part",part)});}
 const graphManifestPin=emitJSON(prefix+"/source-graph.json.parts-manifest.json",{schema:"heptatorch.complete-physical-parts.v1",logical_path:prefix+"/source-graph.json",whole:graphIdentity,encoding:"utf-8",physical_part_max_bytes:600000,logical_aggregate_blob_created:false,logical_aggregate_GET_permitted:false,complete_original_bytes_verified:true,complete_ordered_parts:graphParts});


 const manifest={schema:"heptatorch.complete-runtime-source.v1",name:"f64-mean-avx2-order-union-v1",runtime:{path:"runtime.hepta",sha256:aggregateIdentity.sha256,functions:Object.keys(cores.candidate).length,blocks:(aggregates.candidate.match(/^block /gm)||[]).length,instructions:(aggregates.candidate.match(/ = /g)||[]).length},units:unitInputs.map(u=>({name:u.name,path:"units/"+u.name+".hepta",sha256:u.candidate.sha256}))};
 const main={core_functions:Object.keys(cores.candidate).length,native_definitions:nativeDefinitions,global_exports:Object.keys(allProviders).length,signatures:signatureCount,external_declarations:externalDeclarations,all_calls:allCalls,external_calls:externalCalls,objects:records.length},probe={all_calls:probeCalls,external_calls:probeExternal,native_definitions:probeOrder.length,owner_probe:I.owner_probe};
 const construction={schema:"heptatorch.f64-mean-avx2-order-union.corrected-source-construction.v1",status:"PASS_COMPLETE_SOURCE_PENDING_NUMERICAL_NATIVE",base_SOURCE:I.base_source,base_SOURCE_snapshot:I.base_SOURCE_snapshot,parent_union_construction:I.parent_construction,parent_union_component:I.parent_component,parent_union_source_admission:I.parent_source_input,component:componentPin,complete_function_forward_inverse:deltaPin,complete_unit_inputs:inputPin,authored_fix:I.fix_plan,typed_parent_construction:PC.typed_parent_construction,mean_parent_construction:PC.mean_parent_construction,adapted_source_validator:I.parent_constructor,checked,source_only:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,baseline_qualification_transferred:false,base_source:H.identity(aggregates.base),typed_parent_source:H.identity(aggregates.typed_parent),mean_parent_source:H.identity(aggregates.mean_parent),parent_union_source:H.identity(aggregates.parent_union),candidate_source:aggregateIdentity,main,probe,complete_unit_metrics:metrics,complete_unit_parent_forward_inverses:unitInverses,complete_current_union_delta_structure:changes.map(c=>({name:c.name,before:shape(c.before.source),after:shape(c.after.source)})),original_function_bodies_changed:cumulativeChanges.map(c=>c.name),original_function_bodies_unchanged:Object.keys(cores.base).length-cumulativeChanges.length,added_functions:cumulativeAdditions.map(c=>c.name),complete_fixed_moves:[],parent_union_changed_functions:changes.map(c=>c.name),parent_union_unchanged_functions:Object.keys(cores.parent_union).length-changes.length,mean_parent_changed_functions:routes.mean_parent.changes.map(c=>c.name),mean_parent_unchanged_functions:Object.keys(cores.mean_parent).length-routes.mean_parent.changes.length,typed_parent_changed_functions:routes.typed_parent.changes.map(c=>c.name),typed_parent_unchanged_functions:Object.keys(cores.typed_parent).length-routes.typed_parent.changes.length,parent_union_changed_units:unitInputs.filter(u=>u.changed_from_union).map(u=>u.name),mean_parent_changed_units:unitInputs.filter(u=>u.changed_from_mean).map(u=>u.name),typed_parent_changed_units:unitInputs.filter(u=>u.changed_from_typed).map(u=>u.name),complete_changed_unit_DFS_and_sorted_imports:true,complete_all_unit_local_DFS:true,complete_all_unit_actual_call_result_ABIs:true,complete_all_unit_earlier_provider_ABIs:true,all_original_unit_and_function_limits_preserved:true,complete_scoped_acyclic_graph_nodes:globalOrder.length,complete_source_graph:graphManifestPin,complete_source_graph_identity:graphIdentity,aggregate_parent_forward_inverses:aggregateInverses,aggregate_reconstruction:{fixed_header:header,base_plan:S.complete_plan_manifest,base_order_field:"whole_current_aggregate_definition_order",appended_functions:cumulativeAdditions.map(a=>a.name),excluded_support_units:["rng03","owners"],logical_aggregate_blob_created:false,logical_aggregate_GET_permitted:false},manifest};
 const constructionPin=emitJSON(prefix+"/construction.json",construction),manifestPin=emitJSON(prefix+"/manifest.json",manifest);
 return {schema:"heptatorch.f64-mean-avx2-order-union.source-build-return.v1",files,component:componentPin,function_delta:deltaPin,complete_unit_inputs:inputPin,construction:constructionPin,manifest:manifestPin,graph_manifest:graphManifestPin,summary:{checked,main,probe,candidate_source:aggregateIdentity,new_units:[...fresh.values()],graph_parts:graphParts.length}};
}