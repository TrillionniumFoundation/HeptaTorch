function buildSelfSeedCurrentSource(I, B, H) {
  const need = (ok, label) => { if (!ok) throw Error(label); };
  const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  const id = p => ({blob_sha:p.blob_sha, bytes:p.bytes, sha256:p.sha256});
  const raw = p => {const s=B[p.blob_sha]; need(typeof s==="string" && same(H.identity(s),id(p)), "whole fixed source "+p.path); return s;};
  const json = p => JSON.parse(raw(p));
  const clone = x => JSON.parse(JSON.stringify(x));
  const files = [];
  function emit(path, value) {const text=JSON.stringify(value,null,2)+"\n"; const pin={path,...H.identity(text)}; need(pin.bytes<=1048576,"unchanged one MiB physical output"); files.push({pin,raw:text}); return pin;}
  need(I.schema==="heptatorch.permute-self-seed-storage.current4019-constructor-input.v1" &&
       I.candidate_prefix==="continuation/f64_permute_gradient_layout_v1/self-seed-storage-v1/native-qualification-v1/",
       "closed isolated current4019 constructor");
  const N=I.candidate_prefix, F=json(I.parent_fixture), R=json(I.parent_construction),
        C=json(I.parent_component), M=json(I.candidate_unit_inputs), P=json(I.source_derivation),
        PM=json(I.base_plan_manifest), oldUnits=json(I.parent_unit_inputs);
  raw(I.source_ancestry);
  need(same(F.candidate_component,I.parent_component) && same(F.source_construction,I.parent_construction)
       && same(R.complete_unit_inputs,I.parent_unit_inputs) && same(M.parent,I.parent_unit_inputs)
       && same(P.candidate_manifest,I.candidate_unit_inputs), "complete fixed current-parent joins");
  let wholePlan="", offset=0;
  for(let i=0;i<PM.complete_ordered_parts.length;i++){
    const p=PM.complete_ordered_parts[i], part=raw(p);
    need(p.ordinal===i && p.start===offset && p.end_exclusive===offset+p.bytes && part.length===p.bytes,
         "exact ordered complete plan part coordinates");
    wholePlan+=part;offset+=p.bytes;
  }
  need(same(H.identity(wholePlan),PM.whole),"whole original plan reconstructed from all physical parts");
  const plan=JSON.parse(wholePlan);
  function parseUnit(raw){const head=/^hia-asm\.v1 hepta\.hia\.program\.v8 ([A-Za-z_]\w*)\nexports\(([^)]*)\)\n/.exec(raw);if(!head)throw "header";const defs=[],imports={};let c=head[0].length;while(c<raw.length){const m=/^fn ([A-Za-z_]\w*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\([A-Za-z_]\w*\))\n/.exec(raw.slice(c));if(!m)throw "fn at "+c;const signature={params:m[2]?m[2].split(",").map(x=>x.split(":")[1]):[],returns:m[3]?m[3].split(","):[],effects:m[4]?m[4].split(",").sort():[]};if(m[5]==="external()"){imports[m[1]]=signature;c+=m[0].length;continue;}const e=raw.indexOf("\nend\n",c+m[0].length);if(e<0)throw "end";const body=raw.slice(c,e+5);defs.push({name:m[1],body,signature});c=e+5;}return {name:head[1],exports:head[2].split(","),imports,defs};}
  const records=[], beforeDefs={}, afterDefs={};
  need(M.units.length===64 && oldUnits.complete_units.length===64,"complete ordered64 units");
  for(let i=0;i<M.units.length;i++){
    const u=M.units[i], old=oldUnits.complete_units[i], before=raw(u.parent), after=raw(u.candidate);
    need(u.ordinal===i && u.name===old.name &&
         same(id(u.parent),id(old.candidate)) && u.parent.path===old.candidate.path,
         "exact current-parent unit identity and order");
    const left=parseUnit(before), right=parseUnit(after);
    need(same(left.exports,right.exports) && same(left.imports,right.imports) &&
         same(left.defs.map(x=>[x.name,x.signature]),right.defs.map(x=>[x.name,x.signature])),
         "complete exports, imports, function order and ABI unchanged");
    if(u.changed){
      need(u.name==="main_callforward_3908_v1_41" && before.split(P.function.before).length===2
           && after.split(P.function.after).length===2
           && before.replace(P.function.before,P.function.after)===after
           && after.replace(P.function.after,P.function.before)===before,"whole exact seed unit forward/inverse");
    } else need(same(u.parent,u.candidate) && before===after,"all other complete units unchanged");
    if(!["rng03","owners"].includes(u.name)){
      for(const [parsed,dict] of [[left,beforeDefs],[right,afterDefs]])
        for(const f of parsed.defs){need(!(f.name in dict),"unique core function");dict[f.name]=f.body;}
    }
    records.push({name:u.name,before:u.parent,after:u.candidate,parsed:right,raw:after});
  }
  need(M.units.filter(u=>u.changed).length===1,"one changed unit only");
  const order=plan.whole_current_aggregate_definition_order.concat(C.added_functions.map(x=>x.name));
  need(order.length===4019 && Object.keys(beforeDefs).length===4019 && Object.keys(afterDefs).length===4019,
       "complete original4005 plus14 current helpers");
  const header=R.aggregate_reconstruction.fixed_header;
  const before=header+order.map(n=>beforeDefs[n]).join(""), after=header+order.map(n=>afterDefs[n]).join("");
  need(same(H.identity(before),R.candidate_source) &&
       before.replace(P.function.before,P.function.after)===after &&
       after.replace(P.function.after,P.function.before)===before,"entire current4019 aggregate forward/inverse");
  const candidateSource=H.identity(after), manifest=clone(R.manifest);
  manifest.name="self-seed-storage-current4019-v1";
  manifest.runtime={path:"runtime.hepta",sha256:candidateSource.sha256,functions:4019,
      blocks:(after.match(/^block /gm)||[]).length,instructions:(after.match(/ = /g)||[]).length};
  manifest.units=records.map(r=>({name:r.name,path:"units/"+r.name+".hepta",sha256:r.after.sha256}));
  let allCalls=0, externalCalls=0;
  for(const r of records)for(const f of r.parsed.defs)
    for(const m of f.body.matchAll(/\{"function":"([A-Za-z_]\w*)"\}/g)){allCalls++;if(m[1] in r.parsed.imports)externalCalls++;}
  need(allCalls===45458 && externalCalls===31868 && externalCalls<32768,
       "complete actual main source call census and strict bound");
  const cc=clone(C), seed=cc.added_functions.find(x=>x.name==="f64permute_seed_v1");
  need(seed.raw===P.function.before,"exact original helper");
  seed.raw=P.function.after;Object.assign(seed,H.identity(seed.raw));
  const ssa=new Set();
  for(const m of seed.raw.matchAll(/^block ([^(]+)\(([^)]*)\)/gm))
    for(const p of m[2].split(",").filter(Boolean))ssa.add(p.split(":")[0]);
  for(const m of seed.raw.matchAll(/^  (\w+):\w+ =/gm))ssa.add(m[1]);
  seed.structure={blocks:(seed.raw.match(/^block /gm)||[]).length,SSA:ssa.size};
  cc.candidate_units.find(x=>x.name==="main_callforward_3908_v1_41").after=
      M.units.find(x=>x.name==="main_callforward_3908_v1_41").candidate;
  cc.schema="heptatorch.permute-self-seed-storage.current4019-complete-component.v1";
  cc.status="HELD_SOURCE_CANDIDATE_NATIVE_NOT_ADMITTED";
  cc.self_seed_successor={parent_component:I.parent_component,parent_construction:I.parent_construction,
      parent_manifest:I.parent_unit_inputs,candidate_manifest:I.candidate_unit_inputs,
      complete_seed_derivation:I.source_derivation,only_changed_existing_helper:"f64permute_seed_v1",
      other63whole_units_unchanged:true,other101unit41_functions_unchanged:true,
      original_Owner_unchanged:true,numerical_qualification_transferred:false};
  const cp=emit(N+"complete-component.json",cc);
  const source={schema:"heptatorch.permute-self-seed-storage.current4019-source-construction.v1",
      status:"HELD_SOURCE_CANDIDATE_NATIVE_NOT_ADMITTED",base_SOURCE:F.base_source,
      base_SOURCE_snapshot:F.base_SOURCE_snapshot,parent_current_construction:I.parent_construction,
      parent_current_component:I.parent_component,parent_current_fixture:I.parent_fixture,
      parent_source_admission:F.union_source_inputs,candidate_component:cp,
      complete_unit_inputs:I.candidate_unit_inputs,complete_seed_derivation:I.source_derivation,
      source_image_ancestry:I.source_ancestry,candidate_source:candidateSource,
      main:{...R.main,all_calls:allCalls,external_calls:externalCalls},
      probe:{...R.probe,all_calls:R.probe.all_calls+allCalls-R.main.all_calls,
          external_calls:R.probe.external_calls+externalCalls-R.main.external_calls},
      manifest,aggregate_reconstruction:{...R.aggregate_reconstruction},
      current_parent_aggregate:R.candidate_source,
      whole_aggregate_forward_inverse:{before:R.candidate_source,after:candidateSource,
          before_function:P.function.identities.before,after_function:P.function.identities.after,
          offset_bytes:before.indexOf(P.function.before),whole_forward:true,whole_inverse:true},
      complete_unit_parent_forward_inverses:records.map(r=>({name:r.name,before:r.before,after:r.after,
          changed:r.before.blob_sha!==r.after.blob_sha,whole_forward:true,whole_inverse:true})),
      source_only:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,
      original_Owner_unchanged:true,old4010_image_qualification_transferred:false,
      current4019_numerical_qualification_transferred:false,Owner_c7_included:false};
  const sp=emit(N+"construction.json",source), mp=emit(N+"manifest.json",manifest);
  return {schema:"heptatorch.permute-self-seed-storage.current4019-constructor-return.v1",
      files,component:cp,construction:sp,manifest:mp,candidate_source:candidateSource,
      actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,
      actual_SOURCE_report:null,native_activation_permitted:false};
}
