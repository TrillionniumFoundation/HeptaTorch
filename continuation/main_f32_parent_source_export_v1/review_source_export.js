(async function reviewMainF32SourceExport(readWholePinnedBlob, identityUTF8) {
"use strict";
const DERIVATION = {"path":"continuation/main_f32_parent_source_export_v1/complete-source-contract.json","blob_sha":"3ecd5826fe048fb2bf8de3c91e4249e980de4faa","bytes":67174,"sha256":"913b6e3a9a5c373ed8038d46fa7a9eb82c1da72caecc87672f58fb642ebeb2a7"};
const checks=[], facts=[], bodies=new Map();
function need(condition,label){if(!condition)throw Error(label);checks.push(label);}
function norm(v){if(Array.isArray(v))return v.map(norm);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,norm(v[k])]));return v;}
function same(a,b){return JSON.stringify(norm(a))===JSON.stringify(norm(b));}
function pinOK(p){return p&&typeof p.path==="string"&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256);}
function uniquePart(raw,a,b){need(raw.split("\n"+a).length===2&&raw.split("\n"+b).length===2,"unique complete region "+a);return raw.slice(raw.indexOf(a)+a.length,raw.indexOf(b));}
function get(pin){const k=pin.path+"\0"+pin.blob_sha;need(bodies.has(k),"whole file available "+pin.path);return bodies.get(k);}
function fn(raw,name){const m=new RegExp("^def "+name+"\\([^\\n]*\\):","m").exec(raw);need(!!m,"complete Python function "+name);const tail=raw.slice(m.index);const next=tail.slice(tail.indexOf("\n")+1).search(/^(?:def |class |if __name__)/m);return next<0?tail:tail.slice(0,tail.indexOf("\n")+1+next);}
async function full(p){
  need(pinOK(p),"complete four-field immutable pin "+p.path);
  const raw=await readWholePinnedBlob(p);
  need(typeof raw==="string","complete UTF8 text "+p.path);
  const id=await identityUTF8(raw);
  need(id.bytes===p.bytes&&id.sha256===p.sha256&&id.blob_sha===p.blob_sha,"complete three identities "+p.path);
  bodies.set(p.path+"\0"+p.blob_sha,raw);facts.push({...p});return raw;
}
const D=JSON.parse(await full(DERIVATION));
const I=JSON.parse(await full(D.runtime.input));
const registry=new Map();
function add(p){need(pinOK(p),"registry immutable pin "+p.path);const k=p.path+"\0"+p.blob_sha;if(registry.has(k))need(same(registry.get(k),p),"same registry descriptor "+p.path);else registry.set(k,p);}
for(const p of Object.values(D.runtime))add(p);
for(const p of Object.values(D.source_origins))add(p);
for(const p of Object.values(I.fixed_main_files))add(p);
for(const h of D.retained_helpers){add(h.original);add(h.after);}
const pending=[...registry.values()].filter(p=>!bodies.has(p.path+"\0"+p.blob_sha));
const results=await Promise.allSettled(pending.map(p=>readWholePinnedBlob(p)));
for(let i=0;i<pending.length;i++){
 const p=pending[i],r=results[i];
 need(r.status==="fulfilled","whole independent input read "+p.path);
 const raw=r.value;need(typeof raw==="string","entire original UTF8 "+p.path);
 const id=await identityUTF8(raw);need(same(id,{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"all immutable original identities "+p.path);
 bodies.set(p.path+"\0"+p.blob_sha,raw);facts.push({...p});
}
const program=get(D.runtime.export),workflow=get(D.runtime.workflow);
const R=get(D.source_origins.rebuild),V=get(D.source_origins.verify),T=get(D.source_origins.restore);
const E=JSON.parse(get(D.source_origins.index)),L=JSON.parse(get(D.source_origins.lock));
const N=JSON.parse(get(D.source_origins.namespace)),B=JSON.parse(get(D.source_origins.bundle));
need(I.schema==="heptatorch.main-f32-parent-source-export.input.v1"&&I.repository==="TrillionniumFoundation/HeptaTorch","fixed input schema and repository");
need(I.main_commit==="e452f2518b743c202ee12d4f073f7a7b7aef8cf6"&&I.main_tree==="812474713a9790fc6c65ba281f5e9c7dbc5655cb","frozen e452 commit and tree independent of moving main");
need(same(I.selections,["parent","bitmap-cfg"]),"two explicit selections");
need(same(I.programs.export,D.runtime.export)&&same(I.programs.supervisor,D.runtime.supervisor)&&same(I.programs.emitter,D.runtime.emitter)&&same(I.programs.publisher_origin,D.runtime.publisher_origin),"entire current program bindings");
need(Object.keys(I.programs).length===4&&Object.keys(I.fixed_main_files).length===12,"four current and twelve frozen physical roles");
need([...Object.values(I.programs),...Object.values(I.fixed_main_files)].filter(p=>p.path.endsWith(".py")).length===11,"eleven checkout Python files compiled before use");
for(const [role,orig] of [["rebuild","rebuild"],["leaf_lock","lock"],["source_index","index"],["parent_namespace","namespace"],["source_bundle","bundle"],["parent_restore","restore"],["parent_verify","verify"],["parent_rebuild","parent_rebuild"],["bitmap_transform","bitmap_transform"],["cfg_module","cfg_module"],["cfg_transform","cfg_transform"]])need(same(I.fixed_main_files[role],D.source_origins[orig]),"fixed original role "+role);
need(get(I.fixed_main_files.parent_namespace_alias)===get(I.fixed_main_files.parent_namespace),"whole parent namespace alias equal without merging source domains");
for(const h of D.retained_helpers)need(get(h.original)===get(h.after)&&h.whole_unchanged===true,"entire retained helper unchanged "+h.after.path);
const inherited=uniquePart(program,"# BEGIN_UNCHANGED_BLOB_HELPERS\n","# END_UNCHANGED_BLOB_HELPERS");
const parent=get(D.runtime.publisher_origin);
const expected=parent.slice(parent.indexOf(D.copied_publisher_region.begin),parent.indexOf(D.copied_publisher_region.end));
need(inherited===expected&&inherited===D.copied_publisher_region.raw,"entire original blob publisher helper region unchanged");
need(same(await identityUTF8(inherited),D.copied_publisher_region.identity),"entire inherited helper region identity");
need(program.includes(D.copied_NoRedirect.body)&&get(D.source_origins.rangeOriginal).includes(D.copied_NoRedirect.body),"complete original no-redirect class unchanged");
need(same(await identityUTF8(D.copied_NoRedirect.body),D.copied_NoRedirect.identity),"complete no-redirect body identity");
const em=get(D.runtime.emitter),edit=D.emitter_exact_edit;
need(em.split(edit.before).length===2&&edit.count===1,"single complete original emitter sort key");
const derived=em.replace(edit.before,edit.after);
need(derived.split(edit.after).length===2&&derived.replace(edit.after,edit.before)===em,"complete emitter whole forward and inverse");
need(program.includes("before = '"+edit.before+"'")&&program.includes("after = '"+edit.after+"'"),"production emitter exact same one-literal derivation");
need(program.includes('need(copied == inherited, "complete inherited immutable publisher helpers unchanged")'),"production rechecks full helper region");
need(Object.keys(L.files).length===85&&Object.keys(N.files).length===143,"complete frozen namespaces 86 and 144 including own manifests");
for(const [role,p] of Object.entries(I.fixed_main_files)){
 if(role==="leaf_lock"||role==="parent_namespace")continue;
 const parentPrefix=I.parent_namespace+"/",leafPrefix=I.source_namespace+"/";
 const base=p.path.startsWith(parentPrefix)?parentPrefix:leafPrefix;
 const roster=base===parentPrefix?N.files:L.files;
 const relative=p.path.slice(base.length);
 need(!!roster[relative]&&roster[relative].bytes===p.bytes&&roster[relative].sha256===p.sha256&&roster[relative].mode===420,"full fixed file is in exact original namespace "+role);
}
need(B.shards.length===99&&B.blob_count===879&&B.file_count===2113&&B.restored_bytes===612318776,"complete original bundle population");
need(same(B.compressed,I.compressed_bundle)&&same(B.uncompressed,I.uncompressed_bundle),"entire compressed and expanded source identities");
for(const s of B.shards)need(N.files[s.name].bytes===s.bytes&&N.files[s.name].sha256===s.sha256,"every original shard descriptor retained "+s.name);
need(B.compressed.bytes===51568104&&B.uncompressed.bytes===628679279,"original whole compressed and decoded byte counts");
need(T.includes('z=lzma.LZMADecompressor();raw=z.decompress(compressed,max_length=index["uncompressed"]["bytes"]+1)')&&T.includes('z.eof and not z.unused_data and pin(raw)==index["uncompressed"]'),"original exact full LZMA decompression and trailing-data checks retained");
need(T.includes('assert pin(compressed)==index["compressed"]')&&T.includes('assert len(files)==index["file_count"]and len(payload["blobs"])==index["blob_count"]'),"original entire compressed bytes and restored mapping checks retained");
need(T.includes('os.fchmod(f.fileno(),e["mode"])')&&T.includes('PASS_EXACT_MEMBERS_BYTES_MODES'),"original all restored bytes and modes preserved");
need(R.includes('def run(root,label,argv,timeout=900,parse_output=True):'),"unchanged inner 900-second function default");
const rp=fn(R,"parent"),argv=fn(program,"source_argv");
need(rp.includes('run(root,"restore-parent"')&&rp.includes('run(root,"verify-parent"'),"both original full restore and nine-inverse child calls retained");
need(rp.includes('"-I","-B","-S"')&&V.includes('set(expected)=={"base","capacity","conv","adam","d9ff","cumulative_v2","cumulative_v3","forward","clone"}'),"original child flags and complete nine inverse names");
need(argv.includes('"--variant", "bitmap-cfg"')&&argv.includes('"--parent-namespace"')&&!argv.includes("--build-native"),"source argv requests exact original source proof without cold build");
need(V.includes('assert restored[category]==prior')&&V.includes('assert forward==value')&&V.includes('assert external==Q["external_calls"]==24053'),"original full forward and inverse values and call census");
need(R.includes('cfg_complete_event_and_control_proof_replayed":variant=="bitmap-cfg"')&&R.includes('assert inverse==before'),"existing bitmap-cfg whole source inverse retained");
need(same(E.limits,I.original_build_limits)&&Object.keys(E.limits).length===14&&same(D.restoration_contract.original_build_limits,E.limits),"all fourteen original builder limits unchanged");
need(E.parent.native.bytes===16777216&&E.parent.native.sha256==="3e37724f2177ac83ffc66906804d98a7b6471cab836352fd853ac98eab404753","original parent native identity remains descriptive source provenance");
need(same(E.parent.restoration,D.restoration_contract.whole_restoration_receipt),"whole original restoration receipt contract");
const maps={parent:{source82:E.parent82,client14:E.parent14,logical_files:96,logical_bytes:31675941},"bitmap-cfg":{source82:E.variants["bitmap-cfg"].after82,client14:E.parent14,logical_files:96,logical_bytes:31664625}};
need(same(I.source_domains,maps)&&same(D.domain_contract.source_domains,maps),"complete two-domain declarations exactly equal original source index");
const partRows=[];
for(const [selection,v]of Object.entries(maps)){
 need(Object.keys(v.source82).length===82&&Object.keys(v.client14).length===14,"complete 82 and actual14 paths "+selection);
 const entries=[...Object.values(v.source82),...Object.values(v.client14)];
 need(entries.reduce((s,e)=>s+e.bytes,0)===v.logical_bytes,"complete logical byte census "+selection);
 const low=entries.reduce((s,e)=>s+Math.max(1,Math.ceil(e.bytes/400000)),0),high=entries.reduce((s,e)=>s+Math.max(1,Math.ceil(e.bytes/399997)),0);
 need(low===157&&high===157&&entries.every(e=>e.bytes<=16777216),"UTF8 codepoint conservative part bound and every file bound "+selection);
 partRows.push({selection,logical_files:96,logical_bytes:v.logical_bytes,minimum_parts:low,maximum_parts:high});
}
const oldClient=Object.keys(E.parent82).filter(p=>p.startsWith("client/heptatorch/")).sort();
need(oldClient.length===13&&same(oldClient,D.domain_contract.parent_legacy_client_paths),"thirteen historical source-domain client paths retained verbatim");
const shared=oldClient.map(p=>({source_path:p,client_path:p.slice(7),source:E.parent82[p],client:E.parent14[p.slice(7)]}));
const equal=shared.filter(v=>same(v.source,v.client)),different=shared.filter(v=>!same(v.source,v.client));
need(equal.length===8&&different.length===5&&same(equal,D.domain_contract.equal_body_mappings)&&same(different,D.domain_contract.different_body_mappings),"eight identical and five differing client bodies remain separate domains");
need(same(D.domain_contract.actual_only_client_paths,["heptatorch/_functional_partition.py"])&&!D.domain_contract.domains_merged&&!D.domain_contract.unique_path_count_claimed,"actual-only partition module and no merged96-source claim");
const limits={source_seconds:1800,original_restore_seconds:900,original_verify_seconds:900,publication_seconds:900,read_seconds:600,max_member_bytes:16777216,max_selected_bytes:67108864,part_bytes:400000,max_parts:157,max_POSTs:158,max_GETs:158,api_bytes:2097152,console_bytes:2097152,retries:0};
need(same(I.limits,limits),"all complete source IO and original execution budget fields");
for(const s of ['MAX_GIT_POSTS = 158','MAX_GIT_GETS = 158','PART_BYTES = 400000','API_LIMIT = 2097152','SELECTED_LIMIT = 64 * 1024 * 1024'])need(program.includes(s),"production exact fixed limit "+s);
need(program.includes('S.execute(source_argv(source, output, I), directory, 1800,')&&program.includes('receipt["timeout_seconds"] == 1800')&&program.includes('0 <= receipt["elapsed_seconds"] < 1800'),"same unchanged supervisor and stopped execution deadline gate");
need(program.includes('time.monotonic() - started < 900')&&program.includes('time.monotonic() - started < 600'),"publication and pure read deadlines explicit");
const srcRead=fn(program,"read_source");
for(const s of ['receipt["stdout_EOF"] is True','receipt["stderr_EOF"] is True','receipt["forced_cleanup"] is False','receipt["cleanup_errors"] == []','receipt["running_descendants_after_cleanup"] == []','receipt["terminated_process_groups"] == []','"exact-PID-starttime-and-pidfd-signals"','"whole original inner process stream"','"original nine full source/client inverse outcomes retained"'])need(srcRead.includes(s),"complete original stopped source guard "+s);
const pub=fn(program,"publish"),reader=fn(program,"read_publication");
need(pub.includes('os.environ.pop("F32_SOURCE_EXPORT_TOKEN", None)')&&program.split("F32_SOURCE_EXPORT_TOKEN").length===2,"token consumed only by publication implementation");
need(program.includes('"https://api.github.com/repos/" + EXPECTED["repository"] + relative')&&program.includes('re.fullmatch(r"/git/blobs/[0-9a-f]{40}", relative)')&&!program.includes("/git/refs"),"only fixed-repository immutable API route expressions");
for(const s of ['"attempted or failed immutable blob is never retried"','"WHOLE_READBACK_VERIFIED"','"every original UTF8 byte preserved by Git readback"','"canonical complete base64 body"'])need(program.includes(s),"unchanged publication whole-byte gate "+s);
for(const s of ['"every complete original rejoined from remote bytes"','"entire exact original POST body identity"','"whole remotely read manifest equals local manifest"','"entire original response-file membership"','"no omitted or unbound published object"','"new_HTTP_requests":0'])need(reader.includes(s),"independent pure readback gate "+s);
need(!reader.includes("publisher.publish(")&&!reader.includes("actual_blob_transport("),"stopped reader creates no new network session");
const tokens=[...workflow.matchAll(/F32_SOURCE_EXPORT_TOKEN/g)].length;
need(tokens===1&&workflow.includes("F32_SOURCE_EXPORT_TOKEN: $"+"{{ github.token }}"),"credential only on one publication step");
need(workflow.split("persist-credentials: false").length===3&&!workflow.includes("skip ci")&&!workflow.includes("schedule:"),"two credential-free checkouts and no skipped or periodic execution");
need(workflow.includes("contents: read")&&workflow.split("contents: write").length===2,"one explicit job-level fixed Git blob publication permission");
need(workflow.includes("ref: "+I.main_commit)&&workflow.includes("path: .main-f32-source-export-main")&&workflow.includes("path: .main-f32-source-export-current"),"distinct actual current and frozen checkout roots");
need(workflow.includes("main-f32-source-export:")&&program.includes('context["GITHUB_JOB"] == "main-f32-source-export"'),"actual fixed job context");
need(workflow.includes("EXPORT_INPUT_SHA256: "+D.runtime.input.sha256),"workflow complete exact input hash");
const py=workflow.split("<<'PY'\n")[1].split("\n          PY")[0].split("\n").map(l=>l.slice(10)).join("\n")+"\n";
need(py.includes('compile(raw, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)')&&!py.includes("exec(")&&py.includes('sum(r["compiled_only"] for r in rows) == 11'),"actual preflight compiles entire eleven-program closure without importing");
for(const cmd of ["prepare","publish","read","emit"])need(workflow.includes("export_source.py "+cmd+" \\")&&workflow.includes('--selection "$SOURCE_SELECTION"'),"explicit public CLI "+cmd);
need(same([...workflow.matchAll(/timeout-minutes: (\d+)/g)].map(x=>Number(x[1])),[90,5,5,2,31,16,11,3,10]),"all step and whole-job time bounds exact");
need(D.budget.workflow_step_sum_minutes===83&&D.budget.unallocated_job_minutes===7&&D.budget.workflow_step_minutes.reduce((a,b)=>a+b,0)===83,"complete83-minute step envelope within90-minute job");
need(get(D.source_origins.leaf_workflow).includes("timeout-minutes: 30")&&get(D.source_origins.parent_workflow).includes("timeout-minutes: 45"),"original workflow budget provenance retained");
need(I.console.budget===2097152&&I.console.roles.length===33,"single bounded console and all33 original output roles");
need(new Set(I.console.roles.map(r=>r[0])).size===33&&new Set(I.console.roles.map(r=>r[1])).size===33,"entire unique role/path roster");
for(const [role,path]of I.console.roles)need(typeof role==="string"&&typeof path==="string"&&!path.startsWith("/")&&!path.split("/").includes(".."),"canonical complete role "+role);
for(const role of ["export-failure","publication-failure","export-manifest","publication-result","final-readback","source-stderr","launch-preflight-stderr","launch-prepare-stderr","launch-publish-stderr","launch-read-stderr"])need(program.includes('"'+role+'"')&&I.console.roles.some(r=>r[0]===role),"full-payload failure/manifest priority "+role);
need(program.includes('need(row["mode"] == "complete"')&&program.includes('"single complete bounded framed console"'),"present priority roles must receive whole payload within unchanged budget");
need(workflow.includes('if [ -f "$LAUNCH/preflight.$suffix" ]')&&workflow.includes('cp "$LAUNCH/preflight.$suffix" "$SCOPE/launch-preflight.$suffix"'),"early preflight failure preserved in the same console role domain");
need(workflow.includes("if: $"+"{{ always() }}"),"failure emitter and artifact always retained");
need(!workflow.includes("--build-native")&&!program.includes("subprocess.run("),"new wrapper adds no cold build or direct alternate child runner");
need(D.pending.CPython_source_recovery===true&&D.pending.actual_GitHub_blob_transfer===true&&D.pending.complete96_source_bodies===true,"all actual source recovery and export qualifications remain pending");
need(Object.values(D.false_qualification).every(v=>v===false)&&D.restoration_contract.hosted_shard_bodies_read===0,"no native numerical qualification or hosted shard recovery claimed");
const distinct=new Map();for(const p of facts)distinct.set(p.blob_sha,p);
return {schema:"heptatorch.main-f32-parent-source-export.hosted-review.v1",
 status:"PASS_COMPLETE_HOSTED_SOURCE_EXPORT_INTERFACE_REVIEW_ONLY",
 derivation:DERIVATION,checks_complete:checks,check_count:checks.length,
 complete_whole_inputs:facts,whole_binding_count:facts.length,
 whole_unique_blob_count:distinct.size,whole_unique_bytes:[...distinct.values()].reduce((s,p)=>s+p.bytes,0),
 selected_domain_bounds:partRows,legacy_client_bodies_equal:8,legacy_client_bodies_different:5,
 complete_namespace_files:230,hosted_shard_bodies_read:0,actual_CPython:false,
 actual_source_recovery:false,actual_API_transfer:false,actual_native:false,actual_Torch:false,
 numerical_qualification:false,original_protocol_or_memory_tests_added:false};
})