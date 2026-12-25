async function reviewLinkLayoutSource(IO,H,options) {
  "use strict";
  let checks=0;
  const records=[],whole=[];
  function need(ok,label) {checks++;if(!ok)throw Error("link-layout-source-review: "+label);}
  function canonical(v) {
    if(Array.isArray(v))return "["+v.map(canonical).join(",")+"]";
    if(v!==null&&typeof v==="object")return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";
    return JSON.stringify(v);
  }
  function same(a,b,label) {need(canonical(a)===canonical(b),label);}
  function pinIdentity(p) {return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  async function read(p,label) {
    need(p&&typeof p.path==="string"&&p.bytes<=1048576,"small declared whole source "+label);
    const raw=await IO.read(p);same(H.identity(raw),pinIdentity(p),"whole identity "+label);
    whole.push({role:label,...p});return raw;
  }
  function count(raw,part) {return raw.split(part).length-1;}
  function one(raw,part,label) {need(part.length>0&&count(raw,part)===1,label);}
  function defBody(raw,qualified) {
    const name=qualified.split(".").pop(), re=new RegExp("^( *)def "+name+"\\(","gm"), all=[...raw.matchAll(re)];
    need(all.length===1,"one whole definition "+qualified);
    const at=all[0].index,indent=all[0][1].length,lines=raw.slice(at).split("\n");let out=[],i=0;
    for(const line of lines) {
      if(i>0&&line.trim()!==""&&(line.length-line.trimStart().length)<=indent)break;
      out.push(line);i++;
    }
    return out.join("\n").replace(/\n+$/,"\n");
  }
  const inputRaw=await read(options.input,"diagnostic input"),I=JSON.parse(inputRaw);
  need(I.schema==="heptatorch.fixed-object-layout.diagnostic-source-input.v1","input schema");
  need(I.actual_report===null&&I.scope.source_reports_or_observations_consumed_this_task===0,"no purported actual report");
  const roles=Object.keys(I.sources);
  const settled=await Promise.allSettled(roles.map(k=>IO.read(I.sources[k])));
  const raw={};
  for(let i=0;i<roles.length;i++) {
    const k=roles[i],r=settled[i],p=I.sources[k];
    need(p.bytes<=1048576,"small input "+k);
    need(r.status==="fulfilled","whole source read "+k);
    raw[k]=r.value;same(H.identity(r.value),pinIdentity(p),"whole source identity "+k);
    whole.push({role:k,...p});
  }
  const readerRaw=await read(I.reader,"new offline reader");
  const D=JSON.parse(raw.builder_derivation),before=raw.original_builder,after=raw.observing_builder;
  same(pinIdentity(D.after),pinIdentity(I.sources.observing_builder),"declared whole after");
  same(pinIdentity(D.original),pinIdentity(I.sources.original_builder),"declared whole before");
  need(D.exact_literal_edits.length===2,"only original helper insertion and observation call");
  let forward=before;
  for(let i=0;i<D.exact_literal_edits.length;i++) {
    const e=D.exact_literal_edits[i];
    one(forward,e.before,"unique forward literal "+i);
    forward=forward.replace(e.before,e.after);
    records.push({kind:"whole-literal",index:i,before:H.identity(e.before),after:H.identity(e.after)});
  }
  same(forward,after,"whole builder forward");
  let reverse=after;
  for(const e of D.exact_literal_edits.slice().reverse()) {
    one(reverse,e.after,"unique reverse whole literal");
    reverse=reverse.replace(e.after,e.before);
  }
  same(reverse,before,"whole builder inverse");
  need((before.match(/^ *def /gm)||[]).length===14&&(after.match(/^ *def /gm)||[]).length===17,"14 old/17 new definitions including nested functions");
  for(const row of D.complete_original_definitions_unchanged) {
    const b=defBody(before,row.name),a=defBody(after,row.name);
    same(a,b,"unchanged whole "+row.name);
    same(H.identity(b),row.identity,"original full function identity "+row.name);
    records.push({kind:"whole-original-definition",name:row.name,identity:row.identity,unchanged:true});
  }
  need(D.complete_original_definitions_unchanged.length===13,"all thirteen original non-main definitions");
  same(H.identity(defBody(before,"main")),D.only_changed_existing_definition.before,"whole main before");
  same(H.identity(defBody(after,"main")),D.only_changed_existing_definition.after,"whole main after");
  const helper=defBody(after,"observe_object_layout");
  same(H.identity(helper+"\n\n"),pinIdentity(D.new_helper),"complete new observer helper including its two separating newlines");
  const main=defBody(before,"main"),run=defBody(before,"main.run");
  const limitsRaw=/^LIMITS = (\{[\s\S]*?\})\nNAME = /m.exec(before);
  need(limitsRaw!==null,"complete original limits literal");
  same(JSON.parse(limitsRaw[1]),I.fixed_contract.limits,"all fourteen original limits");
  same(Object.keys(I.fixed_contract.limits).length,14,"fourteen-limit population");
  for(const [key,field] of [["COMPILER","compiler_sha256"],["LINKER","linker_sha256"]]) {
    const m=new RegExp('^'+key+' = "([0-9a-f]{64})"$','m').exec(before);
    need(m!==null,"fixed binary constant "+key);
    same(m[1],I.fixed_contract[field],"fixed binary hash "+key);
  }
  one(before,'INSPECTOR = "'+I.sources.stack_inspector.sha256+'"',"fixed inspector hash");
  const requestBlock='            request = b"HIACGS01" + struct.pack("<3Q", len(objects), 4, 0) + b"step"\n'+
    '            request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)\n'+
    '            require(len(request) <= LIMITS["link_bytes"], "native linker input limit exceeded")\n'+
    '            (out / "link.request.bin").write_bytes(request)\n'+
    '            report["status"] = "LINKING"\n'+
    '            image = run(linker, request, "link", out / "link.stdout")\n'+
    '            require(len(image) <= LIMITS["image_bytes"] and struct.unpack_from("<H", image, 16)[0] == 2,\n'+
    '                    "invalid or oversized executable")\n';
  one(before,requestBlock,"whole original request/link/image guard block");
  one(after,requestBlock,"same request/link/image guard block after observer");
  need(run.indexOf('process = subprocess.run')<run.indexOf('record.update(started=True, exit_code=')&&
    run.indexOf('record.update(started=True, exit_code=')<run.indexOf('require(process.returncode == 0 and not stderr'),"started recorded only after return before acceptance");
  one(run,'cwd=out, env={"PATH": ""}, timeout=120)',"unchanged native invocation environment and timeout");
  one(run,'require(process.returncode == 0 and not stderr, "native tool refused: " + label)',"original native return acceptance");
  one(run,'and struct.unpack_from("<H", stdout, 18)[0] == 62, "invalid x86-64 ELF: " + label)',"original ELF machine gate");
  need(after.indexOf('view = inspector.inspect(raw, obj)')<after.indexOf('= observe_object_layout(name, obj, view)')&&
    after.indexOf('= observe_object_layout(name, obj, view)')<after.indexOf('budget = inspector.longest(views)'),"observer placement after original inspector before original stack and link");
  one(after,'require(budget["maximum_path_bytes"] <= LIMITS["stack_path_bytes"], "native stack budget exceeded")',"original stack path limit");
  one(after,'report["stack"] = {k: v for k, v in budget.items() if k != "per_function_path_bytes"}',"original stack report saves only after stack gate");
  one(helper,'except Exception as error:',"observer local Exception branch");
  need(!helper.includes('except BaseException')&&!helper.includes("subprocess")&&!helper.includes("write_bytes("),"observer no tool/file mutation or BaseException interception");
  const inspector=raw.stack_inspector;
  for(const literal of ["assert count==9","assert raw[stack_at:stack_at+8]==b'HIASTK03'","assert n==len(functions)","assert actual==called","assert frame==declared_frame==(slots+2)*16+576","assert len(results)==len(edges),'source call graph cycle'","'maximum_path_bytes':maximum","'required_stack_bytes':maximum+4096"]) {
    one(inspector,literal,"fixed inspector original expression: "+literal);
  }
  for(const literal of [
    '"ELF_u64_fields_are_decimal_strings": True',
    '"linker_rejection_classified": False',
    '"native_image_size_inferred": False',
    '"sh_flags": str(section[2])',
    '"sh_offset": str(section[4])',
    '"sh_size": str(section[5])',
    '"header_words_u64": [str(value) for value in words]',
    '"whole_section_matches_inspector_extent": (',
    'canonical_bytes_from_observed_header=str(64 + 256 * mw[2])',
    'matrix_bytes = sw[2] * ((sw[2] + 7) // 8)',
    'expected_stack_bytes = 64 + 64 * sw[2] + ((matrix_bytes + 7) // 8) * 8',
    'canonical_row_width_matches=(sw[5] == (sw[2] + 7) // 8)'
  ]) one(helper,literal,"fixed observation expression: "+literal);
  const manifest=JSON.parse(raw.manifest);
  need(manifest.units.length===64&&manifest.runtime.functions===4396,"fixed current 4396/64 manifest");
  need(manifest.units.every(u=>!("expected_object_sha256" in u))&&!("expected_native_sha256" in manifest),"manifest does not supply native or object expected image hashes");
  same(I.fixed_contract.manifest,I.sources.manifest,"fixed manifest binding");
  same(I.fixed_contract.builder,I.sources.observing_builder,"fixed observing builder binding");
  same(I.fixed_contract.stack_inspector,I.sources.stack_inspector,"fixed inspector binding");
  same(I.fixed_contract.strict_json,I.sources.strict_json,"fixed strict parser binding");
  const C=JSON.parse(raw.original_contract),R=JSON.parse(raw.recovery_input),X=JSON.parse(raw.archive_index);
  same(C.linker,{bytes:450560,sha256:I.fixed_contract.linker_sha256},"original contract complete linker binary descriptor");
  same(R.toolchain.linker,{file:"stack-linker-session",bytes:450560,sha256:I.fixed_contract.linker_sha256},"recovery complete linker binary descriptor");
  need(X.files===5771&&X.manifest.bytes===2790265,"archive index is descriptor only");
  need(I.implementation_source_gap.archive_manifest_and_archive_parts_read===false,"large archive not inspected");
  const factory=Function(readerRaw+";return createFixedObjectLayoutDiagnostic")();
  need(typeof factory==="function","reader JavaScript syntax");
  const reader=factory(H,raw.strict_json,raw.manifest);
  need(typeof reader.readReport==="function","reader callable interface");
  same(reader.contract,I.fixed_contract,"reader fixed complete contract");
  need(I.actual_report===null,"actual readReport deliberately not called");
  for(const literal of [
    "BigInt(value)","unsafe_integer_lexemes:parsed.unsafe_integer_lexemes",
    "original_report_raw_rewritten:false",
    "request_bytes_independently_read:false",
    "object_bytes_independently_read:false",
    "section_payload_bytes_independently_read:false",
    "linker_implementation_source_available:false",
    "linker_internal_exit_cause_identified:false",
    "linked_image_size_inferred:false",
    "persisted_started_false_does_not_prove_process_was_never_invoked:true",
    "process_receipts_stdout_stderr_and_descendant_stop_independently_read:false"
  ]) need(readerRaw.includes(literal),"reader explicit limitation "+literal);
  need(!/\b(?:fetch|XMLHttpRequest|require|process|Buffer|atob)\s*\(/.test(readerRaw),"reader has no network/file/process invocation");
  const sourceFacts=[
    {id:"object-limit",owner:"original main",condition:'len(obj) <= LIMITS["object_bytes"] and ELF e_type == 1',limit:1048576,
     observation_fields:["units[].object_bytes","units[].object_layout_observation.object","header.e_type","header.e_machine"],
     meaning:"Object size and header are reported after compiler return and original inspector success; whole object bytes still require independent evidence.",
     linker_internal_condition_proven:false},
    {id:"fixed-stack",owner:"fixed inspector plus original main",condition:"maximum_path_bytes <= 8384512; reserve 4096",limit:8384512,
     observation_fields:["build.stack","canonical_stack","fixed_stack_inspector.function_count","fixed_stack_inspector.row_bytes"],
     meaning:"Runtime path-stack budget and .hia.stack storage size are distinct. The observer does not retain the complete machine/source call graph for recomputation.",
     linker_internal_condition_proven:false},
    {id:"request-size",owner:"original main before invoking linker",condition:"len(request) <= 33554432",limit:33554432,
     observation_fields:["units[].object_bytes","processes[name=link].input_bytes"],
     exact_request_formula:"36 + 8*N + sum(object_bytes)",fixed_64_object_overhead_bytes:548,
     meaning:"Only a complete 64-object report supports the report-derived request length; actual request bytes and hash must be separately retained.",
     linker_internal_condition_proven:false},
    {id:"tool-return",owner:"original main.run",condition:"process.returncode == 0 and stderr is empty",
     observation_fields:["processes[name=link].exit_code","stdout_bytes","stderr_bytes","stdout_sha256","stderr_sha256","stdout_EOF","stderr_EOF"],
     meaning:"A nonzero native exit reaches this wrapper refusal before any image-size postcondition. Streams and complete process stopping are not proven by the report alone.",
     linker_internal_condition_proven:false},
    {id:"ELF-return-header",owner:"original main.run after zero exit and empty stderr",condition:"stdout length >=64, ELF64 LE prefix, x86-64 machine62",
     observation_fields:["processes[name=link].stdout_bytes","original error"],
     meaning:"Returned image bytes are needed to independently re-evaluate the header; object headers are not executable headers.",
     linker_internal_condition_proven:false},
    {id:"image-limit",owner:"original main after successful native return",condition:'len(image) <= 16777216 and e_type == 2',limit:16777216,
     observation_fields:["native_bytes when present","processes[name=link].stdout_bytes","original error"],
     meaning:"This Python postcondition cannot itself cause the native linker process to return exit2. It does not establish the linker's internal size rule.",
     linker_internal_condition_proven:false},
    {id:"allocated-sections",owner:"new observer only",condition:"No original link acceptance condition established from these added records",
     observation_fields:["section_headers","allocated_sections","sh_flags","sh_size","sh_addralign","NOBITS","file_payload_sha256"],
     meaning:"Exact sums of reported section sizes may be computed, but placement, alignment policy, discarded sections and final executable size remain unknown.",
     linker_internal_condition_proven:false},
    {id:"canonical-metadata",owner:"new observer only",condition:"Recorded formula/agreement booleans, not asserted native rejection predicates",
     observation_fields:["canonical_metadata.canonical_length_matches","canonical_stack.canonical_length_matches","canonical_stack.canonical_row_width_matches"],
     meaning:"False agreement values are preserved as diagnostic observations, not silently converted into a linker-cause classification.",
     linker_internal_condition_proven:false},
    {id:"symbols-relocations",owner:"section headers only",condition:"No relocation entries or complete symbol entries in this observation format",
     observation_fields:["sh_type","sh_link","sh_info","sh_size","sh_entsize"],
     meaning:"Section descriptors do not identify a failing relocation, undefined symbol, duplicate symbol, or internal symbol-capacity branch.",
     linker_internal_condition_proven:false},
    {id:"persisted-start",owner:"original main.run save order",condition:"started is written false before subprocess.run and true only after return/timeout",
     observation_fields:["processes[].started","exit_code","timed_out","stdout_EOF","stderr_EOF"],
     meaning:"A final observed snapshot with started=false is not proof that the operating-system process was never invoked.",
     linker_internal_condition_proven:false}
  ];
  return {
    schema:"heptatorch.fixed-object-layout.source-interface-review.v1",
    status:"PASS_FINITE_SOURCE_RELATION_REVIEW_ACTUAL_DIAGNOSTIC_PENDING",
    checks,whole_files:whole.length,whole_bytes:whole.reduce((n,p)=>n+p.bytes,0),
    input:options.input,whole_sources:whole,whole_literal_and_definition_checks:records,
    source_field_mapping:sourceFacts,
    original_limits:I.fixed_contract.limits,
    original_invocation:{timeout_seconds:120,environment:{PATH:""},object_order:"manifest order",objects:64,entry:"step"},
    native_linker_source_gap:I.implementation_source_gap,
    diagnostic_API:I.future_report_contract.API,
    validation:{
      original_and_observing_builder_whole_inverse:true,thirteen_original_non_main_definitions_unchanged:true,
      hosted_reader_factory_constructed_with_fixed_manifest_and_parser:true,
      actual_report_reader_invocations:0,
      fake_or_synthetic_report_fixtures:0,
      original_64_objects_read:0,large_SOURCE_or_common_reads:0,
      compiler_linker_Python_or_native_execution:false,
      Actions_log_or_artifact_requests:false,
      refs_written:false,original_limits_or_workflow_modified:false
    },
    authorship:{
      current_role:"Author of this offline diagnostic reader and source mapping.",
      earlier_role:"Finite source/interface peer for observing builder adapters and workflow; related gzip emission donor author.",
      independent_linker_implementation_audit:false
    },
    boundary:"SOURCE-only. The exact linker's implementation is not available in the inspected small metadata. No exit2 cause or linked-image byte count is inferred; actual report and origin/stop/stream evidence remain pending."
  };
}
