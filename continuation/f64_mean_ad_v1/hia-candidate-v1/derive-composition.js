"use strict";
function deriveF64MeanADComposition(I,B,H) {
  const checks=[];
  function need(x,s){if(!x)throw Error(s);checks.push(s);}
  const enc=x=>JSON.stringify(x,null,2)+"\n";
  const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function bind(p){const s=B[p.blob_sha];need(typeof s==="string","whole input "+p.path);need(eq(H.identity(s),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"input identity "+p.path);return s;}
  const calls=s=>[...s.matchAll(/\bcall\([^\n]*?\)\s+\{"function":"([^"]+)"\}/g)].map(m=>m[1]);
  const unitName=p=>p.path.split("/").pop().replace(/\.hepta$/,"");
  function parse(s){
    const hs=[...s.matchAll(/^fn [^\n]+\n/gm)], defs=new Map(),imports=new Map(),names=[];
    const head=s.slice(0,s.indexOf("\n")+1), ex=s.match(/^exports\(([^\n]*)\)\n/m);
    need(!!ex,"unit exports present");
    for(let i=0;i<hs.length;i++){const h=hs[i],n=/^fn ([^(]+)/.exec(h[0])[1];
      if(h[0].endsWith(" external()\n")){need(!imports.has(n),"unique import "+n);imports.set(n,h[0]);}
      else {need(/ entry\([^)]+\)\n$/.test(h[0]),"actual entry "+n);const source=s.slice(h.index,i+1<hs.length?hs[i+1].index:s.length);need(source.endsWith("\nend\n")&&!defs.has(n),"whole unique definition "+n);defs.set(n,{source,offset:h.index});names.push(n);}
    }
    need(s===head+ex[0]+[...imports.values()].join("")+names.map(n=>defs.get(n).source).join(""),"complete unit parse retains every byte");
    return {head,exports:ex[1]?ex[1].split(","):[],exportLine:ex[0],defs,imports,names};
  }
  function edit(s,es){let a=s;for(const e of es){need(a.slice(e.offset,e.offset+e.before.length)===e.before,"exact forward offset "+e.offset);a=a.slice(0,e.offset)+e.after+a.slice(e.offset+e.before.length);}let r=a;for(const e of [...es].reverse()){need(r.slice(e.offset,e.offset+e.after.length)===e.after,"exact inverse offset "+e.offset);r=r.slice(0,e.offset)+e.before+r.slice(e.offset+e.after.length);}need(r===s,"whole function inverse");return a;}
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
  const parentRaw=bind(I.parent_component),parent=JSON.parse(parentRaw);
  const oldInputs=JSON.parse(bind(I.parent_unit_inputs)),sourceReturn=JSON.parse(bind(I.parent_source_return));
  const delta=JSON.parse(bind(I.function_component)),helper=bind(I.helper);
  need(parent.counts.core_functions===4011&&parent.changed_functions.length===7&&parent.added_functions.length===6,"exact current4011 parent");
  need(oldInputs.complete_units.length===64,"whole parent64 input list");
  need(eq(delta.parent_component,I.parent_component)&&eq(delta.current_4011_source_return,I.parent_source_return),"function delta exact parent");
  need(delta.changed_functions.length===6&&delta.source_checks.exact_literal_edits===8,"exact six functions eight edits");
  need(delta.added_helper.source===helper,"exact added helper");
  const base49=parse(bind(I.base_unit49)),current=new Map(),availableImports=new Map();
  for(const pin of I.current_units){const raw=bind(pin),p=parse(raw),name=unitName(pin);
    need(oldInputs.complete_units.some(r=>r.name===name&&r.candidate.blob_sha===pin.blob_sha),"current64 unit identity "+name);
    current.set(name,{pin,raw,p});for(const [n,line]of p.imports)if(!availableImports.has(n))availableImports.set(n,line);
  }
  const products=[],applied=[];
  for(const [name,item]of current){
    const old=item.p,defs=new Map([...old.defs].map(([n,r])=>[n,r.source]));
    const changes=delta.changed_functions.filter(r=>unitName(r.unit)===name);
    for(const r of changes){need(old.defs.has(r.name),"changed entity belongs "+r.name);const before=old.defs.get(r.name).source;need(before===r.before.source,"complete current before "+r.name);const after=edit(before,r.literal_edits);need(after===r.after.source&&eq(H.identity(after),{blob_sha:r.after.blob_sha,bytes:r.after.bytes,sha256:r.after.sha256}),"whole after identity "+r.name);defs.set(r.name,after);shape(before);shape(after);applied.push(r);}
    const added=name===I.helper_unit?[I.helper_name]:[];
    if(added.length){need(!defs.has(I.helper_name),"new helper name");defs.set(I.helper_name,helper);}
    const roots=old.names.concat(added),local=new Set(roots),active=new Set(),done=new Set(),order=[];
    function visit(n){if(done.has(n))return;need(!active.has(n),"local DFS acyclic "+name+"/"+n);active.add(n);for(const t of calls(defs.get(n)))if(local.has(t))visit(t);active.delete(n);done.add(n);order.push(n);}
    roots.forEach(visit);
    const imported=[...new Set(roots.flatMap(n=>calls(defs.get(n))).filter(n=>!local.has(n)))].sort();
    const importLines=imported.map(n=>{const line=old.imports.get(n)||availableImports.get(n);need(typeof line==="string","existing real import ABI "+name+"/"+n);return line;});
    const raw=old.head+"exports("+old.exports.concat(added).join(",")+")\n"+importLines.join("")+order.map(n=>defs.get(n)).join("");
    const next=parse(raw);need(eq(next.names,order)&&eq([...next.imports.keys()],imported),"exact DFS and sorted imports "+name);
    const inverseDefs=new Map([...next.defs].map(([n,r])=>[n,r.source]));for(const n of added)need(inverseDefs.delete(n),"remove helper inverse");
    for(const r of changes){let body=inverseDefs.get(r.name);for(const e of [...r.literal_edits].reverse()){need(body.slice(e.offset,e.offset+e.after.length)===e.after,"unit inverse literal "+r.name);body=body.slice(0,e.offset)+e.before+body.slice(e.offset+e.after.length);}inverseDefs.set(r.name,body);}
    const restored=old.head+old.exportLine+[...old.imports.values()].join("")+old.names.map(n=>inverseDefs.get(n)).join("");
    need(restored===item.raw,"complete unit inverse "+name);
    for(const n of old.names)if(!changes.some(r=>r.name===n))need(old.defs.get(n).source===next.defs.get(n).source,"unchanged complete body "+name+"/"+n);
    const oc=old.names.flatMap(n=>calls(old.defs.get(n).source)),nc=roots.flatMap(n=>calls(defs.get(n))),ol=new Set(old.names);
    products.push({name,before:item.pin,after:{path:I.output_prefix+"candidate-units/"+name+".hepta",...H.identity(raw)},raw,whole_inverse:H.identity(restored),
      delta:{definitions:added.length,exports:added.length,calls:nc.length-oc.length,external_calls:nc.filter(n=>!local.has(n)).length-oc.filter(n=>!ol.has(n)).length},
      local_order:order,imports:imported});
  }
  need(applied.length===6,"six complete changes applied once");
  const helperStructure=shape(helper),composed=JSON.parse(parentRaw);
  composed.schema="heptatorch.f64.mean-ad.complete-composed-functions.v1";
  composed.parent_4011_component=I.parent_component;composed.parent_4011_source_return=I.parent_source_return;
  for(const r of applied){
    const prior=composed.changed_functions.find(x=>x.name===r.name);
    if(prior){need(prior.after.source===r.before.source,"existing cumulative before "+r.name);prior.after=r.after;prior.literal_edits=prior.literal_edits.concat(r.literal_edits.map(e=>({offset:e.offset,before:e.before,after:e.after})));}
    else{const name=unitName(r.unit),is49=name.endsWith("_49"),base=is49?base49:current.get(name).p,basePin=is49?I.base_unit49:current.get(name).pin;
      need(base.defs.get(r.name)?.source===r.before.source,"new cumulative baseline before "+r.name);
      composed.changed_functions.push({name:r.name,unit:name,unit_before:basePin,offset:base.defs.get(r.name).offset,before:r.before,after:r.after,parent_component:I.parent_component,literal_edits:r.literal_edits.map(e=>({offset:e.offset,before:e.before,after:e.after}))});
    }
  }
  composed.added_functions.push({name:I.helper_name,unit:I.helper_unit,raw:helper,...H.identity(helper),structure:helperStructure});
  for(const u of products){const prior=composed.candidate_units.find(r=>r.name===u.name);if(prior)prior.after=u.after;else composed.candidate_units.push({name:u.name,production_path:u.before.path,before:{blob_sha:u.before.blob_sha,bytes:u.before.bytes,sha256:u.before.sha256},after:u.after});}
  const ds=products.reduce((a,u)=>({definitions:a.definitions+u.delta.definitions,exports:a.exports+u.delta.exports,calls:a.calls+u.delta.calls,external_calls:a.external_calls+u.delta.external_calls}),{definitions:0,exports:0,calls:0,external_calls:0});
  need(ds.definitions===1&&ds.exports===1,"one new core/export");
  composed.counts={core_functions:parent.counts.core_functions+ds.definitions,native_definitions:parent.counts.native_definitions+ds.definitions,global_exports:parent.counts.global_exports+ds.exports,all_calls:parent.counts.all_calls+ds.calls,external_calls:parent.counts.external_calls+ds.external_calls,objects:64};
  composed.scope.F64_mean_AD=delta.scope;composed.scope.changed_original_functions=composed.changed_functions.length;composed.scope.added_helpers=composed.added_functions.length;composed.scope.all_other_original_functions_unchanged=4005-composed.changed_functions.length;
  need(composed.changed_functions.length===11&&composed.added_functions.length===7&&composed.candidate_units.length===7,"cumulative11 plus7 in7 units");
  for(const r of parent.changed_functions)if(!applied.some(x=>x.name===r.name))need(eq(composed.changed_functions.find(x=>x.name===r.name),r),"original parent complete row "+r.name);
  for(const r of parent.added_functions)need(eq(composed.added_functions.find(x=>x.name===r.name),r),"original parent helper exact "+r.name);
  composed.scope.F64_mean_noAD.original_Version_and_retained_functions_preserved_verbatim=false;
  composed.scope.F64_mean_noAD.preservation_note="The previous noAD helper and all six existing helpers remain byte exact; the previous canonical backward function gains only the independently described kind8 branch.";
  const inverse=JSON.parse(enc(composed));
  for(const r of applied){const old=parent.changed_functions.find(x=>x.name===r.name),at=inverse.changed_functions.findIndex(x=>x.name===r.name);if(old)inverse.changed_functions[at]=old;else inverse.changed_functions.splice(at,1);}
  inverse.added_functions.pop();inverse.candidate_units=parent.candidate_units;inverse.scope=parent.scope;inverse.counts=parent.counts;inverse.schema=parent.schema;delete inverse.parent_4011_component;delete inverse.parent_4011_source_return;
  need(enc(inverse)===parentRaw,"whole cumulative component inverse4011");
  const componentRaw=enc(composed),componentPin={path:I.output_prefix+"complete-composed-component.json",...H.identity(componentRaw)};
  const rows=oldInputs.complete_units.map(r=>{const u=products.find(x=>x.name===r.name);return {name:r.name,parent:r.candidate,candidate:u?{name:r.name,...u.after}:r.candidate,changed_from_4011:!!u};});
  need(rows.filter(r=>r.changed_from_4011).length===3,"only three current units replaced");
  for(const r of rows)if(!r.changed_from_4011)need(eq(r.parent,r.candidate),"whole current4011 unit retained "+r.name);
  const inputs={schema:"heptatorch.f64.mean-ad.complete-64-unit-inputs.v1",parent_component:I.parent_component,parent_source_return:I.parent_source_return,component:componentPin,
    core_functions:composed.counts.core_functions,native_definitions:composed.counts.native_definitions,global_exports:composed.counts.global_exports,main_calls:composed.counts.all_calls,main_external_calls:composed.counts.external_calls,
    probe_calls:composed.counts.all_calls+8,probe_external_calls:composed.counts.external_calls+7,counts_are_source_delta_expectations_pending_complete_constructor:true,complete_units:rows,unchanged_current_4011_units:61,
    actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false};
  const inputRaw=enc(inputs);
  return {schema:"heptatorch.f64.mean-ad.complete-composition-return.v1",
    outputs:[...products.map(u=>({path:u.after.path,...H.identity(u.raw),raw:u.raw})),{...componentPin,raw:componentRaw},{path:I.output_prefix+"complete-64-unit-inputs.json",...H.identity(inputRaw),raw:inputRaw}],
    unit_inverses:products.map(({raw,...u})=>u),count_delta:ds,counts:composed.counts,helper_structure:helperStructure,check_count:checks.length,
    actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false};
}
