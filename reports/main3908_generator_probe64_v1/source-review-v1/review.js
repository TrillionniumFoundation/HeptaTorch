function reviewGenerator64(I,M,U){
const checks=[];
function ok(v,n,e){if(!v)throw Error("Generator64 SOURCE: "+n);checks.push({name:n,status:"PASS",evidence:e===undefined?null:e});}
function canon(v){if(Array.isArray(v))return"["+v.map(canon).join(",")+"]";if(v&&typeof v==="object")return"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";return JSON.stringify(v);}
const eq=(a,b)=>canon(a)===canon(b),id=s=>U.identity(s),has=(s,t,n)=>ok(s.includes(t),n||t);
ok(M.schema==="heptatorch.main3908.generator-probe64.review-inputs.v1"&&M.scope==="SOURCE_ONLY_NO_ARCHIVE_OR_PYTHON_EXECUTION","fixed SOURCE map");
ok(Object.keys(I).length===M.inputs.length&&M.inputs.length===M.expected_count,"complete named source inputs");
let bytes=0;
for(const r of M.inputs){ok(typeof I[r.role]==="string"&&eq(id(I[r.role]),{bytes:r.bytes,sha256:r.sha256}),"full input "+r.role,{blob:r.blob,bytes:r.bytes,sha256:r.sha256});bytes+=r.bytes;}
ok(bytes===M.expected_bytes,"whole input census",bytes);
const C=JSON.parse(I["current:contract.json"]),P=JSON.parse(I["original:plan"]),N=JSON.parse(I["original:native_contract"]),GM=JSON.parse(I["original:generator_manifest"]);
const co=I["current:compose.py"],pf=I["current:preflight.py"],cm=I["current:common.py"],ex=I["current:export.py"],wf=I["current:workflow.yml"],rd=I["current:README.md"],B=I["original:builder"],O=I["original:owners"],R=I["original:restore"];
const ns="tools/current_runtime/main3908_generator_probe64_v1";
ok(C.namespace===ns&&C.fixed_parent_commit===M.fixed_parent_commit&&M.fixed_parent_commit==="5d19332f36bbc7b6a8193c1098c64d0bc96ec287","independent namespace fixed parent");
ok(C.native_execution_enabled===false&&C.qualification==="HOLD"&&C.actual_source_preflight===null,"actual source/native remain unmeasured");
ok(C.original64_cold_manifest_unchanged&&C.canonical800_unchanged&&C.original131_unchanged,"old profiles unchanged");
ok(eq(C.source,P.source)&&P.units_planned===64&&P.complete_function_count===3908,"complete original source/64");
ok(eq(C.original_builder_limits,P.unchanged_original_builder_limits)&&eq(C.original_native_limits,N.limits)&&eq(C.original_builder_limits,N.source_partition_limits)&&eq(C.packing_limits,P.unchanged_original_packing_limits),"whole original limits");
ok(C.original_builder_limits.link_bytes===8388608&&C.original_native_limits.link_bytes===33554432&&C.original_native_limits.image_bytes===16777216,"separate source builder8MiB and native image16 limits");
for(const [k,v]of Object.entries({source_bytes:1048576,object_bytes:1048576,objects:64,functions:256,blocks:2560,instructions:8192}))ok(C.original_builder_limits[k]===v,"original cap "+k);
ok(eq(C.packing_limits,{functions:65,blocks:1000,instructions:3600}),"original packing");
ok(eq(C.original_call_sites,{all:43583,external:32732,strict_external_limit:32768}),"old call census and strict gate");
ok(eq(C.source_parts,N.source_parts)&&C.source_parts.length===5,"five original source parts");
let offset=0;
for(const [i,p]of C.source_parts.entries()){ok(p.ordinal===i&&p.offset===offset,"contiguous part "+i);ok(eq(C.repository_inputs[p.path],{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole aggregate pin "+i);offset+=p.bytes;}
ok(offset===12839315&&offset===C.source.bytes,"complete aggregate extent");
ok(P.unit_roster.length===64&&P.unit_storage_receipts.length===64,"full64 unit mappings");
const positions=new Map(P.unit_roster.map((r,i)=>[r.name,i]));let calls=0,cross=0,defs=0;
for(const [i,r]of P.unit_roster.entries()){
const s=P.unit_storage_receipts[i],p="tools/current_runtime/main3884_call_forwarders_source_v1/"+r.path,m=P.complete_unit_call_metrics[i];
ok(s.ordinal===i&&s.name===r.name&&s.path===r.path&&eq({bytes:s.bytes,sha256:s.sha256},r.source),"source storage row "+i);
ok(eq(C.repository_inputs[p],{blob_sha:s.blob_sha,bytes:s.bytes,sha256:s.sha256}),"contract original unit pin "+i);
ok(r.functions===r.complete_defined_function_order.length&&r.functions<=65&&r.blocks<=1000&&r.instructions<=3600&&r.signatures<=256&&r.source.bytes<=1048576,"complete original cost row "+i);
ok(P.module_dependencies[r.name].every(d=>positions.has(d)&&positions.get(d)<i),"original forward module DAG row "+i);
ok(m.name===r.name&&Number.isSafeInteger(m.all_call_sites)&&Number.isSafeInteger(m.predicted_external_call_sites)&&m.predicted_external_call_sites<=m.all_call_sites,"complete call metric row "+i);
calls+=m.all_call_sites;cross+=m.predicted_external_call_sites;defs+=r.functions;
}
ok(calls===43583&&cross===32732&&defs===3936,"original whole call/definition sums");
const packed=P.unit_roster.slice(1,-1).flatMap(r=>r.complete_defined_function_order),topo=P.whole_original_topological_function_order;
ok(new Set(packed).size===3908&&new Set(topo).size===3908&&eq([...packed].sort(),[...topo].sort()),"whole packed/topological domains");
ok(!eq(packed,topo)&&pf.includes("positions[target] < positions[name]")&&!pf.includes('body_order == plan["whole_original_topological_function_order"]'),"packing is not equated to topology");
const ownerRow=P.unit_roster[63];ok(ownerRow.name==="owners"&&eq(id(O),ownerRow.source)&&eq(C.Owner_source,ownerRow.source),"whole original Owner");
const header=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\([A-Za-z_][A-Za-z_0-9]*\))\n/;
let at=O.indexOf("\n",O.indexOf("\n")+1)+1;const imports={},ownerBodies=[],abis={};
while(at<O.length){const m=header.exec(O.slice(at));ok(!!m,"complete Owner header "+at);const a=[m[2]?m[2].split(",").map(p=>p.split(":")[1]):[],m[3]?m[3].split(","):[],m[4]?m[4].split(",").sort():[]];abis[m[1]]=a;
if(m[5]==="external()"){imports[m[1]]=a;at+=m[0].length;}else{const end=O.indexOf("\nend\n",at+m[0].length);ok(end>=0,"whole Owner function "+m[1]);const body=O.slice(at,end+5);ownerBodies.push({name:m[1],source:id(body),ABI:a,calls:(body.match(/ = call\(/g)||[]).length});at=end+5;}}
ok(at===O.length&&ownerBodies.length===10&&Object.keys(imports).length===21&&eq(imports,ownerRow.imports)&&eq(ownerBodies.map(b=>b.name),ownerRow.complete_defined_function_order),"all10 Owner bodies and21 complete ABI imports");
ok(eq(abis.step[0],["readbuf","mutbuf","buffer","readbuf"]),"actual4-argument step");
ok((O.match(/^block /gm)||[]).length===73&&(O.match(/ = /g)||[]).length===249,"complete Owner73/249");
for(const t of ['"owners": "09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"','require(sha(unit_raw) == SUPPORT[name], "changed pinned support unit: " + name)','return raw, units, summary','return (tuple(p.split(b":")[1] for p in parameters), results, tuple(sorted(effects)))'])has(B,t,"actual frozen builder interface "+t);
for(const t of ['builder.check_sources(manifest, source_root, bind)','if path == virtual:','"aggregate_physical_file_claimed": False','compiled_all_declared_Python_sources','all(value == 0 for value in C.COUNTERS.values())'])has(pf,t,"original64/source-only interface "+t);
for(const t of ['current["definitions"][name] == body','current["signatures"][name] == source["signatures"][name]','current["calls"][name] == source["calls"][name]','row["abi"] == old["signatures"][name]','row["abi"] == old["imports"][name]','removed_local == ["step"]','append(owner["module"], "owners", "module"','export = b"exports(step,close,probe)\\n"','append(row["raw"], source_name, row["name"], row["start"], row["end"])','restored == original, "complete coordinate source inverse ','restored == original, "complete whole-body source inverse ','current["imports"] == expected_imports and "step" not in current["imports"]'])has(co,t,"exact joint copy/inverse "+t);
for(const t of ['type(value) is tuple and len(value) == 3','all(type(part) is tuple for part in value)','type(token) is bytes','token.decode("ascii", "strict")','len(records) == 64 <= builder.LIMITS["objects"]','external < strict_limit','strict_limit == 32768','provider["ordinal"] < ordinal','provider["ABI"] == abi(signature, C)'])has(co,t,"strict ABI/cap/provider guard "+t);
for(const t of ['complete["complete_unit_roster"][:-1] == original["complete_unit_roster"][:-1]','complete["complete_unit_call_metrics"][:-1] == original["complete_unit_call_metrics"][:-1]','complete["complete_body_bindings"][:-1] == original["complete_body_bindings"][:-1]','complete["total_native_defined_functions"] == 3937','complete["global_exports"] == 3920','- ledger["original_probe_step_calls"]'])has(pf,t,"complete old63 and actual probe population "+t);
const g=C.original_generator;
ok(GM.file_count===62&&Object.keys(GM.files).length===62&&Object.values(GM.files).reduce((s,r)=>s+r.bytes,0)===709160&&GM.payload_bytes===709160,"whole62 manifest");
ok(eq(GM.files["probe.hia"],{...g.probe,mode:420})&&eq(GM.files["frozen/probe.hia"],g.frozen_probe),"actual2659 probe and2647 frozen pins");
ok(g.archive.bytes===63116&&g.archive.sha256==="08a61e25450142adcdcd9741ea298d2bcbfd9063fa195c2d824574217e394e88"&&g.manifest.sha256===id(I["original:generator_manifest"]).sha256,"full original archive/manifest");
for(const t of ["embedded_manifest=False","pins['package-manifest.json']","seen == set(pins)","member.isfile()","with path.open('xb')"])has(R,t,"original safe restore "+t);
has(I["original:generator_fixtures"],"def restore_qualifier740");has(I["original:generator_fixtures"],"embedded_manifest=True");
for(const t of ['decoder.eof and decoder.unused_data == b""','embedded_manifest=True','len(rows) == 63','embedded == manifest_raw','probe == source04 and frozen == source04_frozen','len(matches) == frozen.count(old) == 4','frozen.replace(old, new) == probe','probe.replace(new, old) == frozen','"archived_Python_or_HIA_executed": False'])has(pf,t,"full source restoration "+t);
for(const t of ["entry_tool_and_probe_processes=71","one actual original probe compilation","objects[::-1]"])has(I["original:generator131"],t,"original qualifier ledger "+t);
ok(g.original_compile_events===11&&g.original_tool_probe_events===71&&g.original_standalone_probe_compilation_retained&&g.reordered_service_uses_original64_objects&&g.joint_compile_ledger==="SEPARATE_PREPARATION_NOT_ORIGINAL_TOOL_COUNTS","original11/71 and reordered64 separate from new preparation");
const f=C.required_future_runtime;ok(f.protocol==="HIASTKR1"&&f.qualified_image16_compiler===null&&f.qualified_image16_stack_link_service===null&&f.actual_probe_image===null&&f.qualification==="HOLD"&&!f.old8MiB_tool_substitution_allowed&&f.original_HIACGS01_runtime_is_not_a_probe_service,"separate image16 HIASTKR1 qualification remainsHOLD");
ok(f.known_prior_HIACGS01_image_evidence.bytes===14401536&&f.known_prior_HIACGS01_image_evidence.sha256==="29e86f95955720263a44ddb444487bf2b62c7447282fd3e038afd5860ec8f166"&&!f.known_prior_HIACGS01_image_evidence.is_same_workspace_probe_receipt,"old image identity is not probe identity");
for(const t of ["subprocess.","os.exec","os.spawn",'str(arguments[0]).split(".")[0] == "torch"',"socket.connect","st_mtime_ns","st_ctime_ns","st_nlink","before, opened, closed, path.lstat()"])has(cm,t,"source-only audit/physical interface "+t);
has(pf,'sorted(path.name for path in output.iterdir()) == ["syntax.json"]');has(pf,'pin == rows["package:" + name]["identity"]');
ok((pf.match(/reject\("/g)||[]).length===6&&pf.includes("len(results) == 7"),"planned7 concrete source controls");
let count=0,total=0;for(const[p,r]of Object.entries(C.package_inputs)){ok(eq(id(I["current:"+p.slice(ns.length+1)]),{bytes:r.bytes,sha256:r.sha256}),"whole current package pin "+p);count++;total+=r.bytes;}
for(const[p,r]of Object.entries(C.repository_inputs)){ok(/^[0-9a-f]{40}$/.test(r.blob_sha)&&Number.isSafeInteger(r.bytes)&&r.bytes>0&&/^[0-9a-f]{64}$/.test(r.sha256),"fixed original source pin "+p);count++;total+=r.bytes;}
ok(count===C.input_count&&total===C.input_bytes&&Object.keys(C.repository_inputs).length===77&&Object.keys(C.package_inputs).length===5,"complete77+5 source denominator");
const d=JSON.parse(I["derivation:export"]);ok(d.complete_original_source===I["original:export_basis"]&&d.complete_current_source===ex,"whole exporter derivation");
let transformed=d.complete_original_function;
for(const e of d.edits){ok(transformed.split(e.before).length-1===e.count,"export forward "+e.before);transformed=transformed.split(e.before).join(e.after);}
ok(transformed===d.complete_current_function,"full export function forward");
for(const e of [...d.edits].reverse()){ok(transformed.split(e.after).length-1===e.count,"export inverse "+e.after);transformed=transformed.split(e.after).join(e.before);}
ok(transformed===d.complete_original_function&&d.new_prefix+d.complete_current_function+d.new_suffix===ex,"complete original export inverse");
ok(eq(C.limits,{single_report_bytes:16777216,total_report_bytes:67108864,part_bytes:900000,chunk_characters:16384,total_encoded_characters:4194304}),"bounded original codec dimensions");
for(const t of ['total_encoded + len(encode(record)) <= limits["total_encoded_characters"]','path=name, part=meta["index"], index=index, count=len(chunks),','encoding="base64-zlib", data=data)','identity(raw) == row["identity"] and state == row["physical"]'])has(ex,t,"full export protocol "+t);
ok(C.report_names.length===13&&C.report_names.every(p=>ex.includes('"'+p+'"')),"all13 full report paths and failure");
ok(wf.split("\n").filter(l=>l.startsWith("      - name:")).length===7&&wf.split("\n").filter(l=>l.trim()==="if: always()").length===2,"seven source-only workflow steps and preservation");
ok((wf.match(/actions\/checkout@d23441a48e516b6c34aea4fa41551a30e30af803/g)||[]).length===2&&wf.includes("actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"),"complete immutable actionpins");
for(const p of Object.keys(C.repository_inputs))ok(wf.split("\n").filter(l=>l.trim()==="/"+p).length===1,"complete parent checkout path "+p);
const pins=[...wf.matchAll(/--contract-sha256 "([0-9a-f]{64})"/g)].map(m=>m[1]);ok(pins.length===4&&pins.every(v=>v===id(I["current:contract.json"]).sha256),"all4 contract consumerpins");
for(const phase of ["before","compose","after"])has(wf,'preflight.py" --phase '+phase+' --repository "$GITHUB_WORKSPACE/.generator-probe64-parent"',"exact CLI "+phase);
for(const p of C.Python_files){const r=C.package_inputs[p];has(wf,'"'+r.sha256+'" "'+p+'"',"whole shell source pin "+p);has(wf,'"'+p+'":{"bytes":'+r.bytes+',"sha256":"'+r.sha256+'"}',"actual syntax bytes pin "+p);}
for(const t of ['ast.parse(raw, filename=str(path))','compile(raw, str(path), "exec", dont_inherit=True, optimize=0)','target = out / "syntax-failure.json"','result["complete_traceback"] = traceback.format_exc()'])has(wf,t,"first actual CPython syntax/failure "+t);
ok(!wf.includes("pip install")&&!wf.includes("native_build.py")&&!wf.includes("--compiler "),"no native or Torch workflow command");
for(const t of ["HIASTKR1","HIACGS01","HOLD","71-tool/probe","11-compile","4MiB","Source success"])has(rd,t,"README scope "+t);
return{schema:"heptatorch.main3908.generator-probe64.source-interface-review.v1",status:"PASS_SOURCE_ONLY_GENERATOR64_COMPOSER_AND_INTERFACE_REVIEW",checks:checks.length,complete_checks:checks,complete_input_count:M.inputs.length,complete_input_bytes:bytes,complete_input_roster:M.inputs,complete_original_Owner_bodies:ownerBodies,current_source_files:M.inputs.filter(r=>r.role.startsWith("current:")),actual_probe_archive_decoded:false,actual_original64_reparsed:false,actual_joint_source_identity:null,actual_joint_costs:null,actual_CPython_controls_executed:false,actual_Python_native_or_Torch_executed:false,actual_native_qualification:"HOLD",scope:"Complete source/interface review only; independent actual CPython source gate still required.",original64_cold_manifest_changed:false,original131_or_canonical800_qualification_changed:false};
}