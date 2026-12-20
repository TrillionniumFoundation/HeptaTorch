function reviewOriginal35Main3908Provider(input,U){
 "use strict";
 const checks=[],need=(v,m)=>{if(!v)throw Error("original35 provider peer: "+m);checks.push(m);};
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const canonical=x=>JSON.stringify((function sorted(v){if(Array.isArray(v))return v.map(sorted);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,sorted(v[k])]));return v;})(x));
 const same=(a,b)=>canonical(a)===canonical(b),id=x=>U.identity(x),D=input.complete_documents;
 need(input.schema==="heptatorch.main3908.original35.provider-source-peer-input.v1","exact independent SOURCE input schema");
 for(const[n,x]of Object.entries(D))need(typeof x.raw==="string"&&same(id(x.raw),{bytes:x.pin.bytes,sha256:x.pin.sha256}),"whole fixed input "+n);
 const raw=n=>D[n].raw,old=raw("candidate"),now=raw("candidate_fixed"),P=JSON.parse(raw("profile")),C=JSON.parse(raw("candidate_contract")),plan=JSON.parse(raw("source_plan")),catalog=JSON.parse(raw("public_catalog")),actual=JSON.parse(raw("launcher"));
 const publicSource=raw("old_provider"),builder=raw("candidate_source_builder"),cold=raw("candidate_cold_reader"),reloc=raw("candidate_relocation_reader"),inspector=raw("original_stack_inspector"),nativeDriver=raw("recorded_native_builder_driver");
 const must=(s,t,label)=>need(s.includes(t),label);
 function pyfn(s,name){
  const match=new RegExp("^([ ]*)def "+name+"\\(","m").exec(s);need(!!match,"complete source function found "+name);
  const start=match.index,indent=match[1].length,tail=s.slice(start+match[0].length),lines=tail.split("\n");
  let end=s.length,at=start+match[0].length+lines[0].length+1;
  for(const line of lines.slice(1)){
   if(line.trim()&&line.match(/^ */)[0].length<=indent&&!line.trimStart().startsWith("#")){end=at;break;}
   at+=line.length+1;
  }
  return s.slice(start,end).trimEnd();
 }
 function editLedger(document,before,after,label){
  need(document.complete_before===before&&document.complete_after===after,label+" whole before/after match");
  let current=before;
  for(const [i,e]of document.edits.entries()){
   const at=e.at??e.character_offset,bi=e.before_source??e.input,ai=e.after_source??e.output;
   need(same(id(current),bi)&&current.indexOf(e.before)===at&&current.split(e.before).length===2,label+" exact before and unique coordinate "+i);
   current=current.replace(e.before,e.after);
   need(same(id(current),ai),label+" complete intermediate after "+i);
  }
  need(current===after,label+" complete forward result");
  let global=after,coordinate=after;
  for(const e of [...document.edits].reverse()){
   const at=e.at??e.character_offset;
   need(global.split(e.after).length===2&&coordinate.slice(at,at+e.after.length)===e.after,label+" exact inverse contexts");
   global=global.replace(e.after,e.before);coordinate=coordinate.slice(0,at)+e.before+coordinate.slice(at+e.after.length);
  }
  need(global===before&&coordinate===before,label+" both entire inverses");
 }
 const initial=JSON.parse(raw("initial_delta")),fixed=JSON.parse(raw("abi_fix"));
 editLedger(initial,initial.complete_before,old,"four initial retained source edits");
 need(initial.edits.length===4,"all four initial drafts retained");
 editLedger(fixed,old,now,"strict ABI representation correction");
 need(fixed.edits.length===2,"only two ABI source edits");
 need(pyfn(old,"canonical")===pyfn(now,"canonical"),"global JSON canonicalization remains exact");
 must(pyfn(old,"canonical"),'return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)',"old canonical accepts no bytes conversion hook");
 const sig=pyfn(builder,"signature"),parser=pyfn(builder,"parse_source");
 for(const token of ['parameters = match[2].split(b",")','results = tuple(match[3].split(b","))','effects = tuple(match[4].split(b","))','return (tuple(p.split(b":")[1] for p in parameters), results, tuple(sorted(effects)))'])
  must(sig,token,"fixed original parser bytes ABI "+token);
 must(parser,'signatures[name] = signature(match)',"complete parsed signature uses original three bytes tuples");
 must(parser,'imports[name] = signatures[name]',"original import map retains original bytes tuples");
 must(old,'canonical(parsed["imports"]) == canonical(planned["imports"])',"exact old failing full import comparison retained");
 must(now,'canonical(json_import_abi(parsed["imports"])) == canonical(planned["imports"])',"corrected full comparison keeps complete published ABI");
 const bridge=pyfn(now,"json_import_abi");
 for(const token of ['type(imports) is dict','type(name) is str','type(signature) is tuple and len(signature) == 3','all(type(part) is tuple for part in signature)','type(token) is bytes','token.decode("ascii", "strict")','re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", word)','words.append(word)','converted.append(words)','result[name] = converted'])
  must(bridge,token,"strict explicit ABI bridge "+token);
 need(!bridge.includes("sorted(")&&!bridge.includes("set(")&&!bridge.includes("str(token)")&&!bridge.includes('errors='),"all parameter/result/effect order preserved without coercion or token dropping");
 const profileLiteral=/^PROFILE_IDENTITY = (\{[^\n]*\})$/m.exec(now);
 need(profileLiteral&&same(JSON.parse(profileLiteral[1]),id(raw("profile"))),"entire current profile identity is pinned in candidate");
 need(P.schema==="heptatorch.original35.candidate-build-profile.v1"&&P.name==="main3908"&&P.candidate_admission_only===true,"fixed candidate-only profile");
 for(const key of ["canonical_default_changed","application_executed","native_or_Torch_started_here","runtime_qualified"])need(P[key]===false,"candidate profile preserves false "+key);
 need(P.full_project_status==="HOLD"&&catalog.default_profile===null&&same(P.candidate,catalog.profiles.main3908),"complete public profile equals canonical fixed catalog without replacing default");
 const fieldSources={public_provider:"old_provider",public_catalog:"public_catalog",candidate_contract:"candidate_contract",candidate_source_builder:"candidate_source_builder",candidate_relocation_reader:"candidate_relocation_reader",candidate_cold_reader:"candidate_cold_reader",candidate_common:"candidate_common",original_stack_inspector:"original_stack_inspector"};
 for(const[k,n]of Object.entries(fieldSources))need(P[k].blob_sha===D[n].pin.blob&&same({bytes:P[k].bytes,sha256:P[k].sha256},id(raw(n))),"complete profile source locator "+k);
 need(same(P.original_qualified_native_evidence.report,{blob_sha:D.launcher.pin.blob,bytes:D.launcher.pin.bytes,sha256:D.launcher.pin.sha256}),"complete actual public record is the independent historical evidence");
 const phases=["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold","custody"];
 need(eq(P.candidate.phases.map(x=>x.name),phases)&&P.candidate.phases.length===8,"all eight original phases including custody");
 must(publicSource,'class Plan:\n    profile: dict\n    repository: Path\n    baseline: Path\n    upstream: Path\n    output: Path\n    python: Path',"original exact six-field Plan constructor order");
 must(now,'self.plan = self.public.Plan(self.profile, self.repository, self.baseline,\n                                     self.upstream, self.root, self.python)',"candidate uses exact six original constructor arguments");
 must(pyfn(publicSource,"verify_completed"),'def verify_completed(plan):',"original verifier takes exactly a Plan");
 must(now,'public_proof = self.public.verify_completed(self.plan)',"whole original verifier is called directly");
 const moduleLoader=pyfn(now,"load_module");
 need(moduleLoader.indexOf("sys.modules[name] = result")<moduleLoader.indexOf("exec(compile(")&&moduleLoader.includes("del sys.modules[name]"),"normal dataclass module registration exists during compile and is restored");
 need(!now.includes("subprocess.run(")&&!now.includes("subprocess.Popen(")&&!now.includes(".public.execute(")&&!now.includes(".public.run_phases("),"admission starts no original compiler/linker/runtime phase");
 need(C.native_execution_enabled===true&&C.functions===3908&&C.units===64&&C.cold_builds===2&&C.expected_application_compiler_linker_children===130,"fixed activated3908 cold population");
 need(same(C.candidate,P.candidate.source)&&same(C.limits,P.candidate.limits),"full candidate source and original native limits bound");
 const limits=JSON.parse(/^LIMITS = (\{[\s\S]*?\})\n/m.exec(builder)[1]);
 need(same(limits,C.source_partition_limits)&&C.limits.objects===64&&C.limits.object_bytes===1048576&&C.limits.image_bytes===16777216&&C.limits.link_bytes===33554432,"original source/native budgets remain distinct and exact");
 need(C.limits.stack_bytes===8388608&&C.limits.stack_path_bytes===8384512&&C.limits.stack_reserve_bytes===4096,"all original stack and reserve caps preserved");
 need(C.Owner_imports===21&&same(id(raw("owners")),C.Owner_source)&&same(id(raw("owners")),plan.unit_roster.at(-1).source),"complete current21-import Owner body is fixed");
 const catalogLiteral=/^CATALOG_IDENTITY = (\{[^\n]*\})$/m.exec(publicSource);
 need(catalogLiteral&&same(JSON.parse(catalogLiteral[1]),id(raw("public_catalog"))),"unchanged public launcher pins entire catalog");
 need(same(C.repository_inputs[C.source_plan_path],id(raw("source_plan"))),"whole published source plan bound to original native contract");
 need(same(plan.source,P.candidate.source)&&plan.units_planned===64&&plan.unit_roster.length===64&&plan.total_native_defined_functions===3936&&plan.complete_core_bodies_matched===3908,"complete64-unit3908 source plan and original support count");
 need(plan.total_call_sites===43583&&plan.predicted_external_call_sites===32732&&32732<32768,"full original source occurrence counts and unchanged strict gate");
 need(plan.manifest.schema==="heptatorch.complete-runtime-source.v1"&&plan.manifest.units.length===64&&same(id(plan.manifest_raw),plan.manifest_identity)&&same(JSON.parse(plan.manifest_raw),plan.manifest),"entire exact manifest text and value bound");
 need(plan.manifest.runtime.functions===3908&&plan.manifest.runtime.sha256===P.candidate.source.sha256,"original manifest retains3908 core identity");
 const allNames=plan.unit_roster.map(x=>x.name),metrics=plan.complete_unit_call_metrics;
 need(new Set(allNames).size===64&&eq(metrics.map(x=>x.name),allNames)&&metrics.length===64,"exact source roster and per-unit metric order");
 const word=/^[A-Za-z_][A-Za-z_0-9]*$/,unitFacts=[];
 for(const[i,row]of plan.unit_roster.entries()){
  need(Object.entries(row.imports).every(([name,s])=>word.test(name)&&Array.isArray(s)&&s.length===3&&s.every(a=>Array.isArray(a)&&a.every(x=>typeof x==="string"&&word.test(x)))),"complete JSON import ABI shape unit "+i);
  need(row.signatures===row.functions+Object.keys(row.imports).length&&row.complete_defined_function_order.length===row.functions&&new Set(row.complete_defined_function_order).size===row.functions,"complete signature/definition count unit "+i);
  need(plan.manifest.units[i].name===row.name&&plan.manifest.units[i].path===row.path&&plan.manifest.units[i].sha256===row.source.sha256,"exact manifest-to-source unit "+i);
  const saved=plan.unit_storage_receipts[i];
  need(saved.ordinal===i&&saved.name===row.name&&saved.path===row.path&&saved.bytes===row.source.bytes&&saved.sha256===row.source.sha256,"complete frozen unit source identity "+i);
  need(Number.isSafeInteger(metrics[i].all_call_sites)&&Number.isSafeInteger(metrics[i].predicted_external_call_sites)&&metrics[i].all_call_sites>=metrics[i].predicted_external_call_sites&&metrics[i].predicted_external_call_sites>=0,"all repeated source calls rather than unique edges unit "+i);
  unitFacts.push({ordinal:i,name:row.name,source:row.source,functions:row.functions,imports:Object.keys(row.imports).length,signatures:row.signatures,all_calls:metrics[i].all_call_sites,external_calls:metrics[i].predicted_external_call_sites});
 }
 need(metrics.reduce((n,x)=>n+x.all_call_sites,0)===43583&&metrics.reduce((n,x)=>n+x.predicted_external_call_sites,0)===32732,"independent complete64-row call totals");
 need(plan.unit_roster.reduce((n,x)=>n+x.functions,0)===3936&&plan.unit_roster[0].name==="rng03"&&plan.unit_roster.at(-1).name==="owners","all native definitions and support order");
 function importHeaders(text){
  const result={};
  for(const line of text.split("\n").filter(x=>x.startsWith("fn ")&&x.endsWith(" external()"))){
   const m=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) external\(\)$/.exec(line);
   need(!!m,"entire fixed external header grammar");
   const params=m[2]?m[2].split(","):[];
   need(params.every(x=>/^[A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]*$/.test(x))&&!Object.hasOwn(result,m[1]),"complete named parameters and distinct external");
   result[m[1]]=[params.map(x=>x.split(":")[1]),m[3]?m[3].split(","):[],m[4]?m[4].split(",").sort():[]];
  }
  return result;
 }
 const firstOrdinal=plan.unit_roster.findIndex(x=>Object.keys(x.imports).length);
 need(firstOrdinal===2&&same(id(raw("first_import_unit")),plan.unit_roster[firstOrdinal].source),"first nonempty original imported-ABI unit is exact complete ordinal2");
 const firstImports=importHeaders(raw("first_import_unit")),ownerImports=importHeaders(raw("owners"));
 need(Object.keys(firstImports).length===9&&same(firstImports,plan.unit_roster[firstOrdinal].imports),"all nine actual first-unit headers equal complete published string ABI");
 need(Object.keys(ownerImports).length===21&&same(ownerImports,plan.unit_roster.at(-1).imports),"all twenty-one original Owner headers equal complete published string ABI");
 must(builder,'def check_sources(manifest, source_root, bind):',"original check_sources exact three-argument API");
 must(builder,'return raw, units, summary',"original source checker returns complete raw/units/summary triple");
 must(builder,'units.append((entry, unit_raw, unit))',"original unit records are exact entry/raw/parsed triples");
 must(now,'source, units, summary = builder.check_sources(source_plan["manifest"], self.source_root, self.bind)',"candidate consumes exact original checker triple");
 must(pyfn(now,"bind"),'need(expected is None or identity(raw)["sha256"] == expected',"original source checker optional SHA string callback preserved");
 must(now,'canonical(json_import_abi(parsed["imports"])) == canonical(planned["imports"])',"entire parameters/results/effects still compared after only representation conversion");
 must(now,'len(parsed["signatures"]) == planned["signatures"]',"integer plan signature count matches original dictionary");
 must(now,'list(parsed["definitions"]) == planned["complete_defined_function_order"]',"complete original definition order compared");
 must(now,'parsed["exports"] == planned["exports"]',"all exports retained in original order");
 must(now,'all(canonical(built[key]) == canonical(value) for key, value in summary.items())',"all original source checker summary fields compared");
 must(cold,'def check_native_arguments(output, report, contract):',"original recorded-native argument API exact");
 must(now,'cold_reader.check_native_arguments(directory, built, self.contract)',"candidate calls exact original argument reader");
 must(cold,'len(report["processes"]) == 65',"original actual64 compile plus one link record guard");
 must(nativeDriver,'recorded = common.apply_edits(derived, ledger)',"original recorded builder derives through complete original ledger");
 must(nativeDriver,'identity(recorded) == contract["recorded_builder"]',"whole original recorded implementation fixed");
 must(nativeDriver,'current=identity(recorded)',"original report derivation current field is full bytes/SHA identity");
 must(now,'self.contract["recorded_builder"]',"candidate binds complete recorded builder");
 for(const text of [cold,reloc]){
  must(text,'_common_path = HERE / "common.py"',"exact local common path");
  must(text,'hashlib.sha256(_common_raw).hexdigest() != "'+D.candidate_common.pin.sha256+'"',"complete original local common digest");
 }
 must(reloc,'def audit_object(raw, parsed, expected):',"exact original ELF audit call signature");
 must(now,'actual_elf = relocations.audit_object(obj, parsed, expected_calls)',"candidate independently enumerates each original object");
 must(inspector,'def inspect(source, raw):',"exact original machine-frame inspect API");
 must(inspector,'def longest(units):',"exact original complete longest-path API");
 must(now,'view = inspector.inspect(unit_raw, obj)',"candidate uses complete emitted source and original ELF bytes");
 must(now,'stack = inspector.longest(inspected)',"candidate computes all original machine stack paths");
 for(const key of ["complete_ELF_relocations","complete_original_machine_frame_inspection","complete_original_stack"])
  need(reloc.includes(key)&&now.includes(key),"same original complete audit field "+key);
 must(now,'all_calls == 43583 and external_calls == 32732 < 32768',"actual full ELF count and original strict inequality preserved");
 must(now,'request = b"HIACGS01" + struct.pack("<3Q", len(objects), 4, 0) + b"step"',"exact original current linker request header");
 must(builder,'request = b"HIACGS01" + struct.pack("<3Q", len(objects), 4, 0) + b"step"',"original builder uses same exact linker wire");
 must(now,'request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)',"all actual original objects remain in full original wire order");
 must(now,'self.read(directory / "link.request.bin", identity(request)',"entire reconstructed request compared to actual original file");
 must(now,'len(request) <= self.contract["limits"]["link_bytes"]',"full original link input bound");
 for(const token of ['process["started"] is True','process["exit_code"] == 0','process["stdout_EOF"] is True','process["stderr_EOF"] is True','process["stderr_bytes"] == 0','not process.get("timed_out")','not process.get("forced_cleanup")','not process.get("execution_error")','not process.get("cleanup_errors")','not process.get("running_descendants_after_cleanup")','process["environment"] == {"PATH": ""}','process["timeout_seconds"] == 120','process["tool_identity"] == self.contract["linker" if link else "compiler"]'])
  must(now,token,"complete original process admission "+token);
 for(const token of ['row["argv"] == [str(tool)]','row["cwd"] == str(output)','row["environment"] == {"PATH": ""}','row["timeout_seconds"] == 120','row["tool_identity"] == expected'])
  must(cold,token,"unchanged original argument source "+token);
 need(actual.schema==="heptatorch.public-current-native.result.v1"&&actual.status==="PASS_CURRENT3908_PUBLIC_DOUBLE_COLD_BUILD_ONLY"&&actual.exit_status===0&&actual.profile==="main3908","entire historical actual public report status");
 need(same(actual.source,P.candidate.source)&&same(actual.native,P.candidate.native)&&actual.units_per_cold===64&&actual.whole_cold_products_compared===132&&actual.fresh_runtime_children===130&&actual.fresh_linker_children===8,"actual complete public source/image and original64/132/130/8 census");
 need(actual.actual_ELF_relocation_rows_per_cold===32732&&actual.original_strict_global_relocation_limit===32768&&actual.all_source_call_sites===43583,"historical actual complete linker counts match fixed candidate");
 for(const key of ["Torch_executed","application_executed","canonical_default_changed","full_pytorch_rewrite_complete","runtime_qualified"])need(actual[key]===false,"actual public result keeps build-only boundary "+key);
 need(eq(actual.phases.map(x=>x.phase),phases),"all actual eight original public phases");
 const av=actual.phases[0].argv,base=av[av.indexOf("--base")+1],upstream=av[av.indexOf("--upstream")+1],root=actual.output,controller=av[4],python=av[0];
 need(controller.endsWith("/"+P.candidate.controller),"actual public controller is exact original fixed relative path");
 for(const [i,phase]of phases.entries()){
  const row=actual.phases[i],expected=[python,"-I","-S","-B",controller,"--phase",phase,"--root",root,"--base",base,"--upstream",upstream];
  need(row.status==="PASS"&&row.returncode===0&&row.exit_status===0&&row.cwd===base&&eq(row.argv,expected),"actual original Plan command/cwd/status "+phase);
 }
 need(eq(actual.executables,["a","b"].map(side=>root+"/cold/"+side+"/native/heptatorch")),"actual original selected executable paths");
 for(const side of ["a","b"]){
  const a=actual.complete_original_relocation_readbacks[side];
  need(a.status==="PASS_COMPLETE_ACTUAL_ELF_ROWS_AND_ORIGINAL_MACHINE_STACK"&&a.actual_ELF_relocation_rows===32732&&a.all_source_calls===43583&&a.strict_limit===32768,"entire actual original relocation summary "+side);
  need(a.complete_forwarder_frame_records.length===24&&same(a.complete_forwarder_frame_records.map(x=>x.complete_actual_record.name).sort(),[...C.complete_forwarder_names].sort()),"all original24 actual forwarding frames "+side);
  need(a.complete_forwarder_frame_records.every(x=>x.complete_actual_record.imported===false&&x.complete_actual_record.decoded_frame>0),"actual forwarded machine frames stay real "+side);
  const s=a.original_machine_stack;
  need(s.maximum_path_bytes===348544&&s.required_stack_bytes===352640&&s.reserved_helper_and_startup_bytes===4096&&s.required_stack_bytes<=C.limits.stack_bytes&&s.maximum_path_bytes<=C.limits.stack_path_bytes,"complete actual original stack scope "+side);
 }
 need(same(actual.complete_original_relocation_readbacks.a.original_machine_stack,actual.complete_original_relocation_readbacks.b.original_machine_stack)&&same(actual.complete_original_relocation_readbacks.a.complete_forwarder_frame_records,actual.complete_original_relocation_readbacks.b.complete_forwarder_frame_records),"complete original double-cold stack and forwarding objects match");
 must(now,'canonical(public_record[key]) == canonical(value)',"exact current JSON boundary handles original tuple/list representation without dropping fields");
 must(now,'built = decode(build_raw)',"returned candidate build starts as entire original decoded report");
 must(now,'return built',"entire original build is returned");
 need(!/built\[[^\n]*\]\s*=(?!=)/.test(now)&&!now.includes("built.update("),"no original build field is rewritten into an800 envelope");
 must(now,'"canonical800_build_envelope_created": False',"proof explicitly refuses an invented800/15-object report");
 must(now,'"returned_original_build_unmodified": True',"proof accurately records unchanged original report");
 const recheck=pyfn(now,"recheck");
 need(recheck.includes('physical_read(Path(name), before["identity"])')&&recheck.includes("fact == before")&&recheck.includes("self.external_bind("),"whole current input physical identities are rechecked");
 must(now,'self.read(directory / "build.json", identity(build_raw)) == build_raw',"complete original build bytes checked at final return boundary");
 for(const token of ['"runtime_qualified": False','"full_project_status": "HOLD"','"application_executed": False','"compiler_executed": False','"linker_executed": False','traceback.format_exc()','with args.output.open("xb") as stream:','physical_read(args.output, identity(raw))[0] == raw'])
  must(now,token,"complete provider-only conclusion and failure preservation "+token);
 return {
  schema:"heptatorch.main3908.original35.independent-provider-source-peer.v1",
  status:"PASS_FIXED_PROVIDER_SOURCE_INTERFACES_WITH_ORIGINAL_BYTES_ABI_FINDING_PRESERVED",
  complete_inputs:Object.fromEntries(Object.entries(D).map(([n,x])=>[n,x.pin])),
  check_count:checks.length,complete_checks:checks,
  resolved_source_finding:{
   name:"ORIGINAL_PARSER_BYTES_ABI_PASSED_DIRECTLY_TO_JSON",
   original_candidate:D.candidate.pin,corrected_candidate:D.candidate_fixed.pin,exact_correction:D.abi_fix.pin,
   original_expression:'canonical(parsed["imports"]) == canonical(planned["imports"])',
   original_parser_output:"dict[str, tuple[tuple[bytes], tuple[bytes], tuple[bytes]]]",
   published_plan_schema:"dict[str, list[list[str], list[str], list[str]]]",
   first_complete_published_imported_unit:{ordinal:firstOrdinal,name:plan.unit_roster[firstOrdinal].name,source:plan.unit_roster[firstOrdinal].source,complete_string_ABI:firstImports},
   complete_original_Owner21_string_ABI:ownerImports,
   old_failure_inferred_from_complete_source:true,old_Python_failure_executed_here:false,
   repair_only_changes_representation_and_keeps_complete_ABI:true,exact_edit_count:2
  },
  complete64_unit_source_facts:unitFacts,
  actual_historical_public_record:{pin:D.launcher.pin,source:actual.source,native:actual.native,units:64,whole_cold_products:132,runtime_children:130,linker_children:8,compile_link_processes_per_cold:65,all_calls:43583,actual_external_calls:32732,strict_limit:32768,maximum_stack_path:348544,required_stack:352640,phases},
  current_candidate_workspace_binary_or_reports_independently_read:false,
  whole_historical_public_raw_preserved:true,historical_large_physical_integer_tokens_not_reserialized:true,
  Python_compilation_or_execution:false,native_or_Torch_execution:false,actual_ELF_or_archive_decoding:false,
  new_provider_runtime_qualification:false,canonical800_changed:false,refs_modified:false,
  limits:[
   "This is source/API review of the fixed provider and complete historical public result. It is not a new candidate-workspace admission.",
   "Only the two complete small source units were inspected for exact parsed import representation; the13MB aggregate and64 actual ELF binaries were not loaded.",
   "The independent65-object stack-probe limitation is outside this64-object build provider and is not waived or qualified by this PASS.",
   "Context/F64/application17 integration and future short CPython controls are not claimed by this provider-only peer."
  ]
 };
}