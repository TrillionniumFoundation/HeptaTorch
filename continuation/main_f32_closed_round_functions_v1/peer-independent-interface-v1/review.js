"use strict";
async function reviewClosedRoundStaticInterface(IO,H) {
 const PINS={
  "program": {
    "path": "continuation/main_f32_closed_round_functions_v1/compose_functions.py",
    "blob_sha": "9dd3dc5abd2dd134246bb3b090becdd6ee7f67fa",
    "bytes": 12835,
    "sha256": "8d960b85a47c15851257d249a26faa3416d158dfb72bff6e2d5df08f01600082"
  },
  "input": {
    "path": "continuation/main_f32_closed_round_functions_v1/input.json",
    "blob_sha": "c2e3dd3270bd317bad932bf6c098df88257ae696",
    "bytes": 17969,
    "sha256": "6f35d9fc14572ca6b6533449ab01c1a73b1e47e8a96908be7c4122ac7793f3bf"
  },
  "readme": {
    "path": "continuation/main_f32_closed_round_functions_v1/README.md",
    "blob_sha": "459d1886af8b2d73dfa7a0a62d01ec1735e0c170",
    "bytes": 4988,
    "sha256": "dcf18370200d2e2373e7ab9068466ae5bd695a0e71405cd258e827e922778524"
  },
  "builder": {
    "path": "continuation/main64_object_layout_observation_v1/before/build.py",
    "blob_sha": "75f3101e540c4ea23386a9810b0a5f86e5a6b61a",
    "bytes": 18797,
    "sha256": "9252b61442fae195ead663dd0ceec2327efbb0eaf919dd48c2adc0a4a83de2be"
  },
  "strict": {
    "path": "continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js",
    "blob_sha": "d71afe3c33ec76534d196951a98409513fd7d636",
    "bytes": 9309,
    "sha256": "be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"
  }
},checks=[],whole=[],bodies=new Map();
 function need(ok,label){if(!ok)throw Error("closed-round-peer: "+label);checks.push(label);}
 function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 function eqid(a,b){return ["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);}
 async function read(p){if(bodies.has(p.path)){need(eqid(H.identity(bodies.get(p.path)),p),"repeat exact pin "+p.path);return bodies.get(p.path);}const raw=await IO.read(p);need(typeof raw==="string"&&eqid(H.identity(raw),p),"whole three identities "+p.path);bodies.set(p.path,raw);whole.push({path:p.path,...H.identity(raw)});return raw;}
 function fn(raw,name){const at=raw.indexOf("def "+name+"(");need(at>=0,"complete function "+name);const m=/\n(?:def |class |if __name__)/.exec(raw.slice(at+1));return m?raw.slice(at,at+1+m.index):raw.slice(at);}
 function signature(raw,name){const m=new RegExp("^def "+name+"\\(([\\s\\S]*?)\\):","m").exec(raw);need(!!m,"ordinary Python signature "+name);return m[1].split(",").map(x=>x.trim()).filter(Boolean);}
 function has(body,token,label){need(body.includes(token),label);}
 function calls(body){return [...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(m=>m[1]);}
 const I=JSON.parse(await read(PINS.input));
 need(I.files===29&&I.python===5&&I.bytes===1953878,"fixed original dependency counts");
 need(I.original_files.length===29&&new Set(I.original_files.map(p=>p.path)).size===29,"29 exact unique input paths");
 need(I.original_files.reduce((n,p)=>n+p.bytes,0)===I.bytes,"whole input byte sum");
 need(I.original_files.filter(p=>p.path.endsWith(".py")).length===5,"five original Python files");
 need(eqid(I.program,PINS.program),"input self program identity");
 for(const p of I.original_files)await read(p);
 const code=bodies.get(PINS.program.path),README=await read(PINS.readme),B=await read(PINS.builder),strictRaw=await read(PINS.strict);
 const strict=Function(strictRaw+";return createStoppedDiagnosticSourceDecoder")()(H);
 const cp="tools/current_runtime/ordinary_f32_capacity_closed_cfg_r46_v1/",rp="tools/current_runtime/ordinary_f32_capacity_round_sign_r46_v1/";
 const C=bodies.get(cp+"rebuild.py"),G=bodies.get(cp+"variants/closed-f32-cfg/TRANSFORM.py"),R=bodies.get(rp+"rebuild.py"),T=bodies.get(rp+"TRANSFORM.py");
 const CI=JSON.parse(bodies.get(cp+"SOURCE_INDEX.json")),RI=JSON.parse(bodies.get(rp+"SOURCE_INDEX.json")),V=CI.variants["closed-f32-cfg"];
 const scope=JSON.parse(bodies.get(cp+V.scope.path)),fourRaw=bodies.get(cp+V.effect_proof.path),fourParsed=strict.parseBody(fourRaw),four=fourParsed.value;
 const mf=JSON.parse(bodies.get(I.original_all11.manifest.path)),allRaw=I.original_all11.parts.map(p=>bodies.get(p.path)).join("");
 need(eqid(H.identity(allRaw),I.original_all11.whole),"whole original 1175802-byte all11 proof from both full carriers");
 need(same(mf.whole,I.original_all11.whole)&&same(mf.parts,I.original_all11.parts),"all11 carrier manifest/input exact");
 const allParsed=strict.parseBody(allRaw),all=allParsed.value;
 const closed=["mish_inplace_execute32_r46_v1","native_f32_nan_to_num","native_f32_nan_to_num_word","native_f32_prelu"];
 const aliases={"opt_in_rounding_f32_backward":"opt_in_round_f32_backward","opt_in_sign_f32_backward":"opt_in_round_f32_backward","rankn_rounding_f32_word":"opt_in_round_f32_word"},targets=[...closed,...Object.keys(aliases)];
 need(same(Object.keys(V.changed).sort(),closed.slice().sort()),"four original changed closed functions");
 need(same(Object.keys(I.targets).sort(),targets.slice().sort()),"seven exact input targets");
 need(Object.keys(all).length===11&&same(Object.keys(all).sort(),Object.keys(scope.functions).sort()),"all11 whole proof/scope exact names");
 need(same(Object.keys(four).sort(),closed.slice().sort()),"four effect proof names");
 need(same(I.limits,CI.limits)&&same(I.limits,RI.limits)&&Object.keys(I.limits).length===14,"all original14 limits unchanged");
 need(I.parent_unbound===true&&I.required_actual_parent.functions===4396&&I.required_actual_parent.units===64&&I.required_actual_parent.source_files===82&&I.required_actual_parent.clients===14,"explicit unbound actual full-parent prerequisite");
 need(I.required_actual_parent.predecessor==="final pure/Shrink then separate complete BatchNorm physical substage","real separate BatchNorm physical stage prerequisite");
 need(Object.values(I.execution).every(v=>v===false),"no execution qualification input");
 const ca=signature(code,"compose_functions"),pa=signature(code,"verify_physical_after");
 need(same(ca,["M","old","owners","closed_namespace","closed_index","closed_rebuild","closed_transform","original_all11_bytes","round_namespace","round_index","round_rebuild","round_transform"]),"12 positional compose API");
 need(same(pa,["M","old","new","old_units","new_units","old_owners","new_owners","old_summary","new_summary","replacements","*","original_limits"]),"10 positional plus required keyword physical API");
 for(const [raw,n,args]of [[C,"verify_scope",["ns","V","old","owners","M","G"]],[G,"full_local_cfg_projection",["text"]],[T,"alias_transform",["definitions"]],[R,"read",["p","e=None"]],[R,"enc",["v"]],[B,"parse_source",["raw","unit=False"]],[B,"check_sources",["manifest","source_root","bind"]]])need(same(signature(raw,n),args),"actual fixed API "+n);
 const compose=fn(code,"compose_functions"),physical=fn(code,"verify_physical_after"),scopeFn=fn(C,"verify_scope"),projection=fn(G,"full_local_cfg_projection"),rr=fn(R,"read"),re=fn(R,"enc"),bp=fn(B,"parse_source"),bc=fn(B,"check_sources"),bs=fn(B,"signature");

 for(const [token,label]of [
  ["scope = C.verify_scope(closed_namespace, V, old, owners, M, G)","actual prestate enters original full scope"],
  ["for name in scope[\"functions\"]:","all eleven receive projection"],
  ["G.full_local_cfg_projection(before.decode())","original complete transform call"],
  ["assert C.enc(all11) == original_all11_bytes","all11 exact full serialized gate"],
  ["assert C.enc(closed_effect) == C.get(closed_namespace, V[\"effect_proof\"])","four complete original effects gate"],
  ["T.alias_transform(round_definitions)","original five-definition alias transform"],
  ["assert R.enc(round_proof) == R.read(round_namespace / \"PROOF.json\")","complete original round proof gate"],
  ["before == C.get(closed_namespace, row[\"before\"])","whole closed original before required"],
  ["after == C.get(closed_namespace, row[\"after\"])","whole closed original after required"],
  ["assert after.split(b\"\\n\", 1)[0] == before.split(b\"\\n\", 1)[0]","complete seven headers preserved"],
  ["assert M.CALL.findall(after) == M.CALL.findall(before)","all11 ordered call gate"],
  ["before_callers, after_callers = callers(M, old[\"definitions\"]), callers(M, left)","all current definitions caller graph"],
  ["assert after_callers.get(name, set()) == before_callers.get(name, set())","all11 exact incoming callers"],
  ["assert left == right","both complete replacement-map orders"],
  ["\"BatchNorm_scope_invoked_on_combined_map\": False","no synthetic BatchNorm scope invocation"]
 ])has(compose,token,label);
 for(const [token,label]of [
  ["for n,b in defs.items():","original scope enumerates all caller bodies"],
  ['pin(defs[n])==row["whole"]and owners[n]==row["owner"]and callers[n]==set(row["callers"])',"original whole identity/owner/caller exact conjunction"],
  ['set(scope["validation_functions"])=={"valid","valid_f32","tensor_dtype"}',"original three complete guard identities"],
  ['scope["functions"][n]["entry_F32_rank_gate"]',"original F32/rank entry/failure gates"]
 ])has(scopeFn,token,label);
 has(rr,"os.O_RDONLY|os.O_NOFOLLOW","original round nofollow reader");
 has(rr,"st.st_nlink==1","original round single-link reader");
 has(rr,'"st_mtime_ns","st_ctime_ns"',"original nine-field reader");
 has(rr,"assert a==tuple(getattr(p.stat(),k)for k in fields)","original final physical reader check");
 has(re,'json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\\n"',"original complete canonical proof encoder");
 const stages=["forwarding","constant_parameters","pure_constant_cleanup","liveness1","terminal_blocks","liveness2"],closedRows=[];
 for(const name of Object.keys(all)){
  const p=all[name],before=p.forwarding.whole_before,after=p.liveness2.whole_after;
  need(typeof before==="string"&&typeof after==="string","full effect endpoints "+name);
  const b=H.identity(before),a=H.identity(after);
  need(b.bytes===scope.functions[name].whole.bytes&&b.sha256===scope.functions[name].whole.sha256,"original scope endpoint identity "+name);
  for(let k=1;k<stages.length;k++)need(p[stages[k-1]].whole_after===p[stages[k]].whole_before,"complete original effect boundary "+name+" "+stages[k]);
  need(before.split("\n")[0]===after.split("\n")[0],"full endpoint header "+name);
  need(same(calls(before),calls(after)),"full ordered endpoint calls "+name);
  need((before!==after)===closed.includes(name),"only specified four may differ "+name);
  if(closed.includes(name)){
   need(same(four[name],p),"complete four proof is original eleven-proof member "+name);
   need(before===bodies.get(I.targets[name].before.path)&&after===bodies.get(I.targets[name].after.path),"complete changed function before/after originals "+name);
   need(I.targets[name].owner===scope.functions[name].owner,"fixed owner "+name);
  }
  closedRows.push({name,owner:scope.functions[name].owner,before:b,after:a,changed:before!==after,whole_stage_links_equal:true,complete_header_and_ordered_calls_equal:true});
 }
 need(allParsed.unsafe_integer_lexemes.length===34&&fourParsed.unsafe_integer_lexemes.length===14,"unsafe integer lexemes preserved without Number rounding");
 const roundRaw=bodies.get(rp+"PROOF.json"),round=JSON.parse(roundRaw),aliasRows=[];
 need(round.aliases.length===3,"exact original three alias rows");
 for(const row of round.aliases){
  const n=row.name,target=aliases[n],before=bodies.get(I.targets[n].before.path),after=bodies.get(I.targets[n].after.path),canonical=bodies.get(rp+"functions/canonical/"+target+".hepta");
  need(typeof target==="string"&&typeof canonical==="string","original alias/canonical names "+n);
  need(row.complete_before===before&&row.complete_after===after&&row.complete_canonical===canonical,"three complete proof bodies "+n);
  need(before.replace("fn "+n+"(","fn "+target+"(")===canonical&&canonical.replace("fn "+target+"(","fn "+n+"(")===before,"entire declared-name forward/inverse "+n);
  const header=before.split("\n")[0],m=/^fn ([A-Za-z_][A-Za-z_0-9]*)\((.*?)\) -> \(u64\) effects\((.*?)\) entry\((.*?)\)$/.exec(header);
  need(header===after.split("\n")[0]&&!!m&&m[1]===n,"complete actual ABI/header "+n);
  const args=m[2].split(",").map(v=>v.split(":")[0]);
  need(same(args,row.call_arguments_identical_and_ordered),"actual ordered complete arguments "+n);
  const expected=header+"\nblock "+m[4]+"("+m[2]+")\n  alias_result:u64 = call("+args.join(",")+") {\"function\":\""+target+"\"}\n  ret(alias_result)\nend\n";
  need(expected===after&&same(calls(after),[target]),"entire canonical delegate body "+n);
  need(!calls(before).some(t=>Object.hasOwn(scope.functions,t))&&!calls(after).some(t=>Object.hasOwn(scope.functions,t)),"both alias callees disjoint from all11 "+n);
  need(!Object.keys(aliases).some(t=>calls(canonical).includes(t)),"canonical no direct replaced-alias recursion "+n);
  aliasRows.push({name:n,canonical:target,before:H.identity(before),after:H.identity(after),canonical_body:H.identity(canonical),ordered_arguments:args,whole_inverse:true});
 }
 const declaration="fn opt_in_round_f32_word(word:u64,operation:u64) -> (u64) effects(read,write,trap) external()\n";
 need(bodies.get(rp+"functions/canonical/opt_in_round_f32_word.hepta").split("\n")[0].replace(/ entry\([^)]*\)$/," external()")+"\n"===declaration,"unique planned import actual canonical ABI");

 for(const [token,label]of [
  ['assert old["functions"] == new["functions"] == 4396',"all4396 aggregate functions"],
  ['assert old["signatures"] == new["signatures"]',"whole aggregate signatures/effects exact"],
  ["assert old_owners == new_owners","whole owner map exact"],
  ['assert new["definitions"][name] == replacements.get(name, before)',"every complete aggregate body exact"],
  ["assert len(old_units) == len(new_units) == 64","whole64 physical units"],
  ['if entry["name"] in M.SUPPORT:',"pinned support separated from aggregate domain"],
  ['assert core == parsed_runtime["definitions"]',"all complete core bodies from physical units"],
  ["assert actual_owners == supplied_owners","full supplied owners reconstructed"],
  ['assert parsed["exports"] == prior["exports"]',"all old exports exact"],
  ['for n, sig in prior["signatures"].items()',"all old type/result/effect signatures exact"],
  ['extra = {CANONICAL_WORD} if name == IMPORT_UNIT else set()',"only unit11 receives canonical import"],
  ['assert not (extra & set(prior["signatures"]))',"old canonical declaration must be absent"],
  ['assert set(parsed["imports"]) == set(prior["imports"]) | extra',"old import sets preserved plus sole extra"],
  ['assert DEPENDENCY_WITNESS in prior["imports"]',"original provider dependency witness required"],
  ['assert parsed["imports"][CANONICAL_WORD] == new["signatures"][CANONICAL_WORD]',"new import matches actual canonical signature"],
  ["assert raw.count(IMPORT_DECLARATION.encode()) == 1","one exact whole declaration"],
  ["if name not in changed_units:\n            assert raw == old_raw","sixty other whole physical units exact"],
  ['assert set(parsed["definitions"]) == set(prior["definitions"])',"every unit complete definition set exact"],
  ['assert new_summary["module_dependencies"] == old_summary["module_dependencies"]',"actual full dependency graph exact"],
  ['for body in parsed["definitions"].values()\n            for target in M.CALL.findall(body)',"physical external calls counted across all unit definitions"],
  ['"whole_source82_inverse_and_client14_gate_required_by_producer": True',"remaining source82 inverse/client14 obligation explicit"]
 ])has(physical,token,label);
 has(bc,"return raw, units, summary","real builder triple return");
 has(bc,"units.append((entry, unit_raw, unit))","real physical unit tuple shape");
 for(const key of ["definitions","signatures","imports","exports","functions"])has(bp,'"'+key+'":',"real parsed field "+key);
 for(const key of ["functions","units_planned","module_dependencies"])has(bc,'"'+key+'":',"real summary field "+key);
 has(bc,"sha(unit_raw) == SUPPORT[name]","builder pinned support unit identities");
 has(bc,'actual == sig and provider != entry["name"]',"builder complete external signature/effect gate");
 has(bc,'require(ready, "cyclic module imports")',"builder module DAG gate");
 has(bc,'core.keys() == runtime["definitions"].keys()',"builder exact core coverage");
 need(!/\b(?:subprocess|Popen|os\.system|compile\(|exec\(|eval\(|open\(|write_text|write_bytes)\b/.test(code),"composer no native/process/materialization/dynamic-execution path");
 need(!/\b(?:C|R)\.(?:parent|prepare|prepare_variant|cold|main)\s*\(/.test(code),"no historical hardcoded parent/build entry called");
 has(code,'if sys.flags.optimize:\n    raise RuntimeError("Python assertions must remain enabled")',"nonoptimized Python assertions required");
 has(README,"A synthesized parsed map is not a substitute","README rejects synthetic BatchNorm physical state");
 has(README,"Both parsed runtimes, both 64-unit lists and both summaries must come","README requires real physical reader outputs");
 return {
  schema:"heptatorch.closed-round.seven-functions.independent-static-interface-peer.v1",
  status:"PASS_LIMITED_STATIC_INTERFACE_REVIEW_NO_DEFINITE_BLOCKER",
  reviewer_role:"Independent review of root-authored seven-function composer; no contribution to its implementation.",
  candidate:{program:PINS.program,input:PINS.input,README:PINS.readme},
  scope:"Complete small fixed input closure and original serialized proof bodies; ordinary callable signatures and actual builder field contract. This is not a complete-parent SOURCE or execution result.",
  complete_checks:checks,complete_input_count:whole.length,complete_input_bytes:whole.reduce((n,p)=>n+p.bytes,0),complete_inputs:whole,
  complete_function_sources:Object.fromEntries(Object.entries({composer:code,closed_scope:scopeFn,closed_projection:projection,round_transform:T,round_reader:rr,round_encoder:re,builder_parse:bp,builder_check:bc,builder_signature:bs}).map(([n,r])=>[n,H.identity(r)])),
  API:{compose_functions:ca,verify_physical_after:pa,actual_builder_check_sources_returns:["aggregate bytes","all physical unit triples: entry/raw/parsed","summary"],closed_scope:6},
  original_proofs:{all11:H.identity(allRaw),four:H.identity(fourRaw),round:H.identity(roundRaw),all11_unsafe_integer_lexemes_preserved:34,four_unsafe_integer_lexemes_preserved:14,algorithm_reexecuted:false,whole_serialized_proofs_and_endpoint_links_checked:true},
  complete_closed_endpoint_review:closedRows,complete_alias_review:aliasRows,
  physical_gate_review:{functions:4396,units:64,changed_units:["hardsigmoid_inplace_r46_v1","scan3920v1_11","scan3920v1_15","scan3920v1_16"],unchanged_units:60,complete_core_body_owner_signature_import_export_maps:true,planned_import:declaration,complete_module_dependency_graph_must_equal:true},
  definite_blockers:[],
  required_later_admission:[
   "Bind and completely read the final actual pure/Shrink parent and source82/client14 closure.",
   "Run BatchNorm's unchanged strict verifier on its own real independently checked physical substage first.",
   "Supply the real aggregate parse, all64 physical unit triples and both original check_sources summaries; this review does not execute or substitute those calls.",
   "Execute original strict scope/all11/four/round proof gates in nonoptimized CPython on that selected actual prestate.",
   "Retain full source82 inverse and unchanged client14 identities, complete histories and original fourteen limits.",
   "Actual current caller graph, unit11 absent import/provider witness, physical metrics and native behavior remain pending."
  ],
  limitations:{CPython_executed:false,original_transform_algorithms_rerun:false,large_SOURCE_or_nine_parent_units_read:false,whole64_units_read:false,actual_physical_checks_executed:false,compiler_linker_native_Torch_executed:false,new_numeric_protocol_memory_population:false,Actions_accessed:false,refs_written:false,historical_qualification_transferred:false}
 };
}
