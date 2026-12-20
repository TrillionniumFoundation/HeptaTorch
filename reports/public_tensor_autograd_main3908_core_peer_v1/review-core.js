function reviewAutograd3908CoreInterfaces(input,U){
  const checks=[],same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function need(ok,label){checks.push({label,passed:!!ok});if(!ok){const error=new Error(label);error.complete_checks=checks;throw error;}}
  const files=input.complete_files,ready=input.ready,ns=ready.namespace,base=ns+"/package/heptatorch/";
  function id(raw,pin,label){need(typeof raw==="string",label+" complete raw");const x=U.identity(raw);need(x.bytes===pin.bytes&&x.sha256===pin.sha256,label+" full bytes/SHA256");}
  for(const row of input.complete_source_pins)id(files[row.key||row.path],row,"fixed "+(row.key||row.path));
  const d=JSON.parse(files[ns+"/package-derivations.json"]),abi=JSON.parse(files[ns+"/current-ABI.json"]);
  const parent=JSON.parse(files["PARENT/current-ABI.json"]),profile=JSON.parse(d.complete_current_profile),parentProfile=JSON.parse(d.complete_original_profile);
  const contract=JSON.parse(files[ns+"/package-contract.json"]);
  const plan=JSON.parse(files[base+"_tensor_sources/tools/current_runtime/main3884_call_forwarders_source_v1/complete-plan.json"]);
  const cat=JSON.parse(files[base+"_tensor_sources/runtime_cli/current-profiles.json"]).profiles.main3908;
  need(files["PARENT/tensors.py"]===d.complete_original_API&&files[base+"tensors.py"]===d.complete_current_API,"complete parent/current Python API source binding");
  need(files["PARENT/current-ABI.json"]===d.complete_parent_ABI,"complete parent ABI raw binding");
  need(files["PARENT/profile.json"]===d.complete_original_profile&&files[base+"profiles/tensor_f32_autograd_main3908_v1.json"]===d.complete_current_profile,"complete old/current profile raw binding");
  need(d.complete_API_edits.length===6,"six complete API source edits");
  let forward=d.complete_original_API;
  for(const edit of d.complete_API_edits){
    need(forward.slice(edit.offset,edit.offset+edit.before.length)===edit.before,"exact API forward position "+edit.label);
    need(forward.split(edit.before).length===2,"unique whole API before fragment "+edit.label);
    forward=forward.slice(0,edit.offset)+edit.after+forward.slice(edit.offset+edit.before.length);
  }
  need(forward===d.complete_current_API,"whole six-edit API forward");
  let inverse=d.complete_current_API,globalInverse=inverse;
  for(const edit of [...d.complete_API_edits].reverse()){
    need(inverse.slice(edit.offset,edit.offset+edit.after.length)===edit.after,"exact API reverse position "+edit.label);
    need(globalInverse.split(edit.after).length===2,"unique whole API after fragment "+edit.label);
    inverse=inverse.slice(0,edit.offset)+edit.before+inverse.slice(edit.offset+edit.after.length);
    globalInverse=globalInverse.replace(edit.after,edit.before);
  }
  need(inverse===d.complete_original_API&&globalInverse===d.complete_original_API,"whole coordinate and independent text API inverses");
  function classBody(raw,name){const s=raw.indexOf("\nclass "+name);need(s>=0,"full class "+name);const tail=raw.slice(s+1),m=/\n(?:class|def) /.exec(tail);return tail.slice(0,m?m.index:undefined);}
  need(classBody(d.complete_original_API,"Tensor")===classBody(d.complete_current_API,"Tensor"),"entire Tensor class unchanged");
  function methods(raw){
    const text=classBody(raw,"Runtime"),matches=[...text.matchAll(/^    def ([A-Za-z0-9_]+)\(/gm)],out={};
    matches.forEach((m,i)=>{need(!Object.prototype.hasOwnProperty.call(out,m[1]),"unique Runtime method "+m[1]);out[m[1]]=text.slice(m.index,i+1<matches.length?matches[i+1].index:undefined);});
    return out;
  }
  const oldMethods=methods(d.complete_original_API),newMethods=methods(d.complete_current_API);
  need(same(Object.keys(oldMethods),Object.keys(newMethods)),"complete Runtime method sequence unchanged");
  const changed=[];
  for(const name of Object.keys(oldMethods)){
    if(oldMethods[name]!==newMethods[name])changed.push(name);
    else need(oldMethods[name]===newMethods[name],"whole Runtime body unchanged "+name);
  }
  need(same(changed,["_load","_save"]),"only Runtime load and save label change");
  need(newMethods._save.replace('profile="main3908-f32-autograd-v1"','profile="main3777-f32-autograd-v1"')===oldMethods._save,"whole save method only its profile literal changes");
  function loadMethod(raw){const s=raw.indexOf("    def _load(");need(s>=0,"complete load method");const tail=raw.slice(s+1),m=/\n    (?:@|def )|\n(?:class|def) /.exec(tail);return raw.slice(s,m?s+1+m.index+1:undefined).replace(/\n+$/,"\n");}
  const ordinary=loadMethod(files["EXTRA/ordinary-tensors.py"]);
  need(ordinary===d.complete_actual_ordinary3908_admission_method,"actual published ordinary3908 admission full source");
  const adapted=ordinary.replace('"profiles/tensor_f32_main3908_v1.json"','"profiles/tensor_f32_autograd_main3908_v1.json"')
    .replace('"heptatorch.public.tensor-main3908.spec.v1"','"heptatorch.public.tensor-main3908.autograd-spec.v1"')
    .replace('"main3908-f32-v1"','"main3908-f32-autograd-v1"');
  need(adapted===d.complete_new_autograd3908_admission_method&&adapted===loadMethod(d.complete_current_API),"complete current load differs from actual ordinary admission only by three profile labels");
  need(Object.keys(contract.installed_package).length===contract.installed_files&&contract.installed_files===11,"all eleven installed package files");
  for(const [path,pin] of Object.entries(contract.installed_package))id(files[ns+"/package/"+path],pin,"installed "+path);
  need(Object.keys(profile.helper_sources).length===9&&d.complete_unchanged_helper_copies.length===9,"nine complete helper dependencies");
  for(const item of d.complete_unchanged_helper_copies){
    const helper=profile.helper_sources[item.name];
    need(item.path===base+helper.path&&same(helper.identity,{bytes:item.bytes,sha256:item.sha256}),"profile path and whole helper identity "+item.name);
    id(files[item.path],item,"complete helper "+item.name);
  }
  need(same(profile.dtype_values,parentProfile.dtype_values)&&d.complete_current_API.includes('_read(_HERE / "values.py", spec["dtype_values"])'),"original separately installed dtype dependency is still mandatory");
  for(const key of ["source","native","Owner"])need(same(profile[key],contract[key])&&same(profile[key],abi[key]||abi.current3908_rebinding[key]),"profile/package/current ABI binding "+key);
  need(same(profile.source,plan.source)&&same(profile.source,cat.source)&&same(profile.native,cat.native)&&cat.functions===3908&&cat.units===64&&cat.native_evidence_run===50545500536,"exact current3908 catalogue and source plan");
  need(same(profile.domain,parentProfile.domain)&&same(profile.autograd_contract,parentProfile.autograd_contract)&&same(profile.request_journal,parentProfile.request_journal),"all finite domain/autograd/lifetime/journal predicates unchanged");
  const profileDiff=Object.keys(profile).filter(k=>!same(profile[k],parentProfile[k]));
  const allowedProfileDiff=["schema","profile","source","native","native_evidence_publication","native_evidence_run","source_owned_catalogue","helper_sources","current_cli_publication","current_cli_actual_run","current_cli_actual_receipt_publication","original_relocation_readback","parent_autograd_profile","current_finite_autograd_execution"];
  need(same(profileDiff,allowedProfileDiff),"only declared source/runtime provenance profile changes");
  const cli=files[base+"_tensor_sources/runtime_cli/current.py"],relocPath=base+"_tensor_sources/"+cat.relocation_reader;
  need(cli.includes('repository')&&adapted.includes('repository=_HERE / "_tensor_sources"'),"real current readback receives complete bundled repository");
  for(const path of [cat.contract,cat.relocation_reader,cat.relocation_reader.replace(/relocations.py$/,"common.py")])
    id(files[base+"_tensor_sources/"+path],cat.fixed_controller_inputs[path],"current relocation input "+path);
  const nativeContract=JSON.parse(files[base+"_tensor_sources/"+cat.contract]);
  id(files[base+"_tensor_sources/"+nativeContract.source_plan_path],nativeContract.repository_inputs[nativeContract.source_plan_path],"whole native source plan dependency");
  need(files[relocPath].includes('"39ade6bcba4686e86e77b5c7f32d1608e564208114a3edde09b25e602da435a8"'),"exact original relocation common import");
  need(cli.includes('audits[side] = reader.readback(')&&cli.includes('actual_ELF_relocation_rows"] < audits[side]["strict_limit"]'),"actual complete relocation readback and strict global predicate retained");
  for(const phrase of ['whole_cold_products_compared"] == 132','fresh_runtime_children"] == 130','fresh_linker_children"] == 8','actual_ELF_relocation_rows_per_cold"] == 32732','original_strict_global_relocation_limit"] == 32768','all_source_call_sites"] == 43583'])
    need(adapted.includes(phrase),"complete Runtime admission field "+phrase);
  function typed(body,label){
    const m=/^fn ([A-Za-z0-9_]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([A-Za-z0-9_]+)\)\n/.exec(body);
    need(!!m,"complete HIA header "+label);
    const parameters=m[2]?m[2].split(",").map(x=>{const p=/^[A-Za-z0-9_]+:([A-Za-z0-9_]+)$/.exec(x.trim());need(!!p,"typed parameter "+label);return p[1];}):[];
    return {name:m[1],ABI:[parameters,m[3]?m[3].split(",").map(x=>x.trim()):[],m[4]?m[4].split(",").map(x=>x.trim()).sort():[]]};
  }
  function calls(body){
    const counts={};for(const m of body.matchAll(/"function":"([A-Za-z0-9_]+)"/g)){need(body.slice(body.lastIndexOf("\n",m.index)+1,m.index).includes("call("),"function attribute belongs to a whole call");counts[m[1]]=(counts[m[1]]||0)+1;}
    return Object.keys(counts).sort().map(name=>[name,counts[name]]);
  }
  function compareCalls(row){
    const complete=calls(row.body);
    need(same(complete,[...row.complete_callee_multiplicities].sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0)),"complete source call multiplicities "+row.name);
    need(same(complete.map(x=>x[0]),[...row.callees].sort()),"complete callee names "+row.name);
  }
  const old=parent.complete_selected_functions,current=abi.complete_selected_functions;
  need(old.length===204&&current.length===221,"complete selected 204 to 221 function populations");
  const oldMap=new Map(old.map(x=>[x.name,x])),currentMap=new Map(current.map(x=>[x.name,x]));
  need(oldMap.size===204&&currentMap.size===221,"distinct complete function declarations");
  const origins=new Map(abi.complete_module_origins.map(x=>[x.path,x]));
  need(origins.size===41&&new Set(current.map(x=>x.module)).size===41,"complete selected module population 41");
  for(const origin of abi.complete_module_origins){
    const name=origin.path.split("/").pop().replace(/\.hepta$/,""),unit=plan.unit_roster.find(x=>x.name===name),stored=plan.unit_storage_receipts.find(x=>x.name===name);
    need(!!unit&&!!stored,"complete frozen module plan row "+name);
    need(same(unit.source,{bytes:origin.bytes,sha256:origin.sha256})&&origin.blob_sha===stored.blob_sha&&origin.bytes===stored.bytes&&origin.sha256===stored.sha256,"selected module origin equals complete published plan identity "+name);
  }
  for(const row of current){
    id(row.body,row,"whole current HIA "+row.name);
    const header=typed(row.body,row.name);
    need(header.name===row.name&&same(header.ABI,row.ABI),"independently parsed current typed ABI "+row.name);
    compareCalls(row);
    const origin=origins.get(row.module);
    need(!!origin&&Number.isSafeInteger(row.offset)&&row.offset>=0&&row.offset+row.bytes<=origin.bytes,"whole selected-body range within bound module "+row.name);
    const unit=plan.unit_roster.find(x=>row.module.endsWith("/"+x.name+".hepta"));
    need(unit.complete_defined_function_order.includes(row.name),"selected actual definition in complete unit plan "+row.name);
    if(unit.name==="owners"){
      const supportExports=/^exports\(([^)]+)\)$/m.exec(abi.complete_support_module);
      need(!!supportExports&&same(supportExports[1].split(","),unit.exports)&&abi.complete_support_module.includes(row.body),"complete Owner local definition and actual export declaration "+row.name);
    }else need(unit.exports.includes(row.name),"selected core export in complete unit plan "+row.name);
  }
  const sameBodies=[],forwarded=[],renamed=[];
  for(const row of old){
    id(row.body,row,"whole parent HIA "+row.name);
    const parentHeader=typed(row.body,"parent "+row.name);
    need(parentHeader.name===row.name,"independently parsed parent declaration "+row.name);
    if(Object.prototype.hasOwnProperty.call(row,"ABI"))need(same(parentHeader.ABI,row.ABI),"parsed parent ABI equals complete original recorded ABI "+row.name);
    else need(["step_impl","step","close"].includes(row.name)&&row.module.endsWith("/owners.hepta")&&parent.complete_support_module.includes(row.body),"original Owner row without redundant ABI field is bound to complete declaration "+row.name);
    need(currentMap.has(row.name)&&same(currentMap.get(row.name).ABI,parentHeader.ABI),"original ABI remains identical "+row.name);
    const now=currentMap.get(row.name);
    if(now.body===row.body){sameBodies.push(row.name);continue;}
    if(row.name==="entry"){
      const renamedEntry=currentMap.get("adam_scalar64_previous_entry");
      need(renamedEntry.body.replace(/^fn adam_scalar64_previous_entry\(/,"fn entry(")===row.body,"complete original entry after sole declaration-name inverse");
      need(same(renamedEntry.ABI,row.ABI),"renamed legacy entry retains entire typed ABI");
      renamed.push({old_name:"entry",new_name:renamedEntry.name,...U.identity(renamedEntry.body)});
      continue;
    }
    const found=[...now.body.matchAll(/"function":"(main3884calls_getw_[0-9]+)"/g)];
    need(found.length>0,"changed body contains actual forwarding calls "+row.name);
    const back=now.body.replace(/"function":"main3884calls_getw_[0-9]+"/g,'"function":"getw"');
    need(back===row.body,"complete old HIA body restored by call-target inverse "+row.name);
    const record=abi.current3908_rebinding.complete_forwarder_target_inverse.find(x=>x.name===row.name);
    need(!!record&&same(record.original_identity,U.identity(row.body))&&same(record.current_identity,U.identity(now.body)),"whole recorded forwarder before/after identities "+row.name);
    need(same(record.replacements,found.map(m=>({offset:m.index,forwarder:m[1]}))),"every exact source forwarding coordinate "+row.name);
    for(const m of found){
      const callee=currentMap.get(m[1]);need(!!callee&&callee.module===now.module,"new forwarder resolves within its caller module "+row.name+"/"+m[1]);
    }
    forwarded.push({name:row.name,calls:found.length,original:U.identity(row.body),current:U.identity(now.body)});
  }
  need(sameBodies.length===172&&forwarded.length===31&&renamed.length===1,"independent unchanged/forwarded/entry source census");
  const callCount=forwarded.reduce((n,row)=>n+row.calls,0);
  need(callCount===326,"all 326 exact forwarding call sites");
  const wrappers=current.filter(x=>/^main3884calls_getw_[0-9]+$/.test(x.name));
  need(wrappers.length===13,"thirteen exact transparent forwarding definitions");
  for(const row of wrappers){
    const expected="fn "+row.name+"(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:mutbuf,v1:u64)\n  v2:u64 = call(v0,v1) {\"function\":\"getw\"}\n  ret(v2)\nend\n";
    need(row.body===expected,"complete one-call argument/return-forwarding body "+row.name);
    const wrapperUnit=plan.unit_roster.find(x=>row.module.endsWith("/"+x.name+".hepta"));
    const getwDeclaration=abi.complete_support_module.split("\n").find(x=>x.startsWith("fn getw("));
    need(getwDeclaration==="fn getw(w:mutbuf,at:u64) -> (u64) effects(read,write,trap) external()"&&same(row.ABI,[["mutbuf","u64"],["u64"],["read","trap","write"]])&&same(wrapperUnit.imports.getw,row.ABI),"complete original external getw ABI and this unit import "+row.name);
    need(plan.unit_roster.filter(x=>x.complete_defined_function_order.includes("getw")&&x.exports.includes("getw")).length===1,"unique bound getw definition/export in full plan "+row.name);
    const declared=abi.current3908_rebinding.exact_transparent_forwarders.find(x=>x.name===row.name);
    need(!!declared&&declared.bytes===row.bytes&&declared.sha256===row.sha256,"complete declared forwarder identity "+row.name);
  }
  const extra=current.filter(x=>!oldMap.has(x.name)).map(x=>x.name).sort();
  const expectedExtra=[...wrappers.map(x=>x.name),"adam_scalar67_previous_entry","adam_scalar66_previous_entry","adam_scalar65_previous_entry","adam_scalar64_previous_entry"].sort();
  need(same(extra,expectedExtra),"all seventeen new selected names explicitly accounted");
  need(abi.complete_support_module===parent.complete_support_module,"whole original Owner source unchanged");
  id(abi.complete_support_module,profile.Owner,"complete original Owner identity");
  need((abi.complete_support_module.match(/^fn [^\n]+ external\(\)$/gm)||[]).length===21&&profile.actual_entry.support_imports===21,"all original twenty-one external Owner ABIs");
  function pEntry(name,magic,selected,next){
    return "fn "+name+"(p0:readbuf,p1:mutbuf,p2:mutbuf,p3:mutbuf) -> (u32) effects(read,write,trap) entry(start)\n"+
    "block start(p0:readbuf,p1:mutbuf,p2:mutbuf,p3:mutbuf)\n  p4:usize = buffer.len(p0)\n  p5:usize = const() {\"value\":8}\n  p6:bool = compare.ge(p4,p5)\n  branch p6 identify(p0,p1,p2,p3) previous(p0,p1,p2,p3)\n"+
    "block identify(p7:readbuf,p8:mutbuf,p9:mutbuf,p10:mutbuf)\n  p11:u64 = const() {\"value\":0}\n  p12:u64 = call(p7,p11) {\"function\":\"getr\"}\n  p13:u64 = const() {\"value\":"+magic+"}\n  p14:bool = compare.eq(p12,p13)\n  branch p14 selected(p7,p8,p9,p10) previous(p7,p8,p9,p10)\n"+
    "block selected(p15:readbuf,p16:mutbuf,p17:mutbuf,p18:mutbuf)\n  p19:u32 = call(p15,p16,p17,p18) {\"function\":\""+selected+"\"}\n  ret(p19)\n"+
    "block previous(p20:readbuf,p21:mutbuf,p22:mutbuf,p23:mutbuf)\n  p24:u32 = call(p20,p21,p22,p23) {\"function\":\""+next+"\"}\n  ret(p24)\nend\n";
  }
  const routes=[
    {name:"entry",magic:"3978420459511174216",ascii:"HTOPT067",selected:"adam_scalar67_versioned_entry",next:"adam_scalar67_previous_entry"},
    {name:"adam_scalar67_previous_entry",magic:"3906362865473246280",ascii:"HTOPT066",selected:"adam_scalar66_versioned_entry",next:"adam_scalar66_previous_entry"},
    {name:"adam_scalar66_previous_entry",magic:"3834305271435318344",ascii:"HTOPT065",selected:"adam_scalar65_versioned_entry",next:"adam_scalar65_previous_entry"},
    {name:"adam_scalar65_previous_entry",magic:"3762247677397390408",ascii:"HTOPT064",selected:"adam_scalar64_versioned_entry",next:"adam_scalar64_previous_entry"}
  ];
  const fourth="fn adam_scalar65_previous_entry(v0:readbuf,v1:mutbuf,v2:mutbuf,v3:mutbuf) -> (u32) effects(read,write,trap) entry(start)\nblock start(v0:readbuf,v1:mutbuf,v2:mutbuf,v3:mutbuf)\n  v4:usize = buffer.len(v0)\n  v5:u64 = int.cast(v4) {\"mode\":\"wrap\"}\n  v6:u64 = const() {\"value\":8}\n  v7:bool = compare.ge(v5,v6)\n  branch v7 magic(v0,v1,v2,v3) old(v0,v1,v2,v3)\nblock magic(v8:readbuf,v9:mutbuf,v10:mutbuf,v11:mutbuf)\n  v12:u64 = const() {\"value\":0}\n  v13:u64 = call(v8,v12) {\"function\":\"getr\"}\n  v14:u64 = const() {\"value\":3762247677397390408}\n  v15:bool = compare.eq(v13,v14)\n  branch v15 wide(v8,v9,v10,v11) old(v8,v9,v10,v11)\nblock wide(v16:readbuf,v17:mutbuf,v18:mutbuf,v19:mutbuf)\n  v20:u32 = call(v16,v17,v18,v19) {\"function\":\"adam_scalar64_versioned_entry\"}\n  ret(v20)\nblock old(v21:readbuf,v22:mutbuf,v23:mutbuf,v24:mutbuf)\n  v25:u32 = call(v21,v22,v23,v24) {\"function\":\"adam_scalar64_previous_entry\"}\n  ret(v25)\nend\n";
  function word(ascii){let value=0n;for(let i=0;i<ascii.length;i++)value|=BigInt(ascii.charCodeAt(i))<<(8n*BigInt(i));return value;}
  const requestMagic=word("HTORCH03");
  need(files[base+"_tensor_sources/tensor_objects/protocol.py"].includes("body = b'HTORCH03'"),"complete original Tensor request header literal");
  for(let i=0;i<routes.length;i++){
    const route=routes[i],row=currentMap.get(route.name);
    need(row.body===(i<3?pEntry(route.name,route.magic,route.selected,route.next):fourth),"whole fixed prefix dispatcher and unchanged-argument fallback "+route.name);
    need(word(route.ascii)===BigInt(route.magic)&&requestMagic!==BigInt(route.magic),"exact integer HTORCH03 differs from routing magic "+route.ascii);
    need(same(row.ABI,oldMap.get("entry").ABI)&&same(currentMap.get(route.next).ABI,row.ABI),"full fallback-chain typed argument/result ABI "+route.name);
    const recorded=abi.current3908_rebinding.complete_HTORCH03_entry_fallback[i];
    need(recorded.name===route.name&&recorded.magics.length===1&&recorded.magics[0].decimal===route.magic&&recorded.magics[0].ascii===route.ascii,"complete routing record matches actual source "+route.name);
  }
  need(same(parent.canonical_matmul_route,abi.canonical_matmul_route),"complete historical canonical matmul route retained");
  need(same(abi.canonical_matmul_route.source,parent.source)&&same(abi.current3908_rebinding.source,profile.source)&&abi.scope.parent_canonical_route_is_historical===true,"historical route and current runtime identities remain separate");
  need(abi.current3908_rebinding.complete_transitive_HIA_closure_reproved===false&&abi.current3908_rebinding.actual_current_autograd_executed===false,"no inherited full closure or new execution claim");
  const fixture=JSON.parse(files["PARENT/fixtures.json"]);
  id(files["PARENT/fixtures.json"],contract.parent_autograd_fixture,"complete unchanged historical 32-case fixture");
  need(fixture.cases.length===32&&contract.planned_original_cases===32&&contract.planned_original_actions===408&&contract.planned_captures_per_image===220,"complete original finite application counts remain planned");
  const fixtureBodies=[];
  for(const [key,body] of Object.entries(fixture.matmul_extension.current_error_derivation)){
    if(typeof body!=="string"||!body.startsWith("fn "))continue;
    const name=/^fn ([A-Za-z0-9_]+)/.exec(body)[1],currentBody=currentMap.get(name)?.body;
    need(typeof currentBody==="string","complete fixture source binding exists "+name);
    const wholeSame=body===currentBody,callInverse=currentBody.replace(/"function":"main3884calls_getw_[0-9]+"/g,'"function":"getw"')===body;
    need(wholeSame||callInverse,"entire fixture source remains whole equal or explicit forwarding inverse "+name);
    fixtureBodies.push({field:key,name,whole_same:wholeSame,whole_forwarder_inverse:callInverse,original:U.identity(body),current:U.identity(currentBody)});
  }
  for(const name of ["history_original_partial_check_node","backward_command"])need(fixtureBodies.find(x=>x.name===name)?.whole_same===true,"two required fixture HIA bodies byte equal "+name);
  need(fixtureBodies.length===4&&fixtureBodies.filter(x=>x.whole_same).length===3,"all four current fixture source strings accounted; only graph selector has forwarding edits");
  need(profile.source_only===true&&profile.public_Tensor_API_executed===false&&profile.current_finite_autograd_execution===false&&contract.actual_current_autograd_executed===false&&contract.full_frontend_qualified===false,"core remains source-only");
  need(contract.application_gate_status==="PENDING_COMPLETE_INSTALLER_REFERENCE_AND_ORIGINAL32_CASE_GATE","complete new installer/reference/application gate remains pending");
  need(files[ns+"/README.md"].includes("its new installer and application gate are pending")&&files[ns+"/README.md"].includes("No current3908 Autograd execution"),"README does not upgrade numerical execution");
  return {schema:"heptatorch.autograd3908-core.finite-source-peer.v1",status:"PASS_FINITE_SOURCE_INTERFACES_ONLY",
    checks:checks.length,complete_checks:checks,
    full_source_file_count:input.complete_source_pins.length,original_current_API:{before:U.identity(d.complete_original_API),after:U.identity(d.complete_current_API)},
    complete_tensor_class_unchanged:true,only_changed_runtime_methods:changed,
    installed_package_files:11,complete_helper_dependencies:9,external_original_dtype_dependency:"required and identity-bound, not replaced by this package",
    actual_published_ordinary3908_load_matches_three_label_derivation:true,
    selected_functions:221,original_ABIs_unchanged:204,complete_unchanged_original_bodies:sameBodies,
    complete_forwarded_original_bodies:forwarded,complete_forwarding_call_sites:callCount,exact_single_call_forwarder_names:wrappers.map(x=>x.name),
    legacy_entry:renamed,complete_prefix_routes:routes,HTORCH03_word_decimal:requestMagic.toString(),
    bound_module_origins:abi.complete_module_origins,
    module_scope:"41 complete published module identities and every selected definition/range are tied to the full plan. Core exports are checked; the full unchanged Owner exports(step,close) separately binds its local step_impl definition. This finite peer does not reread or reparse the 41 whole module bodies, or prove the full transitive HIA graph.",
    fixture_source_rows:fixtureBodies,original_fixture:U.identity(files["PARENT/fixtures.json"]),
    source:profile.source,native_identity_bound_but_not_executed:profile.native,Owner:profile.Owner,
    complete_historical_canonical_route_preserved:true,
    actual_Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,numerical_qualification:false,
    pending:["new installer","new source checker and complete original 32-case gate","actual CPython import gate and actual native/reference execution"]};
}
