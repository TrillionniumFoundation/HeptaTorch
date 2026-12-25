async function reviewActualObserverLinkAllocation(IO,H) {
  const PINS = {
  "build": {
    "path": "continuation/actual_collector_terminal_recovery_v1/activation-v1360/adb23972e74da7c25ab10e46732772e202634c75/160075660243/extracted/cold-a-build.json",
    "blob_sha": "cbc790592ff26ae7e24e27eb0690f28532951c89",
    "bytes": 914667,
    "sha256": "308f24c36a7e379aa86fc4dee1c051e2b8b20e547cdf5affa3adf2f396928f9b"
  },
  "ready": {
    "path": "continuation/main64_object_layout_observation_v1/linker-source-provenance-v1/READY.json",
    "blob_sha": "1874b773825afde4473cf8166977e958f5ebc6c8",
    "bytes": 13796,
    "sha256": "ecd6de4e757117427a64cb4dea0f2e2a2792e1aebdfbaa75a9effb465512aad6"
  },
  "rootproof": {
    "path": "continuation/main64_object_layout_observation_v1/linker-source-provenance-v1/ROOT_REVIEW.json",
    "blob_sha": "b3ef4165d7c9a13c20715b4d3798d98e2776af57",
    "bytes": 10433,
    "sha256": "b87e875e521efc041550144698d2ae31ab14de12b39cf937fd7c914e2460d6c7"
  },
  "source": {
    "path": "continuation/main64_object_layout_observation_v1/linker-source-provenance-v1/derived/linker-image16.hepta",
    "blob_sha": "bcd4670df2d8f0ba82e4b60140349fb5f3fade51",
    "bytes": 307129,
    "sha256": "cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c"
  },
  "authoring": {
    "path": "continuation/main64_object_layout_observation_v1/linker-source-provenance-v1/origins/HeptaTorch-dd358/tools/current_runtime/entropy_linker/source/linker-authoring.txt",
    "blob_sha": "6564c752eaddd644581cea7f7c249eac20dcb7a0",
    "bytes": 56090,
    "sha256": "771160ccfdde84bec0dc8fafd16de78bf4327add86b0913644dd13d05414b831"
  },
  "filter": {
    "path": "continuation/main64_object_layout_observation_v1/linker-source-provenance-v1/derived/bootstrap-filter-authoring.txt",
    "blob_sha": "8f03b574d2b3788ee8f6ada9b3d60fc159ccd35c",
    "bytes": 3085,
    "sha256": "14177eb5506202d86337f904a8c012c6f744b5551f7c98ccaa372684d885f8f5"
  },
  "source_input": {
    "path": "continuation/main64_object_layout_observation_v1/linker-source-provenance-v1/input.json",
    "blob_sha": "71056b6e4996422052f9d2582519e376030f5ba1",
    "bytes": 25302,
    "sha256": "fcf0f9442f0799240dac55ec5cfa7e98b25d6e6d3f9fc4962d918129471da068"
  },
  "build_source": {
    "path": "continuation/main64_object_layout_observation_v1/linker-source-provenance-v1/origins/HeptaTorch-dd358/tools/current_runtime/linker_image16_v1/build.py",
    "blob_sha": "b5a51f2109bd77a11db63616e85049121b5f287e",
    "bytes": 9323,
    "sha256": "5d12806ee570c31a90a4a1e28425d8279245ad9f79580a8adc94bb4b2d922d29"
  },
  "observer_builder": {
    "path": "continuation/main64_object_layout_observation_v1/after/build.py",
    "blob_sha": "05c905dc494c80cd29ef143ac721addff902dcb0",
    "bytes": 26732,
    "sha256": "29fd3a6354f10dcc182a31fa34181e58a5fb09eeb6f864eadfd2cccb9c694406"
  },
  "inspector": {
    "path": "continuation/main_f32_actual_source_recovery_v1/parts/1212da145674c3dd3f2afcd319d02a38b5cf9bc6.txt",
    "blob_sha": "1212da145674c3dd3f2afcd319d02a38b5cf9bc6",
    "bytes": 4962,
    "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
  },
  "image16_source_helper": {
    "path": "continuation/main64_object_layout_observation_v1/linker-source-provenance-v1/origins/HeptaTorch-dd358/tools/current_runtime/linker_image16_v1/source.py",
    "blob_sha": "e2dd816ac224acbaa8cbf087d02c6c7fdf3bfa3a",
    "bytes": 4069,
    "sha256": "399657c88437e56e56785134c3a11c0db166d0f153846253e15e5b29d9c67598"
  },
  "native_lock": {
    "path": "continuation/main64_object_layout_observation_v1/linker-source-provenance-v1/origins/HeptaTorch-dd358/tools/current_runtime/linker_image16_v1/native-lock.json",
    "blob_sha": "a5974ca69a5be6ad7e48571df7030a71f22c9d57",
    "bytes": 1029,
    "sha256": "90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38"
  },
  "bootstrap": {
    "path": "continuation/main64_object_layout_observation_v1/linker-source-provenance-v1/derived/bootstrap.py",
    "blob_sha": "c90017e373300d2668386018e1218b62df8a9b12",
    "bytes": 11826,
    "sha256": "a548f0c29660ddf14cf75b7c2345313315d793c78d246e4ab3a3eeadba644ac5"
  },
  "startup": {
    "path": "continuation/main64_object_layout_observation_v1/linker-source-provenance-v1/origins/HeptaTorch-dd358/tools/stack_budget/startup.py",
    "blob_sha": "c5760b4186be79aa1af71bda1675753cdc975e5c",
    "bytes": 6007,
    "sha256": "89e57b1da4b00e239a456595d88d7bd9a83cfad22ff4d2584a5ea584f3cb460a"
  }
};
  const EXPECTED_FUNCTIONS = {
  "f0": {
    "blob_sha": "fb3e2d08a80e5a6406187e4b08b4fc71dd92a9b6",
    "bytes": 16803,
    "sha256": "62e63fdae53ee09f46ea214ab0f095be8d3d16e0fe6abe559081106098a8da1e"
  },
  "f1": {
    "blob_sha": "a83bd6e38e6f31c04aa459b86d9bb39f5f0aedd1",
    "bytes": 33357,
    "sha256": "1154c42ad1586a488b6ba1b3c1aa495b4381f9291e0655c7a878db3ba8226e6a"
  },
  "f10": {
    "blob_sha": "417fef7c68c34ca33b49794a8814b84baa0a834c",
    "bytes": 424,
    "sha256": "485d50674708f6b8b583edb3b12fae3796720158232649738d4b1050c956901a"
  },
  "f11": {
    "blob_sha": "0dcf5b88d0ee4f4756e8fb139d6b41be82bda2aa",
    "bytes": 285,
    "sha256": "6755bde6612e88a7631d567af8dda6cb609395c0098f4b3a9fdfb51e7841944c"
  }
};
  let checks=0; const inputs=[],raws={};
  function need(ok,message){checks++;if(!ok)throw new Error(message);}
  function same(a,b,message){need(JSON.stringify(a)===JSON.stringify(b),message);}
  for(const [role,pin] of Object.entries(PINS)){
    const raw=await IO.read(pin);need(typeof raw==="string","whole UTF8 "+role);
    const actual=H.identity(raw);
    same(actual,{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256},"three identities "+role);
    inputs.push({role,...pin});raws[role]=raw;
  }
  const report=JSON.parse(raws.build),lock=JSON.parse(raws.native_lock);
  need(report.schema==="heptatorch.complete-runtime-build.v1","actual build schema");
  need(report.status==="FAIL" && report.error_type==="ValueError"
       && report.error==="native tool refused: link","actual native link refusal retained");
  need(report.linker_sha256===lock.native.sha256
       && lock.entropy_source_sha256===PINS.source.sha256
       && lock.source_helper_sha256===PINS.image16_source_helper.sha256,
       "actual reported linker, original content lock and complete source agree");
  need(lock.image_bytes===16777216 && lock.input_bytes===33554432
       && lock.workspace_bytes===33554432 && lock.stack_bytes===8388608,
       "original fixed limits");
  const fs={},matches=[...raws.source.matchAll(/^fn ([^(]+)\(/gm)];
  for(let i=0;i<matches.length;i++)fs[matches[i][1]]=raws.source.slice(matches[i].index,
       i+1<matches.length?matches[i+1].index:raws.source.length);
  need(matches.length===44&&Object.keys(fs).length===44,"whole fixed linker inventory");
  for(const [name,pin]of Object.entries(EXPECTED_FUNCTIONS))same(H.identity(fs[name]),pin,"complete relevant function "+name);
  function one(raw,fragment,label){
    need(raw.split(fragment).length===2,"unique complete source fragment "+label);
  }
  function value(fn,variable){
    const pattern=new RegExp("^  "+variable+':u64 = const\\(\\) \\{"value":([0-9]+)\\}$',"gm");
    const rows=[...fn.matchAll(pattern)];need(rows.length===1,"one integer "+variable);return BigInt(rows[0][1]);
  }
  const initial=value(fs.f0,"v180"),nonwritableField=value(fs.f0,"v179"),
        cap=value(fs.f1,"v938"),maxObjects=value(fs.f0,"v83");
  need(initial===4096n&&nonwritableField===40n&&cap===16777216n&&maxObjects===64n,
       "f0 initializes image offset4096 and f1 cap16MiB");
  one(fs.f0,'  v181:u64 = call(v168,v179,v180) {"function":"f15"}\n',"f0 writes initial cursor");
  one(fs.f0,'  v187:u64 = call(v166,v168) {"function":"f1"}\n',"f0 objects call");
  one(fs.f0,'  branch v188 b25(v166,v167,v168) b26(v166,v167,v168,v170)\n',"f1 false leads f0 b25");
  one(fs.f1,'  v935:u64 = select(v933,v934,v929)\n',"40/48 field selection");
  one(fs.f1,'  v937:u64 = call(v936,v926) {"function":"f11"}\n',"actual alignment helper");
  one(fs.f1,'  v939:bool = compare.gt(v937,v938)\n  v940:u64 = int.sub.wrap(v938,v937)\n  v941:bool = compare.gt(v925,v940)\n  v942:bool = bool.or(v939,v941)\n',"exact two capacity predicates");
  one(fs.f1,'  branch v942 b68(v911,v912) b69(v911,v912,v913,v914,v915,v916,v917,v919,v920,v921,v922,v923,v925,v927,v935,v937)\n',"capacity failure route");
  one(fs.f1,'  v1483:u8 = buffer.load(v1437,v1482)\n  v1484:u64 = int.cast(v1483) {"mode":"wrap"}\n  v1485:u64 = const() {"value":0}\n  v1486:bool = compare.ne(v1484,v1485)\n',"actual first linked string byte check");
  one(raws.observer_builder,'views.append(view); objects.append(obj)',"same immutable object list as observed rows");
  one(raws.observer_builder,'request = b"HIACGS01" + struct.pack("<3Q", len(objects), 4, 0) + b"step"\n'
      +'            request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)',
      "complete original request framing and object order");
  one(raws.observer_builder,'report["units"][-1]["object_layout_observation"] = observe_object_layout(name, obj, view)',
      "observations use actual same objects");
  one(raws.observer_builder,'record.update(elapsed_seconds=time.monotonic() - started, stdout_bytes=len(stdout),\n'
      +'                      stdout_sha256=sha(stdout), stderr_bytes=len(stderr), stderr_sha256=sha(stderr))\n'
      +'        save()\n'
      +'        require(process.returncode == 0 and not stderr, "native tool refused: " + label)',
      "actual exit and complete streams saved before refusal");
  one(raws.bootstrap,'INPUT_BYTES, IMAGE_BYTES, WORK_BYTES, STACK_BYTES = 32 << 20, 16 << 20, 32 << 20, 8 << 20',
      "fixed filter construction budgets");
  one(raws.startup,"prefix, hole = namespace['template'](output_bytes=io_bytes, workspace_bytes=workspace_bytes)",
      "filter output buffer is32MiB, separate from16MiB image gate");
  one(raws.filter,"emit('83 f8 fe');branch('0f 84','space')\n"
      +"    emit('3d');word(output_bytes);branch('0f 87','invalid')",
      "space status checked before invalid status");
  one(raws.filter,"(('success',0),('invalid',2),('space',3),('io',4),('usage',64))",
      "fixed original filter exit statuses");
  need(report.units.length===64&&report.processes.length===65,"actual64 compilers and one link");
  const link=report.processes[64];
  need(link.name==="link"&&link.started===true&&link.exit_code===2&&link.stdout_EOF===true
       &&link.stderr_EOF===true&&link.stdout_bytes===0&&link.stderr_bytes===0,"actual link normal exit2 with both empty streams");
  need(link.input_bytes<=report.limits.link_bytes&&report.limits.link_bytes===33554432,"actual request within32MiB");
  need(report.limits.image_bytes===Number(cap),"actual original image cap");
  need(report.stack.maximum_path_bytes===475664
       &&report.stack.maximum_path_bytes<report.limits.stack_path_bytes
       &&report.stack.required_stack_bytes===479760,"actual path stack fits original bound");
  const empty=H.identity("").sha256;
  need(link.stdout_sha256===empty&&link.stderr_sha256===empty,"actual empty stream hashes");
  function decimal(v,label){need(typeof v==="string"&&/^(0|[1-9][0-9]*)$/.test(v),label);return BigInt(v);}
  function unsigned(v,label){need(Number.isSafeInteger(v)&&v>=0,label);return BigInt(v);}
  function hex(raw,n,label){need(typeof raw==="string"&&raw.length===2*n&&/^[0-9a-f]*$/.test(raw),label);return raw;}
  function le(raw,at,n){let v=0n;for(let j=0;j<n;j++)v|=BigInt(parseInt(raw.slice((at+j)*2,(at+j+1)*2),16))<<BigInt(8*j);return v;}
  function within(total,offset,size){return size<=total&&offset<=total-size;}
  function align(cursor,a){return (cursor+a-1n)&(-a);}
  const allocations=[],objects=[],unknownNullBytes=[],observedKinds={},observedFlags={};
  let pos=36n,globalSections=0n,globalSymbols=0n,cursor=initial,writable=0n,
      zeroCursor=0n,sumText=0n,first=null;
  for(let i=0;i<report.units.length;i++){
    const row=report.units[i],obs=row.object_layout_observation,proc=report.processes[i],name=row.name;
    need(proc.name===name&&proc.started===true&&proc.exit_code===0&&proc.stdout_EOF===true
         &&proc.stderr_EOF===true&&proc.stderr_bytes===0&&proc.stderr_sha256===empty,"actual complete compiler "+name);
    need(row.compiler_exit===0&&row.compiler_stderr_bytes===0&&row.object_bytes===proc.stdout_bytes
         &&row.object_sha256===proc.stdout_sha256,"actual object and process agree "+name);
    need(obs.schema==="heptatorch.complete-object-elf-layout-observation.v1"
         &&obs.status==="OBSERVED_COMPLETE_OBJECT_ELF_LAYOUT"&&obs.name===name,"complete layout observation "+name);
    need(obs.whole_object_identity_observed===true&&obs.whole_identity_matches_stack_inspector===true
         &&obs.all_declared_section_headers_observed===true&&obs.section_table_ends_at_object_end===true,
         "all original observation completeness flags "+name);
    need(obs.linker_rejection_classified===false&&obs.native_image_size_inferred===false,
         "original observer did not claim a reject site "+name);
    need(obs.object.bytes===row.object_bytes&&obs.object.sha256===row.object_sha256
         &&obs.fixed_stack_inspector.object_sha256===row.object_sha256
         &&obs.fixed_stack_inspector.source_sha256===row.source_sha256,"whole object identities inside report "+name);
    const size=unsigned(row.object_bytes,"object bytes "+name),hx=hex(obs.header_prefix_hex,64,"ELF header "+name);
    need(size>=64n&&size<=1048576n,"whole object original cap "+name);
    const start=pos+8n,end=start+size;
    need(within(BigInt(link.input_bytes),pos,8n)&&within(BigInt(link.input_bytes),start,size),
         "source-constructed length framing bounds "+name);
    need(le(hx,0,7)===282584257676671n&&[0n,3n].includes(le(hx,7,1))&&le(hx,8,1)===0n,
         "f1.b9-b16 ELF ident "+name);
    need(le(hx,16,8)===4299030529n&&le(hx,24,8)===0n&&le(hx,32,8)===0n,
         "f1.b17-b22 type machine version entry phoff "+name);
    need(le(hx,48,4)===0n&&le(hx,52,2)===64n&&le(hx,56,2)===0n&&le(hx,58,2)===64n,
         "f1.b23-b30 remaining header gates "+name);
    const table=le(hx,40,8),count=le(hx,60,2),strings=le(hx,62,2);
    const headerMap=[["e_type",16,2],["e_machine",18,2],["e_version",20,4],["e_entry",24,8],
       ["e_phoff",32,8],["e_shoff",40,8],["e_flags",48,4],["e_ehsize",52,2],["e_phentsize",54,2],
       ["e_phnum",56,2],["e_shentsize",58,2],["e_shnum",60,2],["e_shstrndx",62,2]];
    for(const [key,at,n]of headerMap)need(le(hx,at,n)===BigInt(obs.header[key]),"header hex/value "+name+" "+key);
    need(obs.header.ident_hex===hx.slice(0,32),"ident whole bytes agree "+name);
    need(count>0n&&count<=4096n-globalSections&&strings<count&&table>=64n&&within(size,table,count*64n),
         "f1.b31-b40 complete section table and cumulative budget "+name);
    need(count===9n&&obs.section_headers.length===9&&obs.section_headers_end_offset===size.toString(),
         "all9 actual section headers "+name);
    const localSections=[],beforeSections=globalSections,beforeSymbols=globalSymbols;
    let seenSym=0,localSymbols=0n;
    for(let j=0;j<obs.section_headers.length;j++){
      const s=obs.section_headers[j],sh=hex(s.header_hex,64,"section header "+name+" "+j);
      const fields=[["sh_name",0,4],["sh_type",4,4],["sh_flags",8,8],["sh_addr",16,8],["sh_offset",24,8],
        ["sh_size",32,8],["sh_link",40,4],["sh_info",44,4],["sh_addralign",48,8],["sh_entsize",56,8]];
      for(const [key,at,n]of fields)need(le(sh,at,n)===BigInt(s[key]),"section hex/value "+name+" "+j+" "+key);
      need(s.index===j&&decimal(s.header_file_offset,"section position")===table+BigInt(j)*64n,
           "ordered section header file positions "+name);
      const kind=s.sh_type,flags=decimal(s.sh_flags,"flags"),offset=decimal(s.sh_offset,"offset"),
            extent=decimal(s.sh_size,"extent"),rawAlign=decimal(s.sh_addralign,"alignment"),
            a=rawAlign===0n?1n:rawAlign;
      observedKinds[kind]=(observedKinds[kind]||0)+1;
      observedFlags[s.sh_flags]=(observedFlags[s.sh_flags]||0)+1;
      if(j===0)need(/^0{128}$/.test(sh),"f1.b45-b51 entire null section");
      need(kind===8||within(size,offset,extent),"f1.b52-b53 complete file section extent "+name);
      need(a<=4096n&&(a&(a-1n))===0n,"f1.b54-b55 power of two bounded alignment "+name);
      need(s.allocated===((flags&2n)!==0n)&&s.writable===((flags&1n)!==0n)
           &&s.executable===((flags&4n)!==0n)&&s.NOBITS===(kind===8),"flags decoded exactly "+name);
      need(kind!==8&&s.file_bytes===Number(extent),"actual all sections file backed "+name);
      if(kind===7&&(flags&2n)!==0n)throw new Error("allocated NOTE requires unobserved body, outside this report");
      if((flags&2n)!==0n){
        need([1,8].includes(kind)&&(flags&18446744073709551608n)===0n&&(flags&5n)!==5n
             &&!(kind===8&&(flags&4n)!==0n),"f1.b64-b66 allocated kind/flags gate "+name);
        need(kind===1&&flags===6n&&s.name_hex==="2e74657874"&&s.name_ascii_escaped===".text"&&a===16n,
             "each actual allocated section is .text16");
        const field=(flags&1n)!==0n?48:40,old=field===40?cursor:writable,at=align(old,a),after=at+extent;
        const capacityReject=at>cap||extent>cap-at;
        const item={ordinal:i+1,name,section_index:j,section_name:s.name_ascii_escaped,
          cursor_field:field,cursor_before:old.toString(),alignment:a.toString(),aligned_start:at.toString(),
          extent:extent.toString(),end:after.toString(),remaining_at_start:(cap-at).toString(),
          capacity_reject:capacityReject,excess_bytes:(after>cap?after-cap:0n).toString(),
          source_route:capacityReject?"f1.b67 -> b68 -> f0.b25 -> filter.invalid(exit2)":"f1.b67 -> b69",
          hypothetical_after_prior_capacity_failure:first!==null};
        if(capacityReject&&first===null)first=item;
        allocations.push(item);localSections.push(s);
        if(field===40)cursor=after;else writable=after;
        zeroCursor=align(zeroCursor,a)+extent;sumText+=extent;
      }
      if(kind===2){
        seenSym++;need(seenSym===1&&flags===0n&&BigInt(s.sh_entsize)===24n
           &&extent!==0n&&extent%24n===0n,"f1.b71-b81 unique canonical symtab shape "+name);
        need(BigInt(s.sh_link)<count,"f1.b82-b83 linked strtab index "+name);
        const st=obs.section_headers[s.sh_link];
        need(st.sh_type===3&&st.sh_flags==="0"&&BigInt(st.sh_size)>0n
             &&within(size,BigInt(st.sh_offset),BigInt(st.sh_size)),"f1.b84-b90 linked string table header "+name);
        localSymbols=extent/24n;
        need(localSymbols<=32768n-globalSymbols&&BigInt(s.sh_info)<=localSymbols,
             "f1.b94-b97 cumulative symbol budget and local boundary "+name);
        if(first===null)unknownNullBytes.push({ordinal:i+1,name,section_index:s.sh_link,
          section_offset:st.sh_offset,section_bytes:st.sh_size,payload_sha256:st.file_payload_sha256,
          source_block:"f1.b91 -> b92/b93",required_first_byte_hex:"00",observed_first_byte_hex:null,
          whole_payload_read_by_this_review:false});
      }
      need(kind!==9||extent===0n,"f1.b99-b100 nonempty REL not present "+name);
    }
    need(seenSym===1,"f1.b44/b102 exactly one symtab "+name);
    same(obs.allocated_sections,localSections,"all allocated sections preserved "+name);
    need(obs.allocated_section_count===1,"one allocated section each "+name);
    objects.push({ordinal:i+1,name,object:obs.object,object_offset:start.toString(),object_end:end.toString(),
       source_sha256:row.source_sha256,section_count:count.toString(),
       cumulative_sections_before:beforeSections.toString(),symbol_count:localSymbols.toString(),
       cumulative_symbols_before:beforeSymbols.toString()});
    globalSections+=count;globalSymbols+=localSymbols;pos=end;
  }
  need(pos===BigInt(link.input_bytes),"f1 final framing position predicted from actual object lengths");
  need(pos===20702796n&&report.units.reduce((n,u)=>n+u.object_bytes,0)===20702248,
       "actual20702248 object bytes plus548 framing bytes");
  need(globalSections===576n&&globalSymbols===8253n,"actual whole header inventories");
  need(first&&first.ordinal===63&&first.name==="normalization_activation_interop_low_r46_v1"
       &&first.aligned_start==="16702896"&&first.extent==="132068"&&first.remaining_at_start==="74320"
       &&first.excess_bytes==="57748","first exact capacity failure reconstructed");
  need(unknownNullBytes.length===62,"precise leading-string-byte evidence gap before first capacity failure");
  need(cursor===16874851n&&zeroCursor===16870755n&&sumText===16870305n&&writable===0n,
       "all actual text extents, padding and initial page distinguished");
  need(allocations.slice(0,62).every(x=>!x.capacity_reject)&&allocations[62].capacity_reject,
       "no earlier capacity failure");
  const later=allocations[63];need(later.name==="owners"&&later.hypothetical_after_prior_capacity_failure===true,
       "owners projection is not reached after a capacity rejection");
  const gateInventory=[
    {order:1,scope:"filter before f0",gate:"argc==1, mappings/read/mprotect success, request <=32MiB",basis:"Complete fixed filter/startup/bootstrap source; other exits are64/4/3. No new native execution.",status:"SOURCE_BOUND_NOT_REEXECUTED"},
    {order:2,scope:"f0.b0-b23",gate:"workspace>=32MiB; request32..32MiB; HIACGS01/reserved0/count1..64/name exactly step",basis:"Exact fixed builder construction and actual process input length20702796; whole20.7MiB request body was not read.",status:"SOURCE_CONSTRUCTION_AND_ACTUAL_LENGTH"},
    {order:3,scope:"f1.b2-b40 for each reached object",gate:"length framing, full ELF header, section table bounds and accumulated section count",basis:"Actual64 object lengths,64 whole64-byte ELF headers,576 whole64-byte section headers; exact framed construction.",status:"ALL_OBSERVED_HEADER_PREDICATES_PASS"},
    {order:4,scope:"f1.b45-b66 for each reached section",gate:"null section all zero, file extent, normalized power-of-two alignment, allocated NOTE/kind/flags",basis:"All actual header bytes decoded. No allocated NOTE, no NOBITS; only .text PROGBITS flags6 align16.",status:"ALL_OBSERVED_HEADER_PREDICATES_PASS"},
    {order:5,scope:"f1.b71-b90,b94-b103 after prior objects .text",gate:"one symtab, flags0/entsize24/nonzero divisible extent, linked STRTAB shape/range, accumulated symbols/local boundary, no nonempty SHT_REL",basis:"All64 section tables, total8253 symbols<32768; prior62 cumulative8173.",status:"ALL_OBSERVED_HEADER_PREDICATES_PASS"},
    {order:6,scope:"f1.b91-b93 in first62 objects",gate:"byte at linked .strtab start must equal0",basis:"Only section SHA/extent are preserved in this report; observer and fixed stack inspector do not expose or independently assert this byte.",status:"UNOBSERVED_62_BYTES"},
    {order:7,scope:"f1.b67-b68, object63 section1",gate:"aligned_start >16777216 or extent >16777216-aligned_start",basis:"Observed low.text extent132068 and exact source allocation cursor16702896 leave74320.",status:"CAPACITY_REJECTS_IF_REACHED"},
    {order:8,scope:"f1 remaining object63 sections, object64; then f0.b26 onward",gate:"remaining object checks, final page/data bound, symbols, module/stack contracts, entry, relocations",basis:"Occur after first capacity rejection in this reconstruction; not earlier explanations of that reconstructed path.",status:"NOT_REACHED_IF_CAPACITY_PATH_IS_TAKEN"}
  ];
  return {
    schema:"heptatorch.actual-observer-link-allocation-analysis.v1",
    status:"PASS_COMPLETE_OBSERVED_LAYOUT_AND_FIXED_SOURCE_ANALYSIS",
    scope:"Read-only fixed-source and actual complete build-report analysis; no linker execution, old entry replay, raw request/object reconstruction, new tests, limit changes or qualification.",
    checks,whole_input_count:inputs.length,whole_input_bytes:inputs.reduce((n,p)=>n+p.bytes,0),inputs,
    actual:{build:PINS.build,functions:report.functions,blocks:report.blocks,instructions:report.instructions,
      units:64,compiler_processes_exit0:64,link_process:link,image_limit:report.limits.image_bytes,
      object_bytes_sum:20702248,framing_bytes:548,link_request_body_whole_read:false,
      maximum_path_stack_bytes:report.stack.maximum_path_bytes,stack_path_limit:report.limits.stack_path_bytes},
    source_contract:{source:PINS.source,functions:EXPECTED_FUNCTIONS,initial_nonwritable_cursor:"4096",
      initial_writable_cursor:"0",nonwritable_field:40,writable_field:48,image_cap:"16777216",
      filter_input_buffer_bytes:33554432,filter_output_buffer_bytes:33554432,filter_workspace_bytes:33554432,
      order:"original builder units order -> same in-memory objects list -> framed object order -> increasing ELF section index",
      no_sort_or_reorder_by_linker:true,alignment:"(cursor + align - 1) & (-align), align0 normalized to1",
      capacity_check:"out >16777216 OR extent >16777216-out",
      capacity_return_chain:"f1.b68 returns0; f0.b25 returnsu32 4294967295; filter maps value above32MiB to exit2",
      f0_final_page_or_data_overflow_exit:3,original_allocation_limits_unchanged:true},
    first_capacity_rejection:first,
    observed_header_totals:{sections:576,symbols:8253,kinds:observedKinds,flags:observedFlags,
      all_observed_pre_capacity_header_predicates_pass:true,allocated_sections:64,writable_allocated_sections:0},
    complete_order_and_allocations:allocations,complete_object_header_inventory:objects,
    all_sections_projection_not_executed:{text_bytes:sumText.toString(),
      inter_section_padding_bytes:(zeroCursor-sumText).toString(),zero_start_extent:zeroCursor.toString(),
      actual_source_start_extent:cursor.toString(),excess_over_image_cap:(cursor-cap).toString(),
      page_aligned_end:align(cursor,4096n).toString(),page_aligned_excess:(align(cursor,4096n)-cap).toString(),
      explanation:"Object64 and all-section final totals are arithmetic projections; the fixed source returns during object63 if earlier unobserved byte gates pass."},
    ordered_gate_inventory:gateInventory,
    missing_pre_capacity_payload_bytes:unknownNullBytes,
    conclusions:{layout_cannot_succeed_under_fixed_linker_image_limit:true,
      first_capacity_failure_is_object63_low_text:true,
      exact_actual_first_executed_rejection_proven:false,
      earlier_unobserved_strtab0_failure_remains_possible:true,
      report_or_exit2_alone_does_not_supply_branch_trace:true,
      after_allocation_symbol_module_stack_and_relocation_gates_are_not_prior_to_this_capacity_point:true,
      actual_binary_or_request_reexecuted:false,whole_object_payloads_read_in_this_review:0,
      historical_source_binding_replayed:false,limits_changed:false,native_qualification_transferred:false},
    independence:"Author of earlier cold workflows and observer outer wiring; this report is a new limited observed-layout/source diagnosis, not an independent review of those authoring components."
  };
}
