(function prepareD29MatchingMachine(C,basis,reportRaw,buildRaw,profileRaw,entryRaw){
"use strict";
const root="/home/qq/HeptaTorch-work/root-d29aab03-native-r70-v1";
const pkg="/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/postbackward-audit-on-dc48-v1/result-v1/package";
function need(x,m){if(!x)throw Error(m);}
function pin(x){return C.pin(C.bytes(x));}
function rep(s,a,b,n){need(s.split(a).length-1===n,"fixed occurrence "+a.slice(0,80));const t=s.split(a).join(b);need(t.split(b).join(a)===s,"complete inverse");return t;}
const bp0=pin(basis),rp=pin(reportRaw),bp=pin(buildRaw),pp=pin(profileRaw),ep=pin(entryRaw);
need(bp0.git_blob_sha==="b782d7b86f5d9433d257d8cfb841f559ea00557b","whole fixed original4a machine controller");
need(rp.git_blob_sha==="c12cca5c7852f9987c723b49ce84c43f5bd1015c"&&bp.git_blob_sha==="eb8b0feb7ae8bd94f7fba968e121fb550ad0c4fa","whole original actual native inputs");
need(pp.bytes===38146&&pp.sha256==="d11b4897e961efcebb07014ce793d842a6dd3d38c2a244cd7ee40bbd66a8521a"&&ep.bytes===11421&&ep.sha256==="d9737a56376ca2000716aa657fbb99953166799b0ffccddd13dfcfbb01f160f3","whole fixed new source roles");
const S=JSON.parse(reportRaw),J=JSON.parse(buildRaw),P=JSON.parse(profileRaw);
need(S.schema==="heptatorch.rel8v2-exactd29aab03.new-local-original65-diagnostic.v1"&&S.status==="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"&&S.exit_code===0&&S.stdout_EOF===true&&S.stderr_EOF===true&&S.whole_inputs_after_equal===true&&S.cleanup_actions.length===0,"actual unique new native terminal");
need(S.source.bytes===16432593&&S.source.sha256==="d29aab03376124b40e58b67b0856703b7217281cfa08a5da024aa501677a1f30","exact new source");
need(J.complete_core_bodies_matched===4726&&J.functions===4726&&J.blocks===45798&&J.instructions===217561&&J.units_planned===64&&J.processes.length===65,"complete new population");
need(P.source_counts.functions===4726&&P.source_counts.blocks===45798&&P.source_counts.instructions===217561&&P.source_counts.units_planned===64,"whole fixed source profile population");
need(S.build.bytes===bp.bytes&&S.build.sha256===bp.sha256&&S.products.image.bytes===16437248&&S.products.image.sha256==="7cdfc90a8a76e67b55419179fb5bb661e918699ae63c6cb30430a5bf508af901"&&J.native_bytes===S.products.image.bytes&&J.native_sha256===S.products.image.sha256,"complete new actual product roles");
need(S.whole_inputs_before[root+"/controls/RUN_NATIVE65.py"].sha256==="819182ed55ad8062941f9d4a3bd36e8a00178bf4a19948cc6e5f858c67567885","actual exact new native controller");
const edits=[];
function edit(before,after,count=1){edits.push({before,after,count});}
edit('PACKAGE=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/clone-view-repair-v1/result-v1/package")','PACKAGE=Path("'+pkg+'")');
edit('BUILD_ROOT=Path("/home/qq/HeptaTorch-work/root-4a70fd0c-native-r70-v1/native65")','BUILD_ROOT=Path("'+root+'/native65")');
edit('EXPECTED_COUNTS={"functions":4723,"blocks":45765,"instructions":217405,"external_calls":27920,"unit_count":64}','EXPECTED_COUNTS={"functions":4726,"blocks":45798,"instructions":217561,"external_calls":27960,"unit_count":64}');
edit('{"functions":4723,"blocks":45765,"instructions":217405,"units_planned":64}','{"functions":4726,"blocks":45798,"instructions":217561,"units_planned":64}');
edit('J["complete_core_bodies_matched"]==4723','J["complete_core_bodies_matched"]==4726');
edit("heptatorch.rel8v2-exact4a70fd0c.new-local-original65-diagnostic.v1","heptatorch.rel8v2-exactd29aab03.new-local-original65-diagnostic.v1");
edit("newrel8v2exact4a70fd0c","newrel8v2exactd29aab03",5);
const fixed={EXPECTED_ENTRY:ep,EXPECTED_PROFILE:pp,EXPECTED_REPORT:rp,EXPECTED_BUILD:bp,EXPECTED_IMAGE:S.products.image};
for(const[k,v]of Object.entries(fixed)){const lines=basis.split("\n").filter(x=>x.startsWith(k+"="));need(lines.length===1,"one fixed actual role");edit(lines[0],k+"="+JSON.stringify({bytes:v.bytes,sha256:v.sha256}));}
let after=basis;for(const e of edits)after=rep(after,e.before,e.after,e.count);
let inverse=after;for(const e of [...edits].reverse())inverse=rep(inverse,e.after,e.before,e.count);
need(inverse===basis&&edits.length===12,"whole4a forward/inverse and only12 identity edits");
for(const prefix of ["EXPECTED_LIMITS=","BLOCK_SPEC=","HELPERS="])need(after.split("\n").find(x=>x.startsWith(prefix))===basis.split("\n").find(x=>x.startsWith(prefix)),"unchanged full fixed role "+prefix);
const begin=basis.indexOf("def block(name):"),end=basis.indexOf("def timed_out(");
need(begin>=0&&end>begin&&after.slice(after.indexOf("def block(name):"),after.indexOf("def timed_out("))===basis.slice(begin,end),"unchanged complete computational block loader and full two-constant builder relation");
return {schema:"heptatorch.d29-original4a-machine64-complete-identity-inverse.v1",before:basis,after,edits,before_pin:bp0,after_pin:pin(after),actual_native_report:rp,actual_build:bp,PROFILE:pp,ENTRY:ep,original_five_blocks_and_helpers_unchanged:true,full_two_constant_builder_relation_unchanged:true,original_header_model_unchanged:true,all14caps_unchanged:true,wall_seconds:600,AS_bytes:4294967296,nice:19,native_executed:false,MACHINE_executed:false};
})