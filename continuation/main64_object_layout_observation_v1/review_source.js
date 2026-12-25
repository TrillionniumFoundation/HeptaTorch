
return async function review(IO,H) {
 const INPUT={"path":"continuation/main64_object_layout_observation_v1/review-input.json","blob_sha":"beb7c68add69a26873c5479a8e5078118cd40208","bytes":8233,"sha256":"ff64b05bbf0da54635dd74737a1769c5da93e5883d76c140d16ffa93ea72bcdd"};
 const checks=[],facts=[];
 const need=(v,label)=>{if(!v)throw Error(label);checks.push(label);};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const fact=(p,raw)=>{need(same(H.identity(raw),id(p)),"complete three identities: "+p.path);facts.push(p);return raw;};
 const inputRaw=fact(INPUT,await IO.read(INPUT)),I=JSON.parse(inputRaw),raws={};
 need(I.schema==="heptatorch.main64-object-layout-observation.review-input.v1","fixed SOURCE-only review schema");
 need(I.files.length===20&&new Set(I.files.map(x=>x.pin.path)).size===20,"twenty exact whole input paths");
 for(let at=0;at<I.files.length;at+=8){
  const chunk=I.files.slice(at,at+8),read=await Promise.allSettled(chunk.map(x=>IO.read(x.pin)));
  for(let j=0;j<chunk.length;j++){if(read[j].status!=="fulfilled")throw Error(chunk[j].pin.path+": "+String(read[j].reason));raws[chunk[j].role]=fact(chunk[j].pin,read[j].value);}
 }
 need(I.census.paths===20&&I.census.whole_bytes===I.files.reduce((s,x)=>s+x.pin.bytes,0)&&I.census.unique_blob_bodies===new Set(I.files.map(x=>x.pin.blob_sha)).size,"complete bounded source/evidence census");
 const pin=role=>I.files.find(x=>x.role===role).pin;
 const D=JSON.parse(raws.derivation),before=raws.before,after=raws.after,helper=raws.helper;
 need(before===raws.original_builder,"complete before alias equals fixed original builder");
 need(same(D.original,pin("original_builder"))&&same(D.before_alias,pin("before"))&&same(D.after,pin("after"))&&same(D.new_helper,pin("helper")),"derivation exact whole endpoints");
 need(D.exact_literal_edits.length===2,"exactly two complete literal insertions");
 const occurrences=(s,t)=>s.split(t).length-1;
 let forward=before;
 for(let i=0;i<D.exact_literal_edits.length;i++){const e=D.exact_literal_edits[i];need(occurrences(forward,e.before)===1,"unique whole literal before "+i);forward=forward.replace(e.before,e.after);}
 need(forward===after,"complete builder forward equals sealed after");
 let reverse=after;
 for(let i=D.exact_literal_edits.length-1;i>=0;i--){const e=D.exact_literal_edits[i];need(occurrences(reverse,e.after)===1,"unique whole inverse literal "+i);reverse=reverse.replace(e.after,e.before);}
 need(reverse===before,"complete builder inverse equals fixed original");
 need(D.exact_literal_edits[0].before==="def main(argv=None):\n"&&D.exact_literal_edits[0].after===helper+"def main(argv=None):\n","only add complete isolated observation helper before main");
 const insertion='                report["units"][-1]["object_layout_observation"] = observe_object_layout(name, obj, view)\n';
 need(D.exact_literal_edits[1].after===insertion+D.exact_literal_edits[1].before&&D.exact_literal_edits[1].before==="                save()\n            budget = inspector.longest(views)\n","only main insertion after original unit row and before original save");
 const olddefs=completePythonDefinitions(before),newdefs=completePythonDefinitions(after);
 need(olddefs.length===14&&newdefs.length===17,"all original fourteen definitions plus one helper and two nested pure helpers");
 const unchanged=[];
 for(const old of olddefs){
  const n=newdefs.find(x=>x.name===old.name);need(!!n,"original full definition exists: "+old.name);
  if(old.name!=="main"){need(n.body===old.body,"original complete definition byte-equal: "+old.name);unchanged.push({name:old.name,identity:H.identity(old.body)});}
 }
 need(same(unchanged,D.complete_original_definitions_unchanged),"all thirteen unchanged complete definitions match derivation");
 const oldmain=olddefs.find(x=>x.name==="main").body,newmain=newdefs.find(x=>x.name==="main").body;
 need(newmain.replace(insertion,"")===oldmain&&occurrences(newmain,insertion)===1,"whole main differs by only one observational call");
 need(newmain.indexOf('view = inspector.inspect(raw, obj)')<newmain.indexOf(insertion)&&newmain.indexOf('report["units"].append(')<newmain.indexOf(insertion),"original successful object and fixed inspector precede observation");
 need(newmain.indexOf(insertion)<newmain.indexOf("budget = inspector.longest(views)")&&newmain.indexOf(insertion)<newmain.indexOf('image = run(linker, request, "link", out / "link.stdout")'),"all original per-object observations precede original stack gate and link");
 const suffix='            budget = inspector.longest(views)\n';
 need(before.slice(before.indexOf(suffix))===after.slice(after.indexOf(suffix)),"entire original stack/link/success/error suffix byte-equal");
 need(before.slice(0,before.indexOf("def main(argv=None):"))===after.slice(0,after.indexOf("def observe_object_layout(")),"all original imports/tools/fourteen limits/SOURCE body bytes preserved");
 need(helper.includes('    except Exception as error:\n        observation["status"] = "OBJECT_ELF_LAYOUT_OBSERVATION_ERROR"\n        observation["error_type"] = type(error).__name__\n        observation["error"] = str(error)\n    return observation'),"ordinary observation exceptions terminate in a JSON observation, not an original link exception");
 need(!/\b(?:subprocess|print|open|write_bytes|write_text|exit|exec|eval)\s*\(/.test(helper)&&!helper.includes("BaseException"),"observer adds no tool/file/stdout execution and does not intercept BaseException");
 need(helper.includes('"linker_rejection_classified": False')&&helper.includes('"native_image_size_inferred": False'),"observer explicitly declines inferred linker cause or image size");
 for(const field of ["e_entry","e_phoff","e_shoff","sh_flags","sh_addr","sh_offset","sh_size","sh_addralign","sh_entsize"]){
  need(new RegExp('"'+field+'"\\s*:\\s*str\\(').test(helper),"Python arbitrary-width u64 emitted as decimal string: "+field);
 }
 need(helper.includes('"header_words_u64": [str(value) for value in words]'),"all canonical header u64 words are decimal strings");
 const inspector=raws.stack_inspector;
 for(const key of ["source_sha256","object_sha256","text_sha256","text_at","metadata_at","metadata_bytes","stack_at","stack_bytes","function_count","row_bytes"]){
  need(inspector.includes("'"+key+"':")&&helper.includes('stack_view["'+key+'"]'),"actual fixed inspector returns observer field: "+key);
 }
 need(inspector.includes("meta_at,meta_len=sections[7][4:6]")&&inspector.includes("stack_at,stack_len=sections[8][4:6]")&&inspector.includes("n,width=header[2],header[5]"),"fixed inspector metadata/stack offsets and canonical count/width domain");
 need(same(D.original_stack_inspector,pin("stack_inspector")),"fixed inspector whole identity retained");
 const cap=JSON.parse(raws.capture),manifest=JSON.parse(raws.terminal_manifest),build=JSON.parse(raws["observed-build.json"]),prior=JSON.parse(raws["findings.json"]);
 need(cap.run===51747926549&&cap.job===159973869031&&cap.head==="40f2149f166d653d218a561c9e951d52a6edf0d9"&&cap.log_GET_count===1&&cap.maximum_log_GETs===1,"fixed closed original job captured exactly once");
 need(cap.original_job_conclusion==="failure"&&cap.original_run_conclusion==="failure","original actual failure retained");
 need(manifest.schema==="heptatorch.complete-UTF8-physical-parts.v1"&&manifest.parts.length===6,"original complete six-part terminal manifest");
 let terminal="",offset=0;
 for(let i=0;i<6;i++){
  const p=manifest.parts[i];need(p.ordinal===i&&p.byte_offset===offset&&same(p.pin,pin("terminal-part-"+i)),"complete original part sequence "+i);
  terminal+=raws["terminal-part-"+i];offset+=p.pin.bytes;
 }
 need(same(H.identity(terminal),manifest.whole_identity),"whole terminal reconstruction from immutable Git parts only");
 const decoder=Function(raws.decoder+";return decoderFactory;")()(H),decoded=decoder.decode(terminal,"OWNED_LEAF");
 need(decoded.rows.length===131&&decoded.binary.length===16&&decoded.indexes.length===107&&decoded.missing.length===218,"original available/index/missing census retained");
 need(decoded.rows.find(x=>x.role==="cold-a-build-json").raw===raws["observed-build.json"],"original actual build report complete raw equality");
 need(build.units.length===64&&build.processes.length===65&&build.status==="FAIL"&&build.error_type==="ValueError"&&build.error==="native tool refused: link","original compiled population and first complete host error preserved");
 need(build.units.every(x=>x.compiler_exit===0&&x.compiler_stderr_bytes===0),"all original sixty-four compiler outcomes preserved");
 const link=build.processes.at(-1);
 need(link.name==="link"&&link.exit_code===2&&link.stdout_bytes===0&&link.stderr_bytes===0&&link.stdout_EOF===true&&link.stderr_EOF===true,"original real link exit and both empty stopped streams preserved");
 need(link.input_bytes===20739684&&decoded.indexes.some(x=>x.fact?.identity?.sha256===link.input_sha256)&&!decoded.binary.some(x=>x.identity.sha256===link.input_sha256),"original whole link request still unavailable INDEX_ONLY");
 const {decodeActualObjectLayout,decodeCanonicalBase64}=Function(raws.object_decoder+";return {decodeActualObjectLayout,decodeCanonicalBase64};")();
 const observations=[];
 for(const row of decoded.binary){
  const bytes=decodeCanonicalBase64(row.base64),whole=H.identity(bytes);
  need(same(whole,row.identity),"complete original actual ELF three identities: "+row.role);
  const matches=build.units.filter(x=>x.object_sha256===whole.sha256&&x.object_bytes===whole.bytes);
  need(matches.length===1,"unique original build object: "+row.role);
  const unit=matches[0],o=decodeActualObjectLayout(bytes,H),old=prior.actual_complete_elf_observations.find(x=>x.name===unit.name);
  need(same(o.object,whole)&&same(old?.identity,whole),"independent actual decoder and prior observation bind complete object: "+unit.name);
  need(o.header.e_shnum===9&&o.section_headers.length===9&&o.all_declared_section_headers_observed&&o.section_table_ends_at_object_end,"all complete actual section headers: "+unit.name);
  const v=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength),table=v.getBigUint64(40,true);
  for(const s of o.section_headers){
   const at=Number(table+BigInt(s.index)*64n);
   for(const [key,field]of [["sh_flags",8],["sh_addr",16],["sh_offset",24],["sh_size",32],["sh_addralign",48],["sh_entsize",56]]){
    need(typeof s[key]==="string"&&s[key]===v.getBigUint64(at+field,true).toString(),"exact complete u64 "+unit.name+" section"+s.index+" "+key);
   }
   const payload=s.NOBITS?null:bytes.slice(Number(BigInt(s.sh_offset)),Number(BigInt(s.sh_offset)+BigInt(s.sh_size)));
   need(s.file_payload_sha256===(payload===null?null:H.identity(payload).sha256),"complete section payload identity: "+unit.name+"/"+s.index);
  }
  need(o.allocated_sections.length===1&&o.allocated_sections[0].name_ascii_escaped===".text"&&o.allocated_sections[0].sh_flags==="6"&&o.allocated_sections[0].sh_addralign==="16","actual sole allocated .text section: "+unit.name);
  const text=o.section_headers.find(x=>x.name_ascii_escaped===".text"),rela=o.section_headers.find(x=>x.name_ascii_escaped===".rela.text"),m=o.canonical_metadata,s=o.canonical_stack;
  need(String(old.text)===text.sh_size&&old.section_count===o.header.e_shnum,"actual text/section-count equals prior whole-byte observation: "+unit.name);
  for(const k of ["bytes","interfaces","functions","exports","imports"])need(String(old.metadata[k])===m[k],"actual metadata "+unit.name+"/"+k);
  need(String(old.stack.bytes)===s.bytes&&String(old.stack.count)===s.functions&&String(old.relocations)===(BigInt(rela.sh_size)/24n).toString(),"actual stack and relocation record lengths: "+unit.name);
  need(m.canonical_length_matches&&s.canonical_length_matches&&s.canonical_row_width_matches,"actual canonical lengths agree: "+unit.name);
  need(o.linker_rejection_classified===false&&o.native_image_size_inferred===false,"no invented first rejection or image: "+unit.name);
  observations.push({role:row.role,name:unit.name,original_build_row:unit,observation:o});
 }
 need(observations.length===16&&new Set(observations.map(x=>x.name)).size===16&&observations.reduce((s,x)=>s+x.observation.object.bytes,0)===474872,"exactly sixteen existing complete ELF objects, no reconstruction of missing forty-eight");
 const expected={
  schema:"heptatorch.existing-sixteen-object-elf-layouts.v1",status:"COMPLETE_EXISTING_BINARY_OBSERVATIONS_ONLY",
  original_run_id:51747926549,original_job_id:159973869031,original_head:"40f2149f166d653d218a561c9e951d52a6edf0d9",
  terminal:{utf8:decoded.rows.length,binary:decoded.binary.length,index_only:decoded.indexes.length,missing:decoded.missing.length,whole:manifest.whole_identity},
  original_build:pin("observed-build.json"),original_link_failure:{status:"FAIL",error_type:build.error_type,error:build.error,process:link},
  original_objects:64,whole_object_bodies_available:16,whole_object_bytes:474872,index_only_objects_not_reconstructed:48,
  observer_python_executed:false,compiler_or_linker_reexecuted:false,new_candidate_pipeline_executed:false,native_image_size_inferred:false,
  first_linker_rejection_proven:false,unavailable_complete_link_request_not_reconstructed:true,observations
 };
 need(JSON.stringify(expected,null,2)+"\n"===raws.sealed_observations,"entire existing-sixteen observation artifact regenerated byte-for-byte");
 need(same(D.existing_actual_observations,pin("sealed_observations"))&&same(D.actual_decoder,pin("object_decoder")),"derivation binds complete observation and decoder artifacts");
 need(D.validation.Python_compile_or_execution===false&&D.validation.compiler_or_linker_execution===false&&D.validation.new_test_population===false&&D.validation.conditional_16912384_not_an_observation===true,"no added execution, test population, or conditional-size qualification");
 return {
  schema:"heptatorch.main64-object-layout-observation.complete-review.v1",
  status:"PASS_COMPLETE_STATIC_SOURCE_AND_EXISTING_ELF_OBSERVATION_REPLAY",
  inputs:INPUT,derivation:pin("derivation"),before:pin("before"),after:pin("after"),
  exact_changes:{literal_insertions:2,original_definitions:14,unchanged_original_definitions:13,changed_original_definition:"main",new_helper_definitions:3},
  original_failure:{run:cap.run,job:cap.job,head:cap.head,status:build.status,error_type:build.error_type,error:build.error,link_process:link},
  complete_actual_observations:pin("sealed_observations"),
  complete_actual_objects:16,complete_actual_object_bytes:474872,unavailable_objects:48,
  source_findings:{all_original_limits_tools_processes_and_error_suffix_unchanged:true,helper_catches_ordinary_parse_errors_locally:true,all_u64_strings:true,per_unit_before_original_save:true},
  qualification:{CPython_executed:false,compiler_linker_executed:false,new_candidate_pipeline_executed:false,new_test_population:false,first_link_rejection_proven:false,native_image_inferred:false,old_qualification_transferred:false,closed_log_or_artifact_GET:false,refs_written:false},
  review:{checks:checks.length,whole_paths:facts.length,whole_bytes:facts.reduce((s,p)=>s+p.bytes,0),unique_blob_bodies:new Set(facts.map(p=>p.blob_sha)).size,deterministic_ordered_accounting:true},
  whole_inputs:facts,checks
 };
};
function completePythonDefinitions(raw){
 const lines=raw.match(/[^\n]*\n|[^\n]+$/g)||[],st=[];let offset=0,quote=null,triple=false,depth=0,continued=false;
 for(const line of lines){
  const wasOpen=quote!==null||depth!==0||continued;
  if(!wasOpen&&line.trim()&&!line.trimStart().startsWith("#")){
   if(/^\t/.test(line))throw Error("tab-indented Python outside declared source subset");
   st.push({offset,indent:/^ */.exec(line)[0].length,line});
  }
  continued=false;let last="";
  for(let i=0;i<line.length;i++){const c=line[i];
   if(quote){if(c==="\\"){i++;continue;}if(triple){if(line.slice(i,i+3)===quote.repeat(3)){quote=null;triple=false;i+=2;}}else if(c===quote)quote=null;continue;}
   if(c==="#")break;
   if(c==="'"||c==='"'){quote=c;triple=line.slice(i,i+3)===c.repeat(3);if(triple)i+=2;continue;}
   if("([{".includes(c))depth++;else if(")]}".includes(c))depth--;
   if(!/\s/.test(c))last=c;
  }
  if(depth<0)throw Error("unbalanced known Python source");
  continued=!quote&&last==="\\";
  offset+=line.length;
 }
 if(quote||depth||continued)throw Error("incomplete known Python source");
 const parents=[],counts={},result=[];
 for(let i=0;i<st.length;i++){const s=st[i],m=/^ *(?:(async) )?(def|class) ([A-Za-z_][A-Za-z_0-9]*)[(:]/.exec(s.line);
  if(!m)continue;while(parents.length&&parents.at(-1).indent>=s.indent)parents.pop();
  const base=[...parents.map(x=>x.name),m[3]].join("."),occ=(counts[base]=(counts[base]||0)+1),name=base+(occ>1?"#"+occ:"");
  let start=s.offset,k=i-1;while(k>=0&&st[k].indent===s.indent&&/^ *@/.test(st[k].line)){start=st[k].offset;k--;}
  let end=raw.length;for(let j=i+1;j<st.length;j++){if(st[j].indent<=s.indent){end=st[j].offset;break;}}
  while(end>start&&/\s/.test(raw[end-1]))end--;
  if(raw[end]==="\n")end++;
  result.push({name,base,kind:m[2],indent:s.indent,start,end,body:raw.slice(start,end)});
  parents.push({name:m[3],indent:s.indent});
 }
 return result;
}



