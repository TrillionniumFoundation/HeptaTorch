async function replayAutograd506607DiagnosticReceiver(fixed,readPinRaw,U,G,capture){
 const checks=[],readRows=[],cache=new Map(),need=(v,label)=>{if(!v)throw Error("Autograd506607 diagnostic replay: "+label);checks.push({label,pass:true});};
 const pinOf=s=>({blob_sha:G(s,U),...U.identity(s)}),equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 async function whole(pin,role){
  const old=cache.get(pin.blob_sha);if(old)return old;
  const position=readRows.length;readRows.push(null);
  const pending=(async()=>{const raw=await readPinRaw(pin);if(typeof raw!=="string")throw Error("whole raw text "+role);
   const got=pinOf(raw);if(got.blob_sha!==pin.blob_sha||got.bytes!==pin.bytes||got.sha256!==pin.sha256)throw Error("whole identity "+role);
   readRows[position]={role,...got};return raw;})();cache.set(pin.blob_sha,pending);return pending;
 }
 const top=[["program",fixed.program],["input",fixed.input],["expected_generation",fixed.expected_generation],["selection_model",fixed.selection_model],["expected_selection_model",fixed.expected_selection_model],["production_roster",fixed.production_roster]];
 const topRaw={};
 for(let at=0;at<top.length;at+=4){const batch=top.slice(at,at+4);const rs=await Promise.allSettled(batch.map(async([role,p])=>({role,raw:await whole(p,role)})));for(const x of rs){if(x.status!=="fulfilled")throw x.reason;topRaw[x.value.role]=x.value.raw;}}
 const input=JSON.parse(topRaw.input),raws={};
 for(let at=0;at<input.sources.length;at+=4){const batch=input.sources.slice(at,at+4);const rs=await Promise.allSettled(batch.map(async row=>({role:row.role,raw:await whole(row.identity,row.role)})));for(const x of rs){if(x.status!=="fulfilled")throw x.reason;raws[x.value.role]=x.value.raw;}}
 const generation=new Function("return ("+topRaw.program+");")()(input,raws,U,G);
 const generationRaw=JSON.stringify(generation.result,null,2)+"\n";
 need(generationRaw===topRaw.expected_generation,"complete generation result byte equal");
 const model=new Function("return ("+topRaw.selection_model+");")()(JSON.parse(raws.config),generation.files,U);
 const modelRaw=JSON.stringify(model,null,2)+"\n";need(modelRaw===topRaw.expected_selection_model,"complete NON_NATIVE selection result byte equal");
 const rows=JSON.parse(topRaw.production_roster).files;
 need(rows.length===16&&Object.keys(generation.files).length===16,"all sixteen exact generated production sources");
 need(equal(rows,generation.result.complete_output_rows),"complete production roster exact");
 for(let at=0;at<rows.length;at+=4){
  const batch=rows.slice(at,at+4),rs=await Promise.allSettled(batch.map(async p=>({p,raw:await whole(p,"output:"+p.path)})));
  for(const x of rs){if(x.status!=="fulfilled")throw x.reason;need(x.value.raw===generation.files[x.value.p.path],"complete remote production equal "+x.value.p.path);if(capture)await capture(x.value.p.path,x.value.raw,x.value.p);}
 }
 need(readRows.every(Boolean),"all reserved read slots complete");
 return {schema:"heptatorch.public.autograd506607.diagnostic-source-replay.v1",status:"PASS_COMPLETE_FIXED_SOURCE_REPLAY",
 complete_generation_result:generation.result,complete_NON_NATIVE_selection_result:model,
 complete_output_rows:rows,complete_read_roster:readRows,whole_read_count:readRows.length,
 whole_read_bytes:readRows.reduce((n,x)=>n+x.bytes,0),complete_replay_checks:checks,replay_check_count:checks.length,
 actual_archive_read:false,actual_CPython_executed:false,actual_native_executed:false,original_log_API_called:false,refs_changed:false};
}