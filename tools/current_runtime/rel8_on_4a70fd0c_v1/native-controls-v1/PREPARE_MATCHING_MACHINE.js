(function prepare4a70MatchingMachine(C,basis,reportRaw,buildRaw){
"use strict";
const root="/home/qq/HeptaTorch-work/root-4a70fd0c-native-r70-v1";
const pkg="/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/clone-view-repair-v1/result-v1/package";
function need(x,m){if(!x)throw Error(m);}
function pin(x){return C.pin(C.bytes(x));}
function rep(s,a,b,n){need(s.split(a).length-1===n,"fixed occurrence");const t=s.split(a).join(b);need(t.split(b).join(a)===s,"complete inverse");return t;}
need(pin(basis).git_blob_sha==="a21c2ba2c933f4cf24c2b72407c3b9904f5bf6f2","whole original R7 MACHINE controller");
const S=JSON.parse(reportRaw),J=JSON.parse(buildRaw),rp=pin(reportRaw),bp=pin(buildRaw);
need(S.schema==="heptatorch.rel8v2-exact4a70fd0c.new-local-original65-diagnostic.v1"&&S.status==="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"&&S.exit_code===0&&S.stdout_EOF===true&&S.stderr_EOF===true&&S.whole_inputs_after_equal===true&&S.cleanup_actions.length===0,"actual unique new native terminal");
need(S.source.bytes===16419917&&S.source.sha256==="4a70fd0cf6c233ed2219ec055addd887294e25dda02699be5d9a0fc870d6b533","exact new source");
need(J.complete_core_bodies_matched===4723&&J.functions===4723&&J.blocks===45765&&J.instructions===217405&&J.units_planned===64&&J.processes.length===65,"complete new population");
need(S.build.bytes===bp.bytes&&S.build.sha256===bp.sha256&&S.products.image.bytes===J.native_bytes&&S.products.image.sha256===J.native_sha256,"actual whole product roles");
need(S.whole_inputs_before[root+"/controls/RUN_NATIVE65.py"].sha256==="34264c1f545b863e0233c31628c9990d2dfcf59e24d768a2a1edd28f5965e1c9","executed exact new controller");
const edits=[];
function edit(before,after,count=1){edits.push({before,after,count});}
edit('PACKAGE=Path("/home/qq/HeptaTorch-work/source-rel8-on-c7e29b87-r69-v1/source/package")','PACKAGE=Path("'+pkg+'")');
edit('BUILD_ROOT=Path("/home/qq/HeptaTorch-work/source-rel8-on-c7e29b87-r69-v1/native65")','BUILD_ROOT=Path("'+root+'/native65")');
edit('EXPECTED_COUNTS={"functions":4722,"blocks":45749,"instructions":217283,"external_calls":27897,"unit_count":64}','EXPECTED_COUNTS={"functions":4723,"blocks":45765,"instructions":217405,"external_calls":27920,"unit_count":64}');
edit('{"functions":4722,"blocks":45749,"instructions":217283,"units_planned":64}','{"functions":4723,"blocks":45765,"instructions":217405,"units_planned":64}');
edit('J["complete_core_bodies_matched"]==4722','J["complete_core_bodies_matched"]==4723');
edit("heptatorch.rel8v2-exactc7e29b87.new-local-original65-diagnostic.v1","heptatorch.rel8v2-exact4a70fd0c.new-local-original65-diagnostic.v1");
edit("newrel8v2exactc7e29b87","newrel8v2exact4a70fd0c",5);
const fixed={EXPECTED_ENTRY:{bytes:11421,sha256:"82702c7fe9702d7c01e3e9d5d4d996812ea89c3d1b23b8d998e9c7abf8aa998b"},EXPECTED_PROFILE:{bytes:31801,sha256:"1b7509918db3c8706eb843d5305bdfeb263b5fcbae5a6eb858d1b53b93c66383"},EXPECTED_REPORT:rp,EXPECTED_BUILD:bp,EXPECTED_IMAGE:S.products.image};
for(const[k,v]of Object.entries(fixed)){const lines=basis.split("\n").filter(x=>x.startsWith(k+"="));need(lines.length===1,"one actual role");edit(lines[0],k+"="+JSON.stringify({bytes:v.bytes,sha256:v.sha256}));}
let after=basis;for(const e of edits)after=rep(after,e.before,e.after,e.count);
let inverse=after;for(const e of [...edits].reverse())inverse=rep(inverse,e.after,e.before,e.count);
need(inverse===basis,"whole R7 forward/inverse");
return {after,edits,before:basis,before_pin:pin(basis),after_pin:pin(after),original_five_blocks_and_helpers_unchanged:true,full_two_constant_builder_relation_unchanged:true,original_header_model_unchanged:true,all14caps_unchanged:true,wall_seconds:600,AS_bytes:4294967296,nice:19,native_executed:false,MACHINE_executed:false};
})