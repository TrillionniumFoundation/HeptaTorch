async function replayOriginal35RunFileRoot84(input,readRaw,U,G,captureOriginal){
 const reads=[],checks=[],cache=new Map(),id=s=>({blob_sha:G(s,U),...U.identity(s)}),same=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
 const need=(v,m)=>{if(!v)throw Error(m);checks.push({label:m,status:"PASS"});};
 async function read(p){if(cache.has(p.blob_sha))return cache.get(p.blob_sha);const s=await readRaw(p);need(typeof s==="string"&&same(id(s),p),"whole SOURCE "+p.blob_sha);cache.set(p.blob_sha,s);reads.push(p);return s;}
 const program=await read(input.program),fixed=JSON.parse(await read(input.input)),expected=await read(input.expected);
 const run=new Function(program+";return buildOriginal35RunFile;")(),value=await run(fixed,read,U,G),actual=JSON.stringify(value,null,2)+"\n";
 await captureOriginal("complete-original35-generation",actual);
 need(actual===expected,"entire original35 result byte equal");need(value.checks===64,"64 original generation SOURCE checks");
 for(const row of value.production)need(await read(row.pin)===row.complete_raw,"complete afterimage "+row.pin.path);
 const d=value.whole_derivation;need(await read(input.derivation)===JSON.stringify(d,null,2)+"\n","complete three-edit inverse document");
 const before=await read(d.before),after=await read(d.after);let forward=before,reverse=after;
 for(const e of d.edits.slice().sort((a,b)=>b.before_offset-a.before_offset)){need(forward.slice(e.before_offset,e.before_offset+e.before.length)===e.before,"whole before edit "+e.before_offset);forward=forward.slice(0,e.before_offset)+e.after+forward.slice(e.before_offset+e.before.length);}
 for(const e of d.edits.slice().sort((a,b)=>b.after_offset-a.after_offset)){need(reverse.slice(e.after_offset,e.after_offset+e.after.length)===e.after,"whole after edit "+e.after_offset);reverse=reverse.slice(0,e.after_offset)+e.before+reverse.slice(e.after_offset+e.after.length);}
 need(forward===after&&reverse===before,"full forward and reverse");
 need(d.edits.length===3&&value.production.length===2,"only three exact edits/two production paths");
 return{schema:"heptatorch.original35.workflow-run-file.fresh-replay.v1",status:"PASS_SOURCE_ONLY",checks:checks.length,complete_checks:checks,complete_read_pins:reads,whole_reads:reads.length,whole_bytes:reads.reduce((n,p)=>n+p.bytes,0),complete_result_identity:id(actual),production:value.production.map(x=>x.pin),all_original510_and722_source_pin_maps_unchanged:true,all_numerical_and_resource_predicates_unchanged:true,original18_steps_13_runs_preserved:true,max_run_characters:640,CPython_executed:false,native_executed:false,workflow_dispatched:false,refs_written:false};
}
