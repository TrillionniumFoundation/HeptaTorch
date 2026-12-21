async function replay3991ActualPipelineRepair(input, readWhole, onCapture, U, G) {
  const captures=[], reads=[], cache=new Map();
  const need=(ok,label)=>{if(!ok)throw Error(label);};
  const pinOf=(p,path)=>({...((path||p.path)?{path:path||p.path}:{}),blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  async function read(pin) {
    if(cache.has(pin.blob_sha)){
      const held=cache.get(pin.blob_sha);
      need(held.bytes===pin.bytes&&held.sha256===pin.sha256,"same complete pin on cache hit");
      return held.raw;
    }
    const raw=await readWhole(pin);
    need(typeof raw==="string","complete SOURCE UTF8 callback");
    const identity=U.identity(raw);
    need(identity.bytes===pin.bytes&&identity.sha256===pin.sha256&&G(raw,U)===pin.blob_sha,
      "complete SOURCE identity "+pin.blob_sha);
    cache.set(pin.blob_sha,{...identity,raw});
    reads.push(pinOf(pin));
    return raw;
  }
  async function capture(label,raw,expected) {
    const item={classification:"COMPLETE_SOURCE_RETURN_BEFORE_EQUALITY",
      label,complete_return_utf8:raw,identity:{blob_sha:G(raw,U),...U.identity(raw)},expected};
    captures.push({label,identity:item.identity,expected});
    await onCapture(item);
  }
  const stages=[];
  for(const name of ["core","contract_workflow"]){
    const stage=input[name],program=await read(stage.program),argumentRaw=await read(stage.input);
    const argument=JSON.parse(argumentRaw);
    const original=await read(stage.expected_return);
    const generate=new Function("return ("+program+");")();
    let bodies={};
    if(name==="core"){
      for(const [role,pin] of Object.entries(argument.inputs))bodies[role]=await read(pin);
    }else{
      for(const item of Object.values(argument)){
        if(item&&typeof item==="object"&&typeof item.blob_sha==="string")
          bodies[item.blob_sha]=await read(item);
        else if(Array.isArray(item))
          for(const pin of item)if(pin&&typeof pin.blob_sha==="string")bodies[pin.blob_sha]=await read(pin);
      }
    }
    const value=generate(argument,bodies,U,G),raw=JSON.stringify(value,null,2)+"\n";
    await capture(name,raw,stage.expected_return);
    need(raw===original,"entire generated SOURCE result equals fixed original "+name);
    const outputs=[];
    for(const row of value.rows){
      const pin=pinOf(row.after,row.path),actual=await read(pin);
      need(actual===row.after.complete_utf8,"complete physical production afterimage "+row.path);
      outputs.push(pin);
    }
    stages.push({name,checks:value.check_count,complete_return:stage.expected_return,outputs});
    bodies=null;
  }
  const productionRaw=await read(input.production_roster),production=JSON.parse(productionRaw);
  need(production.production_rows.length===5,"five exact changed production bodies");
  const actualPaths=new Set();
  for(const row of production.production_rows){
    need(!actualPaths.has(row.path),"unique production path");actualPaths.add(row.path);
    const generated=stages.flatMap(x=>x.outputs).find(x=>x.path===row.path);
    need(generated&&generated.blob_sha===row.after.blob_sha&&generated.bytes===row.after.bytes
      &&generated.sha256===row.after.sha256,"complete combined production roster "+row.path);
    await read(pinOf(row.before,row.path));
  }
  const result={schema:"heptatorch.unified3991.actual-pipeline-repair-replay.v1",
    status:"PASS_COMPLETE_SOURCE_GENERATION_AND_INVERSES_ONLY",
    stages,checks:stages.reduce((n,s)=>n+s.checks,0),complete_read_callbacks:reads,
    unique_complete_objects:reads.length,total_complete_bytes:reads.reduce((n,p)=>n+p.bytes,0),
    read_strategy:"caller-supplied whole SOURCE callbacks; no claim every callback was a new remote request",
    complete_before_equality_captures:captures,production_roster:input.production_roster,
    old_run_stays_failed:true,old_native_skipped:true,actual_CPython:false,
    actual_native:false,actual_Torch:false,actual_fresh_native_report_received:false,refs_written:false};
  const raw=JSON.stringify(result,null,2)+"\n";
  await onCapture({classification:"COMPLETE_SOURCE_REPLAY_RETURN",complete_return_utf8:raw,
    identity:{blob_sha:G(raw,U),...U.identity(raw)}});
  return result;
}