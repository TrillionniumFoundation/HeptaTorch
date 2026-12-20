function replayCold50648097523(config,readRaw,U,G){
  return (async()=>{
    const roster=[], checks=[];
    const need=(ok,label)=>{if(!ok)throw new Error("COLD2 fresh SOURCE: "+label);checks.push({label,status:"PASS"});};
    async function get(p,label){
      const at=roster.length;roster.push(null);
      const slot=checks.length;checks.push(null,null);
      const fixedCheck=(offset,ok,name)=>{if(!ok)throw new Error("COLD2 fresh SOURCE: "+name);checks[slot+offset]={label:name,status:"PASS"};};
      const raw=await readRaw(p.blob_sha);
      fixedCheck(0,typeof raw==="string","entire text returned "+label);
      const actual=U.identity(raw);
      fixedCheck(1,actual.bytes===p.bytes&&actual.sha256===p.sha256&&G(raw,U)===p.blob_sha,"complete immutable identity "+label);
      roster[at]={label,blob_sha:p.blob_sha,...actual};
      return raw;
    }
    const roots=await Promise.allSettled([
      get(config.program,"program"),get(config.input_manifest,"input manifest"),
      get(config.expected_manifest,"expected manifest"),get(config.production_roster,"production roster"),
      get(config.identity_source,"identity source"),get(config.git_source,"Git identity source")]);
    for(let i=0;i<roots.length;i++)need(roots[i].status==="fulfilled","complete independent source fetch "+i);
    const [program,inputManifestRaw,expectedManifestRaw,productionRaw,identityRaw,gitRaw]=roots.map(x=>x.value);
    const pinnedU=new Function(identityRaw)(),pinnedG=new Function("return ("+gitRaw+");")();
    need(pinnedU.identity(program).sha256===U.identity(program).sha256&&pinnedG(program,pinnedU)===G(program,U),"full pinned identity source interfaces");
    async function join(manifest,label){
      need(manifest.schema==="heptatorch.complete-UTF8-source-parts.v1"&&manifest.logical_whole_blob_created===false&&manifest.exact_UTF8_concatenation===true&&manifest.maximum_part_bytes===675000,"bounded complete SOURCE manifest "+label);
      let raw="",at=0;
      for(const p of manifest.complete_part_order){
        need(p.ordinal===at++&&p.character_offset===raw.length&&p.bytes<=675000,"exact ordered SOURCE extent "+label+":"+p.ordinal);
        raw+=await get(p,label+" part "+p.ordinal);
      }
      need(U.identity(raw).bytes===manifest.whole.bytes&&U.identity(raw).sha256===manifest.whole.sha256&&G(raw,U)===manifest.whole.blob_sha,"complete joined SOURCE identity "+label);
      return raw;
    }
    const inputRaw=await join(JSON.parse(inputManifestRaw),"input"),expectedRaw=await join(JSON.parse(expectedManifestRaw),"expected");
    const input=JSON.parse(inputRaw),expected=JSON.parse(expectedRaw);
    const derived=new Function("return ("+program+");")()(input,pinnedU,pinnedG);
    const resultRaw=JSON.stringify(derived,null,2)+"\n";
    need(resultRaw===expectedRaw,"entire188-check result exactly matches fixed output bytes");
    const production=JSON.parse(productionRaw);
    need(production.schema==="heptatorch.original35.cold50648097523.production-roster.v1"&&production.source_only===true&&production.files.length===28,"exact28 production roster");
    need(JSON.stringify(production.files)===JSON.stringify(derived.complete_production_roster),"full ordered production roster equals generated");
    for(let i=0;i<production.files.length;i+=4){
      const block=production.files.slice(i,i+4);
      const settled=await Promise.allSettled(block.map(async p=>({path:p.path,raw:await get(p,"production:"+p.path)})));
      for(let j=0;j<settled.length;j++){
        need(settled[j].status==="fulfilled","complete source batch member "+(i+j));
        const value=settled[j].value;
        need(value.raw===derived.complete_after[value.path],"entire candidate source equals generated "+value.path);
      }
    }
    need(roster.every(x=>x!==null),"complete deterministic read roster");
    need(derived.Python_executed===false&&derived.original_log_read===false&&derived.original_ZIP_read===false&&derived.original_archive_decoded===false&&derived.native_executed===false&&derived.Torch_executed===false,"SOURCE scope preserved");
    return {
      schema:"heptatorch.original35.cold50648097523.receiver.fresh-source-result.v1",
      status:"PASS_COMPLETE_FIXED_SOURCE_REPLAY_ONLY",
      source_checks:derived.source_checks,fresh_checks:checks.length,
      complete_fresh_checks:checks,complete_read_roster:roster,
      complete_output:JSON.parse(expectedManifestRaw).whole,complete_result_byte_equal:true,
      complete_production_files:derived.complete_production_roster,
      original_helpers_unchanged:derived.original_helpers_unchanged,
      original_required_files:derived.complete_contract.required_original_paths,
      original_optional_files:derived.complete_contract.optional_original_paths,
      nested_selector:derived.complete_contract.nested_process_selector,
      original_limits:derived.complete_contract.limits,
      actual_selected_population:null,actual_selected_bytes:null,actual_child_cause:null,
      Python_executed:false,original_log_read:false,original_ZIP_read:false,original_archive_decoded:false,
      native_executed:false,Torch_executed:false,runtime_qualified:false,full_original_qualification:false
    };
  })();
}
