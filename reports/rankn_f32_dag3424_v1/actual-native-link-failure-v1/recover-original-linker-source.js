function recoverPinnedImage16Linker(sources, actualBuildRaw, identity, parseJson, H) {
 const need=(v,m)=>{if(!v)throw Error("original image16 source: "+m);};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const original=sources["tools/current_runtime/entropy_linker/source/linker.hepta"].content;
 const helper=sources["tools/current_runtime/linker_image16_v1/source.py"].content;
 const lock=parseJson(sources["tools/current_runtime/linker_image16_v1/native-lock.json"].content).value;
 const actual=parseJson(actualBuildRaw).value;
 need(identity(original).sha256===lock.original_entropy_source_sha256&&identity(helper).sha256===lock.source_helper_sha256,"entire original linker source and exact nine-edit helper");
 const rows=[...helper.matchAll(/^    \("(f\d+)", "(v\d+)", (\d+), (\d+), "([^"]+)"\),$/gm)].map(m=>({function:m[1],variable:m[2],original:Number(m[3]),replacement:Number(m[4]),purpose:m[5]}));
 need(rows.length===9,"all nine exact fixed original edits");
 const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
 need(same(canon(rows),canon(actual.entropy_changes)),"actual rebuilt linker retained all exact original source changes");
 const definitions=raw=>Object.fromEntries([...raw.matchAll(/^fn (\w+)\([^\n]*\n[\s\S]*?^end\n/gm)].map(m=>[m[1],m[0]]));
 const before=definitions(original);need(Object.keys(before).length===44,"all44 complete original functions");
 const after={...before},instruction=(v,n)=>"  "+v+':u64 = const() {"value":'+n+"}\n";
 for(const row of rows){const old=instruction(row.variable,row.original),replacement=instruction(row.variable,row.replacement);need(after[row.function].split(old).length===2&&!after[row.function].includes(replacement),"unique original nine-constant function site");after[row.function]=after[row.function].replace(old,replacement);}
 const changed=Object.keys(before).filter(n=>before[n]!==after[n]);need(same(changed,["f0","f1","f5"]),"only original three bounded source functions");
 const tx=H.transaction(original);
 for(const name of changed)tx.replace(before[name],after[name],"whole original image16 source function "+name);
 const derived=tx.get(),ledger=tx.finish("pinned-image16-linker.hepta");
 need(identity(derived).sha256===lock.entropy_source_sha256&&identity(derived).sha256===actual.entropy_source_sha256,"entire source equals actual rebuilt image16 source");
 need(actual.native_sha256===lock.native.sha256&&actual.native_bytes===lock.native.bytes&&actual.status==="PASS_NATIVE_IMAGE16_LINKER_BUILD_ONLY"&&actual.all_inputs_unchanged===true,"actual successful rebuild of the fixed tool without application success");
 const needles=[':u64 = const() {"value":32768}\n',':u64 = const() {"value":4294967295}\n'];
 const f5=after.f5,relocationCap=[...f5.matchAll(/^  (v\d+):u64 = const\(\) \{"value":32768\}$/gm)].map(m=>({variable:m[1],offset_in_complete_f5:m.index}));
 need(relocationCap.length===1,"original single relocation-count cap retained");
 return{schema:"heptatorch.a0eb-link-failure.original-image16-source-binding.v1",status:"PASS_EXACT_ORIGINAL_IMAGE16_SOURCE_RECOVERY_ONLY",original:identity(original),derived:identity(derived),complete_function_count:44,changed_functions:changed,unchanged_functions:Object.keys(before).filter(n=>!changed.includes(n)),
  exact_original_nine_edits:rows,complete_source_derivation:ledger,complete_inverse:H.replay(original,ledger.ledger,derived),
  actual_rebuilt_tool:lock.native,actual_original_rebuild_report:identity(actualBuildRaw),
  original_native_budgets:{input_bytes:lock.input_bytes,image_bytes:lock.image_bytes,workspace_bytes:lock.workspace_bytes,stack_bytes:lock.stack_bytes},
  original_relocation_cap:32768,relocation_cap_complete_function:identity(f5),relocation_cap_sites:relocationCap,
  actual_relocation_count_received:false,actual_link_failure_cause_identified:false,native_reexecuted:false,qualification:"HOLD"};
}