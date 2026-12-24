async function reviewCurrentOperatorUnion(IO,H,derivationPin) {
  const checks=[],bodies=new Map(),readFacts=new Map();
  function canonical(x){if(Array.isArray(x))return x.map(canonical);if(x&&typeof x==="object")return Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])]));return x;}
  const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  const enc=x=>JSON.stringify(canonical(x),null,2)+"\n";
  const id=p=>Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,p[k]]));
  function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
  async function read(p){if(!bodies.has(p.blob_sha)){const r=await IO.read(p);need(same(H.identity(r),id(p)),"whole3ID "+p.path);bodies.set(p.blob_sha,r);readFacts.set(p.blob_sha,p);}return bodies.get(p.blob_sha);}
  const json=async p=>JSON.parse(await read(p));
  const D=await json(derivationPin),I=await json(D.input);
  for(let n=0;n<I.files.length;n+=12){const results=await Promise.allSettled(I.files.slice(n,n+12).map(read));for(const r of results)if(r.status!=="fulfilled")throw r.reason;}
  const raw=p=>{const r=bodies.get(p.blob_sha);if(typeof r!=="string"||!same(H.identity(r),id(p)))throw Error("unread fixed body "+p.path);return r;};
  const registry=new Map(I.files.map(p=>[p.path,p]));
  need(registry.size===243&&same([...registry.keys()],[...registry.keys()].sort()),"243 exact unique ordered registry paths");
  need(I.file_count===243&&I.python_count===120&&I.full_file_bytes===14709375&&I.files.filter(p=>p.path.endsWith(".py")).length===120&&I.files.reduce((n,p)=>n+p.bytes,0)===14709375,"exact243/120/14709375 registry");
  need(same(I.program,D.program)&&same(registry.get(I.program.path),I.program),"whole executing program fixed");
  const MI=JSON.parse(raw(I.inputs.metadata_owner)),HI=JSON.parse(raw(I.inputs.heaviside)),BI=JSON.parse(raw(I.inputs.backward_client));
  for(const p of [...MI.fixed_dependencies,...HI.fixed_dependencies,...Object.values(I.inputs)])need(registry.has(p.path)&&same(id(registry.get(p.path)),id(p)),"exact fixed runtime dependency "+p.path);
  need(same(MI.programs.apply,I.programs.metadata_owner)&&same(HI.incremental_routes,I.runtime_routes),"unchanged original metadata and Heaviside APIs");
  const C=await json(D.original_contract),PM=await json(D.canonical_runtime_parts);
  need(PM.parts_count===21&&PM.parts.length===21,"all21 physical canonical aggregate parts");
  let canonicalRaw="",offset=0;
  for(let n=0;n<PM.parts.length;n++){const p=PM.parts[n],r=await read(p.pin);need(p.ordinal===n&&p.byte_offset===offset,"exact whole part boundary "+n);canonicalRaw+=r;offset+=H.identity(r).bytes;}
  need(same(H.identity(canonicalRaw),I.canonical_runtime)&&same(H.identity(canonicalRaw),id(PM.logical_original)),"complete14593404 canonical aggregate3ID");
  const parse=function parse(raw){let cursor=raw.indexOf("\n")+1;if(!raw.startsWith("hia-asm.v1 "))throw Error("HIA program header");if(raw.startsWith("exports(",cursor))cursor=raw.indexOf("\n",cursor)+1;const defs=new Map(),imports=new Map();while(cursor<raw.length){const headerEnd=raw.indexOf("\n",cursor)+1;if(headerEnd<=cursor)throw Error("unfinished header");const header=raw.slice(cursor,headerEnd),match=/^fn ([A-Za-z0-9_]+)\(/.exec(header);if(!match||defs.has(match[1])||imports.has(match[1]))throw Error("invalid/duplicate HIA header "+cursor);if(header.endsWith(" external()\n")){imports.set(match[1],header);cursor=headerEnd;continue;}if(!/ entry\([A-Za-z0-9_]+\)\n$/.test(header))throw Error("invalid entry");const end=raw.indexOf("\nend\n",headerEnd);if(end<0)throw Error("unterminated HIA body");defs.set(match[1],{body:raw.slice(cursor,end+5),offset:cursor});cursor=end+5;}return{defs,imports};};
  function replace(body,old,next,label){need(old.length>0&&next.length>0&&old!==next&&body.split(old).length===2,"unique full before "+label);const out=body.replace(old,next);need(out.split(next).length===2&&out.replace(next,old)===body,"complete forward/inverse "+label);return out;}
  const before=parse(canonicalRaw);
  let finalRaw=canonicalRaw;
  for(const route of I.runtime_routes){need(before.defs.get(route.name)?.body===raw(route.before),"exact divrem precursor "+route.name);finalRaw=replace(finalRaw,raw(route.before),raw(route.after),route.name);}
  need(same(H.identity(finalRaw),I.final_runtime),"complete14594105 final aggregate3ID");
  let back=finalRaw;for(const route of [...I.runtime_routes].reverse())back=replace(back,raw(route.after),raw(route.before),"aggregate inverse "+route.name);
  need(back===canonicalRaw,"whole canonical aggregate recovered");
  const final=parse(finalRaw),names=[...before.defs.keys()],changed=[];
  const header=r=>r.slice(0,r.indexOf("\n")).replace(/ entry\([^)]*\)$/,"").replace(/\b[A-Za-z_][A-Za-z_0-9]*:/g,":");
  const calls=r=>[...new Set([...r.matchAll(/\{"function"\s*:\s*"([A-Za-z_0-9]+)"\}/g)].map(m=>m[1]))].sort();
  need(names.length===4211&&same(names,[...final.defs.keys()])&&before.imports.size===0&&final.imports.size===0,"whole4211 definitions and order");
  let abi=true;for(const name of names){const b=before.defs.get(name).body,a=final.defs.get(name).body;if(b!==a)changed.push(name);abi=abi&&header(b)===header(a)&&same(calls(b),calls(a));}
  need(abi&&same(changed.slice().sort(),I.runtime_routes.map(r=>r.name).sort()),"all4211 ABI/callees and4209 unchanged canonical bodies");
  const count=r=>({functions:parse(r).defs.size,blocks:(r.match(/^block /gm)||[]).length,instructions:r.split(" = ").length-1});
  need(same(count(finalRaw),I.runtime_counts)&&same(I.runtime_counts,{functions:4211,blocks:43201,instructions:198514}),"complete4211/43201/198514 aggregate counts");
  const builder=raw(MI.owner_metadata.after_builder),limits=JSON.parse(/LIMITS = (\{[\s\S]*?\})\n/.exec(builder)[1]);
  need(Object.keys(limits).length===14&&same(limits,C.limits),"all14 original builder limits unchanged");
  function external(r){const p=parse(r);return [...r.matchAll(/\{"function"\s*:\s*"([A-Za-z_0-9]+)"\}/g)].filter(m=>p.imports.has(m[1])).length;}
  const units={},originalChanged=[];let callDelta=0;
  for(const row of D.original_runtime_units){
    const unit=row.name.slice(0,-6),old=await read(row.pin),p=parse(old);let next=old,canonicalUnit=old;const changedNames=[];
    for(const [name,record]of p.defs){const target=final.defs.get(name)?.body,previous=before.defs.get(name)?.body;if(typeof target!=="string"||typeof previous!=="string")throw Error("missing original unit function "+name);if(record.body!==target){next=replace(next,record.body,target,unit+":"+name);changedNames.push(name);}if(record.body!==previous)canonicalUnit=replace(canonicalUnit,record.body,previous,"canonical "+unit+":"+name);}
    const q=parse(next),counts=count(next);
    need(same([...p.imports],[...q.imports])&&same([...p.defs.keys()],[...q.defs.keys()]),"whole original unit imports/definitions "+unit);
    need(same(H.identity(next),I.final_runtime_units[unit]),"whole final unit3ID "+unit);
    if(I.unit_carriers[unit])need(raw(I.unit_carriers[unit])===next,"whole retained unit carrier "+unit);
    let inBounds=H.identity(next).bytes<=limits.source_bytes&&q.defs.size+q.imports.size<=limits.functions&&counts.blocks<=limits.blocks&&counts.instructions<=limits.instructions;
    for(const record of q.defs.values())inBounds=inBounds&&(record.body.match(/^block /gm)||[]).length<=limits.blocks_per_function&&[...record.body.matchAll(/^block [A-Za-z_0-9]+\(([^\n]*)\)$/gm)].every(m=>m[1]===""||m[1].split(",").length<=limits.parameters);
    need(inBounds,"all unchanged applicable source limits "+unit);
    let inverse=next;for(const name of changedNames.slice().reverse())inverse=replace(inverse,final.defs.get(name).body,p.defs.get(name).body,"unit inverse "+unit+":"+name);
    need(inverse===old,"whole original unit recovered "+unit);
    callDelta+=external(next)-external(old);originalChanged.push(...changedNames);
    units[unit]={original:id(row.pin),canonical:H.identity(canonicalUnit),final:H.identity(next),changed_functions:changedNames,...counts,signatures:q.defs.size+q.imports.size,external_before:external(old),external_after:external(next)};
  }
  need(same(originalChanged.slice().sort(),I.changed_original_runtime_functions),"exact6 original changed runtime functions");
  need(final.defs.get("rankn_clone_common_store").body===raw(MI.fixed.after_function),"whole original canonical Bool store");
  const projected=replace(canonicalRaw,raw(D.geometry_route.after),raw(D.geometry_route.before),"complete actual four-family projection");
  need(same(H.identity(projected),I.actual_four_family.runtime),"whole actual four-family14593123 source recovered");
  const ownerBefore=await read(D.original_owner),ownerAfter=raw(MI.owner_metadata.after_owner),ob=parse(ownerBefore),oa=parse(ownerAfter);
  need(ob.defs.size===10&&oa.defs.size===10&&same([...ob.defs].filter(([name,r])=>oa.defs.get(name)?.body!==r.body).map(([name])=>name),["step_impl"]),"whole10 Owner functions and9 unchanged bodies");
  callDelta+=external(ownerAfter)-external(ownerBefore);
  need(C.counts.external_calls+callDelta===22179&&I.external_source_call_sites===22179,"whole affected-source deltas22154 to22179; no physical relocation claim");
  const bm=JSON.parse(raw(MI.owner_metadata.after_manifest)),fm=JSON.parse(raw(I.manifest)),generated=JSON.parse(JSON.stringify(bm));
  generated.name+="-operator-union-v1";generated.runtime={...generated.runtime,sha256:I.final_runtime.sha256,...I.runtime_counts};
  for(const row of generated.units)if(I.unit_carriers[row.name])row.sha256=I.final_runtime_units[row.name].sha256;
  need(enc(generated)===raw(I.manifest),"complete generated final manifest");
  const inverse=JSON.parse(JSON.stringify(fm));inverse.name=bm.name;inverse.runtime=bm.runtime;for(let n=0;n<inverse.units.length;n++)if(I.unit_carriers[inverse.units[n].name])inverse.units[n].sha256=bm.units[n].sha256;
  need(enc(inverse)===raw(MI.owner_metadata.after_manifest),"complete metadata manifest inverse");
  need(fm.units.length===52&&fm.units.filter(r=>r.expected_object_sha256).length===1&&fm.units.find(r=>r.expected_object_sha256).name==="rng03"&&!("expected_native_sha256"in fm),"all52 records and only existing rng03 object expectation");

  const protectedFunctions={},MD=JSON.parse(raw(I.metadata_provider_contract)),KD=JSON.parse(raw(I.dtype_kernel_contract)),CD=JSON.parse(raw(I.comparison_hia_contract)),UI=JSON.parse(raw(I.unary_source_input));
  for(const [kind,rows]of [["metadata_entry_and_finish",MD.whole_q6_entry_and_provider_functions.functions],["cast",KD.functions],["comparison",CD.original_HIA_bodies]]){
    need(rows.length===D.retained_protected_function_populations[kind],"whole protected population "+kind);
    protectedFunctions[kind]=rows.map(row=>{const body=row.body,pin=row.identity||id(row),found=final.defs.get(row.name);need(found?.body===body&&before.defs.get(row.name)?.body===body&&same(H.identity(body),pin),"whole retained provider "+kind+":"+row.name);return{name:row.name,identity:pin,final_offset_bytes:found.offset};});
  }
  protectedFunctions.unary=UI.hia_contract.functions.map(row=>{const f=final.defs.get(row.name);need(f&&same(H.identity(f.body),row.identity)&&before.defs.get(row.name).body===f.body,"whole retained unary "+row.name);return{name:row.name,identity:row.identity,final_offset_bytes:f.offset};});
  need(protectedFunctions.unary.length===7,"all7 original unary functions");
  const ids=values=>Object.fromEntries(Object.entries(values).map(([name,r])=>[name,H.identity(r)]));
  let client={};for(const[name,p]of Object.entries(BI.client_before14))client[name]=raw(p);
  const BD=JSON.parse(raw(BI.delta));for(const edit of BD.edits)client["heptatorch/_tensor.py"]=replace(client["heptatorch/_tensor.py"],edit.before,edit.after,"backward final client");
  need(Object.keys(client).length===14&&same(ids(client),I.final_client14),"complete final14 client identity");
  let current={...client};const lineage=[];
  for(const stage of [...I.client_stages].reverse()){
    const delta=JSON.parse(raw(stage.pin)),backward=stage.format==="backward_edits",oldMap=backward?delta.before14:delta.before,newMap=backward?delta.after14:delta.after;
    const edits=stage.format==="whole_method"?[{before:delta.before_method,after:delta.after_method,count:delta.literal_occurrences}]:delta.edits.map(e=>({before:e.before,after:e.after,count:e.occurrences??e.count??1}));
    need(edits.length===stage.literal_groups&&edits.every(e=>e.count===1)&&same(ids(current),newMap),"exact complete next14 "+stage.kind);
    const next=current["heptatorch/_tensor.py"];for(const edit of edits.slice().reverse())current["heptatorch/_tensor.py"]=replace(current["heptatorch/_tensor.py"],edit.after,edit.before,"client inverse "+stage.kind);
    need(same(ids(current),oldMap),"complete previous14 "+stage.kind);let forward=current["heptatorch/_tensor.py"];
    for(const edit of edits)forward=replace(forward,edit.before,edit.after,"client forward "+stage.kind);
    need(forward===next,"whole client reforward "+stage.kind);
    lineage.unshift({kind:stage.kind,literal_groups:edits.length,before14:oldMap,after14:newMap});
  }
  need(same(ids(current),I.actual_four_family.client14),"whole actual four-family14 recovered by full inverse");
  need(Object.keys(current).filter(name=>current[name]!==client[name]).join()==="heptatorch/_tensor.py","other13 modules wholly identical");
  function pyBody(text,name,kind="def"){
    const marker=kind+" "+name+(kind==="def"?"(":":"),at=text.startsWith(marker)?0:text.indexOf("\n"+marker)+1;
    if(at<0||!text.slice(at).startsWith(marker))throw Error("missing Python symbol "+name);
    const rest=text.slice(at),line=rest.indexOf("\n")+1,next=/^(?:def |class |[A-Z][A-Z0-9_]*\s*=|if __name__)/m.exec(rest.slice(line));
    return(next?rest.slice(0,line+next.index):rest).trimEnd()+"\n";
  }
  const code=raw(I.program),common=raw(D.common_original_program),helpers=[];
  for(const name of D.common_functions){const b=pyBody(common,name),a=pyBody(code,name);need(b===a,"whole unchanged common utility "+name);helpers.push({name,identity:H.identity(a)});}
  need(pyBody(code,"Custody","class")===pyBody(common,"Custody","class"),"whole original physical Custody class");
  need(code.includes('compile(raw, str(relative(root, pin["path"])), "exec", dont_inherit=True, optimize=0)')&&code.includes('sum(pin["bytes"] for pin in registry.values()) == I["full_file_bytes"]')&&!code.includes("import subprocess")&&!code.includes("import torch"),"complete dynamic registry bytecount and pre-import CPython compile gate");
  need(code.includes('stage / "candidate", stage / "client14", custody, metadata)')&&code.includes('projection == before and actual[OWNER] == before[OWNER]')&&code.includes('original1438_controls_refer_to_metadata_source_report=True'),"strict1438 metadata gate separate from exact whole final inverse");
  need(code.includes('same(merged, passed["merged_controls"])')&&code.includes('same(metadata_final, passed["metadata_repair"]["candidate"])')&&code.includes('same(dtype_final, typed["complete_controls"]["complete_dtype_controls"])')&&code.includes('same(clone_final, typed["complete_controls"]["complete_preserved_clone_controls"])'),"complete final1837/558/277 reports compared without summaries");
  need(code.includes('limit=32 << 20')&&code.includes('len(raw) <= 64 << 20')&&code.includes('custody.read(output / "REPORT.json", identity(raw), 64 << 20)')&&code.includes('inventory(output) == sorted(expected_files)'),"whole source/report byte bounds and exact final inventory");
  need(I.report_roles.length===7&&new Set(I.report_roles).size===7&&D.physical_outputs.total_files===246,"seven full reports and246 total files");
  const physical=[...readFacts.values()].sort((a,b)=>a.path.localeCompare(b.path));
  return{schema:"heptatorch.current-operator-union.hosted-review.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_PENDING_ACTUAL_CPYTHON",
    checks:checks.length,complete_read_count:physical.length,complete_read_bytes:physical.reduce((n,p)=>n+p.bytes,0),
    complete_inputs:physical,canonical_runtime:H.identity(canonicalRaw),final_runtime:H.identity(finalRaw),
    runtime_counts:I.runtime_counts,changed_canonical_functions:changed,changed_original_runtime_functions:originalChanged.slice().sort(),
    complete_unit_facts:units,owner:{original:id(D.original_owner),final:H.identity(ownerAfter),external_before:external(ownerBefore),external_after:external(ownerAfter)},
    derived_external_source_call_sites:22179,physical_relocations_observed:false,complete_protected_functions:protectedFunctions,
    complete_client_lineage:lineage,complete_final_client14:ids(client),unchanged_common_utilities:helpers,
    whole_forward_inverse:true,actual_CPython:false,actual_HIA:false,actual_Torch:false,
    numeric_qualification_transferred:false,full_PyTorch_qualification:false,checks_complete:checks};
}
