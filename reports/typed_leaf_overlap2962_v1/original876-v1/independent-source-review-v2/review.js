function reviewOriginal876(inputs, h) {
  const need=(ok,msg)=>{if(!ok)throw new Error(msg);};
  const ident=s=>({bytes:h.utf8(s).length,sha256:h.sha256(h.utf8(s)),git_sha:h.gitsha(h.utf8(s))});
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const ascii=s=>{need([...s].every(c=>c.charCodeAt(0)<128),"ASCII exact-offset source");return s;};
  const occurrence=(s,p)=>{need(p.length>0,"nonempty edit");return s.split(p).length-1;};
  function inverse(s, edits) {
    for (const e of [...edits].reverse()) {
      if (e.after_offsets) {
        need(e.after_offsets.length===e.count,"complete inverse positions");
        for(const at of [...e.after_offsets].reverse()){
          need(s.slice(at,at+e.after.length)===e.after,"exact inverse position");
          s=s.slice(0,at)+e.before+s.slice(at+e.after.length);
        }
      } else {
        need(occurrence(s,e.after)===e.count,"complete inverse multiplicity");
        s=s.split(e.after).join(e.before);
      }
    }
    return s;
  }
  function forward(s, edits) {
    for (const e of edits) {
      need(occurrence(s,e.before)===e.count,"complete forward multiplicity");
      s=s.split(e.before).join(e.after);
    }
    return s;
  }
  function constant(driver,name) {
    const m=driver.match(new RegExp("^"+name+"\\s*=\\s*['\"]([A-Za-z0-9+/=]+)['\"]","m"));
    need(m,"fixed encoded driver constant "+name);
    const b=h.from64(m[1]);let out="";
    for(let n=0;n<b.length;n+=8192)out+=String.fromCharCode(...b.subarray(n,n+8192));
    return ascii(out);
  }
  const fixed={
    payload:[248943,"e6a9099a4155f08bb22c93dff7206dbf880c3ef18ea6d68347af88afaf5728b3","5c1d6ecd44b826f5ecfa2508db9a04ee36a494aa"],
    preparer:[6563,"4acf95c4130920249e58f29ea207a6ba7e5bf2c413f8ed519bb6f0117b222df0","aaa027cef84c75796f60e74c030a56475790af6c"],
    driver:[352430,"f24ab1da4b125d4227c9343508ef8aafca67736e6120713c70bb91caa428be39","4a5870894c76a2209734b6a510505ad5eb7d298a"],
    "old-preparer":[6588,"a0c7eac7a60734908c70525c79af108bd7de6ebccdcfb3f60ef1e9e60fe2ad47","8749e53e06f86071024393c958eae98d9939d37b"]
  };
  const source_pins={};
  for(const [name,[bytes,sha256,git_sha]]of Object.entries(fixed)){
    ascii(inputs[name]);const got=ident(inputs[name]);
    need(same(got,{bytes,sha256,git_sha}),"entire fixed source "+name);
    source_pins[name]=got;
  }
  need(constant(inputs.driver,"PAYLOAD_B64")===inputs.payload,"entire driver payload bytes");
  need(constant(inputs.driver,"PREPARER_B64")===inputs.preparer,"entire driver preparer bytes");
  const prepInverse=JSON.parse(constant(inputs.driver,"INVERSE_B64"));
  need(inverse(inputs.preparer,prepInverse.edits)===inputs["old-preparer"],"whole preparer inverse");
  need(forward(inputs["old-preparer"],prepInverse.edits)===inputs.preparer,"whole preparer forward");
  const payload=JSON.parse(inputs.payload),members=[];
  need(Object.keys(payload).length===25,"all fixed 25 members");
  for(const [path,row]of Object.entries(payload)){
    ascii(row.text);const got=ident(row.text);
    need(got.bytes===row.bytes&&got.sha256===row.sha256,"whole member "+path);
    members.push({path,...got});
  }
  const oldPrefix="tests/typed_view_public_state2939_v1/inherited/";
  const newPrefix="tests/typed_leaf_overlap2962_v1/inherited/";
  const derivation=JSON.parse(payload[newPrefix+"complete-source-derivation.json"].text);
  const rows=[];
  const fixedOld={
    "native32.py":"fb512c01c96cf7999e50475be00a795caa410e7c",
    "native24.py":"95d9499accb58582b5e13f47d9a317f95a141c82",
    "run-four.py":"30c0f1230a0ef872d200febb9a5c36ba702811ce",
    "original816/prepare-inputs.py":"9f432604e9d56b34cedea537657f127fa7e54e78",
    "original816/run.py":"91dab06434ded99e1b56730ca53bc125ba715342",
    "run-inherited56.py":"20151f6100673b179c7ce9eeb71a695b92c087a0",
    "run-all.py":"e334d97aadbf37cae1e09875a880d0e6ac2d8a0c"
  };
  need(derivation.wrappers.length===7,"all seven wrappers");
  for(const row of derivation.wrappers){
    need(row.basis_path.startsWith(oldPrefix),"fixed basis namespace");
    const name=row.basis_path.slice(oldPrefix.length),old=ascii(inputs.old[name]),now=payload[newPrefix+name].text;
    const oldPin=ident(old),newPin=ident(now);
    need(oldPin.git_sha===fixedOld[name],"independent fixed old Git identity");
    need(oldPin.bytes===row.basis.bytes&&oldPin.sha256===row.basis.sha256,"complete old source pin");
    need(newPin.bytes===row.source.bytes&&newPin.sha256===row.source.sha256,"complete new source pin");
    need(inverse(now,row.edits)===old,"entire wrapper inverse "+name);
    need(forward(old,row.edits)===now,"independent entire wrapper forward "+name);
    rows.push({name,basis:oldPin,source:newPin,edits:row.edits.length,all_inverse_positions_checked:true,complete_inverse:true,complete_forward:true});
  }
  need(rows.reduce((n,x)=>n+x.edits,0)===72,"fixed complete72 edits");
  function pins(source){
    const m=source.match(/^PINS=(\{[\s\S]*?^\})\n/m);need(m,"complete 56 pin dictionary");return JSON.parse(m[1]);
  }
  const oldPins=pins(inputs.old["run-inherited56.py"]),newPins=pins(payload[newPrefix+"run-inherited56.py"].text);
  const replacements=new Map([
    [newPrefix+"native32.py",oldPrefix+"native32.py"],
    [newPrefix+"native24.py",oldPrefix+"native24.py"],
    ["tools/current_runtime/typed_leaf_overlap2962_v1/build.py","tools/current_runtime/typed_view_public_state2937_v1/build.py"],
    ["tests/typed_leaf_overlap2962_v1/binding.py","tests/typed_view_public_state2939_v1/binding.py"],
    [newPrefix+"native32-source-inverse.json",oldPrefix+"native32-source-inverse.json"],
    [newPrefix+"native24-source-inverse.json",oldPrefix+"native24-source-inverse.json"]
  ]);
  need(Object.keys(oldPins).length===27&&Object.keys(newPins).length===27,"all27 original56 pin entries");
  for(const [name,value]of Object.entries(newPins)){
    if(replacements.has(name)){
      const item=payload[name];need(item&&value.bytes===item.bytes&&value.sha256===item.sha256,"new rebound pin consumes actual complete payload");
      need(oldPins[replacements.get(name)],"original rebound slot existed");
    }else need(same(value,oldPins[name]),"all21 unchanged full original56 pin entries");
  }
  const fourNames=["native32.py","native24.py","run-four.py"];
  for(const n of fourNames){
    need(inputs.old[n].includes("out/'process',900)")&&payload[newPrefix+n].text.includes("out/'process',900)"),"original900 child deadline");
  }
  const inner=payload[newPrefix+"original816/run.py"].text;
  for(const s of ["timeout_seconds=14400","process.execute(command, run_dir, 14400, cwd=a.inputs)","terminal['stderr_EOF']","terminal['stderr_bytes'] == 0","not terminal.get('timed_out')","not terminal.get('forced_cleanup')","not terminal.get('cleanup_errors')","not terminal.get('running_descendants_after_cleanup')"])
    need(inner.includes(s),"complete original816 process criterion "+s);
  const prep=payload[newPrefix+"original816/prepare-inputs.py"].text;
  for(const s of ["functions=2962,units=56,prefix='hiaoverlap2962'","len(expected) == 189","== 158","new['cases'] == 816","len(new['populations']) == 8","'unchanged_original_files': 154"])
    need(prep.includes(s),"original816 source admission "+s);
  const all=payload[newPrefix+"run-all.py"].text,binder=payload["tests/typed_leaf_overlap2962_v1/binding.py"].text;
  for(const s of ["bound['objects']==56","bound['native_processes']==57","dict(inputs=18,processes=3,all_three_outer_processes_read_completely=True)","planned_native_cases=876","/01-original-four-reference',1200)","/02-original-four-native',1200)","/03-complete-original32-and24',5000)","/04-complete-original816',15000)"])
    need(all.includes(s),"new profile/original outer population contract "+s);
  for(const s of ["def bind(report_path,binary,parent_source=None,artifact_reader=None):","len(original)==18","prefix=\"hiaoverlap2962\""])
    need(binder.includes(s),"fixed complete binder API "+s);
  need(inputs.preparer.includes("--plan")&&inputs.preparer.includes("native_argv=argv[:-1]")&&inputs.preparer.includes("native_argv[-1]=str(ROOT/'actual-v1')"),"source preparation separate from actual numerical argv");
  return {
    schema:"heptatorch.original876.actual2962.independent-source-review.v2",
    status:"PASS_EXACT25_PAYLOAD_SEVEN_COMPLETE_WRAPPER_INVERSES_AND_FIXED_DRIVER",
    runtime:"functions V8; no OS process",scope:"Source and API review only",
    complete_inputs:source_pins,members,wrappers:rows,wrapper_edits:72,
    source_preparer_inverse_edits:prepInverse.edits.length,
    driver_entire_payload_and_preparer_bytes_equal:true,
    original56_pins:{entries:27,unchanged:21,explicit_rebound:6},
    planned_population:{original_four:4,original32:32,original24:24,original816:816,total:876},
    artifact_contract:{objects:56,native_build_processes:57,actual_direct_inputs:18,outer_build_processes:3,prefix:"hiaoverlap2962"},
    original_inner_deadlines_seconds:{original4_32_24:900,original816:14400},
    original_outer_deadlines_seconds:{four_reference:1200,four_native:1200,combined56:5000,original816:15000},
    original_source_contract:{original_files:158,unchanged_numeric_reference_Owner_files:154,changed_outer_adapters:4},
    safeguards:{all_original204_sources_preserved_by_preparer:true,all25_added_paths_exclusive:true,all_source_copy_SHA_mode_and_independent_inode_checks_retained:true,complete_old_helpers_preserved_by_whole_preparer_inverse:true},
    source_review_does_not_execute_Python_AST_or_source_preparer:true,
    physical229_source_readback_executed_here:false,
    cold_binder_executed_here:false,native_or_Torch_executed:false,
    original_native_jobs_restarted:false,prior_qualification_transferred:false,
    history:"An earlier source-only review was observed before functions store loss. This is a new independent exact-byte review of the fixed Git originals, not a reconstructed old raw report."
  };
}
