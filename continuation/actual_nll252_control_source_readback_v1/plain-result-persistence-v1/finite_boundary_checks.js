
async function runNLLControlPlainSaverBoundaryChecks(H,create){
  "use strict";
  const S=create(H),checks=[];
  const check=(ok,name)=>{if(!ok)throw Error("plain-saver finite check: "+name);checks.push(name);};
  const rejects=(f,name)=>{let failed=false;try{f();}catch(_){failed=true;}check(failed,name);};
  const clone=x=>JSON.parse(JSON.stringify(x,(key,value)=>typeof value==="bigint"?{__exact_decimal_integer__:value.toString()}:value));
  const paths=["diagnostics/ADMISSION.json","diagnostics/SUPERVISION.json","diagnostics/extractor.stderr",
    "diagnostics/extractor.stdout","selected/EXTRACTION.json","selected/SOURCE_METADATA.json",
    "selected/QUALIFICATION_INDEX.json","selected/controls/PLAN.json","selected/controls/worker.py",
    "selected/controls/comparator.py","selected/controls/CONTROL_SEMANTIC_LOCK.json","TRANSPORT.json"];
  function empty(){
    return{schema:"heptatorch.nll252.complete-source-control-readback.v1",
      status:"INCOMPLETE_SOURCE_ONLY_CONTROL_READBACK",target:{synthetic_storage_only:true},
      input:null,capture:null,complete_terminal:null,terminal_manifest:null,source_workflow:null,
      source_program:null,source_input:null,source_roster:null,libraries:[],whole_static_and_capture_inputs:[],
      protocol:{marker:"OWNED_LEAF",single_file_bytes:2097152,source_only_console_bytes:8388608,
        complete_file_count:0,exact_integer_lexemes_preserved:true,
        complete_original_and_encoded_identities_checked_for_every_returned_body:true},
      availability:paths.map(path=>({path,role:"nll-control-source/"+path,availability:"NOT_EMITTED",
        identity:null,declared_identity:null,parts_received:0,parts_declared:null,body_verified:false,
        absence_does_not_prove_nonexecution:true})),
      transport:null,transport_manifest_identity:null,recorded_supervision:null,verified_source_return:null,
      raw_bodies:[],exact_json_integer_lexemes:[],completeness:{seven_source_outputs:false,
        all_diagnostics_and_transport:false,control_raw_bytes_JSON_reencoded:false},
      qualification:{source_transport_only:true,controls_semantics_interpreted:false,
        worker_comparator_old_entry_native_Torch_executed:false,old_252_qualification_transferred:false,
        new_case_population:false,full_PyTorch_rewrite_complete:false},
      invocation:{this_new_readback_called:true,old_CLOSED_entry_called:false,
        Actions_or_logs_or_artifacts_API_called:false,refs_or_workflows_changed:false}};
  }
  function add(v,ordinal,raw,binary){
    const path=paths[ordinal],identity=binary?H.identity(binary):H.identity(raw);
    const row=v.availability[ordinal];Object.assign(row,{availability:binary?"WHOLE_BINARY":"WHOLE_UTF8",
      identity,declared_identity:identity,body_verified:true,parts_received:1,parts_declared:1});
    const b={path,role:row.role,identity,mode:420,mode_origin:"synthetic storage relation only",
      wire_encoding:"raw",encoded_identity:null,bytes_preserved:true,identity_does_not_imply_published_blob:true,
      encoding:binary?"base64":"utf8"};
    if(binary){b.base64=raw;b.utf8_unavailable_reason="synthetic non-UTF-8 bytes";}
    else b.raw=raw;
    v.raw_bodies.push(b);v.protocol.complete_file_count++;
  }
  check(S.splitUTF8("").length===1&&S.splitUTF8("")[0]==="","empty UTF-8 remains one zero-byte physical part");
  const atLimit="a".repeat(400000),beyond=atLimit+"b";
  check(S.splitUTF8(atLimit).length===1,"exact 400000-byte part");
  check(S.splitUTF8(beyond).map(x=>H.identity(x).bytes).join(",")==="400000,1","ASCII byte boundary");
  const unicode="a".repeat(399999)+"😀"+"é"+"\0";
  const uc=S.splitUTF8(unicode);
  check(uc.join("")===unicode&&uc.length===2&&H.identity(uc[0]).bytes===399999&&H.identity(uc[1]).bytes===7,
    "astral codepoint not split and UTF-8 byte offsets exact");
  rejects(()=>S.splitUTF8("\ud800"),"unpaired high surrogate rejected");
  rejects(()=>S.splitUTF8("\udc00"),"unpaired low surrogate rejected");
  const exact=S.exactJSON({i:9223372036854775807n,minusZero:-0});
  check(exact.includes('"__exact_decimal_integer__":"9223372036854775807"')&&exact.includes('"minusZero":-0'),
    "BigInt decimal marker and negative zero preserved in derived metadata");
  const v=empty();
  add(v,2,"");add(v,7,' { "i": 9223372036854775807, "x": -0 }\n');
  add(v,9,"/wCA",new Uint8Array([255,0,128]));
  v.raw_bodies[1].wire_encoding="gzip";v.raw_bodies[1].encoded_identity=H.identity("synthetic compressed provenance");
  v.extra_metadata={integer:{__exact_decimal_integer__:"9223372036854775807"},actualBigInt:9223372036854775807n};
  const p=S.inspect(v,"synthetic/plain-result/");
  check(p.bodies.length===3&&p.bodies[0].raw==="","verified empty body is retained");
  check(p.bodies[1].raw===v.raw_bodies[1].raw,"original JSON raw whitespace and unsafe integer text are untouched");
  check(p.bodies[2].original_identity.bytes===3&&p.bodies[2].carrier_identity.bytes===4&&
    p.bodies[2].original_identity.sha256!==p.bodies[2].carrier_identity.sha256,"binary and base64 text identities separate");
  check(p.bodies[1].metadata.wire_encoding==="gzip"&&
    p.bodies[1].metadata.encoded_identity.sha256===v.raw_bodies[1].encoded_identity.sha256,"gzip provenance preserved");
  check(p.result.status==="INCOMPLETE_SOURCE_ONLY_CONTROL_READBACK"&&p.bodies.length<12,"no incomplete-status upgrade");
  const old=p.result.target.synthetic_storage_only;v.target.synthetic_storage_only=false;
  check(p.result.target.synthetic_storage_only===old,"input metadata snapshot isolated before async writes");
  const usable=clone(p.result); // Explicit marker survives; BigInt copied below for the storage-only roundtrip.
  usable.extra_metadata.actualBigInt=9223372036854775807n;
  function altered(fn){const x=empty();add(x,2,"");fn(x);return x;}
  rejects(()=>S.inspect(altered(x=>x.raw_bodies=[]),"synthetic/a/"),"missing verified body rejected");
  rejects(()=>S.inspect(altered(x=>x.raw_bodies[0].identity.bytes=1),"synthetic/a/"),"wrong original byte identity rejected");
  rejects(()=>S.inspect(altered(x=>x.raw_bodies[0].mode=511),"synthetic/a/"),"unsupported mode rejected");
  rejects(()=>S.inspect(altered(x=>x.raw_bodies[0].raw=undefined),"synthetic/a/"),"undefined original raw cannot disappear");
  rejects(()=>S.inspect(altered(x=>x.availability[2].body_verified=false),"synthetic/a/"),"unverified role cannot acquire a body");
  const bad64=empty();add(bad64,9,"/x==",new Uint8Array([255]));
  rejects(()=>S.inspect(bad64,"synthetic/a/"),"noncanonical base64 padding bits rejected");
  const cycle=empty();cycle.extra=cycle;
  rejects(()=>S.inspect(cycle,"synthetic/a/"),"cyclic derived metadata rejected rather than truncated");
  const fn=empty();fn.extra=()=>0;
  rejects(()=>S.inspect(fn,"synthetic/a/"),"function-valued metadata rejected rather than omitted");
  const sparse=empty();sparse.extra=new Array(1);
  rejects(()=>S.inspect(sparse,"synthetic/a/"),"sparse metadata array rejected rather than changed to null");
  const symbol=empty();symbol[Symbol("metadata")]="x";
  rejects(()=>S.inspect(symbol,"synthetic/a/"),"symbol metadata cannot be silently lost");
  let getterCalled=false;const getter=empty();Object.defineProperty(getter,"extra",{enumerable:true,get(){getterCalled=true;return"x";}});
  rejects(()=>S.inspect(getter,"synthetic/a/"),"accessor metadata rejected without evaluation");
  check(!getterCalled,"accessor not called");
  const memory=new Map(),events=[];
  const IO={async put(path,raw){events.push({put:path});memory.set(path,raw);return{path,...H.identity(raw)};}};
  const saved=await S.save(usable,IO,"synthetic/plain-result/",async e=>{events.push(e);});
  check(saved.reader_status===usable.status&&saved.qualification_promoted===false,"saved result retains incomplete status and no qualification");
  check(saved.value.bodies[0].storage.parts[0].pin.bytes===0&&
    memory.get(saved.value.bodies[0].storage.parts[0].pin.path)==="","zero-byte original physically retained");
  for(let n=0;n<events.length-1;n+=2)check(events[n].put===events[n+1].pin.path&&
    events[n+1].kind==="control-physical-pin","each physical write immediately followed by awaited pin callback "+n);
  check(events.at(-1).kind==="control-persistence-complete","completion notification after all physical pins");
  const full=saved.derived_result.parts.map(x=>memory.get(x.pin.path)).join("");
  check(full===S.exactJSON(usable),"complete derived plain result preserved including all original fields");
  check(saved.value.bodies[1].storage.parts.map(x=>memory.get(x.pin.path)).join("")===usable.raw_bodies[1].raw,
    "original control JSON saved as verbatim raw, not derived JSON");
  check(saved.value.bodies[2].storage.parts.map(x=>memory.get(x.pin.path)).join("")==="/wCA",
    "original base64 carrier saved verbatim");
  check(saved.pins.every(x=>x.bytes<=400000),"all stored physical parts and manifests bounded");
  let writes=0,callbackFailed=false;
  try{await S.save(empty(),{async put(path,raw){writes++;return{path,...H.identity(raw)};}},
    "synthetic/failure/",()=>{throw Error("synthetic callback failure");});}catch(_){callbackFailed=true;}
  check(callbackFailed&&writes===1,"callback failure stops before next physical write");
  const large=empty();large.availability[0].storage_boundary_test="x".repeat(400001);
  const largeMem=new Map();
  const largeSaved=await S.save(large,{async put(path,raw){largeMem.set(path,raw);return{path,...H.identity(raw)};}},
    "synthetic/large-index/",()=>{});
  check(largeSaved.index_parts!==null&&largeSaved.index.path.endsWith("/manifest.json"),
    "oversized derived index uses real parts and physical manifest");
  check(largeSaved.index_parts.parts.map(x=>largeMem.get(x.pin.path)).join("")===S.exactJSON(largeSaved.value),
    "complete oversized index reassembles without logical-SHA fetch");
  return{schema:"heptatorch.nll252.control-plain-saver-finite-checks.v1",checks:checks.length,passed:checks,
    scope:"Pure JS synthetic storage relations only; no source-only success fixture.",
    original_reader_calls:0,actual_body_reads:0,network_or_Git_writes_during_checks:0,
    mocked_IO_writes:saved.pins.length+1+largeSaved.pins.length,qualification_transferred:false};
}
