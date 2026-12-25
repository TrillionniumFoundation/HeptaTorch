return async function reviewThreeCapacityPreimages(IO,H) {
 const INPUT={"path":"continuation/f32_capacity_three_preimage_review_v1/input.json","blob_sha":"13cf6320bc6e4092b5ecbfda39b863d963e86e83","bytes":30206,"sha256":"d670f6b4d70e400710930b6c9c152a5cd1d972a1b28aa7fd36f7c60692fa22c2"},checks=[],facts=[];
 const need=(v,m)=>{if(!v)throw Error("three F32 preimages: "+m);checks.push(m);};
 const sorted=v=>Array.isArray(v)?v.map(sorted):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,sorted(v[k])])):v;
 const same=(a,b)=>JSON.stringify(sorted(a))===JSON.stringify(sorted(b));
 const three=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 async function read(p){const r=await IO.read(p),raw=typeof r==="string"?r:r.raw;need(same(H.identity(raw),three(p)),"complete 3ID "+p.path);facts.push(p);return raw;}
 const C=JSON.parse(await read(INPUT));
 need(C.schema==="heptatorch.f32-three-capacity-preimage-review.input.v1","fixed source-location schema");
 const list=[C.baseline.input,C.baseline.derivation,C.recovery_input,C.export_manifest,...C.capsules.flatMap(x=>[x.index,x.readme]),C.round_patch,C.round_proof,...C.units.flatMap(x=>x.physical),...C.original_endpoints.map(x=>x.pin)];
 need(new Set(list.map(p=>p.path)).size===list.length,"all complete logical source paths distinct");
 const raw=new Map();
 for(let at=0;at<list.length;at+=4){const batch=list.slice(at,at+4),rs=await Promise.allSettled(batch.map(p=>IO.read(p)));
 for(let j=0;j<rs.length;j++){if(rs[j].status!=="fulfilled")throw rs[j].reason;const p=batch[j],body=rs[j].value;need(same(H.identity(body),three(p)),"complete member "+p.path);raw.set(p.path,body);facts.push(p);}}
 const json=p=>JSON.parse(raw.get(p.path)),I=json(C.baseline.input),D=json(C.baseline.derivation),RI=json(C.recovery_input),EM=json(C.export_manifest),proof=json(C.round_proof),patch=json(C.round_patch);
 need(same(I.source82,D.source82_after)&&Object.keys(I.source82).length===82,"same complete Pool after source82 descriptors");
 need(same(I.client14,D.client14)&&Object.keys(I.client14).length===14,"same original client14 descriptor domain");
 need(Object.keys(I.original14_limits).length===14,"original fourteen limits");
 const metadata=new Map(C.capsules.map(c=>[c.name,json(c.index)]));
 for(const c of C.capsules){const m=metadata.get(c.name);need(same(m.limits,I.original14_limits),"exact original limits "+c.name);need(m.behavior_qualified===false,"no donor behavior qualification "+c.name);}
 const parse=(body,label)=>{const m=[...body.matchAll(/^fn ([^\s(]+)\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n/gm)],map=new Map(m.map(x=>[x[1],x[0]]));need(map.size===m.length,"unique whole definitions "+label);need(m.length===(body.match(/^fn [^\n]* entry\([^\n]*\)$/gm)||[]).length,"no body header skipped "+label);return map;};
 const unitMaps=new Map(),wholeUnits=[];
 for(const row of C.units){const u=row.unit,body=row.physical.map(p=>raw.get(p.path)).join("");need(same(H.identity(body),u.identity),"whole unit reconstructed "+u.name);
 const sourcePath="tools/current_runtime/source/"+u.path;
 need(same(D.source82_after[sourcePath],u.identity),"current Pool unit descriptor "+u.name);
 need(same(D.module_plan.complete_units.find(x=>x.name===u.name),u),"complete declared unit record "+u.name);
 for(const p of row.physical)need(I.files.some(x=>same(x,p)),"unit carrier in current complete input "+p.path);
 if(row.physical.length>1){const e=EM.domains.parent82[sourcePath];need(same(three(e.original),u.identity)&&e.parts.length===row.physical.length,"fixed complete original split unit "+u.name);let offset=0;
 e.parts.forEach((p,i)=>{need(p.offset===offset&&same(three(p),three(row.physical[i])),"complete original part and offset "+u.name+"/"+i);need(same(RI.parts[p.blob_sha],row.physical[i]),"fixed recovery carrier "+u.name+"/"+i);offset+=p.bytes;});need(offset===u.identity.bytes,"whole split-unit byte coverage "+u.name);}
 const defs=parse(body,u.name);need(defs.size===u.counts.functions,"complete definition census "+u.name);unitMaps.set(u.name,defs);wholeUnits.push({name:u.name,identity:u.identity,physical:row.physical,functions:defs.size});}
 need(wholeUnits.length===6&&wholeUnits.reduce((n,x)=>n+x.functions,0)===693,"six complete selected units and 693 definitions");
 const endpoints=new Map();
 for(const e of C.original_endpoints){const body=raw.get(e.pin.path),m=metadata.get(e.cap),decl=m.variants[e.variant].changed[e.name];
 need(same(decl[e.kind],e.desc)&&decl.owner===e.owner,"complete original declared endpoint "+e.name+"/"+e.kind);
 need(e.pin.path==="tools/current_runtime/"+e.cap+"/"+e.desc.path&&H.identity(body).bytes===e.desc.bytes&&H.identity(body).sha256===e.desc.sha256,"exact original path and complete body "+e.name+"/"+e.kind);
 const defs=parse(body,e.pin.path);need(defs.size===1&&defs.get(e.name)===body,"one whole endpoint with no omitted prefix/suffix "+e.name+"/"+e.kind);
 endpoints.set(e.cap+"/"+e.name+"/"+e.kind,{pin:e.pin,body});}
 need(endpoints.size===10,"ten original complete before/after endpoint files");
 const results=[];
 for(const expected of C.expected_rows){const body=unitMaps.get(expected.owner).get(expected.name);need(!!body,"target defined in complete declared owner "+expected.name);
 let before,after,origin;
 if(expected.cap==="ordinary_f32_capacity_round_sign_r46_v1"){
  const a=proof.aliases.find(x=>x.name===expected.name);need(!!a,"whole alias proof "+expected.name);before=a.complete_before;after=a.complete_after;
  need(H.identity(before).bytes===a.before.bytes&&H.identity(before).sha256===a.before.sha256&&H.identity(after).bytes===a.after.bytes&&H.identity(after).sha256===a.after.sha256,"complete proof endpoint identities "+expected.name);
  const path="tools/current_runtime/source/units/"+expected.owner+".hepta",edits=patch[path].filter(e=>e.before===before&&e.after===after);
  need(edits.length===1&&patch["tools/current_runtime/source/runtime.hepta"].filter(e=>e.before===before&&e.after===after).length===1,"same exact unit and aggregate donor edit "+expected.name);
  const canonical=unitMaps.get(C.canonical_owners[a.canonical]).get(a.canonical);
  need(canonical===a.complete_canonical,"complete current canonical function equals donor "+a.canonical);
  need(before.replace("fn "+a.name+"(","fn "+a.canonical+"(")===canonical,"complete original function differs from canonical only in declared name "+expected.name);
  origin={proof:C.round_proof,patch:C.round_patch,canonical:{name:a.canonical,owner:C.canonical_owners[a.canonical],identity:H.identity(canonical)}};
 }else{const b=endpoints.get(expected.cap+"/"+expected.name+"/before"),a=endpoints.get(expected.cap+"/"+expected.name+"/after");before=b.body;after=a.body;origin={before:b.pin,after:a.pin};}
 need(before.split("\n")[0]===after.split("\n")[0],"same complete target ABI/header "+expected.name);
 const state=body===before?"before":body===after?"after":"neither";
 need(state===expected.state&&state==="before","whole exact before location "+expected.name);
 need(same(H.identity(body),expected.current),"whole current function identity "+expected.name);
 results.push({name:expected.name,owner:expected.owner,capsule:expected.cap,variant:expected.variant,state,current:H.identity(body),before:H.identity(before),after:H.identity(after),origin});}
 need(results.length===8&&new Set(results.map(x=>x.name)).size===8,"eight distinct exact whole preimages");
 return {schema:"heptatorch.f32-three-capacity-preimage-review.findings.v1",status:"PASS_COMPLETE_SELECTED_FUNCTION_LOCATION_ONLY",fixed_main:C.fixed_main,baseline:C.baseline,current_runtime_descriptor:I.source_runtime,source_counts:I.source_counts,whole_inputs:facts,whole_input_summary:{files:facts.length,bytes:facts.reduce((n,p)=>n+p.bytes,0),unique_blobs:new Set(facts.map(p=>p.blob_sha)).size},selected_units:wholeUnits,selected_definitions:693,original_endpoint_files:10,whole_alias_endpoints_and_canonical_bodies_checked:3,results,limits:I.original14_limits,scope:{complete_aggregate_rebuilt:false,all64_units_replayed:false,current_all_callers_or_effects_or_import_graph_qualified:false,CPython_executed:false,native_executed:false,new_workflow:false,new_case_population:false,production_source_mutated:false,historical_image_savings_summed:false,qualification_transferred:false},next_required:"Bind the exact eventual parent; preserve complete function/caller/effect/import and module dependencies, all14 clients and limits; execute a new actual combined build before assigning any native capacity result.",checks:checks.length,checks_complete:checks};
};
