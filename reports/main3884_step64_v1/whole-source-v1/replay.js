async function replayMain3884Step64Whole(ready, readBlobRawString, identity, phase) {
  if (!["compose","review"].includes(phase)) throw Error("choose exactly one whole-source phase");
  const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b), reads=[];
  async function read(row) {
    const raw=await readBlobRawString(row.blob_sha);
    if(typeof raw!=="string"||!eq(identity(raw),{bytes:row.bytes,sha256:row.sha256}))throw Error("complete fresh blob identity "+row.blob_sha);
    reads.push({blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256});
    return raw;
  }
  async function joined(index) {
    let offset=0;const out=[];
    for(let i=0;i<index.parts.length;i++){
      const row=index.parts[i];if(row.ordinal!==i||row.offset!==offset)throw Error("ordered complete part ranges");
      const raw=await read(row);if(!/^[\x00-\x7f]*$/.test(raw))throw Error("ASCII byte-coordinate contract");
      out.push(raw);offset+=row.bytes;
    }
    const raw=out.join("");if(!eq(identity(raw),{bytes:index.bytes,sha256:index.sha256})||offset!==index.bytes)throw Error("whole complete part identity");return raw;
  }
  async function compareParts(raw,index) {
    if(!eq(identity(raw),{bytes:index.bytes,sha256:index.sha256}))throw Error("whole actual identity");
    let offset=0;
    for(let i=0;i<index.parts.length;i++){
      const row=index.parts[i];if(row.ordinal!==i||row.offset!==offset)throw Error("complete comparison ranges");
      const original=await read(row);if(raw.slice(offset,offset+row.bytes)!==original)throw Error("complete original part differs");
      offset+=row.bytes;
    }
    if(offset!==raw.length)throw Error("whole actual EOF");
  }
  const componentRaw=await read(ready.inputs.component),factsRaw=await read(ready.inputs.parent_facts);
  let actual,source;
  if(phase==="compose"){
    const program=await read(ready.inputs.composer),parent=await joined(ready.inputs.parent_source);
    const built=new Function("return ("+program+");")()(parent,componentRaw,factsRaw,identity);
    source=built.source;actual=JSON.stringify(built.proof,null,2)+"\n";
    await compareParts(source,ready.expected.source);await compareParts(actual,ready.expected.composition);
  }else{
    const program=await read(ready.inputs.reviewer),parser=await read(ready.inputs.scoped_parser),rng=await read(ready.inputs.rng),owners=await read(ready.inputs.owners);
    source=await joined(ready.expected.source);const checkpoint=await joined(ready.expected.composition);
    const result=new Function("return ("+program+");")()(source,checkpoint,componentRaw,factsRaw,parser,rng,owners,identity);
    actual=JSON.stringify(result,null,2)+"\n";await compareParts(actual,ready.expected.typed_review);
  }
  const result=JSON.parse(actual);
  return {schema:"heptatorch.current3884-step64.whole-fresh-replay.v1",phase,status:"PASS_COMPLETE_SOURCE_PHASE_ONLY",source:identity(source),complete_result_identity:identity(actual),checks:result.checks,complete_fresh_reads:reads,all_original_parts_equal:true,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,native_image:null,complete_result_raw:actual};
}