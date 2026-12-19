async function reviewBool25Original116(input,U) {
 "use strict";
 const checks=[],controls=[],sourceMappings=[];
 function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw Error("Bool116 SOURCE review: "+label);}
 function sort(x){if(Array.isArray(x))return x.map(sort);if(x&&typeof x==="object")return Object.fromEntries(Object.keys(x).sort().map(k=>[k,sort(x[k])]));return x;}
 const same=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b));
 function bind(raw,pin,label){need(typeof raw==="string"&&same(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),"whole source identity "+label);}
 function rejected(label,fn){let error=null;try{fn();}catch(e){error={name:e.name,message:e.message};}need(error!==null,"specific refusal "+label);controls.push({label,expected:"reject",complete_error:error});}
 need(input.schema==="heptatorch.bool25-original116.source-review-input.v1"&&input.source_only===true&&input.execute_actual_member_decoding===false,"source-only input without actual decode authorization");
 bind(input.complete_profile_raw,input.profile_origin,"profile");bind(input.complete_source_input_raw,input.source_input_origin,"original sources");bind(input.complete_loader_inputs_raw,input.loader_inputs_origin,"loader inputs");
 const profile=JSON.parse(input.complete_profile_raw),original=JSON.parse(input.complete_source_input_raw),manifest=JSON.parse(input.complete_loader_inputs_raw);
 const modules=input.complete_modules,primitives=input.complete_primitives,originals=original.complete_original_sources;
 need(same(Object.keys(modules).sort(),["host.js","owner.js","receive.js","reference.js","semantic.js","support.js","trajectory.js","wire-cas.js"]),"exact eight new whole source files");
 need(same(Object.keys(primitives).sort(),["codec","git_identity","identity","strict_json","utf8","zip_reader"]),"six unchanged whole hosted primitives");
 for(const [name,row]of Object.entries(modules)){bind(row.raw,row.origin,name);new Function(row.raw);need(true,"whole JavaScript syntax "+name);}
 for(const [name,row]of Object.entries(primitives)){bind(row.raw,row.origin,name);need(same(row.origin,profile.primitive_bindings.find(x=>x.key===name)),"fixed original primitive "+name);}
 need(same(manifest.primitives,profile.primitive_bindings)&&manifest.modules.length===7&&manifest.execute_actual_member_decoding===false,"default pending loader population");
 for(const row of manifest.modules)need(same({blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256},{blob_sha:modules[row.name].origin.blob_sha,bytes:modules[row.name].origin.bytes,sha256:modules[row.name].origin.sha256}),"whole loader module pin "+row.name);
 const UTF8=new Function(primitives.utf8.raw+";return createStrictUtf8;")()(),parseJSON=new Function(primitives.strict_json.raw)();
 const codec=new Function(primitives.codec.raw+";return createReceiptZipCodec;")()(),Git=new Function(primitives.git_identity.raw+";return createReceiptGitBlobIdentity;")()(UTF8);
 for(const [name,row]of Object.entries({...modules,...primitives}))need(Git.gitBlob(UTF8.encode(row.raw))===row.origin.blob_sha,"complete immutable Git identity "+name);
 const S=new Function(modules["support.js"].raw+";return createBool25FiniteSupport;")()(U,UTF8,parseJSON,codec);
 const Owner=new Function(modules["owner.js"].raw+";return createBool25OwnerDecoder;")()(S),Wire=new Function(modules["wire-cas.js"].raw+";return createBool25WireAndCAS;")()(S,UTF8);
 const Trajectory=new Function(modules["trajectory.js"].raw+";return createBool25TrajectoryReader;")()(S,UTF8,Wire,Owner);
 const Reference=new Function(modules["reference.js"].raw+";return createBool25ReferenceComparison;")()(S,Owner);
 const Semantic=new Function(modules["semantic.js"].raw+";return createBool25FiniteSemanticReader;")()(S,UTF8,Wire,Owner,Trajectory,Reference);
 need(Object.keys(originals).length===27&&profile.complete_original_source_bindings.length===27,"all27 complete original source inputs");
 for(const row of profile.complete_original_source_bindings){const source=originals[row.role];need(source&&source.path===row.path&&source.blob===row.blob,"whole source role path and Git "+row.role);bind(source.complete_source,row.identity,row.role);need(same(source.identity,row.identity),"recorded original source identity "+row.role);}
 need(originals["fixtures.json"].complete_source===original.complete_fixture&&originals["source-contract.json"].complete_source===original.complete_original_source_contract,"whole original fixture and contract duplicate equality");
 const abi=original.complete_original69_source_ABI,abiRaw=JSON.stringify(sort(abi));
 need(Object.keys(abi).length===69&&same(U.identity(abiRaw),{bytes:220402,sha256:"fef798854a1c44435066d367a91752b2c3ac00829189bb78e494b0604fa35ffc"}),"entire original69 ABI canonical identity");
 for(const [name,body]of Object.entries(abi)){need(typeof body==="string"&&body.startsWith("fn "+name+"(")&&body.endsWith("end\n"),"complete original HIA declaration "+name);need(same(U.identity(body),profile.expected_complete_owner_ABI.complete_functions[name]),"whole original69 expected ABI pin "+name);}
 const lock=JSON.parse(original.complete_original_source_contract).lock;
 need(same(profile.expected_complete_source_binding.source,lock.source)&&same(Owner.SOURCE,lock.source)&&same(profile.expected_complete_source_binding.parent,lock.parent),"original3435 and original3434 identities separated");
 need(same(profile.expected_complete_source_binding.complete_dependency_closure,lock.complete_dependency_closure)&&profile.expected_complete_source_binding.functions===3435,"whole original dependency closure expected report");
 need(profile.expected_complete_source_binding.complete_parent_inverse===true&&profile.expected_complete_source_binding.native_executed===false&&profile.expected_complete_source_binding.Torch_executed===false,"expected source report does not transfer execution");
 for(const [name,row]of [["oracle",original.complete_oracle_source],["oracle-lock",original.complete_oracle_lock],["inventory-lock",original.complete_inventory_lock]])bind(row.raw,row,name);
 const fields=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset_elements","version","requires_grad","is_leaf","is_view","logical_bytes","logical_bytes_hex","storage_bytes_hex"];
 need(same(Owner.FIELDS,fields),"all original14 comparison fields retained");
 need(same(profile.whole_original_ZIP,{bytes:30660103,sha256:"f9fd0dd2229249442d3361290c0dff5f4258a3d363708832ca6f9bf58b10094e"}),"whole fixed original ZIP metadata");
 const structure=profile.complete_original_ZIP_structure,prior=profile.complete_original_member_receipts;
 need(structure.entry_count===209&&structure.entries.length===209&&prior.length===209&&structure.total_uncompressed_bytes===225830476,"all original209 structure and receipt rows");
 const entries=new Map(structure.entries.map(x=>[x.name,x])),old=new Map(prior.map(x=>[x.name,x]));
 need(entries.size===209&&old.size===209,"whole original unique209 member names");
 let total=0;const selected=new Set();
 for(const row of profile.complete_required_members){
  need(!selected.has(row.name)&&!row.name.startsWith("/")&&!row.name.split("/").some(x=>x===""||x==="."||x===".."),"selected canonical unique path "+row.name);selected.add(row.name);
  const entry=entries.get(row.name),previous=old.get(row.name);need(entry&&!entry.directory&&previous&&same(previous.expanded,row.identity)&&entry.uncompressed_bytes===row.identity.bytes,"selected prior whole member identity "+row.name);total+=row.identity.bytes;
 }
 need(selected.size===116&&total===3981850&&profile.member_count===116&&profile.member_bytes===total,"all116 exact selected raw bytes");
 let at=0;
 for(const [i,row]of profile.complete_original_raw_ZIP_parts.entries()){
  need(row.index===i&&row.start===at&&row.end===Math.min(at+675000,profile.whole_original_ZIP.bytes)&&row.raw_identity.bytes===row.end-row.start,"complete consecutive original ZIP range "+i);
  need(row.base64_identity.bytes===4*Math.ceil(row.raw_identity.bytes/3)&&row.base64_identity.bytes<=900000&&/^[0-9a-f]{40}$/.test(row.blob_sha),"canonical base64 whole original part metadata "+i);at=row.end;
 }
 need(profile.complete_original_raw_ZIP_parts.length===46&&at===profile.whole_original_ZIP.bytes,"all46 whole original ZIP ranges cover EOF");
 const fixture=JSON.parse(original.complete_fixture),item=fixture.cases[0],events=JSON.parse(originals["source-public-events.json"].complete_source);
 need(fixture.cases.length===1&&item.plan.public_frames===26&&item.plan.owner_observations===32&&item.plan.refusals===3&&item.plan.tensors===5&&item.plan.release_references===5,"original finite fixture population");
 const math=Reference.independentMath(item);
 need(math.Bool_input_logical_hex==="0000020100ff"&&math.Bool_output_logical_hex==="010100000100"&&math.Bool_output_physical_hex==="010001010000"&&math.I64_output_hex==="fffffffffffffffffeffffffffffffff0000000000000000ffffffffffffff7f","independent exact Bool and I64 source oracle");
 controls.push({label:"original fixture mathematics only",actual_native_executed:false,complete_result:math});
 const handles=Object.fromEntries(Object.entries(events.actual_created_handles).map(([k,v])=>[k,BigInt(v)])),encoded=[];
 for(let i=0;i<25;i++){
  const event=item.plan.complete_noninitial_event_templates[i],expected=events.complete25_events[i],got=Wire.planned(event,item.recipe,handles);
  need(event.ordinal===i&&event.label===expected.label&&event.expected_status===expected.expected_status&&S.hex(got.request)===expected.request_hex,"entire original source request serialization "+i);
  const parsed=Wire.response(S.unhex(expected.response_hex));need(parsed.status===event.expected_status&&parsed.replies.length===(event.expected_status?0:1),"entire original source response parser "+i);
  encoded.push({ordinal:i,label:event.label,request:U.identity(got.request),expected_status:event.expected_status,source_template_only:true});
 }
 need(events.source_handles_used_only_for_encoding_correspondence===true&&events.native_handles_only_from_actual_responses===true,"source template handles are not actual native handles");
 controls.push({label:"complete25 immutable source encodings",complete_result:encoded,actual_native_executed:false});
 const sample=S.unhex(events.complete25_events[0].response_hex),refused=S.unhex(events.complete25_events.find(x=>x.expected_status===7).response_hex);
 rejected("response suffix",()=>Wire.response(S.join([sample,Uint8Array.of(0)])));rejected("truncated response",()=>Wire.response(sample.subarray(0,sample.length-1)));
 rejected("response wrong magic",()=>{const b=new Uint8Array(sample);b[0]^=1;return Wire.response(b);});
 rejected("refusal partial record",()=>Wire.response(S.join([refused,new Uint8Array(32)])));
 const exact=[0n,1n,(1n<<53n)-1n,1n<<53n,(1n<<63n)-1n,1n<<63n,(1n<<64n)-1n],packed=S.pack(exact);
 for(let i=0;i<exact.length;i++)need(S.q(packed,8*i)===exact[i],"exact unsigned64 boundary "+i);
 rejected("u64 overflow",()=>S.pack([1n<<64n]));rejected("negative u64",()=>S.pack([-1n]));rejected("truncated u64",()=>S.q(packed,packed.length-7));
 const exactJSON=parseJSON('{"token":18446744073709551615,"signed":-9223372036854775808}');
 need(S.bigint(exactJSON.value.token)===(1n<<64n)-1n&&S.bigint(exactJSON.value.signed)===-(1n<<63n),"unsafe JSON integers preserved exactly");
 function fakePair(){
  const roles=["bool_input","bool_output","bool_input","i64_output","bool_output"],reference=[],actual=[];
  for(let i=0;i<5;i++){
   const role=roles[i],r=item.recipe[role],width=r.dtype===1?1:r.dtype===2?8:4,count=r.shape.reduce((a,b)=>a*b,1);
   const t={dtype:r.dtype===1?"torch.bool":r.dtype===2?"torch.int64":"torch.float32",element_size:width,shape:[...r.shape],strides:[...r.strides],numel:count,storage_bytes:r.storage_elements*width,storage_offset_elements:r.offset,version:0,requires_grad:false,is_leaf:true,is_view:false,logical_bytes:count*width,logical_bytes_hex:role==="bool_input"?item.recipe.bool_input_logical_hex:r.logical_hex,storage_bytes_hex:r.physical_hex,grad_fn:null,device:"cpu"};
   reference.push({label:item.plan.complete_tensor_observation_labels[i],tensor:t});const a={...t};delete a.device;actual.push({label:item.plan.complete_tensor_observation_labels[i],comparison:a});
  }
  const refusals=["reject-reserved-word4","reject-Bool-non-not-action","reject-F32-bitwise-not"].map(label=>({label,status:7}));
  const negatives=refusals.map(x=>({label:x.label,expected_native_status:x.status}));
  negatives[2]={...negatives[2],actual_exception:{is_RuntimeError:true},actual_all_tensors_unchanged:true,actual_all_tensors_before:{marker:"METADATA_CONTROL_ONLY"},actual_all_tensors_after:{marker:"METADATA_CONTROL_ONLY"}};
  return{a:{name:item.recipe.name,observations:actual,public_frames:26,public_commands:25,rollback_frames:3,releases:Array.from({length:5},()=>({})),all_three_refusals_atomic:true,output_survived_input_release:true,final_empty:{seen:{},live_nodes:[]},refusals},
   b:{name:item.recipe.name,observations:reference,output_survived_input_release:true,negative_events:negatives,unsafe_version_setter_used:false,complete_constructors:[{unsafe_version_setter_used:false,original_expected_values_modified:false}]}};
 }
 const baseline=fakePair(),metadata=Reference.compareTrajectory(baseline.a,baseline.b,item);
 need(metadata.comparison.compared_complete_tensors===5&&metadata.complete_tensor_rows.length===5,"explicit synthetic metadata-only comparator control");
 controls.push({label:"synthetic metadata comparator only; no Owner bytes or actual reports manufactured",complete_result:metadata});
 for(const field of fields){const {a,b}=fakePair(),v=a.observations[0].comparison[field];a.observations[0].comparison[field]=Array.isArray(v)?[...v,9]:typeof v==="boolean"?!v:typeof v==="number"?v+1:v+"x";rejected("original14 field "+field,()=>Reference.compareTrajectory(a,b,item));}
 for(const [label,change]of [
  ["history",(a,b)=>{a.observations[0].comparison.grad_fn="unexpected";}],
  ["CPU device",(a,b)=>{b.observations[0].tensor.device="cuda";}],
  ["refusal role",(a,b)=>{b.negative_events[0].expected_native_status=2;}],
  ["exception before after",(a,b)=>{b.negative_events[2].actual_all_tensors_after.marker="changed";}],
  ["output lifetime",(a,b)=>{a.output_survived_input_release=false;}],
  ["empty reverse ownership",(a,b)=>{a.final_empty.seen.hidden=true;}],
  ["retired live node",(a,b)=>{a.final_empty.live_nodes.push(1);}],
  ["constructor Version policy",(a,b)=>{b.complete_constructors[0].unsafe_version_setter_used=true;}]
 ]){const {a,b}=fakePair();change(a,b);rejected(label,()=>Reference.compareTrajectory(a,b,item));}
 const cf=profile.complete_code_association_obligations.complete_fields,code=Object.fromEntries(cf.map(k=>[k,k==="co_consts"?[]:k==="co_filename"?"/fixed/original.py":k==="co_name"?"f":k==="co_code"?"00":0]));
 need(cf.length===19,"all19 CodeType fields");const codeFixture={f:{code}},codeResult=Semantic.codeMap(codeFixture,"explicit metadata fixture");
 need(codeResult.all_nineteen_fields_retained===true&&codeResult.co_filename_removed===false,"metadata control retains filename");
 for(const field of cf){const clone=JSON.parse(JSON.stringify(codeFixture));delete clone.f.code[field];rejected("CodeType field "+field,()=>Semantic.codeMap(clone,"missing-field fixture"));}
 const renamed=JSON.parse(JSON.stringify(codeFixture));renamed.f.code.co_filename="/another.py";need(!S.same(codeFixture,renamed),"whole code comparison does not normalize filenames");
 function pyDefinition(source,name,kind){
  const prefix=kind+" "+name+(kind==="class"?":":"("),begin=source.startsWith(prefix)?0:source.indexOf("\n"+prefix)+1;
  need(begin>=0&&source.slice(begin).startsWith(prefix),"entire original definition "+name);
  const rest=source.slice(begin),next=/\n(?=def |class |if __name__)/.exec(rest);return next?rest.slice(0,next.index+1):rest;
 }
 const mappings=[
  ["original-protocol.py","packet","def","wire-cas.js","packet","all8 words payload alignment and1MiB request"],
  ["original-protocol.py","parse","def","wire-cas.js","response","whole response magic version status records EOF"],
  ["cases.py","planned_command","def","wire-cas.js","planned","original147 and157 request shape"],
  ["cases.py","execute","def","trajectory.js","execute","25 commands5captures3atomic refusals5releases empty Owner"],
  ["replay.py","Replay","class","trajectory.js","Replay","whole transport CAS snapshots;outer supervisor remains explicit outside116"],
  ["observer.py","Memory","class","owner.js","Memory","whole layout tables descriptors and final audit"],
  ["observer.py","capture_bool_not","def","owner.js","capture","all84descriptor words extended geometry14fields"],
  ["torch_case.py","compare_trajectory","def","reference.js","compareTrajectory","all original fields refusals lifetime Version"],
  ["qualify.py","tensor_equal","def","reference.js","compareTrajectory","all14 equality graph presence CPU"],
  ["reference.py","reproduce_original_observer","def","reference.js","referenceScope","original failed observer remains failed"],
  ["check.py","main","def","semantic.js","sourceAssociation","whole actual code equality;four compilation gaps retained"]
 ];
 for(const [role,name,kind,target,fn,scope]of mappings){const body=pyDefinition(originals[role].complete_source,name,kind);need(modules[target].raw.includes(fn),"new named reader target "+target+"/"+fn);sourceMappings.push({original_role:role,original_complete_file:originals[role].identity,original_definition:name,complete_original_definition:body,complete_original_definition_identity:U.identity(body),reader_file:target,reader_file_identity:U.identity(modules[target].raw),reader_function:fn,preserved_predicates:scope});}
 const receiver=modules["receive.js"].raw,semantic=modules["semantic.js"].raw,host=modules["host.js"].raw;
 for(const [label,predicate]of [
  ["actual decoding opt in",receiver.includes("input.execute_actual_member_decoding!==true")],
  ["entire fixed source inputs",receiver.includes(input.profile_origin.sha256)&&receiver.includes(input.source_input_origin.sha256)],
  ["all46 full original ZIP parts",receiver.includes("for(let i=0;i<46;i++)")&&receiver.includes("at===p.bytes&&equal(identity(zip),p)")],
  ["whole ZIP structure equality",receiver.includes("equal(structure,profile.complete_original_ZIP_structure)")],
  ["every original member receipt field",receiver.includes("for(const key of Object.keys(r))")&&receiver.includes("equal(r[key],old[key])")],
  ["durable whole original before semantic",receiver.indexOf("await io.saveOriginal")<receiver.indexOf("semantic.read(files,profile,sources)")],
  ["full actual failure kept",receiver.includes('status:"FAIL_ORIGINAL116_ACTUAL_RECEIPT_OR_FINITE_SEMANTICS"')&&receiver.includes("complete_failure:")],
  ["terminal whole readback required",receiver.includes("await io.saveResult(raw)")&&receiver.includes("complete_remote_readback_verified===true")],
  ["archived code not executed",!receiver.includes("eval(")&&!semantic.includes("new Function(")],
  ["every116 member consumed",semantic.includes('same([...used].sort(),names.slice().sort())')],
  ["outer private qualification gaps",semantic.includes("raw_native_observer_supervisor_receipt_recomputed:false")&&semantic.includes("raw_private_wheel_environment_recomputed:false")&&semantic.includes("large_outer_qualification_report_joined:false")],
  ["four compilation gaps",semantic.includes("four_independent_CPython_compilation_associations_closed:false")],
  ["window1 not conflated",semantic.includes("window0_packet_scoped_false_not_global_window1_absence:true")],
  ["host defaults pending",host.includes("options.execute_actual_member_decoding===true")],
  ["host675000raw900000base64",host.includes("Math.min(at+675000,whole.length)")&&host.includes("encoded.length<=900000")],
  ["host full fresh restoration",host.includes("const fresh=await io.fetchBlob(saved.blob_sha)")&&host.includes("codec.decodeBase64(fresh)")],
  ["qualification remains HOLD",profile.original_qualifier_scope.runtime_qualified===false&&profile.original_qualifier_scope.full_PyTorch_qualified===false]
 ])need(predicate,label);
 const sourceMap=new Map();for(const row of Object.values(primitives))sourceMap.set(row.origin.blob_sha,row.raw);for(const row of Object.values(modules))sourceMap.set(row.origin.blob_sha,row.raw);
 sourceMap.set(input.profile_origin.blob_sha,input.complete_profile_raw);sourceMap.set(input.source_input_origin.blob_sha,input.complete_source_input_raw);
 const calls=[],pending=await new Function(host+";return loadBool25Original116;")()(manifest,{fetchBlob:async sha=>{need(sourceMap.has(sha),"pending source-only input");calls.push(sha);return sourceMap.get(sha);},publish:async()=>{throw Error("pending source control attempted mutation");}});
 need(pending.execute_actual_member_decoding===false&&pending.complete_receive_result.status==="PENDING_NO_ACTUAL_ZIP_OR_MEMBER_READ"&&pending.complete_receive_result.Git_blob_reads===0&&pending.complete_receive_result.ZIP_bytes_received===0&&pending.complete_receive_result.selected_members_decoded===0,"default host zero actual ZIP and member reads");
 need(calls.length===15&&same(pending,input.complete_pending_control.complete_result),"entire pending output equals fresh whole-source read control");
 return{schema:"heptatorch.bool25-original116.source-review.v1",status:"PASS_COMPLETE_SOURCE_AND_BOUNDED_NONACTUAL_READER_CONTROLS_ONLY",checks,check_count:checks.length,complete_control_results:controls,complete_source_definition_mappings:sourceMappings,complete_pending_host_result:pending,complete_original_source_bindings:profile.complete_original_source_bindings,source_modules:Object.fromEntries(Object.entries(modules).map(([k,v])=>[k,{blob_sha:v.origin.blob_sha,...U.identity(v.raw)}])),source_only:true,actual_original_ZIP_reads:0,actual_member_decoding:false,actual_semantic_result:null,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,archived_code_executed:false,original_failures_reclassified:false,qualification:"HOLD_PENDING_COORDINATED_ACTUAL_RECEIPT_AND_FULL_ORIGINAL_GAPS"};
}
