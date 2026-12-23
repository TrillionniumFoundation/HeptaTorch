"use strict";
/* Pure offline planner. It has no network, filesystem, Git-ref, process, or CI API.
 * No output files are returned until all real36 source bodies and provenance pass.
 * The caller supplies the fixed verified identity helper and a read-only pin reader.
 */
function createRetained36Binder(H) {
  const P = {"schema":"heptatorch.retained36.binding-policy.v1","repository":"TrillionniumFoundation/HeptaTorch","source_commit":"31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457","wheel_git_commit":"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","base":{"loader":{"path":"continuation/upstream_source_transport_v1/retained-source-custody-v1/loader-v1/load_retained.py","blob_sha":"b74eb402c8385ec03004a3ffc0d51312cda514e0","bytes":39976,"sha256":"f498d890ef0e733f8064fae2b25e6643a67728174c6270f3de168973815b534c"},"inventory":{"path":"continuation/upstream_source_transport_v1/retained-source-custody-v1/loader-v1/inventory-blocked.json","blob_sha":"68f026501c67537174ba76da0f3853f49b06dcdb","bytes":42449,"sha256":"134679e875417b31984b1274082fff8589017291f3a747f11a25154690f69479"},"source_input":{"path":"continuation/upstream_source_transport_v1/retained-source-custody-v1/loader-v1/source-input-blocked.json","blob_sha":"fd9279ee626acf4d65b751881148750796e2c8b4","bytes":12812,"sha256":"37015e6834e8980770953f195a33594051cf004ce8f9fd2c52dc1c678ae79e49"}},"target":"continuation/upstream_source_transport_v1/retained-source-custody-v1/loader-v1/complete36-v1","missing":[{"upstream_path":"torch/csrc/utils/invalid_arguments.cpp","expected":{"bytes":13289,"sha256":"31d6fe246f7ab5ec07e8b65cabee7d48e7d4993194387dcbc2349c9457bc85b5"},"body_path":"continuation/upstream_source_transport_v1/retained-source-custody-v1/loader-v1/complete36-v1/retained/torch/csrc/utils/invalid_arguments.cpp","receipt_path":"continuation/upstream_source_transport_v1/retained-source-custody-v1/loader-v1/complete36-v1/acquisition/attempt-01.json"},{"upstream_path":"torch/csrc/Dtype.h","expected":{"bytes":874,"sha256":"c454705d9500c11ab4c6553179a335690960bf540d8e425e5963a43e454437a2"},"body_path":"continuation/upstream_source_transport_v1/retained-source-custody-v1/loader-v1/complete36-v1/retained/torch/csrc/Dtype.h","receipt_path":"continuation/upstream_source_transport_v1/retained-source-custody-v1/loader-v1/complete36-v1/acquisition/attempt-02.json"},{"upstream_path":"torch/csrc/DynamicTypes.cpp","expected":{"bytes":3914,"sha256":"eef056d52af89ef02e207aa7c49a9fc3e0a1e6b85bd4feb2e0cd196131af2247"},"body_path":"continuation/upstream_source_transport_v1/retained-source-custody-v1/loader-v1/complete36-v1/retained/torch/csrc/DynamicTypes.cpp","receipt_path":"continuation/upstream_source_transport_v1/retained-source-custody-v1/loader-v1/complete36-v1/acquisition/attempt-03.json"}],"required_files":36,"required_bytes":1234365,"base_files":33,"base_bytes":1216288,"base_runtime_inputs":31,"base_runtime_input_bytes":1707620,"complete_runtime_inputs":38,"complete_with_loader_inputs":39,"source_pairs":44,"physical_files":88,"physical_source_bytes":2627098,"input_limit":1048576,"total_read_limit":8388608,"supervisor_seconds":900,"output_limit":4194304};
  function freeze(value) { if(value && typeof value === "object"){ for(const v of Object.values(value))freeze(v); Object.freeze(value); } return value; }
  freeze(P);
  const check = (ok, message) => { if (!ok) throw Error("retained36: " + message); };
  check(H && typeof H.identity === "function" && typeof H.utf8 === "function", "fixed identity helper");
  function canon(v) {
    if (v === null || typeof v !== "object") return JSON.stringify(v);
    if (Array.isArray(v)) return "[" + v.map(canon).join(",") + "]";
    return "{" + Object.keys(v).sort().map(k => JSON.stringify(k)+":"+canon(v[k])).join(",") + "}";
  }
  const same = (a,b) => canon(a) === canon(b);
  function utf8(raw) {
    check(typeof raw === "string", "whole UTF8 string required");
    for (let i=0;i<raw.length;i++) {
      const c=raw.charCodeAt(i);
      if(c>=0xD800&&c<=0xDBFF){check(i+1<raw.length,"unpaired high surrogate");const d=raw.charCodeAt(++i);check(d>=0xDC00&&d<=0xDFFF,"unpaired high surrogate");}
      else check(!(c>=0xDC00&&c<=0xDFFF),"unpaired low surrogate");
    }
    return raw;
  }
  function path(s) {
    check(typeof s==="string"&&s.length>0&&!s.startsWith("/")&&!s.includes("\\")&&!s.includes("\0")
      &&s.split("/").every(p=>p&&p!=="."&&p!==".."),"canonical relative pin path");
    return s;
  }
  function pin(p) {
    check(p&&typeof p==="object"&&!Array.isArray(p)
      &&same(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"]),"exact whole pin fields");
    path(p.path);check(/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)
      &&Number.isSafeInteger(p.bytes)&&p.bytes>0&&p.bytes<=P.input_limit,"bounded three-identity pin");
    return p;
  }
  function point(v, selectors) {
    check(Array.isArray(selectors)&&selectors.length>0&&selectors.length<=16,"nonempty bounded receipt selector");
    for(const k of selectors){
      check((typeof k==="string"&&k.length>0&&!["__proto__","prototype","constructor"].includes(k))
        ||(Number.isSafeInteger(k)&&k>=0),"safe receipt selector");
      check(v!==null&&typeof v==="object"&&Object.prototype.hasOwnProperty.call(v,k),"receipt selector exists");
      v=v[k];
    }
    return v;
  }
  function time(s) {
    check(typeof s==="string", "literal UTC request time");
    const m=/^(\d{4})-(\d{2})-(\d{2})(T| )(\d{2}):(\d{2}):(\d{2})(?:\.(\d{1,6}))?(Z| UTC)$/.exec(s);
    check(m!==null, "literal UTC request time");
    const year=Number(m[1]),month=Number(m[2]),day=Number(m[3]);
    const hour=Number(m[5]),minute=Number(m[6]),second=Number(m[7]);
    check(year>=1&&year<=9999&&month>=1&&month<=12, "valid UTC calendar year and month");
    const leap=year%4===0&&(year%100!==0||year%400===0);
    const days=[31,leap?29:28,31,30,31,30,31,31,30,31,30,31,30,31];
    check(day>=1&&day<=days[month-1], "valid UTC calendar day");
    check(hour>=0&&hour<=23&&minute>=0&&minute<=59&&second>=0&&second<=59,
      "valid UTC clock fields");
    const priorYear=BigInt(year-1);
    const priorYearDays=365n*priorYear+priorYear/4n-priorYear/100n+priorYear/400n;
    const priorMonthDays=days.slice(0,month-1).reduce((sum,n)=>sum+n,0);
    const ordinal=priorYearDays+BigInt(priorMonthDays+day-1);
    const fraction=BigInt((m[8]||"").padEnd(6,"0"));
    return (((ordinal*24n+BigInt(hour))*60n+BigInt(minute))*60n+BigInt(second))*1000000n+fraction;
  }
  function unique(pins) {
    const out=[],m=new Map();
    for(const p of pins){pin(p);if(m.has(p.path))check(same(m.get(p.path),p),"same-path immutable pin conflict");else{m.set(p.path,p);out.push(p);}}
    return out;
  }
  function runtimePins(inv, invPin) {
    return unique([invPin,inv.original_transport_input,...inv.original_source_pins,
      inv.retrieval_provenance,...inv.provenance_files,...inv.fixed_sources.filter(r=>r.source!==null).map(r=>r.source.pin)]);
  }
  function json(raw) { utf8(raw); return JSON.parse(raw); }
  function make(pathname, raw) {
    path(pathname);utf8(raw);const id=H.identity(raw);check(id.bytes<=P.input_limit,"generated file1MiB bound");
    return {pin:{path:pathname,...id},raw};
  }
  const jsonFile = (pathname,value) => make(pathname,JSON.stringify(value,null,2)+"\n");
  function replaceOne(raw, oldText, newText) {
    check(oldText.length>0&&raw.split(oldText).length===2,"single complete literal forward anchor");
    const out=raw.replace(oldText,newText);
    check(newText.length>0&&out.split(newText).length===2&&out.replace(newText,oldText)===raw,"single complete literal inverse");
    return out;
  }
  function renderLoader(original, inventoryPin) {
    const lines=original.split("\n"),matched=lines.filter(s=>s.startsWith("INVENTORY = json.loads("));
    check(matched.length===1,"one original INVENTORY literal");
    const encoded=matched[0].slice("INVENTORY = json.loads(".length,-1);
    check(same(JSON.parse(JSON.parse(encoded)),P.base.inventory),"original inventory literal identity");
    const oldDoc='"""Retained Git source custody, distinct from the original live HTTP capture.\n\nThis version is deliberately bound to an incomplete 33/36 inventory. It may\ninspect and test that inventory; materialize() must fail before creating legacy\ncompatibility reports. No network operation is implemented here.\n"""';
    const newDoc='"""Retained Git source custody, distinct from the original live HTTP capture.\n\nThe inventory is explicitly pinned. All36 complete original source bodies must\npass admission before compatibility reports or any source output are created.\nNo network operation is implemented here. Numerical qualification stays held.\n"""';
    const newLine="INVENTORY = json.loads("+JSON.stringify(JSON.stringify(inventoryPin))+")";
    const edits=[{old:oldDoc,new:newDoc},{old:matched[0],new:newLine}];
    let out=original;for(const e of edits)out=replaceOne(out,e.old,e.new);
    let inverse=out;for(const e of [...edits].reverse())inverse=replaceOne(inverse,e.new,e.old);
    check(inverse===original,"whole original loader restored");
    const at=original.indexOf("\ndef need("),after=out.indexOf("\ndef need(");
    check(at>0&&after>0&&original.slice(at)===out.slice(after),"every complete original function and main guard unchanged");
    check(original.includes("CAPTURE_DEADLINE_SECONDS = 900")&&out.includes("CAPTURE_DEADLINE_SECONDS = 900"),"900 supervisor preserved");
    return {raw:out,edits,unchanged_function_tail:H.identity(original.slice(at)),
      function_names:[...original.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)].map(x=>x[1])};
  }
  function inspectBase(raw) {
    utf8(raw);check(same(H.identity(raw),{blob_sha:P.base.loader.blob_sha,bytes:P.base.loader.bytes,sha256:P.base.loader.sha256}),"base whole loader");
    const probePin={...P.base.inventory,path:P.target+"/proof-only-unpublished-inventory.json"};
    const probe=renderLoader(raw,probePin);
    return {status:"PASS_LITERAL_RENDERER_ONLY",base:P.base.loader,round_trip:true,unchanged_function_tail:probe.unchanged_function_tail,
      function_names:probe.function_names,actual36_admission:false,production_files_created:0};
  }
  async function prepare(request, reader) {
    check(request&&same(Object.keys(request).sort(),["bindings","schema","source_commit"]),"closed binding request");
    check(request.schema==="heptatorch.retained36.binding-request.v1"&&request.source_commit===P.source_commit,"fixed request schema/commit");
    check(Array.isArray(request.bindings)&&request.bindings.length===3,"exact three binding rows");
    const rowKeys=["body_pin","expected","receipt_completed_at_path","receipt_pin","receipt_request_path","receipt_requested_at_path","receipt_response_path","upstream_path"];
    for(let i=0;i<3;i++){const r=request.bindings[i],m=P.missing[i];
      check(r&&same(Object.keys(r).sort(),rowKeys)&&r.upstream_path===m.upstream_path&&same(r.expected,m.expected),"exact ordered missing-body contract");
      for(const key of ["body_pin","receipt_pin"])if(r[key]!==null)pin(r[key]);
      if(r.body_pin!==null)check(r.body_pin.path===m.body_path&&r.body_pin.bytes===m.expected.bytes&&r.body_pin.sha256===m.expected.sha256,"fixed actual body destination and expected identity");
      if(r.receipt_pin!==null)check(r.receipt_pin.path===m.receipt_path,"fixed whole tool-receipt destination");
    }
    const incomplete=request.bindings.filter(r=>r.body_pin===null||r.receipt_pin===null||r.receipt_request_path===null
      ||r.receipt_response_path===null||r.receipt_requested_at_path===null||r.receipt_completed_at_path===null);
    if(incomplete.length)return {status:"HELD_MISSING_COMPLETE_BINDINGS",files:[],missing:incomplete.map(r=>r.upstream_path),
      source_materialization_eligible:false,production_files_created:0,upstream_requests:0,actual_native:false,actual_Torch:false};
    check(typeof reader==="function","read-only exact-pin reader required after complete bindings");
    const values=new Map(),pins=new Map();let readBytes=0;
    async function read(p) {
      pin(p);if(pins.has(p.path)){check(same(pins.get(p.path),p),"read-set path conflict");return values.get(p.path);}
      const raw=utf8(await reader(p)),id=H.identity(raw);
      check(same(id,{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole supplied UTF8 three-identity read: "+p.path);
      readBytes+=id.bytes;check(readBytes<=P.total_read_limit,"bounded complete planner input");
      pins.set(p.path,p);values.set(p.path,raw);return raw;
    }
    const acquisitions=[],newBodies=new Map(),newInputFiles=[];
    for(let i=0;i<3;i++){
      const r=request.bindings[i],raw=await read(r.body_pin),receiptRaw=await read(r.receipt_pin),receipt=json(receiptRaw);
      const args=point(receipt,r.receipt_request_path),response=point(receipt,r.receipt_response_path);
      check(args&&typeof args==="object"&&!Array.isArray(args),"original request object");
      check(Object.keys(args).every(k=>["repository_full_name","path","ref","encoding","start_line","end_line"].includes(k))
        &&args.repository_full_name==="pytorch/pytorch"&&args.path===r.upstream_path&&args.ref===P.source_commit
        &&(args.encoding===undefined||args.encoding==="utf-8")&&(args.start_line===undefined||args.start_line===null)
        &&(args.end_line===undefined||args.end_line===null),"one original full UTF8 fixed-commit connector request");
      check(response&&typeof response==="object"&&response.isError!==true&&response.structuredContent
        &&response.structuredContent.content===raw&&response.structuredContent.sha===r.body_pin.blob_sha
        &&response.structuredContent.encoding==="utf-8"&&response.structuredContent.git_lfs_pointer!==true,"complete successful original tool response equals whole body");
      const started=point(receipt,r.receipt_requested_at_path),ended=point(receipt,r.receipt_completed_at_path);
      check(time(ended)>=time(started),"actual request time ordering");
      newBodies.set(r.upstream_path,{raw,pin:r.body_pin});
      newInputFiles.push({pin:r.body_pin,raw},{pin:r.receipt_pin,raw:receiptRaw});
      acquisitions.push({upstream_path:r.upstream_path,source_commit:P.source_commit,identity:H.identity(raw),
        tool:"mcp__codex_apps__github_fetch_file",request:args,requested_at_utc:started,completed_at_utc:ended,
        whole_original_tool_receipt:r.receipt_pin,selectors:{request:r.receipt_request_path,response:r.receipt_response_path,requested:r.receipt_requested_at_path,completed:r.receipt_completed_at_path},
        full_response_equals_retained_body:true});
    }
    const originalLoader=await read(P.base.loader),base=json(await read(P.base.inventory)),sourceInput=json(await read(P.base.source_input));
    check(base.status==="BLOCKED_THREE_COMPLETE_BODIES_MISSING"&&base.available_unique_files===P.base_files
      &&base.available_unique_bytes===P.base_bytes&&base.materialization_admitted===false,"fixed blocked baseline");
    check(base.source_commit===P.source_commit&&base.wheel_git_commit===P.wheel_git_commit
      &&base.required_unique_files===36&&base.required_unique_bytes===P.required_bytes&&base.complete_original_pair_count===44
      &&base.complete_original_physical_source_file_count===88,"original complete source population");
    check(same(sourceInput.loader,P.base.loader)&&same(sourceInput.inventory,P.base.inventory)
      &&sourceInput.expected_original_controls===35&&sourceInput.expected_retained_controls===13
      &&sourceInput.production_materialization_admitted===false,"unchanged original35 plus blocked13 input");
    const basePins=runtimePins(base,P.base.inventory);
    check(basePins.length===P.base_runtime_inputs&&basePins.reduce((s,p)=>s+p.bytes,0)===P.base_runtime_input_bytes,"original31 runtime input closure");
    for(const p of basePins)await read(p);
    const transport=json(values.get(base.original_transport_input.path)),expected=new Map(),order=[];
    let pairCount=0;
    for(const [kind,count] of [["reference",15],["properties",23],["object",6]]){
      const p=transport.agreements[kind];check(pins.has(p.path)&&same(pins.get(p.path),p),"original agreement role pin");
      const agreement=json(values.get(p.path));
      check(agreement.source_commit===P.source_commit&&agreement.wheel_git_commit===P.wheel_git_commit
        &&Array.isArray(agreement.files)&&agreement.files.length===count&&new Set(agreement.files.map(r=>r.path)).size===count,"whole original agreement");
      pairCount+=agreement.files.length;
      for(const r of agreement.files){const fact={bytes:r.bytes,sha256:r.sha256};if(expected.has(r.path))check(same(expected.get(r.path),fact),"same overlapping original source");else{expected.set(r.path,fact);order.push(r.path);}}
    }
    check(pairCount===44&&expected.size===36&&same(base.fixed_sources.map(r=>r.upstream_path),order),"original44-pair / unique36 order");
    const oldProvenance=json(values.get(base.retrieval_provenance.path));
    check(oldProvenance.required_unique_files===36&&oldProvenance.complete_unique_files===33
      &&oldProvenance.complete_unique_bytes===P.base_bytes&&oldProvenance.complete_retained_bodies.length===33,"original complete33 provenance");
    const authority=new Map(oldProvenance.complete_retained_bodies.map(r=>[r.upstream_path,r]));check(authority.size===33,"unique original33 provenance");
    const allBodies=new Map(),completeRows=[],nextInventory=json(JSON.stringify(base));
    for(let i=0;i<base.fixed_sources.length;i++){
      const row=base.fixed_sources[i];check(same(row.expected,expected.get(row.upstream_path)),"every original expected body");
      let raw,bodyId;
      if(row.source===null){
        check(newBodies.has(row.upstream_path)&&!authority.has(row.upstream_path),"one actual binding for each missing body");
        const bound=newBodies.get(row.upstream_path);raw=bound.raw;bodyId=H.identity(raw);
        nextInventory.fixed_sources[i].source={kind:"retained_file",pin:bound.pin,body_identity:bodyId};
        completeRows.push({upstream_path:row.upstream_path,identity:bodyId,provider:{kind:"retained_file",pin:bound.pin},
          complete_original_tool_receipt:request.bindings.find(r=>r.upstream_path===row.upstream_path).receipt_pin});
      }else{
        const provider=row.source;check(["retained_file","retained_packet"].includes(provider.kind),"original provider kind");
        raw=values.get(provider.pin.path);check(typeof raw==="string","whole provider in original closure");
        if(provider.kind==="retained_packet"){
          const packet=json(raw),item=packet.files[provider.row];
          check(packet.source_commit===P.source_commit&&packet.wheel_git_commit===P.wheel_git_commit&&item
            &&item.path===row.upstream_path&&item.whole_bytes_equal===true&&item.git_blob===provider.body_identity.blob_sha
            &&item.wheel_git_blob===provider.body_identity.blob_sha,"complete original packet body provenance");
          raw=utf8(item.content);
        }
        bodyId=H.identity(raw);
        check(same(bodyId,provider.body_identity)&&authority.has(row.upstream_path)&&same(authority.get(row.upstream_path).identity,bodyId),"exact whole original33 body and provenance");
        completeRows.push(authority.get(row.upstream_path));
      }
      check(bodyId.bytes===row.expected.bytes&&bodyId.sha256===row.expected.sha256,"all36 whole real bodies, no expected-data substitute");
      allBodies.set(row.upstream_path,raw);
    }
    check(allBodies.size===36&&[...allBodies.values()].reduce((s,r)=>s+H.identity(r).bytes,0)===P.required_bytes,"all36 /1234365 before any candidate file list");
    const provenance=jsonFile(P.target+"/provenance-complete.json",{schema:"heptatorch.fixed-upstream.complete-retained-source-provenance.v1",
      status:"COMPLETE_RETAINED36_PHYSICAL_SOURCE_ONLY",required_unique_files:36,complete_unique_files:36,complete_unique_bytes:P.required_bytes,
      source_commit:P.source_commit,wheel_git_commit:P.wheel_git_commit,base_retained_provenance:base.retrieval_provenance,
      original_provenance_files:base.provenance_files,complete_retained_bodies:completeRows,new_complete_acquisitions:acquisitions,
      fresh_HTTP_by_planner:false,original_failed_HTTP_sessions_reclassified:false,actual_native:false,actual_Torch:false,numerical_qualification:false});
    nextInventory.status="COMPLETE_RETAINED_SOURCE_INVENTORY";nextInventory.available_unique_files=36;
    nextInventory.available_unique_bytes=P.required_bytes;nextInventory.materialization_admitted=true;
    nextInventory.retrieval_provenance=provenance.pin;
    nextInventory.provenance_files=unique([...base.provenance_files,...request.bindings.map(r=>r.receipt_pin)]);
    check(same(nextInventory.claims,base.claims)&&same(nextInventory.original_verify_functions,base.original_verify_functions)
      &&same(nextInventory.original_source_pins,base.original_source_pins),"original complete claims/verifiers/source roles preserved");
    const inventory=jsonFile(P.target+"/inventory-complete.json",nextInventory);
    const rendered=renderLoader(originalLoader,inventory.pin),loader=make(P.target+"/load_complete_retained.py",rendered.raw);
    const runtime=runtimePins(nextInventory,inventory.pin);check(runtime.length===P.complete_runtime_inputs,"exact complete38 runtime context");
    const fixed=unique([loader.pin,...runtime]);check(fixed.length===P.complete_with_loader_inputs,"exact39 loader closure");
    const closure=jsonFile(P.target+"/input-closure-complete.json",{schema:"heptatorch.fixed-upstream.complete-retained-loader-input.v1",
      status:"CANDIDATE_SOURCE_CUSTODY_REQUIRES_ACTUAL_SOURCE_RUN",loader:loader.pin,inventory:inventory.pin,files:fixed,
      physical_files_including_this_input:40,unique_source_files:36,unique_source_bytes:P.required_bytes,logical_pairs:44,
      original_physical_source_files:88,original_physical_source_bytes:P.physical_source_bytes,supervisor_seconds:900,
      maximum_output_bytes:P.output_limit,original35_and_blocked13_input:P.base.source_input,original35_and_blocked13_unchanged:true,
      materialization_eligible_only_for_retained_source:true,workflow_activation:false,production_activation:false,
      actual_HTTP_by_planner:false,actual_native:false,actual_Torch:false,numerical_qualification:false,
      next_required_gate:"Root current-tree collision review and actual SOURCE run with original35, unchanged blocked13, complete36/88, original three verifiers,900 supervisor and both stream EOF."});
    const derivation=jsonFile(P.target+"/loader-pin-derivation.json",{schema:"heptatorch.retained36.loader-literal-derivation.v1",
      before:P.base.loader,after:loader.pin,edits:rendered.edits,whole_inverse: H.identity(originalLoader),
      unchanged_function_tail:rendered.unchanged_function_tail,function_names:rendered.function_names,
      original35_and_blocked13_unchanged:true,original900_supervisor_unchanged:true,actual36_execution:false});
    const files=[...newInputFiles,provenance,inventory,loader,closure,derivation];
    check(new Set(files.map(f=>f.pin.path)).size===files.length&&files.length===11,"eleven exact candidate paths");
    const prior=new Set([...basePins.map(p=>p.path),P.base.loader.path,P.base.source_input.path]);
    check(files.every(f=>!prior.has(f.pin.path)),"original input paths never overwritten");
    for(const f of files)check(same(H.identity(f.raw),{blob_sha:f.pin.blob_sha,bytes:f.pin.bytes,sha256:f.pin.sha256}),"final whole candidate identity");
    return {status:"CANDIDATE_COMPLETE36_RETAINED_SOURCE_ONLY",files,read_inputs:[...pins.values()],read_input_bytes:readBytes,
      closure:closure.pin,source_materialization_eligible:true,production_files_created:0,workflow_activation:false,
      production_activation:false,upstream_requests:0,actual_native:false,actual_Torch:false,numerical_qualification:false,
      remaining_gate:"Actual root-reviewed same-job SOURCE qualification; this pure plan does not execute materialize."};
  }
  return Object.freeze({prepare,inspectBase,policy:P});
}
