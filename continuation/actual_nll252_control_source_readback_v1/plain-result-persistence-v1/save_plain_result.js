function createNLLControlPlainResultSaver(H) {
  "use strict";
  const PART_BYTES=400000, FILE_BYTES=2097152, CONSOLE_BYTES=8388608;
  const READER={path:"continuation/actual_nll252_control_source_readback_v1/read_capture.js",
    blob_sha:"aad3458546b7e555ca5a5c4e43c8cfba58254b80",bytes:48219,
    sha256:"f1622e5874db88fb2975b5e4dc37b9ff52f81d60fb52c04f576ccb5877c6d8f2"};
  const PATHS=["diagnostics/ADMISSION.json","diagnostics/SUPERVISION.json",
    "diagnostics/extractor.stderr","diagnostics/extractor.stdout","selected/EXTRACTION.json",
    "selected/SOURCE_METADATA.json","selected/QUALIFICATION_INDEX.json","selected/controls/PLAN.json",
    "selected/controls/worker.py","selected/controls/comparator.py",
    "selected/controls/CONTROL_SEMANTIC_LOCK.json","TRANSPORT.json"];
  const ROLE_PREFIX="nll-control-source/";
  const need=(ok,message)=>{if(!ok)throw Error("control-plain-persistence: "+message);};
  need(H&&typeof H.identity==="function","fixed H.identity for UTF-8 strings and Uint8Array");
  function id(p,label,maximum=Number.MAX_SAFE_INTEGER){
    need(p&&typeof p==="object"&&!Array.isArray(p)&&
      typeof p.blob_sha==="string"&&/^[a-f0-9]{40}$/.test(p.blob_sha)&&
      typeof p.sha256==="string"&&/^[a-f0-9]{64}$/.test(p.sha256)&&
      Number.isSafeInteger(p.bytes)&&!Object.is(p.bytes,-0)&&p.bytes>=0&&p.bytes<=maximum,
      label+" complete three identities");
    return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};
  }
  const sameID=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
  function relative(path,label){
    need(typeof path==="string"&&path.length>0&&!path.startsWith("/")&&!path.includes("\\")&&
      !path.includes("\0")&&path.split("/").every(x=>x!==""&&x!=="."&&x!==".."),label+" relative path");
  }
  function snapshot(value,seen=new Set()){
    if(value===null||typeof value==="string"||typeof value==="boolean"||typeof value==="bigint")return value;
    if(typeof value==="number"){need(Number.isFinite(value),"finite metadata number");return value;}
    need(value&&typeof value==="object"&&!seen.has(value),"plain acyclic complete metadata");seen.add(value);
    let result;
    if(Array.isArray(value)){
      const own=Reflect.ownKeys(value);
      need(own.length===value.length+1&&own.every(k=>k==="length"||typeof k==="string"&&
        /^(?:0|[1-9][0-9]*)$/.test(k)&&Number(k)<value.length),"dense array without extra fields");
      result=[];
      for(let n=0;n<value.length;n++){
        const d=Object.getOwnPropertyDescriptor(value,String(n));
        need(d&&Object.prototype.hasOwnProperty.call(d,"value")&&d.enumerable,"plain array data");
        result.push(snapshot(d.value,seen));
      }
    }else{
      need(Object.getPrototypeOf(value)===Object.prototype||Object.getPrototypeOf(value)===null,
        "plain object metadata, not cold getters or opaque containers");
      result=Object.create(null);
      for(const key of Reflect.ownKeys(value)){
        const d=Object.getOwnPropertyDescriptor(value,key);
        need(typeof key==="string"&&d.enumerable&&Object.prototype.hasOwnProperty.call(d,"value"),
          "complete enumerable string data fields");
        result[key]=snapshot(d.value,seen);
      }
    }
    seen.delete(value);return result;
  }
  function exactJSON(value){
    function emit(v){
      if(v===null)return"null";
      if(typeof v==="string"||typeof v==="boolean")return JSON.stringify(v);
      if(typeof v==="number"){need(Number.isFinite(v),"finite derived JSON number");return Object.is(v,-0)?"-0":JSON.stringify(v);}
      if(typeof v==="bigint")return'{"__exact_decimal_integer__":'+JSON.stringify(v.toString())+'}';
      if(Array.isArray(v))return"["+v.map(emit).join(",")+"]";
      need(v&&typeof v==="object","complete derived JSON value");
      return"{"+Object.keys(v).map(k=>JSON.stringify(k)+":"+emit(v[k])).join(",")+"}";
    }
    return emit(value)+"\n";
  }
  function splitUTF8(raw){
    need(typeof raw==="string","complete UTF-8 carrier including empty string");
    const parts=[];let start=0,bytes=0;
    for(let at=0;at<raw.length;){
      const cp=raw.codePointAt(at);need(!(cp>=0xd800&&cp<=0xdfff),"no unpaired surrogate in UTF-8 carrier");
      const width=cp>0xffff?2:1,count=cp<0x80?1:cp<0x800?2:cp<0x10000?3:4;
      if(bytes+count>PART_BYTES){parts.push(raw.slice(start,at));start=at;bytes=0;}
      bytes+=count;at+=width;
    }
    parts.push(raw.slice(start));
    need(parts.join("")===raw&&parts.every(x=>H.identity(x).bytes<=PART_BYTES),"whole codepoint-safe bounded split");
    return parts;
  }
  function base64Bytes(text){
    need(typeof text==="string"&&text.length%4===0,"complete base64 length");
    const padding=text.endsWith("==")?2:text.endsWith("=")?1:0,size=text.length/4*3-padding;
    need(size>=0&&size<=FILE_BYTES,"original reader binary member bound");
    const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    const out=new Uint8Array(size);let pos=0;
    for(let at=0;at<text.length;at+=4){
      const a=alphabet.indexOf(text[at]),b=alphabet.indexOf(text[at+1]);
      const p2=text[at+2]==="=",p3=text[at+3]==="=";
      const c=p2?0:alphabet.indexOf(text[at+2]),d=p3?0:alphabet.indexOf(text[at+3]);
      need(a>=0&&b>=0&&c>=0&&d>=0&&(!p2||p3)&&
        (!(p2||p3)||at+4===text.length),"canonical base64 alphabet and final padding");
      if(p2)need((b&15)===0,"canonical two-pad base64 bits");
      else if(p3)need((c&3)===0,"canonical one-pad base64 bits");
      const word=(a<<18)|(b<<12)|(c<<6)|d;
      if(pos<size)out[pos++]=(word>>>16)&255;
      if(pos<size)out[pos++]=(word>>>8)&255;
      if(pos<size)out[pos++]=word&255;
    }
    need(pos===size,"entire decoded binary carrier");return out;
  }

  function inspect(input,prefix){
    need(typeof prefix==="string"&&prefix.endsWith("/"),"explicit output prefix ending in slash");
    relative(prefix.slice(0,-1),"output prefix");
    const result=snapshot(input);
    const required=["schema","status","target","input","capture","complete_terminal","terminal_manifest",
      "source_workflow","source_program","source_input","source_roster","libraries","whole_static_and_capture_inputs",
      "protocol","availability","transport","transport_manifest_identity","recorded_supervision","verified_source_return",
      "raw_bodies","exact_json_integer_lexemes","completeness","qualification","invocation"];
    need(result&&typeof result==="object"&&!Array.isArray(result)&&
      required.every(k=>Object.prototype.hasOwnProperty.call(result,k)),"entire original plain reader result");
    need(result.schema==="heptatorch.nll252.complete-source-control-readback.v1","fixed Control reader schema");
    need(result.status==="PASS_COMPLETE_SOURCE_ONLY_CONTROL_READBACK"||
      result.status==="INCOMPLETE_SOURCE_ONLY_CONTROL_READBACK","original source-only status");
    need(Array.isArray(result.availability)&&result.availability.length===PATHS.length&&
      Array.isArray(result.raw_bodies)&&result.raw_bodies.length<=PATHS.length,"complete twelve-role availability and raw bodies");
    const p=result.protocol;
    need(p&&p.marker==="OWNED_LEAF"&&p.single_file_bytes===FILE_BYTES&&
      p.source_only_console_bytes===CONSOLE_BYTES&&p.complete_file_count===result.raw_bodies.length&&
      p.exact_integer_lexemes_preserved===true&&
      p.complete_original_and_encoded_identities_checked_for_every_returned_body===true,"original reader transport limits and body proof flags");
    const q=result.qualification;
    need(q&&q.source_transport_only===true&&["controls_semantics_interpreted",
      "worker_comparator_old_entry_native_Torch_executed","old_252_qualification_transferred",
      "new_case_population","full_PyTorch_rewrite_complete"].every(k=>q[k]===false),"no execution or native qualification promotion");
    const call=result.invocation;
    need(call&&call.this_new_readback_called===true&&call.old_CLOSED_entry_called===false&&
      call.Actions_or_logs_or_artifacts_API_called===false&&call.refs_or_workflows_changed===false,
      "only an already returned read-only plain result");
    if(Object.prototype.hasOwnProperty.call(result,"fixed_actual_entry")){
      const e=result.fixed_actual_entry;
      need(e&&e.program&&e.program.path===READER.path&&sameID(id(e.program,"actual entry program"),READER)&&
        e.this_new_entry_called===true&&e.old_CLOSED_entry_called===false&&
        e.Actions_logs_or_artifacts_API_called===false,"actual entry keeps the exact fixed Control reader");
    }
    const verified=[];
    result.availability.forEach((a,n)=>{
      need(a&&a.path===PATHS[n]&&a.role===ROLE_PREFIX+a.path&&typeof a.body_verified==="boolean"&&
        a.absence_does_not_prove_nonexecution===true,"original ordered availability role "+n);
      if(a.body_verified){
        need(a.availability==="WHOLE_UTF8"||a.availability==="WHOLE_BINARY","verified role is a whole body");
        id(a.identity,"verified role identity",FILE_BYTES);verified.push({row:a,ordinal:n});
      }else{
        need((a.availability==="NOT_EMITTED"||a.availability==="INCOMPLETE_TRANSPORT")&&
          a.identity===null,"unverified role has no original body identity");
      }
    });
    need(verified.length===result.raw_bodies.length,"every verified body and no missing-role synthesis");
    let originalBytes=0;
    const bodies=result.raw_bodies.map((body,n)=>{
      const v=verified[n],a=v.row;
      need(body&&body.path===a.path&&body.role===a.role&&body.bytes_preserved===true&&
        body.identity_does_not_imply_published_blob===true,"exact original body role "+n);
      const original=id(body.identity,"original body identity",FILE_BYTES);
      need(sameID(original,a.identity),"body and availability original identities match");
      need(body.mode===null||[384,420,448,493].includes(body.mode),"unchanged recorded mode domain");
      need(body.mode_origin===null||typeof body.mode_origin==="string","original mode provenance");
      need(typeof body.wire_encoding==="string"&&
        (body.encoded_identity===null||sameID(id(body.encoded_identity,"encoded identity",FILE_BYTES),body.encoded_identity)),
        "original raw or gzip provenance retained");
      let raw;
      if(body.encoding==="utf8"){
        need(typeof body.raw==="string"&&!Object.prototype.hasOwnProperty.call(body,"base64")&&
          a.availability==="WHOLE_UTF8","original UTF-8 string, including empty");
        raw=body.raw;
        need(sameID(H.identity(raw),original),"complete original UTF-8 bytes");
      }else{
        need(body.encoding==="base64"&&typeof body.base64==="string"&&
          !Object.prototype.hasOwnProperty.call(body,"raw")&&a.availability==="WHOLE_BINARY"&&
          typeof body.utf8_unavailable_reason==="string","original binary base64 carrier");
        raw=body.base64;
        need(sameID(H.identity(base64Bytes(raw)),original),"complete original binary bytes, distinct from text carrier");
      }
      splitUTF8(raw);
      const metadata=Object.create(null);
      for(const key of Object.keys(body))if(key!=="raw"&&key!=="base64")metadata[key]=body[key];
      originalBytes+=original.bytes;
      return{ordinal:n,roster_ordinal:v.ordinal,raw,encoding:body.encoding,metadata,
        original_identity:original,carrier_identity:H.identity(raw),original_availability:a};
    });
    need(originalBytes<=PATHS.length*FILE_BYTES,"existing twelve per-member byte bounds");
    if(result.status==="PASS_COMPLETE_SOURCE_ONLY_CONTROL_READBACK"){
      need(bodies.length===PATHS.length&&result.completeness.seven_source_outputs===true&&
        result.completeness.all_diagnostics_and_transport===true,"retain original complete-source status only with all bodies");
    }
    return{result,resultRaw:exactJSON(result),bodies,original_bytes:originalBytes,prefix};
  }

  async function save(input,IO,prefix,onSeal){
    need(IO&&typeof IO.put==="function","immutable whole-readback IO.put");
    need(typeof onSeal==="function","immediate persisted-pin callback");
    const prepared=inspect(input,prefix),pins=[];
    async function put(path,raw,context){
      const expected=H.identity(raw);need(expected.bytes<=PART_BYTES,"every physical part or manifest at most 400000 bytes");
      const returned=await IO.put(path,raw);
      need(returned&&returned.path===path&&sameID(id(returned,"written physical pin",PART_BYTES),expected),
        "immutable write returns exact path and whole byte identities");
      const pin={path,...expected};pins.push(pin);
      await onSeal({kind:"control-physical-pin",pin,context,original_reader_calls_by_saver:0,logs_or_artifacts_requested:0});
      return pin;
    }
    async function carrier(label,raw,originalIdentity,encoding,source){
      relative(label,"carrier label");
      const complete=H.identity(raw),chunks=splitUTF8(raw),parts=[];let byteOffset=0;
      for(let n=0;n<chunks.length;n++){
        const path=prefix+"bodies/"+label+"/"+String(n).padStart(4,"0")+
          (encoding==="base64"?".base64.txt":".utf8.txt");
        const pin=await put(path,chunks[n],{kind:"carrier-part",label,ordinal:n,byte_offset:byteOffset});
        parts.push({ordinal:n,byte_offset:byteOffset,pin});byteOffset+=pin.bytes;
      }
      need(byteOffset===complete.bytes,"complete physical carrier extent");
      const value={schema:"heptatorch.control-source.original-carrier-parts.v1",source,
        storage_encoding:encoding,original_identity:originalIdentity,carrier_identity:complete,parts,
        physical_part_limit:PART_BYTES,complete_original_preserved:true,
        logical_whole_path_not_written:true,logical_identity_not_used_as_fetch_locator:true,
        original_and_carrier_identity_are_separate:encoding==="base64"};
      const manifest=await put(prefix+"bodies/"+label+"/manifest.json",exactJSON(value),{kind:"carrier-manifest",label});
      return{manifest,...value};
    }
    const bodies=[];
    for(const body of prepared.bodies){
      const label=String(body.roster_ordinal).padStart(2,"0")+"-"+body.metadata.path.replace(/[^A-Za-z0-9._-]/g,"_");
      const storage=await carrier(label,body.raw,body.original_identity,body.encoding,
        {kind:"verified-original-reader-body",role:body.metadata.role,path:body.metadata.path});
      bodies.push({original_body_metadata:body.metadata,original_availability:body.original_availability,
        source:"result.raw_bodies["+body.ordinal+"]",storage});
    }
    const result=prepared.result;
    const derived=await carrier("derived-plain-result",prepared.resultRaw,H.identity(prepared.resultRaw),"utf8",
      {kind:"complete-derived-reader-result",original_body_substitute:false});
    const value={schema:"heptatorch.nll252.control-plain-result-persistence.v1",
      status:"AVAILABLE_CONTROL_ORIGINAL_BODIES_PRESERVED_WITHOUT_QUALIFICATION",
      reader_source:READER,original_reader_status:result.status,target:result.target,input:result.input,capture:result.capture,
      complete_terminal:result.complete_terminal,terminal_manifest:result.terminal_manifest,
      original_body_count:bodies.length,original_body_bytes:prepared.original_bytes,
      availability:result.availability,bodies,complete_derived_result:derived,
      protocol:result.protocol,completeness:result.completeness,qualification:result.qualification,
      original_invocation:result.invocation,registered_target:result.registered_target||null,
      registered_capture_spec:result.registered_capture_spec||null,fixed_actual_entry:result.fixed_actual_entry||null,
      integrity:{original_raw_bytes_not_JSON_rewritten:true,complete_plain_result_separately_saved_as_derived_JSON:true,
        every_result_field_preserved_in_complete_derived_result:true,exact_integer_marker:"__exact_decimal_integer__",
        negative_zero_metadata_preserved:true,binary_original_and_base64_carrier_identities_separate:true,
        empty_UTF8_members_preserved:true,missing_or_partial_roles_not_synthesized:true,
        availability_status_and_qualification_not_upgraded:true,
        original_gzip_provenance_kept_in_body_metadata_and_capture:true,
        getWhole_getJSON_getCompleteColdReport_not_invented_or_called:true,
        original_reader_calls_by_saver:0,logs_or_artifacts_requested:0,refs_written:false,
        no_native_or_old252_execution_or_qualification:true,no_measured_heap_bound_claim:true}};
    const indexRaw=exactJSON(value);let index,indexParts=null;
    if(H.identity(indexRaw).bytes<=PART_BYTES){
      index=await put(prefix+"OUTPUT-INDEX.json",indexRaw,{kind:"complete-derived-index"});
    }else{
      indexParts=await carrier("derived-output-index",indexRaw,H.identity(indexRaw),"utf8",
        {kind:"complete-derived-output-index",original_body_substitute:false});
      index=indexParts.manifest;
    }
    await onSeal({kind:"control-persistence-complete",index,original_body_count:bodies.length,
      physical_paths:pins.length,original_reader_status:result.status,qualification_promoted:false});
    return{index,value,pins,index_parts:indexParts,derived_result:derived,reader_status:result.status,
      original_reader_calls_by_saver:0,qualification_promoted:false};
  }
  return Object.freeze({inspect,splitUTF8,exactJSON,save,
    limits:Object.freeze({part_bytes:PART_BYTES,original_file_bytes:FILE_BYTES,original_console_bytes:CONSOLE_BYTES})});
}
