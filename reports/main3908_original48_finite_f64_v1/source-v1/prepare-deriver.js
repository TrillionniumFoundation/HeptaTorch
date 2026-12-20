function deriveMain3908FiniteF64Preparation(I,U,git){
"use strict";
const checks=[],need=(v,m)=>{checks.push(m);if(!v)throw Error("F64 SOURCE preparation derivation: "+m);},identity=raw=>({blob_sha:git(raw),...U.identity(raw)});
need(I&&I.schema==="heptatorch.main3908.finite-F64.prepare-derivation-input.v1","exact source derivation input");
const before=I.complete_original_prepare.raw;need(JSON.stringify(identity(before))===JSON.stringify(I.complete_original_prepare.pin),"whole original F32 preparation source");
let after=before;const edits=[];
function edit(label,a,b,count=1){need(a!==b&&a.length>0,"nonempty exact edit "+label);const positions=[];let at=0;while((at=after.indexOf(a,at))>=0){positions.push(at);at+=a.length;}need(positions.length===count,"exact edit occurrence count "+label);const old=after;after=after.split(a).join(b);edits.push({label,before:a,after:b,occurrences:count,positions_in_complete_before:positions,complete_before_identity:U.identity(old),complete_after_identity:U.identity(after)});}
edit("independent preparation entry","prepareMain3908IncrementalF32Plan(I,U,parseJSON,git)","prepareMain3908IncrementalF64Plan(I,U,parseJSON,git,T)");
edit("diagnostic profile","finite F32","finite F64");
edit("contract profile","C.profiles.f32step16","C.profiles.f64step16");
edit("native frame population","wanted.frame_count===12728","wanted.frame_count===12744");
edit("contract scope label","fixed F32 population","fixed F64 population");
edit("original case map profile",'r.profile==="f32step16"','r.profile==="f64step16"');
edit("exact case order","Array.from({length:16},(_,i)=>i).concat(Array.from({length:16},(_,i)=>32+i))","Array.from({length:16},(_,i)=>16+i).concat(Array.from({length:16},(_,i)=>48+i))");
edit("reference role",
 '[[713,"native-aggregate/a"],[775,"native-aggregate/b"],[815,"fixed-reference-mathematics"]]',
 '[[744,"native-aggregate/a"],[806,"native-aggregate/b"],[829,"fixed-reference-mathematics"]]');
edit("reference whole identity ordinal","P.complete_files[815]","P.complete_files[829]");
edit("whole selected byte census","===26302666","===26353648");
edit("F64 plan schema","finite-F32-source-plan","finite-F64-source-plan");
edit("F64 plan profile",'profile:"f32step16"','profile:"f64step16"');
edit("reference and native aggregate exact caps","reference_bytes:2422580,native_aggregate_bytes:2114891","reference_bytes:2431594,native_aggregate_bytes:2120083");
edit("derive full fixture census",
 'const archive=new Map(A.complete_files.map(r=>[r.path,r]));',
 `need(T&&T.profile==="f64step16"&&T.protocol==="HTOPT067","unchanged original F64 trace factory");
need(wanted.parameter_dtype===4&&wanted.initial_step_dtype===4&&F.parameter_dtype===4&&eq(F.step_dtypes,[4]),"F64 parameter and initial step dtype4");
const fixtureCensus=F.cases.map((c,i)=>{need(c.default_scalar_dtype===4&&c.parameters.every(p=>p.dtype===4)&&c.expected_state_creation_dtypes.every(d=>d===4),"complete F64 dtype plan "+i);return{case_index:i,name:c.name,cycles:c.cycles.length,...T.planCensus(c)};});
const perSide={cases:fixtureCensus.length,cycles:fixtureCensus.reduce((s,r)=>s+r.cycles,0),snapshots:fixtureCensus.reduce((s,r)=>s+r.snapshots,0),fields:12*fixtureCensus.reduce((s,r)=>s+r.snapshots,0),frames:fixtureCensus.reduce((s,r)=>s+r.frames,0)};
need(eq(perSide,{cases:16,cycles:128,snapshots:3168,fields:38016,frames:12744}),"entire original F64 fixture-derived population");
const expectedPopulation=Object.fromEntries(Object.entries(perSide).map(([k,v])=>[k,2*v]));
const referenceReceived=I.reference_receipt!==null;
let referencePin=null,referencePublication=null;
if(referenceReceived){need(I.reference_receipt&&typeof I.reference_receipt.raw==="string"&&/^[0-9a-f]{40}$/.test(I.reference_receipt_publication),"explicit future whole receipt and real publication");const r=doc("reference_receipt");referencePin=I.reference_receipt.pin;referencePublication=I.reference_receipt_publication;const expected=P.complete_files[829];need(r.schema==="heptatorch.main3908.fixed1071.complete-file-byte-receipt.v1"&&r.status==="PASS_COMPLETE_ORIGINAL_FILE_BYTES_ONLY"&&r.ordinal===829&&r.kind==="original"&&r.path===expected.path&&eq(r.complete_original_identity,expected.complete_identity)&&r.original_mode===expected.original_mode&&eq(r.original_physical,expected.original_physical)&&r.case_priority===expected.case_priority,"entire future original829 receipt identity and physical record");need(r.whole_file_SHA_and_EOF_verified===true&&r.arbitrary_bytes_not_assumed_UTF8===true&&r.all_unsafe_original_integer_lexemes_preserved_in_original_bytes===true&&r.largest_original_part_bytes===675000&&r.whole_file_buffer_allocated===false&&r.original16MiB_global_predicate_passed===false&&r.numerical_semantics_checked===false&&r.native_or_application_qualified===false,"future receipt keeps byte-only scope and original global failure");need(Array.isArray(r.complete_parts)&&r.complete_parts.length===4,"all four future original829 part metadata");for(let j=0;j<4;j++){const got=r.complete_parts[j],p=expected.complete_parts[j];for(const k of["ordinal","file_ordinal","part_index","window","start","end_exclusive","member","role","raw_identity"])need(eq(got[k],p[k]),"future original829 part field "+j+"/"+k);const t=got.complete_original_transport,b=got.complete_canonical_base64_blob;need(t.member===p.member&&t.role===p.role&&eq(t.complete_identity,p.raw_identity)&&eq(t.compressed_identity,p.compressed_identity)&&t.chunks===p.chunk_count&&t.original_chunk_characters===16384,"future original829 complete transport metadata");for(const k of["producer_chunk_text_hash_and_roundtrip_fields_present","complete_original_chunk_fields_verified","complete_base64_and_deflate_extent_verified","Adler32_verified","whole_compressed_and_raw_SHA256_verified"])need(t[k]===true,"future original829 transport predicate "+k);need(b&&/^[0-9a-f]{40}$/.test(b.blob_sha)&&/^[0-9a-f]{64}$/.test(b.sha256)&&b.bytes===4*Math.ceil(p.raw_identity.bytes/3)&&b.bytes<=900000&&b.complete_remote_readback_verified===true&&eq(id(b),got.complete_canonical_base64_identity),"future original829 complete saved raw-part locator");}}
else need(I.reference_receipt_publication===null,"pending reference has no invented publication");
const archive=new Map(A.complete_files.map(r=>[r.path,r]));`);
edit("pending reference selection without fabricated whole receipt",
 'whole=n<672?m.saved_whole_receipt:m.available_whole_receipt;need(whole&&typeof whole.blob_sha==="string"&&eq(n<672?m.original_identity:m.complete_original_identity,r.complete_identity),"saved exact whole receipt "+n);',
 'whole=n===829?referencePin:n<672?m.saved_whole_receipt:m.available_whole_receipt;need((n===829&&!referenceReceived?whole===null:whole&&typeof whole.blob_sha==="string")&&eq(n<672?m.original_identity:m.complete_original_identity,r.complete_identity),"saved or explicitly pending exact whole receipt "+n);');
edit("fixture-derived output and explicit missing reference",
 'expected_population:{cases:32,cycles:256,snapshots:6336,fields:76032,frames:25456},',
 'expected_population:expectedPopulation,complete_fixture_census:fixtureCensus,per_side_population:perSide,reference_receipt_ready:referenceReceived,required_reference_receipt:{ordinal:829,identity:wanted.reference,parts:[940,941,942,943],completion_window:8,saved_whole_receipt:referencePin,receipt_publication:referencePublication,original_body_read_here:false,actual_reference_semantics_checked:false},missing_original_receipt_ordinals:referenceReceived?[]:[829],complete_original_bytes:originals.reduce((s,r)=>s+r.complete_original.complete_identity.bytes,0),');
edit("explicit archived image qualification remains false",
 'global_qualification:"HOLD",global_reader_complete:false,',
 'actual_native_source_and_image_bound:false,global_qualification:"HOLD",global_reader_complete:false,');
let inverse=after;for(let i=edits.length-1;i>=0;i--){const e=edits[i];let count=0,at=0;while((at=inverse.indexOf(e.after,at))>=0){count++;at+=e.after.length;}need(count===e.occurrences,"complete inverse occurrence "+e.label);inverse=inverse.split(e.after).join(e.before);need(JSON.stringify(U.identity(inverse))===JSON.stringify(e.complete_before_identity),"whole inverse intermediate "+e.label);}
need(inverse===before,"whole F32 preparation restored exactly");
new Function("return ("+after+");")();
return{schema:"heptatorch.main3908.finite-F64.prepare-derivation.v1",status:"PASS_EXACT_SOURCE_DERIVATION_ONLY",complete_before:before,complete_after:after,before:identity(before),after:identity(after),complete_edits:edits,whole_forward_inverse_exact:true,checks:checks.length,complete_checks:checks,actual_original_payload_reads:0,actual_STARTs:0,native_or_Torch_executed:false};
}
