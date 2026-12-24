"use strict";
async function reviewNative130OwnerProbeBlocker(H,IO) {
 const P={"terminal_manifest":{"path":"continuation/actual_collector_terminal_recovery_v1/f64-retained36-native-qualification/33397e21c6ed698e176264a0ee856b7cd1a44929/complete-terminal.txt.complete-manifest.json","blob_sha":"4001eed8bafc59ecb5f0cc967d49a180924155ba","bytes":6285,"sha256":"2ffdb4ca1c782e6b02ca5c2b981678f35fb26fd94f4e077d1c283f0774dcd043"},"capture":{"path":"continuation/actual_collector_terminal_recovery_v1/f64-retained36-native-qualification/33397e21c6ed698e176264a0ee856b7cd1a44929/capture.json","blob_sha":"6924af9d24eccb62fcb740d6ee4fd727a7fe3921","bytes":14766,"sha256":"5746f500a89299e6201ef44871dc8e86150164316dde2aca0ee4dd19ca18cdde"},"decoder":{"path":"continuation/actual_collector_terminal_recovery_v1/f64-stopped-diagnostic-source/1b833ca44972b7a15fa8f3d9bb4600132400c57a/independent-readback-v1/decode_complete_source.js","blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"},"public_qualifier":{"blob_sha":"61f81397ea702074faefe6b4bc48da31d3db58d4","bytes":59320,"path":"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/public/candidate_admission.py","sha256":"a9b25b55959d7403a178b2732a7ead37cf249a24c5b7db354eb9be0ba1a60af4"},"core_qualifier":{"blob_sha":"3ef72d5deb52e2739312388e8870eaf459effa82","bytes":36749,"path":"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/core/candidate_admission.py","sha256":"94fd3f5173da1a0448e4cf438cb9aa913fbb9b340203bc1ffc284dd5d58ab6fe"},"build":{"path":"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/build.py","blob_sha":"a684e4ce91ad988565ef9abdb4da109d286381b1","bytes":20477,"sha256":"e2f7801685fa0a4b7e254d6c920684c24c07a8d6f1e0b31297654f399da7a5ab"},"fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/fixture-input.json","blob_sha":"2fe39389649fb7aaab5e65e43f63d18ac1ecd850","bytes":190214,"sha256":"4bfde5a5539d8549700745680c041fa4ef4a7fd5b65484442b8a4e2873ad2270"}}, orders={"PUBLIC4019-OWNER-SOURCE":["source-stage","checkout","source-activation","Owner-SOURCE","Owner-SOURCE-stderr","pipeline-SOURCE","pipeline-SOURCE-stderr","pipeline-gate","collector-SOURCE","collector-SOURCE-stderr","collector-SOURCE-readback","canonical-SOURCE","readback-SOURCE","reduction-readback-SOURCE","unified-readback-SOURCE","readback-SOURCE-stderr","diagnostic-SOURCE","diagnostic-SOURCE-stderr","diagnostic-producer-join","core_mean-SOURCE-process-stderr","core_typed-SOURCE-process-stderr","public_mean-SOURCE-process-stderr","public_interfaces-SOURCE-process-stderr","f32-SOURCE-process-stderr","arg-SOURCE-process-stderr","public_source-SOURCE-process-stderr","emitter-controls"],"PUBLIC4019-OWNER-NATIVE":["core_mean-collector-stderr","core_typed-collector-stderr","public_mean_tensor-collector-stderr","public_mean_functional-collector-stderr","public_interfaces-collector-stderr","f32_mean100-collector-stderr","arg164_scalar29-collector-stderr","core_mean-torch-runner","core_mean-native-a-runner","core_mean-native-b-runner","core_typed-torch-runner","core_typed-native-a-runner","core_typed-native-b-runner","public_mean_tensor-torch-runner","public_mean_tensor-native-a-runner","public_mean_tensor-native-b-runner","public_mean_functional-torch-runner","public_mean_functional-native-a-runner","public_mean_functional-native-b-runner","public_interfaces-torch-runner","public_interfaces-native-a-runner","public_interfaces-native-b-runner","f32_mean100-torch-runner","f32_mean100-native-a-runner","f32_mean100-native-b-runner","arg164_scalar29-torch-runner","arg164_scalar29-native-a-runner","arg164_scalar29-native-b-runner","build-child-stderr","build-gate-stderr","prepare-stderr","unified-joint","join-stderr","launch","build-gate","core-joint","public-joint","reductions-joint","core_mean-outer","core_mean-launcher-stderr","core_mean-torch-stderr","core_mean-native-a-stderr","core_mean-native-b-stderr","core_typed-outer","core_typed-launcher-stderr","core_typed-torch-stderr","core_typed-native-a-stderr","core_typed-native-b-stderr","public_mean_tensor-outer","public_mean_tensor-launcher-stderr","public_mean_tensor-torch-stderr","public_mean_tensor-native-a-stderr","public_mean_tensor-native-b-stderr","public_mean_functional-outer","public_mean_functional-launcher-stderr","public_mean_functional-torch-stderr","public_mean_functional-native-a-stderr","public_mean_functional-native-b-stderr","public_interfaces-outer","public_interfaces-launcher-stderr","public_interfaces-torch-stderr","public_interfaces-native-a-stderr","public_interfaces-native-b-stderr","f32_mean100-outer","f32_mean100-launcher-stderr","f32_mean100-torch-stderr","f32_mean100-native-a-stderr","f32_mean100-native-b-stderr","arg164_scalar29-outer","arg164_scalar29-launcher-stderr","arg164_scalar29-torch-stderr","arg164_scalar29-native-a-stderr","arg164_scalar29-native-b-stderr","stopped-diagnostics","stopped-diagnostic-console-index","stopped-diagnostic-stderr","stopped-diagnostic-exit","complete-arg164_scalar29-stopped-diagnostics","complete-public_mean_tensor-stopped-diagnostics","complete-public_mean_functional-stopped-diagnostics","complete-core_mean-stopped-diagnostics","emitter-controls"]};
 const files=new Map(), checks=[];
 const eq=(a,b)=>{const c=x=>Array.isArray(x)?x.map(c):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,c(x[k])])):x;return JSON.stringify(c(a))===JSON.stringify(c(b));};
 function need(ok,label){if(!ok)throw Error("native130-owner-probe-peer: "+label);checks.push(label);}
 async function read(pin){const key=pin.path+"@"+pin.blob_sha;if(files.has(key))return files.get(key).raw;
  need(pin.bytes>=0&&pin.bytes<=1048576,"immutable source/part read bound");const raw=await IO.read(pin);
  need(eq(H.identity(raw),{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}),"complete immutable body three identities "+pin.path);
  files.set(key,{pin,raw});return raw;}
 const manifest=JSON.parse(await read(P.terminal_manifest)),capture=JSON.parse(await read(P.capture));
 const expected={"blob_sha":"6f13801ef71a5a820464e60036cffb4a4912e638","bytes":4999190,"sha256":"8d113bc99916456dc24e6438f69ff898b364d14f0234d58c03739b0f00b228d3"};
 need(eq(manifest.whole_identity,expected)&&manifest.parts.length===13,"fixed original whole terminal and13parts");
 let raw="",offset=0;
 for(const [n,part]of manifest.parts.entries()){need(part.ordinal===n&&part.byte_offset===offset,"contiguous original terminal part");const text=await read(part.pin);raw+=text;offset+=H.utf8(text).length;}
 need(eq(H.identity(raw),expected),"whole original terminal exact unmodified bytes");
 need(capture.run===51460811374&&capture.job===159025601953&&capture.head==="33397e21c6ed698e176264a0ee856b7cd1a44929"&&capture.log_GET_count===1&&capture.original_job_conclusion==="failure","closed actual failed run");
 const base=await read(P.decoder),decoded={};
 for(const [marker,roles]of Object.entries(orders)){
  const edits=[['const MARKER="HEPTATORCH-OWNER-STOPPED-DIAGNOSTIC-SOURCE"','const MARKER="'+marker+'"'],
   ["id(terminalIdentity,LIMIT);","id(terminalIdentity,4999190);need(equal(terminalIdentity,"+JSON.stringify(expected)+'),"exact native130 terminal identity");'],
   ["roles.length>0&&roles.length<=64","roles.length==="+roles.length],
   ["/^[a-z0-9-]+$/.test(x)","/^[A-Za-z0-9_-]+$/.test(x)"],
   ["const m=/^(\\d{4}-","const m=/^\\uFEFF?(\\d{4}-"]];
  let source=base;for(const [oldText,newText]of edits){need(source.split(oldText).length===2,"one exact retained decoder edit");source=source.replace(oldText,newText);}
  const decoder=Function(source+";return createStoppedDiagnosticSourceDecoder")()(H);
  decoded[marker]={result:decoder.decode(raw,expected,roles),parse:decoder.parseBody,derivation:edits};
 }
 const S=decoded["PUBLIC4019-OWNER-SOURCE"],N=decoded["PUBLIC4019-OWNER-NATIVE"];
 need(S.result.complete_count===23&&S.result.complete_bytes===1283972&&S.result.index_only_count===4&&S.result.missing_count===0,"actual SOURCE23whole4INDEX");
 need(N.result.complete_count===76&&N.result.complete_bytes===641206&&N.result.index_only_count===1&&N.result.missing_count===5,"actual native76whole1INDEX5missing");
 const by=Object.fromEntries(N.result.rows.map(x=>[x.role,x]));
 const families=["public_mean_tensor","public_mean_functional","public_interfaces","f32_mean100","arg164_scalar29"],errors=[],runners=[];
 for(const family of families)for(const side of ["a","b"]){
  const row=by[family+"-native-"+side+"-stderr"],run=by[family+"-native-"+side+"-runner"];
  need(row.mode==="complete"&&run.mode==="complete","whole original public native stderr and runner");
  need(row.raw.startsWith("Traceback (most recent call last):\n")&&row.raw.includes('_public4019_f64_metadata_owner_qualifier.py", line 247, in admit')&&row.raw.endsWith("ValueError: F64 mean reduction-order union candidate admission: complete original Owner probe object/ELF/stack and separate new executable\n"),"exact original public private-probe refusal");
  const value=N.parse(run.raw).value;
  need(value.started===true&&value.exit_code===1&&value.stdout_EOF===true&&value.stderr_EOF===true,"actual original public child terminal failure");
  errors.push({role:row.role,identity:row.identity,raw:row.raw});runners.push({role:run.role,identity:run.identity,value});
 }
 const buildPaths=[];
 for(const family of ["core_mean","core_typed",...families]){
  const row=by[family+"-outer"];need(row.mode==="complete","whole original collector outer");
  const value=N.parse(row.raw).value,index=value.argv.indexOf("--build");
  need(index>=0&&value.argv[index+1]==="/home/runner/work/_temp/hia-public4019-f64-metadata-owner-native-51460811374-1/native","all7 original collectors share one exact build");
  buildPaths.push({family,outer:row.identity,build:value.argv[index+1],exit_code:value.exit_code});
 }
 const pub=await read(P.public_qualifier),core=await read(P.core_qualifier),build=await read(P.build),fixture=JSON.parse(await read(P.fixture));
 function fixed(text){const line=text.split("\n").find(x=>x.startsWith("FIXED = json.loads("));const val=line.slice("FIXED = json.loads(".length,-1);return val.startsWith("r'''")?JSON.parse(val.slice(4,-3)):JSON.parse(JSON.parse(val));}
 const pf=fixed(pub),cf=fixed(core),shared=["build","build_fixture","candidate_source","candidate_component","owner_component","complete_unit_inputs","owner_source_input","source_construction","union_source_inputs","dependencies","native_tools"];
 for(const key of shared)need(eq(pf[key],cf[key]),"same complete fixed producer/source contract "+key);
 need(eq(pf.build,P.build)&&eq(pf.build_fixture,P.fixture)&&eq(fixture.programs.build,P.build),"whole public/core/current fixture bind exact producer");
 const start='    joint = inputs.bind(source / "qualification/owners_probe.hepta"',end='    probe_rows = report["private_probe_preparation_processes"]';
 function block(text){const a=text.indexOf(start),b=text.indexOf(end,a);need(a>=0&&b>a,"complete probe block anchors");return text.slice(a,b);}
 const pb=block(pub),cb=block(core);
 need(pb.split("31895").length===2&&pb.replace("31895","31896")===cb,"entire1583byte probe block differs only exact stale31895");
 need(build.includes('C.need(relocations == 31896 < 32768')&&build.includes('private_probe=dict(source=C.identity(joint), object=C.identity(joint_object),')&&build.includes('image=C.identity(probe), actual_relocations=relocations,'),"original producer requires31896 then records same actual count");
 const sourceRow=S.result.rows.find(x=>x.role==="canonical-SOURCE");need(sourceRow.mode==="complete","whole actual canonical SOURCE body");
 const source=S.parse(sourceRow.raw).value;
 for(const pin of [P.public_qualifier,P.build])need(source.complete_compiled_inputs.some(x=>eq(x.source,pin))&&source.complete_imported_helper_modules.some(x=>eq(x.source,pin)),"actual SOURCE compiled and imported exact conflicting producer/callee");
 const coreB=[];
 for(const family of ["core_mean","core_typed"]){const row=by[family+"-native-b-runner"],v=N.parse(row.raw).value;need(v.started===true&&v.exit_code===0&&v.stdout_EOF===true&&v.stderr_EOF===true,"observed core-b normal zero terminal only");coreB.push({role:row.role,identity:row.identity,exit_code:v.exit_code});}
 return {schema:"heptatorch.native130.public-owner-probe-causal-peer.v1",status:"CONFIRMED_STALE_EXACT_PUBLIC_RELOCATION_GUARD",
  checks,check_count:checks.length,complete_input_pins:Array.from(files.values()).map(x=>x.pin),complete_input_bytes:Array.from(files.values()).reduce((n,x)=>n+x.pin.bytes,0),
  terminal:expected,capture:P.capture,actual_source:{complete:S.result.complete_count,bytes:S.result.complete_bytes,index:S.result.index_only_count},actual_native:{complete:N.result.complete_count,bytes:N.result.complete_bytes,index:N.result.index_only_count,missing:N.result.missing_count},
  exact_original_public_stderr:errors,exact_original_public_runner_records:runners,shared_actual_collector_builds:buildPaths,observed_core_b_terminals:coreB,
  public_qualifier:P.public_qualifier,core_qualifier:P.core_qualifier,producer:P.build,fixture:P.fixture,
  shared_fixed_contract_keys:shared,complete_public_probe_block:pb,public_probe_block_identity:H.identity(pb),complete_core_probe_block:cb,core_probe_block_identity:H.identity(cb),
  original_producer_count:31896,original_core_count:31896,stale_public_count:31895,whole_build_gate_INDEX_read:false,archive_or_storage_or_log_GETs:0,
  qualification_granted:false,full_PyTorch_qualification:false,
  inference:"The fixed successful producer requires and stores31896. The public callee binds that same producer/source/Owner/dependencies and requires31895 in an otherwise byte-identical core probe guard. Therefore it cannot admit any successful result of this fixed producer. All10 actual public child traces reach this exact compound predicate; the full57MB build-gate body remains unread, so individual earlier conjunct values are not asserted from INDEX."
 };
}
