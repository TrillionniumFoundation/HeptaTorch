function(codec,sha256,sha1,specRaw,knownRaw,runtimeIndexRaw,runtime,templates,referenceRuntime,s25Raw,s7Raw){
 const need=codec.need,start=Date.now(),pin=x=>sha256(typeof x==="string"?codec.bytes(x):x);
 function same(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256;}
 function git(raw){const b=codec.bytes(raw),h=codec.bytes("blob "+b.length+"\0"),v=new Uint8Array(h.length+b.length);v.set(h);v.set(b,h.length);return sha1(v);}
 function fixed(raw,bytes,sha,label){need(same(pin(raw),{bytes,sha256:sha}),label);}
 fixed(specRaw,1175961,"44308695b7ba6954c036043c22b1c82b60306f133d4f1a8f76f82c9dac86b356","entire original fixed specification");
 fixed(knownRaw,52083,"2aad535f36e5e30bb2264991c6cec41d877d2b73624208acd33a0f7b622ef63a","entire known744 baseline");
 fixed(runtimeIndexRaw,4661,"f2552879b1c35bf1d11d3c4f1745b50e38ffa308909406a1226177e527f6e18e","entire seven runtime index");
 fixed(referenceRuntime.raw_utf8,15713632,"45d72545811e3a850ae3d8e8280059e287b38debbd00e7a96f1de0b2adbf890c","entire later original reference runtime");
 fixed(s25Raw,53831,"847b429953d39f41c3c14251696fd768827787e574e7711bdcec1bc8efa37cdc","entire original getw25 specification");
 fixed(s7Raw,21468,"a14072187b59407da189a6c2e7cbd25e18e07888e3a0eb51d34e04067b2bd547","entire original getw7 specification");
 const spec=JSON.parse(specRaw),known=new Set(JSON.parse(knownRaw)),index=JSON.parse(runtimeIndexRaw),s25=JSON.parse(s25Raw),s7=JSON.parse(s7Raw),sources=index.sources.filter(x=>x.id===runtime.id),targets=new Map();
 need(sources.length===1&&same(sources[0],runtime)&&same(pin(runtime.raw_utf8),runtime)&&templates.length===66&&known.size===744&&spec.fixed_inputs.length===2564,"complete runtime and original populations");
 for(const x of spec.fixed_inputs){const old=targets.get(x.sha256);if(old){need(old.bytes===x.bytes,"one target identity");old.paths.push(x.path);}else targets.set(x.sha256,{bytes:x.bytes,sha256:x.sha256,paths:[x.path]});}need(targets.size===1215,"all original unique bodies");
 function parse(raw){
  need(raw.startsWith("hia-asm.v1 ")&&raw.endsWith("\n"),"complete original HIA source text");
  const headers=[...raw.matchAll(/^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n/gm)],all=[],defined=new Map(),names=new Set();
  for(let i=0;i<headers.length;i++){const m=headers[i],name=m[1],lo=m.index,header=m[0];need(!names.has(name),"one definition or external declaration per name");names.add(name);
   if(header.endsWith(" external()\n")){all.push({name,lo,hi:lo+header.length,external:true,body:header});continue;}
   const end=raw.indexOf("\nend\n",lo+header.length-1);need(end>=0&&(i+1===headers.length||end+5<=headers[i+1].index),"one complete bounded original HIA function");
   const row={name,lo,hi:end+5,external:false,body:raw.slice(lo,end+5)};all.push(row);defined.set(name,row);
  }return{all,defined};
 }
 const source=parse(runtime.raw_utf8),reference=parse(referenceRuntime.raw_utf8),recovered={},attempts=[];
 need(source.defined.size>4400&&source.all.length===source.defined.size&&reference.defined.size===4470,"complete whole source populations");
 const canonical="fn getw(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) external()\n";
 fixed(canonical,71,"0e061cad46505a05e40bd557b4cc189a1fb9455cbba1eb848734284114d62dc2","exact original getw import");
 function apply(raw,edits){edits.sort((a,b)=>a.lo-b.lo||a.hi-b.hi);let at=0,pos=0;const parts=[],inverse=[];
  for(const e of edits){need(e.lo>=at&&e.hi>=e.lo&&raw.slice(e.lo,e.hi)===e.before,"nonoverlapping complete original edit");const p=raw.slice(at,e.lo);parts.push(p,e.after);pos+=p.length;inverse.push({...e,newLo:pos,newHi:pos+e.after.length});pos+=e.after.length;at=e.hi;}
  parts.push(raw.slice(at));const candidate=parts.join("");at=0;const back=[];
  for(const e of inverse){need(candidate.slice(e.newLo,e.newHi)===e.after,"complete output edit position");back.push(candidate.slice(at,e.newLo),e.before);at=e.newHi;}back.push(candidate.slice(at));need(back.join("")===raw,"entire candidate inverse equal original template");
  return{candidate,inverse};
 }

 for(const template of templates){
  const p=pin(template.raw_utf8),t=targets.get(p.sha256);need(same(p,template)&&t&&t.bytes===p.bytes&&known.has(p.sha256),"complete independently fixed original unit layout");
  const raw=template.raw_utf8,unit=parse(raw),definitions=unit.all.filter(x=>!x.external),missing=definitions.filter(x=>!source.defined.has(x.name)),exports=[...raw.matchAll(/^exports\(([^\n]*)\)\n/gm)];
  need(exports.length===1,"one complete original export declaration");
  const remove=new Set(missing.map(x=>x.name)),ownerNames=template.basenames.map(n=>n.replace(/\.hepta$/,""));
  need(ownerNames.length>=1&&new Set(ownerNames).size===1,"one whole original unit name");const owner=ownerNames[0];
  const record={template:{bytes:template.bytes,sha256:template.sha256,source_Git_blob:template.source_Git_blob,original_JSON_path:template.original_JSON_path},basenames:template.basenames,original_defined_functions:definitions.length,original_external_declarations:unit.all.length-definitions.length};
  if(missing.some(f=>!reference.defined.has(f.name))){attempts.push({...record,status:"REFUSED_UNACCOUNTED_TEMPLATE_FUNCTION",missing:missing.map(x=>x.name)});continue;}
  const base=[];
  for(const f of definitions)base.push({kind:remove.has(f.name)?"remove_later_complete_definition":"replace_complete_definition",name:f.name,lo:f.lo,hi:f.hi,before:f.body,after:remove.has(f.name)?"":source.defined.get(f.name).body});
  const ex=exports[0],tokens=ex[1].split(",");need(new Set(tokens).size===tokens.length&&tokens.every(n=>/^[A-Za-z_][A-Za-z_0-9]*$/.test(n)),"exact original export tokens");
  const kept=tokens.filter(n=>!remove.has(n));for(const n of remove)need(tokens.includes(n),"removed later definition explicitly exported");
  if(kept.length!==tokens.length)base.push({kind:"remove_exact_later_export_tokens",name:"exports",lo:ex.index,hi:ex.index+ex[0].length,before:ex[0],after:"exports("+kept.join(",")+")\n"});
  const external=unit.all.filter(x=>x.external);
  for(const e of external)if(!source.defined.has(e.name)&&reference.defined.has(e.name))base.push({kind:"remove_later_complete_external",name:e.name,lo:e.lo,hi:e.hi,before:e.body,after:""});
  for(const mode of ["retain_original_getw_declarations","align_original_getw25_and7_rules"]){
   const edits=base.map(x=>({...x}));let reason=null;
   const declaration=text=>{const i=raw.indexOf(text);need(i<0||raw.indexOf(text,i+text.length)<0,"unique complete declaration literal");return i;};
   if(mode==="align_original_getw25_and7_rules"){
    const owner25=s25.owners[owner];
    if(owner25&&owner25.append_getw_import){
     const entries=Object.entries(s25.functions).filter(([n,x])=>x.owner===owner);need(entries.length>=1,"original getw25 owner functions");
     const directions=new Set(entries.map(([n,x])=>{const body=source.defined.get(n)?.body;return body===x.before_utf8?"before":body===x.after_utf8?"after":"unknown";}));
     if(directions.size!==1||directions.has("unknown"))reason="runtime differs from exact original getw25 endpoints";
     else {const wanted=[...directions][0]==="after",i=declaration(canonical);if(wanted&&i<0)edits.push({kind:"original25_append_exact_import",name:"getw",lo:raw.length,hi:raw.length,before:"",after:canonical});if(!wanted&&i>=0)edits.push({kind:"original25_remove_exact_appended_import",name:"getw",lo:i,hi:i+canonical.length,before:canonical,after:""});}
    }
    const entry7=s7.functions["r43_local_getw_"+owner];
    if(entry7&&entry7.removed_import){
     need(same(pin(entry7.removed_import.whole_utf8),entry7.removed_import)&&same(pin(entry7.added_import.whole_utf8),entry7.added_import)&&entry7.added_import.whole_utf8===canonical,"complete original7 declaration pins");
     const body=source.defined.get("r43_local_getw_"+owner)?.body,direction=body===entry7.before.whole_utf8?"before":body===entry7.after.whole_utf8?"after":"unknown";
     if(direction==="unknown")reason="runtime differs from exact original getw7 endpoints";
     else {const wanted=direction==="after"?entry7.added_import.whole_utf8:entry7.removed_import.whole_utf8,unwanted=direction==="after"?entry7.removed_import.whole_utf8:entry7.added_import.whole_utf8,wi=declaration(wanted),ui=declaration(unwanted);if(wi>=0&&ui<0){}else if(wi<0&&ui>=0)edits.push({kind:"original7_exact_declaration_swap",name:"getw-alias-import",lo:ui,hi:ui+unwanted.length,before:unwanted,after:wanted});else reason="original7 complete declaration endpoints absent or duplicated";}
    }
   }
   if(reason){attempts.push({...record,mode,status:"REFUSED_ORIGINAL_DECLARATION_ENDPOINT",reason});continue;}
   const built=apply(raw,edits),candidate=built.candidate,actual=pin(candidate),target=targets.get(actual.sha256),fixedTarget=target&&target.bytes===actual.bytes&&!known.has(actual.sha256)&&target.paths.some(path=>template.basenames.some(name=>path.endsWith("/source/units/"+name)));
   const changed=built.inverse.filter(e=>e.before!==e.after);
   if(!fixedTarget){attempts.push({...record,mode,status:"NOT_AN_ORIGINAL_MISSING_FIXED_BODY",candidate:actual,removed_defined_functions:missing.map(x=>x.name),changed_spans:changed.length});continue;}
   const proof=changed.map(e=>({kind:e.kind,name:e.name,original_byte_offset:codec.bytes(raw.slice(0,e.lo)).length,recovered_byte_offset:codec.bytes(candidate.slice(0,e.newLo)).length,complete_original_span:pin(e.before),complete_recovered_span:pin(e.after)}));
   if(!recovered[actual.sha256])recovered[actual.sha256]={...actual,raw_utf8:candidate,computed_git_blob_sha:git(candidate),fixed_paths:target.paths,original_unit:record,complete_runtime:{id:runtime.id,bytes:runtime.bytes,sha256:runtime.sha256},mode,edits:proof,complete_unit_inverse_equal_original:true,original_fixed_whole_identity_matched:true,historical_creation_event_observed:false};
   attempts.push({...record,mode,status:"MATCH_COMPLETE_ORIGINAL_FIXED_BYTE_BODY",candidate:actual,changed_spans:changed.length});
  }
 }
 return{schema:"heptatorch.source147.exact-original-unit-reconstruction.v3",status:"COMPLETE_FIXED_HASH_CANDIDATE_REVIEW",runtime:{id:runtime.id,bytes:runtime.bytes,sha256:runtime.sha256,complete_function_count:source.defined.size},template_count:templates.length,attempts,recovered:Object.values(recovered),new_original_unique_bodies:Object.keys(recovered).length,new_original_bytes:Object.values(recovered).reduce((n,x)=>n+x.bytes,0),observed_cloud_elapsed_ms:Date.now()-start,source_scope:"Exact supplied complete functions; removal of later definitions and declarations is bounded by a whole independently frozen reference runtime; original getw25/getw7 rules are explicit. Every candidate has a complete positioned inverse. Only the independently frozen whole original target file hash accepts a recovery.",original_resource_gate_executed:false,SOURCE_executed:false,H_workload_started:false,native_executed:false,models_executed:false};
}
