function createFixedObjectLayoutDiagnostic(H, strictRaw, manifestRaw) {
  "use strict";
  const FIXED = {
  "builder": {
    "path": "continuation/main64_object_layout_observation_v1/after/build.py",
    "blob_sha": "05c905dc494c80cd29ef143ac721addff902dcb0",
    "bytes": 26732,
    "sha256": "29fd3a6354f10dcc182a31fa34181e58a5fb09eeb6f864eadfd2cccb9c694406"
  },
  "original_builder": {
    "path": "continuation/main64_object_layout_observation_v1/before/build.py",
    "blob_sha": "75f3101e540c4ea23386a9810b0a5f86e5a6b61a",
    "bytes": 18797,
    "sha256": "9252b61442fae195ead663dd0ceec2327efbb0eaf919dd48c2adc0a4a83de2be"
  },
  "stack_inspector": {
    "path": "continuation/main_f32_actual_source_recovery_v1/parts/1212da145674c3dd3f2afcd319d02a38b5cf9bc6.txt",
    "blob_sha": "1212da145674c3dd3f2afcd319d02a38b5cf9bc6",
    "bytes": 4962,
    "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
  },
  "manifest": {
    "path": "continuation/main_f32_current86_conv_pair_v1/root-seed/tools/current_runtime/source/manifest.json",
    "blob_sha": "5d3a71b988e3da9aebab04fc7e9f5c6384a137bc",
    "bytes": 12479,
    "sha256": "642c243b123c4dbb1e4f0c762fed62359348f8d8f1f8bd0d0a0119be0c6b118c"
  },
  "strict_json": {
    "path": "continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js",
    "blob_sha": "d71afe3c33ec76534d196951a98409513fd7d636",
    "bytes": 9309,
    "sha256": "be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"
  },
  "compiler_sha256": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
  "linker_sha256": "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68",
  "limits": {
    "source_bytes": 1048576,
    "object_bytes": 1048576,
    "functions": 256,
    "blocks": 2560,
    "blocks_per_function": 256,
    "instructions": 8192,
    "parameters": 16,
    "results": 3,
    "objects": 64,
    "link_bytes": 33554432,
    "image_bytes": 16777216,
    "stack_path_bytes": 8384512,
    "stack_bytes": 8388608,
    "stack_reserve_bytes": 4096
  },
  "report_bytes_limit": 4194304
};
  function need(ok, message) { if (!ok) throw Error("fixed-object-layout: " + message); }
  function object(value, label) {
    need(value !== null && typeof value === "object" && !Array.isArray(value), label + ": object");
    return value;
  }
  function same(a, b, label) {
    function canonical(v) {
      if (Array.isArray(v)) return "[" + v.map(canonical).join(",") + "]";
      if (v !== null && typeof v === "object") return "{" + Object.keys(v).sort().map(k => JSON.stringify(k) + ":" + canonical(v[k])).join(",") + "}";
      return JSON.stringify(v);
    }
    need(canonical(a) === canonical(b), label);
  }
  function keys(value, expected, label) {
    object(value, label);
    same(Object.keys(value).sort(), expected.slice().sort(), label + ": exact fields");
  }
  function uint(value, maximum, label) {
    need(Number.isSafeInteger(value) && value >= 0 && value <= maximum, label + ": bounded safe integer");
    return value;
  }
  function decimal(value, label, maximum) {
    need(typeof value === "string" && /^(?:0|[1-9][0-9]*)$/.test(value), label + ": unsigned decimal string");
    const n = BigInt(value);
    if (maximum !== undefined) need(n <= maximum, label + ": upper bound");
    return n;
  }
  function sha(value, label) { need(typeof value === "string" && /^[0-9a-f]{64}$/.test(value), label + ": SHA-256"); }
  function identity(value, maximum, label) {
    object(value, label);
    need(/^[0-9a-f]{40}$/.test(value.blob_sha), label + ": Git blob");
    sha(value.sha256, label);
    uint(value.bytes, maximum, label + ".bytes");
    return {blob_sha:value.blob_sha, bytes:value.bytes, sha256:value.sha256};
  }
  function whole(raw, pin, maximum, label) {
    need(typeof raw === "string", label + ": whole UTF8 string required");
    const expected = identity(pin, maximum, label + ".expected");
    same(H.identity(raw), expected, label + ": whole three-identity");
    return expected;
  }
  function hex(value, bytes, label) {
    need(typeof value === "string" && value.length % 2 === 0 && /^[0-9a-f]*$/.test(value), label + ": lowercase hex");
    if (bytes !== null) need(value.length === bytes * 2, label + ": whole hex length");
    return value;
  }
  function little(h, offset, width) {
    let n = 0n;
    for (let j = width - 1; j >= 0; j--) n = (n << 8n) + BigInt("0x" + h.slice((offset+j)*2, (offset+j+1)*2));
    return n;
  }
  function asciiEscaped(h) {
    let result = "";
    for (let p=0; p<h.length; p+=2) {
      const n=parseInt(h.slice(p,p+2),16);
      result += n < 128 ? String.fromCharCode(n) : "\\x" + h.slice(p,p+2);
    }
    return result;
  }
  function bool(value, expected, label) { need(typeof value === "boolean" && value === expected, label); }
  function copied(value) { return JSON.parse(JSON.stringify(value)); }
  whole(strictRaw, FIXED.strict_json, 16384, "fixed strict JSON decoder");
  whole(manifestRaw, FIXED.manifest, 65536, "fixed manifest");
  const J = Function(strictRaw + ";return createStoppedDiagnosticSourceDecoder")()(H);
  const parsedManifest = J.parseBody(manifestRaw);
  need(parsedManifest.unsafe_integer_lexemes.length === 0, "fixed manifest safe integers");
  const manifest = parsedManifest.value;
  need(manifest.schema === "heptatorch.complete-runtime-source.v1", "fixed source schema");
  need(manifest.units.length === 64 && manifest.runtime.functions === 4396, "fixed 4396/64 source domain");
  const U64 = (1n << 64n) - 1n;
  const emptySHA = H.identity("").sha256;

  function inspectLayout(observation, unit) {
    object(observation, unit.name + ".observation");
    need(observation.schema === "heptatorch.complete-object-elf-layout-observation.v1" && observation.name === unit.name, "fixed observation name/schema");
    bool(observation.ELF_u64_fields_are_decimal_strings, true, "decimal ELF fields");
    bool(observation.linker_rejection_classified, false, "observer does not classify linker rejection");
    bool(observation.native_image_size_inferred, false, "observer does not infer image size");
    need(["OBSERVED_COMPLETE_OBJECT_ELF_LAYOUT","OBJECT_ELF_LAYOUT_OBSERVATION_ERROR"].includes(observation.status), "fixed completed observer branch");
    need(Array.isArray(observation.section_headers) && Array.isArray(observation.allocated_sections), "section arrays");
    if (observation.object !== undefined) {
      const id=identity(observation.object, FIXED.limits.object_bytes, "reported whole object");
      need(id.bytes === unit.object_bytes && id.sha256 === unit.object_sha256, "reported object identity agrees with unit");
    }
    if (observation.status === "OBJECT_ELF_LAYOUT_OBSERVATION_ERROR") {
      need(typeof observation.error_type === "string" && typeof observation.error === "string", "observer failure retained");
      return {name:unit.name, status:observation.status, complete_layout:false,
        object:observation.object === undefined ? null : copied(observation.object),
        error_type:observation.error_type, error:observation.error,
        partial_section_header_count:observation.section_headers.length,
        reported_partial_observation:copied(observation),
        linker_rejection_classified:false, native_image_size_inferred:false};
    }
    bool(observation.whole_object_identity_observed, true, "complete observer whole object identity");
    const id=identity(observation.object, FIXED.limits.object_bytes, "complete object");
    need(id.bytes >= 64, "complete ELF64 header extent");
    const hh=hex(observation.header_prefix_hex,64,"ELF header");
    const h=object(observation.header,"ELF named header");
    keys(h,["ident_hex","e_type","e_machine","e_version","e_entry","e_phoff","e_shoff","e_flags","e_ehsize","e_phentsize","e_phnum","e_shentsize","e_shnum","e_shstrndx"],"ELF named header");
    same(h.ident_hex,hh.slice(0,32),"ELF ident bytes");
    need(hh.startsWith("7f454c460201"),"ELF64 little endian");
    for(const [name,offset,width] of [["e_type",16,2],["e_machine",18,2],["e_version",20,4],["e_flags",48,4],["e_ehsize",52,2],["e_phentsize",54,2],["e_phnum",56,2],["e_shentsize",58,2],["e_shnum",60,2],["e_shstrndx",62,2]]) {
      uint(h[name],width===4?4294967295:65535,"header."+name);
      need(BigInt(h[name])===little(hh,offset,width),"header hex agrees: "+name);
    }
    for(const [name,offset] of [["e_entry",24],["e_phoff",32],["e_shoff",40]]) {
      need(decimal(h[name],name,U64)===little(hh,offset,8),"header u64 agrees: "+name);
    }
    need(h.e_type===1 && h.e_machine===62 && h.e_ehsize===64 && h.e_shentsize===64,"original object ELF domain");
    need(h.e_shnum>0 && h.e_shstrndx<h.e_shnum,"ordinary complete section table");
    const shoff=BigInt(h.e_shoff), end=shoff+BigInt(h.e_shnum)*64n, objectBytes=BigInt(id.bytes);
    need(end<=objectBytes && observation.section_headers.length===h.e_shnum,"whole section header extent/count");
    const sections=observation.section_headers;
    let allocatedBytes=0n, allocatedFile=0n, allocatedNoBits=0n, allFileBytes=0n;
    for(let i=0;i<sections.length;i++) {
      const s=sections[i];
      keys(s,["index","header_file_offset","header_hex","name_ascii_escaped","name_hex","sh_name","sh_type","sh_flags","sh_addr","sh_offset","sh_size","sh_link","sh_info","sh_addralign","sh_entsize","allocated","writable","executable","NOBITS","file_bytes","file_payload_sha256"],"section["+i+"]");
      need(s.index===i && decimal(s.header_file_offset,"section header offset")===shoff+BigInt(i)*64n,"ordered complete section header");
      const raw=hex(s.header_hex,64,"section header hex");
      for(const [name,offset] of [["sh_name",0],["sh_type",4],["sh_link",40],["sh_info",44]]) {
        uint(s[name],4294967295,name);
        need(BigInt(s[name])===little(raw,offset,4),"section u32 header agrees: "+name);
      }
      for(const [name,offset] of [["sh_flags",8],["sh_addr",16],["sh_offset",24],["sh_size",32],["sh_addralign",48],["sh_entsize",56]]) {
        need(decimal(s[name],name,U64)===little(raw,offset,8),"section u64 header agrees: "+name);
      }
      hex(s.name_hex,null,"section name");
      need((s.name_hex.match(/../g)||[]).every(x=>x!=="00"),"section name excludes its terminating NUL");
      same(s.name_ascii_escaped,asciiEscaped(s.name_hex),"section ASCII escaped bytes");
      const flags=BigInt(s.sh_flags), size=BigInt(s.sh_size), offset=BigInt(s.sh_offset);
      bool(s.allocated,Boolean(flags&2n),"allocated flag");
      bool(s.writable,Boolean(flags&1n),"writable flag");
      bool(s.executable,Boolean(flags&4n),"executable flag");
      bool(s.NOBITS,s.sh_type===8,"NOBITS flag");
      uint(s.file_bytes,id.bytes,"section file bytes");
      if(s.NOBITS) {
        need(s.file_bytes===0 && s.file_payload_sha256===null,"NOBITS has no recorded payload");
      } else {
        need(offset+size<=objectBytes && BigInt(s.file_bytes)===size,"whole reported file extent");
        sha(s.file_payload_sha256,"section payload hash");
        if(size===0n) need(s.file_payload_sha256===emptySHA,"empty payload hash");
        allFileBytes+=size;
      }
      if(s.allocated) {
        allocatedBytes+=size;
        if(s.NOBITS) allocatedNoBits+=size; else allocatedFile+=size;
      }
    }
    const names=sections[h.e_shstrndx];
    need(names.sh_type===3 && !names.NOBITS,"section name table STRTAB");
    for(const s of sections) need(BigInt(s.sh_name)+BigInt(s.name_hex.length/2)+1n<=BigInt(names.sh_size),"reported section name extent");
    const allocated=sections.filter(s=>s.allocated);
    same(observation.allocated_sections,allocated,"allocated subset is exact complete-record projection");
    need(observation.allocated_section_count===allocated.length,"allocated section count");
    bool(observation.all_declared_section_headers_observed,true,"all section headers retained");
    need(decimal(observation.section_headers_end_offset,"section table end")===end,"section end from header");
    bool(observation.section_table_ends_at_object_end,end===objectBytes,"section table end comparison");

    const inspector=object(observation.fixed_stack_inspector,"fixed stack inspector record");
    keys(inspector,["source_sha256","object_sha256","text_sha256","text_at","metadata_at","metadata_bytes","stack_at","stack_bytes","function_count","row_bytes"],"fixed inspector record");
    need(inspector.source_sha256===unit.source_sha256 && inspector.object_sha256===unit.object_sha256,"reported inspector source/object identities");
    sha(inspector.text_sha256,"reported text identity");
    for(const key of ["text_at","metadata_at","metadata_bytes","stack_at","stack_bytes","function_count","row_bytes"]) decimal(inspector[key],"inspector."+key,U64);
    need(sections.length===9,"fixed inspector required nine sections before observation");
    need(sections[1].sh_offset===inspector.text_at && sections[1].file_payload_sha256===inspector.text_sha256,"inspector index1 text extent/hash");
    need(sections[7].sh_offset===inspector.metadata_at && sections[7].sh_size===inspector.metadata_bytes,"inspector index7 metadata extent");
    need(sections[8].sh_offset===inspector.stack_at && sections[8].sh_size===inspector.stack_bytes,"inspector index8 stack extent");
    bool(observation.whole_identity_matches_stack_inspector,true,"reported whole identity matches fixed inspector");

    function canonical(value,name,offsetKey,sizeKey) {
      object(value,name);
      const matches=sections.filter(s=>s.name_ascii_escaped===name && s.name_hex===Array.from(name,c=>c.charCodeAt(0).toString(16).padStart(2,"0")).join(""));
      need(matches.length===1,"unique canonical section "+name);
      const s=matches[0];
      need(value.section_index===s.index && value.name===name && !s.NOBITS,"canonical section index/type/name");
      need(value.offset===s.sh_offset && value.bytes===s.sh_size && BigInt(value.bytes)>=64n,"canonical whole extent");
      need(value.payload_sha256===s.file_payload_sha256,"canonical whole payload identity");
      need(value.inspector_offset===inspector[offsetKey] && value.inspector_bytes===inspector[sizeKey],"canonical inspector values");
      bool(value.whole_section_matches_inspector_extent,value.offset===value.inspector_offset && value.bytes===value.inspector_bytes,"canonical extent agreement flag");
      const hx=hex(value.header_hex,64,name+" header");
      need(Array.isArray(value.header_words_u64)&&value.header_words_u64.length===8,"canonical eight words");
      const w=value.header_words_u64.map((v,i)=>{const n=decimal(v,name+" word"+i,U64);need(n===little(hx,8*i,8),"canonical word hex");return n;});
      return {value,s,words:w};
    }
    const meta=canonical(observation.canonical_metadata,".hia.interface","metadata_at","metadata_bytes");
    const stack=canonical(observation.canonical_stack,".hia.stack","stack_at","stack_bytes");
    for(const [key,i] of [["interfaces",2],["functions",3],["exports",4],["imports",5]]) need(decimal(meta.value[key],"metadata."+key,U64)===meta.words[i],"metadata count/header relation");
    const metadataExpected=64n+256n*meta.words[2];
    need(decimal(meta.value.canonical_bytes_from_observed_header,"metadata canonical bytes")===metadataExpected,"metadata length formula");
    bool(meta.value.canonical_length_matches,BigInt(meta.value.bytes)===metadataExpected,"metadata length agreement flag");
    need(stack.value.header_hex.startsWith("48494153544b3033"),"original inspector HIASTK03 magic");
    const n=stack.words[2], row=(n+7n)/8n, matrix=n*row, stackExpected=64n+64n*n+((matrix+7n)/8n)*8n;
    need(decimal(stack.value.functions,"stack functions",U64)===n && decimal(stack.value.row_bytes,"stack row bytes",U64)===stack.words[5],"stack header count/row");
    need(BigInt(inspector.function_count)===n && BigInt(inspector.row_bytes)===stack.words[5],"fixed inspector stack values");
    need(decimal(stack.value.canonical_row_bytes,"canonical stack row")===row,"stack row formula");
    need(decimal(stack.value.canonical_bytes_from_observed_header,"canonical stack bytes")===stackExpected,"stack length formula");
    bool(stack.value.canonical_length_matches,BigInt(stack.value.bytes)===stackExpected,"stack length agreement flag");
    bool(stack.value.canonical_row_width_matches,stack.words[5]===row,"stack row agreement flag");
    return {name:unit.name,status:observation.status,complete_layout:true,
      object:copied(observation.object),section_headers:copied(sections),
      canonical_metadata:copied(meta.value),canonical_stack:copied(stack.value),
      reported_byte_sums:{allocated_section_sizes:allocatedBytes.toString(),
        allocated_file_backed_section_sizes:allocatedFile.toString(),
        allocated_NOBITS_section_sizes:allocatedNoBits.toString(),
        all_file_backed_section_sizes_counted_by_section:allFileBytes.toString()},
      sums_are_not_a_linked_image_size:true,section_payload_bytes_independently_read:false,
      object_bytes_independently_read:false,linker_rejection_classified:false,native_image_size_inferred:false};
  }

  function readReport(reportRaw, expectedReport) {
    const reportIdentity=whole(reportRaw,expectedReport,FIXED.report_bytes_limit,"complete build report");
    const parsed=J.parseBody(reportRaw), report=object(parsed.value,"build report");
    need(report.schema==="heptatorch.complete-runtime-build.v1","fixed build report schema");
    same(report.limits,FIXED.limits,"all fourteen original limits unchanged");
    need(report.compiler_sha256===FIXED.compiler_sha256 && report.linker_sha256===FIXED.linker_sha256,"fixed tool identities");
    for(const key of ["objects_reused","historical_runtime_executed","result_executable_executed","torch_executed","runtime_qualified","full_pytorch_rewrite_complete"]) bool(report[key],false,"original boundary "+key);
    need(["CHECKING_SOURCES","COMPILING","LINKING","FAIL","PASS_NATIVE_BUILD_ONLY","SOURCE_CHECKED_NATIVE_NOT_RUN"].includes(report.status),"original report status");
    need(Array.isArray(report.units)&&report.units.length<=64&&Array.isArray(report.processes)&&report.processes.length<=65,"fixed unit/process bounds");
    const hasSource=Object.prototype.hasOwnProperty.call(report,"source_sha256");
    if(hasSource) {
      need(report.source_sha256===manifest.runtime.sha256 && report.manifest_sha256===FIXED.manifest.sha256 && report.profile===manifest.name,"fixed source/manifest/profile report claims");
      need(report.functions===4396 && report.blocks===manifest.runtime.blocks && report.instructions===manifest.runtime.instructions && report.units_planned===64 && report.complete_core_bodies_matched===4396,"fixed source counts");
    } else need(report.units.length===0 && report.processes.length===0,"no compiled units before source binding");
    const names=manifest.units.map(x=>x.name).concat(["link"]);
    for(let i=0;i<report.processes.length;i++) {
      const p=object(report.processes[i],"process");
      need(p.name===names[i],"original ordered one compiler process per unit then link");
      sha(p.input_sha256,"process input hash");
      uint(p.input_bytes,i<64?FIXED.limits.source_bytes:FIXED.limits.link_bytes,"process input bytes");
      if(i<64) need(p.input_sha256===manifest.units[i].sha256,"ordered compiler source hash");
      need(typeof p.started==="boolean" && typeof p.stdout_EOF==="boolean" && typeof p.stderr_EOF==="boolean","persisted process flags");
      if(p.exit_code!==undefined) need(Number.isSafeInteger(p.exit_code),"reported process exit integer");
      if(p.stdout_bytes!==undefined) {uint(p.stdout_bytes,Number.MAX_SAFE_INTEGER,"stdout bytes");sha(p.stdout_sha256,"stdout hash");}
      if(p.stderr_bytes!==undefined) {uint(p.stderr_bytes,Number.MAX_SAFE_INTEGER,"stderr bytes");sha(p.stderr_sha256,"stderr hash");}
      if(p.elapsed_seconds!==undefined) need(typeof p.elapsed_seconds==="number"&&Number.isFinite(p.elapsed_seconds)&&p.elapsed_seconds>=0,"elapsed seconds");
    }
    const layouts=[];let objectSum=0n;
    for(let i=0;i<report.units.length;i++) {
      const u=object(report.units[i],"unit"), expected=manifest.units[i], p=report.processes[i];
      need(u.name===expected.name && u.source_sha256===expected.sha256,"complete ordered manifest unit prefix");
      uint(u.object_bytes,FIXED.limits.object_bytes,"compiled object bytes");need(u.object_bytes>=64,"compiled ELF minimum");
      sha(u.object_sha256,"compiled object hash");
      for(const k of ["functions","blocks","instructions"]) uint(u[k],FIXED.limits[k],"unit "+k);
      need(u.compiler_exit===0 && u.compiler_stderr_bytes===0,"original successful object report");
      need(p&&p.started===true&&p.exit_code===0&&p.stdout_EOF===true&&p.stderr_EOF===true,"unit has a reported complete compiler return");
      need(p.input_sha256===u.source_sha256&&p.stdout_sha256===u.object_sha256&&p.stdout_bytes===u.object_bytes&&p.stderr_bytes===0&&p.stderr_sha256===emptySHA,"unit/process identity relation");
      objectSum+=BigInt(u.object_bytes);
      layouts.push(inspectLayout(u.object_layout_observation,u));
    }
    let request=null;
    const link=report.processes.find(p=>p.name==="link")||null;
    if(report.units.length===64) {
      const n=BigInt(report.units.length), total=36n+8n*n+objectSum;
      request={object_count:64,object_byte_sum:objectSum.toString(),
        fixed_header_and_lengths_bytes:(36n+8n*n).toString(),
        bytes_from_complete_reported_objects:total.toString(),
        original_limit_bytes:String(FIXED.limits.link_bytes),
        within_original_limit:total<=BigInt(FIXED.limits.link_bytes),
        request_bytes_independently_read:false};
      if(link) {
        need(BigInt(link.input_bytes)===total,"link request length from all complete reported objects");
        need(request.within_original_limit,"link process only appended after original request-size gate");
      }
    } else need(link===null,"no link process before complete original object list");
    let stack=null;
    if(report.stack!==undefined) {
      const s=object(report.stack,"stack budget");
      for(const k of ["maximum_path_bytes","reserved_helper_and_startup_bytes","required_stack_bytes","sum_all_frames_bytes"]) uint(s[k],Number.MAX_SAFE_INTEGER,"stack."+k);
      need(s.reserved_helper_and_startup_bytes===4096 && s.required_stack_bytes===s.maximum_path_bytes+4096,"original stack reserve arithmetic");
      need(s.maximum_path_bytes<=FIXED.limits.stack_path_bytes,"stack stored only after original path gate");
      stack={reported:copied(s),within_original_path_limit:true,call_graph_or_machine_frames_independently_recomputed:false};
    }
    if(link) need(stack!==null,"original stack report precedes link process");
    if(report.status==="FAIL") need(typeof report.error_type==="string" && typeof report.error==="string","original failure retained");
    const error=typeof report.error==="string"?report.error:null;
    const wrapperFacts=[];
    if(error==="native tool refused: link") need(link&&link.started===true&&link.stdout_EOF===true&&link.stderr_EOF===true&&Number.isSafeInteger(link.exit_code)&&(link.exit_code!==0||link.stderr_bytes>0),"original run refusal has complete reported nonzero exit or stderr");
    if(error==="native linker input limit exceeded") need(request&&!request.within_original_limit&&link===null,"original request refusal precedes link process");
    if(error==="native stack budget exceeded") need(report.units.length===64&&report.stack===undefined&&link===null,"original stack refusal precedes saved budget and link");
    if(error==="invalid or oversized executable"||error==="invalid x86-64 ELF: link") need(link&&link.started===true&&link.exit_code===0&&link.stdout_EOF===true&&link.stderr_EOF===true&&link.stderr_bytes===0,"original ELF/image gate follows successful native return");
    if(error==="native tool refused: link") wrapperFacts.push("ORIGINAL_RUN_ZERO_EXIT_AND_EMPTY_STDERR_GATE_REPORTED_FAILURE");
    if(error==="native linker input limit exceeded") wrapperFacts.push("ORIGINAL_PRELINK_REQUEST_SIZE_GATE_REPORTED_FAILURE");
    if(error==="native stack budget exceeded") wrapperFacts.push("ORIGINAL_PRELINK_STACK_PATH_GATE_REPORTED_FAILURE");
    if(error==="invalid or oversized executable") wrapperFacts.push("ORIGINAL_POST_SUCCESSFUL_LINK_IMAGE_SIZE_OR_ELF_TYPE_GATE_REPORTED_FAILURE");
    if(error==="invalid x86-64 ELF: link") wrapperFacts.push("ORIGINAL_RUN_POST_SUCCESSFUL_RETURN_ELF_HEADER_GATE_REPORTED_FAILURE");
    let reportedBuilderInput=null;
    if(report.inputs!==undefined) {
      object(report.inputs,"reported complete input identities");
      reportedBuilderInput=Object.entries(report.inputs).filter(([path,v])=>v&&v.bytes===FIXED.builder.bytes&&v.sha256===FIXED.builder.sha256).map(([path,v])=>({path,bytes:v.bytes,sha256:v.sha256}));
    }
    if(report.status==="PASS_NATIVE_BUILD_ONLY") {
      need(report.units.length===64&&report.processes.length===65&&link&&link.started===true&&link.exit_code===0&&link.stdout_EOF===true&&link.stderr_EOF===true&&link.stderr_bytes===0,"original reported successful link return");
      need(report.link_exit===0&&report.all_inputs_unchanged===true&&report.stack_inspector_sha256===FIXED.stack_inspector.sha256,"original reported completed readback fields");
      uint(report.native_bytes,FIXED.limits.image_bytes,"reported native image bytes");
      sha(report.native_sha256,"reported native image hash");
      need(link.stdout_bytes===report.native_bytes&&link.stdout_sha256===report.native_sha256,"reported link stdout/native identity");
      need(reportedBuilderInput&&reportedBuilderInput.length===1,"reported input map includes exact observing builder");
    }
    return {
      schema:"heptatorch.fixed-object-layout.offline-diagnostic.v1",
      status:"COMPLETE_REPORT_FORMAT_AND_INTERNAL_RELATIONS_READ_NO_RUNTIME_QUALIFICATION",
      report:reportIdentity,report_status:report.status,
      original_report_raw_rewritten:false,
      unsafe_integer_lexemes:parsed.unsafe_integer_lexemes,
      fixed_source_contract:copied(FIXED),
      report_source_binding_present:hasSource,
      reported_builder_input_entries:reportedBuilderInput,
      observed_unit_count:report.units.length,
      complete_layout_count:layouts.filter(x=>x.complete_layout).length,
      observer_error_count:layouts.filter(x=>!x.complete_layout).length,
      layouts,link_request:request,stack_budget:stack,
      reported_processes:copied(report.processes),
      link_process_reported:link===null?null:copied(link),
      wrapper_failure_statements:wrapperFacts,
      original_error_type:report.error_type===undefined?null:report.error_type,
      original_error:error,
      limitations:{
        report_origin_and_true_job_context_independently_admitted:false,
        full_raw_objects_or_ELF_read:false,
        linker_implementation_source_available:false,
        linker_internal_exit_cause_identified:false,
        linked_image_size_inferred:false,
        section_byte_sums_are_image_size:false,
        process_receipts_stdout_stderr_and_descendant_stop_independently_read:false,
        persisted_started_false_does_not_prove_process_was_never_invoked:true,
        successful_format_read_is_not_original_source_native_or_numerical_qualification:true
      }
    };
  }
  return Object.freeze({readReport,contract:copied(FIXED)});
}
