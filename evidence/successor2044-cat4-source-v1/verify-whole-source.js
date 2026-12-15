return function verify(h, review, ancestorText, candidateText) {
  const need=(x,r)=>{if(!x)throw Error(r)}, eq=(a,b,r)=>need(h.canonical(a)===h.canonical(b),r);
  const ep=x=>eq(h.pin(x.text),{bytes:x.bytes,sha256:x.sha256,git_blob_sha1:x.git_blob_sha1},"complete text identity");
  function inverse(a,b,rows) {
    let text=a;
    for(const r of rows){need(r.before&&r.after&&text.split(r.before).length-1===(r.count??1),"whole forward occurrence");text=text.split(r.before).join(r.after);}
    need(text===b,"whole forward bytes");
    for(const r of rows.slice().reverse()){need(text.split(r.after).length-1===(r.count??1),"whole inverse occurrence");text=text.split(r.after).join(r.before);}
    need(text===a,"whole inverse bytes");
  }
  function pyfn(text,name) {
    const s=text.indexOf("def "+name+"(");need(s>=0&&text.indexOf("def "+name+"(",s+1)<0,"one full original function");
    const tail=text.slice(s),next=/\n(?:def|class) /.exec(tail);
    return(next?tail.slice(0,next.index+1):tail).replace(/\n+$/,"\n");
  }
  function bodies(text,count) {
    const ms=[...text.matchAll(/^(fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n)/gms)];
    const names=ms.map(m=>m[2]),map=Object.fromEntries(ms.map(m=>[m[2],m[1]]));
    need(ms.length===count&&Object.keys(map).length===count&&text.slice(0,ms[0].index)+names.map(n=>map[n]).join("")===text,"complete HIA function boundaries");
    return map;
  }
  const P="tests/successor2044_cat4_v1/", V="tools/ci/successor2044_cat4_v1/verify_ci.py", W=".github/workflows/successor2044-cat4.yml";
  const f=review.files,get=n=>f[P+n].text;
  need(Object.keys(f).length===12&&review.local_package_files.length===10,"full twelve members");
  for(const row of Object.values(f)){ep(row);need(row.actual_git_created&&row.actual_git_full_fetched,"actual immutable source member");}
  for(const row of Object.values(review.parent_sources))ep(row);
  const c=JSON.parse(get("source-contract.json")),d=JSON.parse(get("derivation.json"));
  need(c.schema==="heptatorch.successor2044.inherited-cat4-source.v1"&&Object.keys(c.runtime_files).length===9&&Object.keys(c.repository_inputs).length===55,"noncircular ten local plus55 original inputs");
  for(const[n,r]of Object.entries(c.runtime_files))eq(h.pin(get(n)),r,"complete local file pin");
  for(const[n,r]of Object.entries(c.repository_inputs))if(review.parent_sources[n])eq(h.pin(review.parent_sources[n].text),r,"embedded full original dependency");
  const result={schema:"heptatorch.successor2044.original-cat4-review-v8.v1",status:"PASS_SOURCE_BYTES_AND_INVERSES_ONLY",local_files:10,CI_files:2,repository_inputs:55,whole_module_inverses:[]};
  for(const[n,r]of Object.entries(d.whole_module_derivations)){
    const a=review.parent_sources[r.parent_path].text,b=get(n);
    eq(h.pin(a),r.before_pin,"before module");eq(h.pin(b),r.after_pin,"after module");inverse(a,b,r.edits);
    for(const name of r.whole_unchanged_functions??[])need(pyfn(a,name)===pyfn(b,name),"entire unchanged helper:"+name);
    result.whole_module_inverses.push({name:n,edits:r.edits.length,unchanged_helpers:r.whole_unchanged_functions??[]});
  }
  for(const n of ["packet.py","transport.py","cases.json"])need(get(n)===review.parent_sources["tests/current_runtime_cat4/"+n].text,"unchanged original whole packet/transport/cases");
  for(const[row,path]of [[review.ci_helper_derivation,V],[review.workflow_derivation,W]]){
    const a=review.parent_sources[row.parent_path].text,b=f[path].text;
    eq(h.pin(a),row.before_pin,"CI parent");eq(h.pin(b),row.after_pin,"CI successor");inverse(a,b,row.edits);
    for(const name of row.whole_unchanged_functions??[])need(pyfn(a,name)===pyfn(b,name),"unchanged whole CI helper:"+name);
  }
  const inputs=new Set(Object.keys(c.repository_inputs));
  for(const n of Object.keys(c.runtime_files))inputs.add(P+n);
  inputs.add(P+"source-contract.json");
  for(const n of ["tools/strict_private_reference_v1/capture.py","tests/check_stage_capture.py","tools/archive_evidence.py",V,W])inputs.add(n);
  const paths=[...inputs].sort(),workflow=f[W].text;
  need(paths.length===70,"complete70 CI source set");
  const actualPaths=workflow.slice(workflow.indexOf("    paths:\n"),workflow.indexOf("\npermissions:")).split("\n").filter(x=>x.startsWith("      - ")).map(x=>x.slice(8));
  eq(actualPaths,paths,"exact trigger and whole-input union");
  eq(review.workflow_derivation.source_paths,paths,"frozen workflow input union");
  const archivePaths=[...workflow.matchAll(/--include ([^\s\\]+)/g)].map(m=>m[1]);
  eq(archivePaths,["runner-temp/successor2044-cat4-ci","runner-temp/combined-ci/stage-processes",...paths.map(x=>"workspace/"+x)],"all inputs and complete raw/partial archive");
  need(workflow.includes('"$GITHUB_WORKSPACE/tools/ci/transpose_bool2044_cold_discovery_v1/build.py"')&&workflow.includes("--source-bytes 6413558"),"real absolute cold argv");
  need(!workflow.includes("pip install")&&!workflow.includes("--torch-python")&&!workflow.includes("steps.oracle."),"original cat4 has no Torch execution");
  need(workflow.split(h.pin(get("source-contract.json")).sha256).length-1===4&&workflow.split(h.pin(f[V].text).sha256).length-1===2,"complete pre/source/run/post source identities");
  need((workflow.match(/^      - name:/gm)||[]).length===12,"complete independent twelve-step workflow");
  need(workflow.includes("contents: read")&&workflow.includes("cancel-in-progress: false")&&workflow.includes("timeout-minutes: 120")&&workflow.includes("continue-on-error: true")&&workflow.includes("Artifact availability never overrides a failed producer"),"retained failure and artifact boundaries");
  const original=review.source_parent_full_inputs;
  eq(h.pin(ancestorText),{bytes:original[0].bytes,sha256:original[0].sha256,git_blob_sha1:original[0].git_blob_sha1},"real full800 source");
  eq(h.pin(candidateText),{bytes:original[1].bytes,sha256:original[1].sha256,git_blob_sha1:original[1].git_blob_sha1},"real full2044 source");
  const old=bodies(ancestorText,800),now=bodies(candidateText,2044),domain=JSON.parse(get("source-domain.json"));
  need(domain.kernel_names.length===20&&domain.whole_unchanged_kernel_functions.length===20,"twenty complete cat/stack kernels");
  eq(domain.kernel_names,domain.whole_unchanged_kernel_functions.map(x=>x.name),"entire exact kernel population");
  for(const row of domain.whole_unchanged_kernel_functions){ep(row);need(old[row.name]===row.text&&now[row.name]===row.text,"both real source bodies:"+row.name);}
  const cases=JSON.parse(get("cases.json"));
  need(cases.cases.length===4,"original four recipes");
  let decodedTotal=0;
  for(const row of cases.cases)for(const part of ["input","output"]){
    const item=review.parent_sources["tests/fixtures/"+row.name+"."+part+".hex"],p=row[part];ep(item);
    need(item.bytes===p.file_bytes&&item.sha256===p.file_sha256&&p.mode===420,"original full fixture file");
    const hex=item.text.replace(/\s/g,"");need(/^[0-9a-fA-F]*$/.test(hex)&&hex.length%2===0,"complete original hex input");
    const bytes=new Uint8Array(hex.length/2);for(let i=0;i<bytes.length;i++)bytes[i]=parseInt(hex.slice(2*i,2*i+2),16);
    need(h.pin(bytes).sha256===p.decoded_sha256,"entire original decoded payload");decodedTotal+=bytes.length;
  }
  eq(review.scope,{group:"cat4",cases:4,frames:4,native_sessions:4,original_success_cases:3,expanded_capacity_controls:1,owner_observations:8,native_EOF_observations:8,full_original_denominator:16365,separate_F64_view_cases:1124,all35_groups_qualified:false,default_runtime_changed:false,old_numeric_results_transferred:false,original_failure_reclassified:false,Torch_installed_or_executed:false},"finite exact denominator");
  need(Object.values(review.actual).every(v=>v===null),"actual execution remains unbound");
  result.unchanged_whole_kernels=20;result.original_fixture_files=8;result.original_decoded_bytes=decodedTotal;
  result.CI_inputs=70;result.CI_steps=12;result.workflow_whole_inverse_edits=review.workflow_derivation.edits.length;
  result.CI_helper_whole_inverse_edits=review.ci_helper_derivation.edits.length;
  result.Python_AST_executed=false;result.native_executed=false;result.Torch_executed=false;
  return result;
};
