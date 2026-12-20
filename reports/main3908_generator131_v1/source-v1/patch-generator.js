function createMain3908Generator131PatchTools(U) {
  function need(ok,why){if(!ok)throw Error(why);}
  function id(raw){return U.identity(raw);}
  function apply(raw,edits){
    let current=raw, rows=[];
    for(const e of edits){
      const n=current.split(e.before).length-1;
      need(e.before.length>0&&n===e.count,"exact source edit "+e.label);
      const positions=[];let at=-1;
      while((at=current.indexOf(e.before,at+1))>=0)positions.push(at);
      const before=current;
      current=current.split(e.before).join(e.after);
      rows.push({...e,positions,whole_before:id(before),whole_after:id(current)});
    }
    let restored=current;
    for(const e of rows.slice().reverse()){
      const pieces=[];let cursor=0,shift=0;
      for(const oldAt of e.positions){
        const at=oldAt+shift;
        need(restored.slice(at,at+e.after.length)===e.after,"coordinate exact reverse");
        pieces.push(restored.slice(cursor,at),e.before);cursor=at+e.after.length;
        shift+=e.after.length-e.before.length;
      }
      pieces.push(restored.slice(cursor));restored=pieces.join("");
      need(JSON.stringify(id(restored))===JSON.stringify(e.whole_before),"whole reverse hash");
    }
    need(restored===raw,"whole original source reverse");
    return {complete_before:raw,complete_after:current,before:id(raw),after:id(current),edits:rows,complete_coordinate_inverse:true};
  }
  function one(before,after,label){return {before,after,count:1,label};}
  function profileEdits(raw){
    const e=[];
    const mapping=[
      ["aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c","b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165","source"],
      ["083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5","29e86f95955720263a44ddb444487bf2b62c7447282fd3e038afd5860ec8f166","native"],
      ["a5cf09f191db4887b4452001e0b72e75fffb2147f2476544cc3be49d8ffa2c85","fc8d423c9a749f6c99349dbd28dd70a402d2365fbf99b110c8325b84bb2a54c9","manifest"],
      ["761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e","410f1890d5108d41ea212162fcee29b29ec084d38c348ed8bcf32e8f6f397196","current HIACGS01"],
      ["0c5176e3aa968631ae592b887c5dc3cf1e8e3f48f73593f076e9d7965ffacfd7","083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89","HIASTKR1 image16"],
      ["aae650e8822ef0b1e74d15108ad1d0f17ec791205ed5a158ec60b709f48f0e16","c7f152c0d10368b6ad891c5af34334ab41f2e83726b635fe931236e2d25f66bb","three-parameter image16"]
    ];
    for(const [a,b,label]of mapping)if(raw.includes(a)){need(raw.split(a).length===2,"single complete original identity");e.push(one(a,b,label));}
    return e;
  }
  function derive(input){
    need(input.schema==="heptatorch.main3908.generator131.patch-input.v1","fixed source input schema");
    const originals=input.complete_original_sources;
    const bridge=input.bridge_identity;
    need(/^[0-9a-f]{64}$/.test(bridge.sha256),"whole bridge identity");
    const ns="tools/current_runtime/main3908_generator131_v1";
    const ledgers={};
    let raw=originals["admission.py"],edits=profileEdits(raw);
    edits.push(one('"""Physical800 source/cold-build admission with explicit parent712 source proof. Pure reads, no native tool invocation."""',
      '"""Current3908 actual cold admission, original712 source proof, and separate probe64 preparation. Pure reads only."""',"explicit independent source scope"));
    edits.push(one("need(args.expected_native_sha256==IMAGE,'fixed actual800 native executable required')",
      "need(args.expected_native_sha256==IMAGE,'fixed actual3908 native executable required')","actual candidate image"));
    const start=raw.indexOf("    # The block above validates"),end=raw.indexOf("    repo=args.repository.resolve(strict=True)",start);
    need(start>0&&end>start,"entire original800 cold/tool block");
    const block=[
      "    # The complete parent712/701 source-only proof above is unchanged.",
      "    bridge_path=args.repository/"+JSON.stringify(ns+"/bridge.py"),
      "    bridge=loaded_module(bridge_path,inputs.bind(bridge_path,"+JSON.stringify(bridge.sha256)+"),",
      "                         'generator3908_complete_actual_bridge')",
      "    current=bridge.admit(args,inputs)",
      "    build=args.build_directory.resolve(strict=True)",
      "    raw=current['build_raw'];receipt=current['build'];image=current['image']",
      "    preparation_raw=current['preparation_raw']",
      "    need(receipt['functions']==receipt['complete_core_bodies_matched']==3908",
      "         and receipt['units_planned']==64 and receipt['source_sha256']==SOURCE",
      "         and receipt['native_sha256']==IMAGE and receipt['manifest_sha256']==MANIFEST,",
      "         'whole actual3908/64 build; no800 or15-object surrogate')",
      ""
    ].join("\n");
    edits.push(one(raw.slice(start,end),block,"replace only original current-cold/tool admission with actual3908 provider and nine-process reader"));
    const oldReturn=raw.slice(raw.indexOf("    return {'status':'ADMITTED_NOT_RUN'"));
    edits.push(one(oldReturn,[
      "    return {'status':'ADMITTED_NOT_RUN','source_sha256':SOURCE,'native_sha256':sha(image),",
      "            'cold_build_sha256':sha(raw),'preparation_sha256':sha(preparation_raw),",
      "            'core_functions':3908,'units':64,'actual_cold_processes':65,",
      "            'complete_actual_candidate_admission':current['candidate_admission'],",
      "            'complete_separate_preparation_readback':current['preparation_readback'],",
      "            'parent712_source_only':{'source_sha256':PARENT_SOURCE,'units':15},",
      "            'all701_complete_source_inverse_exact':True,'original26_package':originals,",
      "            'stack':receipt['stack'],'candidate_package_payload_files':source_package['payload_files']}",
      ""
    ].join("\n"),"return actual full candidate and separate preparation proof"));
    ledgers["admission.py"]=apply(raw,edits);

    raw=originals["processes.py"];edits=[];
    edits.push(one("def __init__(self,directory,build,stack,entry_output,probe_source,images):",
      "def __init__(self,directory,build,stack,entry_output,probe_source,images,probe64_request):","explicit whole prepared probe request"));
    edits.push(one("need(len(self.objects)==15,'full15 actual objects required by original entry qualification')",
      "need(len(self.objects)==64,'full64 actual cold objects required by original entry qualification')\n        need(type(probe64_request) is bytes and probe64_request[:8]==b'HIASTKR1'\n             and struct.unpack_from('<3Q',probe64_request,8)==(64,5,0),\n             'whole independently admitted64-object probe request')\n        self.probe64_request=probe64_request;self.probe_request_replacements=0",
      "original64 objects preserved separately from joint request"));
    const before="        number=len(self.rows);directory=self.directory/f'process-{number:04d}';directory.mkdir()\n        (directory/'input.bin').write_bytes(source)\n";
    const after="        number=len(self.rows);directory=self.directory/f'process-{number:04d}';directory.mkdir()\n        original_source=source\n        if is_probe:\n            need(self.probe_request_replacements==0,'one exact65-to64 probe request replacement')\n            (directory/'original65-request.bin').write_bytes(original_source)\n            source=self.probe64_request\n            self.probe_request_replacements+=1\n        (directory/'input.bin').write_bytes(source)\n";
    edits.push(one(before,after,"only exact complete original65 request maps to complete admitted64 request"));
    edits.push(one("             'current15_object_reordered_link':is_reordered}",
      "             'current15_object_reordered_link':is_reordered,\n             'qualification_probe_request_replaced':is_probe,\n             'original65_request_bytes':len(original_source) if is_probe else None,\n             'original65_request_sha256':sha(original_source) if is_probe else None,\n             'actual_probe_request_objects':64 if is_probe else None}",
      "retain whole original and actual request roles"));
    // The original current15 field names are versioned receipt labels, now explicitly64.
    edits.push({before:"current15",after:"current64",count:2,label:"actual64 object field labels"});
    edits.push(one("        need(self.probe_object is not None and self.probe_image is not None and self.reordered_image is not None,",
      "        need(self.probe_request_replacements==1,'one original separate probe and one64-object request')\n        need(self.probe_object is not None and self.probe_image is not None and self.reordered_image is not None,",
      "single whole-request replacement count"));
    ledgers["processes.py"]=apply(raw,edits);

    raw=originals["run.py"];edits=[];
    const pstart=raw.indexOf("def package(inputs):"),pend=raw.indexOf("\n\ndef tensor_owner(",pstart);
    need(pstart>0&&pend>pstart,"entire original source package function");
    edits.push(one(raw.slice(pstart,pend),[
      "def package(inputs,repository):",
      "    path=repository/"+JSON.stringify(ns+"/bridge.py"),
      "    bridge=loaded_module(path,inputs.bind(path,"+JSON.stringify(bridge.sha256)+"),",
      "                         'generator3908_complete_package_bridge')",
      "    return bridge.verify_package(repository,HERE,inputs)"
    ].join("\n"),"verify entire derived package through fixed parent and whole inverses"));
    for(const [a,b,count,label]of [
      ["functions == 800","functions == 3908",1,"original owner count binding"],
      ["generator800-dispatch","generator3908-dispatch",2,"independent owner profile tags"],
      ["module.bind_profile(SOURCE,IMAGE,800)","module.bind_profile(SOURCE,IMAGE,3908)",1,"current owner profile only"],
      ["current15","current64",2,"actual64 links receipt labels"],
      ["tool_build","preparation",4,"separate preparation input/report role"],
      ["tool-build","preparation",2,"explicit preparation CLI"],
      ["generator800-current-native","generator3908-current-native",1,"new report scope"],
      ["PASS_CURRENT800_GENERATOR131","PASS_CURRENT3908_GENERATOR131",1,"new original131 actual status"]
    ])edits.push({before:a,after:b,count,label});
    edits.push(one("                    inputs.bind(HERE/'probe.hia'),audit.images)",
      "                    inputs.bind(HERE/'probe.hia'),audit.images,\n                    inputs.bind(args.preparation/'probe64.request.bin'))","explicit complete prepared request passed into original ToolAudit"));
    edits.push(one("for name in ('repository','candidate','build-directory','tool-build','stack-build','output'):",
      "for name in ('repository','candidate','build-directory','preparation','stack-build','output','candidate-context'):",
      "candidate context CLI"));
    // The preceding exact group is affected by the earlier tool-build label replacement.
    edits[edits.length-1].before="for name in ('repository','candidate','build-directory','preparation','stack-build','output'):";
    edits.push(one("for key in ('repository','candidate','build_directory','preparation','stack_build','original_package_root'):",
      "for key in ('repository','candidate','build_directory','preparation','stack_build','original_package_root','candidate_context'):",
      "canonical explicit context path"));
    edits.push(one("    args.output=args.output.resolve()\n","    args.output=args.output.resolve()\n    args.qualifier_package=HERE\n","exact package passed to full preparation reader"));
    edits.push(one("report['source_adaptations']=package(inputs)","report['source_adaptations']=package(inputs,args.repository)","complete source verification repository"));
    ledgers["run.py"]=apply(raw,edits);
    return {schema:"heptatorch.main3908.generator131.complete-patch-result.v1",status:"SOURCE_DRAFT_NOT_EXECUTED",
      complete_files:Object.fromEntries(Object.entries(ledgers).map(([name,row])=>[name,row.complete_after])),
      complete_ledgers:ledgers,bridge_identity:bridge,
      original131_case_bodies_unchanged:true,original_separate_probe_compile_retained:true,
      original64_cold_sources_and_objects_not_modified:true,
      original11_compile_and71_event_requirements_retained:true,
      separate_preparation_processes:9,actual_native_executed:false,qualification:"HOLD"};
  }
  return {derive,apply,one};
}