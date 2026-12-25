async function reviewGatherConcatSource(IO,H,PACK) {
 let checks=0;
 const need=(ok,message)=>{checks++;if(!ok)throw Error(message);};
 const canon=v=>v===null||typeof v!=="object"?v:Array.isArray(v)?v.map(canon):Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])]));
 const equal=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const id3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),id2=p=>({bytes:p.bytes,sha256:p.sha256});
 const memo=new Map(),hash=b=>{if(!memo.has(b))memo.set(b,H.identity(b));return memo.get(b);},HH={...H,identity:hash};
 const bodies=new Map(),facts=new Map();
 async function read(p){const k=p.path+"@"+p.blob_sha;if(!bodies.has(k)){const b=await IO.read(p);need(equal(hash(b),id3(p)),"whole input "+p.path);bodies.set(k,b);facts.set(k,p);}else need(equal(hash(bodies.get(k)),id3(p)),"repeated whole input");return bodies.get(k);}
 const I=JSON.parse(await read(PACK.input)),D=JSON.parse(await read(I.derivation)),code=await read(I.program),PI=JSON.parse(await read(I.parent_input)),PD=JSON.parse(await read(PI.derivation));
 for(let start=0;start<I.files.length;start+=8){
  const ps=I.files.slice(start,start+8),rs=await Promise.allSettled(ps.map(p=>IO.read(p)));
  for(let i=0;i<ps.length;i++){const p=ps[i],r=rs[i];need(r.status==="fulfilled","whole declared file "+p.path);const k=p.path+"@"+p.blob_sha,b=r.value;need(equal(hash(b),id3(p)),"all three identities "+p.path);need(!bodies.has(k)||bodies.get(k)===b,"unchanged complete read");bodies.set(k,b);facts.set(k,p);}
 }
 const paths=I.files.map(p=>p.path),byPath=new Map(I.files.map(p=>[p.path,p]));
 need(paths.length===PACK.expected_runtime.files&&new Set(paths).size===paths.length&&I.file_count===paths.length,"exact complete runtime path set");
 need(I.python_files===PACK.expected_runtime.python_files&&I.files.filter(p=>p.path.endsWith(".py")).length===I.python_files&&I.files.reduce((s,p)=>s+p.bytes,0)===I.full_file_bytes&&I.full_file_bytes===PACK.expected_runtime.full_file_bytes,"complete runtime census");
 function fixed(p){need(equal(byPath.get(p.path),p),"exact declared descriptor "+p.path);const b=bodies.get(p.path+"@"+p.blob_sha);need(typeof b==="string"&&equal(hash(b),id3(p)),"whole fixed bytes "+p.path);return b;}
 need(PI.files.length===568&&PI.python_files===74&&PI.full_file_bytes===81627464,"complete original568 parent");
 for(const p of PI.files)need(equal(byPath.get(p.path),p),"each original Dropout runtime retained");
 for(const k of ["parent_program","parent_input","parent_ready"])need(equal(I[k],D[k]),"fixed parent "+k);
 need(equal(I.program,D.program)&&equal(PI.derivation,D.parent_derivation),"complete producer/derivation binding");
 need(equal(PD.source82_after,D.source82_before)&&equal(PD.client14,D.client14)&&equal(PD.after_runtime,D.before_runtime)&&equal(PD.after_counts,D.before_counts),"complete Dropout endpoints");
 need(I.schema==="heptatorch.main-f32-current86.gather-concat.input.v1"&&I.profile===D.profile,"independent source profile");
 for(const[a,b]of [["source_runtime","after_runtime"],["source_counts","after_counts"],["source82","source82_after"],["client14","client14"],["original14_limits","original14_limits"]])need(equal(I[a],D[b]),"complete candidate input mapping "+a);
 const limits={blocks:2560,blocks_per_function:256,functions:256,image_bytes:16777216,instructions:8192,link_bytes:33554432,object_bytes:1048576,objects:64,parameters:16,results:3,source_bytes:1048576,stack_bytes:8388608,stack_path_bytes:8384512,stack_reserve_bytes:4096};
 need(equal(I.original14_limits,PI.original14_limits)&&equal(I.original14_limits,limits),"all original14 limits");
 const cap=D.original_capsule,local=rel=>fixed(cap.files[cap.prefix+rel]);
 need(cap.prefix==="tools/current_runtime/ordinary_f32_capacity_gather_concat_r46_v1/"&&Object.keys(cap.files).length===43,"all43 original capsule files");
 for(const[path,p]of Object.entries(cap.files))need(path===p.path&&path.startsWith(cap.prefix),"exact original capsule path");
 const E=JSON.parse(local("SOURCE_INDEX.json")),V=E.variants["gather-concat-cfg"],TARGETS=["concat_shape","gather"];
 need(equal(E.limits,limits)&&equal(Object.keys(E.variants),["gather-concat-cfg"])&&E.behavior_qualified===false&&E.cumulative_capacity_blocker_closed===false,"original capsule limits and boundaries");
 need(V.functions===4374&&V.units===64&&V.external_calls===24044&&V.proof_kind==="gather-concat"&&V.behavior_qualified===false&&equal(Object.keys(V.changed).sort(),TARGETS)&&!Object.keys(V.added).length&&!Object.keys(V.removed_imports).length,"historical original capsule domain distinct");
 for(const k of ["index","transform","rebuild","scope_verifier","rebuild_template","lock"])need(fixed(cap[k])===local(cap[k].path.slice(cap.prefix.length)),"complete original program binding "+k);
 const lock=JSON.parse(local("LOCK.json"));
 need(Object.keys(lock.files).length===42&&equal(Object.keys(lock.files).sort(),Object.keys(cap.files).map(p=>p.slice(cap.prefix.length)).filter(p=>p!=="LOCK.json").sort()),"whole original42+LOCK inventory");
 for(const[n,p]of Object.entries(lock.files))need(p.mode===420&&equal(id2(hash(local(n))),id2(p)),"complete original file identity and unchanged0644 mode "+n);
 const inverse=JSON.parse(local("REBUILD_WHOLE_INVERSE.json")),template=local("rebuild-original.py"),rebuild=local("rebuild.py");
 const once=(raw,a,b,label)=>{need(a&&raw.split(a).length===2,"unique whole change "+label);return raw.replace(a,b);};
 need(equal(id2(hash(template)),inverse.before)&&equal(id2(hash(rebuild)),inverse.after)&&inverse.edits.length===4&&inverse.whole_forward_inverse_exact===true,"all four original rebuild edits");
 let restoredRebuild=template;for(const e of inverse.edits)restoredRebuild=once(restoredRebuild,e.before,e.after,"historical rebuild forward");need(restoredRebuild===rebuild,"whole original rebuild forward");
 for(const e of [...inverse.edits].reverse())restoredRebuild=once(restoredRebuild,e.after,e.before,"historical rebuild inverse");need(restoredRebuild===template,"whole original rebuild inverse");
 const codecRaw=await read(PACK.integer_codec),codec=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder")()(H);
 function exact(v){if(Array.isArray(v))return v.map(exact);if(v&&typeof v==="object"){if(Object.keys(v).length===1&&Object.hasOwn(v,"__exact_decimal_integer__"))return BigInt(v.__exact_decimal_integer__);return Object.fromEntries(Object.entries(v).map(([k,x])=>[k,exact(x)]));}return v;}
 const parseExact=s=>exact(codec.parseBody(s).value),projectionRaw=await read(PACK.projection_review);
 const G=Function(projectionRaw+";return createCompleteDropoutProjectionReview")()(parseExact,need),projectionRows=[],projectionPairs={};
 for(const name of TARGETS){
  const r=V.changed[name],before=local(r.before.path),after=local(r.after.path),effectRaw=local(r.effect.path),[actual,proof]=G.fullProjection(before);
  need(actual===after&&G.encode(proof,true)+"\n"===effectRaw,"complete original six-stage projection/effect bytes "+name);
  let cursor=before;
  for(const stage of ["forwarding","constant_parameters","pure_constant_cleanup","liveness1","terminal_blocks","liveness2"]){need(proof[stage].whole_before===cursor,"six-stage whole forward");cursor=proof[stage].whole_after;}need(cursor===after,"complete forward endpoint");
  for(const stage of ["liveness2","terminal_blocks","liveness1","pure_constant_cleanup","constant_parameters","forwarding"]){need(proof[stage].whole_after===cursor,"six-stage whole inverse");cursor=proof[stage].whole_before;}need(cursor===before,"complete inverse endpoint");
  need(before.split("\n",1)[0]===after.split("\n",1)[0],"complete original target header");
  projectionRows.push({name,whole_before:hash(before),whole_after:hash(after),complete_effect:hash(effectRaw),all_six_stages_recomputed:true,unsafe_integer_lexemes_preserved:codec.parseBody(effectRaw).unsafe_integer_lexemes.length});
  projectionPairs[name]={before,after};
 }
 need(equal(projectionRows.map(x=>x.unsafe_integer_lexemes_preserved),[12,19]),"all31 original unsafe integer lexemes preserved");
 const PR=await read(PACK.foundation_reviewer),F=Function(PR+";return {parseCompleteHIA,completePythonDefinitions,reviewWholeUnits};")();
 const SOURCE="tools/current_runtime/source/",RUNTIME=SOURCE+"runtime.hepta",MANIFEST=SOURCE+"manifest.json";
 async function carrier(pin,expected,label){
  const value=JSON.parse(await read(pin));need(value.schema==="heptatorch.whole-utf8-parts.v1"&&value.encoding==="UTF-8"&&value.part_count===22&&value.parts.length===22&&value.whole_bytes===expected.bytes&&equal(value.original,expected),"complete22-part "+label);
  let whole="",offset=0;for(let i=0;i<value.parts.length;i++){const p=value.parts[i];need(p.ordinal===i&&p.byte_offset===offset&&p.pin.bytes<=700000,"ordered bounded "+label+" part");const b=await read(p.pin);need(b.length===p.pin.bytes,"ASCII byte boundary");whole+=b;offset+=p.pin.bytes;}
  need(offset===expected.bytes&&equal(hash(whole),expected),"all complete carrier identities "+label);return{whole,value};
 }
 need(equal(PACK.parent_runtime_parts,PD.published_after_runtime_carrier),"fixed complete parent runtime carrier");
 const parentCarrier=await carrier(PACK.parent_runtime_parts,D.before_runtime,"parent");
 const recoveryPin=PI.files.find(p=>p.path==="continuation/main_f32_actual_source_recovery_v1/input.json");need(recoveryPin,"original complete recovery input retained");
 const recoveryI=JSON.parse(fixed(recoveryPin)),exportManifest=JSON.parse(fixed(recoveryI.history.export_manifest));
 function bodyByIdentity(pin,label,domain){
  const ps=PI.files.filter(p=>p.blob_sha===pin.blob_sha);
  if(ps.length){need(ps.every(p=>equal(id3(p),id3(pin))),"complete direct parent source locator "+label);return fixed(ps[0]);}
  const row=exportManifest.domains[domain][label];need(row&&equal(id3(row.original),id3(pin)),"exact original split source domain and identity "+domain+"/"+label);
  let whole="",offset=0;
  for(const part of row.parts){const p=recoveryI.parts[part.blob_sha];need(p&&part.offset===offset&&equal(id3(p),id3(part)),"complete original split source part "+label);whole+=fixed(p);offset+=part.bytes;}
  need(offset===pin.bytes&&equal(hash(whole),id3(pin)),"complete original split source body "+label);return whole;
 }
 const before={},clients={};
 for(const[n,p]of Object.entries(D.source82_before)){before[n]=n===RUNTIME?parentCarrier.whole:bodyByIdentity(p,n,"parent82");need(equal(hash(before[n]),p),"all82 complete parent source identities "+n);}
 for(const[n,p]of Object.entries(D.client14)){clients[n]=bodyByIdentity(p,n,"client14");need(equal(hash(clients[n]),p),"all14 complete current client identities "+n);}
 need(Object.keys(before).length===82&&Object.keys(clients).length===14,"distinct complete82/14 domains");
 for(const row of PD.after_files)need(fixed(row.pin)===before[row.source_path],"all three fixed direct-parent after files");
 const after={...before};need(equal(D.changed_functions.map(r=>r.name),TARGETS),"ordered two changes");
 for(const row of D.changed_functions){const pair=projectionPairs[row.name];need(equal(hash(pair.before),row.before)&&equal(hash(pair.after),row.after)&&row.owner==="scan3920v1_19"&&row.owner===V.changed[row.name].owner&&row.source_path===SOURCE+"units/"+row.owner+".hepta","complete target identities and owner");after[RUNTIME]=once(after[RUNTIME],pair.before,pair.after,"aggregate "+row.name);after[row.source_path]=once(after[row.source_path],pair.before,pair.after,"whole unit "+row.name);}
 const manifest=JSON.parse(before[MANIFEST]);manifest.name+=D.manifest_name_suffix;for(const k of ["functions","blocks","instructions"])manifest.runtime[k]=D.after_counts[k];manifest.runtime.sha256=hash(after[RUNTIME]).sha256;for(const u of manifest.units)u.sha256=hash(after[SOURCE+u.path]).sha256;after[MANIFEST]=JSON.stringify(canon(manifest),null,2)+"\n";
 for(const[n,b]of Object.entries(after))need(equal(hash(b),D.source82_after[n]),"all complete successor82 "+n);
 for(const row of D.after_files)need(fixed(row.pin)===after[row.source_path],"complete fixed after file");
 need(equal(hash(after[RUNTIME]),D.after_runtime)&&equal(Object.keys(before).filter(n=>before[n]!==after[n]).sort(),D.changed_source_paths)&&D.changed_source_paths.length===3,"exact runtime/unit/manifest change");
 need(Object.keys(before).filter(n=>before[n]===after[n]).length===79&&D.unchanged_source_count===79,"all79 other complete source files unchanged");
 const inv={...after};for(const row of [...D.changed_functions].reverse()){const p=projectionPairs[row.name];inv[RUNTIME]=once(inv[RUNTIME],p.after,p.before,"aggregate inverse");inv[row.source_path]=once(inv[row.source_path],p.after,p.before,"unit inverse");}
 const im=JSON.parse(after[MANIFEST]);need(im.name.endsWith(D.manifest_name_suffix),"manifest suffix");im.name=im.name.slice(0,-D.manifest_name_suffix.length);for(const k of ["functions","blocks","instructions"])im.runtime[k]=D.before_counts[k];im.runtime.sha256=hash(inv[RUNTIME]).sha256;for(const u of im.units)u.sha256=hash(inv[SOURCE+u.path]).sha256;inv[MANIFEST]=JSON.stringify(canon(im),null,2)+"\n";
 for(const[n,b]of Object.entries(before))need(inv[n]===b,"all82 complete inverse "+n);
 const oldRuntime=F.parseCompleteHIA(before[RUNTIME]),newRuntime=F.parseCompleteHIA(after[RUNTIME]);
 need(equal(oldRuntime.order,newRuntime.order)&&oldRuntime.order.length===4396&&equal(oldRuntime.signatures,newRuntime.signatures),"all4396 complete ABIs and function order");
 const changed=[];for(const name of oldRuntime.order){const a=oldRuntime.definitions[name],b=newRuntime.definitions[name];need(a.split("\n",1)[0]===b.split("\n",1)[0],"all4396 complete function headers");if(a!==b)changed.push(name);if(!TARGETS.includes(name))need(a===b,"all4394 other whole functions");}
 need(equal(changed.sort(),TARGETS),"only two complete runtime functions changed");
 const oldUnits=F.reviewWholeUnits(before,oldRuntime,HH,need,equal),newUnits=F.reviewWholeUnits(after,newRuntime,HH,need,equal);
 need(equal(oldUnits.owners,newUnits.owners)&&equal(oldUnits.dependencies,newUnits.dependencies)&&equal(oldUnits.layers,newUnits.layers),"all owners and complete module DAG unchanged");
 need(equal(newUnits.dependencies,D.module_plan.dependencies)&&equal(newUnits.layers,D.module_plan.topological_layers)&&equal(newUnits.records,D.module_plan.complete_units),"complete new module inventory");
 const changedUnits=[];
 for(const n of Object.keys(oldUnits.units)){const a=oldUnits.units[n],b=newUnits.units[n];need(equal(a.imports,b.imports)&&equal(a.exports,b.exports)&&equal(a.signatures,b.signatures),"all64 complete ABI/import/export tables");const rel=SOURCE+oldUnits.records.find(x=>x.name===n).path;if(before[rel]!==after[rel])changedUnits.push(n);}
 need(equal(changedUnits,["scan3920v1_19"])&&equal(changedUnits,D.module_plan.changed_units),"only unit19 changed");
 for(const row of newUnits.records){
  const p=newUnits.units[row.name];need(row.counts.signatures<=limits.functions&&row.counts.blocks<=limits.blocks&&row.counts.instructions<=limits.instructions&&row.identity.bytes<=limits.source_bytes,"all original unit SOURCE limits "+row.name);
  for(const n of p.order){const b=p.definitions[n];need((b.match(/^block /gm)||[]).length<=limits.blocks_per_function,"original function block cap "+n);for(const m of b.matchAll(/^block \w+\(([^()]*)\)\n/gm))need((m[1]?m[1].split(",").length:0)<=limits.parameters,"original block parameter cap");}
  for(const s of Object.values(p.signatures))need(s[0].length<=limits.parameters&&s[1].length<=limits.results,"original ABI parameter/result caps");
 }
 for(const[rt,us,expected]of[[oldRuntime,oldUnits,D.before_counts],[newRuntime,newUnits,D.after_counts]])need(rt.stats.functions===expected.functions&&rt.stats.blocks===expected.blocks&&rt.stats.instructions===expected.instructions&&Object.keys(us.units).length===expected.units&&us.external===expected.external_calls,"full current SOURCE census and support calls");
 need(equal(D.before_counts,{functions:4396,blocks:44776,instructions:208948,units:64,external_calls:24238})&&equal(D.after_counts,{functions:4396,blocks:44759,instructions:208927,units:64,external_calls:24229}),"exact current-source counts");
 need(before[RUNTIME].length-after[RUNTIME].length===2888,"only2888 source bytes removed");
 const reprTuple=xs=>"("+xs.map(x=>"b'"+x+"'").join(", ")+(xs.length===1?",":"")+")",reprSignature=sig=>"("+sig.map(reprTuple).join(", ")+")";
 function allCallers(units,name){const out={};for(const[un,p]of Object.entries(units.units))for(const fn of p.order){const count=p.callSites[fn].filter(n=>n===name).length;if(count)out[un+"::"+fn]={function:id2(hash(p.definitions[fn])),call_count:count,typed_ABI:reprSignature(p.signatures[fn])};}return out;}
 const actualBefore=Object.fromEntries(TARGETS.map(n=>[n,allCallers(oldUnits,n)])),actualAfter=Object.fromEntries(TARGETS.map(n=>[n,allCallers(newUnits,n)]));
 need(equal(actualBefore,JSON.parse(local(V.all_unit_callers.path)))&&equal(actualBefore,actualAfter),"all64 complete before/after callers equal original roster");
 need(equal(actualBefore,D.actual_complete_before_callers)&&equal(actualAfter,D.actual_complete_after_callers),"complete declared target callers");
 const logical={};for(const[n,ts]of Object.entries(oldRuntime.callSites))for(const t of new Set(ts)){if(!logical[t])logical[t]=[];logical[t].push(n);}for(const n of Object.keys(logical))logical[n].sort();
 const scopeRaw=await read(PACK.scope_reviewer),scopeCheck=Function(scopeRaw+";return reviewCompleteGatherOriginalScope")(),scope=JSON.parse(local(V.scope.path)),actualScope=scopeCheck(G,oldRuntime.definitions,logical,need);
 need(Object.keys(V.scope_functions).length===16,"complete original sixteen scope functions");
 for(const[n,p]of Object.entries(V.scope_functions)){need(oldRuntime.definitions[n]===local(p.path),"complete current source equals original scope body "+n);if(!TARGETS.includes(n))need(newRuntime.definitions[n]===oldRuntime.definitions[n],"whole original scope helper retained "+n);}
 need(G.same(actualScope,scope.parent_scope)&&G.same(actualScope,scope.common_scope),"complete actual logical caller and F32/rank scope proof");
 for(const name of TARGETS)need(oldRuntime.definitions[name]===local(V.changed[name].before.path)&&newRuntime.definitions[name]===local(V.changed[name].after.path)&&equal(oldRuntime.signatures[name],newRuntime.signatures[name]),"complete original target ABI and whole original source bodies");
 for(const k of ["original9_current86_changes","retained_remaining9_functions","retained_Conv_parameter_function","retained_Pool_function","whole_fourteen_Silu_unit","AdamW_reduce"])need(equal(D[k],PD[k]),"all inherited repair bindings retained "+k);
 for(const row of [...D.original9_current86_changes,...D.retained_remaining9_functions])need(equal(hash(newRuntime.definitions[row.name]),row.after),"all18 prior complete repairs");
 need(equal(D.retained_Dropout_IndexedAdd_functions,PD.changed_functions),"both direct-parent projections retained");
 for(const row of D.retained_Dropout_IndexedAdd_functions)need(oldRuntime.definitions[row.name]===newRuntime.definitions[row.name]&&equal(hash(newRuntime.definitions[row.name]),row.after),"whole direct-parent function retained");
 need(equal(hash(newRuntime.definitions[D.retained_Pool_function.name]),D.retained_Pool_function.after)&&equal(hash(newRuntime.definitions[D.retained_Conv_parameter_function.name]),D.retained_Conv_parameter_function.identity),"whole Pool and Conv MODE/POST retained");
 need(before[D.whole_fourteen_Silu_unit.source_path]===after[D.whole_fourteen_Silu_unit.source_path]&&oldRuntime.definitions.reduce===newRuntime.definitions.reduce,"whole fourteen-forward unit and AdamW reduce retained");
 need(D.retained_Dropout_IndexedAdd_units.length===2,"two whole direct-parent unit bindings");for(const row of D.retained_Dropout_IndexedAdd_units)need(before[row.source_path]===after[row.source_path]&&equal(hash(after[row.source_path]),row.identity),"whole direct-parent unit unchanged");
