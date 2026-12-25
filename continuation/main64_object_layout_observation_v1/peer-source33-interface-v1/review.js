
return async function reviewObjectLayoutObservationInterface(IO,H) {
 const PINS = {
  "ready": {
    "path": "continuation/main64_object_layout_observation_v1/READY.json",
    "blob_sha": "281efb85be4ff6b4a476ad1e5b060cf3eddc730e",
    "bytes": 15900,
    "sha256": "c43d4db7cb3d59e664c11e1d39f085aa0c3ee295dfcbc0e6f9508f25be5f213f"
  },
  "before": {
    "path": "continuation/main64_object_layout_observation_v1/before/build.py",
    "blob_sha": "75f3101e540c4ea23386a9810b0a5f86e5a6b61a",
    "bytes": 18797,
    "sha256": "9252b61442fae195ead663dd0ceec2327efbb0eaf919dd48c2adc0a4a83de2be"
  },
  "after": {
    "path": "continuation/main64_object_layout_observation_v1/after/build.py",
    "blob_sha": "05c905dc494c80cd29ef143ac721addff902dcb0",
    "bytes": 26732,
    "sha256": "29fd3a6354f10dcc182a31fa34181e58a5fb09eeb6f864eadfd2cccb9c694406"
  },
  "derivation": {
    "path": "continuation/main64_object_layout_observation_v1/complete-source-derivation.json",
    "blob_sha": "64056eadc63574b17df87650066354bedfd5c7e5",
    "bytes": 17765,
    "sha256": "1e77c977c658a2674e11e2f3909c564a2b197a5545e89c57cea85555e7ac9b93"
  },
  "inspector": {
    "path": "continuation/main_f32_actual_source_recovery_v1/parts/1212da145674c3dd3f2afcd319d02a38b5cf9bc6.txt",
    "blob_sha": "1212da145674c3dd3f2afcd319d02a38b5cf9bc6",
    "bytes": 4962,
    "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
  },
  "helper": {
    "path": "continuation/main64_object_layout_observation_v1/after/observe_object_layout.py",
    "blob_sha": "e40811ebf6166903b7719c831a5bf34d1c30f8fb",
    "bytes": 7829,
    "sha256": "84f89a2a997829dae5a1a2315eb83b126168614f3cfd39a26ea9fb02538ae40f"
  },
  "decoder": {
    "path": "continuation/main64_object_layout_observation_v1/decode_existing_object_layout.js",
    "blob_sha": "41ae11ed93cb10da30ea9ed2a89b61a7fc711dcf",
    "bytes": 5825,
    "sha256": "af6c0d039d74f17767bb148cdcc09cd8ef8806f290d7e2018985632c4641aa35"
  },
  "observations": {
    "path": "continuation/main64_object_layout_observation_v1/actual-sixteen-object-observations.json",
    "blob_sha": "b9b68738234fd4c16f282c0ae697bc0b4ed87015",
    "bytes": 202167,
    "sha256": "313b68a9262084ffc75f621ca19d4b4b2bbf6b3db4fcdec918110fe4fbb61992"
  },
  "readme": {
    "path": "continuation/main64_object_layout_observation_v1/README.md",
    "blob_sha": "5acf5cd01872b4148c5ce59b5a1ddb2cae132bfe",
    "bytes": 4998,
    "sha256": "7cb076c971af46cbc36d0eb6421ca93e24fa20d51e9f6220accf5fe747b41e09"
  }
};
 const checks=[],facts=[],raw={};
 const require=(ok,message)=>{if(!ok)throw Error(message);checks.push(message);};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const identity=body=>H.identity(body);
 const count=(body,value)=>body.split(value).length-1;
 for(const name of Object.keys(PINS)){
  const pin=PINS[name],r=await IO.read(pin),body=typeof r==="string"?r:r.raw,got=identity(body);
  require(got.blob_sha===pin.blob_sha&&got.bytes===pin.bytes&&got.sha256===pin.sha256,"whole three identities: "+name);
  raw[name]=body;facts.push({role:name,...pin});
 }
 const D=JSON.parse(raw.derivation),READY=JSON.parse(raw.ready),observed=JSON.parse(raw.observations);
 const main="def main(argv=None):\n";
 const call='                report["units"][-1]["object_layout_observation"] = observe_object_layout(name, obj, view)\n';
 const anchor="                save()\n            budget = inspector.longest(views)\n";
 require(count(raw.before,main)===1&&count(raw.before,anchor)===1,"unique two original insertion locations");
 require(count(raw.after,call)===1&&count(raw.after,raw.helper)===1,"one full helper and one invocation");
 require(identity(raw.helper).bytes===7829&&identity(call).bytes===106,"complete helper and invocation byte lengths");
 require(raw.before.replace(main,raw.helper+main).replace(anchor,call+anchor)===raw.after,"entire candidate from exactly two literal insertions");
 require(raw.after.replace(call,"").replace(raw.helper,"")===raw.before,"entire original recovered by exact inverse");
 require(identity(raw.after).bytes-identity(raw.before).bytes===7935,"entire added byte census");
 require(same(D.exact_literal_edits,[{before:main,after:raw.helper+main},{before:anchor,after:call+anchor}]),"declared edits equal independently located edits");
 const defs=body=>{
  const lines=body.split(/(?<=\n)/),starts=[];let at=0;
  for(const line of lines){starts.push(at);at+=line.length;}
  const out={},stack=[];
  for(let i=0;i<lines.length;i++){
   const m=lines[i].match(/^( *)def ([A-Za-z_][A-Za-z_0-9]*)\(/);if(!m)continue;
   const indent=m[1].length;
   while(stack.length&&stack[stack.length-1].indent>=indent)stack.pop();
   const name=stack.map(v=>v.name).concat(m[2]).join(".");
   let j=i+1;
   for(;j<lines.length;j++){if(!lines[j].trim())continue;const next=(lines[j].match(/^ */)||[""])[0].length;if(next<=indent)break;}
   out[name]=body.slice(starts[i],j<lines.length?starts[j]:body.length).replace(/\n+$/,"\n");
   stack.push({name:m[2],indent});
  }
  return out;
 };
 const old=defs(raw.before),now=defs(raw.after),functionFacts=[];
 require(Object.keys(old).length===14&&Object.keys(now).length===17,"fourteen original and three added definitions including nested functions");
 for(const name of Object.keys(old)){
  if(name==="main"){require(now[name].replace(call,"")===old[name],"complete main inverse only removes observer invocation");}
  else require(now[name]===old[name],"complete original definition unchanged: "+name);
  functionFacts.push({name,before:identity(old[name]),after:identity(now[name]),unchanged:old[name]===now[name]});
 }
 require(same(Object.keys(now).filter(n=>!(n in old)),["observe_object_layout","observe_object_layout.file_bytes","observe_object_layout.canonical_section"]),"only observer and its two local parsers are new");
 require(now.observe_object_layout+"\n\n"===raw.helper,"whole standalone helper is exact deployed function");
 require(raw.before.slice(0,raw.before.indexOf(main))===raw.after.slice(0,raw.after.indexOf("def observe_object_layout(")),"all imports constants limits and original source functions unchanged");
 const tail="            budget = inspector.longest(views)\n";
 require(old.main.slice(old.main.indexOf(tail))===now.main.slice(now.main.indexOf(tail)),"complete original stack/link/success/input-readback/failure suffix unchanged");
 const lifecycle=[
  'obj = run(compiler, raw, name, out / (name + ".o"))',
  'require(len(obj) <= LIMITS["object_bytes"]',
  'view = inspector.inspect(raw, obj)',
  'views.append(view); objects.append(obj)',
  'report["units"].append(',
  call.trim(),
  'save()\n            budget = inspector.longest(views)',
  'report["status"] = "LINKING"',
  'image = run(linker, request, "link", out / "link.stdout")'
 ];
 let previous=-1;
 for(const literal of lifecycle){const at=now.main.indexOf(literal);require(at>previous,"original lifecycle position: "+literal);previous=at;}
 require(count(now.main,"observe_object_layout(")===1,"observer called once per existing successful unit iteration");
 require(now["main.save"]===old["main.save"]&&now["main.save"].includes('temporary.write_bytes(json_bytes(report))')&&now["main.save"].includes('temporary.replace(out / "build.json")'),"same full report temporary write and replacement lifecycle");
 require(now["main.run"].includes('env={"PATH": ""}, timeout=120')&&now["main.run"].includes('require(process.returncode == 0 and not stderr, "native tool refused: " + label)'),"original tool environment timeout exit and stderr acceptance preserved");
 require(now["main.run"].includes('stdout_path.write_bytes(stdout)')&&now["main.run"].includes('(out / (label + ".stderr")).write_bytes(stderr)')&&now["main.run"].includes('record.update(elapsed_seconds='),"original two streams and full process record persistence preserved");
 require(now.main.endsWith('    except Exception as error:\n        report.update(status="FAIL", error_type=type(error).__name__, error=str(error))\n        save()\n        print(json.dumps({"status": "FAIL", "error": str(error)}), file=sys.stderr)\n        return 1\n'),"original failure outcome and save remain the final main handler");
 const observer=now.observe_object_layout;
 const tryAt=observer.indexOf("    try:\n"),exceptAt=observer.indexOf("    except Exception as error:\n");
 require(tryAt>=0&&exceptAt>tryAt&&count(observer,"    except ")===1,"all parser activity inside one local Exception handler");
 require(observer.slice(exceptAt)==='    except Exception as error:\n        observation["status"] = "OBJECT_ELF_LAYOUT_OBSERVATION_ERROR"\n        observation["error_type"] = type(error).__name__\n        observation["error"] = str(error)\n    return observation\n',"ordinary observer errors produce only diagnostic status and return");
 require(!observer.includes("except BaseException")&&!observer.includes("except:")&&!observer.includes("raise "),"observer does not suppress signals/BaseException or explicitly rethrow parse errors");
 require(!/subprocess|Popen|write_bytes|write_text|read_bytes|read_file|\.open\(|unlink|chmod|exec\(|eval\(/.test(observer),"observer does not launch tools or read/write additional files");
 require(!/\b(?:raw|stack_view)\s*\[[^\n]*\]\s*=/.test(observer),"whole object bytes and inspector input mapping have no element writes");
 const requireSnippet=(snippet,label)=>require(observer.includes(snippet),label);
 requireSnippet('require(len(raw) >= 64, "object layout: complete ELF64 header required")',"header length precedes exact ELF64 unpack");
 requireSnippet('h = struct.unpack_from("<16sHHIQQQIHHHHHH", raw, 0)',"exact little-endian 64-byte header layout");
 requireSnippet('require(h[0][:6] == b"\\x7fELF\\x02\\x01" and h[1] == 1 and h[2] == 62,',"existing ELF64 relocatable x86-64 object kind observed");
 requireSnippet('require(h[8] == 64 and h[11] == 64 and 0 < h[12] and h[13] < h[12],',"ordinary header stride and nonempty name-table index bounded");
 requireSnippet('require(h[6] <= len(raw) and h[12] * 64 <= len(raw) - h[6],',"complete section table bounded before all unpack operations");
 requireSnippet('sections = [struct.unpack_from("<IIQQQQIIQQ", raw, h[6] + i * 64)',"exact 64-byte unsigned section header layout");
 requireSnippet('require(offset <= len(raw) and size <= len(raw) - offset,',"file extents use nonwrapping Python integer subtraction");
 requireSnippet('return raw[offset:offset + size]',"file-backed section payloads kept complete");
 requireSnippet('require(names_header[1] == 3, "object layout: section name table is not STRTAB")',"fixed name-table kind observed");
 requireSnippet('require(section[0] < len(names), "object layout: section name offset")',"section name offsets bounded");
 requireSnippet('require(end >= 0, "object layout: unterminated section name")',"name NUL terminator required");
 requireSnippet('name_bytes.decode("ascii", errors="backslashreplace")',"non-ASCII section name bytes preserved with reversible hex alongside escaped display");
 requireSnippet('payload = b"" if section[1] == 8 else file_bytes(section[4], section[5])',"NOBITS has no fictitious file payload");
 requireSnippet('"file_payload_sha256": None if section[1] == 8 else sha(payload)',"all complete file-backed section payload identities retained");
 requireSnippet('observation["allocated_sections"].append(dict(record))',"allocated-section subset copies complete section records");
 requireSnippet('require(len(indices) == 1, "object layout: unique canonical section required")',"canonical section name uniquely located");
 requireSnippet('require(section[1] != 8, "object layout: canonical section must have file bytes")',"canonical metadata cannot be NOBITS");
 requireSnippet('require(len(payload) >= 64, "object layout: complete canonical header required")',"canonical eight-word header bounded before unpack");
 requireSnippet('words = struct.unpack_from("<8Q", payload, 0)',"canonical eight unsigned words retained");
 const headerU64={e_entry:4,e_phoff:5,e_shoff:6};
 for(const [field,i] of Object.entries(headerU64))requireSnippet('"'+field+'": str(h['+i+'])',"ELF header u64 string: "+field);
 const sectionU64={sh_flags:2,sh_addr:3,sh_offset:4,sh_size:5,sh_addralign:8,sh_entsize:9};
 for(const [field,i] of Object.entries(sectionU64))requireSnippet('"'+field+'": str(section['+i+'])',"section u64 string: "+field);
 requireSnippet('"header_words_u64": [str(value) for value in words]',"all eight metadata/stack words serialized losslessly");
 requireSnippet('interfaces=str(mw[2]), functions=str(mw[3]),',"canonical interface and function counts are strings");
 requireSnippet('exports=str(mw[4]), imports=str(mw[5]),',"canonical export/import counts are strings");
 requireSnippet('functions=str(sw[2]), row_bytes=str(sw[5]),',"canonical stack counts and width are strings");
 requireSnippet('expected_stack_bytes = 64 + 64 * sw[2] + ((matrix_bytes + 7) // 8) * 8',"canonical stack extent uses exact arbitrary-precision integer arithmetic");
 requireSnippet('"whole_section_matches_inspector_extent": (\n                    section[4] == inspector_offset and section[5] == inspector_size)',"inspector extent agreement is recorded as a diagnostic value");
 requireSnippet('canonical_length_matches=(int(metadata["bytes"]) == 64 + 256 * mw[2])',"metadata canonical-length agreement is observation not new accept gate");
 const inspectorReads=[...observer.matchAll(/stack_view\["([^"]+)"\]/g)].map(m=>m[1]);
 const expectedInspector=["metadata_at","metadata_bytes","stack_at","stack_bytes","source_sha256","object_sha256","text_sha256","text_at","function_count","row_bytes"];
 require(same([...new Set(inspectorReads)].sort(),expectedInspector.slice().sort()),"exact ten inspector fields consumed");
 const inspectStart=raw.inspector.indexOf("def inspect("),inspectEnd=raw.inspector.indexOf("\n\ndef longest(");
 const inspectBody=raw.inspector.slice(inspectStart,inspectEnd),returnAt=inspectBody.lastIndexOf("    return {");
 require(returnAt>=0,"whole actual inspector return mapping located");
 const returnKeys=[...inspectBody.slice(returnAt).matchAll(/'([a-z_0-9]+)'\s*:/g)].map(m=>m[1]);
 for(const name of expectedInspector)require(returnKeys.includes(name),"actual original inspect return contains "+name);
 require(raw.before.includes('INSPECTOR = "'+PINS.inspector.sha256+'"'),"builder pins the exact whole inspected inspector");
 require(raw.before.includes('inspector_raw = bind(ROOT / "tools/stack_budget/inspect_stack.py", INSPECTOR)')&&raw.after.includes('view = inspector.inspect(raw, obj)'),"runtime inspector provenance and successful view precede observer");
 require(observer.includes('"linker_rejection_classified": False')&&observer.includes('"native_image_size_inferred": False'),"observer does not classify rejection or infer image size");
 require(!observer.includes('report["status"]')&&!observer.includes('report.update')&&!observer.includes('LIMITS['),"observer does not rewrite original build status or acceptance limits");
 require(READY.exact_change.literal_insertions===2&&READY.original_boundaries.all_fourteen_limits_unchanged&&READY.original_boundaries.old_4393_4395_4396_producers_not_rebound,"READY preserves explicit integration boundary");
 require(READY.qualification.Python_execution===false&&READY.qualification.future_64_object_observer_execution===false&&READY.integration.explicit_future_builder_identity_binding_required,"READY does not grant future execution");
 require(observed.original_objects===64&&observed.whole_object_bodies_available===16&&observed.index_only_objects_not_reconstructed===48&&observed.whole_object_bytes===474872,"stored actual evidence population is sixteen whole and forty-eight unavailable");
 require(observed.observer_python_executed===false&&observed.compiler_or_linker_reexecuted===false&&observed.new_candidate_pipeline_executed===false&&observed.first_linker_rejection_proven===false,"stored evidence keeps execution and first-rejection limitations");
 require(observed.observations.length===16&&new Set(observed.observations.map(r=>r.name)).size===16,"sixteen distinct stored actual object records");
 const hexBytes=s=>{
  require(typeof s==="string"&&s.length%2===0&&/^[0-9a-f]*$/.test(s),"stored exact hex format");
  return Uint8Array.from(s.match(/../g)||[],v=>parseInt(v,16));
 };
 const dec=n=>typeof n==="string"&&/^(0|[1-9][0-9]*)$/.test(n);
 const evidence=[],encodingCheckStart=checks.length;
 for(const row of observed.observations){
  const o=row.observation,b=row.original_build_row;
  require(o.object.bytes===b.object_bytes&&o.object.sha256===b.object_sha256&&row.name===b.name,"stored whole identity equals existing original build row: "+row.name);
  const hb=hexBytes(o.header_prefix_hex),hv=new DataView(hb.buffer,hb.byteOffset,hb.byteLength);
  require(hb.length===64&&o.header.e_type===1&&o.header.e_machine===62,"stored complete header scope: "+row.name);
  require(o.header.e_shnum===o.section_headers.length&&o.all_declared_section_headers_observed===true,"stored complete section population: "+row.name);
  for(const [key,offset] of [["e_entry",24],["e_phoff",32],["e_shoff",40]])require(dec(o.header[key])&&o.header[key]===hv.getBigUint64(offset,true).toString(),"stored header lossless field "+row.name+":"+key);
  for(const record of o.section_headers){
   const rb=hexBytes(record.header_hex),rv=new DataView(rb.buffer,rb.byteOffset,rb.byteLength);
   require(rb.length===64,"stored complete section header: "+row.name+":"+record.index);
   for(const [field,offset] of [["sh_flags",8],["sh_addr",16],["sh_offset",24],["sh_size",32],["sh_addralign",48],["sh_entsize",56]])require(dec(record[field])&&record[field]===rv.getBigUint64(offset,true).toString(),"stored section lossless field "+row.name+":"+record.index+":"+field);
  }
  require(same(o.allocated_sections,o.section_headers.filter(r=>r.allocated)),"stored allocated subset complete: "+row.name);
  for(const kind of ["canonical_metadata","canonical_stack"]){
   const c=o[kind],bytes=hexBytes(c.header_hex),v=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
   require(bytes.length===64&&c.header_words_u64.length===8&&c.header_words_u64.every((w,i)=>dec(w)&&w===v.getBigUint64(i*8,true).toString()),"stored canonical eight words exact: "+row.name+":"+kind);
  }
  require(o.linker_rejection_classified===false&&o.native_image_size_inferred===false,"stored record has no absent-image inference: "+row.name);
  evidence.push({name:row.name,whole_object:o.object,sections:o.section_headers.length,
   source:"complete stored observation JSON and embedded complete header hex only",
   object_body_independently_read_by_this_peer:false});
 }
 const encodingCheckEnd=checks.length;
 require(evidence.reduce((n,r)=>n+r.whole_object.bytes,0)===474872,"stored sixteen whole-byte census");
 require(raw.decoder.includes("v.getBigUint64(o,true)")&&raw.decoder.includes("n<=BigInt(raw.length)")&&raw.decoder.includes("return Number(n)"),"separate existing-byte decoder narrows only bounded offsets");
 require(raw.decoder.includes("header_words_u64:words.map(decimal)")&&raw.decoder.includes('sh_flags:decimal(s.flags)')&&raw.decoder.includes('native_image_size_inferred:false'),"separate decoder retains lossless u64 and observation-only boundary");
 return {
  schema:"heptatorch.object-layout-observation.source33-finite-interface-peer.v1",
  status:"PASS_FINITE_STATIC_INTERFACE_REVIEW",
  scope:"Independent whole before/after Python, observer/inspector interface, exact two insertions, original build lifecycle and stored observation encoding. No Python execution, no ELF payload replay, no new native build, no whole terminal read.",
  authorship:{reviewer:"source33_branch_recovery",candidate_author:"native_activation",reviewer_wrote_candidate:false,reviewer_prior_work:"4393/4395/4396 cold workflow author and original link-failure source diagnosis; neither makes this candidate runtime-qualified"},
  inputs:facts,whole_files:facts.length,whole_bytes:facts.reduce((n,p)=>n+p.bytes,0),
  complete_static_checks:checks.slice(0,encodingCheckStart).concat(checks.slice(encodingCheckEnd)),
  stored_header_encoding_checks:encodingCheckEnd-encodingCheckStart,checks:checks.length,
  exact_change:{literal_insertions:2,added_bytes:7935,helper_bytes:7829,invocation_bytes:106,whole_forward_and_inverse:true},
  complete_original_functions:functionFacts,
  inspector_contract:{whole_inspector:PINS.inspector,consumed_fields:expectedInspector,original_return_keys:returnKeys,view_from_original_inspect_before_observer:true},
  lifecycle:{original_compile_and_inspector_before_observation:true,original_append_then_observe_then_save:true,link_suffix_unchanged:true,original_bind_save_run_unchanged:true,all14_limits_and_tool_hashes_unchanged:true,ordinary_parser_Exception_becomes_only_observation_error:true,BaseException_and_signals_not_suppressed:true,original_failure_status_and_streams_unchanged:true},
  stored_observation_encoding:evidence,
  findings:[
   "No definite ordinary interface blocker was found within this fixed-source scope.",
   "Every original successful object is observed before the original per-unit report save; link follows the unchanged complete suffix.",
   "The observer consumes all ten fields from the actual fixed inspector and returns JSON-native values with all ELF u64 fields as decimal strings.",
   "Parser exceptions inside the observer are diagnostic records; original compiler, stack, linker, exit, stream and failure acceptance remain unchanged.",
   "This peer checked only the stored sixteen-observation document and its embedded header bytes, not the sixteen underlying ELF payloads or the terminal.",
   "No unavailable object or full link request is reconstructed; no first linker rejection or actual image size is inferred."
  ],
  limitations:{Python_compile:false,Python_execution:false,new_compiler_or_linker_execution:false,HIA_or_native_execution:false,whole_underlying_ELF_payloads_read_by_peer:false,complete_terminal_read_by_peer:false,all64_future_observations_pending:true,"unavailable_48_object_bodies_reconstructed":false,old_producers_or_workflows_rebound:false,expanded_tests:false,ref_writes:false,Actions_log_or_artifact_GET:false,
   original_report_save_can_still_fail_for_ordinary_IO_or_resources:true,added_observation_and_report_bytes_not_time_or_emission_qualified:true,no_new_deadlines_or_limits:true}
 };
};
