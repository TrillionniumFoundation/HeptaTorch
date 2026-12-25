const FIXED = {
  "triage": {
    "path": "continuation/actual_collector_terminal_recovery_v1/actual-main-f32-export-v1/capture-triage.json",
    "blob_sha": "2360fe6935c9940c514ae25739f9e39c63c9dcc7",
    "bytes": 8174,
    "sha256": "6b125a8f3ff237255c511b74f99ce97008b15465c497adca2e56ce607f433f8a"
  },
  "capture": {
    "path": "continuation/actual_collector_terminal_recovery_v1/activation-v821/f0dc745fa8b2272b9428511b178cd140c402b747/159882360813capture.json",
    "blob_sha": "c1f63e4b7aa41addbc50e0e1718c5b7d8d3f3d7b",
    "bytes": 7037,
    "sha256": "cf337002c5a5c6ed9d175171239d229218c4f5c51c9da0fcec2180501844837c"
  },
  "manifest": {
    "path": "continuation/actual_collector_terminal_recovery_v1/activation-v821/f0dc745fa8b2272b9428511b178cd140c402b747/159882360813complete-terminal.txt.complete-manifest.json",
    "blob_sha": "68801af537867431e3bd56bd274a251f6cf303ee",
    "bytes": 2681,
    "sha256": "36885d722cfc3f9cf35988c553d5605fd0d25b484b2c99d0a54c61c80d240103"
  },
  "terminal": {
    "blob_sha": "02cbd5cf5a947e930e9c46adade3874e61029252",
    "bytes": 1669991,
    "sha256": "22c422226f8729eaa32dc4106be0fbc03dd336b82f103f0f27342e277a14b663"
  },
  "parts": [
    {
      "ordinal": 0,
      "byte_offset": 0,
      "pin": {
        "path": "continuation/actual_collector_terminal_recovery_v1/activation-v821/f0dc745fa8b2272b9428511b178cd140c402b747/159882360813complete-terminal.txt.parts/0000.txt",
        "blob_sha": "4505c67a87729ef2166b6abf9c6ddc26b82dba1e",
        "bytes": 400000,
        "sha256": "29469d42301dd0881770f4dbacde93f1c2de993aeff2cb2b3ba777382ff8eb3e"
      }
    },
    {
      "ordinal": 1,
      "byte_offset": 400000,
      "pin": {
        "path": "continuation/actual_collector_terminal_recovery_v1/activation-v821/f0dc745fa8b2272b9428511b178cd140c402b747/159882360813complete-terminal.txt.parts/0001.txt",
        "blob_sha": "d363a25199ce697eec38b759f129f3244642b34f",
        "bytes": 400000,
        "sha256": "37a29b28174670f4d6ff639f948305b8577ea98939f7db1439f47127157ef998"
      }
    },
    {
      "ordinal": 2,
      "byte_offset": 800000,
      "pin": {
        "path": "continuation/actual_collector_terminal_recovery_v1/activation-v821/f0dc745fa8b2272b9428511b178cd140c402b747/159882360813complete-terminal.txt.parts/0002.txt",
        "blob_sha": "769f1da8be73fdba1002f678c90a1768090f7398",
        "bytes": 400000,
        "sha256": "e6c4f23fa5054d31b205c7cf66a50f6cdeeb715c43951754dd3b85c2459eaa1e"
      }
    },
    {
      "ordinal": 3,
      "byte_offset": 1200000,
      "pin": {
        "path": "continuation/actual_collector_terminal_recovery_v1/activation-v821/f0dc745fa8b2272b9428511b178cd140c402b747/159882360813complete-terminal.txt.parts/0003.txt",
        "blob_sha": "ef27ec2c8abb8e6efdef0e62b89c1e5ce9660b27",
        "bytes": 400000,
        "sha256": "47daa06132ad435bf0fe54762dab828e12fa37929fe1cd8311d7f4a1cd1c2235"
      }
    },
    {
      "ordinal": 4,
      "byte_offset": 1600000,
      "pin": {
        "path": "continuation/actual_collector_terminal_recovery_v1/activation-v821/f0dc745fa8b2272b9428511b178cd140c402b747/159882360813complete-terminal.txt.parts/0004.txt",
        "blob_sha": "de6189a690aded6c64c409d76537b7cf8a0865b6",
        "bytes": 69991,
        "sha256": "edc546846b6dc64a25b730004f499681f159f1ea6c2113999196ae9d1f7b9e69"
      }
    }
  ],
  "decoder": {
    "path": "continuation/actual_collector_terminal_recovery_v1/whole-binary-frame-v1/decode.js",
    "blob_sha": "c68f14a0fbaecd5320ea9d30a325b64d85ce5265",
    "bytes": 4185,
    "sha256": "6f8ed4009b8f6f57a17681369bafbfbbf29a74e8ea6eb9e1950740bef5dd43b8"
  },
  "codec": {
    "path": "continuation/actual_collector_terminal_recovery_v1/actual-integrated-a2bc-v1/exact-integer-json-codec.js",
    "blob_sha": "d71afe3c33ec76534d196951a98409513fd7d636",
    "bytes": 9309,
    "sha256": "be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"
  },
  "dependencies": [
    {
      "name": "intent",
      "pin": {
        "path": "continuation/actual_collector_terminal_recovery_v1/activation-v821/f0dc745fa8b2272b9428511b178cd140c402b747/159882360813capture-intent.json",
        "blob_sha": "d7aa7912c9dcff53118c79afcd0c6583048dbe4e",
        "bytes": 20439,
        "sha256": "dc2b9e580d0f1581e29c33c6b752e42dc99bbcc960ef32af2cdccc46247dc0e4"
      }
    },
    {
      "name": "input",
      "pin": {
        "path": "continuation/main_f32_parent_source_export_v1/input.json",
        "blob_sha": "c36105f5469676210fe790b4c8c06dbd3f6ec972",
        "bytes": 46224,
        "sha256": "df580144578152c63b80f198a1ea1500b69473bc4bfd616cc1f04a5ce4412aab"
      }
    },
    {
      "name": "program:emitter",
      "pin": {
        "path": "continuation/main_f32_parent_source_export_v1/retained/emit_complete_outputs.py",
        "blob_sha": "d45fe0ba7ca6e6c13ba38c7c9c1bd94924c44433",
        "bytes": 16093,
        "sha256": "337c3e7d3a3abf478b73aef1b91417fa8d243474f0e5489a9439eaa9f48c2e72"
      }
    },
    {
      "name": "program:export",
      "pin": {
        "path": "continuation/main_f32_parent_source_export_v1/export_source.py",
        "blob_sha": "1ee75308b4f1352c186b513463c051f50e8a2027",
        "bytes": 45609,
        "sha256": "cf77ae0d7d31c1720bf9e5e4358bb41ea70910476d3c707c3ffb7582e72d38f5"
      }
    },
    {
      "name": "program:publisher_origin",
      "pin": {
        "path": "continuation/main_f32_parent_source_export_v1/retained/read_source_originals.py",
        "blob_sha": "be13cbce196ebcc7f95087d18cd2b0da51a3fbbd",
        "bytes": 37175,
        "sha256": "5265abe5b5ec3614ff1d82f514449efd8a0eff57e1473353614b23e8b683ec9f"
      }
    },
    {
      "name": "program:supervisor",
      "pin": {
        "path": "continuation/main_f32_parent_source_export_v1/retained/current_runtime_process.py",
        "blob_sha": "d4341ebeaea9423433f92b1ea19807445a843724",
        "bytes": 9586,
        "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
      }
    },
    {
      "name": "fixed:bitmap_transform",
      "pin": {
        "path": "tools/current_runtime/ordinary_f32_leaf_bitmap_cfg_capacity_r46_v1/proofs/bitmap/TRANSFORM.py",
        "blob_sha": "dff1af5f3e161cc877d44f63b795da1acaff363e",
        "bytes": 4672,
        "sha256": "195413a7d1d20f251541a062bcfa8a9b271eadb1e45019d72d56a9a4d1d4f73c"
      }
    },
    {
      "name": "fixed:cfg_module",
      "pin": {
        "path": "tools/current_runtime/ordinary_f32_leaf_bitmap_cfg_capacity_r46_v1/proofs/cfg/CFG_TRANSFORM.py",
        "blob_sha": "0e32249024e79a263a870f80fc79a82d16f67792",
        "bytes": 24406,
        "sha256": "00cd2ef1b320e7f02b37a517e53fef01e2cf8d65e52269ba372da681e21ad1cb"
      }
    },
    {
      "name": "fixed:cfg_transform",
      "pin": {
        "path": "tools/current_runtime/ordinary_f32_leaf_bitmap_cfg_capacity_r46_v1/proofs/cfg/TRANSFORM.py",
        "blob_sha": "0f93c7f4fce7e199d3fee71140f15edced71be65",
        "bytes": 2170,
        "sha256": "7b42c908054fd535a99a7f3df7f8ceeef4a2aaf8b12f4ec27a5344978ad89986"
      }
    },
    {
      "name": "fixed:leaf_lock",
      "pin": {
        "path": "tools/current_runtime/ordinary_f32_leaf_bitmap_cfg_capacity_r46_v1/LOCK.json",
        "blob_sha": "6855117e9ffad7bd1c5cd6333def044297cc7454",
        "bytes": 15184,
        "sha256": "253f93bbd68fddf0516e0c44f2f5fb9a1a1372575b4996d1fc181483985def24"
      }
    },
    {
      "name": "fixed:parent_namespace",
      "pin": {
        "path": "tools/current_runtime/ordinary_f32_api_conv_frac_adam_r46_v1/NAMESPACE.json",
        "blob_sha": "fec2ed69aabb9170322a68326eb3317be5feef3b",
        "bytes": 25338,
        "sha256": "24fde0875fd61043c26f17070a53745dd45de8030fe81c3a219f9226fec78a55"
      }
    },
    {
      "name": "fixed:parent_namespace_alias",
      "pin": {
        "path": "tools/current_runtime/ordinary_f32_leaf_bitmap_cfg_capacity_r46_v1/PARENT_NAMESPACE.json",
        "blob_sha": "fec2ed69aabb9170322a68326eb3317be5feef3b",
        "bytes": 25338,
        "sha256": "24fde0875fd61043c26f17070a53745dd45de8030fe81c3a219f9226fec78a55"
      }
    },
    {
      "name": "fixed:parent_rebuild",
      "pin": {
        "path": "tools/current_runtime/ordinary_f32_api_conv_frac_adam_r46_v1/REBUILD_SOURCE.py",
        "blob_sha": "dd214b7f8d4f886309f293009ff0d9042e004d19",
        "bytes": 3167,
        "sha256": "7691a4340e37c449975f9b9f487afd3a30dd42bccb849ea86489d769336f8d84"
      }
    },
    {
      "name": "fixed:parent_restore",
      "pin": {
        "path": "tools/current_runtime/ordinary_f32_api_conv_frac_adam_r46_v1/restore_source.py",
        "blob_sha": "28b0f097968ce383d29c25f876b9b56b624d7808",
        "bytes": 3944,
        "sha256": "56b4b1fbb069d6016545ca697dd79db7c545b44947b1cac954deeaf77eded3e8"
      }
    },
    {
      "name": "fixed:parent_verify",
      "pin": {
        "path": "tools/current_runtime/ordinary_f32_api_conv_frac_adam_r46_v1/verify_source.py",
        "blob_sha": "f426574fc72ac320b5dbb94dd3036885178821a7",
        "bytes": 7645,
        "sha256": "fa5c5c641d1a82a8f6ff0d13c91a8e843eae5e561aa7386fad84a60fc0d91d11"
      }
    },
    {
      "name": "fixed:rebuild",
      "pin": {
        "path": "tools/current_runtime/ordinary_f32_leaf_bitmap_cfg_capacity_r46_v1/rebuild.py",
        "blob_sha": "bb1bf4a308a32d92300a0a7d4fbb2d3a44711194",
        "bytes": 13588,
        "sha256": "41a012eef40677473457bb18c20735d031ee728e4aa79446bd7a270ad7f5709a"
      }
    },
    {
      "name": "fixed:source_bundle",
      "pin": {
        "path": "tools/current_runtime/ordinary_f32_api_conv_frac_adam_r46_v1/SOURCE_BUNDLE.json",
        "blob_sha": "a34a4691fd2e520bf9e55a285d0722ddafd51a9f",
        "bytes": 16752,
        "sha256": "687e68fc15eb42cb2d089ba870224ad9eda08005dd5b14e99b043e76dbe6a1f6"
      }
    },
    {
      "name": "fixed:source_index",
      "pin": {
        "path": "tools/current_runtime/ordinary_f32_leaf_bitmap_cfg_capacity_r46_v1/SOURCE_INDEX.json",
        "blob_sha": "acbc0a1baab4cc03325b198d6fff75dcd15cd473",
        "bytes": 86325,
        "sha256": "0e6a84604ca2e835a5291f33ebb8c487d4cfe9e5d6c322c24b1a4787c4ab1a10"
      }
    },
    {
      "name": "workflow",
      "pin": {
        "path": ".github/workflows/hia-main-f32-source-export.yml",
        "blob_sha": "a2bc870635a8ef37408fccba96c0501dd58905f5",
        "bytes": 13907,
        "sha256": "0bfdb1c9e2a2f54f6703cbeb5a9fe0f1ad4bb207327295bb01a7a17b71c31a50"
      }
    }
  ],
  "extracts": [
    {
      "role": "export-manifest",
      "pin": {
        "path": "continuation/actual_collector_terminal_recovery_v1/actual-main-f32-export-v1/export-manifest.json",
        "blob_sha": "c8fb53a5ec090e78d4b38601e40d734c25c9d438",
        "bytes": 118520,
        "sha256": "804e2f8d774a0833358d6d3c5fbb9bb4f783ef7bff34adc1e0ae5de8dc275d2b"
      }
    },
    {
      "role": "publication-result",
      "pin": {
        "path": "continuation/actual_collector_terminal_recovery_v1/actual-main-f32-export-v1/publication-result.json",
        "blob_sha": "c7d75d2731e9fff7041e62321ee81e9ca1d3a1d4",
        "bytes": 499,
        "sha256": "ea4ec8390e0fe61634337c5ca7e66a5de13b774c177a390bbb92937309b76da7"
      }
    },
    {
      "role": "final-readback",
      "pin": {
        "path": "continuation/actual_collector_terminal_recovery_v1/actual-main-f32-export-v1/final-readback.json",
        "blob_sha": "cfe01382a7e73ba042e8a0d738cd48312aa11c91",
        "bytes": 180635,
        "sha256": "4189532c715ecef53c5cacbfaa6574d165731bec8952a42094bc57edbb36c4c6"
      }
    },
    {
      "role": "source-report",
      "pin": {
        "path": "continuation/actual_collector_terminal_recovery_v1/actual-main-f32-export-v1/source-report.json",
        "blob_sha": "c90e3d5cd6742e4bb5de79c1fb3bd5b87ff78f31",
        "bytes": 102386,
        "sha256": "1224303f83214debc3df3a6ef4a0d5e1da62320c49750eefdb4cbd2f1e39a54b"
      }
    },
    {
      "role": "publisher-state",
      "pin": {
        "path": "continuation/actual_collector_terminal_recovery_v1/actual-main-f32-export-v1/publisher-state.json",
        "blob_sha": "48c31d75ba443e422ad79d11073eedc3d6698be9",
        "bytes": 292939,
        "sha256": "f2f4f64b4df8f03d027fde49e45ca49a320a46d3d7cc1ccf8c648a4ee62af4b8"
      }
    },
    {
      "role": "source-supervisor",
      "pin": {
        "path": "continuation/actual_collector_terminal_recovery_v1/actual-main-f32-export-v1/source-supervisor.json",
        "blob_sha": "cf7731f6ffc55486fc48b94f6cb6dfa7561b5d87",
        "bytes": 1619,
        "sha256": "601e7960a4b8e8701105a45ac136a5a6c730436f1a66066bd9244b913020a0ad"
      }
    },
    {
      "role": "original-source-report",
      "pin": {
        "path": "continuation/actual_collector_terminal_recovery_v1/actual-main-f32-export-v1/original-source-report.json",
        "blob_sha": "80f98521f3adde6d19cc8c06458df8e64dca186f",
        "bytes": 1088,
        "sha256": "f33c24322828c8cd2a4951832f266eed78f8682600a3a937f476f95cd41712fa"
      }
    },
    {
      "role": "bitmap-cfg-source-verification",
      "pin": {
        "path": "continuation/actual_collector_terminal_recovery_v1/actual-main-f32-export-v1/bitmap-cfg-source-verification.json",
        "blob_sha": "6cb280fd8821426e8fb61347ac1521e7a283ef82",
        "bytes": 702,
        "sha256": "4254109259e48a6659f976bdf3d7ebdb7d748b0abb539989522a92aa50fc190d"
      }
    }
  ]
};
return async function reviewActualMainF32Export(IO,H){
  const sections={},wholeReads=[];let section="custody",checks=0;
  const need=(v,label)=>{checks++;sections[section]=(sections[section]||0)+1;if(!v)throw new Error("main-f32 observed review: "+label);};
  const norm=v=>Array.isArray(v)?v.map(norm):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,norm(v[k])])):v;
  const same=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
  const equal=(a,b,label)=>need(same(a,b),label);
  const ids=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const idShape=(p,label)=>need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),label);
  const keys=(a,b,label)=>equal(Object.keys(a).sort(),b.slice().sort(),label);
  async function batch(pins){
    const settled=await Promise.allSettled(pins.map(p=>IO.read(p)));
    return settled.map((v,n)=>{
      if(v.status!=="fulfilled")throw new Error("whole read "+pins[n].path+": "+String(v.reason));
      need(typeof v.value==="string","whole UTF8 "+pins[n].path);
      equal(H.identity(v.value),ids(pins[n]),"whole three identities "+pins[n].path);
      wholeReads.push(pins[n]);return v.value;
    });
  }
  const [triageRaw,captureRaw,manifestRaw,decoderRaw,codecRaw]=await batch([FIXED.triage,FIXED.capture,FIXED.manifest,FIXED.decoder,FIXED.codec]);
  const codec=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder;")()(H);
  const strict=raw=>codec.parseBody(raw).value;
  const T=strict(triageRaw),C=strict(captureRaw),M=strict(manifestRaw);
  equal(T.capture,FIXED.capture,"triage capture locator");
  equal(T.terminal.manifest,FIXED.manifest,"triage terminal manifest");
  equal(C.terminal,M?{identity:FIXED.terminal,storage:"complete-UTF8-parts",manifest:FIXED.manifest,parts:FIXED.parts}:null,"capture complete terminal");
  equal(M.whole_identity,FIXED.terminal,"manifest original terminal identity");
  equal(M.parts,FIXED.parts,"fixed full part order");
  need(M.whole_forward_join_verified===true&&M.partial_body_not_substituted===true,"manifest complete-parts flags");
  const parts=await batch(FIXED.parts.map(x=>x.pin));let off=0;
  parts.forEach((raw,n)=>{const p=FIXED.parts[n];need(p.ordinal===n&&p.byte_offset===off&&p.pin.bytes<=400000,"contiguous bounded terminal part "+n);off+=H.utf8(raw).length;});
  const terminal=parts.join("");equal(H.identity(terminal),FIXED.terminal,"complete terminal rejoin");
  need(off===1669991,"original complete terminal length");
  const decoder=Function(decoderRaw+";return decoderFactory;")()(H);
  const D=decoder.decode(terminal,"OWNED_LEAF");
  need(D.rows.length===31&&D.binary.length===0&&D.indexes.length===0&&D.missing.length===2,"31 whole and only two missing failure roles");
  equal(T.frames,{whole_UTF8:31,whole_binary:0,index_only:0,missing:2,missing_roles:["export-failure","publication-failure"]},"triage frame counts corroborated by decoder");
  const depRaws=await batch(FIXED.dependencies.map(x=>x.pin));
  const dep=Object.fromEntries(FIXED.dependencies.map((x,n)=>[x.name,{pin:x.pin,raw:depRaws[n]}]));
  const I=strict(dep.input.raw),E=strict(dep["fixed:source_index"].raw),intent=strict(dep.intent.raw);
  const row=Object.fromEntries(D.rows.map(x=>[x.role,x]));
  need(Object.keys(row).length===31,"unique complete roles");
  const missing=D.missing.map(x=>x.role);
  equal(missing,["export-failure","publication-failure"],"only absent failure files");
  equal(D.rows.map(x=>x.role),I.console.roles.filter(x=>!missing.includes(x[0])).map(x=>x[0]),"all original console roles in original order");
  need(I.console.roles.length===33&&new Set(I.console.roles.map(x=>x[0])).size===33,"exact original role population");
  const rolePath=Object.fromEntries(I.console.roles);
  const J={},unsafe={};let unsafeCount=0;
  for(const r of D.rows){
    equal(H.identity(r.raw),r.identity,"whole decoded body "+r.role);
    equal(r.identity,r.declared_identity,"whole declaration "+r.role);
    if(r.raw.trim().startsWith("{")){
      const parsed=codec.parseBody(r.raw);J[r.role]=parsed.value;unsafe[r.role]=parsed.unsafe_integer_lexemes;
      need(parsed.raw_preserved===true,"raw JSON retained "+r.role);
      for(const x of parsed.unsafe_integer_lexemes){
        need(r.raw.slice(x.offset_utf16,x.offset_utf16+x.lexeme.length)===x.lexeme,"exact original integer token "+r.role);
        const b=BigInt(x.lexeme);need(b>9007199254740991n||b< -9007199254740991n,"unsafe integer remains decimal token "+r.role);
      }
      unsafeCount+=parsed.unsafe_integer_lexemes.length;
    }else need(r.raw==="","all non-JSON whole streams exact empty "+r.role);
  }
  need(Object.keys(J).length===20&&unsafeCount===1086,"20 complete JSON bodies with 1086 preserved unsafe integer tokens");
  equal(Object.fromEntries(Object.entries(unsafe).filter(([,v])=>v.length).map(([k,v])=>[k,v.length])),{"export-manifest":194,"final-readback":608,"source-report":216,"current-job":34,"source-preflight":34},"unsafe integer populations by original body");
  const extractRaws=await batch(FIXED.extracts.map(x=>x.pin));
  FIXED.extracts.forEach((x,n)=>need(row[x.role]&&extractRaws[n]===row[x.role].raw,"existing raw extract byte-equal "+x.role));

  section="actual-context-and-programs";
  const B=J["current-job"],ctx=B.context;
  const expectedContext={
    GITHUB_ACTIONS:"true",GITHUB_JOB:"main-f32-source-export",GITHUB_REF:"refs/heads/hia/continuation-20261215",
    GITHUB_REPOSITORY:"TrillionniumFoundation/HeptaTorch",GITHUB_RUN_ATTEMPT:"1",GITHUB_RUN_ID:"51719462207",
    GITHUB_SHA:"f0dc745fa8b2272b9428511b178cd140c402b747",GITHUB_WORKFLOW:"HIA main F32 complete source export",
    GITHUB_WORKSPACE:"/home/runner/work/HeptaTorch/HeptaTorch",RUNNER_TEMP:"/home/runner/work/_temp"};
  equal(ctx,expectedContext,"actual ten-field context exact");
  need(C.run===51719462207&&C.job===159882360813&&C.head===ctx.GITHUB_SHA&&C.run_attempt===1,"capture actual run/job/head/attempt");
  need(C.original_run_conclusion==="success"&&C.original_job_conclusion==="success"&&C.observed_run_status==="completed"&&C.log_GET_count===1&&C.qualification_claimed===false,"sealed one-capture completed success; no qualification transfer");
  equal(C.original_failure_steps,[],"capture failure-step population");
  equal(C.intent,dep.intent.pin,"complete capture intent identity");
  const rm=intent.run_metadata,jm=intent.job_metadata;
  need(rm.id===51719462207&&rm.run_attempt===1&&rm.head_sha===ctx.GITHUB_SHA&&rm.status==="completed"&&rm.conclusion==="success","full captured run metadata");
  need(jm.id===159882360813&&jm.run_id===rm.id&&jm.run_attempt===1&&jm.head_sha===rm.head_sha&&jm.name===ctx.GITHUB_JOB&&jm.status==="completed"&&jm.conclusion==="success","full captured job metadata");
  need(rm.path===dep.workflow.pin.path&&C.workflow_path===rm.path&&T.workflow_path===rm.path,"actual fixed workflow path");
  need(jm.steps.length===12&&jm.steps.every(x=>x.status==="completed"&&x.conclusion==="success"),"all twelve recorded job steps successful");
  need(B.repository===ctx.GITHUB_WORKSPACE+"/"+I.context.current&&B.source_checkout===ctx.GITHUB_WORKSPACE+"/"+I.context.frozen,"two actual checkout domains");
  need(B.output===ctx.RUNNER_TEMP+"/"+I.context.output_prefix+ctx.GITHUB_RUN_ID+"-"+ctx.GITHUB_RUN_ATTEMPT&&B.selection==="parent","actual external scope and parent source selection");
  need(I.main_commit==="e452f2518b743c202ee12d4f073f7a7b7aef8cf6"&&I.main_tree==="812474713a9790fc6c65ba281f5e9c7dbc5655cb","fixed main source authority");
  equal(I.original_build_limits,E.limits,"all original fourteen build limits");need(Object.keys(E.limits).length===14,"fourteen original limits");
  equal(I.qualification,{source_recovery_only:true,native:false,Torch:false,cold:false,numerical:false,source_equivalence_to_upstream:false},"original qualification scope");
  equal(I.limits,{source_seconds:1800,original_restore_seconds:900,original_verify_seconds:900,publication_seconds:900,read_seconds:600,max_member_bytes:16777216,max_selected_bytes:67108864,part_bytes:400000,max_parts:157,max_POSTs:158,max_GETs:158,api_bytes:2097152,console_bytes:2097152,retries:0},"original source/publication/read budgets");
  function pinFact(f,p,root,label){equal(ids(f),ids(p),label+" complete identity");need(f.path===root+"/"+p.path,label+" exact path");physical(f,label);}
  function physical(f,label){
    keys(f.physical,["st_ctime_ns","st_dev","st_gid","st_ino","st_mode","st_mtime_ns","st_nlink","st_size","st_uid"],label+" exact nine physical fields");
    need(f.physical.st_size===f.bytes&&f.physical.st_nlink===1&&(f.physical.st_mode&61440)===32768,label+" observed ordinary whole file");
    for(const n of ["st_ctime_ns","st_mtime_ns"]){const v=f.physical[n];need(v&&typeof v.__exact_decimal_integer__==="string",label+" exact physical time token "+n);}
  }
  pinFact(B.input,dep.input.pin,B.repository,"current input");
  keys(B.current_programs,Object.keys(I.programs),"four current program roles");
  keys(B.fixed_main_files,Object.keys(I.fixed_main_files),"twelve fixed main roles");
  for(const [name,f] of Object.entries(B.current_programs)){equal(I.programs[name],dep["program:"+name].pin,"current input program pin "+name);pinFact(f,I.programs[name],B.repository,"current program "+name);}
  for(const [name,f] of Object.entries(B.fixed_main_files)){equal(I.fixed_main_files[name],dep["fixed:"+name].pin,"input frozen pin "+name);pinFact(f,I.fixed_main_files[name],B.source_checkout,"fixed main file "+name);}
  const sp=J["source-preflight"],wp=J["workflow-preflight"];
  need(sp.status==="PASS_FIXED_PYTHON_AND_TWO_COMPLETE_NAMESPACE_INPUTS"&&sp.fixed_main_commit===I.main_commit&&sp.fixed_main_tree===I.main_tree&&sp.parent_namespace_files===144&&sp.leaf_namespace_files===86&&sp.no_native_or_Torch_execution===true,"complete SOURCE preflight result");
  equal(sp.bindings,B,"preflight entire actual bindings");
  need(wp.status==="PASS_COMPLETE_FIXED_PYTHON_PREFLIGHT"&&wp.current_programs===4&&wp.frozen_file_roles===12&&wp.Python_files===11&&wp.files.length===16&&wp.capsule_shards_recovered===false&&wp.native_executed===false&&wp.Torch_executed===false,"complete compile-only preflight");
  const fixedFacts={...B.current_programs,...B.fixed_main_files};
  need(new Set(wp.files.map(x=>x.role)).size===16,"unique sixteen preflight roles");
  let compiled=0;
  for(const f of wp.files){const v=fixedFacts[f.role];need(!!v,"preflight known role "+f.role);equal(ids(f),ids(v),"preflight complete identity "+f.role);need(f.path===v.path&&f.compiled_only===v.path.endsWith(".py"),"preflight exact path/Python domain "+f.role);if(f.compiled_only)compiled++;}
  need(compiled===11,"all eleven Python files compile-only");
  const wf=dep.workflow.raw;
  equal([...wf.matchAll(/timeout-minutes:\s*(\d+)/g)].map(x=>Number(x[1])),[90,5,5,2,31,16,11,3,10],"fixed ninety-minute job and eight original step caps");
  need(wf.includes(I.main_commit)&&wf.includes(dep.input.pin.sha256)&&wf.includes(ctx.GITHUB_WORKFLOW),"workflow fixed input/main/source context");
  const stepMinutes=[5,5,2,31,16,11,3,10];need(stepMinutes.reduce((a,b)=>a+b,0)===83,"83 minutes explicit steps within 90-minute job");

  section="complete-source-process-observations";
  const S=J["source-supervisor"],SR=J["source-report"],CO=SR.complete_original;
  function observedFact(f,role,label){equal(ids(f),row[role].identity,label+" complete raw identity");need(f.path===B.output+"/"+rolePath[role],label+" original output path");physical(f,label);}
  const expectedSourceArgv=["/usr/bin/python3.12","-I","-S","-B",B.source_checkout+"/"+I.fixed_main_files.rebuild.path,"--output",B.output+"/candidate","--variant","bitmap-cfg","--parent-namespace",B.source_checkout+"/"+I.parent_namespace];
  equal(S.argv,expectedSourceArgv,"actual SOURCE argv and strict flags");
  need(S.timeout_seconds===1800&&S.started===true&&S.exit_code===0&&S.stdout_EOF===true&&S.stderr_EOF===true&&S.forced_cleanup===false&&S.stderr_mirrored===false&&!S.timed_out&&!S.execution_error&&S.elapsed_seconds>=0&&S.elapsed_seconds<1800,"actual source completed before original limit");
  equal(S.cleanup_errors,[],"source cleanup errors empty");equal(S.running_descendants_after_cleanup,[],"source no running descendants after cleanup");equal(S.terminated_process_groups,[],"source no forced process-group termination");
  need(S.termination_method==="exact-PID-starttime-and-pidfd-signals"&&S.pid===2606,"original process identity stop method");
  need(S.tracked_processes.length===3&&new Set(S.tracked_processes.map(x=>x.pid)).size===3,"three actual tracked process identities");
  for(const p of S.tracked_processes)need(Number.isSafeInteger(p.pid)&&Number.isSafeInteger(p.start_ticks)&&p.start_ticks>0&&p.process_group===2606&&p.session===2606,"tracked PID/starttime provenance");
  observedFact(CO.supervisor.fact,"source-supervisor","source supervisor");equal(CO.supervisor.value,S,"embedded full supervisor value");
  for(const stream of ["stdout","stderr"]){const r=row["source-"+stream];need(S[stream+"_bytes"]===r.identity.bytes&&S[stream+"_sha256"]===r.identity.sha256,"whole supervisor stream "+stream);observedFact(CO.streams[stream],"source-"+stream,"source "+stream);}
  need(row["source-stderr"].raw==="","original SOURCE stderr empty");
  const OR=J["original-source-report"],proof=J["bitmap-cfg-source-verification"];
  equal(J["source-stdout"],OR,"whole original report equals entire stdout JSON value");
  observedFact(CO.report.fact,"original-source-report","original source report");equal(CO.report.value,OR,"embedded original report full value");
  observedFact(CO.proof.fact,"bitmap-cfg-source-verification","bitmap/CFG proof");equal(CO.proof.value,proof,"embedded original proof full value");
  need(OR.status==="PASS_PORTABLE_SOURCE_ONLY"&&OR.behavior_qualified===false&&OR.cumulative_capacity_blocker_closed===false&&OR.native_or_Torch_behavior_executed===false&&OR.parent_behavior_not_inherited===true,"original SOURCE-only status preserved");
  keys(OR.variants,["bitmap-cfg"],"only original selected variant");keys(OR.variants["bitmap-cfg"],["source"],"no cold build or native section");
  equal(OR.variants["bitmap-cfg"].source,proof,"original proof identical across report domains");
  need(proof.status==="PASS_COMPLETE_SOURCE_INVERSE_AND_ORDERED_WHOLE_EFFECT_PROOF","ordered source proof status");
  equal([proof.source_files,proof.client_files,proof.functions,proof.units,proof.external_calls],[82,14,4374,64,24053],"original main source counts as reported");
  for(const k of ["all4374_old_ABIs_and_owners_preserved","all14limits_and_module_dependencies_preserved","all14clients_unchanged","whole_parent82_inverse_exact","effect_proof_replayed","bitmap_complete_u64_membership_replayed","cfg_complete_event_and_control_proof_replayed","parent_behavior_not_inherited"])need(proof[k]===true,"reported original source predicate "+k);
  for(const k of ["native_Torch_compiler_linker_executed","behavior_qualified","cumulative_capacity_blocker_closed"])need(proof[k]===false,"explicit original nonqualification "+k);
  const expectedParentArgv={
    "restore-parent":["/usr/bin/python3.12","-I","-B","-S",B.source_checkout+"/"+I.parent_namespace+"/restore_source.py","--output",B.output+"/candidate/parent-source"],
    "verify-parent":["/usr/bin/python3.12","-I","-B","-S",B.source_checkout+"/"+I.parent_namespace+"/verify_source.py","--package",B.output+"/candidate/parent-source","--inverse-output",B.output+"/candidate/parent-inverse9"]};
  keys(CO.original_parent_processes,["restore-parent","verify-parent"],"exact two original inner process records");
  for(const name of ["restore-parent","verify-parent"]){
    const p=J[name+"-json"],saved=CO.original_parent_processes[name];observedFact(saved.fact,name+"-json",name+" process");equal(saved.process,p,name+" complete process value");
    equal(p.argv,expectedParentArgv[name],name+" original argv");
    need(p.exit_code===0&&p.stdout_EOF===true&&p.stderr_EOF===true,name+" original subprocess returned and streams reached EOF");
    for(const stream of ["stdout","stderr"]){const role=name+"-"+stream;equal(p[stream],{bytes:row[role].identity.bytes,sha256:row[role].identity.sha256},name+" whole stream "+stream);observedFact(saved[stream].fact,role,name+" "+stream);equal(saved[stream].value,stream==="stdout"?J[role]:null,name+" full parsed stream "+stream);}
    need(row[name+"-stderr"].raw==="","inner stderr exact empty "+name);
  }
  const restore=J["original-restoration"],restoreOut=J["restore-parent-stdout"],verify=J["verify-parent-stdout"];
  observedFact(CO.restoration,"original-restoration","whole restoration record");
  equal({bytes:row["original-restoration"].identity.bytes,sha256:row["original-restoration"].identity.sha256},E.parent.restoration,"restoration fixed original identity");
  equal(restoreOut.restoration,E.parent.restoration,"restore stdout full restoration identity");
  need(restore.status==="PASS_EXACT_MEMBERS_BYTES_MODES"&&restoreOut.status===restore.status&&restore.count===2113&&restore.bytes===612318776&&restoreOut.count===restore.count&&restoreOut.bytes===restore.bytes&&restore.native_or_worker_executed===false,"reported decoded original population and no worker");
  equal(restore.bundle,E.parent.source_bundle,"restoration fixed source bundle identity");
  const restoredEntries=Object.entries(restore.files);need(restoredEntries.length===2113,"all original restoration ledger members present");let restoredBytes=0;
  for(const [path,v] of restoredEntries){need(path&&!path.startsWith("/")&&!path.split("/").includes("..")&&Number.isSafeInteger(v.bytes)&&v.bytes>=0&&/^[0-9a-f]{64}$/.test(v.sha256)&&(v.mode===384||v.mode===448),"complete restoration ledger member "+path);restoredBytes+=v.bytes;}
  need(restoredBytes===restore.bytes&&E.parent.restored_files===restore.count&&E.parent.restored_bytes===restore.bytes,"entire restoration ledger byte sum matches original authority");
  need(verify.status==="PASS_COMPLETE_SOURCE_AND_NINE_REFERENCE_TREE_INVERSES"&&verify.native_or_Torch_executed===false&&verify.old_owners_ABIs_module_edges_and14limits_preserved===true&&verify.client_changes_explicit===true,"complete original inverse result scope");
  equal([verify.source_files,verify.client_files,verify.functions,verify.units,verify.external_calls,verify.component_parent_count],[82,14,4374,64,24053,9],"all original inverse populations");
  keys(verify.parents,["adam","base","capacity","clone","conv","cumulative_v2","cumulative_v3","d9ff","forward"],"all nine original reference inverses");
  for(const [name,v] of Object.entries(verify.parents)){need(v.full_forward_and_reverse_exact===true&&v.source_files===82&&v.client_files===14,name+" complete reported source/client inverse");for(const field of ["changed_clients","changed_functions","new_functions"])need(Array.isArray(v[field])&&new Set(v[field]).size===v[field].length,name+" complete unique "+field);}
  for(const name of ["prepare","publish","read"]){equal(J["launch-"+name+"-exit.json"],{exit_code:0},"actual launch "+name+" exit zero");need(row["launch-"+name+"-stdout"].raw===""&&row["launch-"+name+"-stderr"].raw==="","actual complete launch streams "+name);}
  need(row["launch-preflight-stdout"].raw===""&&row["launch-preflight-stderr"].raw==="","actual compile-only launch streams empty");

  section="source-and-client-domain-identities";
  const EM=J["export-manifest"],FR=J["final-readback"],PR=J["publication-result"],PS=J["publisher-state"];
  need(SR.status==="PASS_ORIGINAL_SOURCE_RECOVERY_AND_NINE_INVERSES"&&SR.selection==="parent","complete exported source report status and selection");
  equal([SR.logical_files,SR.logical_bytes,SR.parts_before_deduplication],[96,31675941,157],"complete source report counts");
  for(const k of ["native_executed","Torch_executed","cold_build_executed","numerical_qualification"])need(SR[k]===false,"source report nonqualification "+k);
  equal(I.source_domains.parent.source82,E.parent82,"input exact original source82 map");
  equal(I.source_domains.parent.client14,E.parent14,"input exact actual client14 map");
  keys(SR.domains,["parent82","client14"],"two separate source/client domains");
  keys(EM.domains,["parent82","client14"],"two separate manifest domains");
  need(EM.status==="PASS_COMPLETE_IMMUTABLE_SOURCE_DOMAINS"&&EM.repository===ctx.GITHUB_REPOSITORY&&EM.fixed_main_commit===I.main_commit&&EM.fixed_main_tree===I.main_tree&&EM.selection==="parent","manifest exact source authority/context domain");
  equal(EM.context,ctx,"manifest actual context");
  equal(EM.source_index,I.fixed_main_files.source_index,"manifest original whole source index pin");
  equal([EM.logical_files,EM.logical_bytes,EM.parts_before_deduplication,EM.part_bytes,EM.retries],[96,31675941,157,400000,0],"manifest complete domain and split counts");
  for(const k of ["refs_written","native_executed","Torch_executed","cold_build_executed","numerical_qualification"])need(EM[k]===false,"manifest nonqualification "+k);
  observedFact(EM.original_source_report,"source-report","manifest full original source report");
  const uniqueParts=new Map(),domainSummary=[],domainBindings=[];let logicalFiles=0,logicalBytes=0,partCount=0;
  for(const name of ["parent82","client14"]){
    const members=SR.domains[name],manifestMembers=EM.domains[name],expected=name==="parent82"?E.parent82:E.parent14;
    keys(members,Object.keys(expected),name+" full frozen membership");
    keys(manifestMembers,Object.keys(expected),name+" full manifest membership");
    need(Object.keys(members).length===(name==="parent82"?82:14),name+" exact population");
    const domainRoot=B.output+"/candidate/bitmap-cfg/"+(name==="parent82"?"inverse82":"client14");
    let bytes=0,partsInDomain=0;
    for(const rel of Object.keys(expected).sort()){
      need(rel&&!rel.startsWith("/")&&!rel.split("/").includes(".."),"ordinary domain relative path "+rel);
      const f=members[rel],entry=manifestMembers[rel];idShape(f,name+" complete identity "+rel);physical(f,name+" physical fact "+rel);
      equal({bytes:f.bytes,sha256:f.sha256},expected[rel],name+" fixed original byte identity "+rel);
      need(f.path===domainRoot+"/"+rel,name+" actual source path "+rel);equal(entry.original,f,name+" manifest original fact exact "+rel);
      need(Array.isArray(entry.parts)&&entry.parts.length>0,name+" complete segment list "+rel);let pos=0;
      for(const p of entry.parts){idShape(p,name+" part identity "+rel);need(p.offset===pos&&p.bytes>0&&p.bytes<=400000,name+" ordered bounded parts "+rel);pos+=p.bytes;partCount++;partsInDomain++;const prior=uniqueParts.get(p.blob_sha);if(prior)equal(prior,ids(p),"equal repeated source part three identities");else uniqueParts.set(p.blob_sha,ids(p));}
      need(pos===f.bytes,name+" all segment bytes account for full original "+rel);
      if(entry.parts.length===1)equal(ids(entry.parts[0]),ids(f),name+" one part preserves full original identity "+rel);
      logicalFiles++;logicalBytes+=f.bytes;bytes+=f.bytes;
      domainBindings.push({domain:name,path:rel,original:ids(f),parts:entry.parts});
    }
    domainSummary.push({domain:name,files:Object.keys(members).length,bytes,parts:partsInDomain,actual_root:domainRoot});
  }
  equal([logicalFiles,logicalBytes,partCount,uniqueParts.size],[96,31675941,157,149],"all two-domain descriptor sums and part deduplication");
  equal([I.source_domains.parent.logical_files,I.source_domains.parent.logical_bytes],[logicalFiles,logicalBytes],"input full exported population");
  need(Object.keys(E.parent82).some(x=>x.startsWith("client/heptatorch/"))&&Object.keys(E.parent14).every(x=>x.startsWith("heptatorch/")),"historical source client subtree remains separate from actual client14");

  section="publication-and-stopped-readback";
  need(PR.status==="PASS_COMPLETE_IMMUTABLE_SOURCE_PUBLICATION"&&PR.POSTs===150&&PR.GETs===150&&PR.unique_verified_objects===150&&PR.publication_limit_seconds===900&&PR.elapsed_seconds>=0&&PR.elapsed_seconds<900&&PR.refs_written===false&&PR.numerical_qualification===false,"actual complete immutable publication result");
  equal(PR.manifest,row["export-manifest"].identity,"publication result entire manifest identity");
  equal([PR.logical_files,PR.logical_bytes],[96,31675941],"publication complete logical population");
  need(PS.posts===150&&PS.gets===150&&PS.primary===null&&PS.retries===0&&PS.refs_written===false&&PS.receipts.length===300,"publisher full result/no retry/no primary failure");
  const allObjects=new Map(uniqueParts);allObjects.set(row["export-manifest"].identity.blob_sha,row["export-manifest"].identity);
  need(allObjects.size===150,"149 distinct source objects plus entire manifest");
  keys(PS.states,[...allObjects.keys()],"exact publisher state object set");
  keys(PS.verified,[...allObjects.keys()],"exact verified publisher object set");
  for(const [sha,p] of allObjects){need(PS.states[sha]==="WHOLE_READBACK_VERIFIED","complete publisher state "+sha);equal(PS.verified[sha],p,"complete publisher verified identity "+sha);}
  need(FR.status==="PASS_COMPLETE_STOPPED_SOURCE_AND_IMMUTABLE_READBACK"&&FR.all_original_source_bytes_rejoined===true&&FR.new_HTTP_requests===0&&FR.refs_written===false&&FR.native_executed===false&&FR.Torch_executed===false&&FR.numerical_qualification===false,"original final stopped-read result and scope");
  equal([FR.logical_files,FR.logical_bytes,FR.unique_verified_objects],[96,31675941,150],"final complete reported counts");
  for(const [field,role] of [["source_report","source-report"],["manifest","export-manifest"],["result","publication-result"],["publisher_state","publisher-state"]])observedFact(FR[field],role,"final "+field);
  equal(FR.source_report,EM.original_source_report,"same full physical source report fact across final and manifest");
  need(FR.complete_API_response_facts.length===300,"all original response-file facts retained");
  const getObjects=[];
  for(let n=0;n<300;n++){
    const r=PS.receipts[n],post=n%2===0,method=post?"POST":"GET";need(r.ordinal===n&&r.method===method&&r.HTTP_status===(post?201:200)&&r.status==="COMPLETE_FIXED_API_RESPONSE","ordered complete original API receipt "+n);
    idShape(r.complete_response,"API response identity "+n);idShape(r.retained_response,"API retained response identity "+n);
    need(r.response_read_bound===2097153&&r.returned_body_bytes===r.complete_response.bytes&&r.returned_body_bytes<=2097152,"entire bounded API response "+n);
    equal(ids(r.retained_response),r.complete_response,"retained response equals complete response "+n);
    const filename=String(n).padStart(3,"0")+"-"+method+".json";need(r.retained_response.path===filename,"original response basename "+n);
    const fact=FR.complete_API_response_facts[n];equal(ids(fact),r.complete_response,"final readback complete response identity "+n);physical(fact,"final API response "+n);need(fact.path===B.output+"/publication/responses/"+filename,"final API response actual path "+n);
    if(post){need(r.relative==="/git/blobs","only immutable POST endpoint "+n);idShape(r.request_body,"whole POST body identity "+n);}
    else {need(r.request_body===null&&/^\/git\/blobs\/[0-9a-f]{40}$/.test(r.relative),"only full fixed Git blob GET "+n);const sha=r.relative.slice("/git/blobs/".length);need(allObjects.has(sha),"GET corresponds to selected source part or manifest "+n);getObjects.push(sha);}
  }
  equal(getObjects.slice().sort(),[...allObjects.keys()].sort(),"one full GET for each of all 150 unique immutable objects");
  need(getObjects[getObjects.length-1]===row["export-manifest"].identity.blob_sha,"manifest published after all source objects");
  need(I.limits.max_POSTs>=PS.posts&&I.limits.max_GETs>=PS.gets&&I.limits.max_parts===partCount,"observed publication within fixed counts");

  section="implementation-evidence-boundaries";
  const exportRaw=dep["program:export"].raw,rebuildRaw=dep["fixed:rebuild"].raw,supRaw=dep["program:supervisor"].raw;
  need(exportRaw.includes('def read_publication(root, source, output, I, E, bindings):')&&exportRaw.includes('"all_original_source_bytes_rejoined":True')&&exportRaw.includes('"new_HTTP_requests":0'),"whole frozen stopped reader has explicit pure-read result");
  need(exportRaw.includes('def verified_source(root, source, output, I, E, bindings):')&&exportRaw.includes('domains, total, parts = collect_domains(output, E, bindings["selection"])'),"whole original verified-source re-reads all selected domains");
  need(rebuildRaw.includes("timeout=timeout")||rebuildRaw.includes("timeout=900"),"original inner subprocess timeout body present");
  need(rebuildRaw.includes('capture_output=True')&&rebuildRaw.includes('subprocess.run('),"original inner runner records ordinary subprocess results");
  need(supRaw.includes('def execute(command, directory, timeout_seconds, *, cwd, mirror_stderr=True):')&&supRaw.includes('exact-PID-starttime-and-pidfd-signals'),"whole original process supervisor API and stop method");
  const uniqueRead=new Map();for(const p of wholeReads){const q=uniqueRead.get(p.blob_sha);if(q)equal(ids(q),ids(p),"repeated whole source alias identity");else uniqueRead.set(p.blob_sha,p);}
  const inventory=D.rows.map(x=>({role:x.role,path:B.output+"/"+rolePath[x.role],identity:x.identity,frame_parts:x.part_count,json_body:Object.prototype.hasOwnProperty.call(J,x.role),unsafe_integer_lexemes:(unsafe[x.role]||[]).length}));
  return {
    schema:"heptatorch.actual-main-f32-export.observed-review.v1",
    status:"PASS_COMPLETE_CAPTURED_SOURCE_AND_PUBLICATION_OBSERVATION",
    observation_scope:"Existing complete terminal/report observations; no fresh execution, source-body reconstruction, Git-ref write, Actions log or artifact fetch.",
    review_counts:{checks,sections,logical_whole_reads:wholeReads.length,logical_whole_read_bytes:wholeReads.reduce((n,p)=>n+p.bytes,0),unique_whole_bodies:uniqueRead.size,unique_whole_bytes:[...uniqueRead.values()].reduce((n,p)=>n+p.bytes,0),whole_terminal_frames:31,whole_JSON_bodies:20,index_only_frames:0,missing_failure_roles:2,unsafe_integer_tokens:unsafeCount},
    inputs:wholeReads,
    actual:{run:51719462207,job:159882360813,head:ctx.GITHUB_SHA,attempt:1,workflow:dep.workflow.pin,context:ctx,current_checkout:B.repository,frozen_checkout:B.source_checkout,output:B.output,fixed_main_commit:I.main_commit,fixed_main_tree:I.main_tree,capture:FIXED.capture,terminal_manifest:FIXED.manifest,terminal:FIXED.terminal,run_conclusion:rm.conclusion,job_conclusion:jm.conclusion,recorded_steps:jm.steps.map(x=>({number:x.number,name:x.name,status:x.status,conclusion:x.conclusion}))},
    complete_frame_inventory:inventory,
    missing:D.missing,
    exact_integer_policy:{codec:FIXED.codec,original_raw_preserved:true,original_raw_reserialization_used:false,unsafe_numbers_represented_as_exact_decimal_wrappers:true,all_original_unsafe_lexemes:unsafe},
    original_preflight:{complete_current_job:row["current-job"].identity,source_preflight:row["source-preflight"].identity,workflow_preflight:row["workflow-preflight"].identity,program_roles:4,frozen_roles:12,Python_compile_only:11,parent_namespace_reported_files:144,leaf_namespace_reported_files:86},
    process_observations:{full_supervisor:S,full_original_supervisors:1,inner_complete_process_records:["restore-parent","verify-parent"].map(name=>({name,identity:row[name+"-json"].identity,value:J[name+"-json"],stdout_identity:row[name+"-stdout"].identity,stderr_identity:row[name+"-stderr"].identity})),inner_record_limit:"The two original subprocess.run records contain argv, exit and complete streams/EOF; they are not separate d434 PID/stop receipts. The outer full supervisor tracked three PID/starttime identities and reports no remaining descendants.",launches:["prepare","publish","read"].map(name=>({name,exit:J["launch-"+name+"-exit.json"],stdout:row["launch-"+name+"-stdout"].identity,stderr:row["launch-"+name+"-stderr"].identity})),launch_limit:"Publish/read shell exit and full streams are available. No additional full PID/stop receipt or read elapsed-time measurement is invented."},
    original_source_observations:{source_report:row["source-report"].identity,restoration:row["original-restoration"].identity,restored_ledger_files:2113,restored_ledger_bytes:restoredBytes,restored_payload_bodies_read_by_this_review:false,original_report:OR,full_bitmap_cfg_source_verification:proof,all_nine_original_inverse_results:verify,main_counts_are_reported_source_results_not_new_native_qualification:true},
    exported_domain_observations:{selection:"parent",logical_files:96,logical_bytes:logicalBytes,parts_before_deduplication:partCount,distinct_source_part_objects:uniqueParts.size,domains:domainSummary,complete_descriptor_bindings:domainBindings,original_source_body_parts_read_by_this_review:0,body_reconstruction_owned_by_separate_review:true,historical_source_client_subtree_and_actual_client14_are_separate:true},
    immutable_publication_observations:{manifest:row["export-manifest"].identity,result:PR,publisher_state:row["publisher-state"].identity,final_readback:row["final-readback"].identity,verified_object_identities:[...allObjects.values()].sort((a,b)=>a.blob_sha.localeCompare(b.blob_sha)),complete_API_receipts_checked:300,final_API_file_identity_facts_checked:300,complete_HTTP_response_bodies_read_by_this_review:0,all_original_source_bytes_rejoined_reported_by_actual_reader:true,independent_remote_body_reconstruction_claimed:false,only_git_blob_endpoints:true,refs_written:false,new_HTTP_requests_during_original_read:0},
    budget:{original_source_seconds:1800,inner_restore_seconds:900,inner_verify_seconds:900,publication_seconds:900,pure_read_seconds:600,actual_source_elapsed_seconds:S.elapsed_seconds,actual_publication_elapsed_seconds:PR.elapsed_seconds,step_minutes:stepMinutes,explicit_step_sum_minutes:83,job_minutes:90,unmeasured_read_elapsed_seconds:null,limits:I.original_build_limits},
    boundaries:{no_source_body_or_compilation_equivalence_inferred_from_reports:true,no_native_execution:true,no_Torch_execution:true,no_cold_build:true,no_numerical_qualification:true,no_capacity_blocker_closure:true,no_transfer_to_86_or_273f_or_CPU31a:true,no_original_programs_or_refs_changed:true,no_new_tests_or_cases:true,no_new_logs_or_artifacts_fetched:true}
  };
};
