function(codec,sha256,sha1,specRaw,knownRaw,runtimeIndexRaw,runtime,templates){
 const need=codec.need,start=Date.now(),pin=x=>sha256(typeof x==="string"?codec.bytes(x):x);
 function same(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256;}
 function git(raw){const b=codec.bytes(raw),h=codec.bytes("blob "+b.length+"\0"),v=new Uint8Array(h.length+b.length);v.set(h);v.set(b,h.length);return sha1(v);}
 need(same(pin(specRaw),{bytes:1175961,sha256:"44308695b7ba6954c036043c22b1c82b60306f133d4f1a8f76f82c9dac86b356"}),"whole original fixed specification");
 need(same(pin(knownRaw),{bytes:52083,sha256:"2aad535f36e5e30bb2264991c6cec41d877d2b73624208acd33a0f7b622ef63a"}),"whole known744 baseline");
 need(same(pin(runtimeIndexRaw),{bytes:4661,sha256:"f2552879b1c35bf1d11d3c4f1745b50e38ffa308909406a1226177e527f6e18e"}),"whole frozen original runtime index");
 const spec=JSON.parse(specRaw),known=new Set(JSON.parse(knownRaw)),index=JSON.parse(runtimeIndexRaw),sources=index.sources.filter(x=>x.id===runtime.id),targets=new Map();
 need(sources.length===1&&same(sources[0],runtime)&&same(pin(runtime.raw_utf8),runtime)&&templates.length===66&&known.size===744&&spec.fixed_inputs.length===2564,"complete runtime and template populations");
 for(const x of spec.fixed_inputs){const old=targets.get(x.sha256);if(old){need(old.bytes===x.bytes,"one target identity");old.paths.push(x.path);}else targets.set(x.sha256,{bytes:x.bytes,sha256:x.sha256,paths:[x.path]});}need(targets.size===1215,"all original unique bodies");
 function parse(raw){
  need(raw.startsWith("hia-asm.v1 ")&&raw.endsWith("\n"),"complete original HIA source text");
  const headers=[...raw.matchAll(/^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n/gm)],all=[],defined=new Map(),names=new Set();
  for(let i=0;i<headers.length;i++){const m=headers[i],name=m[1],lo=m.index,header=m[0];need(!names.has(name),"one original definition or external declaration per name");names.add(name);
   if(header.endsWith(" external()\n")){all.push({name,lo,hi:lo+header.length,external:true});continue;}
   const end=raw.indexOf("\nend\n",lo+header.length-1);need(end>=0&&(i+1===headers.length||end+5<=headers[i+1].index),"one complete bounded original HIA function");
   const row={name,lo,hi:end+5,external:false,body:raw.slice(lo,end+5)};all.push(row);defined.set(name,row);
  }
  return{all,defined};
 }
 const source=parse(runtime.raw_utf8),recovered={},attempts=[];need(source.defined.size>4400&&source.all.length===source.defined.size,"complete whole source function population");
 for(const template of templates){
  const p=pin(template.raw_utf8),t=targets.get(p.sha256);need(same(p,template)&&t&&t.bytes===p.bytes&&known.has(p.sha256),"complete independently fixed original unit layout");
  const unit=parse(template.raw_utf8),definitions=unit.all.filter(x=>!x.external),missing=definitions.filter(x=>!source.defined.has(x.name)).map(x=>x.name);
  const record={template:{bytes:template.bytes,sha256:template.sha256,source_Git_blob:template.source_Git_blob,original_JSON_path:template.original_JSON_path},basenames:template.basenames,original_defined_functions:definitions.length,original_external_declarations:unit.all.length-definitions.length};
  if(missing.length){attempts.push({...record,status:"REFUSED_MISSING_COMPLETE_RUNTIME_FUNCTIONS",missing});continue;}
  const pieces=[],inverse=[];let at=0,newAt=0;
  for(const f of definitions){const next=source.defined.get(f.name).body,prefix=template.raw_utf8.slice(at,f.lo);pieces.push(prefix,next);newAt+=prefix.length;inverse.push({name:f.name,newLo:newAt,newHi:newAt+next.length,before:f.body,after:next,oldLo:f.lo,oldHi:f.hi});newAt+=next.length;at=f.hi;}
  pieces.push(template.raw_utf8.slice(at));const candidate=pieces.join("");let backAt=0;const back=[];
  for(const e of inverse){need(candidate.slice(e.newLo,e.newHi)===e.after,"every full function replacement span");back.push(candidate.slice(backAt,e.newLo),e.before);backAt=e.newHi;}back.push(candidate.slice(backAt));need(back.join("")===template.raw_utf8,"entire unit layout and source byte inverse");
  const actual=pin(candidate),target=targets.get(actual.sha256),fixed=target&&target.bytes===actual.bytes&&!known.has(actual.sha256)&&target.paths.some(path=>template.basenames.some(name=>path.endsWith("/source/units/"+name)));
  if(!fixed){attempts.push({...record,status:"NOT_AN_ORIGINAL_MISSING_FIXED_BODY",candidate:actual});continue;}
  const edits=inverse.filter(e=>e.before!==e.after).map(e=>({function:e.name,original_byte_offset:codec.bytes(template.raw_utf8.slice(0,e.oldLo)).length,recovered_byte_offset:codec.bytes(candidate.slice(0,e.newLo)).length,complete_original_function:pin(e.before),complete_runtime_function:pin(e.after)}));
  if(!recovered[actual.sha256])recovered[actual.sha256]={...actual,raw_utf8:candidate,computed_git_blob_sha:git(candidate),fixed_paths:target.paths,original_unit:record,complete_runtime:{id:runtime.id,bytes:runtime.bytes,sha256:runtime.sha256},edits,complete_unit_inverse_equal_original:true,external_declarations_and_all_nonfunction_bytes_unchanged:true,historical_creation_event_observed:false};
  attempts.push({...record,status:"MATCH_COMPLETE_ORIGINAL_FIXED_BYTE_BODY",candidate:actual,changed_complete_functions:edits.length});
 }
 return{schema:"heptatorch.source147.exact-original-unit-reconstruction.v2",status:"COMPLETE_FIXED_HASH_CANDIDATE_REVIEW",runtime:{id:runtime.id,bytes:runtime.bytes,sha256:runtime.sha256,complete_function_count:source.defined.size},template_count:templates.length,attempts,recovered:Object.values(recovered),new_original_unique_bodies:Object.keys(recovered).length,new_original_bytes:Object.values(recovered).reduce((n,x)=>n+x.bytes,0),observed_cloud_elapsed_ms:Date.now()-start,source_scope:"Only exact supplied complete function bodies and exact supplied original unit layout; acceptance requires the independently frozen whole original file identity.",original_resource_gate_executed:false,SOURCE_executed:false,H_workload_started:false,native_executed:false,models_executed:false};
}
