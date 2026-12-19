function reviewWide840LegacyCurrentPhysicalBoundary(input){
"use strict";
const ready=JSON.parse(input.ready_raw),U=new Function(ready.complete_utilities.identity.raw)(),UTF8=new Function(ready.complete_utilities.utf8.raw+"\nreturn createStrictUtf8;")()(),Git=new Function("return ("+ready.complete_utilities.git_identity.raw+");")()(UTF8);
const checks=[];function need(v,label){checks.push({label,pass:!!v});if(!v)throw Error("independent six-seven physical source peer: "+label);}
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pin=raw=>({blob_sha:Git.gitBlob(U.utf8(raw)),...U.identity(raw)});
function full(raw,p,label){need(typeof raw==="string","complete text "+label);const q=pin(raw);need(q.blob_sha===p.blob_sha&&q.bytes===p.bytes&&q.sha256===p.sha256,"whole bytes/SHA/Git "+label);return raw;}
function includes(raw,token,label){need(raw.includes(token),label);}
full(input.ready_raw,input.ready_pin,"reviewed Ready");full(input.roster_raw,input.roster_pin,"reviewed source roster");
const parsed=JSON.parse(input.roster_raw),rows=Array.isArray(parsed)?parsed:parsed.files,by=new Map(),raws=input.complete_raws;
need(Array.isArray(rows)&&rows.length===12,"complete twelve-file source population");
for(const row of rows){need(!by.has(row.path),"unique source path "+row.path);by.set(row.path,full(raws[row.blob_sha],row,row.path));}
const ns="tools/main3870_original840_image_context_v2/",ev="reports/main3870_original840_semantic_v1/image-context-v2/source/";
const I=JSON.parse(by.get(ev+"complete-source-input.json")),proof=JSON.parse(by.get(ev+"source-review.json")),fixed=JSON.parse(by.get(ns+"fixed-inputs.json"));
const P=new Function(I.json_types.raw+"\nreturn createWide840JsonTypes;")()(U),T=new Function(I.public_trace.raw+"\nreturn createWide840PublicTrace;")()(U,P);
for(const [name,row]of Object.entries(I.original_producers)){full(row.raw,row.pin,"embedded "+name);need(full(raws[row.pin.blob_sha],row.pin,"independent full producer "+name)===row.raw,"full embedded/fresh producer equality "+name);}
for(const [name,row]of Object.entries({types:I.json_types,context:I.context_core})){need(full(raws[row.pin.blob_sha],row.pin,"independent "+name)===row.raw,"complete unchanged helper "+name);}
const s=I.original_producers,native=JSON.parse(I.contracts.native.raw),app=JSON.parse(I.contracts.application.raw);
for(const [name,key]of [["native_common","common.py"],["native_source","source.py"],["native_cold","cold.py"]])need(P.valueEqual(U.identity(s[name].raw),native.local_inputs[key]),"native contract binds "+name);
for(const [name,key]of [["application_common","common.py"],["application_admission","build_admission.py"]])need(P.valueEqual(U.identity(s[name].raw),app.local_inputs[key]),"application contract binds "+name);
need(P.valueEqual(U.identity(s.baseline.raw),native.base_inputs["tools/current_runtime/scoped_main_typed_triangle_cold_v1/cold.py"]),"complete legacy checker contract binding");
const producerClauses=[
["baseline",'("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")',"original state has exact six fields"],
["baseline","return raw, dict(**identity(raw), mode=stat.S_IMODE(before.st_mode), stat=state(before))","legacy read embeds original state"],
["baseline",'image, image_fact = read(output / "heptatorch")',"legacy executable uses original reader"],
["baseline",'obj, fact = read(output / (name + ".o"))',"legacy object uses original reader"],
["baseline","return report, dict(executable=image_fact, objects=files)","whole legacy census return"],
["native_source",'old = inputs.module(base / ORIGINAL_COLD, "main3870_unchanged_original_cold_checks"',"complete fixed legacy module import"],
["native_source","return old, supervisor","original module returned"],
["native_cold","check_receipt, check_partition, check_native = old.check_receipt, SOURCE_MODULE.check_partition, old.check_native","cold binds original check_native"],
["native_cold","reports[side], snapshots[side] = check_native(native, contract)","cold actual legacy snapshots"],
["native_cold","physical_build_files=snapshots","cold returns entire legacy physical census"],
["application_admission","builds[side],physical[side]=old.check_native(output,c)","application revalidates original census"],
["application_admission",'physical[side]==cold["physical_build_files"][side]',"application retains entire legacy equality"],
["application_admission",'image_raw,fact=G.read(image,cold["native"])',"application independently reads current image"],
["application_admission",'physical=fact["physical"]',"current image uses actual seven-field map"],
["application_admission","complete_physical_build_files=physical","old census stays separate"],
["application_common",'PHYSICAL=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")',"application actual seven fields"],
["application_common","before.st_nlink==1","application single-link predicate preserved"],
["application_common","state(os.fstat(stream.fileno()))==state(before)","complete descriptor state retained"],
["application_common","state(path.lstat())==state(before) and len(raw)==before.st_size","current full path and EOF size retained"],
["native_common",'STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")',"native Inputs independently retain seven fields"]];
for(const [name,token,label]of producerClauses)includes(s[name].raw,token,label);
const old=full(I.original_image.raw,I.original_image.pin,"original image source"),current=by.get(ns+"image-review.js");
need(proof.complete_original===old&&proof.complete_current===current&&proof.complete_edits.length===4,"complete old/new and exact four edits");
let f=old;
for(const [i,e]of proof.complete_edits.entries()){need(equal(pin(f),e.before_source),"whole forward input "+i);need(f.indexOf(e.before)===e.character_offset&&f.split(e.before).length===2,"unique complete edit "+i);f=f.slice(0,e.character_offset)+e.after+f.slice(e.character_offset+e.before.length);need(equal(pin(f),e.after_source),"whole forward output "+i);}
need(f===current,"whole candidate from exactly four edits");
let global=current,coordinate=current;
for(const e of proof.complete_edits.slice().reverse()){need(global.split(e.after).length===2,"unique global inverse");global=global.replace(e.after,e.before);need(coordinate.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"exact coordinate inverse");coordinate=coordinate.slice(0,e.character_offset)+e.before+coordinate.slice(e.character_offset+e.after.length);need(equal(pin(global),e.before_source)&&equal(pin(coordinate),e.before_source),"both whole intermediate inverse identities");}
need(global===old&&coordinate===old,"both complete source inverses equal original");

need(proof.complete_edits[0].before==="let registry=null,closed=false;\n","helper inserted after original state");
const pairs=[
['same(p.executable.stat,image.physical,"full original executable physical fields");','legacyStat(p.executable.stat,image.physical,"executable/"+side);'],
['same(f.stat,K.originalPhysical("cold/"+side+"/native/"+unit.name+".o"),"all original object stat fields");','legacyStat(f.stat,K.originalPhysical("cold/"+side+"/native/"+unit.name+".o"),"object/"+side+"/"+unit.name);'],
["complete_native_build_reviews:builds,complete_original_phase_terminals:","complete_native_build_reviews:builds,complete_legacy_native_stat_bindings:legacy_stat_bindings,complete_original_phase_terminals:"]];
pairs.forEach((x,i)=>need(proof.complete_edits[i+1].before===x[0]&&proof.complete_edits[i+1].after===x[1],"exact boundary/result edit "+(i+1)));
const helper=current.slice(current.indexOf("function legacyStat("),current.indexOf("function originalJSON("));
for(const [token,label]of [
['T.keys(legacy,fields,',"legacy exact six keys"],
['T.keys(current,fields.concat(["st_nlink"]),',"current exact seven keys"],
['for(const k of fields)T.integer(legacy[k],',"all original exact integers"],
['for(const k of fields.concat(["st_nlink"]))T.integer(current[k],',"all current exact integers"],
['same(legacy,Object.fromEntries(fields.map(k=>[k,current[k]]))',"every shared value compared exactly"],
['complete_original_legacy_stat:legacy,complete_independently_recorded_current_physical:current',"entire original/current maps retained"],
['original_st_nlink_recorded:false,current_st_nlink:current.st_nlink,missing_original_st_nlink_inferred:false',"legacy absence not inferred"]])includes(helper,token,label);
need(!helper.includes("legacy.st_nlink=")&&!helper.includes("current.st_nlink="),"no mutation manufactures link count");
const preserved=[
'K.physical(image.physical,image.identity,image.path);same(image.physical,K.originalPhysical("cold/"+side+"/native/heptatorch"),"entire current image physical row");',
'same(id(root.complete_physical_build_files),phaseReports.cold.physical_build_files_identity,"whole actual native physical census copy");',
'same(v.limits,G.limits,"all original native budgets");',
'need(v.native_bytes<=G.limits.image_bytes,"unchanged complete image byte limit");',
'need(unit.object_bytes<=G.limits.object_bytes,"original per-object byte budget");',
'need(Number.isSafeInteger(v.stack.maximum_path_bytes)&&v.stack.maximum_path_bytes<=G.limits.stack_path_bytes,"actual reported complete native stack bound");',
'need(names.length===130&&root.complete_compared_files.length===130,"all130 full original paired products");',
'const nativeInputs=K.inputMap(root.complete_fixed_inputs);'];
for(const token of preserved)need(old.includes(token)&&current.includes(token),"unchanged predicate "+token);
includes(I.context_core.raw,'(!oneLink||T.integer(x.st_nlink)===1n)',"current single-link guard unchanged");
includes(I.context_core.raw,'physical(row.stat,want,path,false)',"native flat-input seven-field policy unchanged");
includes(I.context_core.raw,'same(row.stat,originalPhysical(rel),"native full stat equals original archive record "+rel)',"native whole archive equality unchanged");

const prior=P.parse(I.complete_original_FAIL.raw,"immutable original FAIL"),error=prior.value.complete_errors[0],legacy=error.detail.actual,observed=error.detail.expected;
const six=["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"],seven=six.concat(["st_nlink"]),exactNS={};
need(prior.value.status==="FAIL_COMPLETE_RECEIVED112_CASE_SEMANTIC_REVIEW"&&prior.value.complete_errors.length===1&&error.stage==="IMAGE_CONTEXT_COMPLETE","original exact failure retained");
need(equal(Object.keys(legacy).sort(),six.slice().sort())&&equal(Object.keys(observed).sort(),seven.slice().sort()),"captured six/seven schemas");
need(P.valueEqual(legacy,Object.fromEntries(six.map(k=>[k,observed[k]]))),"captured shared fields equal exactly");
for(const key of ["st_mtime_ns","st_ctime_ns"]){need(typeof legacy[key]==="object"&&typeof legacy[key].exact_integer==="string","unsafe nanosecond lexeme "+key);need(T.integer(legacy[key])===T.integer(observed[key]),"BigInt nanosecond equality "+key);exactNS[key]=legacy[key].exact_integer;}
need(prior.value.complete_case_outcomes.length===112&&prior.value.complete_case_outcomes.every(x=>x.status==="PASS_COMPLETE_ORIGINAL_CASE_PUBLIC12_WIRE_AND_LIFECYCLE_ONLY")&&prior.value.complete_recomputed_population.difference_count===0,"prior112 outcomes preserved as data only");
need(proof.refusals===18&&proof.original_current_single_link_predicate_preserved===true&&proof.original_native_inputs7_not_changed===true&&proof.legacy_object_link_count_not_inferred===true,"all existing refusal/no-inference results preserved");
const replay=JSON.parse(input.independent_source_replay_raw);
need(input.independent_source_replay_raw===by.get(ev+"author-source-replay.json"),"independent entire source replay byte-equal");
need(replay.status==="PASS_COMPLETE_SOURCE_CORRECTION_REPLAY_ONLY"&&replay.source_checks===87&&replay.helper_checks===271&&replay.required_field_refusals===18,"exact source replay counts");
for(const key of ["actual_context_reads","actual_context_calls","actual_STARTs","whole840_decoder_calls","new_native_or_Torch_executions"])need(replay[key]===0,"zero execution count "+key);
const entry=by.get(ns+"review-context.js"),prep=by.get(ns+"prepare.js"),oldPrep=full(raws[fixed.original_prepare.blob_sha],fixed.original_prepare,"unchanged metadata preparer"),reader=full(raws[fixed.unchanged_stored_reader.blob_sha],fixed.unchanged_stored_reader,"unchanged stored reader"),selected=fixed.complete_context_files;
need(equal(selected.map(x=>x.ordinal),[54,20,19]),"three exact original ordinals");
need(equal(selected.map(x=>x.path),["applications/wide48-8/report.json","applications/wide48-8/outer-context.json","applications/wide48-8/image-admission/report.json"]),"three exact original paths");
need(equal(selected.map(x=>x.identity.bytes),[272057,516,16731102])&&selected.reduce((n,x)=>n+x.identity.bytes,0)===17003675,"three complete contexts total17003675");
for(const row of selected){const r=prior.value.complete_original_report_reads.find(x=>x.ordinal===row.ordinal);need(r&&r.path===row.path&&r.whole_SHA256_and_EOF_verified===true&&P.valueEqual(r.identity,row.identity),"existing context identity "+row.ordinal);}
for(const [key,value]of Object.entries({actual_context_read_authorized:false,actual_context_calls:0,actual_STARTs:0,original_case_body_reads_authorized:0,whole840_decoder_calls_authorized:0,complete_context_bytes:17003675,maximum_original_range_bytes:900000,maximum_encoded_part_cache_bytes:675000,maximum_complete_derived_report_bytes:2097152,storage_parts_maximum_bytes:675000}))need(fixed[key]===value,"fixed scope/limit "+key);

includes(prep,'await prepare(fixedRaw,input.original_fixed_input,readBlobRaw,"prepare-stored-read")',"wrapper retains original metadata prepare mode");
need(!prep.includes(".readFile(")&&!oldPrep.includes(".readFile("),"preparers never read original payload bodies");
includes(oldPrep,'const opened=R.open(resultRaw,input.complete_original_result.whole,payloadIndexRaw,id(input.complete_original_payload_index))',"original receipt and encoded-index binding");
includes(reader,'fact(file.identity,L.maximum_member_bytes,"whole selected file")',"original member budget retained");
includes(reader,'Math.min(file.identity.bytes,at+L.maximum_part_bytes)',"original per-range budget retained");
includes(reader,'same(whole.finish(),file.identity,"complete original whole-file SHA256")',"whole original SHA and EOF retained");
includes(reader,'same(U.identity(bytes),before,"consumer did not mutate restored original range")',"synchronous range callback cannot alter original bytes");
includes(reader,'const cache={ordinal:-1,raw:null}',"single original encoded-part cache");
need(typeof new Function(entry+"\nreturn reviewWide840CorrectedImageContext;")()==="function"&&typeof new Function(prep+"\nreturn prepareWide840ImageContextV2;")()==="function","entry and prepare compiled only, never invoked");
const entryClauses=[
['authorization==="ROOT_REVIEWED_WIDE840_IMAGE_CONTEXT_ONLY_V2"',"explicit future authorization required"],
['args.loadState(prefix+"STATE")==null',"single-call guard rejects restart"],
['state.IO.push(row);sync();',"read attempt recorded before awaited IO"],
['45000',"bounded immutable-read timeout"],
['need(p.blob_sha===sha,"whole actual Git content")',"immutable read checks actual whole Git ID"],
['row.state="FAILED_OR_UNKNOWN_READ"',"unknown failed read preserved"],
['const startRaw=pinRaw(await read(args.STARTPin.blob_sha',"actual remote START readback required"],
['same(start.complete_context_files,selected',"START binds every original path and identity"],
['same(start.prior_semantic_FAIL,args.priorResultPin',"START binds original failure"],
['state.stage="START_REMOTE_FULL_READ_BACK"',"durable START stage retained"],
['const master=await json(selected[0]),outer=await json(selected[1])',"two fixed bounded context JSON reads"],
['maximum_document_bytes:f.identity.bytes',"third complete original document bound"],
['(bytes,range)=>projector.feed(bytes,range)',"third original document consumed by bounded ranges"],
['image.complete_legacy_native_stat_bindings.length===128',"two executable and126 object legacy rows"],
['state.original_file_calls===3&&state.original_files_completed===3&&state.original_file_bytes===17003675',"attempts/completions and whole byte count exact"],
['same(image.context,outer.context',"full original context equality"],
['same(image.images,master.images',"full original master image equality"],
['complete_token_errors:tokenErrors,complete_finish_error:finishError',"all token and final errors preserved"],
['prior112_numeric_outcomes_reexecuted:false',"prior112 numeric outcomes not rerun"],
['overall_original_FAIL_rewritten:false',"original total FAIL never rewritten"],
['private_Owner_memory_bytes_received:false,actual_ELF_bytes_received:false',"unreceived private/ELF boundaries retained"],
['complete_read_IO:state.IO',"all immutable read results retained"],
['need(callback===undefined',"synchronous capture requirement"]
];
for(const [token,label]of entryClauses)includes(entry,token,label);
need(entry.indexOf('state.stage="START_REMOTE_FULL_READ_BACK"')<entry.indexOf('const master=await json(selected[0])'),"verified remote START before any original context body");
need(entry.indexOf('args.saveState(prefix+"COMPLETE_RETURN_RAW",raw)')<entry.indexOf('need(identity.bytes<=2097152'),"entire returned raw saved before output-limit refusal");
need(entry.indexOf('need(identity.bytes<=2097152')<entry.indexOf("const callback=args.capture("),"output cap precedes external capture");
need(!entry.includes("createBlob")&&!entry.includes("create_blob")&&!entry.includes("exec_command"),"entry has no output mutation or external process tool");
const sources=rows.map(r=>({path:r.path,blob_sha:r.blob_sha,bytes:r.bytes,sha256:r.sha256}));
return{schema:"heptatorch.main3870.image-boundary.independent-finite-peer.v1",status:"PASS_FINITE_SOURCE_INTERFACE_REVIEW_ONLY",checks:checks.length,complete_checks:checks,confirmed_production_blockers:[],complete_subject_ready:input.ready_pin,complete_subject_roster:input.roster_pin,complete_subject_source_files:sources,complete_independent_additional_source_reads:input.additional_source_pins,source_only_replay:{identity:pin(input.independent_source_replay_raw),checks:replay.source_checks,helper_checks:replay.helper_checks,refusals:replay.required_field_refusals,complete_raw_equal:true,complete_fresh_read_roster:replay.complete_source_reads},source_producer_semantics:{legacy_fields:six,current_fields:seven,complete_legacy_chain:["baseline.state","baseline.read","baseline.check_native","native_cold.old.check_native","application_admission.old.check_native"],current_chain:["application_common.PHYSICAL","application_common.read","image.physical"],legacy_link_count_recorded:false,missing_legacy_link_count_inferred:false,current_application_single_link_required:true,current_native_inputs_seven_fields_unchanged:true,object_link_policy_unchanged:true},complete_source_edits:proof.complete_edits,whole_forward_and_both_inverse_sources_equal:true,all_unmodified_predicates_preserved_by_complete_source_inverse:true,exact_captured_nanosecond_lexemes:exactNS,whole_original_failure:I.complete_original_FAIL.pin,future_context_scope:{complete_files:selected,complete_bytes:17003675,authorization:fixed.required_authorization,single_call_guard:true,remote_complete_START_before_payload:true,maximum_original_range_bytes:900000,maximum_encoded_part_cache_bytes:675000,maximum_complete_report_bytes:2097152,source_review_does_not_authorize_actual_execution:true},limitations:["Only complete source and the already captured failure rows were inspected.","The unchanged source-only replay was executed; both future entry functions were only compiled.","No START, original context body, original840 decoder, ZIP/TAR, Python, native process or Torch was executed.","This peer does not qualify the future corrected context or replace the original overall FAIL.","No original current7 predicate, application nlink1 requirement, numeric case, Owner predicate or budget was changed."],actual_STARTs:0,actual_context_body_reads:0,actual840_decoder_calls:0,new_native_or_Torch_executions:0,reference_writes:0};
}
