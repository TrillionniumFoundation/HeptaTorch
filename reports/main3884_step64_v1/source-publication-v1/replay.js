async function replayMain3884Step64Publication(ready, readBlobRawString, phase, onProgress) {
  "use strict";
  const allowed=["portable","publication","component","compose","typed","grouping","emission","inputs"];
  if(!allowed.includes(phase))throw Error("choose exactly one fixed source phase");
  const U=new Function(ready.complete_identity_source)(),identity=U.identity;
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),json=x=>JSON.stringify(x,null,2)+"\n";
  const need=(v,m)=>{if(!v)throw Error("3884 phased source replay: "+m);};
  const reads=[];
  async function read(row){
    need(row&&/^[a-f0-9]{40}$/.test(row.blob_sha),"complete immutable blob locator");
    const raw=await readBlobRawString(row.blob_sha);
    need(typeof raw==="string"&&same(identity(raw),{bytes:row.bytes,sha256:row.sha256}),"whole original blob "+(row.path||row.blob_sha));
    reads.push({blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256});
    return raw;
  }
  async function joined(index){
    const out=[];let offset=0;
    for(let i=0;i<index.parts.length;i++){
      const p=index.parts[i];need(p.ordinal===i&&p.offset===offset,"ordered complete byte ranges");
      const raw=await read(p);need(/^[\x00-\x7f]*$/.test(raw),"ASCII byte-coordinate source/report");
      out.push(raw);offset+=p.bytes;
    }
    const raw=out.join("");
    need(offset===index.bytes&&same(identity(raw),{bytes:index.bytes,sha256:index.sha256}),"complete concatenated whole identity");
    return raw;
  }
  async function compareParts(raw,index){
    need(same(identity(raw),{bytes:index.bytes,sha256:index.sha256}),"actual complete result identity");
    let offset=0;
    for(let i=0;i<index.parts.length;i++){
      const p=index.parts[i];need(p.ordinal===i&&p.offset===offset,"actual comparison interval");
      const original=await read(p);need(raw.slice(offset,offset+p.bytes)===original,"complete original result part "+i);offset+=p.bytes;
    }
    need(offset===raw.length,"whole result EOF without truncation");
  }
  const summary={schema:"heptatorch.main3884-step64.complete-phased-source-replay.v1",phase,status:"PASS_COMPLETE_SOURCE_PHASE_ONLY",
    source:ready.source,functions:3884,units:63,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,
    actual_ELF_received:false,actual_stack_received:false,native_image:null,qualification:"HOLD"};
  if(phase==="component"){
    const c=JSON.parse(await read(ready.component_ready));
    const result=await new Function("return ("+c.complete_replay_loader+");")()(c,readBlobRawString);
    return{...summary,complete_result:result,complete_fresh_reads:reads};
  }
  if(phase==="compose"||phase==="typed"){
    const w=JSON.parse(await read(ready.whole_ready)),program=await read(w.replay_loader);
    need(program===w.complete_replay_loader,"whole loader equals embedded complete source");
    const result=await new Function("return ("+program+");")()(w,readBlobRawString,identity,phase==="typed"?"review":"compose");
    return{...summary,complete_result:result,complete_fresh_reads:reads};
  }
  if(phase==="portable"||phase==="publication"){
    const p=ready.portable;
    const input=JSON.parse(await read(p.input)),program=await read(p.generator);
    const out=new Function("return ("+program+");")()(input,identity),raw=json(out);
    need(raw===await read(p.result),"entire portable generator output byte equality");
    for(const row of p.files){const name=row.path.slice(ready.source_namespace.length+1);need(out.files[name]===await read(row),"complete portable source "+name);}
    if(phase==="portable")return{...summary,checks:out.check_count,complete_generation:identity(raw),complete_result_raw:raw,complete_fresh_reads:reads};
    const q=ready.publication;
    const qInput=JSON.parse(await read(q.input)),qProgram=await read(q.generator);
    const qOut=new Function("return ("+qProgram+");")()(qInput,identity),qRaw=json(qOut);
    need(qRaw===await read(q.result),"entire publication generator output byte equality");
    for(const row of q.files)need(qOut.files[row.path]===await read(row),"complete publication source "+row.path);
    const reviewer=await read(q.interface_program),review=new Function("return ("+reviewer+");")()({portable_input:input,publication_input:qInput},out,qOut,identity),reviewRaw=json(review);
    need(reviewRaw===await read(q.interface_result),"complete finite interface result byte equality");
    return{...summary,portable_checks:out.check_count,publication_checks:qOut.check_count,interface_checks:review.check_count,
      complete_portable_generation:identity(raw),complete_publication_generation:identity(qRaw),complete_interface_result:identity(reviewRaw),
      complete_result_raw:qRaw,complete_interface_result_raw:reviewRaw,complete_fresh_reads:reads};
  }
  if(phase==="grouping"){
    const p=ready.partition,program=await read(p.balanced_program);
    const input={plannerRaw:await read(p.planner),factsRaw:await read(p.facts),configRaw:await read(p.config)};
    const result=new Function(program)()(input,identity),raw=json(result);
    await compareParts(raw,p.balanced_result);
    const grouping=JSON.parse(await read(p.grouping));
    need(same(result.complete_groups,grouping.complete_groups)&&same(result.whole_original_topological_function_order,grouping.whole_original_topological_function_order),"complete final grouping extracted without change");
    need(result.units_planned===63&&result.core_functions===3884&&result.source_call_prediction.external_calls===40265&&result.source_call_prediction.original_global_prediction_accepted===false,"actual grouping and unchanged strict original global refusal");
    return{...summary,complete_result_identity:identity(raw),complete_result_raw:raw,complete_fresh_reads:reads};
  }
  if(phase==="emission"){
    const p=ready.partition,program=await read(p.emitter),input={
      sourceRaw:await joined(ready.complete_source),factsRaw:await read(p.facts),planRaw:await read(p.grouping),
      plannerRaw:await read(p.planner),parserRaw:await read(p.scoped_parser),rngRaw:await read(p.rng),ownerRaw:await read(p.owners)};
    const rosterDocument=JSON.parse(await read(p.unit_roster)),roster=rosterDocument.files;
    need(rosterDocument.schema==="heptatorch.current3884-step64.complete-unit-roster.v1"&&rosterDocument.units===63&&same(rosterDocument.source,ready.source)&&Array.isArray(roster)&&roster.length===63,"complete63 archived unit roster");
    let count=0;
    const result=await new Function("return ("+program+");")()(input,identity,async(name,raw,row)=>{
      const archived=roster[count];
      need(archived.ordinal===count&&archived.name===name&&archived.path===ready.source_namespace+"/"+row.path,"exact archived module order/path/name");
      need(raw===await read(archived),"entire independently emitted unit equals stored original");
      count++;
      return{blob_sha:archived.blob_sha,bytes:archived.bytes,sha256:archived.sha256,whole_readback:true};
    },async event=>{if(typeof onProgress==="function")await onProgress(event);});
    const raw=json(result);
    need(count===63&&raw===await read(p.complete_plan),"entire emitted/reparsed original plan byte equality");
    need(result.manifest_raw===await read(p.manifest),"entire emitted original manifest byte equality");
    return{...summary,complete_result_identity:identity(raw),complete_result_raw:raw,complete_units:count,complete_fresh_reads:reads};
  }
  const rows=ready.production_files,byPath=new Map(),observed=new Map();
  need(rows.length===116,"exact116 production files");
  for(const row of rows){
    need(!byPath.has(row.path),"unique production path");
    byPath.set(row.path,row);
    const raw=await read(row);observed.set(row.path,identity(raw));
    if(typeof onProgress==="function")await onProgress({phase:"complete_production_file",completed:byPath.size,total:116,path:row.path,identity:identity(raw)});
  }
  const manifest=JSON.parse(await read(ready.publication.input_manifest)),lock=JSON.parse(await read(ready.publication.source_lock));
  for(const row of ready.parent_inputs){
    need(!byPath.has(row.path),"parent and current paths distinct");
    const raw=await read(row);observed.set(row.path,identity(raw));
  }
  need(Object.keys(manifest.inputs).length===118&&manifest.complete_inputs===118,"exact118 actual CPython input paths");
  let total=0;
  for(const [path,pin]of Object.entries(manifest.inputs)){
    need(observed.has(path)&&same(observed.get(path),pin),"all118 complete immutable input identities "+path);total+=pin.bytes;
  }
  need(total===manifest.input_bytes&&total===50795640,"complete actual input byte total");
  const current=rows.filter(x=>x.path.startsWith(ready.source_namespace+"/"));
  need(current.length===113&&Object.keys(lock.files).length===112,"closed113 source files and112 nonself lock entries");
  for(const row of current){
    const rel=row.path.slice(ready.source_namespace.length+1);
    if(rel!=="source-lock.json")need(same(lock.files[rel],{bytes:row.bytes,sha256:row.sha256}),"complete original source lock "+rel);
  }
  need(same(lock.current_facts_raw,ready.partition.facts_identity)&&same(lock.current_facts_canonical,ready.partition.canonical_facts_identity),"distinct original raw and canonical fact identities");
  return{...summary,complete_production_files:rows,production_count:116,source_files:113,CPython_input_count:118,
    CPython_input_bytes:total,all_original_bytes_received:true,complete_fresh_reads:reads};
}
