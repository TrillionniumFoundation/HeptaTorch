async function reviewDptrMetadataHostSource(input,U,G) {
  "use strict";
  const runtime=input.runtime,original=input.original;
  const parse=new Function(runtime.json)(),UTF8=new Function(runtime.utf8+";return createStrictUtf8();")();
  const S=new Function(runtime.support+";return createDptrMetadataSupport;")()(U,parse,UTF8,G);
  const fixed=S.parse(input.fixedRaw,"source fixed inputs").value,profile=S.parse(input.profileRaw,"source profile").value;
  const checks=[],controls=[];
  function check(ok,label,detail=null){if(!ok)throw Error("dptr SOURCE review: "+label);checks.push({number:checks.length+1,label,detail});}
  function same(a,b,label){check(S.canonical(a)===S.canonical(b),label,{complete_value:a});}
  for(const p of profile.complete_runtime_sources){S.whole(runtime[p.alias],p,"whole runtime "+p.alias);check(true,"complete immutable runtime "+p.alias,{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});}
  for(const p of fixed.complete_inputs){S.whole(original[p.alias],p,"whole original source "+p.alias);check(true,"complete fixed original "+p.alias,{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});}
  function body(text,name){const a=text.indexOf("def "+name+"(");check(a>=0,"original function exists "+name);const b=text.indexOf("\ndef ",a+1);return text.slice(a,b<0?undefined:b);}
  function group(text,anchor,open,close) {
    const a=text.indexOf(anchor);check(a>=0&&text.indexOf(anchor,a+1)<0,"unique complete constructor "+anchor);
    const start=anchor.endsWith(open)?a+anchor.length-1:text.indexOf(open,a);let depth=0,quote=null,escape=false;
    for(let i=start;i<text.length;i++){
      const c=text[i];
      if(quote!==null){if(escape)escape=false;else if(c==="\\")escape=true;else if(c===quote)quote=null;continue;}
      if(c==="'"||c==='"'){quote=c;continue;}
      if(c===open)depth++;else if(c===close&&--depth===0)return{text:text.slice(start+1,i),whole:text.slice(start,i+1),start,end:i+1};
    }
    throw Error("incomplete original constructor "+anchor);
  }
  function split(text) {
    const result=[];let at=0,quote=null,escape=false,depth=0;
    for(let i=0;i<text.length;i++){const c=text[i];if(quote!==null){if(escape)escape=false;else if(c==="\\")escape=true;else if(c===quote)quote=null;continue;}if(c==="'"||c==='"'){quote=c;continue;}if("([{".includes(c))depth++;else if(")]}".includes(c))depth--;else if(c===","&&depth===0){result.push(text.slice(at,i));at=i+1;}}
    result.push(text.slice(at));return result.filter(x=>x.trim());
  }
  function pyKeys(text,anchor) {return split(group(text,anchor,"(",")").text).map(x=>{const m=/^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=/.exec(x);check(m!==null,"entire original named field "+x.trim().slice(0,70));return m[1];});}
  function jsArray(text,anchor){return JSON.parse(group(text,anchor,"[","]").whole);}
  function jsObject(text,anchor){return split(group(text,anchor,"{","}").text).map(x=>{const m=/^\s*([A-Za-z_][A-Za-z0-9_]*)\s*:/.exec(x);check(m!==null,"complete derived named field "+x.trim().slice(0,70));return m[1];});}
  function fieldJoin(label,left,right){same(left.slice().sort(),right.slice().sort(),label);}
  const receive=original["producer/receive.py"],R=original["producer/original_controller.py"],D=original["producer/original_download.py"],Z=original["producer/original_zip.py"],A=original["producer/original-archive-writer.py"];
  const exportBody=body(R,"export_complete"),exportNative=body(A,"export_reports"),archiveMain=body(A,"main"),splitBody=body(A,"prepare_split_export"),receiveBody=body(receive,"receive"),metadataBody=body(receive,"complete_window_metadata"),mainBody=body(receive,"main"),wholeZip=body(Z,"whole_zip"),zipDirectory=body(Z,"zip_directory");
  fieldJoin("all13 original inventory fields",pyKeys(exportBody,"inventory = dict("),jsArray(runtime.transport,'S.keys(v,["schema"'));
  fieldJoin("all five original whole-file inventory fields",pyKeys(exportBody,"files.append(dict("),jsArray(runtime.transport,"S.keys(row,"));
  fieldJoin("all eight original675k part fields",pyKeys(exportBody,"parts.append(dict("),jsArray(runtime.transport,"S.keys(p,"));
  fieldJoin("all original metadata export terminal fields",pyKeys(exportBody,"receipt = dict("),Object.keys(fixed.terminal));
  fieldJoin("all native report-plan fields",pyKeys(exportNative,"plan = dict("),jsArray(runtime["archive-plan"],"S.keys(plan,"));
  fieldJoin("all original TAR member fields",pyKeys(archiveMain,"roster.append(dict("),jsArray(runtime["archive-plan"],'S.keys(row,["path","identity"'));
  fieldJoin("all original attempted archive result fields",pyKeys(archiveMain,"result = dict("),jsArray(runtime["archive-plan"],"S.keys(archive,"));
  fieldJoin("all preserved original inline failure fields",pyKeys(splitBody,"original_attempt = dict("),jsArray(runtime["window-join"],"S.keys(attempt,"));
  fieldJoin("all complete original index fields",pyKeys(splitBody,"index = dict("),jsArray(runtime["window-join"],"S.keys(index,"));
  fieldJoin("all complete original window EOF fields",pyKeys(splitBody,"eof = dict("),jsArray(runtime["window-join"],"S.keys(eof,"));
  fieldJoin("all complete original window collection fields",pyKeys(splitBody,"result = dict("),jsArray(runtime["window-join"],"S.keys(collection,"));
  fieldJoin("all complete original window row fields",pyKeys(splitBody,"completed.append(dict("),jsArray(runtime["window-join"],"S.keys(row,"));
  fieldJoin("all complete producer result fields independently rebuilt",pyKeys(receiveBody,"result = dict("),jsObject(runtime.semantic,"const expected={"));
  fieldJoin("all complete producer window summary fields",pyKeys(metadataBody,"summary = dict("),jsObject(runtime["window-join"],"const expectedSummary={"));
  fieldJoin("all complete original ZIP report fields",pyKeys(wholeZip,"return dict("),jsArray(runtime["source-zip"],"S.keys(report,"));
  fieldJoin("all complete original ZIP member receipt fields",pyKeys(wholeZip,'complete[row["name"]] = dict('),jsArray(runtime["source-zip"],"S.keys(value,"));
  fieldJoin("all complete original ZIP geometry fields",pyKeys(zipDirectory,"return rows, dict("),jsArray(runtime["source-zip"],"S.keys(g,"));
  const central=pyKeys(zipDirectory,"rows.append(dict(").filter(k=>k!=="name_raw"),local=pyKeys(zipDirectory,"row.update(");
  fieldJoin("all24 retained original central/local metadata fields",central.concat(local),jsArray(runtime["source-zip"],"S.keys(r,"));
  const beforeAnchor=mainBody.indexOf('R.save(output / "source-before.json"'),afterAnchor=mainBody.indexOf('R.save(output / "source-after.json"');
  fieldJoin("all source-before receipt fields",pyKeys(mainBody.slice(beforeAnchor,mainBody.indexOf('\n        R.save(output / "workflow-context.json"',beforeAnchor)),"dict("),jsArray(runtime["source-zip"],"S.keys(before,"));
  fieldJoin("all source-after receipt fields",pyKeys(mainBody.slice(afterAnchor,mainBody.indexOf("\n        print(",afterAnchor)),"dict("),jsArray(runtime["source-zip"],"S.keys(after,"));
  const chunkKeys=pyKeys(body(D,"binary_chunks"),"return [dict(");
  fieldJoin("unchanged strict twelve producer fields",chunkKeys,jsArray(runtime.transport,"const fields="));
  const producerIntended=JSON.parse(group(exportNative,"intended = ","[","]").whole);
  const expectedIntended=producerIntended.slice();
  for(const side of ["a","b"]) {
    for(const leaf of ["build.json","source-admission.json","driver-result.json","stream-build-derivation.json"])expectedIntended.push("streamed-linker/cold-"+side+"/"+leaf);
    for(const leaf of ["build.json","complete-native-argument-derivation.json","relocation-audit.json"])expectedIntended.push("cold/"+side+"/native/"+leaf);
    for(const leaf of ["manifest.json","partition.json"])expectedIntended.push("cold/"+side+"/source/"+leaf);
  }
  const Archive=new Function(runtime["archive-plan"]+";return createDptrArchivePlanReview;")()(S,U);
  same(Archive.intendedPaths(),expectedIntended,"all42 original intended reports and exact original order");
  for(const token of ['root.rglob("*-failure.json")','root.rglob("failure.txt")','root.rglob("controller-failure.txt")','("runner.json", "runner.stdout", "runner.stderr")'])check(exportNative.includes(token),"original whole selection source "+token);
  for(const token of ["leaf.endsWith(\"-failure.json\")",'leaf==="failure.txt"','leaf==="controller-failure.txt"','["runner.json","runner.stdout","runner.stderr"].includes(leaf)'])check(runtime["archive-plan"].includes(token),"matching exact manifest-only selection "+token);
  check(body(R,"stable").includes("before.st_nlink == 1"),"current receiver independent-file link predicate retained");
  check(!body(original["native-common.py"],"read").includes("st_nlink == 1"),"native original read does not require independent nlink1");
  check(runtime["source-zip"].includes('"current independent source physical "+name,true'),"current source physical remains nlink1");
  check(runtime["archive-plan"].includes('S.physical(row.physical,row.identity.bytes,"original archive member physical")'),"archive physical uses original regular nlink>=1 domain");
  for(const side of ["before","after"])for(const kind of ["run","jobs","artifacts"]){
    const name=side+"-"+kind+".json",row=fixed.expected_files.find(x=>x.path===name);
    check(row&&row.parts.length===1,"entire official header is one fixed stream "+name);
    same(row.parts[0].raw_identity,U.identity(original["producer/original-"+kind+".json"]),"full frozen official bytes agree with original complete header "+name);
  }
  const observation=S.parse(input.observationRaw,"frozen SOURCE header observation").value;
  same(observation.streams,fixed.expected_header_streams,"all prior26 complete original stream headers");
  same(observation.ordinary_records,fixed.expected_ordinary_records,"all prior original metadata terminal records");
  check(observation.codec_calls===0&&observation.inventory_or_payload_decoded===false&&observation.actual_host_started===false,"prior actual-codec/START counters remain zero");
  same(fixed.expected_files.map(f=>f.path).filter(p=>!p.endsWith(".json")),profile.original_binary_files,"two arbitrary byte originals excluded from JSON");
  same(fixed.expected_files.reduce((n,f)=>n+f.parts.length,0),25,"all25 original parts");
  same(fixed.expected_files.reduce((n,f)=>n+f.bytes,0)+fixed.terminal.inventory.bytes,3172533,"all fixed raw bytes including inventory");
  same(fixed.expected_header_streams.reduce((n,s)=>n+s.encoded_characters,0),522628,"all fixed encoded characters including inventory");
  check(profile.bounds.original_encoded_global_characters===4194304&&profile.bounds.original_export_files===256&&profile.bounds.original_selected_member_bytes===16777216&&profile.bounds.original_selected_total_bytes===67108864&&profile.bounds.maximum_stream_bytes===1048576,"all original caps unchanged");
  check(runtime.transport.indexOf('kind:"complete-original-raw-part"')<runtime.transport.indexOf('kind:"complete-original-file"'),"every original raw part durable before wholefile completion");
  const pending=S.parse(input.pendingRaw,"complete original source pending result").value;
  check(pending.status==="HOLD_ACTUAL_METADATA_RECEIPT_NOT_STARTED"&&pending.original_job_log_reads_this_preparation===0&&pending.actual_inventory_or_payload_reads===0&&pending.actual_START_reads===0,"real default pending path remains source only");
  same(pending.codec_calls,{decode_base64:0,inflate_zlib:0},"real pending codec counters zero");
  check(pending.actual_metadata_receipt===null&&pending.actual_native_report_population===null&&pending.actual_application_case_population===null&&!pending.native_qualified&&!pending.source_image_qualified&&!pending.full_original_qualification,"no synthetic actual report or population qualification");
  function refused(label,fn){let message=null;try{fn();}catch(e){message=String(e.message);}check(message!==null,"explicit bounded refusal "+label);controls.push({label,outcome:"EXPECTED_REFUSAL",complete_message:message});}
  const physical=parse('{"st_dev":1,"st_ino":2,"st_mode":33188,"st_size":0,"st_mtime_ns":18446744073709551615,"st_ctime_ns":18446744073709551614,"st_nlink":1}').value;
  S.physical(physical,0,"synthetic current physical",true);check(S.canonical(physical).includes("18446744073709551615"),"original unsafe ns integer literal retained");
  const changed=S.clone(physical);changed.st_mtime_ns={exact_integer:"18446744073709551614"};
  refused("one exact nanosecond changed",()=>S.same(physical,changed,"synthetic unchanged physical"));
  const hardlinked=S.clone(physical);hardlinked.st_nlink=2;S.physical(hardlinked,0,"synthetic native original",false);check(true,"original archive hardlink remains permitted");
  refused("current independent input became hardlinked",()=>S.physical(hardlinked,0,"synthetic current",true));
  const missing=S.clone(physical);delete missing.st_nlink;refused("missing seventh physical field",()=>S.physical(missing,0,"synthetic missing physical"));
  const size=S.clone(physical);size.st_size=1;refused("wrong complete physical size",()=>S.physical(size,0,"synthetic wrong physical size"));
  refused("unsafe rounded direct numeric field",()=>S.exactInteger(18446744073709551616,"synthetic rounded integer"));
  refused("absolute selected path",()=>S.relative("/outside","synthetic path"));
  refused("parent component selected path",()=>S.relative("a/../b","synthetic path"));
  const fixtureU8=new Uint8Array([0,255,1]),fixtureLog="EXPLICIT_NON_NATIVE_IO_FIXTURE";
  const fixtureFixed={metadata_run:{run_id:1,job_id:2,head:"NON_NATIVE_SOURCE_CONTROL",attempt:1},whole_log:U.identity(fixtureLog),quotas:{host_maximum_complete_file_bytes:3}};
  const context={execute_actual_metadata_bytes:true,profile_pin:{fixture:"NON_NATIVE_ONLY"},fixed_inputs_pin:{fixture:"NON_NATIVE_ONLY"},bare_input_identity:U.identity("NON_NATIVE_BARE")};
  const makeExecution=new Function(runtime.execution+";return createDptrMetadataExecution;")();
  async function failureFixture(which) {
    const calls={read:0,publish:0,readback:0,decode:0,semantic:0};
    const captures=[],mockIO=[{status:"SYNTHETIC_TOOL_RESPONSE_ONLY",complete_response:{body:"retained full nonnative fixture"}}];
    const primary=Error("SYNTHETIC_PRIMARY_"+which);primary.stack="EXPLICIT_NON_NATIVE_PRIMARY_STACK";
    const captureError=Error("SYNTHETIC_CAPTURE_FAILURE");captureError.stack="EXPLICIT_NON_NATIVE_CAPTURE_STACK";
    const Transport={receive:async(log,c,persist)=>{check(log===fixtureLog,"synthetic log value only");await persist("fixture.bin",fixtureU8,{kind:"complete-original-raw-part"});throw Error("unexpected fixture success");}};
    const Semantic={review:()=>{calls.semantic++;throw Error("semantic control must not execute");}};
    const E=makeExecution(S,U,fixtureFixed,Transport,Semantic),start=E.expectedStart(context);
    const auth={schema:"heptatorch.main3908.dptr-inline.metadata-host-root-authorization.v1",status:"GO_EXACTLY_ONCE_COMPLETE_METADATA",actual_executor:"root",no_original_ZIP_or_TAR_decode:true,no_native_or_Torch_execution:true,profile:context.profile_pin,fixed_inputs:context.fixed_inputs_pin,bare_input_identity:context.bare_input_identity,whole_log:start.whole_log,metadata_run:start.metadata_run,prior_actual_attempt:null};
    const startRaw=S.canonical(start)+"\n",authRaw=S.canonical(auth)+"\n";
    const startPin={blob_sha:G(startRaw,U),...U.identity(startRaw)},authPin={blob_sha:G(authRaw,U),...U.identity(authRaw)};
    const c={...context,execution_start:startPin,root_authorization:authPin};
    const io={readBlobRaw:async pin=>{calls.read++;return pin.blob_sha===startPin.blob_sha?startRaw:authRaw;},capture:r=>{captures.push(r.kind);if(r.kind==="complete-original-publication-or-readback-failure")throw captureError;},snapshot:()=>mockIO,publishOriginal:async()=>{calls.publish++;if(which==="PUBLISH")throw primary;return{identity:U.identity(fixtureU8),fixture:"NON_NATIVE_ONLY"};},readPublished:async()=>{calls.readback++;throw primary;}};
    const result=await E.execute(c,{contract:{}},{},fixtureLog,io);
    check(result.status==="FAIL_COMPLETE_METADATA_ATTEMPT_PRESERVED"&&result.complete_error.message===primary.message&&result.complete_error.stack===primary.stack,"first synthetic IO error preserved "+which);
    same(result.complete_capture_failures,[{name:"Error",message:captureError.message,stack:captureError.stack}],"secondary synthetic capture error retained "+which);
    same(result.complete_IO,mockIO,"entire original synthetic tool response retained "+which);
    check(calls.read===2&&calls.publish===1&&calls.readback===(which==="READBACK"?1:0)&&calls.decode===0&&calls.semantic===0,"no retry/decoder/semantic after synthetic IO failure "+which);
    let second=null;try{await E.execute(c,{contract:{}},{},fixtureLog,io);}catch(e){second=e.message;}
    check(second!==null&&second.includes("one actual attempt"),"local spent guard refuses duplicate synthetic attempt "+which);
    controls.push({label:"NON_NATIVE_"+which+"_AND_CAPTURE_FAILURE",outcome:"EXPECTED_FIRST_ERROR_PRESERVED",complete_first_error:result.complete_error,complete_secondary_errors:result.complete_capture_failures,complete_synthetic_IO:mockIO,calls,duplicate_refusal:second,actual_original_bytes_read:false,actual_START_published:false});
  }
  await failureFixture("PUBLISH");await failureFixture("READBACK");
  const F=makeExecution(S,U,fixtureFixed,{receive:()=>{throw Error("NO ORIGINAL DECODER");}},{review:()=>{throw Error("NO ORIGINAL SEMANTICS");}});
  let IO=0;const missingStart=await F.execute(context,{},{},null,{readBlobRaw:async()=>{IO++;throw Error("NO IO");},capture:()=>{},publishOriginal:async()=>{IO++;},readPublished:async()=>{IO++;},snapshot:()=>[]});
  check(missingStart.status==="FAIL_COMPLETE_METADATA_ATTEMPT_PRESERVED"&&missingStart.stage==="admit-durable-START"&&IO===0,"missing START refuses before frozen-log read/decoding/publication");
  controls.push({label:"MISSING_DURABLE_START",outcome:"EXPECTED_PRE_IO_REFUSAL",complete_message:missingStart.complete_error.message,IO,actual_original_bytes_read:false,actual_START_published:false});
  return {schema:"heptatorch.main3908.dptr-inline.metadata-host-source-review.v1",status:"PASS_COMPLETE_SOURCE_INTERFACES_AND_EXPLICIT_NON_NATIVE_CONTROLS_ONLY",complete_checks:checks,check_count:checks.length,complete_controls:controls,control_count:controls.length,original_current_source_inputs:fixed.complete_inputs.length,unchanged_runtime_dependencies:profile.complete_runtime_sources.length,original_log_reread:false,original_inventory_or_payload_decoded:false,actual_START_published:false,original_native_or_Torch_executed:false,actual_metadata_receipt:null,native_qualified:false,source_image_qualified:false,full_original_qualification:false,original_global_refusal_preserved:true,source_support_checks:S.snapshot()};
}
