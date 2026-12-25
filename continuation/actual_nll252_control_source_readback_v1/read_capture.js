function createNLLControlSourceReadback(H) {
  "use strict";
  const PREFIX = "nll-control-source/";
  const MODES = [384, 420, 448, 493];
  const STAT7 = ["st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"];
  const STAT9 = ["st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns"];
  const SELECTED = {
    source_metadata:"SOURCE_METADATA.json",
    qualification_index:"QUALIFICATION_INDEX.json",
    plan:"controls/PLAN.json",
    worker:"controls/worker.py",
    comparator:"controls/comparator.py",
    control_semantic_lock:"controls/CONTROL_SEMANTIC_LOCK.json"
  };
  const DIAGNOSTICS = ["diagnostics/ADMISSION.json","diagnostics/SUPERVISION.json",
                       "diagnostics/extractor.stderr","diagnostics/extractor.stdout"];
  const SOURCE_PATHS = ["selected/EXTRACTION.json", ...Object.values(SELECTED).map(x=>"selected/"+x)];
  const ALL_PATHS = [...DIAGNOSTICS, ...SOURCE_PATHS, "TRANSPORT.json"];
  function need(ok,message) { if (!ok) throw Error("nll-control-source-readback: "+message); }
  function object(x) { return x!==null && typeof x==="object" && !Array.isArray(x); }
  function own(x,k) { return Object.prototype.hasOwnProperty.call(x,k); }
  function exactKeys(x,keys,label) {
    need(object(x) && same(Object.keys(x).sort(),keys.slice().sort()),label+": exact fields");
  }
  function same(a,b) {
    if (typeof a!==typeof b) return false;
    if (Object.is(a,b)) return true;
    if (a===null || b===null || typeof a!=="object" || Array.isArray(a)!==Array.isArray(b)) return false;
    const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
    return ak.length===bk.length && ak.every((k,i)=>k===bk[i] && same(a[k],b[k]));
  }
  function safeInt(x,minimum,maximum,label) {
    need(typeof x==="number" && Number.isSafeInteger(x) && !Object.is(x,-0)
         && x>=minimum && x<=maximum,label+": safe integer");
    return x;
  }
  function exactInteger(x,label) {
    if (typeof x==="number") {
      safeInt(x,Number.MIN_SAFE_INTEGER,Number.MAX_SAFE_INTEGER,label);
      return BigInt(x);
    }
    exactKeys(x,["__exact_decimal_integer__"],label);
    need(typeof x.__exact_decimal_integer__==="string"
         && /^-?(?:0|[1-9][0-9]*)$/.test(x.__exact_decimal_integer__),label+": original integer lexeme");
    return BigInt(x.__exact_decimal_integer__);
  }
  function id(x,maximum=Number.MAX_SAFE_INTEGER) {
    need(object(x) && /^[0-9a-f]{40}$/.test(x.blob_sha)
         && /^[0-9a-f]{64}$/.test(x.sha256),"complete three identities");
    safeInt(x.bytes,0,maximum,"complete identity bytes");
    return {blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256};
  }
  function sameID(a,b) { return same(id(a),id(b)); }
  function relative(path,label) {
    need(typeof path==="string" && path.length>0 && !path.startsWith("/")
         && !path.includes("\0") && !path.includes("\\")
         && path.split("/").every(x=>x!==""&&x!=="."&&x!=="..")
         && H.utf8(path).length<=4096,label+": safe relative path");
    return path;
  }
  function absolute(path,label) {
    need(typeof path==="string" && path.startsWith("/") && !path.includes("\0")
         && !path.includes("\\") && path.slice(1).split("/").every(x=>x!==""&&x!=="."&&x!==".."),
         label+": complete absolute path");
    return path;
  }
  function physical(fact,expected,mode,fields,label) {
    exactKeys(fact,fields,label);
    for (const k of fields) exactInteger(fact[k],label+"."+k);
    const m=exactInteger(fact.st_mode,label+".mode");
    need((m&61440n)===32768n && (m&4095n)===BigInt(mode)
         && exactInteger(fact.st_nlink,label+".nlink")===1n
         && exactInteger(fact.st_size,label+".size")===BigInt(expected.bytes),
         label+": recorded regular single-link whole file, exact size and original mode");
    for (const k of ["st_dev","st_ino",...(fields.includes("st_uid")?["st_uid","st_gid"]:[])])
      need(exactInteger(fact[k],label+"."+k)>=0n,label+": nonnegative filesystem identifier");
    return fact;
  }
  async function whole(IO,pin,inventory,maximum=2*1024*1024) {
    id(pin,maximum); relative(pin.path,"immutable input");
    const raw=await IO.read(pin);
    need(typeof raw==="string" && sameID(H.identity(raw),pin),"complete immutable UTF8 input "+pin.path);
    inventory.set(pin.path+":"+pin.blob_sha,{path:pin.path,...id(pin)});
    return raw;
  }
  function untimestamp(original) {
    return original.replace(/\x1b\[[0-9;]*m/g,"")
      .replace(/^\ufeff?\d{4}-\d\d-\d\dT\S+Z /,"").replace(/\r$/,"");
  }
  function collectPackets(terminal,codec,limits) {
    const allowed=new Set(ALL_PATHS.map(p=>PREFIX+p));
    const groups=[],byRole=new Map(),lines=[],payloadLines=[];
    let current=null,wireBytes=0,partCount=0;
    for (const original of terminal.split("\n")) {
      const line=untimestamp(original);
      if (!line.startsWith("OWNED_LEAF-")) continue;
      const match=/^OWNED_LEAF-(COMPLETE|PART|INDEX_ONLY|MISSING) (.*)$/.exec(line);
      need(match,"recognized complete source packet");
      const kind=match[1],decoded=codec.parseBody(match[2]),v=decoded.value;
      need(object(v) && typeof v.role==="string" && allowed.has(v.role),"only fixed source-return roles");
      need(kind==="COMPLETE" || kind==="PART","frozen source emitter permits no INDEX_ONLY/MISSING body substitution");
      need(decoded.unsafe_integer_lexemes.length===0,"wire identity and framing integers are exactly safe");
      wireBytes+=H.utf8(line+"\n").length;
      need(wireBytes<=limits.console_bytes,"independent source-only eight-MiB packet limit");
      for(let j=0;j<line.length;j++)need(line.charCodeAt(j)<128,"original packet JSON is ASCII");
      if (kind==="COMPLETE") {
        need(!current || current.parts_seen===current.header.parts,"all prior parts before next role");
        need(!byRole.has(v.role),"one complete header per source role");
        if (v.encoding===undefined) exactKeys(v,["role","identity","parts"],"raw COMPLETE");
        else {
          exactKeys(v,["role","identity","parts","encoding","encoded_identity","compression_level","gzip_mtime"],"gzip COMPLETE");
          need(v.encoding==="gzip" && v.compression_level===9 && v.gzip_mtime===0,"fixed level9 mtime0 whole-file gzip");
          id(v.encoded_identity,limits.file_bytes);
        }
        id(v.identity,limits.file_bytes);
        const wire=v.encoding===undefined?v.identity:v.encoded_identity;
        safeInt(v.parts,1,Math.max(1,Math.ceil(limits.file_bytes/24576)),"whole part count");
        need(v.parts===Math.max(1,Math.ceil(wire.bytes/24576)),"exact original 24576-byte part splitting");
        if (groups.length && groups[groups.length-1].role===PREFIX+"TRANSPORT.json")
          need(false,"TRANSPORT must be last");
        current={role:v.role,header:v,parts_seen:0,wire_bytes:0,lines:[]};
        groups.push(current); byRole.set(v.role,current);
      } else {
        exactKeys(v,["role","index","bytes","sha256","base64"],"PART");
        need(current && current.role===v.role && current.parts_seen<current.header.parts,
             "PART belongs to current nonfinished COMPLETE role");
        safeInt(v.index,0,current.header.parts-1,"part ordinal");
        need(v.index===current.parts_seen,"ordered nonduplicate part");
        const wire=current.header.encoding===undefined?current.header.identity:current.header.encoded_identity;
        const expected=wire.bytes===0?0:Math.min(24576,wire.bytes-v.index*24576);
        safeInt(v.bytes,0,24576,"part bytes");
        need(v.bytes===expected && /^[0-9a-f]{64}$/.test(v.sha256),"exact part size and SHA256");
        need(typeof v.base64==="string" && v.base64.length===4*Math.ceil(v.bytes/3)
          && /^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(v.base64),
          "bounded canonical base64 part");
        const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
        if(v.base64.endsWith("=="))need((alphabet.indexOf(v.base64[v.base64.length-3])&15)===0,"base64 padding bits");
        else if(v.base64.endsWith("="))need((alphabet.indexOf(v.base64[v.base64.length-2])&3)===0,"base64 padding bits");
        current.parts_seen++;current.wire_bytes+=v.bytes;partCount++;
      }
      current.lines.push(line);lines.push(line);
      if(v.role!==PREFIX+"TRANSPORT.json")payloadLines.push(line);
    }
    const complete=groups.filter(g=>g.parts_seen===g.header.parts);
    for(const g of complete){
      const wire=g.header.encoding===undefined?g.header.identity:g.header.encoded_identity;
      need(g.wire_bytes===wire.bytes,"complete encoded length");
    }
    const payloadRaw=payloadLines.length?payloadLines.join("\n")+"\n":"";
    return {groups,byRole,wireBytes,partCount,
      payload_identity:H.identity(payloadRaw),
      payload_role_order:groups.filter(g=>g.role!==PREFIX+"TRANSPORT.json").map(g=>g.role),
      decoder_input:complete.flatMap(g=>g.lines).join("\n")+(complete.length?"\n":"")};
  }
  async function capturedTerminal(IO,capturePin,I,codec,inventory) {
    const T=I.target;
    need(T && /^[0-9a-f]{40}$/.test(T.head_sha) && T.run_attempt===1
         && Number.isSafeInteger(T.run_id) && T.run_id>0 && Number.isSafeInteger(T.job_id) && T.job_id>0,
         "new actual run/job/head must be explicitly bound before reader execution");
    need(T.repository==="TrillionniumFoundation/HeptaTorch"
      && T.ref==="refs/heads/hia/continuation-20261215"
      && T.workflow_path===".github/workflows/hia-nll252-control-source-extraction.yml"
      && T.job_name==="source-control-extraction"
      && typeof T.capture_prefix==="string"
      && T.capture_prefix.endsWith("/"+T.head_sha+"/"+T.job_id+"/"),
      "exact new source-only workflow target");
    relative(T.capture_prefix.slice(0,-1),"capture prefix");
    need(capturePin.path===T.capture_prefix+"capture.json","only root-supplied registered new capture path");
    const capRaw=await whole(IO,capturePin,inventory,1048576),cap=codec.parseBody(capRaw).value;
    need(cap.schema==="heptatorch.actual-completed-job.capture.v1"
      && cap.run===T.run_id && cap.job===T.job_id && cap.head===T.head_sha
      && cap.run_attempt===T.run_attempt && cap.workflow_path===T.workflow_path
      && cap.job_name===T.job_name && cap.status==="COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION"
      && cap.qualification_claimed===false && cap.log_GET_count===1 && cap.maximum_log_GETs===1
      && cap.observed_run_status==="completed","complete sole new capture, never a log API fallback");
    const terminal=cap.terminal;
    need(terminal && terminal.storage==="complete-UTF8-parts" && Array.isArray(terminal.parts),
         "complete captured terminal physical parts");
    id(terminal.identity,I.reader_limits.terminal_bytes);
    need(terminal.parts.length>0 && terminal.parts.length<=I.reader_limits.terminal_parts,
         "bounded complete captured terminal");
    need(terminal.manifest.path.startsWith(T.capture_prefix),"terminal manifest in exact capture prefix");
    const manifestRaw=await whole(IO,terminal.manifest,inventory,1048576),manifest=codec.parseBody(manifestRaw).value;
    need(manifest.schema==="heptatorch.complete-UTF8-physical-parts.v1"
      && sameID(manifest.whole_identity,terminal.identity) && same(manifest.parts,terminal.parts)
      && manifest.whole_forward_join_verified===true && manifest.partial_body_not_substituted===true,
      "entire terminal manifest and exact ordered physical list");
    const chunks=[],seen=new Set();let offset=0;
    for(let n=0;n<terminal.parts.length;n++){
      const row=terminal.parts[n];id(row.pin,400000);
      need(row.ordinal===n && row.byte_offset===offset && row.pin.path.startsWith(T.capture_prefix)
           && !seen.has(row.pin.path),"complete terminal part ordinal, offset and distinct custody");
      seen.add(row.pin.path);
      chunks.push(await whole(IO,row.pin,inventory,400000));offset+=row.pin.bytes;
    }
    let raw=chunks.join("");chunks.length=0;
    need(offset===terminal.identity.bytes && sameID(H.identity(raw),terminal.identity),
         "full terminal bytes and both hashes before normalization");
    return {raw,capture:cap,capture_pin:capturePin,manifest_pin:terminal.manifest,terminal_identity:id(terminal.identity)};
  }

  function validateInput(I,C,R) {
    need(I.schema==="heptatorch.nll252.source-control-capture-readback.input.v1"
      && I.capture===null && I.actual_execution_claimed===false,"fixed new reader preparation contract");
    need(same(I.role_paths,ALL_PATHS) && I.selected_source_count===7,"exact seven selected and fixed diagnostic roles");
    need(same(I.transport_limits,{file_bytes:2097152,console_bytes:8388608,raw_return_bytes:67108864}),
         "original two-MiB per-file and separate eight-MiB source-only transport");
    need(same(I.reader_limits,{terminal_bytes:33554432,terminal_parts:128}),
         "bounded new reader terminal representation, not a changed execution limit");
    need(same(C.program,I.source_program) && same(C.donor,I.donor)
      && C.namespace_member_count===78 && C.namespace_scope==="tools/current_runtime/ordinary_f32_nllloss_r46_v1"
      && C.shards.length===56 && Object.keys(C.authorities).length===4,
      "complete actual extractor input, donor and source inventory");
    need(C.execution_scope.source_only===true && C.execution_scope.native_or_Torch_execution===false
      && C.execution_scope.old_entry_execution===false && C.execution_scope.historical_evidence_member_decoding===false
      && C.execution_scope.network_access===false,"source-only extractor execution scope");
    need(same(C.controls,{plan:SELECTED.plan,worker:SELECTED.worker,comparator:SELECTED.comparator,
                         control_semantic_lock:SELECTED.control_semantic_lock}),"four original control roles only");
    need(R.schema==="heptatorch.nll252.source-control-extraction-workflow-inputs.v1"
      && R.runtime_whole_input_count===62 && R.runtime_whole_inputs.length===62
      && R.no_old_job_log_or_archive_input===true && R.no_old_qualification_execution===true
      && R.donor.namespace_members.length===78,"complete fixed runtime source roster");
    const expected=[{root:"package",pin:C.program},
      ...Object.values(C.authorities).map(pin=>({root:"donor",pin})),
      ...C.shards.map(pin=>({root:"donor",pin})),
      {root:"package",pin:{path:I.source_input.path,...id(I.source_input),mode:420}}];
    const byLocation=new Map();
    for(const row of R.runtime_whole_inputs){
      const pin={path:row.path,...id(row),mode:row.mode};
      relative(pin.path,"fixed runtime path");
      need(MODES.includes(pin.mode) && ["package","donor"].includes(row.checkout),"fixed runtime domain and mode");
      const key=row.checkout+":"+pin.path;
      need(!byLocation.has(key),"unique runtime location");byLocation.set(key,pin);
    }
    need(expected.length===62 && byLocation.size===62,"all sixty-two source-only inputs");
    for(const row of expected)need(same(byLocation.get(row.root+":"+row.pin.path),row.pin),
                                  "complete fixed runtime pin "+row.pin.path);
    need(expected.reduce((s,r)=>s+r.pin.bytes,0)===R.runtime_whole_input_bytes,"full runtime bytes census");
    return expected;
  }
  function validateAdmission(A,I,C,R) {
    exactKeys(A,["schema","status","context","donor","program","input","package_complete_physical_facts",
      "namespace_complete_physical_fact","namespace_git_entries","runtime_whole_input_count",
      "source_shard_count","no_old_qualification_execution"],"ADMISSION");
    need(A.schema==="heptatorch.nll252.source-control-workflow-admission.v1"
      && A.status==="PASS_FIXED_SOURCE_CHECKOUT_ADMISSION" && same(A.donor,C.donor)
      && same(A.program,C.program) && same(A.input,{path:I.source_input.path,...id(I.source_input),mode:420})
      && A.runtime_whole_input_count===62 && A.source_shard_count===56
      && A.no_old_qualification_execution===true,"fixed source admission authority");
    need(same(A.context,{GITHUB_REPOSITORY:I.target.repository,GITHUB_REF:I.target.ref,
      GITHUB_SHA:I.target.head_sha,GITHUB_RUN_ID:String(I.target.run_id),GITHUB_RUN_ATTEMPT:String(I.target.run_attempt)}),
      "actual source-only admission context");
    need(Array.isArray(A.package_complete_physical_facts) && A.package_complete_physical_facts.length===2,
         "two complete package facts");
    const pins=[C.program,{path:I.source_input.path,...id(I.source_input),mode:420}];
    let packageRoot=null;
    for(let k=0;k<pins.length;k++){
      const fact=A.package_complete_physical_facts[k],pin=pins[k];
      exactKeys(fact,["path","identity","physical"],"package whole fact");
      absolute(fact.path,"package physical file");
      need(fact.path.endsWith("/"+pin.path) && sameID(fact.identity,pin),"package whole fact identity");
      const prefix=fact.path.slice(0,-pin.path.length-1);
      if(packageRoot===null)packageRoot=prefix;else need(packageRoot===prefix,"one actual package root");
      physical(fact.physical,pin,pin.mode,STAT7,"package recorded physical");
    }
    const ns=A.namespace_complete_physical_fact,np=C.authorities.namespace;
    exactKeys(ns,["path","identity","physical"],"namespace whole fact");
    absolute(ns.path,"namespace physical file");
    need(ns.path.endsWith("/"+np.path) && sameID(ns.identity,np),"fixed namespace whole identity");
    physical(ns.physical,np,np.mode,STAT7,"namespace recorded physical");
    const donorRoot=ns.path.slice(0,-np.path.length-1);
    need(packageRoot!==donorRoot,"two distinct actual source checkouts");
    exactKeys(A.namespace_git_entries,R.donor.namespace_members,"original 78-path Git namespace");
    for(const [path,entry] of Object.entries(A.namespace_git_entries)){
      exactKeys(entry,["blob_sha","mode"],"namespace Git entry");
      need(entry.mode==="100644" && /^[0-9a-f]{40}$/.test(entry.blob_sha),"ordinary complete namespace source blob");
    }
    for(const pin of [...Object.values(C.authorities),...C.shards])
      need(A.namespace_git_entries[pin.path].blob_sha===pin.blob_sha,"all sixty donor Git object identities");
    return {packageRoot,donorRoot};
  }
  function validateSupervision(S,I,C,Arow,roots,rows) {
    exactKeys(S,["schema","status","command","program","input","donor","timeout_seconds","cleanup_seconds_each",
      "elapsed_seconds","returncode","timed_out","forced_cleanup","complete_streams","cleanup_errors","launch_error",
      "stdout","stderr","stdout_retained_path","stderr_retained_path","stream_bytes_limit_each","stream_bound_ok",
      "admission_identity","child_programs_invoked","qualification_or_native_or_Torch_executed"],"SUPERVISION");
    need(S.schema==="heptatorch.nll252.source-control-extractor-supervision.v1" && same(S.program,C.program)
      && same(S.input,{path:I.source_input.path,...id(I.source_input),mode:420}) && same(S.donor,C.donor)
      && sameID(S.admission_identity,Arow.identity) && S.timeout_seconds===1200
      && S.cleanup_seconds_each===10 && S.stream_bytes_limit_each===1048576
      && S.qualification_or_native_or_Torch_executed===false,"complete saved source-only supervision contract");
    need(typeof S.elapsed_seconds==="number" && Number.isFinite(S.elapsed_seconds) && S.elapsed_seconds>=0,
         "saved elapsed duration");
    need(Array.isArray(S.command)&&S.command.length===15,"one complete fixed child command");
    absolute(S.command[0],"recorded Python executable");
    const output=S.command[14];absolute(output,"fresh selected source output");
    need(output.endsWith("/nll-control-source-"+I.target.run_id+"-"+I.target.run_attempt+"/selected"),
         "actual workflow run-specific extraction root");
    need(same(S.command.slice(1),["-I","-B","-S",roots.packageRoot+"/"+C.program.path,
      "--repository",roots.packageRoot,"--source-repository",roots.donorRoot,
      "--input",I.source_input.path,"--input-sha256",I.source_input.sha256,"--output",output]),
      "only frozen extractor is invoked; no worker/comparator/qualification command");
    const outputRoot=output.slice(0,-"/selected".length);
    for(const base of [roots.packageRoot,roots.donorRoot])
      need(base!==outputRoot && !base.startsWith(outputRoot+"/") && !outputRoot.startsWith(base+"/"),
           "output distinct from both actual checkouts");
    need(Array.isArray(S.cleanup_errors) && (S.launch_error===null||object(S.launch_error))
      && [0,1].includes(S.child_programs_invoked),"bounded original process accounting");
    for(const name of ["stdout","stderr"]){
      exactKeys(S[name],["identity","retained"],"saved "+name+" custody");
      id(S[name].identity);need(typeof S[name].retained==="boolean","saved stream retention boolean");
      const path="diagnostics/extractor."+name,row=rows.get(path);
      if(S[name].retained){
        need(S[name+"_retained_path"]===path && S[name].identity.bytes<=1048576,"bounded retained stream path");
        if(row)need(sameID(row.identity,S[name].identity),"complete stream equals saved receipt");
      }else need(S[name+"_retained_path"]===null && !row,"unretained stream cannot acquire a reconstructed body");
    }
    const complete=S.status==="SOURCE_EXTRACTOR_EXIT_ZERO_REQUIRING_COMPLETE_RETURN"
      && S.returncode===0 && S.timed_out===false && S.forced_cleanup===false
      && S.complete_streams===true && S.cleanup_errors.length===0 && S.launch_error===null
      && S.stream_bound_ok===true && S.child_programs_invoked===1
      && S.stdout.retained===true && S.stderr.retained===true;
    if(S.status==="SOURCE_EXTRACTOR_EXIT_ZERO_REQUIRING_COMPLETE_RETURN")
      need(complete,"successful saved supervision has all original stop and stream conditions");
    else need(S.status==="FAIL_SOURCE_EXTRACTION","explicit original extraction failure status");
    return {complete,outputRoot,elapsed_seconds:S.elapsed_seconds,returncode:S.returncode,
      timed_out:S.timed_out,forced_cleanup:S.forced_cleanup,complete_streams:S.complete_streams,
      child_programs_invoked:S.child_programs_invoked,cleanup_errors:S.cleanup_errors,launch_error:S.launch_error};
  }
  function validateTransport(T,I,rows,framing) {
    const base=["schema","status","source_extraction_complete","all_selected_original_bytes_in_new_artifact",
      "console_complete","files","raw_bytes","raw_return_limit_bytes","original_whole_file_packet_limit_bytes",
      "new_source_only_console_limit_bytes","oversized_complete_files","encoded_payload_identity",
      "encoded_payload_excludes_this_manifest","original_cold_console_or_readers_modified",
      "qualification_or_native_or_Torch_executed","index_fallback_permitted"];
    exactKeys(T,own(T,"attempted_complete_console_bytes")?[...base,"attempted_complete_console_bytes"]:base,"TRANSPORT");
    need(T.schema==="heptatorch.nll252.complete-source-control-return.v1"
      && ["PASS_SOURCE_ONLY_COMPLETE_RETURN","FAIL_SOURCE_RETURN","FAIL_SOURCE_RETURN_CONSOLE_LIMIT"].includes(T.status)
      && T.raw_return_limit_bytes===67108864 && T.original_whole_file_packet_limit_bytes===2097152
      && T.new_source_only_console_limit_bytes===8388608 && T.encoded_payload_excludes_this_manifest===true
      && T.original_cold_console_or_readers_modified===false
      && T.qualification_or_native_or_Torch_executed===false && T.index_fallback_permitted===false,
      "exact source-only transport boundaries; cold transport is unchanged");
    for(const key of ["source_extraction_complete","all_selected_original_bytes_in_new_artifact","console_complete"])
      need(typeof T[key]==="boolean","transport explicit boolean "+key);
    need(T.all_selected_original_bytes_in_new_artifact===T.source_extraction_complete,
         "saved artifact assertion follows extraction completion only, not reader retrieval");
    need(object(T.files)&&Array.isArray(T.oversized_complete_files),"complete original transport inventory");
    const allowed=new Set([...DIAGNOSTICS,...SOURCE_PATHS]),names=Object.keys(T.files).sort();
    need(own(T.files,"diagnostics/ADMISSION.json") && own(T.files,"diagnostics/SUPERVISION.json"),
         "every emitted manifest retains the two prerequisite diagnostic facts");
    if(T.source_extraction_complete)
      need(same(names,[...DIAGNOSTICS,...SOURCE_PATHS].sort()),"successful extraction declares all eleven original files even when console return fails");
    else need(names.every(p=>DIAGNOSTICS.includes(p)),"failed extraction does not declare successful selected source files");
    let total=0;
    for(const path of names){
      need(allowed.has(path),"transport only declares fixed diagnostic or source file");
      const fact=T.files[path];exactKeys(fact,["identity","mode","physical"],"whole transport fact");
      id(fact.identity,67108864);need(MODES.includes(fact.mode),"original selected source mode");
      physical(fact.physical,fact.identity,fact.mode,STAT7,"saved transport physical "+path);
      total+=fact.identity.bytes;
      const row=rows.get(path);
      if(row)need(sameID(row.identity,fact.identity),"received complete bytes equal transport identity "+path);
    }
    safeInt(T.raw_bytes,0,67108864,"raw transport total");
    need(total===T.raw_bytes,"every original selected and diagnostic byte counted");
    const oversized=Object.entries(T.files).filter(([,f])=>f.identity.bytes>2097152)
      .map(([path,f])=>({path,bytes:f.identity.bytes}));
    for(const row of T.oversized_complete_files)exactKeys(row,["path","bytes"],"oversized original file");
    need(same(T.oversized_complete_files.slice().sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0),
      oversized.slice().sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0)),"exact oversized file declarations");
    const received=[...rows.keys()].filter(p=>p!=="TRANSPORT.json").sort();
    need(received.every(p=>own(T.files,p)),"no undeclared returned body");
    const all=names.every(p=>rows.has(p));
    if(T.encoded_payload_identity!==null)id(T.encoded_payload_identity,67108864);
    need((T.encoded_payload_identity===null)===(oversized.length>0),"only a per-file overflow prevents complete payload construction");
    if(all){
      need(same(framing.payload_role_order,names.map(p=>PREFIX+p)),"all complete payload roles in exact sorted order");
      need(T.encoded_payload_identity!==null && sameID(framing.payload_identity,T.encoded_payload_identity),
           "entire original COMPLETE/PART payload bytes identity, excluding only TRANSPORT");
    }
    if(T.console_complete){
      need(T.source_extraction_complete && T.status==="PASS_SOURCE_ONLY_COMPLETE_RETURN"
        && all && oversized.length===0 && !own(T,"attempted_complete_console_bytes")
        && same(names,[...DIAGNOSTICS,...SOURCE_PATHS].sort()),
        "complete successful transport contains all eleven payload bodies, never metadata alone");
    }else{
      need(T.status!=="PASS_SOURCE_ONLY_COMPLETE_RETURN","incomplete transport cannot advertise complete PASS");
      if(T.status==="FAIL_SOURCE_RETURN")need(!T.source_extraction_complete||oversized.length>0,
        "ordinary failure follows failed extraction or per-file overflow");
      if(T.status==="FAIL_SOURCE_RETURN_CONSOLE_LIMIT"){
        safeInt(T.attempted_complete_console_bytes,8388609,Number.MAX_SAFE_INTEGER,"attempted full source console bytes");
        need(received.length===0,"whole-console overflow emits only complete failure manifest");
      }else if(oversized.length>0)need(received.length===0,"per-file overflow emits only complete failure manifest");
    }
    return {all_declared_bodies_received:all,declared_paths:names,
      absent_declared_paths:names.filter(p=>!rows.has(p)),
      transport_status:T.status,source_extraction_complete:T.source_extraction_complete,
      console_complete:T.console_complete,raw_bytes:T.raw_bytes,
      oversized_complete_files:T.oversized_complete_files,
      attempted_complete_console_bytes:T.attempted_complete_console_bytes??null,
      encoded_payload_verified:all};
  }

  function validateReceipt(E,stdout,C,I,runtime,T,rows,json) {
    need(E.schema===C.schema && E.status==="PASS_SOURCE_ONLY_FOUR_CONTROL_EXTRACTION"
      && stdout.status===E.status && stdout.control_members===4
      && stdout.expected_original_case_count===252 && stdout.native_or_Torch_executed===false,
      "source-only extractor success and exactly four original controls");
    exactKeys(stdout,["status","receipt","control_members","expected_original_case_count","native_or_Torch_executed"],
              "extractor stdout");
    exactKeys(stdout.receipt,["path","blob_sha","bytes","sha256","mode"],"stdout whole receipt commitment");
    need(stdout.receipt.path==="EXTRACTION.json" && stdout.receipt.mode===384
      && sameID(stdout.receipt,rows.get("selected/EXTRACTION.json").identity),
      "original complete extraction receipt from saved stdout");
    const fields=["schema","status","donor","input","program","authorities","source_namespace_members",
      "source_namespace","source_bundle","shards","passes","complete_runtime_input_pins",
      "complete_runtime_input_physical_facts","resolved_original_controls","outputs",
      "expected_original_case_count","control_semantics_interpreted_or_qualified","limits","qualification_scope"];
    exactKeys(E,fields,"EXTRACTION");
    need(same(E.program,C.program) && same(E.input,{path:I.source_input.path,...id(I.source_input)})
      && same(E.donor,C.donor) && same(E.authorities,C.authorities) && same(E.source_bundle,C.source_bundle)
      && same(E.limits,C.limits) && E.source_namespace_members===78 && E.source_namespace===C.namespace_scope
      && E.expected_original_case_count===252 && E.control_semantics_interpreted_or_qualified===false,
      "full original fixed extraction source authority and limits");
    need(same(E.qualification_scope,{
      source_controls_only:true,native_or_Torch_executed:false,
      worker_or_comparator_or_old_entry_executed:false,historical_evidence_members_decoded_or_written:false,
      historical_evidence_per_member_hashes_reverified:false,old_252_qualification_replayed_or_transferred:false,
      new_case_population:false,full_PyTorch_rewrite_complete:false,
      new_native_image_and_complete_new_SOURCE_required:true,decoder_memory_limit_is_not_measured_RSS:true}),
      "all source-only and nonqualification conditions remain explicit");
    need(same(E.complete_runtime_input_pins,runtime),"all sixty-two original source input pins in original order");
    exactKeys(E.complete_runtime_input_physical_facts,runtime.map(x=>x.root+":"+x.pin.path),
              "complete recorded physical custody for all source inputs");
    for(const row of runtime)
      physical(E.complete_runtime_input_physical_facts[row.root+":"+row.pin.path],
        row.pin,row.pin.mode,STAT9,"saved whole extractor input "+row.pin.path);
    need(Array.isArray(E.shards) && E.shards.length===56,"complete fifty-six physical shard receipts");
    let compressed=0;
    for(let n=0;n<E.shards.length;n++){
      const s=E.shards[n];exactKeys(s,["ordinal","physical","decoded"],"source shard receipt");
      exactKeys(s.decoded,["bytes","sha256"],"source shard compressed-chunk identity");
      need(s.ordinal===n && same(s.physical,C.shards[n]) && /^[0-9a-f]{64}$/.test(s.decoded.sha256),
           "original shard order and complete physical pin");
      safeInt(s.decoded.bytes,1,C.limits.decoded_shard_bytes,"compressed source shard size");
      compressed+=s.decoded.bytes;
    }
    need(compressed===C.source_bundle.compressed.bytes,"complete declared compressed source length");

    exactKeys(E.outputs,Object.keys(SELECTED),"six original output role descriptors");
    for(const [role,path] of Object.entries(SELECTED)){
      const d=E.outputs[role],returned=rows.get("selected/"+path),fact=T.files["selected/"+path];
      exactKeys(d,["path","blob_sha","bytes","sha256","mode"],"source output descriptor "+role);
      need(d.path===path && MODES.includes(d.mode) && returned && sameID(returned.identity,d)
           && fact && fact.mode===d.mode && sameID(fact.identity,d),
           "every exact output body, original mode and whole three identities "+role);
    }
    need(E.outputs.source_metadata.mode===384 && T.files["selected/EXTRACTION.json"].mode===384,
         "new receipt and metadata are original private-mode outputs");
    const metadata=json("selected/SOURCE_METADATA.json").value;
    exactKeys(metadata,["files","blob_metadata_without_data","root_metadata"],"complete source metadata");
    need(object(metadata.files) && object(metadata.blob_metadata_without_data) && object(metadata.root_metadata),
         "complete retained metadata domains");
    need(Object.keys(metadata.files).length===C.source_bundle.file_count
      && Object.keys(metadata.blob_metadata_without_data).length===C.source_bundle.blob_count,
      "original complete file/blob metadata census");
    let descriptorBytes=0;const used=new Set();
    for(const [name,d] of Object.entries(metadata.files)){
      relative(name,"original source member");
      need(object(d) && own(d,"bytes") && /^[0-9a-f]{64}$/.test(d.sha256) && MODES.includes(d.mode),
           "complete original source file descriptor");
      safeInt(d.bytes,0,C.source_bundle.restored_bytes,"original source descriptor bytes");
      const b=metadata.blob_metadata_without_data[d.sha256];
      need(b && object(b.fields) && b.fields.bytes===d.bytes && !own(b.fields,"data"),
           "original member matches metadata-only blob without restored evidence data");
      descriptorBytes+=d.bytes;used.add(d.sha256);
    }
    for(const [sha,b] of Object.entries(metadata.blob_metadata_without_data)){
      need(/^[0-9a-f]{64}$/.test(sha) && used.has(sha),"all original blob metadata is referenced");
      exactKeys(b,["fields","encoded_data_characters"],"metadata-only blob entry");
      safeInt(b.fields.bytes,0,C.source_bundle.restored_bytes,"metadata blob bytes");
      need(b.encoded_data_characters===4*Math.ceil(b.fields.bytes/3),"original encoded token length metadata");
    }
    need(descriptorBytes===C.source_bundle.restored_bytes && used.size===C.source_bundle.blob_count,
         "complete descriptor byte total and file-to-blob membership; no historical body read claim");

    const index=json("selected/QUALIFICATION_INDEX.json").value;
    need(object(index) && object(index.original_controls),"complete original qualification index source");
    const indexDescriptor=metadata.files["QUALIFICATION_INDEX.json"];
    need(indexDescriptor && indexDescriptor.bytes===E.outputs.qualification_index.bytes
      && indexDescriptor.sha256===E.outputs.qualification_index.sha256
      && indexDescriptor.mode===E.outputs.qualification_index.mode,"index original member identity and mode");
    exactKeys(E.resolved_original_controls,Object.keys(C.controls),"four resolved original control commitments");
    const selected=new Map(),controlFacts=[];let controlBytes=0;
    for(const [role,outputPath] of Object.entries(C.controls)){
      const descriptor=index[role];need(object(descriptor),"original index role "+role);
      relative(descriptor.path,"original control path");
      const original=metadata.files[descriptor.path],returned=E.outputs[role];
      need(original && descriptor.bytes===original.bytes && descriptor.sha256===original.sha256,
           "original index agrees with complete source table "+role);
      safeInt(original.bytes,1,C.limits.control_member_bytes,"bounded original control source");
      need(same(E.resolved_original_controls[role],{
        index_descriptor:descriptor,file_descriptor:original,original_path:descriptor.path}),
        "whole resolved control descriptor and original path "+role);
      need(returned.path===outputPath && returned.bytes===original.bytes
        && returned.sha256===original.sha256 && returned.mode===original.mode,
        "returned raw control retains original member identity and mode "+role);
      if(role==="worker"||role==="comparator")
        need(same(index.original_controls[role],{bytes:original.bytes,sha256:original.sha256}),
             "original worker/comparator commitment remains exact");
      const prior=selected.get(original.sha256);
      need(!prior||prior.bytes===original.bytes,"consistent selected whole digest");
      selected.set(original.sha256,{bytes:original.bytes,sha256:original.sha256});
      controlBytes+=original.bytes;
      controlFacts.push({role,original_path:descriptor.path,output_path:"selected/"+outputPath,
        identity:id(returned),mode:original.mode,original_file_descriptor:original,
        body_preserved_without_JSON_reencoding:true,semantics_interpreted_or_executed:false});
    }
    need(controlBytes<=C.limits.control_total_bytes,"original four-control total bound");
    need(Array.isArray(E.passes) && E.passes.length===3,"exact metadata/index/controls three authenticated passes");
    const decodedCounts=[0,1,selected.size];
    const decodedBytes=[0,E.outputs.qualification_index.bytes,[...selected.values()].reduce((s,r)=>s+r.bytes,0)];
    const metadataIdentity=rows.get("selected/SOURCE_METADATA.json").identity;
    for(let n=0;n<3;n++){
      const p=E.passes[n];
      exactKeys(p,["stream","complete_metadata","metadata_budget","decoded_selected_members",
        "decoded_selected_bytes","skipped_blob_data_tokens"],"complete original pass receipt");
      need(same(p.stream,{compressed:C.source_bundle.compressed,uncompressed:C.source_bundle.uncompressed,
        single_XZ_stream:true,output_chunk_bytes:C.limits.stream_chunk_bytes}),
        "full XZ and decompressed-stream identities on pass "+n);
      need(sameID(p.complete_metadata,metadataIdentity),"every pass identical complete metadata body");
      exactKeys(p.metadata_budget,["bytes","nodes"],"original pass metadata budget");
      safeInt(p.metadata_budget.bytes,0,C.limits.metadata_bytes,"retained metadata bytes");
      safeInt(p.metadata_budget.nodes,0,C.limits.metadata_nodes,"retained metadata nodes");
      need(p.decoded_selected_members===decodedCounts[n] && p.decoded_selected_bytes===decodedBytes[n]
        && p.skipped_blob_data_tokens===C.source_bundle.blob_count-decodedCounts[n],
        "only explicitly selected source members decoded on pass "+n);
    }
    return {complete_runtime_pin_count:runtime.length,source_shard_count:56,
      source_namespace_members:78,passes:3,whole_metadata_identity:metadataIdentity,
      original_file_descriptor_count:C.source_bundle.file_count,
      original_blob_descriptor_count:C.source_bundle.blob_count,
      descriptor_total_bytes:descriptorBytes,controls:controlFacts,
      control_bytes:controlBytes,all_seven_original_source_outputs_verified:true,
      historical_evidence_body_decoding_or_hash_reverification_claimed:false,
      old_252_qualification_transferred:false};
  }
  async function read(IO,inputPin,capturePin) {
    need(IO && typeof IO.read==="function","read-only immutable IO required");
    const inventory=new Map();
    const inputRaw=await whole(IO,inputPin,inventory,1048576),I=JSON.parse(inputRaw);
    need(I.target!==null,"unbound role template cannot be used as an actual reader");
    const strictRaw=await whole(IO,I.libraries.strict_integer_codec,inventory);
    const codec=Function(strictRaw+";return createStoppedDiagnosticSourceDecoder;")()(H);
    const exactInput=codec.parseBody(inputRaw);
    need(exactInput.unsafe_integer_lexemes.length===0 && same(exactInput.value,I),"safe complete frozen reader input");
    const [programRaw,sourceInputRaw,rosterRaw,workflowRaw,gzipRaw,decoderRaw]=await Promise.all([
      whole(IO,I.source_program,inventory),whole(IO,I.source_input,inventory),
      whole(IO,I.source_roster,inventory),whole(IO,I.workflow,inventory),
      whole(IO,I.libraries.gzip_decoder,inventory),whole(IO,I.libraries.console_decoder,inventory)
    ]);
    const C=codec.parseBody(sourceInputRaw).value,R=codec.parseBody(rosterRaw).value;
    const runtime=validateInput(I,C,R);
    need(I.workflow.path===".github/workflows/hia-nll252-control-source-extraction.yml"
      && I.source_program.blob_sha==="7d8be693095585784894cda865c7fc4c21c0e504"
      && I.source_input.blob_sha==="b8deba55ba24f9116b17a9ef786a6c7baf81e40a",
      "fixed final mode-complete source workflow and original extractor");
    need(programRaw.length>0 && workflowRaw.includes("CONSOLE_LIMIT = 8 * 1024 * 1024")
      && workflowRaw.includes("LIMIT = 2 * 1024 * 1024"),"whole fixed source-only emitter authority");
    const G=Function("return ("+gzipRaw+"\n)")()(H);
    const D=Function(decoderRaw+";return decoderFactory;")()(H,G);
    const captured=await capturedTerminal(IO,capturePin,I,codec,inventory);
    const framing=collectPackets(captured.raw,codec,I.transport_limits);
    captured.raw="";
    const decoded=D.decode(framing.decoder_input,"OWNED_LEAF");
    framing.decoder_input="";
    for(const group of framing.groups)group.lines.length=0;
    need(decoded.indexes.length===0 && decoded.missing.length===0,"no metadata frame becomes a source body");
    const rows=new Map();
    for(const row of [...decoded.rows,...decoded.binary]){
      need(!rows.has(row.role.slice(PREFIX.length)),"unique fully decoded source body");
      id(row.identity,2097152);
      rows.set(row.role.slice(PREFIX.length),row);
    }
    const parsed=new Map();
    function json(path) {
      if(parsed.has(path))return parsed.get(path);
      const row=rows.get(path);
      need(row && typeof row.raw==="string","required complete original UTF8 JSON body "+path);
      const value=codec.parseBody(row.raw);parsed.set(path,value);return value;
    }
    const availability=ALL_PATHS.map(path=>{
      const group=framing.byRole.get(PREFIX+path),row=rows.get(path);
      return {role:PREFIX+path,path,availability:row?(typeof row.raw==="string"?"WHOLE_UTF8":"WHOLE_BINARY"):
        group?"INCOMPLETE_TRANSPORT":"NOT_EMITTED",identity:row?id(row.identity):null,
        declared_identity:group?id(group.header.identity):null,
        parts_received:group?group.parts_seen:0,parts_declared:group?group.header.parts:null,
        body_verified:!!row,absence_does_not_prove_nonexecution:true};
    });
    let transport=null,transportCheck=null,admission=null,supervision=null,source=null;
    if(rows.has("TRANSPORT.json")){
      transport=json("TRANSPORT.json").value;
      transportCheck=validateTransport(transport,I,rows,framing);
    }
    let roots=null;
    if(rows.has("diagnostics/ADMISSION.json")){
      admission=json("diagnostics/ADMISSION.json").value;
      roots=validateAdmission(admission,I,C,R);
    }
    if(rows.has("diagnostics/SUPERVISION.json")){
      need(roots && rows.has("diagnostics/ADMISSION.json"),"supervision requires original admission body");
      supervision=validateSupervision(json("diagnostics/SUPERVISION.json").value,I,C,
        rows.get("diagnostics/ADMISSION.json"),roots,rows);
    }
    if(transport && transport.console_complete){
      need(supervision && supervision.complete,"complete source transport requires complete original child stop evidence");
      need(rows.has("diagnostics/extractor.stdout") && rows.has("diagnostics/extractor.stderr")
        && rows.get("diagnostics/extractor.stderr").identity.bytes===0,"complete original success streams");
      const stdout=json("diagnostics/extractor.stdout").value,E=json("selected/EXTRACTION.json").value;
      source=validateReceipt(E,stdout,C,I,runtime,transport,rows,json);
      for(let n=0;n<2;n++){
        const pin=n===0?C.program:{path:I.source_input.path,...id(I.source_input),mode:420};
        const prior=admission.package_complete_physical_facts[n].physical;
        const later=E.complete_runtime_input_physical_facts["package:"+pin.path];
        for(const k of STAT7)need(same(prior[k],later[k]),"recorded package custody unchanged through extraction "+k);
      }
      const prior=admission.namespace_complete_physical_fact.physical;
      const later=E.complete_runtime_input_physical_facts["donor:"+C.authorities.namespace.path];
      for(const k of STAT7)need(same(prior[k],later[k]),"recorded namespace custody unchanged through extraction "+k);
      need(framing.groups.every(g=>g.parts_seen===g.header.parts),"complete packet EOF");
    }
    const complete=source!==null && transportCheck.console_complete===true;
    const rawBodies=[];
    for(const path of ALL_PATHS){
      const row=rows.get(path);if(!row)continue;
      const body={path,role:PREFIX+path,identity:id(row.identity),
        mode:transport&&transport.files[path]?transport.files[path].mode:path==="TRANSPORT.json"?384:null,
        mode_origin:transport&&transport.files[path]?"complete recorded physical fact":
          path==="TRANSPORT.json"?"fixed write_new authority; no self-containing physical fact":null,
        wire_encoding:row.wire_encoding||"raw",encoded_identity:row.encoded_identity||null,
        bytes_preserved:true,identity_does_not_imply_published_blob:true};
      if(typeof row.raw==="string"){body.encoding="utf8";body.raw=row.raw;}
      else{body.encoding="base64";body.base64=row.base64;body.utf8_unavailable_reason=row.utf8_unavailable_reason;}
      rawBodies.push(body);
    }
    const physicalLexemes=[...parsed.entries()].filter(([,x])=>x.unsafe_integer_lexemes.length)
      .map(([path,x])=>({path,identity:rows.get(path).identity,unsafe_integer_lexemes:x.unsafe_integer_lexemes}));
    parsed.clear();
    return {
      schema:"heptatorch.nll252.complete-source-control-readback.v1",
      status:complete?"PASS_COMPLETE_SOURCE_ONLY_CONTROL_READBACK":"INCOMPLETE_SOURCE_ONLY_CONTROL_READBACK",
      target:I.target,input:{path:inputPin.path,...id(inputPin)},capture:{path:capturePin.path,...id(capturePin)},
      complete_terminal:captured.terminal_identity,terminal_manifest:captured.manifest_pin,
      source_workflow:I.workflow,source_program:I.source_program,source_input:I.source_input,
      source_roster:I.source_roster,libraries:I.libraries,whole_static_and_capture_inputs:[...inventory.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0),
      protocol:{marker:"OWNED_LEAF",single_file_bytes:2097152,source_only_console_bytes:8388608,
        packet_bytes:framing.wireBytes,part_count:framing.partCount,role_count:framing.groups.length,
        complete_file_count:rows.size,raw_payload_identity:framing.payload_identity,
        exact_integer_lexemes_preserved:true,complete_original_and_encoded_identities_checked_for_every_returned_body:true},
      availability,transport:transportCheck,transport_manifest_identity:rows.has("TRANSPORT.json")?rows.get("TRANSPORT.json").identity:null,
      recorded_supervision:supervision,verified_source_return:source,raw_bodies:rawBodies,
      exact_json_integer_lexemes:physicalLexemes,
      completeness:{seven_source_outputs:complete,all_diagnostics_and_transport:complete,
        control_raw_bytes_JSON_reencoded:false,omitted_or_index_bodies_synthesized:false,
        failure_manifest_alone_is_incomplete:true,
        artifact_read_or_fallback_attempted:false,
        next_incomplete_step:"Any further body recovery requires separately fixed authority for this new source-only artifact; this reader has no download or fallback path."},
      qualification:{source_transport_only:true,controls_semantics_interpreted:false,
        worker_comparator_old_entry_native_Torch_executed:false,old_252_qualification_transferred:false,
        new_case_population:false,full_PyTorch_rewrite_complete:false,
        original_62_input_descriptors_bound:true,original_62_input_receipts_checked:complete,
        original_56_source_shard_bodies_reread_here:false,
        XZ_stream_reexecuted_here:false,source_file_membership_metadata_checked:complete,
        historical_evidence_bodies_decoded_or_reverified:false,live_physical_files_or_processes_rechecked:false,
        actual_new_native_image_and_complete_new_SOURCE_still_required:true},
      invocation:{this_new_readback_called:true,old_CLOSED_entry_called:false,Actions_or_logs_or_artifacts_API_called:false,
        refs_or_workflows_changed:false}
    };
  }
  return Object.freeze({read});
}
