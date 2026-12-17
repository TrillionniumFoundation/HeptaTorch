function createBoundedBundleReceiver(identity, codec, parseJSON, streamingSHA256) {
  "use strict";
  const MiB = 1048576;
  const profiles = Object.freeze(Object.fromEntries(Object.entries({
  "originalLogsV1": {
    "name": "originalLogsV1",
    "workflow": ".github/workflows/hia-complete-original-job-log-parts.yml",
    "prepareJob": "complete-original-log-preparation",
    "partPrefix": "complete-original-log-part-",
    "artifactPreparePrefix": "complete-original-log-manifest-",
    "artifactPartPrefix": "complete-original-log-part-",
    "pinStatus": "PASS_COMPLETE_ORIGINAL_LOG_PART_SOURCES_AND_WHOLE_INVERSES",
    "pinCountField": "complete_files",
    "pinCount": 18,
    "manifestRole": "complete-original-failed-log-parts-manifest",
    "manifestStatus": "COMPLETE_ORIGINAL_FAILED_LOG_PARTS_MANIFEST",
    "manifestIdentityKey": "manifest_identity",
    "preparationStatus": "PASS_COMPLETE_FAILED_CAPTURE_ZIP_AND_ALL_ORIGINAL_LOG_BYTES",
    "manifestSchema": "heptatorch.complete-original-job-logs.parts-manifest.v1",
    "partStatus": "PASS_COMPLETE_CAPTURE_PREPARATION_AND_ORIGINAL_LOG_PART",
    "partRole": "complete-original-failed-job-log-byte-interval",
    "finalInventory": false,
    "prepack": false,
    "contractIdentity": {
      "bytes": 24652,
      "sha256": "3f00255bfd437e84e844debb3ed80bb4ee38c788c170f08c9ecd30123d80eee8"
    },
    "chunkCharacters": 16384,
    "chunkMetadata": true
  }
}).map(([key,value]) => [key,Object.freeze({...value,contractIdentity:Object.freeze({...value.contractIdentity})})])));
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
  function profile(name) {
    need(Object.hasOwn(profiles, name), "one explicit original receiving profile");
    return profiles[name];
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
    const lines = log.replace(/^\uFEFF(?=[0-9]{4}-[0-9]{2}-[0-9]{2}T\S+Z )/gm, "").split("\n");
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
  function success(run, job, binding, selected, phase, index) {
    need(run && job && binding, "official complete run and job metadata");
    integer(binding.run, 1, Number.MAX_SAFE_INTEGER, "run id");
    integer(binding.attempt, 1, Number.MAX_SAFE_INTEGER, "run attempt");
    integer(job.id, 1, Number.MAX_SAFE_INTEGER, "actual job id");
    need(typeof binding.head === "string" && /^[0-9a-f]{40}$/.test(binding.head),
      "immutable receiving commit");
    need(run.id === binding.run && run.run_attempt === binding.attempt
      && run.head_sha === binding.head && run.path === selected.workflow,
      "exact official receiving run, attempt, immutable head and workflow");
    need(job.run_id === binding.run && job.status === "completed" && job.conclusion === "success",
      "the actual receiving job completed successfully");
    need(job.head_sha === binding.head, "actual full job head");
    need(job.run_attempt === binding.attempt, "actual full job attempt");
    if (binding.job !== undefined) need(job.id === binding.job, "exact selected receiving job id");
    const name = phase === "prepare" ? selected.prepareJob : selected.partPrefix + index;
    need(job.name === name, "exact complete preparation or part job name");
    return {run: run.id, attempt: run.run_attempt, head: run.head_sha, workflow: run.path,
      job: job.id, name: job.name, conclusion: job.conclusion,
      overall_run_status: run.status, overall_run_conclusion: run.conclusion,
      actual_job_head_field_present: job.head_sha !== undefined,
      actual_job_attempt_field_present: job.run_attempt !== undefined};
  }
  function upload(rows, artifact, binding, selected, phase, index) {
    const final = unique(rows, "COMPLETE_REPORT_PART_EVIDENCE_UPLOAD_FINALIZED").value;
    integer(final.artifact_id, 1, Number.MAX_SAFE_INTEGER, "actual finalized artifact id");
    need(typeof final.sha256 === "string" && /^[0-9a-f]{64}$/.test(final.sha256)
      && final.original_failure_reclassified === false, "actual artifact finalization scope");
    need(artifact && artifact.id === final.artifact_id && artifact.expired === false
      && artifact.digest === "sha256:" + final.sha256,
      "official whole finalized artifact identity");
    integer(artifact.size_in_bytes, 1, 512 * MiB, "bounded official prepared/part ZIP extent");
    const prefix = phase === "prepare" ? selected.artifactPreparePrefix
      : selected.artifactPartPrefix + index + "-";
    const name = prefix + binding.run + "-" + binding.attempt;
    need(artifact.name === name || artifact.name === name + "-retry",
      "exact receiving artifact name and attempt");
    need(artifact.workflow_run, "complete official artifact workflow-run metadata");
    {
      need(artifact.workflow_run.id === binding.run
        && artifact.workflow_run.head_sha === binding.head, "actual artifact run/head");
    }
    return {id: artifact.id, name: artifact.name,
      ZIP: {bytes: artifact.size_in_bytes, sha256: final.sha256},
      official_workflow_run_field_present: artifact.workflow_run !== undefined};
  }
  function decodeChunks(rows, member, role, expected, format) {
    fact(expected);
    need(format && [16384, 65536].includes(format.chunkCharacters)
      && typeof format.chunkMetadata === "boolean", "exact original producer chunk format");
    const partMember = /^payload-bytes\.bin\.part-\d{3}$/.test(member);
    need(["payload-plan.json","complete-selection-before-packing.json","complete-prepared-inventory-before-matrix.json"].includes(member) || partMember, "one entire declared report or original payload part");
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
  function equal(left,right) {
    if(left===right)return true;
    if(left===null||right===null||typeof left!=="object"||typeof right!=="object"
      ||Array.isArray(left)!==Array.isArray(right))return false;
    const a=Object.keys(left).sort(),b=Object.keys(right).sort();
    return a.length===b.length&&a.every((key,index)=>key===b[index]&&equal(left[key],right[key]));
  }
  function contract(raw,selected) {
    need(typeof raw==="string","whole immutable receiver contract text");
    same(identity(raw),selected.contractIdentity,"exact reviewed complete receiver contract");
    const parsed=parseJSON(raw);
    need(parsed.stats.complete_parse&&parsed.stats.duplicate_keys_rejected,"strict complete receiver contract");
    const c=parsed.value;
    need(c.repository==="TrillionniumFoundation/HeptaTorch"&&c.prepared_workflow===selected.workflow
      &&c.prepared_job===selected.prepareJob&&c.part_bytes===MiB&&c.max_report_bytes===64*MiB
      &&c.maximum_parts_per_bundle===64&&c.maximum_parts===64*c.maximum_bundles
      &&c.maximum_bundles===1,"exact reviewed partition and workflow contract");
    return c;
  }
  function scope(value,selected,kind) {
    need(selected.name==="originalLogsV1"&&value&&value.native_or_Torch_executed===false,
      "receipt remains the declared complete original-log byte transport");
    need(value.original_failure_reclassified===false,"both original failures and the capture failure are unchanged");
    if(kind==="manifest")need(value.failed_poststate_inferred===false,"no inferred failed poststate");
  }
  function binaryPopulation(rows,members) {
    const allowed=new Set(members),seen=new Set();
    for(const row of rows)if(row.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK") {
      need(allowed.has(row.value.original_member),"no undeclared binary member in the complete job log");
      seen.add(row.value.original_member);
    }
    need(seen.size===allowed.size&&members.every(name=>seen.has(name)),"complete declared binary-member population");
  }
  function validatePopulation(value,selected,c,files,roles) {
    need(selected.name==="originalLogsV1","one declared whole original log population");
    const p=value.expected_complete_population,s=value.whole_original_failure_scope;
    const paths=c.original_members.map(name=>"original-artifact/"+name);
    need(p&&p.files===17&&files.length===17&&p.bytes===value.complete_payload.identity.bytes
      &&equal(paths,files.map(row=>row.path))&&equal(p.complete_paths,paths)
      &&equal(p.roles,roles)&&equal(roles,{"complete-original-capture-source":6,
        "complete-original-failed-job-log-manifest":1,"complete-original-before-after-API":8,
        "complete-original-failed-job-log":2})&&p.selected_file_bytes_omitted===false
      &&p.selected_files_summarized===false&&p.original_failure_reclassified===false,
      "every complete original17-file capture byte remains in one exact ordered population");
    const byName=new Map(files.map(row=>[row.path,row]));
    for(const [path,expected]of Object.entries(c.complete_capture_source_pins)){
      const row=byName.get("original-artifact/complete-current-sources/"+relative(path));
      need(row&&row.role==="complete-original-capture-source","all six entire original captured sources");
      same(row.identity,expected,"whole fixed original captured source");
    }
    const manifestFile=byName.get("original-artifact/"+c.original_manifest.path);
    need(manifestFile&&manifestFile.role==="complete-original-failed-job-log-manifest",
      "entire actual original manifest is retained as its own original file");
    same(manifestFile.identity,{bytes:c.original_manifest.bytes,sha256:c.original_manifest.sha256},
      "whole actual58737-byte original manifest");
    need(equal(value.complete_original_capture_manifest,c.original_manifest),"fixed full original manifest declaration");
    need(s&&s.original_capture_run===c.source_run&&s.original_capture_job===c.source_job
      &&s.original_capture_head===c.source_head&&s.original_capture_remains==="failure"
      &&s.complete_original_members===17&&s.complete_original_sources===6&&s.complete_original_API_files===8
      &&s.complete_original_logs===2&&s.complete_original_log_bytes===c.original_log_bytes
      &&s.complete_original_recorded_encoded_characters===c.original_encoded_characters
      &&s.original_encoded_stdout_limit===c.maximum_encoded_stdout_characters
      &&s.original_encoded_stdout_bound_was_exceeded===true&&s.all_original_raw_files_retained===true
      &&s.source_full_ZIP_and_every_member_CRC_read===true,"the actual capture transport failure remains explicit");
    same(s.original_ZIP,c.zip,"whole original failed capture ZIP");
    same(s.complete_original_manifest,manifestFile.identity,"entire original manifest and full failure scope");
    need(s.complete_original_metadata&&equal(Object.keys(s.complete_original_metadata).sort(),
      c.original_capture_contract_data.targets.map(row=>row.name).sort()),"both complete original metadata populations");
    let logs=0;
    for(const target of c.original_capture_contract_data.targets){
      const m=s.complete_original_metadata[target.name],name=target.name+"/original-job.log";
      need(m&&m.complete_before_run&&m.complete_before_job&&m.complete_after_run&&m.complete_after_job,
        "both whole before and after original API objects are retained");
      const log=byName.get("original-artifact/"+name);
      need(log&&log.role==="complete-original-failed-job-log","complete original log role");
      same(log.identity,m.complete_raw_log,"entire original log identity");
      logs+=log.identity.bytes;
      const keys=["run.before.json","job.before.json","run.after.json","job.after.json"].map(s=>target.name+"/"+s);
      need(equal(Object.keys(m.complete_raw_metadata_identities).sort(),keys.sort()),"four complete original API identities");
      for(const path of keys){
        const row=byName.get("original-artifact/"+path);
        need(row&&row.role==="complete-original-before-after-API","whole raw before/after API role");
        same(row.identity,m.complete_raw_metadata_identities[path],"entire original metadata file identity");
      }
    }
    need(logs===c.original_log_bytes,"all complete raw bytes of both original failed native logs");
    for(const key of ["archived_source_executed","original_failure_reclassified","original_workflows_reexecuted",
      "native_or_Torch_executed","application_qualified","full_PyTorch_rewrite_complete"])
      need(s[key]===false,"unchanged whole original-log scope "+key);
  }
  function manifest(raw,selected,c) {
    need(typeof raw==="string","complete manifest text");
    const parsed=parseJSON(raw);
    need(parsed.stats.complete_parse&&parsed.stats.duplicate_keys_rejected,"strict whole manifest JSON");
    const value=parsed.value;
    need(value.schema===selected.manifestSchema&&value.source_run===c.source_run
      &&value.source_job===c.source_job&&value.source_head===c.source_head
      &&value.source_artifact===c.artifact_id,"exact original run/job/head/artifact and manifest schema");
    same(value.source_zip,c.zip,"entire original source ZIP binding");
    scope(value,selected,"manifest");
    const b=value.complete_payload;
    need(b&&Object.keys(b).sort().join(",")==="bundles,files,identity,layout,part_bytes,part_count,parts"
      &&b.layout==="ordered-complete-file-stream-in-bounded-bundles.v2"
      &&b.part_bytes===MiB,"complete explicit continuous bounded-bundle layout");
    fact(b.identity,c.maximum_bundles*64*MiB);
    need(b.identity.bytes>0,"nonempty complete original byte stream");
    need(b.identity.bytes<=c.source_archive_directory.maximum_uncompressed_bytes,
      "whole selected bytes within complete authenticated source ZIP extent");
    integer(b.part_count,1,c.maximum_parts,"bounded complete global part census");
    need(b.part_count===Math.ceil(b.identity.bytes/MiB)&&Array.isArray(b.parts)&&b.parts.length===b.part_count
      &&Array.isArray(b.bundles)&&b.bundles.length>=1&&b.bundles.length<=c.maximum_bundles,
      "entire explicit global part and bundle populations");
    let offset=0,global=0;
    for(let index=0;index<b.bundles.length;index++){
      const bundle=b.bundles[index];
      need(Object.keys(bundle).sort().join(",")==="identity,member,offset,part_count,parts"
        &&bundle.member===c.bundle_members[index]&&bundle.offset===offset,
        "canonical original bundle name and contiguous global interval");
      fact(bundle.identity,64*MiB);
      need(bundle.identity.bytes>0&&(index===b.bundles.length-1||bundle.identity.bytes===64*MiB),
        "all preceding complete bundles fill exactly the original64MiB bound");
      need(Array.isArray(bundle.parts)&&bundle.part_count===Math.ceil(bundle.identity.bytes/MiB)
        &&bundle.parts.length===bundle.part_count&&bundle.part_count<=64,"complete bounded per-bundle part census");
      let localOffset=0;
      for(let local=0;local<bundle.parts.length;local++,global++){
        const p=bundle.parts[local];
        need(Object.keys(p).sort().join(",")==="bundle_index,bundle_offset,bundle_part_index,bytes,index,offset,sha256"
          &&p.index===global&&p.offset===offset+localOffset&&p.bundle_index===index
          &&p.bundle_part_index===local&&p.bundle_offset===localOffset
          &&p.bytes===Math.min(MiB,bundle.identity.bytes-localOffset),
          "every complete original per-bundle and global interval is exact");
        fact({bytes:p.bytes,sha256:p.sha256},MiB);
        need(global<b.parts.length&&equal(p,b.parts[global]),"flat part census equals all entire per-bundle records");
        localOffset+=p.bytes;
      }
      need(localOffset===bundle.identity.bytes,"complete bundle EOF");
      offset+=bundle.identity.bytes;
    }
    need(offset===b.identity.bytes&&global===b.part_count,"all bundle and part intervals reach complete original EOF");
    const inventory=value.complete_artifact_payloads;
    need(inventory&&typeof inventory==="object"&&!Array.isArray(inventory)
      &&Object.keys(inventory).length+2<=c.prepared_max_members
      &&!Object.hasOwn(inventory,"payload-plan.json")&&!Object.hasOwn(inventory,"readback.json"),
      "complete prepared input inventory leaves exactly two index files");
    let inventoryBytes=0;
    for(const [path,expected]of Object.entries(inventory)){relative(path);fact(expected,c.max_member_bytes);inventoryBytes+=expected.bytes;}
    need(inventoryBytes<=c.max_total_uncompressed_bytes,"declared complete prepared inputs within unchanged full budget");
    for(const bundle of b.bundles)same(inventory[bundle.member],bundle.identity,"whole bundle bound to the actual artifact inventory");
    need(Array.isArray(b.files)&&b.files.length>0&&b.files.length===c.original_member_count&&b.files.length===17,
      "complete bounded original file population");
    offset=0;const seen=new Set(),roles=Object.create(null);
    for(const file of b.files){
      need(Object.keys(file).sort().join(",")==="bundle_offset,identity,path,role","all original file interval fields");
      relative(file.path);
      need(!seen.has(file.path)&&typeof file.role==="string"&&file.role.length>0&&file.bundle_offset===offset,
        "unique complete original file and contiguous global interval");
      fact(file.identity,c.max_member_bytes);
      need(Object.hasOwn(inventory,file.path),"every complete original file exists in the whole artifact inventory");
      same(file.identity,inventory[file.path],"entire original file bound to artifact inventory");
      seen.add(file.path);roles[file.role]=(roles[file.role]||0)+1;offset+=file.identity.bytes;
      need(offset<=b.identity.bytes,"no complete file extends beyond the whole payload");
    }
    need(offset===b.identity.bytes,"every original byte belongs to a whole declared file");
    validatePopulation(value,selected,c,b.files,roles);
    return{value,raw,identity:identity(raw),parse_stats:parsed.stats,
      census:{files:b.files.length,parts:b.part_count,bundles:b.bundles.length,whole:b.identity,roles,
        declared_prepared_input_files:Object.keys(inventory).length,declared_prepared_input_bytes:inventoryBytes}};
  }
  function pin(rows,selected) {
    const row=unique(rows,selected.pinStatus).value;
    need(row[selected.pinCountField]===selected.pinCount&&row.native_executed===false,
      "all exact committed receiver source pins were checked by the actual job");
    return row;
  }
  function report(rows,member,role,selected,expected) {
    const chunks=rows.filter(row=>row.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"
      &&row.value.original_member===member);
    need(chunks.length>0,"complete original report chunks "+member);
    const decoded=decodeChunks(rows,member,role,expected||chunks[0].value.complete_identity,selected);
    const raw=codec.ascii(decoded.bytes),parsed=parseJSON(raw);
    need(parsed.stats.complete_parse&&parsed.stats.duplicate_keys_rejected,"strict entire decoded report JSON");
    return{raw,value:parsed.value,identity:identity(raw),proof:decoded.proof,
      first_line:chunks[0].line,last_line:chunks[chunks.length-1].line};
  }
  function finalInventory(rows,selected,c,whole) {
    const r=report(rows,"complete-prepared-inventory-before-matrix.json",
      "complete-actual-preparation-inventory-before-matrix",selected),v=r.value;
    const inventory=v.complete_actual_inventory,expected=v.complete_expected_inventory;
    need(v.schema==="heptatorch.complete-prepared-inventory-before-matrix.v1"
      &&v.matrix_emitted===false&&v.native_or_Torch_executed===false&&equal(inventory,expected),
      "complete actual preparation inventory checked before matrix emission");
    const base=whole.value.complete_artifact_payloads;
    need(Object.keys(inventory).length===Object.keys(base).length+2
      &&v.actual_member_count===Object.keys(inventory).length&&v.expected_member_count===v.actual_member_count,
      "all original inputs plus exactly two complete index files");
    for(const [path,f]of Object.entries(base))same(inventory[path],f,"every entire prepared input retained");
    same(inventory["payload-plan.json"],whole.identity,"complete emitted manifest equals actual inventory");
    fact(inventory["readback.json"],c.max_member_bytes);
    let total=0;for(const [path,f]of Object.entries(inventory)){relative(path);fact(f,c.max_member_bytes);total+=f.bytes;}
    const limits={prepared_max_members:c.prepared_max_members,max_member_bytes:c.max_member_bytes,
      max_total_uncompressed_bytes:c.max_total_uncompressed_bytes};
    need(equal(v.limits,limits)&&Object.keys(inventory).length<=c.prepared_max_members
      &&total<=c.max_total_uncompressed_bytes&&v.actual_total_uncompressed_bytes===total
      &&v.expected_total_uncompressed_bytes===total,"entire actual prepared artifact meets unchanged complete limits");
    const expectedChecks={exact_complete_files:true,exact_member_count:true,complete_member_count_within_limit:true,
      total_bytes_equal:true,total_uncompressed_bytes_within_limit:true,every_complete_member_within_limit:true};
    need(equal(v.checks,expectedChecks),"all six actual final-inventory predicates succeeded");
    return r;
  }
  function receivePreparation(args) {
    const selected=profile(args.profile),c=contract(args.contractRaw,selected);
    const official=success(args.run,args.job,args.binding,selected,"prepare");
    const rows=records(args.log),sourcePin=pin(rows,selected);
    const members=["payload-plan.json"];
    if(selected.prepack)members.push("complete-selection-before-packing.json");
    if(selected.finalInventory)members.push("complete-prepared-inventory-before-matrix.json");
    binaryPopulation(rows,members);
    const marker=unique(rows,selected.manifestStatus),final=unique(rows,selected.preparationStatus);
    scope(final.value,selected,"summary");
    const decoded=report(rows,"payload-plan.json",selected.manifestRole,selected,
      marker.value[selected.manifestIdentityKey]);
    const whole=manifest(decoded.raw,selected,c),b=whole.value.complete_payload;
    same(whole.identity,marker.value[selected.manifestIdentityKey],"whole original preparation manifest");
    same(marker.value.whole_payload,b.identity,"whole original manifest marker payload");
    same(final.value.whole_payload,b.identity,"whole original final preparation payload");
    need(marker.value.part_count===b.part_count&&final.value.part_count===b.part_count
      &&marker.line>decoded.last_line&&final.line>=marker.line,"exact completed preparation count and event order");
    need(marker.value.bundle_count===b.bundles.length
      &&final.value.bundle_count===b.bundles.length&&final.value.complete_files===b.files.length,
      "complete actual diagnostic bundle/file populations");
    let prepack=null,inventory=null;
    if(selected.prepack){
      prepack=report(rows,"complete-selection-before-packing.json","complete-original-file-census-before-bundle-budget",selected);
      need(equal(prepack.value,whole.value.complete_selection_before_packing),"whole original prepack census equals manifest");
    }
    if(selected.finalInventory){
      inventory=finalInventory(rows,selected,c,whole);
      need(inventory.last_line<decoded.first_line&&(!prepack||prepack.last_line<inventory.first_line),
        "full prepack and final inventory were emitted before the successful manifest");
    }
    const pinLine=unique(rows,selected.pinStatus).line,uploadLine=unique(rows,"COMPLETE_REPORT_PART_EVIDENCE_UPLOAD_FINALIZED").line;
    need(pinLine<Math.min(decoded.first_line,prepack?.first_line??Infinity,inventory?.first_line??Infinity)
      &&uploadLine>final.line,"whole source check precedes transport and complete artifact finalization follows it");
    const artifact=upload(rows,args.artifact,args.binding,selected,"prepare");
    return{manifest:whole,proof:{official,artifact,log:identity(args.log),contract:selected.contractIdentity,
      source_pin:sourcePin,complete_manifest:whole.identity,decoded:decoded.proof,
      complete_payload:whole.census,prepack:prepack?{identity:prepack.identity,decoded:prepack.proof}:null,
      final_prepared_inventory:inventory?{identity:inventory.identity,decoded:inventory.proof,
        actual_members:inventory.value.actual_member_count,
        actual_total_uncompressed_bytes:inventory.value.actual_total_uncompressed_bytes}:null,
      actual_payload_bytes_received:false,original_failure_reclassified:false,
      native_or_Torch_executed:false,application_qualified:false,full_PyTorch_rewrite_complete:false}};
  }
  function toHex(bytes) {
    need(bytes instanceof Uint8Array, "complete byte array required");
    const table = Array.from({length: 256}, (_, index) => index.toString(16).padStart(2, "0"));
    let result = "";
    for (let start = 0; start < bytes.length; start += 16384)
      result += Array.from(bytes.subarray(start, start + 16384), value => table[value]).join("");
    return result;
  }
  function fromHex(text, expected) {
    fact(expected);
    need(typeof text === "string" && text.length === 2 * expected.bytes
      && /^[0-9a-f]*$/.test(text), "whole lowercase binary hex and exact extent");
    const bytes = new Uint8Array(expected.bytes);
    for (let index = 0; index < bytes.length; index++)
      bytes[index] = parseInt(text.slice(2 * index, 2 * index + 2), 16);
    same(identity(bytes), expected, "whole stored binary bytes");
    return bytes;
  }
  function receivePart(args) {
    const selected=profile(args.profile),c=contract(args.contractRaw,selected);
    integer(args.index,0,c.maximum_parts-1,"one exact bounded original part index");
    const official=success(args.run,args.job,args.binding,selected,"part",args.index);
    const prepared=verifiedPreparation(args,selected),whole=prepared.manifest,b=whole.value.complete_payload;
    need(args.index<b.parts.length,"selected part belongs to this complete original manifest");
    const p=b.parts[args.index],bundle=b.bundles[p.bundle_index],expected={bytes:p.bytes,sha256:p.sha256};
    const rows=records(args.log),sourcePin=pin(rows,selected);
    const member="payload-bytes.bin.part-"+String(args.index).padStart(3,"0");
    binaryPopulation(rows,[member]);
    const final=unique(rows,selected.partStatus);
    scope(final.value,selected,"summary");
    need(final.value.index===args.index&&equal(final.value.part,p)
      &&final.value.bundle_count===b.bundles.length&&final.value.complete_files===b.files.length,
      "complete exact original part receipt and full file/bundle populations");
    same(final.value.whole_payload,b.identity,"complete final original payload");
    same(final.value.manifest_identity,whole.identity,"complete final original manifest");
    const decoded=decodeChunks(rows,member,selected.partRole,expected,selected);
    for(const {value}of decoded.chunks){
      need(value.part_index===args.index&&value.part_count===b.part_count&&value.part_offset===p.offset
        &&value.bundle_index===p.bundle_index&&value.bundle_count===b.bundles.length
        &&value.bundle_member===bundle.member&&value.bundle_part_index===p.bundle_part_index
        &&value.bundle_offset===p.bundle_offset,"all24 original chunk fields retain exact global and local intervals");
      same(value.part_identity,expected,"whole original part identity in every chunk");
      same(value.whole_payload_identity,b.identity,"every chunk binds the full original payload");
      same(value.manifest_identity,whole.identity,"every chunk binds the entire original manifest");
      same(value.bundle_identity,bundle.identity,"every chunk binds the complete original bundle");
    }
    const first=decoded.chunks[0].line,last=decoded.chunks[decoded.chunks.length-1].line;
    need(unique(rows,selected.pinStatus).line<first&&final.line>last
      &&unique(rows,"COMPLETE_REPORT_PART_EVIDENCE_UPLOAD_FINALIZED").line>final.line,
      "complete part event order from source check through upload finalization");
    const artifact=upload(rows,args.artifact,args.binding,selected,"part",args.index);
    return{index:args.index,hex:toHex(decoded.bytes),proof:{official,artifact,contract:selected.contractIdentity,
      index:args.index,offset:p.offset,bundle_index:p.bundle_index,bundle_part_index:p.bundle_part_index,
      bundle_offset:p.bundle_offset,bundle:bundle.identity,part:expected,whole:b.identity,manifest:whole.identity,
      log:identity(args.log),source_pin:sourcePin,decoded:decoded.proof,
      original_failure_reclassified:false,native_or_Torch_executed:false,application_qualified:false,
      full_PyTorch_rewrite_complete:false,raw_part_received_but_complete_payload_not_yet_claimed:true}};
  }
  function verifiedPreparation(args,selected) {
    need(args.preparation&&typeof args.preparation==="object","complete original successful preparation inputs are required");
    const input=args.preparation;
    need(input.profile===args.profile&&input.contractRaw===args.contractRaw
      &&input.binding?.run===args.binding?.run&&input.binding?.attempt===args.binding?.attempt
      &&input.binding?.head===args.binding?.head,"actual preparation and current consumption bind one receiving run, attempt and immutable head");
    const prepared=receivePreparation(input);
    need(prepared.manifest.raw===args.manifestRaw,"entire current manifest equals the actual decoded successful preparation");
    return prepared;
  }
  function checkedPart(row,index,whole,selected,binding) {
    const b=whole.value.complete_payload,p=b.parts[index],proof=row?.proof;
    need(row&&row.index===index&&proof&&proof.index===index&&proof.offset===p.offset
      &&proof.bundle_index===p.bundle_index&&proof.bundle_part_index===p.bundle_part_index
      &&proof.bundle_offset===p.bundle_offset,"one whole exact original part and every interval coordinate");
    same(proof.part,{bytes:p.bytes,sha256:p.sha256},"whole original part receipt");
    same(proof.whole,b.identity,"all original parts bind one entire payload");
    same(proof.manifest,whole.identity,"all original parts bind one entire manifest");
    same(proof.bundle,b.bundles[p.bundle_index].identity,"all part bytes bind their complete original bundle");
    same(proof.contract,selected.contractIdentity,"same full reviewed original receiver contract");
    integer(proof.official?.job,1,Number.MAX_SAFE_INTEGER,"complete actual receiving job identity");
    const a=proof.artifact;
    need(a&&a.official_workflow_run_field_present===true,"complete original artifact receipt retained");
    integer(a.id,1,Number.MAX_SAFE_INTEGER,"complete actual receiving artifact identity");
    fact(a.ZIP,512*MiB);need(a.ZIP.bytes>0,"nonempty finalized original part artifact");
    const artifactName=selected.artifactPartPrefix+index+"-"+binding.run+"-"+binding.attempt;
    need(a.name===artifactName||a.name===artifactName+"-retry","complete exact original part artifact name");
    fact(proof.log,512*MiB);need(proof.log.bytes>0,"complete original part log identity retained");
    need(proof.source_pin&&proof.source_pin.status===selected.pinStatus
      &&proof.source_pin[selected.pinCountField]===selected.pinCount
      &&proof.source_pin.native_executed===false,"complete original receiver source-pin receipt retained");
    const decoded=proof.decoded;
    need(decoded&&decoded.member==="payload-bytes.bin.part-"+String(index).padStart(3,"0")
      &&decoded.role===selected.partRole&&decoded.original_chunk_characters===16384
      &&decoded.producer_chunk_text_hash_and_roundtrip_fields_present===true
      &&decoded.complete_original_chunk_fields_verified===true
      &&decoded.complete_base64_and_deflate_extent_verified===true&&decoded.Adler32_verified===true
      &&decoded.whole_compressed_and_raw_SHA256_verified===true,"complete original decoding evidence retained");
    same(decoded.complete_identity,proof.part,"entire decoded part agrees with complete original receipt");
    fact(decoded.compressed_identity,128*MiB);
    need(decoded.compressed_identity.bytes>=6&&decoded.chunks===Math.ceil(4*Math.ceil(decoded.compressed_identity.bytes/3)/16384),
      "exact original full compressed chunk census retained");
    const official=proof.official;
    need(official&&official.run===binding.run&&official.attempt===binding.attempt&&official.head===binding.head
      &&official.workflow===selected.workflow&&official.name===selected.partPrefix+index
      &&official.conclusion==="success"&&official.actual_job_head_field_present===true
      &&official.actual_job_attempt_field_present===true,"every complete part came from the exact same immutable successful receiving run");
    need(proof.original_failure_reclassified===false&&proof.native_or_Torch_executed===false
      &&proof.application_qualified===false&&proof.full_PyTorch_rewrite_complete===false,
      "transport scope remains unchanged");
    return fromHex(row.hex,proof.part);
  }
  async function originalPart(args,index,whole,selected) {
    const input=await args.getPart(index);
    need(input&&typeof input==="object"&&typeof input.log==="string"
      &&input.profile===args.profile&&input.contractRaw===args.contractRaw
      &&input.manifestRaw===args.manifestRaw&&input.index===index
      &&input.binding?.run===args.binding.run&&input.binding?.attempt===args.binding.attempt
      &&input.binding?.head===args.binding.head&&!Object.hasOwn(input,"proof")&&!Object.hasOwn(input,"hex"),
      "complete original part log and official metadata are required; a mutable cached receipt is not source evidence");
    const row=receivePart({...input,preparation:args.preparation});
    return{row,bytes:checkedPart(row,index,whole,selected,args.binding)};
  }
  async function assembleStream(args) {
    const selected=profile(args.profile),c=contract(args.contractRaw,selected);
    const prepared=verifiedPreparation(args,selected),whole=prepared.manifest,b=whole.value.complete_payload;
    need(typeof args.getPart==="function"&&streamingSHA256&&typeof streamingSHA256.create==="function",
      "complete part provider and reviewed bounded-memory SHA256");
    const wanted=new Set(args.extractPaths||[]);
    need(wanted.size===(args.extractPaths||[]).length&&[...wanted].every(path=>b.files.some(f=>f.path===path))
      &&(!wanted.size||typeof args.onFile==="function"),"unique exact complete-file extraction callbacks");
    const totalHash=streamingSHA256.create(),fileProofs=[],partProofs=[],bundleProofs=[],seenJobs=new Set(),seenArtifacts=new Set();
    let bundleHash=streamingSHA256.create(),fileHash=streamingSHA256.create(),fileIndex=0,fileBytes=0,fileHex=[];
    async function finishFile() {
      const file=b.files[fileIndex],actual=fileHash.finish();
      same(actual,file.identity,"every byte of complete original file "+file.path);
      const proof={path:file.path,role:file.role,offset:file.bundle_offset,identity:actual,
        complete_interval_and_SHA256_verified:true};
      fileProofs.push(proof);
      if(wanted.has(file.path))await args.onFile({hex:fileHex.join(""),proof:{
        ...proof,manifest:whole.identity,whole_payload_received:false,application_qualified:false}});
      fileIndex++;fileBytes=0;fileHex=[];fileHash=streamingSHA256.create();
    }
    async function emptyFiles() {
      while(fileIndex<b.files.length&&b.files[fileIndex].identity.bytes===0)await finishFile();
    }
    await emptyFiles();
    for(let index=0;index<b.parts.length;index++){
      const {row,bytes}=await originalPart(args,index,whole,selected),part=b.parts[index];
      need(!seenJobs.has(row.proof.official.job)&&!seenArtifacts.has(row.proof.artifact.id),"distinct complete receiving job and artifact for every original part");
      seenJobs.add(row.proof.official.job);seenArtifacts.add(row.proof.artifact.id);
      totalHash.update(bytes);bundleHash.update(bytes);partProofs.push(row.proof);
      let local=0;
      while(local<bytes.length){
        need(fileIndex<b.files.length,"no undeclared payload byte after complete original file EOF");
        const file=b.files[fileIndex],count=Math.min(bytes.length-local,file.identity.bytes-fileBytes);
        need(count>0&&file.bundle_offset+fileBytes===part.offset+local,"contiguous complete file interval across part/bundle boundaries");
        const slice=bytes.subarray(local,local+count);fileHash.update(slice);
        if(wanted.has(file.path))fileHex.push(toHex(slice));
        local+=count;fileBytes+=count;
        if(fileBytes===file.identity.bytes){await finishFile();await emptyFiles();}
      }
      const bundle=b.bundles[part.bundle_index];
      if(part.bundle_part_index===bundle.part_count-1){
        const actual=bundleHash.finish();same(actual,bundle.identity,"whole original bounded bundle SHA256 and EOF");
        bundleProofs.push({member:bundle.member,offset:bundle.offset,identity:actual,
          complete_interval_and_SHA256_verified:true});bundleHash=streamingSHA256.create();
      }
    }
    await emptyFiles();
    need(fileIndex===b.files.length&&fileBytes===0&&bundleProofs.length===b.bundles.length,
      "all complete original files and bundles reached EOF");
    same(totalHash.finish(),b.identity,"whole original payload SHA256 and exact complete EOF");
    return{manifest:whole.identity,whole:b.identity,preparation:prepared.proof,parts:partProofs,bundles:bundleProofs,complete_files:fileProofs,
      all_declared_part_bundle_and_file_intervals_verified:true,all_raw_binary_bytes_streamed:true,
      bounded_memory_assembly:true,whole_payload_materialized_at_once:false,extracted_complete_paths:[...wanted],
      original_failure_reclassified:false,native_or_Torch_executed:false,application_qualified:false,
      full_PyTorch_rewrite_complete:false};
  }
  async function readCompleteFile(args) {
    const selected=profile(args.profile),c=contract(args.contractRaw,selected);
    const prepared=verifiedPreparation(args,selected),whole=prepared.manifest,b=whole.value.complete_payload;
    const file=b.files.find(row=>row.path===args.path);
    need(file&&typeof args.getPart==="function","one exact complete original file and whole covering-part provider");
    const begin=file.bundle_offset,end=begin+file.identity.bytes,hash=streamingSHA256.create(),hex=[],parts=[];
    let at=begin;const seenJobs=new Set(),seenArtifacts=new Set();
    for(const p of b.parts.filter(p=>end>begin&&p.offset<end&&p.offset+p.bytes>begin)){
      const {row,bytes}=await originalPart(args,p.index,whole,selected);
      need(!seenJobs.has(row.proof.official.job)&&!seenArtifacts.has(row.proof.artifact.id),"distinct actual receiving jobs and artifacts for all complete covering parts");
      seenJobs.add(row.proof.official.job);seenArtifacts.add(row.proof.artifact.id);
      const left=Math.max(begin,p.offset),right=Math.min(end,p.offset+p.bytes);
      need(left===at&&right>left,"every whole-file byte covered exactly once by authenticated complete parts");
      const slice=bytes.subarray(left-p.offset,right-p.offset);hash.update(slice);hex.push(toHex(slice));
      at=right;parts.push(row.proof);
    }
    need(at===end,"complete original file EOF");
    same(hash.finish(),file.identity,"entire original selected-file SHA256");
    return{hex:hex.join(""),proof:{path:file.path,role:file.role,identity:file.identity,manifest:whole.identity,
      whole_payload_identity:b.identity,preparation:prepared.proof,complete_covering_parts:parts,
      whole_file_bytes_received_and_SHA256_verified:true,whole_payload_received:false,
      bytes_outside_this_file_interpreted:false,original_failure_reclassified:false,
      native_or_Torch_executed:false,application_qualified:false,full_PyTorch_rewrite_complete:false}};
  }
  return Object.freeze({profiles, records, decodeChunks,
    validateManifest: args => {const selected=profile(args.profile);return manifest(args.manifestRaw,selected,contract(args.contractRaw,selected));},
    receivePreparation, receivePart, assembleStream, readCompleteFile, toHex, fromHex});
}