function typedSelected(parsed,name){
const raw=parsed.definitions[name],[head,rows]=G.splitFunction(raw),entry=/ entry\((\w+)\)$/.exec(head)[1],blocks=Object.fromEntries(rows.map(([n,p,l])=>[n,{params:p,lines:l}])),allTypes={},environments={},calls=[];
need(equal(blocks[entry].params.map(p=>p[1]),parsed.signatures[name][0])&&equal(parsed.signatures[name][1],["u64"]),"complete selected entry/result");
for(const[n,b]of Object.entries(blocks)){
const env=Object.fromEntries(b.params);need(Object.keys(env).length===b.params.length,"unique block parameters");
for(const[p,t]of b.params){need(!Object.hasOwn(allTypes,p),"global SSA parameter uniqueness");allTypes[p]=t;}
for(const l of b.lines.slice(1,-1)){
const[dst,t,op,args,attrs]=G.instruction(l);need(!Object.hasOwn(env,dst)&&!Object.hasOwn(allTypes,dst)&&args.every(a=>Object.hasOwn(env,a)),"complete selected SSA");
if(op==="const")need(t==="u64"&&!args.length&&equal(Object.keys(attrs),["value"]),"original typed constant gate");
if(op==="call"){need(equal(Object.keys(attrs),["function"]),"original typed call annotation");const s=parsed.signatures[attrs.function];need(s&&equal(args.map(a=>env[a]),s[0])&&equal([t],s[1])&&s[2].every(e=>parsed.signatures[name][2].includes(e)),"all selected call argument/result/effect contracts");calls.push({block:n,function:attrs.function,arguments:args.map(a=>env[a]),returns:t});}
env[dst]=t;allTypes[dst]=t;
}
const term=G.parseTerm(b.lines.at(-1));if(term.kind==="ret")need(term.args.length===1&&env[term.args[0]]==="u64","original selected return");else{if(term.kind==="branch")need(env[term.condition]==="bool","typed branch condition");for(const[dest,args]of term.edges){need(Object.hasOwn(blocks,dest)&&args.length===blocks[dest].params.length,"typed edge arity");need(args.every((a,i)=>Object.hasOwn(env,a)&&env[a]===blocks[dest].params[i][1]),"all selected edge operand types");}}environments[n]=env;
}
const successors=Object.fromEntries(Object.entries(blocks).map(([n,b])=>[n,(G.parseTerm(b.lines.at(-1)).edges||[]).map(e=>e[0])])),seen=new Set(),pending=[entry];
while(pending.length){const n=pending.pop();if(seen.has(n))continue;seen.add(n);pending.push(...successors[n]);}need(equal([...seen].sort(),Object.keys(blocks).sort()),"all selected blocks reachable");
const predecessors=Object.fromEntries(Object.keys(blocks).map(n=>[n,new Set()]));for(const[n,s]of Object.entries(successors))for(const x of s)predecessors[x].add(n);
const dom=Object.fromEntries(Object.keys(blocks).map(n=>[n,new Set(n===entry?[entry]:Object.keys(blocks))]));let changed=true;
while(changed){changed=false;for(const n of Object.keys(blocks)){if(n===entry)continue;need(predecessors[n].size>0,"reachable predecessor");const ps=[...predecessors[n]],intersection=[...dom[ps[0]]].filter(x=>ps.every(p=>dom[p].has(x))),q=new Set([n,...intersection]);if(!equal([...q].sort(),[...dom[n]].sort())){dom[n]=q;changed=true;}}}
return{name,whole_function:hash(raw),blocks:rows.length,dominators:Object.fromEntries(Object.entries(dom).map(([n,s])=>[n,[...s].sort()])),complete_call_ABIs:calls,SSA_edge_and_return_types:true};
}
 const typed={before:TARGETS.map(n=>typedSelected(oldRuntime,n)),after:TARGETS.map(n=>typedSelected(newRuntime,n))};
 need(equal(typed.before.map(x=>x.complete_call_ABIs.length),[31,37])&&equal(typed.after.map(x=>x.complete_call_ABIs.length),[28,31]),"exact original complete selected callsite delta");
 for(const name of TARGETS)need(equal([...new Set(oldRuntime.callSites[name])].sort(),[...new Set(newRuntime.callSites[name])].sort()),"all original target names retained");
 need(equal(D.typed_helpers,PD.typed_helpers),"original generic typed helper binding");fixed(D.typed_helpers);
 const history=JSON.parse(local(V.history.path));need(history.no_original_failure_erased===true&&history.behavior_qualified===false&&history.records.length===V.history_records&&V.history_records===6&&history.records.filter(r=>r.exit_code!==0).length===1,"six original historical records including original failure");
 for(const row of history.records){need(row.complete&&row.durable&&row.terminal,"original whole historical metadata boundaries");if(row.public_stderr)need(equal(id2(hash(local(row.public_stderr.path))),id2(row.public_stderr)),"whole original public failure stderr");}
 const repair=JSON.parse(local(V.count_repair.path));
 need(repair.only_original_changed_field==="input_count_at_snapshot"&&repair.public_before.input_count_at_snapshot===740&&repair.public_after.input_count_at_snapshot===739&&repair.snapshot_entries===739,"original exact count correction");
 const rb={...repair.public_before,input_count_at_snapshot:739};need(equal(rb,repair.public_after),"original complete public count correction only");
 const production=JSON.parse(await read(PACK.production_derivation)),oldCode=fixed(I.parent_program);
 need(equal(production.program.before,I.parent_program)&&equal(production.program.after,I.program)&&production.program.before_complete_file===oldCode&&production.program.after_complete_file===code,"complete production endpoints");
 need(production.program.edits.length===12&&production.program.whole_forward_inverse_exact===true,"all12 complete program derivation groups");
 let replayCode=oldCode;for(const e of production.program.edits)replayCode=once(replayCode,e.before,e.after,"whole producer forward");need(replayCode===code,"complete producer forward");
 for(const e of [...production.program.edits].reverse())replayCode=once(replayCode,e.after,e.before,"whole producer inverse");need(replayCode===oldCode,"complete producer inverse");
 need(production.input.before_complete_file===fixed(I.parent_input)&&production.input.after_complete_file===bodies.get(PACK.input.path+"@"+PACK.input.blob_sha)&&equal(production.input.after,PACK.input),"complete input endpoints");
 const forwardI=JSON.parse(production.input.before_complete_file);
 need(production.input.top_level_changes.length===14,"exact14 input field changes");
 for(const op of production.input.top_level_changes){need(Object.hasOwn(forwardI,op.key)===op.before_present&&(!op.before_present||equal(forwardI[op.key],op.before)),"whole before input field");if(op.after_present)forwardI[op.key]=op.after;else delete forwardI[op.key];}need(equal(forwardI,I),"all input fields forward");
 for(const op of [...production.input.top_level_changes].reverse()){need(Object.hasOwn(forwardI,op.key)===op.after_present&&(!op.after_present||equal(forwardI[op.key],op.after)),"whole after input field");if(op.before_present)forwardI[op.key]=op.before;else delete forwardI[op.key];}need(equal(forwardI,PI),"all input fields inverse");
 const defs=F.completePythonDefinitions(code).filter(x=>x.indent===0),oldDefs=F.completePythonDefinitions(oldCode).filter(x=>x.indent===0),byName=Object.fromEntries(defs.map(x=>[x.name,x.body])),oldNames=Object.fromEntries(oldDefs.map(x=>[x.name,x.body]));
 need(defs.length===14&&oldDefs.length===14,"exact14 top-level producer functions");
 for(const n of ["require","identity","initial_read","module","project_functions","verify_typed"])need(byName[n]===oldNames[n],"complete unchanged initial helper "+n);
 function argsOf(body){const h=/^def \w+\(([\s\S]*?)\):/.exec(body);need(h,"whole Python function signature");return h[1].split(",").map(s=>s.trim()).filter(Boolean);}
 const args17=["root","P","R","dropout_binding","I","input_fact","recovery_output","source_output","client_output","adamw_output","fourteen_output","conv_output","remaining_output","parameters_output","pool_output","dropout_output","output"];
 need(equal(argsOf(byName.bind),["repository","input_path","input_sha256"]),"three-argument bind");
 for(const n of ["run_source","read_source","calculate"])need(equal(argsOf(byName[n]),args17),"complete17-argument "+n);
 need(byName.bind.includes("return root, P, R, dropout_binding, I, input_fact")&&byName.construct.includes("parent = P.read_source(*dropout_binding, recovery_output, source_output, client_output,\n                           adamw_output, fourteen_output, conv_output, remaining_output,\n                           parameters_output, pool_output, dropout_output)"),"six-slot binding and complete parent16 reader");
 need(byName.construct.includes("parameters_binding = dropout_binding[3][3]\n    A = parameters_binding[3][3][3][1]")&&byName.calculate.includes("C = parameters_binding[3][3][3][3][1]"),"actual A/C ancestor indexes");
 need(byName.read_source.includes("raw == R.encode(value) and R.same(R.decode(raw), value)")&&byName.run_source.includes("return read_source("),"full report bytes/value independently recomputed");
 for(const text of ["G.full_local_cfg_projection","J.enc(effect) == raws[row[\"effect\"][\"path\"]]","J.inventory(","J.verify_scope","J.unit_callers(B, new_units","J.verify_history","A.check_sources(B, R, dropout_output","A.check_sources(B, R, output","C.import_complete_client"])need(code.includes(text),"complete original production gate "+text);
 for(const forbidden of ["J.prepare_variant(","J.parent(","J.cold(","G.apply("])need(!code.includes(forbidden),"no historical hardcoded build entry "+forbidden);
 need(equal(D.published_after_runtime_carrier,PACK.runtime_parts),"exact publication-only successor carrier");
 const newCarrier=await carrier(PACK.runtime_parts,D.after_runtime,"successor");
 need(newCarrier.whole===after[RUNTIME],"complete22 parts equal full production derivation");
 for(const value of [parentCarrier.value,newCarrier.value])need(value.parts.every(p=>!byPath.has(p.pin.path)),"review-only aggregate parts absent from production dependencies");
 const origin=JSON.parse(fixed(D.original_capsule_paths));
 need(origin.source_commit==="b5cb0adeef348ecc49dff14d4d7528124be7fdc0"&&origin.capsule_tree==="4790f8bb2f52f048fa7d75d7471c9a2c9b3a9077"&&origin.files.length===43,"fixed original main and capsule tree");
 for(const row of origin.files)need(equal(row.pin,cap.files[cap.prefix+row.relative]),"all43 original path/blob pairs");
 const parentFinding=JSON.parse(await read(PACK.parent_finding));
 need(parentFinding.status==="PASS_COMPLETE_DROPOUT_INDEXEDADD_CFG_SOURCE_REVIEW_ONLY"&&parentFinding.checks===69506&&parentFinding.whole_files===597&&parentFinding.whole_bytes===98470931,"separate complete prior Dropout hosted finding");
 const allFacts=[...facts.values()];
 return {schema:"heptatorch.main-current86.gather-concat.hosted-review.v1",status:"PASS_COMPLETE_GATHER_CONCAT_SOURCE_REVIEW_ONLY",checks,input:PACK.input,program:I.program,derivation:I.derivation,production_derivation:PACK.production_derivation,whole_files:allFacts.length,whole_bytes:allFacts.reduce((s,p)=>s+p.bytes,0),whole_inputs:allFacts,
 runtime:{files:I.file_count,python_files:I.python_files,full_file_bytes:I.full_file_bytes,original568_files_preserved:true},
 before_runtime:D.before_runtime,after_runtime:D.after_runtime,before_counts:D.before_counts,after_counts:D.after_counts,
 complete_original_projection_results:projectionRows,original_scope16_whole:true,actual_original_scope_result:actualScope,actual_all64_before_callers:actualBefore,actual_all64_after_callers:actualAfter,typed_complete_states:typed,typed_helper:D.typed_helpers,
 source82_before:D.source82_before,source82_after:D.source82_after,client14:D.client14,changed_source_paths:D.changed_source_paths,changed_units:changedUnits,all82_full_inverse:true,all4394_other_functions_whole_unchanged:true,all4396_original_headers_ABIs_owners_and_order:true,all63_other_units_whole_unchanged:true,
 all_prior_current86_AdamW_fourteen_Conv_CFG9_MODE_POST_Pool_Dropout_IndexedAdd_repairs_retained:true,module_records:newUnits.records,module_dependencies:newUnits.dependencies,module_layers:newUnits.layers,all14_limits:I.original14_limits,
 production_program_groups:12,production_input_fields:14,original6_helpers_whole_unchanged:true,bind_slots:6,run_read_positional_arguments:17,complete_original_parent_positional_arguments:16,
 original_history:{records:6,failures:1,public_failure_stderr_whole:true,private_historical_streams_not_claimed:true,complete_count_correction_740_to739_preserved:true},
 parent_hosted_finding:{pin:PACK.parent_finding,checks:69506,whole_files:597,whole_bytes:98470931},
 boundaries:{hosted_JavaScript_source_review:true,original_six_stage_projection_algorithm_evaluated_in_JavaScript:true,complete_effect_bytes_and31_unsafe_integer_lexemes_preserved:true,production_calls_original_Python_transform:true,actual_CPython_executed:false,actual_compiler_executed:false,actual_linker_executed:false,actual_native_executed:false,actual_Torch_executed:false,qualification_transferred:false,native_image_savings_not_measured:true,no_historical_image_gain_addition:true,all14_limits_unchanged:true,no_new_runtime_test_population:true,parent_complete_main_entries_not_reexecuted_inside_this_review:true,refs_written:false}};
}
