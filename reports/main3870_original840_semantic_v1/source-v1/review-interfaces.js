async function reviewWide840SemanticInterfaces(packet){
"use strict";
const U=new Function(packet.input.complete_utilities.identity.raw)(),UTF8=new Function(packet.input.complete_utilities.utf8.raw+"\nreturn createStrictUtf8;")()(),Git=new Function("return ("+packet.input.complete_utilities.git_identity.raw+");")()(UTF8);
const checks=[];function ok(v,label,detail){if(!v){const e=Error(label);e.detail=detail;throw e;}checks.push(label);}
const P=new Function(packet.programs["json-types.js"].raw+"\nreturn createWide840JsonTypes;")()(U),T=new Function(packet.programs["public-trace.js"].raw+"\nreturn createWide840PublicTrace;")()(U,P);
const J=new Function(packet.programs["document-projector.js"].raw+"\nreturn createWide840DocumentProjector;")();
for(const[name,item]of Object.entries(packet.programs)){const p=packet.input.complete_programs[name]||(["prepare.js"].includes(name)?packet.input.complete_preparation:null);if(p){ok(U.identity(item.raw).bytes===p.bytes&&U.identity(item.raw).sha256===p.sha256&&Git.gitBlob(U.utf8(item.raw))===p.blob_sha,"whole complete semantic source "+name);}new Function(item.raw);ok(true,"complete JavaScript source compiles "+name);}
const exact=P.parse('{"a":1,"b":1.0,"u":18446744073709551615,"z":-0.0}',"small original-type fixture").value;
ok(P.typeOf(exact.a,exact,"a")==="int"&&P.typeOf(exact.b,exact,"b")==="float"&&!P.pythonEqual(exact.a,exact.b,exact,"a",exact,"b"),"original Python int/float distinction retained");
ok(T.integer(exact.u)===18446744073709551615n&&Object.is(exact.z,-0),"whole unsigned64 and signed zero retained");
ok(P.canonical(exact).includes("18446744073709551615")&&!P.canonical(exact).includes("exact_integer"),"lossless exact integer report writer");
let refused=0;for(const bad of ['{"x":1,"x":2}','{"x":01}','{"x":NaN}']){try{P.parse(bad,"small malformed fixture");}catch(e){refused++;}}ok(refused===3,"three exact malformed JSON forms rejected");
const raw='{"rows":[{"name":"中😀","value":18446744073709551615},{"name":"second","value":1.0}],"after":true}\n',bytes=U.utf8(raw),projections=[];
for(const width of [1,7,bytes.length]){
 const values=[],j=J(U,UTF8,{maximum_document_bytes:bytes.length,label:"small complete UTF8 projector",select:p=>p.length===2&&p[0]==="rows"||p.length===1&&p[0]==="after"},x=>{values.push({path:x.path,raw:x.raw,identity:x.identity});});
 for(let at=0;at<bytes.length;at+=width){const end=Math.min(bytes.length,at+width);j.feed(bytes.subarray(at,end),{start:at,end_exclusive:end});}
 const result=j.finish();ok(result.complete_UTF8_verified&&result.complete_JSON_grammar_verified&&result.complete_array_counts[JSON.stringify(["rows"])]===2,"whole streamed JSON and row extent/"+width);
 ok(values.length===3&&values[0].path[1]===0&&values[1].path[1]===1&&values[2].path[0]==="after","every full selected value in order/"+width);
 projections.push(values);
}
ok(P.valueEqual(projections[0],projections[1])&&P.valueEqual(projections[0],projections[2]),"complete UTF8 token bytes independent of chunk boundaries");
const K={need:T.need,same:(a,b,m)=>ok(P.valueEqual(a,b),m),C:{},G:{}};
const image=new Function(packet.programs["image-review.js"].raw+"\nreturn createWide840ImageReview;")()(U,P,T,K,{});
const original='{\n  "f": -0.0,\n  "u": 18446744073709551615\n}\n';
for(const depth of [1,2,3]){
 const token=original.slice(0,-1).split("\n").map((line,i)=>i?" ".repeat(2*depth)+line:line).join("\n");
 const r=image.originalJSON(token,depth,U.identity(original));ok(r.original_numeric_lexemes_unchanged&&r.complete_final_newline_restored,"lossless nested complete-report indentation only/"+depth);
}
let indentRejected=false;try{image.originalJSON('{\n "u": 1\n}',2);}catch(e){indentRejected=true;}ok(indentRejected,"nonmatching original nested indentation rejected");
const runner=packet.programs["review-stored.js"].raw,executor=packet.programs["execute.js"].raw,prepare=packet.programs["prepare.js"].raw;
for(const text of ['const C=fixed.app_contract,startChecks=T.checks();','complete_array_counts[JSON.stringify(["rows"])]','state.cases++;await checkpoint();','const raw=P.canonical(safe(value))+"\\n"','const MAX_CAPTURE=67108864,FINAL_RESERVE=2097152,MAX_REPORT=2097152'])ok(runner.includes(text),"complete stored runner interface "+text);
for(const text of ["OPEN".toLowerCase()])ok(packet.original_stored_reader.raw.includes("function "+text+"("),"unchanged original reader open interface");
ok(packet.original_stored_reader.raw.includes("async function readFile(")&&packet.original_stored_reader.raw.includes('value===undefined,"synchronous bounded original byte-range consumer"'),"unchanged original byte-range consumer interface");
ok(runner.includes("opened.readFile(f.ordinal,readBlobRaw")&&runner.includes("j.feed(bytes,range)")&&!runner.includes("createBlobRaw")&&!runner.includes("github_"),"original file reader only; no output Git IO in range callback");
ok(executor.includes('put(prefix+"captured/"+row.ordinal,event.raw)')&&executor.includes('put(prefix+"COMPLETE_RETURN",returned)')&&executor.includes('st.decoder_calls=1;')&&executor.includes('await E.reviewStored('),"whole capture precedes output persistence and one invocation");
ok(executor.includes('if(st.output_blocked)return false;')&&executor.includes('mode==="persist-captured-only"')&&executor.includes('READ_ONLY_UNKNOWN_CREATE/'),"unknown output IO only stops writes and requires explicit readonly recovery");
ok(prepare.includes('if(mode==="source-only")return preparation;')&&prepare.indexOf('if(mode==="source-only")return preparation;')<prepare.indexOf("R.open(")&&prepare.includes('P.canonical(sourceReview)+"\\n"'),"source-only entry stops before original metadata opening with exact golden serializer");
ok(packet.input.original_execution_inputs.blob_sha==="52a9815c97bfc406ae97eebc0853f730abc98ee6"&&packet.input.unchanged_stored_reader.blob_sha==="62aaa5befe38dc394850e584c0d70886b48624a8","whole unchanged original stored source pins");
ok(packet.input.fixed840_population.complete_files===840&&packet.input.fixed840_population.cases===112&&packet.input.fixed840_population.case_files===784&&packet.input.fixed840_population.context_files===56,"full112x7 plus56 remains fixed");
ok(packet.input.expected_current_population.fields===260736&&packet.input.expected_current_population.frames===87576&&packet.input.expected_current_population.snapshots===21728,"complete finite population remains fixed");
const originalSource=s=>packet.complete_source_input.complete_application_sources[s].raw;
for(const [name,text]of [["public48/compare_component.py","type(actual[key]) is not type(expected[key])"],["wide8/compare_component.py","type(actual[key]) is not type(expected[key])"],["public48/compare_component.py","is_view_and_storage_hex_qualification=False"],["public48/native.py","normal_public_releases_complete=True"],["public48/public_wire.py","stdin_closed_normally"]])ok(originalSource(name).includes(text),"whole original Python predicate "+name+"/"+text);
let actualIO=0,actualState=0,authorizationRejected=false;
const execute=new Function(executor+"\nreturn executeWide840StoredSemanticAdmission;")();
try{await execute({inputRaw:packet.inputRaw,readBlobRaw:()=>{actualIO++;},createBlobRaw:()=>{actualIO++;},loadState:()=>{actualState++;},saveState:()=>{actualState++;}},"NOT_A_ROOT_GO","decode-and-persist");}catch(e){authorizationRejected=true;}
ok(authorizationRejected&&actualIO===0&&actualState===0,"no actual START or original data read without exact root GO");
return {schema:"heptatorch.main3870.original840.semantic-finite-interface-review.v1",status:"PASS_COMPLETE_SOURCE_INTERFACES_AND_SMALL_JSON_BOUNDARIES_ONLY",checks:checks.length,complete_checks:checks,complete_small_JSON_projection:projections[0],complete_program_identities:Object.fromEntries(Object.entries(packet.programs).map(([n,r])=>[n,U.identity(r.raw)])),unchanged_original_reader:U.identity(packet.original_stored_reader.raw),actual_stored_file_reads:0,actual_STARTs:0,original_archive_streams_inflated:0,native_executed:false,Torch_executed:false,actual_semantic_qualification:"HOLD_FOR_ROOT_GO"};
}
