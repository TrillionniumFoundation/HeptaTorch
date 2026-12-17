function createGuardedBinaryDiagnosticsHost(identity, codec, strictJsonRaw) {
  "use strict";
  const MiB = 1048576;
  same(identity(strictJsonRaw),{"bytes":2852,"sha256":"92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"},"whole dedicated strict JSON factory");
  const parseJSON = new Function(strictJsonRaw)();
  const CONTRACT_ID = {"bytes":20488,"sha256":"c27ffe54e5d2ffde937dd915e03dcd209039c0b05090b0a1e1c9f67cae7f5fbc"};
  function need(value, message) {
    if (!value) throw new Error(message);
  }
  function integer(value, minimum, maximum, label) {
    need(Number.isSafeInteger(value) && value >= minimum && value <= maximum, label);
    return value;
  }
  function fact(value, maximum = 64 * MiB) {
    need(value && typeof value === "object" && !Array.isArray(value)
      && Object.keys(value).sort().join(",") === "bytes,sha256", "exact byte identity fields");
    integer(value.bytes, 0, maximum, "bounded exact byte count");
    need(typeof value.sha256 === "string" && /^[0-9a-f]{64}$/.test(value.sha256),
      "complete lowercase SHA256");
    return value;
  }
  function same(left, right, label) {
    fact(left, 8192 * MiB);
    fact(right, 8192 * MiB);
    need(left.bytes === right.bytes && left.sha256 === right.sha256, label);
  }
  function relative(path) {
    need(typeof path === "string" && path.length > 0 && !path.startsWith("/")
      && !path.includes("\\") && !path.includes("\0")
      && path.split("/").every(part => part !== "" && part !== "." && part !== ".."),
      "exact ordinary relative complete payload path");
    return path;
  }
  function records(log) {
    need(typeof log === "string", "complete original job log string");
    const result = [];
    const lines = log.replace(/^\uFEFF/, "").split("\n");
    for (let index = 0; index < lines.length; index++) {
      const raw = lines[index].replace(/^[0-9]{4}-[0-9]{2}-[0-9]{2}T\S+Z /, "");
      if (!raw.startsWith("{")) continue;
      const parsed = parseJSON(raw);
      need(parsed && parsed.stats.complete_parse && parsed.stats.duplicate_keys_rejected,
        "strict whole original JSON log record");
      const value = parsed.value;
      need(value && typeof value === "object" && !Array.isArray(value),
        "whole original log object");
      result.push({line: index + 1, value});
    }
    return result;
  }
  function unique(rows, status) {
    const found = rows.filter(row => row.value.status === status);
    need(found.length === 1, "one whole original " + status + " record");
    return found[0];
  }
  function equal(left,right) {
    if(left===right)return true;
    if(left===null||right===null||typeof left!=="object"||typeof right!=="object"
      ||Array.isArray(left)!==Array.isArray(right))return false;
    const a=Object.keys(left).sort(),b=Object.keys(right).sort();
    return a.length===b.length&&a.every((key,index)=>key===b[index]&&equal(left[key],right[key]));
  }
  function decodeChunks(rows, member, role, expected, format) {
    fact(expected);
    need(format && [16384, 65536].includes(format.chunkCharacters)
      && typeof format.chunkMetadata === "boolean", "exact original producer chunk format");
    const partMember = /^payload-bytes\.bin\.part-\d{3}$/.test(member);
    need(["complete-original-binary-join-diagnostics.json","complete-selection-before-packing.json"].includes(member), "one entire fixed original pre-budget diagnostic or census");
    const fields = ["status", "original_member", "role", "complete_identity", "compressed_identity",
      "encoding", "chunk_index", "chunk_count", "text_offset", "encoded"];
    if (format.chunkMetadata) fields.push("chunk_text_sha256", "complete_zlib_EOF_and_byte_roundtrip");
    if (partMember) fields.push("whole_payload_identity", "manifest_identity", "part_index",
      "part_count", "part_offset", "part_identity", "bundle_index", "bundle_count",
      "bundle_member", "bundle_identity", "bundle_part_index", "bundle_offset");
    const exactFields = fields.sort().join(",");
    const chunks = rows.filter(row => row.value.status === "COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"
      && row.value.original_member === member);
    need(chunks.length > 0, "all original compressed byte chunks are present");
    const first = chunks[0].value;
    integer(first.chunk_count, 1, 65536, "bounded original chunk count");
    need(chunks.length === first.chunk_count, "complete chunk census");
    fact(first.compressed_identity, 128 * MiB);
    need(first.compressed_identity.bytes >= 6, "complete zlib wrapper");
    const totalCharacters = 4 * Math.ceil(first.compressed_identity.bytes / 3);
    need(first.chunk_count === Math.ceil(totalCharacters / format.chunkCharacters),
      "exact original producer chunk-size population");
    let encoded = "";
    for (let index = 0; index < chunks.length; index++) {
      const row = chunks[index].value;
      need(Object.keys(row).sort().join(",") === exactFields,
        "every original chunk field retained exactly");
      need(row.chunk_index === index && row.chunk_count === chunks.length
        && row.text_offset === encoded.length && row.original_member === member
        && row.role === role && row.encoding === "base64-zlib",
        "exact original chunk order, contiguous offsets, role and member");
      same(row.complete_identity, expected, "whole raw identity in every chunk");
      same(row.compressed_identity, first.compressed_identity,
        "one complete compressed identity across all chunks");
      need(typeof row.encoded === "string"
        && row.encoded.length === Math.min(format.chunkCharacters, totalCharacters - encoded.length)
        && row.encoded.length > 0, "exact complete original producer chunk interval");
      if (format.chunkMetadata) {
        need(row.chunk_text_sha256 === identity(row.encoded).sha256
          && row.complete_zlib_EOF_and_byte_roundtrip === true,
          "whole original chunk text SHA256 and actual producer roundtrip predicate");
      }
      encoded += row.encoded;
      need(encoded.length <= 4 * Math.ceil(first.compressed_identity.bytes / 3),
        "no encoded bytes beyond the whole declared compressed member");
    }
    need(encoded.length === 4 * Math.ceil(first.compressed_identity.bytes / 3),
      "complete encoded compressed extent");
    const compressed = codec.decodeBase64(encoded);
    same(identity(compressed), first.compressed_identity, "whole compressed SHA256 and extent");
    const bytes = codec.inflateZlib(compressed, expected.bytes);
    same(identity(bytes), expected, "whole uncompressed SHA256 and extent");
    return {bytes, chunks, proof: {member, role, complete_identity: expected,
      compressed_identity: first.compressed_identity, chunks: chunks.length,
      original_chunk_characters: format.chunkCharacters,
      producer_chunk_text_hash_and_roundtrip_fields_present: format.chunkMetadata,
      complete_original_chunk_fields_verified: true,
      complete_base64_and_deflate_extent_verified: true, Adler32_verified: true,
      whole_compressed_and_raw_SHA256_verified: true}};
  }
  function parsed(raw,label) {
    need(typeof raw==="string",label+" complete raw text");
    const result=parseJSON(raw);
    need(result&&result.stats.complete_parse&&result.stats.duplicate_keys_rejected
      &&result.stats.exact_nonfinite_number_tokens===0,label+" complete lossless finite JSON");
    return result;
  }
  function contract(raw) {
    same(identity(raw),CONTRACT_ID,"entire fixed dedicated host contract");
    const c=parsed(raw,"contract").value;
    need(c.schema==="heptatorch.guarded2487.binary-diagnostics-host.contract.v1"
      &&c.repository==="TrillionniumFoundation/HeptaTorch","one exact receiving contract");
    return c;
  }
  function sourceInputs(values,c) {
    need(values&&typeof values==="object"&&!Array.isArray(values)
      &&equal(Object.keys(values).sort(),Object.keys(c.source_pins).sort()),
      "all eighteen actual immutable receiving source files");
    const result={};
    for(const [path,expected]of Object.entries(c.source_pins)) {
      relative(path);
      need(typeof values[path]==="string","complete original source body "+path);
      same(identity(values[path]),expected,"whole immutable source at receiving head "+path);
      result[path]=identity(values[path]);
    }
    const workflow=parsed(values[c.receiving_workflow],"actual workflow").value;
    need(equal(workflow.jobs.prepare.steps.map(step=>step.name),c.workflow_steps)
      &&workflow.jobs.prepare.name===c.receiving_job_name
      &&workflow.jobs.prepare["timeout-minutes"]===30,
      "actual whole pinned preparation workflow and all six source steps");
    return result;
  }
  function jobsPages(raws,c) {
    need(Array.isArray(raws)&&raws.length>0,"all original attempt-specific jobs pages");
    const pages=raws.map((raw,index)=>parsed(raw,"jobs page "+(index+1)).value),total=pages[0].total_count;
    integer(total,1,c.maximum_jobs,"complete bounded original jobs total");
    need(raws.length===Math.ceil(total/c.api_page_size),"all attempt-specific jobs pages through EOF");
    const jobs=[],seen=new Set();
    for(let index=0;index<pages.length;index++) {
      const page=pages[index],count=Math.min(c.api_page_size,total-index*c.api_page_size);
      need(page.total_count===total&&Array.isArray(page.jobs)&&page.jobs.length===count,
        "exact original per-page jobs population");
      for(const job of page.jobs) {
        integer(job.id,1,Number.MAX_SAFE_INTEGER,"whole actual job id");
        need(!seen.has(job.id)&&job.run_id===c.receiving_run
          &&job.run_attempt===c.receiving_attempt&&job.head_sha===c.receiving_head,
          "unique actual jobs from one immutable original attempt");
        seen.add(job.id);jobs.push(job);
      }
    }
    need(jobs.length===total,"complete original jobs count");
    return {pages,jobs};
  }
  function metadata(runRaw,jobsRaw,c) {
    const run=parsed(runRaw,"official run").value,{pages,jobs}=jobsPages(jobsRaw,c);
    need(run.id===c.receiving_run&&run.run_attempt===c.receiving_attempt
      &&run.head_sha===c.receiving_head&&run.path===c.receiving_workflow
      &&run.workflow_id===c.receiving_workflow_id&&run.event===c.receiving_event
      &&run.repository?.full_name===c.repository,
      "official immutable receiving repository, run, attempt, head and workflow");
    const found=jobs.filter(job=>job.id===c.receiving_job);
    need(found.length===1,"one exact complete receiving job");
    const job=found[0];
    need(job.name===c.receiving_job_name&&run.status==="completed"&&run.conclusion==="failure"
      &&job.status==="completed"&&job.conclusion==="failure",
      "actual completed preparation failure is retained, never promoted to success");
    need(Array.isArray(job.steps)&&job.steps.length>=c.workflow_steps.length
      &&job.steps.length<=c.workflow_steps.length+3,"entire original workflow and bookkeeping step population");
    const observed=[],names=new Set(),allowed=new Set(c.workflow_steps.concat([
      "Set up job","Post "+c.workflow_steps[0],"Complete job"]));
    for(let index=0;index<job.steps.length;index++) {
      const step=job.steps[index];
      need(Number.isSafeInteger(step.number)&&step.number>0
        &&(index===0||step.number>job.steps[index-1].number)
        &&typeof step.name==="string"&&!names.has(step.name)
        &&allowed.has(step.name)&&step.status==="completed"
        &&["success","failure","skipped"].includes(step.conclusion),
        "every complete actual step, order and explicit terminal result");
      names.add(step.name);observed.push(step.name);
    }
    need(equal(observed.filter(name=>c.workflow_steps.includes(name)),c.workflow_steps),
      "all six immutable source workflow steps remain in original order");
    const source=job.steps.find(step=>step.name===c.source_step);
    const capture=job.steps.find(step=>step.name===c.capture_step);
    need(source&&source.conclusion==="success"&&capture&&capture.conclusion==="failure"
      &&source.number<capture.number,"the exact actual source gate passed before the failed capture step");
    need(job.steps.find(step=>step.name===c.workflow_steps[0]).conclusion==="success",
      "complete actual immutable-source checkout succeeded");
    return {run,job,jobs,pages,proof:{run:run.id,attempt:run.run_attempt,head:run.head_sha,
      workflow:run.path,workflow_id:run.workflow_id,job:job.id,name:job.name,
      actual_run_status:run.status,actual_run_conclusion:run.conclusion,
      actual_job_status:job.status,actual_job_conclusion:job.conclusion,
      complete_steps:job.steps,complete_jobs:jobs.length,
      raw_run_identity:identity(runRaw),raw_jobs_pages:jobsRaw.map(identity),
      source_gate_conclusion:source.conclusion,capture_step_conclusion:capture.conclusion}};
  }
  function decodeMember(logRaw,contractRaw,kind) {
    const c=contract(contractRaw);
    need(kind==="diagnostic"||kind==="census","one explicitly bound original report member");
    need(typeof logRaw==="string"&&identity(logRaw).bytes>0
      &&identity(logRaw).bytes<=c.maximum_log_bytes,"complete bounded original job log");
    const rows=records(logRaw),member=c[kind+"_member"],role=c[kind+"_role"];
    const gate=unique(rows,c.source_gate.status);
    need(equal(gate.value,c.source_gate),"entire exact actual sixteen-pin source gate receipt");
    const chunks=rows.filter(row=>row.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"
      &&row.value.original_member===member);
    need(chunks.length>0,"all complete original "+kind+" chunks exist");
    fact(chunks[0].value.complete_identity,c.maximum_raw_diagnostic_bytes);
    const decoded=decodeChunks(rows,member,role,chunks[0].value.complete_identity,
      {chunkCharacters:c.original_chunk_characters,chunkMetadata:c.original_chunk_metadata});
    const raw=codec.ascii(decoded.bytes);
    same(identity(raw),chunks[0].value.complete_identity,"entire raw report string preserves every original ASCII byte");
    need(gate.line<chunks[0].line,"actual complete source gate precedes every original report byte");
    return {raw,identity:identity(raw),rows,proof:decoded.proof,gate:gate.value,
      first_line:chunks[0].line,last_line:chunks[chunks.length-1].line};
  }
  function receive(args) {
    const c=contract(args.contractRaw),sources=sourceInputs(args.sources,c);
    const before=metadata(args.runBeforeRaw,args.jobsBeforeRaw,c);
    const diagnostic=decodeMember(args.logRaw,args.contractRaw,"diagnostic");
    const census=decodeMember(args.logRaw,args.contractRaw,"census");
    const after=metadata(args.runAfterRaw,args.jobsAfterRaw,c);
    need(equal(before.run,after.run)&&equal(before.jobs,after.jobs),
      "all complete original run and jobs metadata remain unchanged across whole log reception");
    const allowed=new Set([c.diagnostic_member,c.census_member]),seen=new Set();
    for(const row of diagnostic.rows)if(row.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK") {
      need(allowed.has(row.value.original_member),"no unbound extra binary stream in the complete failed preparation log");
      seen.add(row.value.original_member);
    }
    need(seen.size===2,"exactly the two complete original pre-budget report streams");
    const parsedDiagnostic=parsed(diagnostic.raw,"complete original diagnostic"),d=parsedDiagnostic.value;
    need(d.schema===c.diagnostic_schema&&d.original_source_run===c.original_run
      &&d.original_source_job===c.original_job&&d.original_run_conclusion==="failure"
      &&d.original_job_conclusion==="failure"&&d.original_join_compared_files===c.original_compared_files
      &&d.complete_manifest_members===c.original_manifest_members
      &&d.complete_selected_files===c.diagnostic_selected_files,
      "complete raw original diagnostic binds the unchanged failed join and138 comparison");
    for(const name of ["parse_projection_replaces_raw_reports","observation_mismatches_reclassify_original_failure",
      "other_image_qualification_transferred","full_native_or_pure_numerical_population_replayed",
      "original_failure_reclassified","archived_source_executed","native_or_Torch_executed","application_qualified"])
      need(d[name]===false,"original diagnostic scope remains false: "+name);
    need(d.complete_raw_reports_are_exported_in_full===true
      &&equal(Object.keys(d.raw_complete_report_observations).sort(),c.original_report_paths.slice().sort())
      &&equal(Object.keys(d.complete_family_observations).sort(),["i64","int32"]),
      "all original eight raw report observations and both original dtype observations retained");
    const parsedCensus=parsed(census.raw,"whole original census"),v=parsedCensus.value;
    need(equal(v,c.original_prepack_census),"all original32 whole-file identities and every prepack census field");
    same(census.identity,c.original_prepack_census_identity,"same complete actual original prepack census bytes");
    need(v.schema===c.census_schema&&v.total_files===c.all_selected_file_count
      &&v.total_bytes===c.all_selected_file_bytes&&v.maximum_payload_bytes===c.maximum_original_payload_bytes
      &&v.fits_declared_payload_budget===false&&v.fits_declared_file_population===true
      &&v.packing_started===false&&v.successful_preparation_claimed===false,
      "actual735486145-byte selection exceeds unchanged192MiB; full payload reception remains incomplete");
    const selected={};
    for(const row of v.complete_files)if(row.path.startsWith("original-files/"))
      selected[row.path.slice("original-files/".length)]=row.identity;
    need(equal(selected,d.complete_selected_file_identities)
      &&Object.keys(selected).length===c.diagnostic_selected_files,
      "all29 original report/source identities agree between full raw diagnostic and census");
    const summaries=diagnostic.rows.filter(row=>row.value.schema===
      "heptatorch.guarded2487.original-join-diagnostic-observation-summary.v1");
    need(summaries.length===1,"one entire original diagnostic summary");
    const summary=summaries[0],s=summary.value,projection={};
    const fields=["original_selected_parent_source","parent_candidate_declared_source",
      "current_candidate_declared_original_source","original_compared_files",
      "failed_original_admission_field_observations"];
    for(const [dtype,row]of Object.entries(d.complete_family_observations)) {
      need(row.original_compared_files===138&&row.unchanged_original_expected_compared_files===138
        &&row.original_join_failure_reclassified===false&&row.join_qualified===false,
        "all original comparison counts and failure observations are preserved");
      projection[dtype]=Object.fromEntries(fields.map(key=>[key,row[key]]));
    }
    need(s.original_run===c.original_run&&s.original_job===c.original_job
      &&s.original_failure_unchanged===true&&s.transport_preparation_complete===false
      &&s.archived_source_executed===false&&s.native_or_Torch_executed===false
      &&equal(s.families,projection),"full original summary equals its complete raw diagnostic fields");
    same(s.complete_diagnostic_report,diagnostic.identity,"exact entire original summary-to-raw binding");
    need(diagnostic.last_line<summary.line&&summary.line<census.first_line,
      "complete raw diagnostic precedes its original summary and full prepack census");
    const lines=args.logRaw.replace(/^\uFEFF/,"").split("\n");
    const failures=[];
    for(let index=0;index<lines.length;index++) {
      const text=lines[index].replace(/^[0-9]{4}-[0-9]{2}-[0-9]{2}T\S+Z /,"").replace(/\r$/,"");
      if(text===c.expected_failure_line)failures.push(index+1);
    }
    need(failures.length===1&&failures[0]>census.last_line,
      "the actual unchanged192MiB rejection follows every complete diagnostic and census byte");
    const samePrevious=diagnostic.identity.bytes===c.previous_actual_diagnostic.bytes
      &&diagnostic.identity.sha256===c.previous_actual_diagnostic.sha256;
    return {diagnosticRaw:diagnostic.raw,censusRaw:census.raw,proof:{
      schema:"heptatorch.guarded2487.binary-diagnostics-host.complete-reception.v1",
      status:"PASS_COMPLETE_ORIGINAL_DIAGNOSTIC_BYTES_FROM_FAILED_PREPARATION",
      official_before:before.proof,official_after:after.proof,complete_log:identity(args.logRaw),
      complete_receiving_sources:sources,source_gate:diagnostic.gate,
      complete_original_diagnostic:diagnostic.identity,diagnostic_decoding:diagnostic.proof,
      complete_original_census:census.identity,census_decoding:census.proof,
      previous_actual_diagnostic:c.previous_actual_diagnostic,
      current_raw_equals_previous_actual_diagnostic:samePrevious,
      identity_change_is_preserved_not_rewritten:!samePrevious,
      original_raw_JSON_never_reencoded:true,complete_lossless_parse:parsedDiagnostic.stats,
      complete_original_summary:s,actual_budget_rejection_log_line:failures[0],
      original_run_conclusion:"failure",original_job_conclusion:"failure",
      receiving_run_conclusion:"failure",receiving_job_conclusion:"failure",
      original_compared_files:138,all_selected_file_count:c.all_selected_file_count,
      all_selected_file_bytes:c.all_selected_file_bytes,unchanged_receiving_payload_limit:c.maximum_original_payload_bytes,
      transport_preparation_complete:false,whole_selected_payload_bytes_received:false,
      original_ZIP_or_TAR_downloaded_by_host:false,raw_original_eight_reports_received_by_host:false,
      native_or_Torch_executed:false,original_failure_reclassified:false,
      receiving_failure_reclassified:false,application_qualified:false,public_qualification:"HOLD"}};
  }
  return Object.freeze({receive,decodeMember,metadata,contract,records});
}
