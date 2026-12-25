async function reviewRemainingCFGInterfaces(IO,H) {
"use strict";
const CONFIG={"pins":{"program":{"path":"continuation/main_f32_current86_remaining_cfg_v1/apply_source.py","blob_sha":"eabcb25c676c03535db91400e45ac8ea2a32974b","bytes":26626,"sha256":"1244168f052cc2ddb675bfabebb748d73614a2d215eacc897c2723333cda213c"},"input":{"path":"continuation/main_f32_current86_remaining_cfg_v1/input.json","blob_sha":"3c4e59b2ab46ae818df1dabb2390182c11b3c6c0","bytes":156111,"sha256":"96caaa3adf87f58716359f64017ff759672db311709c734269f776dcc1ef36f1"},"D":{"path":"continuation/main_f32_current86_remaining_cfg_v1/complete-source-derivation.json","blob_sha":"11ff44ba46d6b01fc0a40ff3d10a515a791e5e18","bytes":153818,"sha256":"89fbaddbf95952a20cf77e5caa2ca23619811b2be519eb16982b32b205fd0d05"}},"dependencies":{"source_index":{"path":"tools/current_runtime/ordinary_f32_capacity_transparent_cfg_r46_v1/SOURCE_INDEX.json","blob_sha":"029ed75b7ccf953f174e70a7992d5862a7a87676","bytes":67393,"sha256":"d0484ba4c01c206c3f24e49e9fbafdf09a17d95ba8b5f0ec7e97a3ac640fbd11"},"transform":{"path":"tools/current_runtime/ordinary_f32_capacity_transparent_cfg_r46_v1/TRANSFORM.py","blob_sha":"2802d523d91ae57dfeaa637c07b039027600ae82","bytes":13804,"sha256":"96292ef9913680ee79c0cb6ccd42d8afdd0fc89ea75a9a3f5a6ce65c978d6985"},"rebuild":{"path":"tools/current_runtime/ordinary_f32_capacity_transparent_cfg_r46_v1/rebuild.py","blob_sha":"6dea02562a1af24ad17c7088d11dc7a3280045fc","bytes":17945,"sha256":"2b62019c1808b58ebdd5f7821d439e45c16254d3de186f387835649f70ff92db"},"parent_program":{"path":"continuation/main_f32_current86_conv_pair_v1/apply_source.py","blob_sha":"9dea68c5feca74221d97c73ff7fb2b1a7965de8f","bytes":33106,"sha256":"5dce70cbdb64ce0af56028d17129611a8c2abda543e902a6201a3ef387a5dd39"},"parent_input":{"path":"continuation/main_f32_current86_conv_pair_v1/input.json","blob_sha":"94dcf6ee8bb0e09692a4560fb4c069ad2f94d410","bytes":140447,"sha256":"0739604b411e0e2d2c0e9b93403347794df7c35775feab19843046e785ef527b"},"parent_derivation":{"path":"continuation/main_f32_current86_conv_pair_v1/complete-source-derivation.json","blob_sha":"30d522d44dd3db509a8219174f8a2f72f1573a5a","bytes":151636,"sha256":"e71bc901cd5f60a03fdfac7acb6beff6b9a9a819a4f6321cf58fcee0f2acbb80"},"forward_program":{"path":"continuation/main_f32_current86_fourteen_forward_v1/apply_source.py","blob_sha":"29bc75d0b02361b19c1da62e22ecd16caa1441f4","bytes":25726,"sha256":"892d9866529c30c0b5b17e0ab3ca28d0bc595410f6993ed8bf071cbec88ab7f3"},"adamw_program":{"path":"continuation/main_f32_current86_adamw_v1/apply_source.py","blob_sha":"3cc772816e5d6bdc13f97868ebba5372498ad0d0","bytes":27015,"sha256":"83ab301ae8ab7ddcc78ad9392a81b915dd99f09f7f8fca9d9d6431a113e3d8c9"},"client_program":{"path":"continuation/main_f32_current86_client_union_v1/apply_client.py","blob_sha":"fa708a57ff52e7897d77f76e3021e5c0c3068055","bytes":19404,"sha256":"7f0b3156ed3a7a4fbfe2fde67fadebb90ab761c0e7f5859ddb7372154883a0dd"},"recovery":{"path":"continuation/main_f32_actual_source_recovery_v1/recover_source.py","blob_sha":"9586e813dbbbb8dab01b81f3dc2d668d5bc58ad5","bytes":20724,"sha256":"a7be091ea7151b5ea99ebecacb4b7ee47bab22aa481862747885a2075a3e4eef"},"builder":{"path":"continuation/main_f32_current86_source_union_v1/after/tools/current_runtime/build.py","blob_sha":"75f3101e540c4ea23386a9810b0a5f86e5a6b61a","bytes":18797,"sha256":"9252b61442fae195ead663dd0ceec2327efbb0eaf919dd48c2adc0a4a83de2be"}}};
let checks=0;const reads=[],cache=new Map();
const stable=x=>Array.isArray(x)?x.map(stable):(x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,stable(x[k])])):x);
const eq=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b));
function need(ok,label){checks++;if(!ok)throw new Error("remaining9 interface: "+label);}
function same(a,b,label){need(eq(a,b),label);}
function p3(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
async function whole(p){need(p&&typeof p.path==="string"&&p.bytes<=1048576&&Number.isSafeInteger(p.bytes),"selected complete bounded input");let raw=cache.get(p.blob_sha);if(raw===undefined){raw=await IO.read(p);cache.set(p.blob_sha,raw);}same(H.identity(raw),p3(p),"whole three identities "+p.path);if(!reads.some(r=>r.path===p.path&&r.blob_sha===p.blob_sha))reads.push(p);return raw;}
const source=await whole(CONFIG.pins.program),I=JSON.parse(await whole(CONFIG.pins.input)),D=JSON.parse(await whole(CONFIG.pins.D));
const dep={};for(const[k,p]of Object.entries(CONFIG.dependencies))dep[k]=await whole(p);
const PI=JSON.parse(dep.parent_input),PD=JSON.parse(dep.parent_derivation),E=JSON.parse(dep.source_index),V=E.variants["ten-transparent-cfg"];
same(I.program,CONFIG.pins.program,"new complete program");same(I.derivation,CONFIG.pins.D,"new exact derivation");
same(I.parent_program,D.parent_program,"parent program identity");same(I.parent_input,D.parent_input,"parent input identity");same(PI.program,I.parent_program,"actual original producer program");
same(D.parent_program,CONFIG.dependencies.parent_program,"reviewed parent");same(D.parent_input,CONFIG.dependencies.parent_input,"reviewed parent input");
same(D.original_source_index,CONFIG.dependencies.source_index,"original index");same(D.original_transform,CONFIG.dependencies.transform,"original transform");same(D.original_rebuild,CONFIG.dependencies.rebuild,"original rebuild");
same(JSON.parse(source.match(/^PARENT = (\{[^\n]+\})$/m)[1]),I.parent_program,"literal original P binding");
same(JSON.parse(source.match(/^PARENT_INPUT = (\{[^\n]+\})$/m)[1]),I.parent_input,"literal original PI binding");
same(source.match(/^PROFILE = "([^"]+)"$/m)[1],I.profile,"real current profile");
same(source.match(/^SCHEMA = "([^"]+)"$/m)[1],I.schema,"real input schema");
same(I.profile,D.profile,"derivation profile");
const imap=new Map(I.files.map(p=>[p.path,p])),pmap=new Map(PI.files.map(p=>[p.path,p]));
need(imap.size===I.file_count&&imap.size===451,"451 unique complete runtime descriptors");
need(I.files.reduce((s,p)=>s+p.bytes,0)===I.full_file_bytes&&I.full_file_bytes===75161335,"whole declared runtime bytes");
need(I.files.filter(p=>p.path.endsWith(".py")).length===I.python_files&&I.python_files===53,"53 declared Python files");
need(PI.file_count===397,"original397 descriptor domain");
for(const p of PI.files)same(imap.get(p.path),p,"complete original runtime path retained "+p.path);
same(I.source82,D.source82_after,"current entire82 source map");same(I.client14,D.client14,"current entire14 client map");
same(PI.source82,D.source82_before,"complete original4396 SOURCE map");same(PI.client14,D.client14,"all14 current public clients unmodified");
same(PD.source82_after,D.source82_before,"complete original derivation source map");same(PD.client14,D.client14,"original derivation public client map");
same(I.source_runtime,D.after_runtime,"complete current aggregate descriptor");same(PI.source_runtime,D.before_runtime,"complete old aggregate descriptor");
same(I.source_counts,D.after_counts,"actual input census");
same(D.before_counts,{functions:4396,blocks:44831,instructions:208993,units:64,external_calls:24247},"exact original4396 census");
same(D.after_counts,{functions:4396,blocks:44803,instructions:208973,units:64,external_calls:24242},"exact nine-CFG target census");
same(I.original14_limits,PI.original14_limits,"all14 original limits unchanged");same(D.original14_limits,I.original14_limits,"D original limits");same(E.limits,I.original14_limits,"original capsule limits");
need(Object.keys(I.original14_limits).length===14,"14 strict original limits");
same(Object.keys(D.source82_before).sort(),Object.keys(D.source82_after).sort(),"all82 names retained");
need(Object.keys(D.source82_after).length===82&&Object.keys(D.client14).length===14,"separate82 and14 domains");
const paths=Object.keys(D.source82_before).filter(p=>!eq(D.source82_before[p],D.source82_after[p])).sort();
same(paths,D.changed_source_paths.slice().sort(),"all changed source paths");need(paths.length===6&&82-paths.length===76,"four modules plus aggregate/manifest");
same(D.source82_before["tools/current_runtime/build.py"],D.source82_after["tools/current_runtime/build.py"],"unchanged original physical builder");
same(p3(CONFIG.dependencies.builder),D.source82_after["tools/current_runtime/build.py"],"whole reviewed builder identity");
need(D.original_ten_specs_excluded_names.length===1&&D.original_ten_specs_excluded_names[0]==="conv2d_tracking_core_r46_v1","already-applied Conv core excluded");
const cp=D.original_capsule_prefix;
function capsulePin(row){const pin=D.original_capsule_files[cp+row.path];need(!!pin,"declared original capsule path "+row.path);same({bytes:pin.bytes,sha256:pin.sha256},{bytes:row.bytes,sha256:row.sha256},"original capsule size and SHA "+row.path);same(imap.get(pin.path),pin,"whole original capsule in current runtime "+pin.path);return pin;}
for(const p of Object.values(D.original_capsule_files))same(imap.get(p.path),p,"all declared original capsule files retained "+p.path);
const specs=JSON.parse(await whole(capsulePin(V.specifications))),history=JSON.parse(await whole(capsulePin(V.history)));
const repair=JSON.parse(await whole(capsulePin(V.reader_repair))),measurement=JSON.parse(await whole(capsulePin(V.measurement_repair))),prefixes=JSON.parse(await whole(capsulePin(V.arbitrary_zero_nonzero_proofs)));
need(specs.length===10,"original ten specification population");
const selected=specs.filter(s=>s.name!=="conv2d_tracking_core_r46_v1");
same(selected.map(s=>s.name),D.original_ten_specs_selected_names,"same original ordered nine specifications");
same(D.changed_functions.map(r=>r.name).sort(),selected.map(s=>s.name).sort(),"exact nine complete replacements");
const scopeRows=[];
for(const spec of selected){
 const n=spec.name,row=V.changed[n],scope=JSON.parse(await whole(capsulePin(row.scope))),derived=D.changed_functions.find(r=>r.name===n);
 same(p3(derived.before),p3(capsulePin(row.before)),"complete matching original before pin "+n);
 same(p3(derived.after),p3(capsulePin(row.after)),"complete matching original after pin "+n);
 same(derived.owner,row.owner,"fixed original owner "+n);same(scope.owner,row.owner,"fixed whole caller owner "+n);same(scope.target,n,"whole scope target "+n);
 same(scope.complete_before,{bytes:derived.before.bytes,sha256:derived.before.sha256},"scope full before "+n);
 same(scope.complete_after,{bytes:derived.after.bytes,sha256:derived.after.sha256},"scope full after "+n);
 need(Object.hasOwn(prefixes,n),"original arbitrary-u64 prefix record "+n);
 same(prefixes[n].before,scope.complete_before,"prefix before pin "+n);same(prefixes[n].after,scope.complete_after,"prefix after pin "+n);
 for(const[guard,p]of Object.entries(scope.original_guard_helpers)){const gp=capsulePin(V.guards[guard]);same({bytes:gp.bytes,sha256:gp.sha256},p,"complete original guard "+n+"/"+guard);}
 scopeRows.push({name:n,owner:scope.owner,whole_scope:D.original_capsule_files[cp+row.scope.path],callers:scope.all_actual_unit_callers,guards:scope.original_guard_helpers});
}
need(scopeRows.reduce((s,r)=>s+Object.keys(r.callers).length,0)===13,"thirteen original caller entries in nine whole scope files");
need(Object.hasOwn(scopeRows.find(r=>r.name==="vector_shape").callers,"scan3920v1_19::layernorm"),"layernorm caller retained in common before domain");
need(history.records.length===6&&history.records.filter(r=>r.exit_code!==0).length===2,"six original history records and two failures");
need(history.records.every(r=>r.complete&&r.durable&&r.terminal)&&history.no_original_failure_erased===true&&history.behavior_qualified===false,"historical evidence retains failures and has no transferred behavior qualification");
for(const row of history.records)for(const field of ["public_stdout","public_stderr"])if(row[field])capsulePin(row[field]);
for(const r of [repair,measurement]){capsulePin(r.before);capsulePin(r.after);need(Array.isArray(r.edits)&&r.edits.length>0,"complete original historical repair metadata");}
function funcs(s){const a=[...s.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)[(:]/gm)],o={};for(let i=0;i<a.length;i++){let end=i+1<a.length?a[i+1].index:s.length;const z=s.indexOf("\nif __name__",a[i].index);if(z>=0&&z<end)end=z+1;o[a[i][1]]=s.slice(a[i].index,end).trimEnd()+"\n";}return o;}
const f=funcs(source),P=funcs(dep.parent_program),F=funcs(dep.forward_program),A=funcs(dep.adamw_program),C=funcs(dep.client_program),R=funcs(dep.recovery),B=funcs(dep.builder),G=funcs(dep.transform),J=funcs(dep.rebuild);
function has(s,clauses,label){for(const c of clauses)need(s.includes(c),label+": "+c);}
function no(s,clauses,label){for(const c of clauses)need(!s.includes(c),label+" excludes "+c);}
function arity(s){const m=s.match(/^def\s+\w+\(([\s\S]*?)\):/);need(!!m,"actual Python definition signature");return m[1].split(",").map(x=>x.trim()).filter(Boolean).length;}
same([arity(f.bind),arity(f.construct),arity(f.calculate),arity(f.read_source),arity(f.run_source)],[3,11,13,13,13],"new three-input/six-slot binding and thirteen-position run/read");
same([arity(P.bind),arity(P.read_source),arity(P.run_source)],[3,12,12],"complete original twelve-position parent");
has(f.bind,["P.bind(root, root / PARENT_INPUT[\"path\"], PARENT_INPUT[\"sha256\"])","len(conv_binding) == 6","R = conv_binding[2]","return root, P, R, conv_binding, I, input_fact","for pin in I[\"files\"]:","R.complete(R.relative(root, pin[\"path\"]), pin)"],"complete actual binding and all declared inputs");
has(P.bind,["return root, F, R, fourteen_binding, I, input_fact"],"original Conv actual slot roles");
has(F.bind,["return root, A, R, adamw_binding, I, input_fact"],"original fourteen actual slot roles");
has(A.bind,["return root, C, R, client_binding, I, input_fact"],"original AdamW actual slot roles");
has(f.construct,["parent = P.read_source(*conv_binding, recovery_output, source_output,","client_output, adamw_output, fourteen_output, conv_output)","A = conv_binding[3][1]","parent[\"status\"] == \"PASS_COMPLETE_STOPPED_CONV_PAIR_PUBLIC_SOURCE_READBACK\"","A.whole_tree(R, conv_output / \"source82\", D[\"source82_before\"])","A.whole_tree(R, conv_output / \"client14\", D[\"client14\"])","len(selected) == 9","after = dict(before)","A.replace_whole(after[rel], b, a,","inverse = dict(after)","reversed(D[\"changed_functions\"])","require(inverse == before,"],"parent first, complete current source and exact whole inverses");
need(f.construct.indexOf("P.read_source(")<f.construct.indexOf("after = dict(before)"),"full original parent read precedes transformation");
has(f.calculate,["A = conv_binding[3][1]","C = conv_binding[3][3][1]"],"A is AdamW helper module and C is merged-client module");
has(A.whole_tree,["R.complete(R.relative(base, name))","R.same(identity(raw), pin)"],"whole-tree helper accepts three-ID content maps");
has(A.fixed,["R.complete(R.relative(root, pin[\"path\"]), pin)"],"fixed helper accepts full four-field pins");
has(R.complete,["set(pin) == {\"path\", \"blob_sha\", \"bytes\", \"sha256\"}","return raw, {\"path\": str(path), **got"],"full physical file read and exact pin shape");

