async function deriveNll4403Yaml(IO,H){
 const F={"before_yaml":{"path":".github/workflows/hia-main4396-observing-source-two-cold.yml","blob_sha":"c831fd1682ccf7cf5bf1c4c7043edbc27ac40281","bytes":257133,"sha256":"6e5156382037dfc0a4c7d103be5873702318006b9628ad021ebe94463eea61ae"},"before_W":{"path":"continuation/main64_bn_nll_gather_affine_source_cfg_reuse_cold_v1/outer-source-adapter-v1/workflow-input.json","blob_sha":"44061e199ef165eb5564ee9f4a41e5243f33b96d","bytes":419749,"sha256":"6813766a0f1abbef09a8f73e9a80babe941b39736bc867d9917cb52fb7a087a2"},"before_PF":{"path":"continuation/main64_bn_nll_gather_affine_source_cfg_reuse_cold_v1/outer-source-adapter-v1/preflight.py","blob_sha":"f0e2f4cdaf41a43c665c20d2cf79c9d47a5e80e9","bytes":18266,"sha256":"5ca601d942dc3183c7b52d41d451a04f28e6a6ccc5d68bd7c752f365fec50565"},"before_Outer":{"path":"continuation/main64_bn_nll_gather_affine_source_cfg_reuse_cold_v1/outer-source-adapter-v1/workflow.py","blob_sha":"30171e8831d3ce9d27c9ae29a33e62f0234e1520","bytes":43767,"sha256":"820576970a043bcb9f6f540fc8f25ed56d0170e8d45e0f8ed6b239a416059eb6"},"after_W":{"path":"continuation/main64_nll_public_api_source_cold_v1/outer-source-adapter-v1/workflow-input.json","blob_sha":"3818a6a74d22a9865f01d18c339853d1fcc61e99","bytes":452812,"sha256":"8c2320063049bb1962eb19460002cd04ede961d9e5c6949145adfa1b2bc09960"},"after_PF":{"path":"continuation/main64_nll_public_api_source_cold_v1/outer-source-adapter-v1/preflight.py","blob_sha":"797d2cd8d12631fdc5b7b5c3890fe57d313da354","bytes":18206,"sha256":"3aa5f5962a96e6474dccec9ef25bab316016c9b04f108c1a91f8c689ae8c90d4"},"after_Outer":{"path":"continuation/main64_nll_public_api_source_cold_v1/outer-source-adapter-v1/workflow.py","blob_sha":"42b62425a70444d76d5b1353114fe59fd22b0d38","bytes":43827,"sha256":"fe5fded8203fbc43d0cb98be3e6ea1e9ecfb1d8fa2ba286c4ff4a557d1313a82"},"tail_READY":{"path":"continuation/main64_nll_public_api_source_cold_v1/tail-binding-v1/READY-bound-tail.json","blob_sha":"2fafa694dc04c1927e4c9b637f133e265559809f","bytes":397977,"sha256":"707b998c6fdbc078cc3a289c9f390a1b96069728cb0df25dbc516daed365453e"}},P="continuation/main64_nll_public_api_source_cold_v1/workflow-binding-v1/",WP=".github/workflows/hia-main4396-observing-source-two-cold.yml";
 let checks=0;const src={},reads=[];
 function need(v,m){checks++;if(!v)throw Error("NLL YAML: "+m);}
 function canon(x){return Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;}
 function same(a,b,m){need(JSON.stringify(canon(a))===JSON.stringify(canon(b)),m);}
 function id(x){return {blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256};}
 function pin(x,m){need(x&&typeof x.path==="string"&&/^[A-Za-z0-9_.\/-]+$/.test(x.path)&&!x.path.startsWith("/")&&!x.path.split("/").includes(".."),m+" path");need(/^[0-9a-f]{40}$/.test(x.blob_sha)&&/^[0-9a-f]{64}$/.test(x.sha256)&&Number.isSafeInteger(x.bytes)&&x.bytes>=0,m+" identity");if(x.bytes===0)same(id(x),{blob_sha:"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391",bytes:0,sha256:"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"},m+" empty");}
 for(const [k,p]of Object.entries(F)){pin(p,k);const raw=await IO.read(p);same(H.identity(raw),id(p),k+" whole");src[k]=raw;reads.push({role:k,...p});}
 const before=src.before_yaml,ow=JSON.parse(src.before_W),nw=JSON.parse(src.after_W),tr=JSON.parse(src.tail_READY);
 need(F.before_yaml.path===WP,"fixed workflow");
 same(tr.execution,{Outer:F.after_Outer,PF:F.after_PF,W:F.after_W},"tail execution");
 need(tr.author_composer.actual_invocations===1&&tr.author_composer.reexecution_prohibited===true,"tail CLOSED");
 same(nw.programs.workflow,F.after_Outer,"Outer");same(nw.programs.preflight,F.after_PF,"PF");
 same(ow.programs.workflow,F.before_Outer,"old Outer");same(ow.programs.preflight,F.before_PF,"old PF");
 same(nw.inputs.cold,tr.upstream.QI,"QI");same(nw.programs.cold,tr.upstream.Q,"Q");same(nw.source_provider,tr.upstream.source_ready,"production READY");
 need(nw.profile==="main64-nll-public-api-source-v1"&&tr.materializer_profile==="main64-nll-public-api-observing-source-v1","profiles");
 same(tr.source_counts,{functions:4403,blocks:44563,instructions:207897,units:64,external_calls:24137},"SOURCE census");
 for(const [k,v]of Object.entries(tr.source_counts))need(nw.build_scope[k]===v,"scope "+k);
 need(nw.build_scope.source82===82&&nw.build_scope.merged_client14===14&&nw.build_scope.original_whole_unit_objects===22&&nw.build_scope.products_per_build===68&&nw.build_scope.tool_processes_per_build===65,"SOURCE/client/O/product scope");
 const preserved=["actual_context","budget","build_driver_variant","component_derivation","console_bytes","controller_seconds","emission_roles","execution_step_minutes","job","job_minutes","phase_seconds","post_capture","priority_roles","qualification","required_success_whole_roles","retained_commit","retained_files","retained_tree","role_count","schema","previous_observing_workflow","previous_observing_preflight","previous_observing_workflow_input"];
 for(const k of preserved)same(nw[k],ow[k],"same W "+k);
 need(nw.console_bytes===2097152&&nw.emission_roles.length===536&&nw.priority_roles.length===209&&nw.required_success_whole_roles.length===25,"console and ordered roles");
 need(nw.budget.phase_count===16&&nw.budget.additional_final_SOURCE_batch_run_seconds===600&&nw.budget.additional_final_SOURCE_batch_read_seconds===600&&nw.budget.builder_seconds_each===330&&nw.budget.tool_seconds_each===120,"phase and tool caps");
 need(nw.execution_step_minutes===211&&nw.job_minutes===249&&nw.controller_seconds===12424,"envelopes");same(nw.phase_seconds,{run:11524,read:600},"phase envelopes");
 need(nw.budget.outer_shell_timeout_seconds===12514&&nw.budget.outer_shell_kill_after_seconds===30&&12514+30<=211*60&&nw.budget.total_step_minutes===247&&247<249,"shell/step/job budget");
 need(nw.retained_tree==="60bdafdc7482e1fbdfa37f2077446ba664e59023"&&nw.retained_commit==="fbacd3681ba12533e41ee1aba2cfc664490a526b"&&nw.retained_files.length===68,"retained authority");
 function paths(w,wp,label){const m=new Map();for(const p of w.files){pin(p,label);need(!m.has(p.path),label+" unique");m.set(p.path,p);}need(w.files.length===w.file_count&&w.files.filter(x=>x.path.endsWith(".py")).length===w.python_count&&w.files.reduce((s,x)=>s+x.bytes,0)===w.full_file_bytes,label+" census");need(!m.has(wp.path)&&!m.has(WP),label+" append W/self");return [...m.keys(),wp.path,WP].sort();}
 const bp=paths(ow,F.before_W,"before"),ap=paths(nw,F.after_W,"after");
 need(bp.length===1072&&ap.length===1189&&nw.file_count===1187&&nw.python_count===174&&nw.full_file_bytes===162455031,"runtime/current counts");
 const push=a=>"    paths:\n"+a.map(x=>"      - '"+x+"'\n").join("");
 const sparse=a=>"          sparse-checkout: |\n"+a.map(x=>"            "+x+"\n").join("");
 function indent(raw){need(raw.endsWith("\n")&&!raw.includes("\r"),"PF LF");return raw.slice(0,-1).split("\n").map(x=>"          "+x+"\n").join("");}
 const argv=w=>'            "$PWD" "$PWD/'+w.path+'" "'+w.sha256+'" "$MAIN4396_COLD_SCOPE" \\\n';
 const command=(mode,o,w)=>"            "+o.path+" --mode "+mode+" \\\n"+'            --repository "$PWD" \\\n'+'            --input "$PWD/'+w.path+'" \\\n'+'            --input-sha256 "'+w.sha256+'" --scope "$MAIN4396_COLD_SCOPE" \\\n';
 const edits=[
  {role:"workflow display",before:"name: Exact BN NLL Gather Affine main4400 SOURCE and two64-object cold builds\n",after:"name: Exact NLL public API main4403 SOURCE and two64-object cold builds\n"},
  {role:"whole push paths",before:push(bp),after:push(ap)},
  {role:"current checkout display",before:"      - name: Checkout every fixed BN NLL Gather Affine main4400 SOURCE and cold input\n",after:"      - name: Checkout every fixed NLL public API main4403 SOURCE and cold input\n"},
  {role:"whole current sparse checkout",before:sparse(bp),after:sparse(ap)},
  {role:"whole inline preflight",before:indent(src.before_PF),after:indent(src.after_PF)},
  {role:"exact preflight argv",before:argv(F.before_W),after:argv(F.after_W)},
  {role:"exact supervise command",before:command("supervise",F.before_Outer,F.before_W),after:command("supervise",F.after_Outer,F.after_W)},
  {role:"exact emit command",before:command("emit",F.before_Outer,F.before_W),after:command("emit",F.after_Outer,F.after_W)}
 ];
 function once(raw,a,b,m){need(a.length>0&&raw.split(a).length===2,m+" whole unique");return raw.replace(a,b);}
 let after=before;for(const e of edits){need(e.before!==e.after,e.role+" different");after=once(after,e.before,e.after,e.role);}
 let inverse=after;for(const e of [...edits].reverse())inverse=once(inverse,e.after,e.before,e.role+" inverse");
 need(inverse===before,"whole inverse");same(H.identity(inverse),id(F.before_yaml),"inverse identity");
 function section(raw,a,b,m){const s=raw.indexOf(a);need(s>=0&&raw.indexOf(a,s+1)<0,m+" start");const e=raw.indexOf(b,s+a.length);need(e>=0,m+" end");return raw.slice(s,e);}
 const structure={push:"on:\n  push:\n    branches: [hia/continuation-20261215]\n",dispatch:"  workflow_dispatch: {}\n",permissions:"permissions:\n  contents: read\n",concurrency:"concurrency:\n  group: hia-main64-final-source-two-cold-${{ github.ref }}-${{ github.sha }}\n  cancel-in-progress: false\n",job:"jobs:\n  main4396-source-cold:\n    runs-on: ubuntu-24.04\n    timeout-minutes: 249\n"};
 for(const [k,v]of Object.entries(structure))need(before.split(v).length===2&&after.split(v).length===2,"structure "+k);
 const rs="      - name: Checkout original detached retained source carrier\n",re="      - name: Create independent actual run and attempt output\n",retained=section(before,rs,re,"retained before");
 need(section(after,rs,re,"retained after")===retained,"whole retained same");need(retained.includes(sparse(nw.retained_files.map(x=>x.path))),"complete retained68 order");
 function inline(raw){const a="<<'MAIN4396_PREFLIGHT'\n",s=raw.indexOf(a);need(s>=0&&raw.indexOf(a,s+a.length)<0,"one heredoc");const e=raw.indexOf("          MAIN4396_PREFLIGHT\n",s);need(e>=0,"heredoc end");const t=raw.slice(s+a.length,e);need(t.endsWith("\n"),"inline LF");return t.slice(0,-1).split("\n").map(x=>{need(x.startsWith("          "),"inline indent");return x.slice(10);}).join("\n")+"\n";}
 need(inline(after)===src.after_PF,"whole actual PF");
 const lines=(raw,test)=>raw.split("\n").filter(test);
 const steps=raw=>lines(raw,x=>x.startsWith("      - name: "));
 need(steps(before).length===7&&steps(after).length===7,"seven steps");same(steps(after).slice(1),steps(before).slice(1),"six other step labels");
 same(lines(after,x=>/^\s+timeout-minutes: /.test(x)),lines(before,x=>/^\s+timeout-minutes: /.test(x)),"all timeouts");
 same(after.match(/uses: [^\n]+/g),before.match(/uses: [^\n]+/g),"fixed actions");
 need(after.split(argv(F.after_W)).length===2&&after.split(command("supervise",F.after_Outer,F.after_W)).length===2&&after.split(command("emit",F.after_Outer,F.after_W)).length===2,"three exact commands");
 need(after.split('"'+F.after_W.sha256+'"').length-1===3,"three exact W SHA argv");
 need(after.split("working-directory: .main4396-source-cold-current").length-1===3,"cwd");
 for(const x of ["if: ${{ always() && steps.current.outcome == 'success' && env.MAIN4396_COLD_SCOPE != '' }}","if: ${{ always() && env.MAIN4396_COLD_SCOPE != '' }}","include-hidden-files: true","if-no-files-found: error","compression-level: 0","retention-days: 30"])need(after.split(x).length===2&&before.split(x).length===2,"same archive/always "+x);
 const candidatePin=await IO.put(P+"candidate/hia-main4396-observing-source-two-cold.yml",after);same(H.identity(after),id(candidatePin),"candidate whole");
 const intended={...candidatePin,path:WP};
 const d={schema:"heptatorch.nll-public-yaml-complete-derivation.v1",status:"PASS_SOURCE_METADATA_BINDING_ACTIVATION_PENDING",fixed:F,whole_sources:reads,checks,candidate:candidatePin,intended_workflow:intended,complete_before:before,complete_after:after,edits,full_forward_inverse_equal:true,inverse_identity:id(F.before_yaml),current_before:bp,current_after:ap,retained_files:nw.retained_files,retained_commit:nw.retained_commit,retained_tree:nw.retained_tree,actual_programs:nw.programs,actual_inputs:nw.inputs,source_ready:nw.source_provider,source_profile:nw.profile,source_counts:tr.source_counts,materializer_profile:tr.materializer_profile,source_runtime:nw.source_runtime,actual_context:nw.actual_context,build_scope:nw.build_scope,budget:nw.budget,roles:nw.emission_roles,priorities:nw.priority_roles,required_whole:nw.required_success_whole_roles,console_bytes:nw.console_bytes,census:{runtime:nw.file_count,python:nw.python_count,runtime_bytes:nw.full_file_bytes,current_checkout:ap.length,retained:68,steps:7,phases:16,external_batch_stages:9,roles:536,priorities:209,required_whole:25},preserved_structure:structure,whole_retained_step:retained,tail_closed_composer:tr.author_composer,author_method:"One new small source/metadata derivation. CLOSED after invocation; root and peers inspect complete fixed bytes directly, never invoke this composer.",boundaries:{all_runtime_bodies_read:false,Git_tree_lease:false,YAML_parser_execution:false,Python:false,HIA:false,SOURCE:false,cold:false,numeric:false,Actions:false,refs:false,actual_600_seconds_fit:false,actual_report_size_fit:false,actual_console_fit:false,new_case_or_protocol_population:false},candidate_only_under_continuation:true,intended_workflow_path_is_metadata_not_activation:true};
 return {candidate:{pin:candidatePin,raw:after},intended,derivation:d,derivationRaw:JSON.stringify(d,null,2)+"\n",checks,reads};
}
