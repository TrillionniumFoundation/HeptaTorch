return function verify(h, review, ancestorText, candidateText) {
  const need=(x,r)=>{if(!x)throw Error(r)}, eq=(a,b,r)=>need(h.canonical(a)===h.canonical(b),r);
  function endpoint(x){eq(h.pin(x.text),{bytes:x.bytes,sha256:x.sha256,git_blob_sha1:x.git_blob_sha1},"whole text endpoint");}
  function inverse(a,b,rows){
    let text=a;
    for(const e of rows){need(text.split(e.before).length-1===(e.count??1),"complete forward occurrence");text=text.split(e.before).join(e.after);}
    need(text===b,"whole forward bytes");
    for(const e of [...rows].reverse()){need(text.split(e.after).length-1===(e.count??1),"complete inverse occurrence");text=text.split(e.after).join(e.before);}
    need(text===a,"whole inverse bytes");
  }
  function pyfn(text,name){
    const start=text.indexOf("def "+name+"(");
    need(start>=0&&text.indexOf("def "+name+"(",start+1)<0,"one complete Python function");
    const rest=text.slice(start),next=/\n(?:def|class) /.exec(rest);
    return (next?rest.slice(0,next.index+1):rest).replace(/\n+$/,"\n");
  }
  function functions(text,count){
    const matches=[...text.matchAll(/^(fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n)/gms)];
    need(matches.length===count,"entire HIA function population");
    const names=matches.map(m=>m[2]),bodies=Object.fromEntries(matches.map(m=>[m[2],m[1]]));
    need(Object.keys(bodies).length===count&&text.slice(0,matches[0].index)+names.map(n=>bodies[n]).join("")===text,"all HIA bytes and order");
    return bodies;
  }
  const files=review.files,local=review.local_package_files;
  for(const [name,row]of Object.entries(files)){endpoint(row);need(row.actual_git_created===true&&row.actual_git_full_fetched===true,"actual immutable member");}
  need(Object.keys(files).length===15&&local.length===13,"complete15 source entries");
  const here="tests/successor2044_original35_v1/";
  const get=n=>files[here+n].text;
  const c=JSON.parse(get("source-contract.json")),d=JSON.parse(get("derivation.json"));
  need(c.schema==="heptatorch.successor2044.inherited-original35-source.v1"&&Object.keys(c.runtime_files).length===12&&Object.keys(c.repository_inputs).length===55,"complete noncircular13+55 contract");
  for(const[n,pin]of Object.entries(c.runtime_files))eq(h.pin(get(n)),pin,"local complete contract pin");
  const result={schema:"heptatorch.successor2044.original35-complete-source-review-v8.v1",status:"PASS_SOURCE_BYTES_AND_INVERSES_ONLY",local_files:13,CI_source_files:2,repository_dependencies:55,whole_module_inverses:[]};
  for(const row of d.whole_module_derivations){
    endpoint(row.before);endpoint(row.after);need(get(row.name)===row.after.text,"final whole module");inverse(row.before.text,row.after.text,row.edits);
    need(review.parent_sources[row.parent_path].text===row.before.text,"actual full original parent");
    result.whole_module_inverses.push({name:row.name,edits:row.edits.length});
  }
  for(const[n,row]of Object.entries(d.unchanged_modules)){eq(h.pin(get(n)),row.pin,"unchanged full module");need(get(n)===review.parent_sources[row.parent_path].text,"original module exact");}
  const r=d.physical_reader,old=review.parent_sources["tests/current_runtime_admission.py"].text;
  eq(h.pin(old),r.before_parent,"whole original reader");
  need(r.new_import_prefix+r.whole_functions.map(x=>x.text).join("\n\n")===get("admission35.py"),"six full reader construction");
  for(const row of r.whole_functions){need(pyfn(old,row.name)===row.text&&pyfn(get("admission35.py"),row.name)===row.text,"all old reader predicates");eq(h.pin(row.text),row.pin,"old function pin");}
  result.unchanged_reader_functions=r.whole_functions.map(x=>x.name);
  const q=d.outer_qualifier;
  endpoint(q.before);endpoint(q.full_after);need(q.full_after.text===get("qualify35.py"),"whole qualifier");inverse(q.before.text,q.full_after.text,q.whole_module_edits);
  for(const row of q.unchanged_whole_helpers)need(pyfn(q.before.text,row.name)===row.text&&pyfn(q.full_after.text,row.name)===row.text,"qualifier helper unchanged");
  const s=d.static_checker;endpoint(s.before);endpoint(s.after);need(s.after.text===get("validate_static.py"),"whole static checker");inverse(s.before.text,s.after.text,s.edits);
  for(const n of s.unchanged_complete_helpers)need(pyfn(s.before.text,n)===pyfn(s.after.text,n),"static helper unchanged");
  const domain=JSON.parse(get("source-domain.json"));
  eq(h.pin(ancestorText),{bytes:domain.ancestor_source.bytes,sha256:domain.ancestor_source.sha256,git_blob_sha1:domain.ancestor_source.git_blob_sha1},"entire800 source");
  eq(h.pin(candidateText),{bytes:domain.candidate_source.bytes,sha256:domain.candidate_source.sha256,git_blob_sha1:domain.candidate_source.git_blob_sha1},"entire2044 source");
  const a=functions(ancestorText,800),b=functions(candidateText,2044);
  for(const[n,row]of Object.entries(domain.source_bodies)){eq(h.pin(b[n]),row.after,"current source body");if(row.before){eq(h.pin(a[n]),row.before,"old source body");need((a[n]===b[n])===row.unchanged,"unchanged status");}else need(a[n]===undefined&&!row.unchanged,"added status");}
  for(const row of domain.whole_adaptations){need(a[row.before_name]===row.before.text&&b[row.after_name]===row.after.text,"source inverse endpoints");inverse(row.before.text,row.after.text,row.edits);}
  const pending=["private_tensor","so_tensor_live","getw","dptr","so_slot_lookup","so_storage_live","so_version_live","so_uget","so_f64_empty_offset_live","graph_collect","terror"],seen=new Set();
  while(pending.length){const n=pending.pop();if(seen.has(n)||!a[n])continue;seen.add(n);for(const m of a[n].matchAll(/"function":"([^"]+)"/g))if(a[m[1]])pending.push(m[1]);}
  eq([...seen].sort(),domain.original_release_and_private_lookup_closure,"whole old lookup/release graph");
  result.source_domain={complete_named_bodies:Object.keys(domain.source_bodies).length,old_route:seen.size,unchanged_old_route:[...seen].filter(n=>a[n]===b[n]).length,whole_adaptations:domain.whole_adaptations.length,edit_sites:domain.whole_adaptations.reduce((n,r)=>n+r.edits.length,0)};
  const helper=review.ci_helper_derivation,wf=review.workflow_derivation;
  endpoint(helper.before);endpoint(helper.after);inverse(helper.before.text,helper.after.text,helper.edits);
  need(helper.after.text===files["tools/ci/successor2044_original35_v1/verify_ci.py"].text,"whole CI helper");
  for(const n of helper.retained_whole_functions)need(pyfn(helper.before.text,n)===pyfn(helper.after.text,n),"CI source reader helper unchanged");
  endpoint(wf.before);endpoint(wf.after);inverse(wf.before.text,wf.after.text,wf.edits);
  const workflow=files[".github/workflows/successor2044-original35.yml"].text;need(workflow===wf.after.text,"whole CI workflow");
  const union=[...Object.keys(c.repository_inputs),...local.map(n=>here+n),"tools/strict_private_reference_v1/capture.py","tests/check_stage_capture.py","tools/archive_evidence.py","tools/ci/successor2044_original35_v1/verify_ci.py",".github/workflows/successor2044-original35.yml"].sort();
  need(union.length===73&&new Set(union).size===73,"exact73 union");eq(union,wf.source_inputs,"whole declared73 input table");
  const paths=workflow.slice(workflow.indexOf("    paths:\n"),workflow.indexOf("\npermissions:")).split("\n").filter(x=>x.startsWith("      - ")).map(x=>x.slice(8));
  eq(paths,union,"exact73 trigger set and order");
  need(workflow.includes('python3.12 -I -S -B "$GITHUB_WORKSPACE/tools/ci/transpose_bool2044_cold_discovery_v1/build.py"'),"actual absolute cold helper argv");
  need(workflow.includes(wf.original_remote_reference_install_body.text)&&wf.before.text.includes(wf.original_remote_reference_install_body.text),"original official remote install body exact");
  need(workflow.split(h.pin(get("source-contract.json")).sha256).length-1===4,"contract pins at all4 original boundaries");
  need(workflow.split(h.pin(helper.after.text).sha256).length-1===2,"CI helper pre/post pins");
  need((workflow.match(/^      - name:/gm)||[]).length===13,"complete13 workflow stages");
  for(const name of ["admission2044.py","lineage.py","source-lineage.json","actual-cold117.json"])
    need(c.repository_inputs["tests/successor2044_inherited_v1/"+name]!==undefined,"shared actual37/117 admission retained");
  return {...result,whole_qualifier_edits:q.whole_module_edits.length,ci_helper_whole_edits:helper.edits.length,workflow_whole_edits:wf.edits.length,CI_inputs:73,workflow_steps:13,original_remote_install_body_unchanged:true,Python_AST_executed:false,Tensor_executed:false,Torch_executed:false,reference_or_native_pass_transferred:false};
};