has(f.verify_hia,["old_raw, old_units, old_summary, old_external = old_state","new_raw, new_units, new_summary, new_external = new_state","old, new = B.parse_source(old_raw), B.parse_source(new_raw)","if u[\"name\"] not in B.SUPPORT","old_owners == new_owners","old[\"signatures\"] == new[\"signatures\"]","len(old[\"definitions\"]) == len(new[\"definitions\"]) == 4396"],"complete before/after data and names/owners");
has(f.verify_hia,["specs = [s for s in specs if s[\"name\"] != EXCLUDED]","body = old[\"definitions\"][n]","body == cfg[row[\"before\"][\"path\"]]","projected, effect = G.apply(body, spec)","projected == cfg[row[\"after\"][\"path\"]] == new[\"definitions\"][n]","J.enc(effect) == cfg[row[\"effect\"][\"path\"]]"],"actual original selected transforms and exact original effect objects");
has(f.verify_hia,["scope[\"typed_ABI\"] == repr(old[\"signatures\"][n])","scope[\"complete_before\"] == J.pin(body)","scope[\"complete_after\"] == J.pin(projected)","scope[\"gate_proof\"] == effect[\"F32_gate\"]","for unit, _, parsed in old_units:","for caller, raw in parsed[\"definitions\"].items():","targets = B.CALL.findall(raw)","actual[unit[\"name\"] + \"::\" + caller]","R.same(actual, scope[\"all_actual_unit_callers\"])"],"every original whole caller scope evaluated on same complete batch-before units");
has(J.prepare_variant,["oldraw,oldunits,oldsum=M.check_sources","for u,ub,up in oldunits:","for cn,cb in up[\"definitions\"].items():","assert actual==scope[\"all_actual_unit_callers\"]"],"original whole-scope contract is batch-before");
no(f.verify_hia,["for unit, _, parsed in new_units:\n            for caller"],"no rolling or after caller scope substitution");
has(f.verify_hia,["old[\"definitions\"][gn] == new[\"definitions\"][gn]","== cfg[V[\"guards\"][gn][\"path\"]]","prefix = J.arbitrary_prefix(G, body, projected, effect)","R.decode(cfg[V[\"arbitrary_zero_nonzero_proofs\"][\"path\"]])[n]","J.enc(prefix) == J.enc(original_prefix)","J.verify_repair_history(root / D[\"original_capsule_prefix\"], V)"],"all original guard/prefix/history contracts actually called");
no(source,["J.prepare_variant(","J.parent(","J.cold("],"no hard-bound full ten-CFG parent or native cold qualification called");
has(G.apply,["head,entry,old=parse(before,name)","alltypes,envs=typed(old)","old_dom=dominators(old,entry)","prefix=prefix_gate_proof(","for n in protected:","typed(new);new_dom=dominators(new,entry)","assert reconstructed.encode()==before","return after,proof"],"unchanged original two-result transform API and inverse proof");
has(G.typed,["return all_types,environments"],"actual two-result typed API");
has(G.dominators,["return {n:sorted(v)for n,v in d.items()}"],"dominators produce stable JSON-compatible mapping");
has(J.arbitrary_prefix,["def arbitrary_prefix(T,before,after,effect):","for flags in itertools.product((False,True),repeat=len(required)):","assert (node==gate)==all(flags)","for bn in allprefix:assert new[bn]==blocks[bn]","arbitrary_u64_guard_results_partitioned_only_by_zero"],"original prefix API partitions arbitrary values by zero");
has(J.verify_repair_history,["for key in(\"reader_repair\",\"measurement_repair\"):","for row in reversed(repair[\"edits\"]):","compile(a,repair[\"before\"][\"path\"],\"exec\")","len(hist[\"records\"])==6","sum(r[\"exit_code\"]!=0 for r in hist[\"records\"])==2","hist[\"no_original_failure_erased\"]","not hist[\"behavior_qualified\"]"],"original full history/repair gates unchanged");
has(f.verify_typed,["head, entry, blocks = G.parse(body, name)","_, environments = G.typed(blocks)","dom = G.dominators(blocks, entry)","G.operation(line)","types_ == sig[0]","(result.encode(),) == sig[1]","set(sig[2]).issubset(set(signature[2]))","len(rows) == 9"],"both whole nine-function typed/effect APIs");
has(f.verify_hia,["verify_typed(R, G, old, [s[\"name\"] for s in specs])","verify_typed(R, G, new, [s[\"name\"] for s in specs])","if name not in changed:","new[\"definitions\"][name] == raw","D[\"original9_current86_changes\"]","D[\"retained_conv_pair_functions\"]","old[\"definitions\"][\"reduce\"] == new[\"definitions\"][\"reduce\"]","before[D[\"whole_fourteen_Silu_unit\"][\"source_path\"]]","after[D[\"whole_fourteen_Silu_unit\"][\"source_path\"]]"],"complete existing repairs/AdamW/Silu/Conv retained by actual program");
has(f.verify_hia,["list(old_maps) == list(new_maps) and len(new_maps) == 64","parsed[\"imports\"] == following_parsed[\"imports\"]","parsed[\"exports\"] == following_parsed[\"exports\"]","parsed[\"signatures\"] == following_parsed[\"signatures\"]","len(changed_units) == 4","R.same(old_summary[\"module_dependencies\"], new_summary[\"module_dependencies\"])","(pure, aliases, blocks_before, blocks_after, removed_external) == (12, 16, 152, 124, 5)","new_external == old_external - removed_external == 24242"],"original module gates and new exact counts are present");
has(f.calculate,["prior = A.check_sources(B, R, conv_output / \"source82\", before)","candidate = A.check_sources(B, R, output / \"source82\", after)","proof = verify_hia(root, A, R, B, before, after, D, E, cfg, prior, candidate)","before[BUILDER] == after[BUILDER]","R.same(B.LIMITS, R.LIMITS)","len(B.LIMITS) == 14"],"both full physical builder gates and all14 limits");
has(A.check_sources,["raw, units, summary = B.check_sources(","raw == expected[RUNTIME]","body == expected[SOURCE + unit[\"path\"]]","return raw, units, summary, external"],"actual four-result check_sources wrapper");
has(B.check_sources,["return raw, units, summary"],"actual fixed physical builder three-result API");
has(f.calculate,["R.inventory(output) in (expected, sorted(expected + [\"REPORT.json\"]))","raw == body","C.import_complete_client(R, output, D[\"client14\"])","R.same(imports, parent[\"report\"][\"value\"][\"actual_python_source_import\"])","\"parent_conv_pair_source_readback\": parent","\"whole_client14\": D[\"client14\"]"],"complete96 physical products and complete unchanged14 source import");
has(C.import_complete_client,["spec.loader.exec_module(value)","each complete14 module loaded from fixed output","each imported whole module identity","finally:","del sys.modules[name]","\"native_process_started\": False"],"existing client import and cleanup helper");
has(f.read_source,["raw, fact = R.complete(output / \"REPORT.json\")","value = calculate(","raw == R.encode(value) and R.same(R.decode(raw), value)","\"report\": {\"fact\": fact, \"value\": value}"],"entire independently recomputed report bytes and value");
has(f.run_source,["not output.exists() and not output.is_symlink()","for base in (root, recovery_output, source_output, client_output,","adamw_output, fourteen_output, conv_output)","R.write_new(output / \"REPORT.json\", R.encode(value))","return read_source(root, P, R, conv_binding, I, input_fact"],"fresh independent output and mandatory full stopped reader");
has(f.main,["\"client-output\", \"adamw-output\", \"fourteen-output\", \"conv-output\", \"output\"","(\"recovery_output\", \"source_output\", \"client_output\",","\"adamw_output\", \"fourteen_output\", \"conv_output\")","(run_source if args.mode == \"run\" else read_source)(*bound, *previous, output)","sys.stdout.buffer.write(bound[2].encode(result))"],"actual six parent path CLI and thirteen-position call");
has(f.calculate,["\"cold_build_executed\": False","\"native_executed\": False","\"Torch_executed\": False","\"numerical_qualification\": False","\"qualification_transferred\": False","\"independent_capsule_image_savings_transferred\": False"],"source-only qualification boundaries");
for(const[key,v]of Object.entries(D.boundaries))if(["actual_CPython_executed","actual_compiler_executed","actual_native_executed","actual_Torch_executed","numerical_qualification","compatibility_qualification","qualification_transferred","refs_written"].includes(key))need(v===false,"declared nonexecution boundary "+key);
return {
 schema:"heptatorch.remaining9.independent-production-interface-review.v1",
 status:"PASS_LIMITED_STATIC_PRODUCTION_INTERFACE_REVIEW",checks,
 execution:CONFIG.pins,
 role_disclosure:"This reviewer did not author remaining9 production code. The reviewer previously authored integrated root-seed SOURCE composition and performed separate limited earlier source, Conv and cold-interface reviews. This report checks remaining9 ordinary Python bindings and whole-input/read contracts; it does not independently rerun the 451-file source semantic proof or claim new execution qualification.",
 scope:{complete_selected_programs_and_JSON_read:true,all451_source_bodies_reread:false,complete451_descriptor_map_checked:true,CPython_executed:false,native_compiler_executed:false,HIA_executed:false,Torch_executed:false,new_runtime_test_population:false,Actions_logs_or_artifacts_fetched:false,refs_written:false},
 interfaces:{
   bind_arguments:3,binding_slots:6,run_read_arguments:13,parent_read_arguments:12,
   parent_read_precedes_new_transformation:true,
   A_binding:"conv_binding[3][1] = original AdamW helper module",
   C_binding:"conv_binding[3][3][1] = original merged-client source importer",
   complete_parent4396_report_bound_and_retained:true,
   scope_domain:"All nine original full caller scopes are evaluated on one complete4396 before set (old_units), never on incrementally modified after functions.",
   original_scope_files:scopeRows,
   original_caller_entries:13,vector_shape_layernorm_caller_is_from_same_before:true,
   original_transform_calls:"G.apply(body, spec) returns projected and effect; all nine original effect bytes checked",
   original_prefix_calls:"J.arbitrary_prefix(G, body, projected, effect) checked against each original whole arbitrary-zero/nonzero result",
   history:{records:6,failures:2,repair_kinds:["reader_repair","measurement_repair"],whole_history_JSON_read:true,historical_output_bodies_not_reread_in_this_peer:true,production_original_J_verifier_retained:true},
   physical_SOURCE:"Unchanged B via original A.check_sources on original Conv tree and new82 tree",
   existing14_client_import_helper_unchanged:true,
   report_read:"Entire output inventory, all96 physical contents, full parent, original predicates and report bytes/value are recomputed",
   omitted_hardcoded_old_full_ten_parent:true
 },
 census:{runtime_files:I.file_count,python_files:I.python_files,runtime_descriptor_bytes:I.full_file_bytes,all397_parent_descriptors_retained:true,original_capsule_descriptors:Object.keys(D.original_capsule_files).length,source82_changed_paths:paths,source82_unchanged:76,client14_unchanged:true,before:D.before_counts,after:D.after_counts,limits:I.original14_limits},
 qualification:"Only static interface consistency. No 4396/remaining9 actual cold image or runtime behavior is established, no isolated-capsule image savings transfer, no new numerical/protocol/memory cases. These SOURCE functions define no new execution deadline; any future caller must retain its own full process supervision and measured budget.",
 selected_whole_reads:{files:reads.length,bytes:reads.reduce((s,p)=>s+p.bytes,0),pins:reads}
};
}
return reviewRemainingCFGInterfaces;
