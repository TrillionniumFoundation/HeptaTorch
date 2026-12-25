
return async function reviewPoolRank4ProducerInterfaces(IO,H) {
  const PINS = [{"path":"continuation/main_f32_current86_pool_rank4_v1/apply_source.py","blob_sha":"b900406b0847ab4f51cd2900111c79051903d7d3","bytes":32309,"sha256":"d64f789f789c23dd0e1e46576226f9fa0426d12f77805067d48092953d8e3688"},{"path":"continuation/main_f32_current86_pool_rank4_v1/input.json","blob_sha":"c69aa8b9d53cd3925867ffa8ce5bb47ec3d063f3","bytes":180025,"sha256":"41107169f664e6539db01165aff77f2d1f7842895c85288dad08ec8d22f13fc0"},{"path":"continuation/main_f32_current86_pool_rank4_v1/complete-source-derivation.json","blob_sha":"77f818f592b9b341306f8fab6142a89feebbd525","bytes":134310,"sha256":"4a2e02acc6f5aab5096c52804b155d5a17286cd2acf07fd0cf36e601311fa708"},{"path":"continuation/main_f32_current86_pool_rank4_v1/original-capsule-paths.json","blob_sha":"9876025da53ddda223fedc93b632521e6fa2f9ab","bytes":14795,"sha256":"e4cdbe9276d2a6ab4d030ab9264e2559d1b20b0e79b95fb86f89f0408013a186"},{"path":"continuation/main_f32_current86_conv_parameters_v1/apply_source.py","blob_sha":"627df7bc715cf43a6cfef098e65c0136b440b842","bytes":34773,"sha256":"883f6e957b9ecce418ae666a14af530f491b280eaaf613bc2acc22b661424a35"},{"path":"continuation/main_f32_current86_conv_parameters_v1/input.json","blob_sha":"a18ec8c5267a73e1429869783f2bbb9c76ab1955","bytes":170364,"sha256":"4fb70539cc5242fd172455e9d6e78ae06c293f106717fc61e51280bd17b89808"},{"path":"continuation/main_f32_current86_conv_parameters_v1/complete-source-derivation.json","blob_sha":"0bb4ad2dd7cdbc05b2abda63b0addef6b89de5a2","bytes":140187,"sha256":"bc5930e0eac7d4907b5589aa89c9f4e43ca8722c17eaa0493ba45f331ef23ad6"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/BASE_NAMESPACE.json","blob_sha":"fec2ed69aabb9170322a68326eb3317be5feef3b","bytes":25338,"sha256":"24fde0875fd61043c26f17070a53745dd45de8030fe81c3a219f9226fec78a55"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/COLD_MEASUREMENTS.json","blob_sha":"66f53e75ff4396bd344d85f0e107147575a750c8","bytes":11058,"sha256":"c098652c5ad5d38b5e38b141cbddd9c2c4b7194a96a6b58701118827e5b09260"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/EFFECT_PROOF.json","blob_sha":"f4a5fc4abb674d4fadb24f938b6423cd4cb4e1cf","bytes":95424,"sha256":"baabb5ff75058a831b95a1a78c72b98b82186bc56964a1d4b00d1b69983479d2"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/F32_RANK4_SCOPE.json","blob_sha":"26f506eb575132bfd7764a1e6175bca2b29ea2c8","bytes":6628,"sha256":"7875bd898ef0b147747b93e033b5fb14ea9933c97c882875d8ad7bc3de4f4c45"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/HISTORY.json","blob_sha":"c905bd3db4d792906fa4fb0f7577cf2db509c360","bytes":7050,"sha256":"a4b51729183feb4a4482a1028f003c4165fb2019e74244448b3a1bdc4fa1ded4"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/LOCK.json","blob_sha":"c97baa1f40f9a77556816c54069a8c3ada042809","bytes":5044,"sha256":"d67fb13f02ef8d1ab8614e4adfce3bca901fd0e720c82de806439c35a8bf2cc1"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/OBJECT_MEASUREMENTS.json","blob_sha":"17bb49b74c69bb39d5ff62b3a0dbb9c3aa2e74ef","bytes":28090,"sha256":"b2608ae2daf6efba8550972a5b0d431f81fe02549c3e598468f2e937b07f49ed"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/ORIGINAL_TRANSPARENT_CFG_TRANSFORM.py","blob_sha":"2802d523d91ae57dfeaa637c07b039027600ae82","bytes":13804,"sha256":"96292ef9913680ee79c0cb6ccd42d8afdd0fc89ea75a9a3f5a6ce65c978d6985"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/PARENT_LOCK.json","blob_sha":"b39921508cca3703914a946c03c1b004ffca9d11","bytes":6545,"sha256":"96e986d725ff2ed42a1d3e39d9835c44bedfaef0848e684bb9e1a6a114af1f9d"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/PATCH.json","blob_sha":"81834da8e3bbfc0e569cfa258a8b00bf5ee37a4b","bytes":1530,"sha256":"5b5902595e2370a58ec37eaac3a7f21f70fcf04bd07ea57e6d7c938e96f9693b"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/PROOF_INPUTS.json","blob_sha":"63760f02aacaa80b57b416770cff6d98a7db42c3","bytes":971,"sha256":"29ec1bf0eed581e18e472452659ab4c74a1f1dd383bed96ac4ec266e1878a6e5"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/PROVENANCE.json","blob_sha":"46623e8ea8cc26f1b7ecc3c7f901851755300192","bytes":2609,"sha256":"2eb3573e92757cd98d391dfc1c90dd5dddfedeae34fadeaead463caefe456a21"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/README.md","blob_sha":"d3645b96a7be4376600ead9062cab6c0cbd79f8f","bytes":5617,"sha256":"c51e0449025a6a838803b67c47ae91c7487b8af6ff886d4abf303bd40a23fbda"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/REBUILD_TEMPLATE.py","blob_sha":"286dc076a71c00c52f89c7186cf03d7496884667","bytes":17537,"sha256":"bbcacedf0aef2a17cb67f3e7f49c00376382be726bd4a8ef69752e96849517c7"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/REBUILD_WHOLE_INVERSE.json","blob_sha":"33a3a8a2a983be4cb38e3a54a3f9284e948fe625","bytes":13023,"sha256":"a20a8084742a39bf1c111b7b69f9b38420566e4d886032fbb414eb013ec5b352"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/ROOT_INDEPENDENT_REVIEW.json","blob_sha":"a3d0f2fbb6950d55f139edf3f4999b7840ae7cdd","bytes":1781,"sha256":"521dacddf1d05da818c0245fd1997f6781a21de2ad48040f5e7df037ee8a0fdc"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/SOURCE_INDEX.json","blob_sha":"4fb9bdf1da96552226021e0c6c53a1bdcbfe0bfe","bytes":80696,"sha256":"e7c7b1f15db334b86fd0eb047838bc71c62ac5a7db36f53ee3e54a9413b33a20"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/TEN_PARENT_LOCK.json","blob_sha":"58e5f118c4d340fab190f46bff1a304b08270cca","bytes":12116,"sha256":"b0dde266445df934baa6b367b30a7fec70112b15c3f1ea2b7a930f382f4610b0"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/TRANSFORM.py","blob_sha":"30846975eb01ba0dd7051258082949f851bf0ecd","bytes":16843,"sha256":"09fb56ee9c57bc4804f5be453b7d00dfe47758e80e43499e471ea78231d23c53"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/TRANSFORM_WHOLE_INVERSE.json","blob_sha":"cf15b2bcbccaeb35d66e0baeecd27b6a76452ed8","bytes":36176,"sha256":"286dc63666b7496d95925071eaa1967491c4112ef97af65fde3085d8f8b1a217"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/functions/after/pool2d.hepta","blob_sha":"578dfeea9d8783c52df409c618712517a30cc943","bytes":13510,"sha256":"614a412b4b0d9af78e2c28430609d209a79bae4e467e47ed6ee72a4404f833f9"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/functions/before/pool2d.hepta","blob_sha":"ef2a28ceef076fc09e249620df507e6c4afb1231","bytes":14937,"sha256":"1d83fc8ea4e4fcb8a497a21bc0b714c4cadce2dd4c8d4648316ffc7804061a97"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/manifest.after.json","blob_sha":"1e0badbd9574d75d6a3ca60d4facbdd02aff450f","bytes":12460,"sha256":"670ae68b9467b9429201674c738135afb651194f3dec9a2791b2a77f8f66eb0f"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/patches/manifest.before.json","blob_sha":"07c0259b6fb4f7208816902a317260a030ec15c0","bytes":12422,"sha256":"6a582d84c041b6e99d2b6206d398b0605ac5951579e93da3dc2c5bfca26d954c"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/rebuild.py","blob_sha":"f18372c22eee01dcb4c42c8a29c52203559eabda","bytes":18271,"sha256":"f9a54a79bc523b008a2159b2fb1603e20fe54d03dfa264f75a4dea4697b87300"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/scope/softmin_protocol_previous_command.hepta","blob_sha":"f8817049c30449b0015c2be271f9cb9e7185fdf4","bytes":42479,"sha256":"0fcbf95188e594a34f95aa12e5c5688b21e06e57975c5b2bae3040191f4fe11b"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/scope/tensor_dtype.hepta","blob_sha":"ae36ea936c5c69d8367a2f14eefeeabef4814255","bytes":306,"sha256":"b96d8562f1423ef873cc8f94a9a876ef3351bca1416a16e1a50affc03cd70012"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/scope/valid.hepta","blob_sha":"dea3348b9a7d9fb73637dacbbdc25ae5b16b82ce","bytes":913,"sha256":"d25c91444200d2e713d4b206137ff67bac1b028991d6b818d4966a157ebe2151"},{"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/scope/valid_f32.hepta","blob_sha":"737f43c3e7becc6f6bcff92755d3f59cc5f52d10","bytes":648,"sha256":"717927aa8a92d458f5f16a88f83bc59a91c52f452adc68f08aeb2798f7258bbd"},{"path":"continuation/main_f32_current86_conv_parameters_v1/after/manifest.json","blob_sha":"c4d7e2a9123ecb7eda6de65d04138ea4894a8ec0","bytes":12520,"sha256":"75dd38fcde96c29ccdf70de0982a1ccc26fac4bcf962586ba2e273fd33e06e20"},{"path":"continuation/main_f32_current86_conv_parameters_v1/after/units/scan3920v1_19.hepta","blob_sha":"0080439351fa2060bfc449825e187fba9076d61a","bytes":409876,"sha256":"38c53a1b896834f6736ecb3038b5be352b1d59583facf69f041862ec0ede7ed1"},{"path":"continuation/main_f32_current86_pool_rank4_v1/after/manifest.json","blob_sha":"43731d9b769a0ae631d7c21348fa7ab63af4b713","bytes":12531,"sha256":"753c4376e42f5e9bcce3997477c34beced589d7bfe93355d1e72d1037165989d"},{"path":"continuation/main_f32_current86_pool_rank4_v1/after/units/scan3920v1_19.hepta","blob_sha":"313d7788cf466e698077b4c7aa54f1983c5856d4","bytes":408449,"sha256":"19aa0f3ba926ec46a6a5cc295a02e505f763adfd74f7812e456419eae3c78e81"},{"path":"continuation/main_f32_current86_remaining_cfg_v1/apply_source.py","blob_sha":"eabcb25c676c03535db91400e45ac8ea2a32974b","bytes":26626,"sha256":"1244168f052cc2ddb675bfabebb748d73614a2d215eacc897c2723333cda213c"},{"path":"continuation/main_f32_current86_conv_pair_v1/apply_source.py","blob_sha":"9dea68c5feca74221d97c73ff7fb2b1a7965de8f","bytes":33106,"sha256":"5dce70cbdb64ce0af56028d17129611a8c2abda543e902a6201a3ef387a5dd39"},{"path":"continuation/main_f32_current86_fourteen_forward_v1/apply_source.py","blob_sha":"29bc75d0b02361b19c1da62e22ecd16caa1441f4","bytes":25726,"sha256":"892d9866529c30c0b5b17e0ab3ca28d0bc595410f6993ed8bf071cbec88ab7f3"},{"path":"continuation/main_f32_current86_adamw_v1/apply_source.py","blob_sha":"3cc772816e5d6bdc13f97868ebba5372498ad0d0","bytes":27015,"sha256":"83ab301ae8ab7ddcc78ad9392a81b915dd99f09f7f8fca9d9d6431a113e3d8c9"},{"path":"continuation/main_f32_current86_client_union_v1/apply_client.py","blob_sha":"fa708a57ff52e7897d77f76e3021e5c0c3068055","bytes":19404,"sha256":"7f0b3156ed3a7a4fbfe2fde67fadebb90ab761c0e7f5859ddb7372154883a0dd"}];
  const checks=[], facts=[], raws={};
  const yes=(condition,label)=>{if(!condition)throw Error("Pool limited peer: "+label);checks.push(label);};
  const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
  const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  const count=(s,x)=>x?s.split(x).length-1:0;
  const identity=raw=>H.identity(raw);
  const three=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  for(const pin of PINS) {
    const got=await IO.read(pin), raw=typeof got==="string"?got:got.raw;
    yes(typeof raw==="string","complete UTF8 read "+pin.path);
    yes(same(identity(raw),three(pin)),"complete three identities "+pin.path);
    raws[pin.path]=raw;facts.push(pin);
  }
  const base="continuation/main_f32_current86_pool_rank4_v1/";
  const parentBase="continuation/main_f32_current86_conv_parameters_v1/";
  const raw=raws[base+"apply_source.py"], I=JSON.parse(raws[base+"input.json"]);
  const D=JSON.parse(raws[base+"complete-source-derivation.json"]);
  const CP=JSON.parse(raws[base+"original-capsule-paths.json"]);
  const prior=raws[parentBase+"apply_source.py"], PI=JSON.parse(raws[parentBase+"input.json"]);
  const PD=JSON.parse(raws[parentBase+"complete-source-derivation.json"]);
  const capsule=D.original_capsule.prefix, cr=n=>raws[capsule+n], cj=n=>JSON.parse(cr(n));
  const E=cj("SOURCE_INDEX.json"), V=E.variants["legacy-pool-rank4"];
  const effect=cj("EFFECT_PROOF.json"), scope=cj("F32_RANK4_SCOPE.json");
  const G=cr("TRANSFORM.py"), J=cr("rebuild.py");
  const pinByPath=Object.fromEntries(PINS.map(p=>[p.path,p]));
  const funcs=s=>{
    const names=[...s.matchAll(/^def (\w+)\(/gm)], result={};
    for(let k=0;k<names.length;k++){let end=k+1<names.length?names[k+1].index:s.length;
      if(k+1===names.length){const x=s.indexOf("\nif __name__",names[k].index);if(x>=0)end=x;}
      yes(!result[names[k][1]],"unique Python definition "+names[k][1]);
      result[names[k][1]]=s.slice(names[k].index,end).trimEnd()+"\n";
    }return result;
  };
  const F=funcs(raw), PF=funcs(prior), GF=funcs(G), JF=funcs(J);
  const signature=(f,n)=>{
    const m=f[n].match(new RegExp("^def "+n+"\\(([\\s\\S]*?)\\):"));
    yes(!!m,"complete Python signature "+n);return m[1].split(",").map(x=>x.trim()).filter(Boolean);
  };
  const contains=(s,text,label)=>yes(s.includes(text),label);
  const tuple=(s,text,label)=>yes(count(s,text)===1,label);
  const params6=["root","P","R","parameters_binding","I","input_fact"];
  const outputs8=["recovery_output","source_output","client_output","adamw_output","fourteen_output","conv_output","remaining_output","parameters_output"];
  for(const n of ["run_source","read_source","calculate"])yes(same(signature(F,n),[...params6,...outputs8,"output"]),"complete15 positional contract "+n);
  yes(same(signature(F,"construct"),[...params6.filter(n=>n!=="input_fact"),...outputs8]),"construct13 derived arguments");
  yes(signature(PF,"read_source").length===14,"parent complete14 read_source arguments");
  yes(same(signature(F,"bind"),["repository","input_path","input_sha256"]),"three-position bind API");
  contains(F.bind,"return root, P, R, parameters_binding, I, input_fact","six-slot return shape");
  contains(F.bind,'parameters_binding = P.bind(root, root / PARENT_INPUT["path"], PARENT_INPUT["sha256"])',"actual fixed parent bind");
  contains(F.bind,'for pin in I["files"]:\n        R.complete(R.relative(root, pin["path"]), pin)',"actual whole runtime bind loop");
  const expectedRead="parent = P.read_source(*parameters_binding, recovery_output, source_output,\n                           client_output, adamw_output, fourteen_output, conv_output,\n                           remaining_output, parameters_output)";
  tuple(F.construct,expectedRead,"one exact complete parent14 read before projection");
  yes(F.construct.indexOf(expectedRead)<F.construct.indexOf('D = R.decode'),"parent read precedes candidate derivation/materialization");
  contains(F.construct,'"PASS_COMPLETE_STOPPED_CONV_PARAMETERS_PUBLIC_SOURCE_READBACK"',"real parent read status");
  contains(PF.read_source,'"PASS_COMPLETE_STOPPED_CONV_PARAMETERS_PUBLIC_SOURCE_READBACK"',"parent produces exact status");
  contains(F.construct,'parent["report"]["value"]["source_runtime"]',"parent full report value source identity");
  contains(F.construct,'parent["report"]["value"]["whole_client14"]',"parent full report value client identity");
  contains(PF.read_source,'"report": {"fact": fact, "value": value}',"parent report fact/value shape");
  const chainPaths=[
    "continuation/main_f32_current86_remaining_cfg_v1/apply_source.py",
    "continuation/main_f32_current86_conv_pair_v1/apply_source.py",
    "continuation/main_f32_current86_fourteen_forward_v1/apply_source.py",
    "continuation/main_f32_current86_adamw_v1/apply_source.py",
    "continuation/main_f32_current86_client_union_v1/apply_client.py"
  ];
  const CH=chainPaths.map(p=>funcs(raws[p]));
  contains(PF.bind,"return root, P, R, remaining_binding, I, input_fact","parameters binding slot3 is remaining binding");
  contains(CH[0].bind,"return root, P, R, conv_binding, I, input_fact","remaining slot3 is Conv binding");
  contains(CH[1].bind,"return root, F, R, fourteen_binding, I, input_fact","Conv slot3 is fourteen binding");
  contains(CH[2].bind,"return root, A, R, adamw_binding, I, input_fact","fourteen slot1 is AdamW module and slot3 its binding");
  contains(CH[3].bind,"return root, C, R, client_binding, I, input_fact","AdamW slot1 is client module");
  contains(F.construct,"A = parameters_binding[3][3][3][1]","actual AdamW helper selection");
  contains(F.calculate,"C = parameters_binding[3][3][3][3][1]","actual complete-client helper selection");
  const aSignatures={fixed:["root","R","pin","facts"],module:["raw","path","name"],whole_tree:["R","base","expected"],replace_whole:["raw","before","after","message"],check_sources:["B","R","base","expected"]};
  for(const[n,args]of Object.entries(aSignatures))yes(same(signature(CH[3],n),args),"unchanged AdamW helper argument contract "+n);
  yes(same(signature(CH[4],"import_complete_client"),["R","output","expected"]),"original full private-import argument contract");
  contains(CH[3].check_sources,"return raw, units, summary, external","actual check_sources four-slot return");
  contains(F.verify_hia,"old_raw, old_units, old_summary, old_external = old_state","current source check consumes four slots");
  contains(F.calculate,'prior = A.check_sources(B, R, parameters_output / "source82", before)',"real original builder on physical parent tree");
  contains(F.calculate,'candidate = A.check_sources(B, R, output / "source82", after)',"real original builder on physical candidate tree");
  contains(F.calculate,'imports = C.import_complete_client(R, output, D["client14"])',"real complete14 private import call");
  contains(F.calculate,'R.same(imports, parent["report"]["value"]["actual_python_source_import"])',"entire import fact equality to parent");
  contains(CH[4].import_complete_client,"finally:\n        for name in list(sys.modules):","original private import cleanup remains callable");

  const schema=raw.match(/^SCHEMA = "([^"]+)"/m)[1], profile=raw.match(/^PROFILE = "([^"]+)"/m)[1];
  yes(I.schema===schema&&I.profile===profile&&D.profile===profile,"actual schema/profile constants and input/derivation agree");
  for(const k of ["parent_program","parent_input"])yes(same(I[k],D[k]),"I/D fixed parent "+k);
  yes(same(I.program,pinByPath[base+"apply_source.py"]),"input actual self pin");
  yes(same(I.derivation,pinByPath[base+"complete-source-derivation.json"]),"input complete derivation pin");
  yes(same(D.parent_program,pinByPath[parentBase+"apply_source.py"])&&same(D.parent_input,pinByPath[parentBase+"input.json"]),"complete fixed parent three identities");
  yes(same(D.parent_derivation,pinByPath[parentBase+"complete-source-derivation.json"]),"complete parent derivation identity");
  const fileMap=Object.fromEntries(I.files.map(p=>[p.path,p])), parentMap=Object.fromEntries(PI.files.map(p=>[p.path,p]));
  yes(I.files.length===533&&Object.keys(fileMap).length===533&&I.file_count===533,"533 unique runtime declarations");
  yes(I.files.filter(p=>p.path.endsWith(".py")).length===69&&I.python_files===69,"69 actual Python descriptors");
  yes(I.files.reduce((n,p)=>n+p.bytes,0)===79135820&&I.full_file_bytes===79135820,"79135820 exact declared bytes");
  yes(PI.files.length===499&&Object.keys(parentMap).length===499,"499 exact parent descriptors");
  for(const p of PI.files)yes(same(fileMap[p.path],p),"unchanged parent runtime pin "+p.path);
  const additions=I.files.filter(p=>!parentMap[p.path]);
  const expectedNew=[D.parent_input,I.program,I.derivation,...D.after_files.map(r=>r.pin),...Object.values(D.original_capsule.files)];
  yes(additions.length===34&&expectedNew.length===34,"34 explicit additive runtime inputs");
  yes(same(Object.fromEntries(additions.map(p=>[p.path,p])),Object.fromEntries(expectedNew.map(p=>[p.path,p]))),"exact parent-plus34 runtime set");
  for(const p of PINS.filter(p=>p.path!==base+"input.json"&&p.path!==base+"original-capsule-paths.json"))yes(same(fileMap[p.path],p),"selected complete input appears with exact identity "+p.path);
  yes(same(I.original14_limits,D.original14_limits)&&same(D.original14_limits,PI.original14_limits)&&same(D.original14_limits,E.limits),"same complete original14 limit values");
  yes(Object.keys(E.limits).length===14&&E.limits.objects===64&&E.limits.image_bytes===16777216&&E.limits.stack_reserve_bytes===4096,"original cardinalities/caps retained");
  for(const k of ["actual_CPython_executed","actual_compile_executed","actual_native_executed","qualification_transferred"])yes(I[k]===false,"input no execution claim "+k);
  for(const [ik,dk]of [["source_runtime","after_runtime"],["source_counts","after_counts"],["source82","source82_after"],["client14","client14"]])yes(same(I[ik],D[dk]),"entire I/D output binding "+ik);
  yes(same(D.source82_before,PD.source82_after)&&same(D.client14,PD.client14)&&same(D.before_runtime,PD.after_runtime),"whole predecessor82/14/runtime identity maps preserved");
  yes(Object.keys(D.source82_before).length===82&&Object.keys(D.source82_after).length===82&&Object.keys(D.client14).length===14,"separate82 source and14 client maps");
  yes(same(Object.keys(D.source82_before).sort(),Object.keys(D.source82_after).sort()),"source path set unchanged");
  const changed=Object.keys(D.source82_before).filter(p=>!same(D.source82_before[p],D.source82_after[p])).sort();
  yes(same(changed,D.changed_source_paths.slice().sort())&&changed.length===3&&D.unchanged_source_count===79,"only runtime/manifest/unit19 descriptor changes");
  yes(D.client14&&Object.values(D.client14).reduce((n,p)=>n+p.bytes,0)===344707,"entire unchanged14 client byte census");
  yes(same(D.before_counts,{functions:4396,blocks:44803,instructions:208973,units:64,external_calls:24242}),"actual fixed MODE/POST parent declared census");
  yes(same(D.after_counts,{functions:4396,blocks:44792,instructions:208963,units:64,external_calls:24239}),"candidate exact declared census");
  yes(same(D.source_deltas,{bytes:-1427,blocks:-11,instructions:-10,functions:0,units:0,external_calls:-3}),"all declared local deltas");
  yes(D.after_runtime.bytes===D.before_runtime.bytes-1427&&D.after_runtime.bytes===15383901,"aggregate byte delta is explicit without whole aggregate reread");

  const capsuleFiles=Object.values(D.original_capsule.files);
  yes(capsuleFiles.length===29&&capsuleFiles.reduce((n,p)=>n+p.bytes,0)===503826,"all29 full original capsule selected");
  yes(CP.files===29&&CP.bytes===503826&&same(CP.rows.map(r=>r.pin),capsuleFiles),"complete capsule publication path list");
  const lock=cj("LOCK.json");
  yes(Object.keys(lock.files).length===28&&lock.behavior_qualified===false,"28 locked members plus original LOCK");
  for(const[rel,p]of Object.entries(lock.files)){const full=D.original_capsule.files[capsule+rel];yes(full&&full.bytes===p.bytes&&full.sha256===p.sha256,"capsule LOCK member whole identity "+rel);}
  for(const k of ["index","transform","rebuild","original_transform","rebuild_template"])yes(same(D.original_capsule[k],fileMap[D.original_capsule[k].path]),"fixed capsule executable/index in runtime "+k);
  yes(Object.keys(E.variants).length===1&&Object.keys(V.changed).join(",")==="pool2d"&&V.functions===4375&&V.external_calls===24007&&V.behavior_qualified===false,"historical capsule remains distinct4375/24007 domain");
  const ti=cj("TRANSFORM_WHOLE_INVERSE.json");
  yes(ti.whole_before===cr("ORIGINAL_TRANSPARENT_CFG_TRANSFORM.py")&&ti.whole_after===G,"transform complete inverse endpoint bytes");
  let restored=G;yes(count(restored,ti.exact_call_after)===1,"transform unique specialized call");restored=restored.replace(ti.exact_call_after,ti.exact_call_before);
  yes(count(restored,ti.appended_scope_function+"def apply(before,spec):")===1,"transform unique appended prefix proof");restored=restored.replace(ti.appended_scope_function+"def apply(before,spec):","def apply(before,spec):");
  yes(restored===ti.whole_before,"entire transform exact inverse");
  let forward=ti.whole_before.replace(ti.exact_call_before,ti.exact_call_after).replace("def apply(before,spec):",ti.appended_scope_function+"def apply(before,spec):");
  yes(forward===G,"entire transform exact forward");
  const ri=cj("REBUILD_WHOLE_INVERSE.json"), rt=cr("REBUILD_TEMPLATE.py");
  const two=p=>({bytes:p.bytes,sha256:p.sha256});
  yes(same(two(identity(rt)),ri.before)&&same(two(identity(J)),ri.after)&&ri.edits.length===10,"rebuild10 complete endpoint identities");
  let rw=rt;
  for(let k=0;k<ri.edits.length;k++){const e=ri.edits[k];yes(count(rw,e.before)===1,"rebuild unique forward "+k);rw=rw.replace(e.before,e.after);}
  yes(rw===J,"whole original rebuild forward");
  for(let k=ri.edits.length-1;k>=0;k--){const e=ri.edits[k];yes(count(rw,e.after)===1,"rebuild unique inverse "+k);rw=rw.replace(e.after,e.before);}
  yes(rw===rt,"whole original rebuild inverse");
  const usedJ=[...new Set([...raw.matchAll(/\bJ\.([A-Za-z_]\w*)\s*\(/g)].map(m=>m[1]))].sort();
  yes(same(usedJ,["enc","get","pin","verify_history"]),"only pure original codec/file/history functions from historical rebuild");
  yes(!/\bJ\.(parent|prepare_variant|cold|main|run)\s*\(/.test(raw),"no hardcoded4375 builder/parent/cold entry called");
  contains(J,'if __name__=="__main__":main()',"historical main is guarded");
  contains(F.read_capsule,'"fixed_historical_Pool_rank4_reader"',"historical rebuild loaded under non-main name");
  contains(F.module,"value = types.ModuleType(name)","explicit module name controls main guard");
  contains(JF.enc,'sort_keys=True,indent=2,allow_nan=False',"original deterministic proof codec");
  contains(F.project_pool,'J.enc(proof) == raws[V["effect"]["path"]]','full original tuple-safe proof byte equality');
  contains(F.project_pool,'R.same(R.decode(J.enc(proof)), R.decode(raws[V["effect"]["path"]]))','decoded full proof equality without tuple/list mismatch');
  contains(F.project_pool,'G.apply(before, dict(name=TARGET, gate="b14", tensor_parameters=["v2"]))',"actual original transform call on complete current function");
  contains(F.verify_hia,"G.typed(old_blocks)","actual original typed before");
  contains(F.verify_hia,"G.typed(new_blocks)","actual original typed after");
  contains(F.verify_hia,'G.pool_rank4_prefix_proof(old["definitions"][TARGET], old_blocks, entry, "b14")',"actual original arbitrary rank4 prefix proof");
  contains(F.verify_typed,"set(sig[2]).issubset(set(signature[2]))","complete caller/callee effect subset retained");
  contains(F.verify_hia,'J.verify_history(root / item["prefix"], V)',"real original history checker called");
  const hist=cj("HISTORY.json"), historicalReview=cj("ROOT_INDEPENDENT_REVIEW.json");
  yes(hist.records.length===8&&hist.records.filter(r=>r.exit_code!==0).length===1,"original8 history records include1 failure");
  for(const [n,r]of hist.records.entries()){
    yes(r.complete&&r.durable&&r.terminal&&!r.truncated,"original full historical record flags "+n);
    yes(same(Object.keys(r.original_streams).sort(),["stderr","stdout"]),"historical stdout/stderr roster "+n);
    for(const [stream,p]of Object.entries(r.original_streams))yes(Number.isInteger(p.bytes)&&p.bytes>=0&&/^[a-f0-9]{64}$/.test(p.sha256),"historical declared stream pin "+n+"/"+stream);
  }
  yes(hist.no_original_failure_erased&&hist.original_complete_control_and_logs_preserved_privately&&!hist.behavior_qualified,"historical failures retained without current promotion");
  yes(hist.rejected_options.length===2&&hist.rejected_options.every(r=>r.not_reused_by_this_candidate),"both original rejected options preserved");
  yes(historicalReview.status==="PASS_ROOT_LEGACY_POOL_COMPLETE_SOURCE_INVERSE_AND_COLD65_REVIEW"&&!historicalReview.behavior_qualified,"historical standalone review retained distinctly");

  function parseUnit(text) {
    const sig={},defs={},imports=[];
    const re=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (external\(\)|entry\((\w+)\))\n/gm;
    for(const m of text.matchAll(re)){
      const n=m[1],args=m[2]?m[2].split(",").map(z=>z.split(":")[1]):[],ret=m[3]?m[3].split(","):[],eff=m[4]?m[4].split(",").sort():[];
      yes(!sig[n],"unit unique signature "+n);sig[n]={arguments:args,returns:ret,effects:eff,header:m[0]};
      if(m[5]==="external()")imports.push(n);
      else {const end=text.indexOf("\nend\n",m.index);yes(end>=0,"whole unit definition end "+n);defs[n]=text.slice(m.index,end+5);}
    }
    const ex=text.match(/^exports\((.*)\)$/m);yes(!!ex,"whole unit exports header");
    return{signatures:sig,definitions:defs,imports,exports:ex[1].split(",")};
  }
  const up=D.parent_after_files.find(r=>r.source_path===D.changed_function.source_path).pin;
  const un=D.after_files.find(r=>r.source_path===D.changed_function.source_path).pin;
  const beforeUnit=raws[up.path],afterUnit=raws[un.path];
  const before=cr("functions/before/pool2d.hepta"),after=cr("functions/after/pool2d.hepta");
  yes(count(beforeUnit,before)===1&&count(afterUnit,after)===1,"unique complete Pool endpoint in both whole units");
  yes(beforeUnit.replace(before,after)===afterUnit&&afterUnit.replace(after,before)===beforeUnit,"entire unit19 exact forward and inverse");
  const U=parseUnit(beforeUnit),N=parseUnit(afterUnit);
  yes(same(Object.keys(U.definitions),Object.keys(N.definitions))&&Object.keys(U.definitions).length===105,"all105 unit definitions and order preserved");
  yes(same(U.signatures,N.signatures)&&Object.keys(U.signatures).length===217&&U.imports.length===112,"all217 whole unit signatures and112 imports unchanged");
  yes(same(U.imports,N.imports)&&same(U.exports,N.exports),"whole unit import/export lists retained");
  for(const[name,body]of Object.entries(U.definitions))yes(name==="pool2d"?body===before&&N.definitions[name]===after:body===N.definitions[name],"whole unit definition binding "+name);
  yes(same(identity(before),D.changed_function.before)&&same(identity(after),D.changed_function.after),"actual complete Pool endpoint three identities");
  const localCounts=t=>({functions:[...t.matchAll(/^fn \w+\([^\n]* entry\(/gm)].length,signatures:[...t.matchAll(/^fn /gm)].length,imports:[...t.matchAll(/^fn [^\n]* external\(\)$/gm)].length,blocks:[...t.matchAll(/^block /gm)].length,instructions:[...t.matchAll(/^  \w+:\w+ = /gm)].length,source_bytes:identity(t).bytes});
  yes(same(localCounts(beforeUnit),D.local_unit_delta.before_counts)&&same(localCounts(afterUnit),D.local_unit_delta.after_counts),"independent complete unit census matches both declared counts");
  const oldManifest=JSON.parse(raws[D.parent_after_files.find(r=>r.source_path.endsWith("/manifest.json")).pin.path]);
  const newManifest=JSON.parse(raws[D.after_files.find(r=>r.source_path.endsWith("/manifest.json")).pin.path]);
  const expectedManifest=JSON.parse(JSON.stringify(oldManifest));
  expectedManifest.name+=D.manifest_name_suffix;
  for(const k of ["functions","blocks","instructions"])expectedManifest.runtime[k]=D.after_counts[k];
  expectedManifest.runtime.sha256=D.after_runtime.sha256;
  for(const u of expectedManifest.units)u.sha256=D.source82_after["tools/current_runtime/source/"+u.path].sha256;
  yes(same(expectedManifest,newManifest),"whole manifest exact declared forward derivation");
  const reversedManifest=JSON.parse(JSON.stringify(newManifest));
  reversedManifest.name=reversedManifest.name.slice(0,-D.manifest_name_suffix.length);
  for(const k of ["functions","blocks","instructions"])reversedManifest.runtime[k]=D.before_counts[k];
  reversedManifest.runtime.sha256=D.before_runtime.sha256;
  for(const u of reversedManifest.units)u.sha256=D.source82_before["tools/current_runtime/source/"+u.path].sha256;
  yes(same(reversedManifest,oldManifest),"whole manifest exact inverse");
  yes(oldManifest.units.length===64&&newManifest.units.length===64,"same64 full manifest units");
  for(let k=0;k<64;k++){
    const a=oldManifest.units[k],b=newManifest.units[k];
    yes(a.name===b.name&&a.path===b.path,"manifest ordered unit membership "+k);
    yes(b.sha256===D.source82_after["tools/current_runtime/source/"+b.path].sha256,"manifest complete source mapping "+b.name);
    if(a.name!=="scan3920v1_19")yes(same(a,b),"unchanged entire manifest descriptor "+a.name);
  }

  function parseBody(s) {
    const lines=s.split(/(?<=\n)/),head=lines.shift(),last=lines.pop();
    yes(last==="end\n","complete HIA function end");
    const hm=head.match(/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)\n$/);yes(!!hm,"complete HIA function header");
    const blocks={};let current=null;
    for(const line of lines){let m=line.match(/^block (\w+)\(([^)]*)\)\n$/);if(m){yes(!blocks[m[1]],"unique HIA block "+m[1]);current={header:line,params:m[2]?m[2].split(",").map(x=>x.split(":")):[],lines:[]};blocks[m[1]]=current;}else{yes(current&&line.startsWith("  "),"whole HIA operation in block");current.lines.push(line);}}
    return{head,entry:hm[5],blocks};
  }
  const edge=t=>{const m=t.match(/^(\w+)\(([^()]*)\)$/);yes(!!m,"complete branch edge");return{edge:m[1],args:m[2]?m[2].split(","):[]};};
  const term=t=>{t=t.trim();if(t.startsWith("jump "))return edge(t.slice(5));let m=t.match(/^ret\((\w+)\)$/);if(m)return{return:m[1]};m=t.match(/^branch (\w+) (\w+\([^()]*\)) (\w+\([^()]*\))$/);yes(!!m,"complete branch terminator");return{condition:m[1],true:edge(m[2]),false:edge(m[3])};};
  const op=t=>{let m=t.match(/^  (\w+):(\w+) = (\S+)\(([^()]*)\)(?: (\{.*\}))?\n$/);yes(!!m,"complete typed operation");return{name:m[1],type:m[2],opcode:m[3],args:m[4]?m[4].split(","):[],annotation:m[5]??null};};
  const edges=t=>"edge"in t?[t]:"return"in t?[]:[...edges(t.true),...edges(t.false)];
  const old=parseBody(before),next=parseBody(after);
  yes(old.head===next.head&&old.entry===next.entry&&old.entry==="b0","complete Pool ABI/entry unchanged");
  function typed(body,label) {
    const global={},envs={},calls=[];
    for(const[n,b]of Object.entries(body.blocks)){
      const env={};for(const[v,t]of b.params){yes(!global[v]&&!env[v],label+" unique SSA block parameter "+v);global[v]=t;env[v]=t;}
      for(const line of b.lines.slice(0,-1)){
        const o=op(line);yes(!global[o.name]&&!env[o.name],label+" unique SSA result "+o.name);
        yes(o.args.every(a=>Object.hasOwn(env,a)),label+" all arguments defined "+o.name);
        if(o.opcode==="const"){yes(o.type==="u64"&&o.args.length===0&&same(Object.keys(JSON.parse(o.annotation)),["value"]),label+" constant typing "+o.name);}
        else if(o.opcode==="call"){
          const a=JSON.parse(o.annotation),s=U.signatures[a.function];
          yes(s&&same(Object.keys(a),["function"]),label+" actual complete call target "+o.name);
          yes(same(o.args.map(a=>env[a]),s.arguments)&&same([o.type],s.returns)&&s.effects.every(x=>U.signatures.pool2d.effects.includes(x)),label+" call arguments/result/effect "+o.name);
          calls.push({block:n,target:a.function,arguments:o.args.map(a=>env[a]),returns:o.type});
        }else if(o.opcode.startsWith("compare."))yes(o.type==="bool"&&o.args.length===2&&o.args.every(a=>env[a]==="u64"),label+" comparison typing "+o.name);
        else if(o.opcode.startsWith("bool."))yes(o.type==="bool"&&o.args.length===2&&o.args.every(a=>env[a]==="bool"),label+" boolean typing "+o.name);
        else yes((o.opcode.startsWith("int.")||o.opcode.startsWith("bit."))&&o.type==="u64"&&o.args.length===2&&o.args.every(a=>env[a]==="u64"),label+" integer typing "+o.name);
        env[o.name]=o.type;global[o.name]=o.type;
      }
      const tr=term(b.lines.at(-1));
      if("condition"in tr)yes(env[tr.condition]==="bool",label+" branch bool "+n);
      if("return"in tr)yes(env[tr.return]==="u64",label+" return ABI "+n);
      for(const e of edges(tr)){const dest=body.blocks[e.edge];yes(dest&&e.args.length===dest.params.length,label+" exact block argument count "+n+"/"+e.edge);yes(e.args.every((a,i)=>env[a]===dest.params[i][1]),label+" block parameter types "+n+"/"+e.edge);}
      envs[n]=env;
    }return{envs,calls};
  }
  const oldTyped=typed(old,"before"),newTyped=typed(next,"after");
  function dominators(body){
    const ns=Object.keys(body.blocks),pred=Object.fromEntries(ns.map(n=>[n,[]])),seen=new Set(),todo=[body.entry];
    while(todo.length){const n=todo.pop();if(seen.has(n))continue;seen.add(n);todo.push(...edges(term(body.blocks[n].lines.at(-1))).map(e=>e.edge));}
    yes(seen.size===ns.length,"all complete function blocks reachable");
    for(const[n,b]of Object.entries(body.blocks))for(const e of edges(term(b.lines.at(-1))))pred[e.edge].push(n);
    const dom=Object.fromEntries(ns.map(n=>[n,new Set(n===body.entry?[n]:ns)]));let changed=true;
    while(changed){changed=false;for(const n of ns){if(n===body.entry)continue;yes(pred[n].length>0,"non-entry block predecessor "+n);const set=new Set([n,...[...dom[pred[n][0]]].filter(v=>pred[n].every(p=>dom[p].has(v)))]);if(!same([...set].sort(),[...dom[n]].sort())){dom[n]=set;changed=true;}}}
    return Object.fromEntries(ns.map(n=>[n,[...dom[n]].sort()]));
  }
  const od=dominators(old),nd=dominators(next);
  yes(same(od,effect.before_dominators)&&same(nd,effect.after_dominators),"complete independently recomputed dominator maps");
  yes(Object.keys(old.blocks).length===45&&Object.keys(next.blocks).length===34,"exact45 to34 blocks");
  const nonterms=b=>Object.values(b.blocks).reduce((n,v)=>n+v.lines.length-1,0);
  yes(nonterms(old)===216&&nonterms(next)===206,"exact216 to206 typed instructions");
  yes(oldTyped.calls.length===67&&newTyped.calls.length===64,"exact67 to64 typed calls");
  yes(same([...new Set(oldTyped.calls.map(x=>x.target))].sort(),[...new Set(newTyped.calls.map(x=>x.target))].sort()),"all call target names preserved");
  const aliases=effect.duplicate_terminal_aliases,pure=new Set(effect.pure_removed_blocks),removed=new Set([...pure,...Object.keys(aliases)]);
  yes(same([...pure],["b16","b18","b22","b34"])&&same(aliases,{b19:"b13",b23:"b11",b25:"b1",b27:"b13",b29:"b1",b37:"b1",b43:"b1"}),"exact original removal/alias scope");
  function terminalNormal(b){
    const t=term(b.lines.at(-1));if(!("return"in t))return null;
    const env=Object.fromEntries(b.params.map(([v],i)=>[v,"p"+i])),operations=[];
    for(let i=0;i<b.lines.length-1;i++){const o=op(b.lines[i]);operations.push({result_type:o.type,opcode:o.opcode,arguments:o.args.map(a=>env[a]),annotation_exact:o.annotation});env[o.name]="r"+i;}
    return{parameter_types:b.params.map(p=>p[1]),ordered_operations:operations,return:env[t.return]};
  }
  for(const n of pure)yes(old.blocks[n].lines.length===1&&!("return"in term(old.blocks[n].lines[0]))&&od[n].includes("b14"),"pure removed block has no operation and is rank4 dominated "+n);
  for(const[n,target]of Object.entries(aliases)){
    yes(same(terminalNormal(old.blocks[n]),terminalNormal(old.blocks[target])),"entire ordered terminal alpha-equivalence "+n);
    const ep=effect.terminal_effect_bisimulation[n];
    yes(ep.canonical_block===target&&ep.complete_original_block===old.blocks[n].header+old.blocks[n].lines.join("")&&ep.complete_canonical_block===old.blocks[target].header+old.blocks[target].lines.join(""),"whole original/canonical terminal bytes "+n);
    yes(same(ep.ordered_alpha_normal_form,terminalNormal(old.blocks[n]))&&ep.arbitrary_parameters_same_reads_writes_calls_FP_checked_errors_and_return===true,"recorded complete operation/effect order "+n);
    yes(od[n].includes("b14")&&!scope.all_non_rank4_success_blocks_whole_unchanged.includes(n),"alias only inside actual rank4-success domain "+n);
  }
  const substitute=(t,env)=>"edge"in t?{edge:t.edge,args:t.args.map(a=>env[a]??a)}:"return"in t?{return:env[t.return]??t.return}:{condition:env[t.condition]??t.condition,true:substitute(t.true,env),false:substitute(t.false,env)};
  function expand(t,blocks,pureSet,aliasMap,facts={},visited=[]){
    if("return"in t)return t;
    if("edge"in t){const n=t.edge;if(aliasMap[n])return{edge:aliasMap[n],args:t.args};if(!pureSet.has(n))return t;
      yes(!visited.includes(n),"transparent expansion has no cycle "+n);const b=blocks[n];yes(b.lines.length===1&&b.params.length===t.args.length,"transparent edge full parameter mapping "+n);
      return expand(substitute(term(b.lines[0]),Object.fromEntries(b.params.map(([p],i)=>[p,t.args[i]]))),blocks,pureSet,aliasMap,facts,[...visited,n]);}
    const c=t.condition;if(Object.hasOwn(facts,c))return expand(facts[c]?t.true:t.false,blocks,pureSet,aliasMap,facts,visited);
    const a=expand(t.true,blocks,pureSet,aliasMap,{...facts,[c]:true},visited),b=expand(t.false,blocks,pureSet,aliasMap,{...facts,[c]:false},visited);
    return same(a,b)?a:{condition:c,true:a,false:b};
  }
  function render(t){if("edge"in t)return t.edge+"("+t.args.join(",")+")";if("return"in t)return"ret("+t.return+")";yes("edge"in t.true&&"edge"in t.false,"original projected local branch");return"branch "+t.condition+" "+render(t.true)+" "+render(t.false);}
  const terminator=t=>"  "+("edge"in t?"jump ":"")+render(t)+"\n";
  let generated=old.head,reconstructed=old.head;
  for(const[n,b]of Object.entries(old.blocks)){
    if(removed.has(n)){yes(effect.removed_whole_blocks[n]===b.header+b.lines.join(""),"whole removed block recorded "+n);reconstructed+=b.header+b.lines.join("");continue;}
    const nb=next.blocks[n];yes(!!nb&&b.header===nb.header&&same(b.lines.slice(0,-1),nb.lines.slice(0,-1)),"all surviving header and operation bytes "+n);
    const t=expand(term(b.lines.at(-1)),old.blocks,pure,aliases),nt=expand(term(nb.lines.at(-1)),next.blocks,new Set(),{});
    yes(same(t,nt)&&same(t,effect.arbitrary_SSA_symbolic_boundaries[n]),"arbitrary SSA boundary equivalence "+n);
    const rendered=terminator(t);yes(rendered===nb.lines.at(-1),"exact normalized terminator "+n);
    generated+=b.header+b.lines.slice(0,-1).join("")+rendered;
    const route=effect.terminator_inverse[n];
    if(b.lines.at(-1)!==rendered)yes(route&&route.before===b.lines.at(-1)&&route.after===rendered&&same(route.expanded_boundary,t)&&od[n].includes("b14")&&nd[n].includes("b14"),"complete gated terminator inverse "+n);
    else yes(!route,"no invented terminator inverse "+n);
    reconstructed+=nb.header+nb.lines.slice(0,-1).join("")+(route?route.before:nb.lines.at(-1));
  }
  generated+="end\n";reconstructed+="end\n";
  yes(generated===after&&reconstructed===before,"complete function independently generated and reconstructed");
  yes(effect.whole_before===before&&effect.whole_after===after,"whole effect endpoints identical");
  const protectedNames=Object.keys(old.blocks).filter(n=>!od[n].includes("b14"));
  yes(same(protectedNames,Array.from({length:14},(_,i)=>"b"+i))&&same(protectedNames.slice().sort(),scope.all_non_rank4_success_blocks_whole_unchanged),"all14 original non-rank4 success blocks protected");
  for(const n of protectedNames){yes(same(old.blocks[n],next.blocks[n]),"whole protected prefix block "+n);yes(scope.unchanged_literal_zero_valid_f32_and_rank4_test.complete_prefix_whole[n]===old.blocks[n].header+old.blocks[n].lines.join(""),"full original prefix proof block "+n);}
  yes(same(effect.F32_gate,scope.unchanged_literal_zero_valid_f32_and_rank4_test),"entire original arbitrary-validity/rank4 proof retained");
  for(const key of ["complete_function_inverse","all_non_F32_prefix_and_other_blocks_whole_bytes_unchanged","dynamic_memory_FP_error_and_checked_operation_order_preserved","entry_and_ABI_preserved","terminal_operations_shared_only_under_exact_ordered_alpha_equivalence"])yes(effect[key]===true,"original complete proof predicate "+key);
  for(const [name,p]of Object.entries(scope.full_guards)){yes(same(two(identity(cr(p.path))),two(p)),"whole original guard capsule "+name);yes(same(identity(cr(p.path)),D.actual_complete_guards[name].identity),"declared current guard identity matches original fullbody "+name);}
  const caller=scope.actual_all_callers[0],callerBody=cr(scope.complete_actual_caller.path);
  yes(scope.actual_all_callers.length===1&&caller==="softmin_protocol_previous_command"&&same(identity(callerBody),D.actual_complete_callers[0].identity),"whole capsule caller equals current declared caller identity");
  yes([...callerBody.matchAll(/\{"function":"pool2d"\}/g)].length===1&&D.actual_complete_callers[0].call_count===1,"one complete declared caller edge");
  const retainedName=D.retained_Conv_parameter_function.name;
  yes(same(identity(N.definitions[retainedName]),D.retained_Conv_parameter_function.identity)&&N.definitions[retainedName]===U.definitions[retainedName],"actual complete MODE/POST Conv helper retained in unit19");
  yes(N.definitions.reduce===U.definitions.reduce,"actual complete AdamW reduce retained in unit19");
  contains(F.verify_hia,'for row in D["original9_current86_changes"]:',"real prior current86 whole-function identity loop");
  contains(F.verify_hia,'for row in D["retained_remaining9_functions"]:',"real remaining9 whole-function identity loop");
  contains(F.verify_hia,'list(old["definitions"]) == list(new["definitions"])',"real entire aggregate function order gate");
  contains(F.verify_hia,'if name != TARGET:\n            require(raw == new["definitions"][name]',"real entire4395 unchanged aggregate body gate");
  contains(F.verify_hia,'for unit, _, parsed in new_units:',"real all64 unit caller scan");
  contains(F.verify_hia,'parsed["imports"] == follow["imports"]',"real unchanged import lists");
  contains(F.verify_hia,'parsed["exports"] == follow["exports"]',"real unchanged export lists");
  contains(F.verify_hia,'parsed["signatures"] == follow["signatures"]',"real unchanged complete unit ABI");
  contains(F.construct,'require(inverse == before, "all82 complete source bytes inverse to Conv parameter parent")',"real full82 inverse equality");
  contains(F.calculate,'R.inventory(output) in (expected, sorted(expected + ["REPORT.json"]))',"actual exact96 or97 product inventory");
  contains(F.calculate,'require(raw == body, "complete physical candidate equals derived bytes")',"every physical output entire byte comparison");
  contains(F.read_source,'raw == R.encode(value) and R.same(R.decode(raw), value)',"read requires complete report raw bytes and JSON equality");
  contains(F.read_source,"value = calculate(","independent read performs complete recalculation");
  contains(F.run_source,'R.write_new(output / "REPORT.json", R.encode(value))',"actual full report materialization");
  contains(F.run_source,"return read_source(","run stops through independent full report read");
  contains(F.run_source,"base != output and base not in output.parents and output not in base.parents","fresh distinct root and all predecessor trees");
  contains(F.main,'choices=("run", "read")',"only original SOURCE run/read modes");
  contains(F.main,'(*bound, *previous, output)',"CLI calls six-plus-eight-plus-output contract");
  for(const key of ["cold_build_executed","native_executed","Torch_executed","numerical_qualification","compatibility_qualification","qualification_transferred","independent_capsule_image_savings_transferred"]){
    contains(F.calculate,'"'+key+'": False',"candidate no inherited execution/qualification "+key);
  }
  const functionPins=Object.fromEntries(Object.entries(F).map(([n,s])=>[n,identity(s)]));
  return {
    schema:"heptatorch.main-f32-current86.pool-rank4.source33-interface-peer.v1",
    status:"PASS_LIMITED_INDEPENDENT_SOURCE_INTERFACE_REVIEW",
    reviewed_program:pinByPath[base+"apply_source.py"],reviewed_input:pinByPath[base+"input.json"],reviewed_derivation:pinByPath[base+"complete-source-derivation.json"],
    reviewer_independence:{reviewer:"source33_branch_recovery",earlier_role:"Author of the4396 cold workflow and earlier producer/workflow layers.",current_role:"Independent of this Pool rank4 producer and original capsule transformation; limited to the stated interface and selected whole-source review.",not_claimed:"Independent re-review of this reviewer's earlier cold implementation or full533 runtime execution."},
    complete_reads:{logical_count:facts.length,total_bytes:facts.reduce((n,p)=>n+p.bytes,0),files:facts},
    complete_checks_count:checks.length,complete_checks:checks,
    finite_findings:[
      "The new six-slot binding and15-argument run/read contract first call the unchanged14-argument Conv parameters reader; nested AdamW/client helper indexes match the complete original bindings.",
      "All499 parent descriptors are retained exactly. The34 explicit additions are the parent input, current program/derivation, two current after files and all29 original capsule files; declarations total533 files/69 Python/79135820 bytes.",
      "The original4375/24007 hardcoded standalone rebuild is not invoked. Only its original enc/get/pin/verify_history helpers are used; the current4396/24239 domain is checked by the unchanged physical builder.",
      "The entire original transform and rebuild endpoints pass exact forward/inverse reconstruction. Tuple-valued proof origins are compared through the unchanged J.enc bytes, then decoded for full JSON equality.",
      "The complete unit19 changes only the complete pool2d body;105 definitions,217 signatures,112 imports and exports retain their exact order/headers, with104 other whole functions unchanged.",
      "Both complete Pool functions have independently checked SSA, branch arguments, return types, real unit-level call signatures/effects, reachable CFG and dominators. The4 pure blocks and7 terminal aliases reconstruct the exact after and inverse while retaining the full non-rank4 prefix.",
      "The complete original caller/three guards are read from the capsule and match the current derivation identities. The production code additionally scans all64 actual units and the whole aggregate; this limited peer does not independently reread those other units.",
      "The historical8 records,1 failure and2 rejected options are preserved as historical metadata. Their streams and old image savings are not reconstructed or transferred to this candidate.",
      "Full source82/client14 physical output verification, original complete14 private imports, all14 limits, exact report serialization and independent read recalculation remain mandatory; no native/HIA/Torch execution is claimed."
    ],
    actual_unit19:{before:up,after:un,counts_before:localCounts(beforeUnit),counts_after:localCounts(afterUnit),changed_functions:["pool2d"],unchanged_other_functions:104,complete_forward_inverse:true,typed_call_sites:[oldTyped.calls.length,newTyped.calls.length],full_effect_endpoints:cj("EFFECT_PROOF.json").after},
    declared_current_census:D.after_counts,declared_current_runtime:D.after_runtime,original14_limits:D.original14_limits,
    capsule:{files:29,bytes:503826,transform_complete_inverse:true,rebuild_complete_inverse:true,old_hardcoded_prepare_variant_called:false,history_records:8,history_failures:1,rejected_options:2},
    production_function_identities:functionPins,
    boundaries:{actual_CPython_executed:false,actual_HIA_compiler_or_linker_executed:false,actual_native_or_Torch_executed:false,all533_runtime_bodies_read:false,full15MB_aggregate_rebuilt:false,other63_unit_bodies_read:false,declared_all64_contract_actually_executed_by_this_peer:false,history_streams_read:false,new_test_population:false,refs_or_actions_accessed:false,qualification_transferred:false,whole_final_READY_reviewed:false},
    definite_interface_blockers:[]
  };
};
