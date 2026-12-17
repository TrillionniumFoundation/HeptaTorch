function createShortEntryDiscoveryHost(kit) {
  "use strict";
  const identitySource = "\nconst K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];\nfunction utf8(s){if(typeof s!==\"string\")return s;if(!/[^\\x00-\\x7f]/.test(s)){const out=new Uint8Array(s.length);for(let i=0;i<s.length;i++)out[i]=s.charCodeAt(i);return out;}let n=0;for(const c of s){const v=c.codePointAt(0);n+=v<128?1:v<2048?2:v<65536?3:4;}const out=new Uint8Array(n);let p=0;for(const c of s){let v=c.codePointAt(0);if(v>=0xd800&&v<=0xdfff)v=0xfffd;if(v<128)out[p++]=v;else if(v<2048){out[p++]=0xc0|(v>>6);out[p++]=0x80|(v&63);}else if(v<65536){out[p++]=0xe0|(v>>12);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}else{out[p++]=0xf0|(v>>18);out[p++]=0x80|((v>>12)&63);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}}return out;}\nfunction digest(input){const a=utf8(input),n=a.length,full=Math.ceil((n+9)/64)*64,data=new Uint8Array(full);data.set(a);data[n]=128;const bits=n*8,hi=Math.floor(bits/4294967296),lo=bits>>>0;for(let i=0;i<4;i++){data[full-8+i]=(hi>>>(24-8*i))&255;data[full-4+i]=(lo>>>(24-8*i))&255;}const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],W=new Uint32Array(64),R=(v,k)=>(v>>>k)|(v<<(32-k));for(let o=0;o<full;o+=64){for(let i=0;i<16;i++){const p=o+i*4;W[i]=(data[p]<<24)|(data[p+1]<<16)|(data[p+2]<<8)|data[p+3];}for(let i=16;i<64;i++){const x=W[i-15],y=W[i-2];W[i]=(W[i-16]+(R(x,7)^R(x,18)^(x>>>3))+W[i-7]+(R(y,17)^R(y,19)^(y>>>10)))>>>0;}let[a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(R(e,6)^R(e,11)^R(e,25))+((e&f)^(~e&g))+K[i]+W[i])>>>0,t2=((R(a,2)^R(a,13)^R(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}for(const[i,v]of[a,b,c,d,e,f,g,h].entries())H[i]=(H[i]+v)>>>0;}return H.map(x=>x.toString(16).padStart(8,\"0\")).join(\"\");}\nfunction identity(s){const b=utf8(s);return{bytes:b.length,sha256:digest(b)};}return{identity,digest,utf8};";
  const PINS = {
  "contractRaw": {
    "bytes": 33949,
    "sha256": "d3660cb61b5506025aaf4627d4d7328de3de534316d41f9a9a3ab8fa4de32d60"
  },
  "dependenciesRaw": {
    "bytes": 11642,
    "sha256": "88197775b17eb7910bb0636e9810b1ba33ae2a25f0d9f5fa5d77494b5c19761f"
  },
  "strictJsonRaw": {
    "bytes": 2852,
    "sha256": "92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"
  },
  "utf8Raw": {
    "bytes": 2921,
    "sha256": "8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb"
  }
};
  const {identity} = new Function(identitySource)();
  const assert = (value, label) => { if (!value) throw new Error(label); };
  assert(kit && typeof kit === "object" && !Array.isArray(kit)
    && Object.keys(kit).sort().join(",") === Object.keys(PINS).sort().join(","), "four complete reviewed host inputs");
  for (const [name, expected] of Object.entries(PINS)) {
    assert(typeof kit[name] === "string", "entire input text " + name);
    const actual = identity(kit[name]);
    assert(actual.bytes === expected.bytes && actual.sha256 === expected.sha256, "whole fixed host input " + name);
  }
  const deps = JSON.parse(kit.dependenciesRaw);
  for (const name of ["identity","codec","lossless_json"])
    assert(JSON.stringify(identity(deps[name].source)) === JSON.stringify(deps[name].identity), "whole original dependency " + name);
  assert(deps.identity.source === identitySource, "entire original identity factory");
  const codec = new Function(deps.codec.source)();
  const parseJSON = new Function(kit.strictJsonRaw)();
  const utf8 = new Function("return " + kit.utf8Raw)()();
  const MiB = 1048576;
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
    need(config.members.includes(member), "one complete original discovery report or stream");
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

  function exact(value, fields, label) {
    need(value && typeof value === "object" && !Array.isArray(value)
      && equal(Object.keys(value).sort(), fields.slice().sort()), label);
  }
  function json(raw, label, maximum=32*MiB) {
    need(typeof raw === "string" && utf8.encode(raw).length <= maximum, label + " full bounded UTF-8 text");
    const parsed = parseJSON(raw);
    need(parsed.stats.complete_parse && parsed.stats.duplicate_keys_rejected
      && parsed.stats.exact_nonfinite_number_tokens === 0, label + " strict whole finite JSON");
    return parsed.value;
  }
  function freeze(value) {
    if (value && typeof value === "object" && !Object.isFrozen(value)) {
      for (const child of Object.values(value)) freeze(child);
      Object.freeze(value);
    }
    return value;
  }
  const config = freeze(json(kit.contractRaw, "contract"));
  need(config.schema === "heptatorch.linker-short-entry.discovery-host.contract.v1", "fixed discovery host schema");
  const receiveConfig = config.receiving;
  const S = config.source_contract.dedicated_hia_source;
  const FIELDS = ["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"];
  function absolute(path) {
    need(typeof path === "string" && path.startsWith("/") && !path.includes("\\") && !path.includes("\0")
      && path.slice(1).split("/").every(p => p && p !== "." && p !== ".."), "ordinary absolute original path");
    return path;
  }
  function physical(value, expected, mode) {
    exact(value,FIELDS,"all seven original physical fields");
    for (const x of Object.values(value))
      need(typeof x === "string" && /^(?:0|[1-9][0-9]*)$/.test(x), "exact decimal original physical value");
    need(BigInt(value.st_size) === BigInt(expected.bytes) && (BigInt(value.st_mode)&61440n) === 32768n
      && BigInt(value.st_nlink) > 0n, "whole ordinary producer file identity");
    if (mode !== undefined)
      need(Number.isSafeInteger(mode) && mode >= 0 && mode <= 4095
        && Number(BigInt(value.st_mode)&4095n) === mode, "exact original permission bits");
  }
  function finiteNonnegative(value) {
    if (typeof value === "number") return Number.isFinite(value) && value >= 0;
    return value && typeof value === "object" && !Array.isArray(value)
      && Object.getPrototypeOf(value) === Object.prototype
      && Object.keys(value).join(",") === "exact_decimal"
      && typeof value.exact_decimal === "string"
      && Number.isFinite(Number(value.exact_decimal)) && Number(value.exact_decimal) >= 0;
  }
  function metadata(runRaw,jobsRaw) {
    const run = json(runRaw,"official run"), jobs = json(jobsRaw,"official jobs");
    need(run.id === receiveConfig.run && run.run_attempt === receiveConfig.attempt
      && run.head_sha === receiveConfig.head && run.path === receiveConfig.workflow
      && run.workflow_id === receiveConfig.workflow_id && run.head_branch === receiveConfig.branch
      && run.event === receiveConfig.event && run.repository?.full_name === config.repository,
      "exact receiving repository run attempt head workflow branch and event");
    exact(jobs,["total_count","jobs"],"whole original one-page job population");
    need(jobs.total_count === 1 && Array.isArray(jobs.jobs) && jobs.jobs.length === 1, "one complete actual discovery job");
    const job = jobs.jobs[0];
    need(job.id === receiveConfig.job && job.run_id === receiveConfig.run
      && job.run_attempt === receiveConfig.attempt && job.head_sha === receiveConfig.head
      && job.name === receiveConfig.job_name && job.head_branch === receiveConfig.branch, "exact original discovery job");
    return {run,job};
  }
  function completed(runRaw,jobsRaw) {
    const result = metadata(runRaw,jobsRaw), {run,job} = result;
    need(run.status === "completed" && run.conclusion === "success"
      && job.status === "completed" && job.conclusion === "success", "actual complete successful discovery required");
    const names = ["Set up job",...config.workflow_steps,...config.checkout_post_steps,"Complete job"];
    need(Array.isArray(job.steps) && equal(job.steps.map(s=>s.name),names), "all original setup workflow and two post steps");
    let previous=0;
    for (const step of job.steps) {
      integer(step.number,previous+1,Number.MAX_SAFE_INTEGER,"strictly increasing actual step numbers");
      need(step.status === "completed","every original step completed"); previous=step.number;
    }
    const primary=job.steps.find(s=>s.name===config.workflow_steps[11]);
    const retry=job.steps.find(s=>s.name===config.workflow_steps[12]);
    need((primary.conclusion==="success"&&retry.conclusion==="skipped")
      ||(primary.conclusion==="failure"&&retry.conclusion==="success"),"actual original upload and one retry branch");
    for(const step of job.steps)
      if(step!==primary&&step!==retry)need(step.conclusion==="success","each original source cold reader archive and finalizer gate");
    return {...result,retried:primary.conclusion==="failure"};
  }
  function artifact(raw,retried) {
    const value=json(raw,"official artifacts");exact(value,["total_count","artifacts"],"entire artifact response");
    need(Array.isArray(value.artifacts)&&value.total_count===value.artifacts.length
      &&value.total_count>=1&&value.total_count<=2,"whole original artifact population");
    const prefix=receiveConfig.artifact_prefix+receiveConfig.run+"-"+receiveConfig.attempt,seen=new Set();
    for(const row of value.artifacts) {
      integer(row.id,1,Number.MAX_SAFE_INTEGER,"exact artifact integer id");
      need(!seen.has(row.id)&&(row.name===prefix||row.name===prefix+"-retry")
        &&row.workflow_run?.id===receiveConfig.run&&row.workflow_run?.head_sha===receiveConfig.head,"all original artifact source bindings");
      seen.add(row.id);
    }
    const rows=value.artifacts.filter(r=>r.name===prefix+(retried?"-retry":""));
    need(rows.length===1&&rows[0].expired===false,"one actual current upload branch");
    const row=rows[0];integer(row.size_in_bytes,1,Number.MAX_SAFE_INTEGER,"whole artifact extent");
    need(typeof row.digest==="string"&&/^sha256:[0-9a-f]{64}$/.test(row.digest),"official whole uploaded ZIP digest");
    return {official:row,identity:{bytes:row.size_in_bytes,sha256:row.digest.slice(7)},ZIP_bytes_received_by_host:false};
  }
  function decode(logRaw) {
    need(typeof logRaw==="string"&&utf8.encode(logRaw).length>0
      &&utf8.encode(logRaw).length<=config.maximum_log_bytes,"whole original bounded receiving log");
    for(const line of logRaw.replace(/^\uFEFF(?=[0-9]{4}-[0-9]{2}-[0-9]{2}T\S+Z )/gm,"").split("\n")) {
      const value=line.replace(/^[0-9]{4}-[0-9]{2}-[0-9]{2}T\S+Z /,"");
      need(!value.trimStart().startsWith("{")||value.startsWith("{"),"no hidden JSON byte envelope");
    }
    const rows=records(logRaw.replace(/^\uFEFF(?=[0-9]{4}-[0-9]{2}-[0-9]{2}T\S+Z )/gm,"")),known=new Set(config.members),envelopes=[],sequence=[],missing=[];
    let encoded=0;
    for(const row of rows) {
      const value=row.value;
      if(value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK") {
        need(known.has(value.original_member)&&typeof value.encoded==="string","only declared complete original discovery streams");
        encoded+=value.encoded.length;need(encoded<=config.maximum_combined_encoded_characters,"whole combined encoded bound");
        envelopes.push(row);
        if(value.chunk_index===0)sequence.push(value.original_member);
      } else if(value.status==="MISSING_COMPLETE_DISCOVERY_EVIDENCE") {
        exact(value,["status","original_member","earlier_failure_conclusions_changed"],"all original missing-member fields");
        need(known.has(value.original_member)&&value.earlier_failure_conclusions_changed===false,"original missing evidence is explicit");
        sequence.push(value.original_member);missing.push(value.original_member);
      } else if(Object.hasOwn(value,"encoded")||Object.hasOwn(value,"original_member"))
        throw Error("unrecognized binary-like original record");
    }
    need(equal(sequence,config.members),"all72 declared stream-or-missing records in exact original order");
    const members=Object.create(null);let total=0,last=0;
    for(const name of config.members) {
      const chunks=envelopes.filter(r=>r.value.original_member===name);
      if(missing.includes(name)){need(chunks.length===0,"missing member cannot also carry bytes");continue;}
      need(chunks.length>0&&chunks[0].line>last,"whole member chunks preserve original order");
      fact(chunks[0].value.complete_identity,config.maximum_member_bytes);
      const decoded=decodeChunks(rows,name,config.role,chunks[0].value.complete_identity,
        {chunkCharacters:config.original_chunk_characters,chunkMetadata:true});
      const interval=envelopes.filter(r=>r.line>=chunks[0].line&&r.line<=chunks.at(-1).line);
      need(interval.length===chunks.length&&interval.every(r=>r.value.original_member===name),"one contiguous complete original stream");
      total+=decoded.bytes.length;need(total<=config.maximum_total_decoded_bytes,"whole decoded total bound");
      members[name]={bytes:decoded.bytes,identity:identity(decoded.bytes),proof:decoded.proof};
      last=chunks.at(-1).line;
    }
    return {members,missing,rows,proof:{complete_log:identity(utf8.encode(logRaw)),declared_members:72,
      complete_received_members:Object.keys(members).length,missing_members:missing,complete_encoded_characters:encoded,
      complete_decoded_bytes:total,all_original_member_order_and_fields_preserved:true}};
  }
  function validatePair(decoded) {
    need(equal(decoded.missing,config.success_missing_members),"only the original unused source-failure report may be missing on success");
    const members=decoded.members,reports=Object.create(null);
    function report(name) {
      const item=members[name];need(item,"complete original report "+name);
      const raw=utf8.decode(item.bytes);same(identity(utf8.encode(raw)),item.identity,"entire report UTF-8 roundtrip");
      const value=json(raw,"whole original "+name,config.maximum_member_bytes);reports[name]={raw,identity:item.identity,value};return value;
    }
    const discovery=report("evidence/discovery.json"),root=absolute(discovery.root);
    need(root.endsWith("/hia-linker-short-entry-discovery"),"original fixed discovery directory");
    need(discovery.schema==="heptatorch.linker-short-entry.double-cold-discovery.v1"
      &&discovery.status==="PASS_TWO_COMPLETE_SHORT_ENTRY_DISCOVERY_BUILDS_ONLY"
      &&discovery.every_native_byte_equal===true&&discovery.complete_native_discovery_processes===8
      &&discovery.complete_native_discovery_builds===2
      &&discovery.entire_native_outputs_and_all_process_streams_read===true
      &&discovery.public_qualification==="HOLD","complete actual two-cold build-only reader report");
    for(const name of ["native_executed_by_reader","Torch_executed","application_qualified","full_pytorch_rewrite_complete",
      "native_identity_locked","old_native_identity_borrowed","native_lock_created","production_linker_replaced",
      "original_application_or_Owner_tests_executed"])need(discovery[name]===false,"original reader scope "+name);
    const fixed=report("evidence/fixed-source-admission.json"),source=report("source-check/source-check.json"),
      controls=report("evidence/guard-controls.json"),bootstrap=report("toolchain/build.json");
    need(equal(discovery.complete_fixed_source_admission,fixed)&&equal(discovery.complete_source_preflight,source)
      &&equal(discovery.complete_actual_Node_guard_controls,controls)&&equal(discovery.complete_original_toolchain,bootstrap),
      "four complete original reports equal their whole embedded reader objects");
    need(fixed.schema==="heptatorch.linker-short-entry.discovery-fixed-source-admission.v1"
      &&fixed.status==="PASS_COMPLETE_DISCOVERY_WORKFLOW_SOURCES_AND_WHOLE_INVERSES"
      &&fixed.complete_literal_pins===118&&fixed.whole_workflow_inverse===true
      &&fixed.native_executed===false&&fixed.application_qualified===false,"all actual fixed source gates");
    exact(fixed.complete_inputs,Object.keys(config.complete_initial_source_pins),"all118 exact initial source paths");
    for(const [name,pin]of Object.entries(config.complete_initial_source_pins)) {
      const row=fixed.complete_inputs[name];exact(row,["identity","physical","mode","snapshot"],"whole initial source record");
      same(row.identity,pin,"actual fixed source "+name);physical(row.physical,pin,row.mode);
      need(row.snapshot==="evidence/fixed-sources/"+name,"exact initial snapshot path");
    }
    need(source.schema==="heptatorch.linker-short-entry.complete-source-check.v1"
      &&source.status==="PASS_COMPLETE_SHORT_ENTRY_SOURCE_DERIVATION_ONLY"&&source.all_inputs_unchanged===true
      &&source.Python_source_derivation_executed===true&&source.original_function_count===44&&source.current_function_count===45
      &&source.whole_guard_inverse===true&&equal(source.unchanged_image16_functions,Array.from({length:43},(_,i)=>"f"+(i+1))),"whole actual original source preflight");
    same(source.complete_source,S,"entire dedicated HIA source");
    for(const name of ["native_executed","compiler_executed","Torch_executed","application_qualified","full_pytorch_rewrite_complete"])
      need(source[name]===false,"original source-only scope "+name);
    const preflightPins={...config.source_contract.fixed_inputs,
      [config.source_contract_path]:{bytes:config.producer_sources[config.source_contract_path].bytes,
        sha256:config.producer_sources[config.source_contract_path].sha256}};
    exact(source.complete_inputs,Object.keys(preflightPins),"all exact preflight source records");
    for(const [name,pin]of Object.entries(preflightPins)) {
      const row=source.complete_inputs[name];exact(row,["identity","physical"],"whole source preflight physical record");
      same(row.identity,pin,"complete preflight input "+name);physical(row.physical,pin);
      need(equal(row.physical,fixed.complete_inputs[name].physical),"all seven source physical fields unchanged");
    }
    need(controls.schema==="heptatorch.linker-short-entry.actual-node-guard-controls.v1"
      &&controls.status==="PASS_COMPLETE_EXACT_SHORT_ENTRY_GUARD_SOURCE_CONTROLS"
      &&controls.actual_request_file_count===0&&controls.complete_result.actual_request_count===0
      &&controls.every_input_read_before_after_equal===true&&controls.native_executed===false
      &&controls.actual_linker_process_executed===false,"actual Node source controls contain no invented original request");
    same(controls.complete_source,S,"whole actual Node HIA source");
    const result=controls.complete_result;
    need(result.all_records.length===2&&result.all_records.every(r=>r.accepted===true&&r.all_one_byte_mutations_refused===6375
      &&r.buffer_lengths_checked===81&&r.offsets_checked===66&&r.widths_checked===18)
      &&result.full_f0_length_control_count===164&&result.guard_writes===0,"whole finite original guard-control population");
    need(bootstrap.schema==="heptatorch.rankn-toolchain-bootstrap.v1"&&bootstrap.status==="PASS_NATIVE_TOOLCHAIN_BUILD_ONLY"
      &&bootstrap.upstream_commit===config.upstream_commit&&bootstrap.original_capacity_controls===16
      &&bootstrap.all_inputs_unchanged===true&&bootstrap.host_seed_requires_Python_and_GNU_ld===true,"entire fixed original bootstrap");
    for(const name of ["native_application_built","native_application_executed","runtime_qualified",
      "full_upstream_cold_qualification","historical_application_witness_compared"])
      need(bootstrap[name]===false,"original bootstrap scope "+name);
    const workspace=absolute(bootstrap.upstream);
    need(workspace.endsWith("/.toolchain/hepta"),"complete original fixed checkout");
    need(Array.isArray(bootstrap.processes)&&equal(bootstrap.processes.map(r=>r.label),config.toolchain_stages),
      "all12 original bootstrap stages");
    for(const row of bootstrap.processes) {
      need(row.timeout_seconds===600&&row.both_stream_eof===true&&row.timed_out===false&&row.returncode===0,
        "original bootstrap exits deadlines and both EOFs");
      need(equal(report("toolchain/processes/"+row.label+".json"),row),"whole individual bootstrap receipt equals full build receipt");
      for(const stream of ["stdout","stderr"]) {
        const item=members["toolchain/processes/"+row.label+"."+stream+".bin"];
        same(item.identity,{bytes:row[stream+"_bytes"],sha256:row[stream+"_sha256"]},"all actual bootstrap stream bytes");
        if(stream==="stderr")need(item.bytes.length===0,"complete bootstrap stderr is empty");
      }
    }
    const snapshots=discovery.complete_readonly_input_snapshots;need(snapshots&&typeof snapshots==="object"&&!Array.isArray(snapshots),
      "complete original reader input snapshot mapping");
    for(const [path,row]of Object.entries(snapshots)) {
      absolute(path);exact(row,["identity","physical","mode","snapshot"],"all reader original physical and snapshot fields");
      fact(row.identity,8192*MiB);physical(row.physical,row.identity,row.mode);
      need(row.snapshot==="discovery-input-snapshots/"+row.identity.sha256+".bin","whole readonly input snapshot identity path");
    }
    for(const [member,item]of Object.entries(members)) {
      if(member==="evidence/discovery.json")continue;
      const row=snapshots[root+"/"+member];
      need(row&&equal(row.identity,item.identity),"every exported original input agrees with whole reader snapshot "+member);
    }
    const builds={};
    for(const side of ["a","b"]) {
      const build=report(side+"/build.json"),admission=report(side+"/source-admission.json"),
        derivation=report(side+"/build-derivation.json"),embedded=discovery["complete_discovery_"+side];
      need(embedded&&equal(embedded.report,build)&&equal(embedded.source_admission,admission)
        &&equal(embedded.bootstrap_derivation,derivation),"all complete side reports equal the original paired reader");
      need(build.schema==="heptatorch.linker-short-entry.build.v1"&&build.status==="PASS_UNPINNED_SHORT_ENTRY_DISCOVERY_BUILD"
        &&build.upstream_commit===config.upstream_commit&&build.native_identity_locked===false&&build.native_lock===null,
        "one complete unpinned discovery build");
      for(const [key,value]of Object.entries({input_bytes:33554432,application_image_limit:16777216,
        workspace_bytes:33554432,stack_bytes:8388608}))need(build[key]===value,"original resource bound "+key);
      for(const key of ["all_inputs_unchanged","complete_bootstrap_authoring_inverse","complete_entropy_source_inverse",
        "application_startup_unchanged","all_other_entropy_instructions_unchanged"])need(build[key]===true,"whole original build predicate "+key);
      for(const key of ["application_executed","acceptance_qualified","full_pytorch_rewrite_complete","candidate_executed"])
        need(build[key]===false,"original build-only scope "+key);
      need(equal(build.bootstrap_changed_functions,["headers"])&&equal(admission,source.complete_source_derivation)
        &&equal(derivation,source.complete_bootstrap_derivation)&&equal(build.build_derivation,derivation)
        &&equal(build.entropy_changes,admission.changes),"whole original HIA and bootstrap derivation objects");
      need(Array.isArray(build.processes)&&equal(build.processes.map(p=>p.name),config.stages),"all four actual compiler/linker process rows");
      for(const row of build.processes) {
        exact(row,["name","argv","tool_sha256","stdin_sha256","stdin_bytes","started","stdout_EOF","stderr_EOF","timed_out",
          "exit_code","elapsed_seconds","stdout_bytes","stdout_sha256","stderr_bytes","stderr_sha256"],"all original native child fields");
        need(row.started===true&&row.stdout_EOF===true&&row.stderr_EOF===true&&row.timed_out===false&&row.exit_code===0
          &&finiteNonnegative(row.elapsed_seconds),"complete native process successful return and both EOFs");
        const input=members[side+"/"+row.name+"/input.bin"],output=members[side+"/"+row.name+"/stdout.bin"],
          error=members[side+"/"+row.name+"/stderr.bin"];
        for(const [item,kind]of [[input,"stdin"],[output,"stdout"],[error,"stderr"]])
          same(item.identity,{bytes:row[kind+"_bytes"],sha256:row[kind+"_sha256"]},"whole child "+kind+" stream");
        need(error.bytes.length===0&&output.bytes.length>=4&&output.bytes[0]===127&&output.bytes[1]===69
          &&output.bytes[2]===76&&output.bytes[3]===70,"whole actual ELF output and empty stderr");
        const compiler=row.name.startsWith("compile-");
        const tool=compiler?root+"/toolchain/hepta-stack-budget/native/stack-module-compiler":
          row.name==="link-bootstrap"?root+"/toolchain/hepta-stack-budget/native/stack-linker-linker":
          root+"/"+side+"/link-bootstrap/tool";
        need(equal(row.argv,[tool]),"exact original actual native tool argv");
        const digest=compiler?config.compiler_sha256:row.name==="link-bootstrap"?config.bootstrap_linker_sha256:
          members[side+"/link-bootstrap/stdout.bin"].identity.sha256;
        need(row.tool_sha256===digest&&snapshots[tool]?.identity.sha256===digest,"actual child tool bound to whole original reader input");
        if(row.name==="compile-entropy")same(input.identity,S,"entire compiled new HIA source");
        if(row.name==="compile-bootstrap")need(input.identity.sha256===build.bootstrap_source_sha256,"entire actual bootstrap HIA compiler input");
        if(!compiler) {
          const object=members[side+"/"+(row.name==="link-bootstrap"?"compile-bootstrap":"compile-entropy")+"/stdout.bin"].bytes;
          const prefix=utf8.encode("HIASTKL1"),expected=new Uint8Array(42+object.length);expected.set(prefix);
          function u64(offset,value){let n=BigInt(value);for(let i=0;i<8;i++){expected[offset+i]=Number(n&255n);n>>=8n;}}
          u64(8,1);u64(16,2);u64(24,0);expected[32]=102;expected[33]=48;u64(34,object.length);expected.set(object,42);
          need(input.bytes.length===expected.length&&input.bytes.every((v,i)=>v===expected[i]),
            "complete original bootstrap link request and object bytes");
        }
      }
      const product=members[side+"/link-entropy/stdout.bin"];
      same(product.identity,{bytes:build.native_bytes,sha256:build.native_sha256},"entire actual candidate ELF matches original build report");
      same(product.identity,embedded.product,"whole paired-reader native candidate identity");
      need(embedded.product_path===root+"/"+side+"/generator-session-linker-short-entry"
        &&snapshots[embedded.product_path]?.mode===448
        &&equal(snapshots[embedded.product_path]?.identity,product.identity)
        &&!config.excluded_old_candidate_sha256.includes(product.identity.sha256),"new original executable candidate and actual mode");
      builds[side]={build,admission,derivation,product:product.identity};
    }
    const a=members["a/link-entropy/stdout.bin"],b=members["b/link-entropy/stdout.bin"];
    need(a.bytes.length===b.bytes.length&&a.bytes.every((v,i)=>v===b.bytes[i]),"every actual dedicated candidate ELF byte equals both cold outputs");
    same(a.identity,discovery.complete_native_candidate,"actual paired-cold candidate");
    need(equal(builds.a.build.inputs,builds.b.build.inputs),"both complete original build inputs");
    for(const path of ["compile-bootstrap/input.bin","compile-entropy/input.bin","source-admission.json","build-derivation.json"]) {
      const left=members["a/"+path].bytes,right=members["b/"+path].bytes;
      need(left.length===right.length&&left.every((v,i)=>v===right[i]),"every shared original independently produced input byte "+path);
    }
    return {reports,discovery,root,candidate:a.identity,builds};
  }
  function archive(rows,pair) {
    const packed=unique(rows,config.archived_status),checked=unique(rows,config.archive_status);
    exact(packed.value,["status","qualification","archive_sha256","members","missing_inputs"],"all original archive producer summary fields");
    exact(checked.value,["status","archive","complete_members","selected_native_binaries","missing_selected_native_paths"],
      "all original whole sequential archive summary fields");
    need(packed.value.qualification==="transport-only"&&packed.value.archive_sha256===checked.value.archive.sha256
      &&packed.value.members===checked.value.complete_members&&Array.isArray(packed.value.missing_inputs)
      &&Array.isArray(checked.value.missing_selected_native_paths)&&checked.value.missing_selected_native_paths.length===0,
      "actual complete archive and selected native member population");
    fact(checked.value.archive,32768*MiB);integer(checked.value.complete_members,5,1000000,"actual whole archive member count");
    exact(checked.value.selected_native_binaries,config.archive_members,"all five original selected native binaries");
    const digests=[config.compiler_sha256,config.bootstrap_linker_sha256,config.ordinary_linker_sha256,pair.candidate.sha256,pair.candidate.sha256];
    for(let index=0;index<config.archive_members.length;index++) {
      const name=config.archive_members[index],row=checked.value.selected_native_binaries[name];
      exact(row,["original_path","archived","original","mode","every_byte_equal","original_EOF","original_physical_state_unchanged"],
        "entire original selected native member readback");
      same(row.archived,row.original,"whole original archived/current native identities");
      need(row.archived.sha256===digests[index]&&row.every_byte_equal===true&&row.original_EOF===true
        &&row.original_physical_state_unchanged===true&&row.original_path===pair.root+name.split("hia-linker-short-entry-discovery")[1],
        "actual original archive native bytes and original path");
      integer(row.mode,0,4095,"original archived mode");
      const snapshot=pair.discovery.complete_readonly_input_snapshots[row.original_path];
      need(snapshot&&equal(snapshot.identity,row.original)&&snapshot.mode===row.mode,"original archive identity and mode equal whole reader snapshot");
      if(index>=3)same(row.archived,pair.candidate,"both full host-received candidates equal original archived candidates");
    }
    need(packed.line<checked.line,"original archive creation precedes complete readback");
    return {complete_original_archiver_summary:packed.value,complete_original_readback_summary:checked.value,
      archive_bytes_received_by_host:false,manifest_identity_received_by_host:false,
      original_archive_and_snapshot_file_bytes_received_by_host:false};
  }
  function receive(args) {
    exact(args,["logRaw","runBeforeRaw","jobsBeforeRaw","runAfterRaw","jobsAfterRaw","artifactsRaw"],"all complete original official inputs");
    const before=completed(args.runBeforeRaw,args.jobsBeforeRaw),after=completed(args.runAfterRaw,args.jobsAfterRaw);
    need(equal(before.run,after.run)&&equal(before.job,after.job),"entire immutable official run/job before and after complete log");
    const decoded=decode(args.logRaw),pair=validatePair(decoded),archiveProof=archive(decoded.rows,pair),
      upload=artifact(args.artifactsRaw,after.retried);
    const summary=unique(decoded.rows,"PASS_TWO_COMPLETE_SHORT_ENTRY_DISCOVERY_BUILDS_ONLY");
    exact(summary.value,["status","candidate","two_entire_ELFs_equal","native_identity_locked","native_executed_by_reader",
      "application_qualified","public_qualification"],"whole original paired-cold summary");
    same(summary.value.candidate,pair.candidate,"entire source summary-to-raw ELF binding");
    need(summary.value.two_entire_ELFs_equal===true&&summary.value.native_identity_locked===false
      &&summary.value.native_executed_by_reader===false&&summary.value.application_qualified===false
      &&summary.value.public_qualification==="HOLD","original discovery scope preserved");
    const first=decoded.rows.find(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK");
    need(first&&summary.line<first.line&&decoded.rows.filter(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK").at(-1).line
      <unique(decoded.rows,config.archived_status).line,"original paired readback, complete export and archive order");
    const reportIdentities=Object.fromEntries(Object.entries(pair.reports).map(([name,r])=>[name,r.identity]));
    return {members:decoded.members,reports:pair.reports,proof:{
      schema:"heptatorch.linker-short-entry.discovery-host.received.v1",
      status:"PASS_COMPLETE_ORIGINAL_DISCOVERY_STREAMS_AND_TWO_COLD_ELFS",
      receiving:{...receiveConfig,official_run:after.run,official_job:after.job},
      original_official_input_identities:Object.fromEntries(Object.entries(args).map(([k,v])=>[k,identity(utf8.encode(v))])),
      complete_transport:decoded.proof,complete_report_identities:reportIdentities,
      complete_native_candidate:pair.candidate,every_candidate_ELF_byte_equal:true,complete_native_builds:2,
      complete_native_child_processes:8,complete_original_toolchain_processes:12,
      complete_archive_summary:archiveProof,complete_artifact:upload,
      observed_native_identity_available_for_separate_review:true,...config.on_success_scope}};
  }
  return Object.freeze({receive,decode,metadata,completed,validatePair,archive,config});
}
