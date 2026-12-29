function replayGradient51(input,B,checkRegion,checkDeclarations,normalize,decodeBase64,decodeUTF8){
const need=(v,s)=>{if(!v)throw Error(s);};
const region=checkRegion(input,B),before=checkDeclarations(input.inverse.before.text),after=checkDeclarations(input.inverse.after.text);
const r=normalize(input.binding.current_range_raw),bytes=decodeBase64(r.data_base64),f=input.binding.current_function,rt=input.binding.current_runtime;
need(B.sha256(bytes)===r.chunk_sha256,"whole original range SHA");
const body=bytes.slice(f.offset-r.offset,f.offset-r.offset+f.bytes);
need(decodeUTF8(body)===f.text&&B.sha256(body)===f.sha256,"current full function bytes");
need(r.path===rt.path&&r.version===rt.version&&r.size===rt.size,"fixed current snapshot");
const fixed_version_range={...Object.fromEntries(Object.entries(r).filter(([k])=>k!=="data_base64")),chunk_bytes:bytes.length,function_offset:f.offset,function_pin:B.pin(body),whole_function_text_equal:true,whole_chunk_hash_equal:true};
const negatives=[];
for(const s of input.semantic_mutants){
 const x=JSON.parse(JSON.stringify(input.inverse)),e=x.edits[s.edit];need(e.after.split(s.before).length===2,"unique semantic mutation");e.after=e.after.replace(s.before,s.after);
 let text=x.before.text;for(const q of x.edits){q.offset=text.indexOf(q.before);need(q.offset>=0&&text.split(q.before).length===2,"mutant original edit");q.input=B.pin(text);text=text.slice(0,q.offset)+q.after+text.slice(q.offset+q.before.length);q.output=B.pin(text);}
 x.after={...B.pin(text),text};let reject=null;try{checkRegion({inverse:x,binding:input.binding},B);}catch(e){reject=String(e.message);}need(reject!==null,"mutant escaped");
 negatives.push({id:s.id,mutation:s,complete_mutant:B.pin(text),reject,pins_and_whole_inverse_rebound:true});
}
need(negatives.length===10,"complete ten negatives");
return {schema:"r54.gradient51.independent-actual.v1",region,whole_declarations:{before,after},fixed_version_range,negatives,negative_count:10,host_processes_started:0,qualification:null};
}