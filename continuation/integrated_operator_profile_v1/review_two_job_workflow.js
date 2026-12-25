(async function reviewIntegratedTwoJobWorkflow(readWholePinnedBlob, identityUTF8) {
 const DERIVATION={"path":"continuation/integrated_operator_profile_v1/complete-two-job-workflow-composition.json","blob_sha":"0b9801343ef0d863436c2e9f9c01be0943cdb697","bytes":166568,"sha256":"d9eb450b823ff74360e0bd705d9e47deb4e2db265b173fff701a722a1c9c2e67"},checks=[],whole=[],cache=new Map();
 function need(ok,m){if(!ok)throw Error(m);checks.push(m);}
 function same(a,b){if(typeof a!==typeof b||a===null||b===null)return a===b;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>same(v,b[i]));if(typeof a==="object")return Object.keys(a).length===Object.keys(b).length&&Object.keys(a).every(k=>Object.hasOwn(b,k)&&same(a[k],b[k]));return a===b;}
 function key(p){return p.path+"@"+p.blob_sha;}
 function add(p,raw){if(cache.has(key(p)))return cache.get(key(p));const got=identityUTF8(raw);for(const f of ["blob_sha","bytes","sha256"])need(got[f]===p[f],"complete "+f+" "+key(p));cache.set(key(p),raw);whole.push(p);return raw;}
 async function read(p){return cache.has(key(p))?cache.get(key(p)):add(p,await readWholePinnedBlob(p));}
 async function many(pins){for(let i=0;i<pins.length;i+=8){const b=pins.slice(i,i+8),r=await Promise.allSettled(b.map(async p=>({p,raw:cache.has(key(p))?cache.get(key(p)):await readWholePinnedBlob(p)})));for(let j=0;j<r.length;j++){if(r[j].status!=="fulfilled")throw Error("whole file "+key(b[j])+": "+String(r[j].reason));add(r[j].value.p,r[j].value.raw);}}}
 const D=JSON.parse(await read(DERIVATION));
 need(D.schema==="heptatorch.integrated-profile-two-job.workflow-composition.v1","complete fixed composition schema");
 need(D.profile==="operator-inputs-gc-f64-leaf-heaviside-power-v1","one integrated source profile");
 need(D.current_file_count===230&&D.current_python_count===128&&D.current_full_file_bytes===29897418,"complete230/128/29897418 runtime census");
 need(D.complete_current_files.length===230&&D.complete_current_files.filter(p=>p.path.endsWith(".py")).length===128&&D.complete_current_files.reduce((s,p)=>s+p.bytes,0)===29897418,"complete declared census");
 need(same(D.complete_current_files.map(p=>p.path),[...new Set(D.complete_current_files.map(p=>p.path))].sort()),"unique ordinal current paths");
 await many(D.complete_current_files);
 const E=JSON.parse(await read(D.f64.input)),N=JSON.parse(await read(D.f64.native_input)),V=JSON.parse(await read(D.heaviside.input)),S=JSON.parse(await read(D.common.shared_installation));
 const FD=JSON.parse(await read(D.f64.derivation)),HD=JSON.parse(await read(D.heaviside.derivation)),FF=JSON.parse(await read(D.f64.review)),HF=JSON.parse(await read(D.heaviside.review));
 need(FF.status==="PASS_COMPLETE_HOSTED_INTEGRATED_F64_SOURCE_AND_WORKFLOW_ONLY"&&FF.check_count===1275&&FF.whole_input_count===190&&FF.whole_input_bytes===28286241,"complete F64 component finding");
 need(HF.status==="PASS_COMPLETE_HOSTED_HEAVISIDE_WORKFLOW_INTERFACE_ONLY"&&HF.check_count===1718&&HF.whole_input_count===193&&HF.whole_input_bytes===28791845,"complete Heaviside component finding");
 need(same(FF.derivation,D.f64.derivation)&&same(HF.derivation,D.heaviside.derivation),"component findings bind exact derivations");
 for(const x of [E,N,V]){
  need(x.profile===D.profile&&same(x.programs.build,D.common.producer)&&same(x.inputs.build,D.common.input)&&same(x.source_runtime,D.common.source_runtime),"same exact source/profile/producer/input "+x.schema);
  need(x.files.length===x.file_count&&x.files.filter(p=>p.path.endsWith(".py")).length===x.python_count&&x.files.reduce((s,p)=>s+p.bytes,0)===x.full_file_bytes,"whole constituent census "+x.schema);
  for(const p of x.files)need(D.complete_current_files.some(q=>q.path===p.path&&same(p,q)),"entire constituent input "+p.path);
  need(same(x.retained_files,D.retained.files)&&x.retained_commit===D.retained.commit&&x.retained_tree===D.retained.tree,"same frozen retained domain "+x.schema);
 }
 need(same(E.source_counts,D.common.source_counts)&&same(N.source_counts,D.common.source_counts)&&same(S.producer.source_counts,D.common.source_counts),"complete shared function/block/instruction census");
 need(same(E.inputs.factory,D.common.shared_installation)&&same(V.inputs.installed_runtime,D.common.shared_installation)&&same(S.producer.program,D.common.producer)&&same(S.producer.input,D.common.input),"both jobs share the same complete installation provider");
 need(same(S.complete_client14,D.common.complete_client14)&&Object.keys(S.complete_client14).length===14,"same complete client14");
 need(same(E.programs.installer,S.programs.installer)&&same(V.programs.installer,S.programs.installer)&&same(E.programs.functional,S.programs.functional)&&same(V.programs.base_functional,S.programs.functional)&&same(E.programs.loader_source,S.programs.source_controls)&&same(V.programs.python_source,S.programs.source_controls),"same installed SOURCE and three finite examples");
 need(E.job==="f64-leaf-version"&&V.job==="public-heaviside-profile"&&E.job_minutes===320&&V.job_minutes===285,"separate genuine jobs and original budgets");
 need(same(D.stages.f64_native,N.phase_seconds)&&same(D.stages.f64_installed,E.phase_seconds)&&same(D.stages.heaviside,V.phase_seconds),"all original stage deadlines");
 need(same(FD.original_workloads,{cases:28,backward_attempts_each:46,original_None_refusals_each:2,cold_images:2})&&V.case_count===52&&V.primary_calls===104&&V.continuations===4&&V.native_operations===108,"original finite populations");
 need(same(E.original_reference_identity,D.original_reference_identity)&&D.original_reference_identity.source_and_actual_build_equality_claimed===false,"source and original wheel build remain separate");
 const fjob=await read(D.f64.job),vjob=await read(D.heaviside.job),wf=await read(D.workflow);
 need(wf===D.whole_header+fjob.trimEnd()+"\n"+vjob.trimEnd()+"\n","whole workflow exact two-job concatenation");
 need(D.whole_header.includes("  push:\n    branches: [hia/continuation-20261215]\n")&&D.whole_header.includes("  workflow_dispatch: {}\n")&&D.whole_header.includes("permissions:\n  contents: read\n")&&D.whole_header.includes("  cancel-in-progress: false\n")&&D.whole_header.endsWith("jobs:\n"),"explicit branch trigger and read-only workflow");
 need(wf.split("uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803").length-1===4&&wf.split("persist-credentials: false").length-1===4&&wf.split("ref: ${{ github.sha }}").length-1===2,"four original pinned checkouts and actual current SHA");
 need(wf.split("uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02").length-1===2,"two original complete artifact uploads");
 const paths=b=>b.split("          sparse-checkout: |\n")[1].split("\n").map(l=>l.trim()).filter(Boolean);
 for(const [job,I,input,count,budget,limits]of [[fjob,E,D.f64.input,186,320,[10,10,1,5,5,220,42,5,5]],[vjob,V,D.heaviside.input,192,285,[10,10,1,5,247,5,5]]]){
  const blocks=job.split(/\n(?=      - name:)/),expected=[D.workflow.path,input.path,...I.files.map(p=>p.path)].sort();
  need(expected.length===count&&same(paths(blocks[1]),expected),"entire current checkout "+I.job);
  need(same(paths(blocks[2]).sort(),D.retained.files.map(p=>p.path).sort())&&blocks[2].includes("ref: "+D.retained.commit),"entire68 retained checkout "+I.job);
  const steps=[...job.matchAll(/^        timeout-minutes: ([0-9]+)$/gm)].map(m=>+m[1]);
  need(same(steps,limits)&&steps.reduce((a,b)=>a+b,0)<budget&&job.includes("    timeout-minutes: "+budget+"\n"),"complete original steps inside budget "+I.job);
  need(!job.includes("download-artifact")&&!job.includes("needs.")&&!job.includes("cp -")&&!job.includes("mv "),"no copied cross-job physical receipts "+I.job);
 }
 need(fjob.includes("path: .f64-leaf-version-current")&&fjob.includes("path: .f64-leaf-version-retained")&&fjob.includes('F64_LEAF_SCOPE="$RUNNER_TEMP/heptatorch-f64-leaf-version-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"'),"actual separate F64 roots");
 need(vjob.includes("path: .operator-profile-current")&&vjob.includes("path: .operator-profile-retained")&&vjob.includes('HEAVISIDE_PROFILE_SCOPE="$GITHUB_WORKSPACE/public-heaviside-profile-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"'),"actual separate Heaviside roots");
 need(fjob.includes("name: integrated-f64-installed-${{ github.run_id }}-${{ github.run_attempt }}")&&vjob.includes("name: integrated-public-heaviside-${{ github.run_id }}-${{ github.run_attempt }}"),"separate actual artifact names");
 const jd=D.heaviside.job_derivation,old=await read(jd.before_workflow),ob=old.split(/\n(?=      - name:)/),header=ob[0].slice(ob[0].indexOf("  public-heaviside-profile:\n")),before=header+"\n"+ob.slice(1).join("\n"),vb=vjob.split(/\n(?=      - name:)/);
 need(same(identityUTF8(before),jd.before_job_identity),"complete original Heaviside job identity");
 let current=before;
 for(const r of jd.complete_block_changes){need(ob[r.ordinal]===r.before&&current.split(r.before).length===2,"whole original job block "+r.ordinal);current=current.replace(r.before,r.after);}
 need(current===vjob,"whole forward Heaviside job");
 for(const r of jd.complete_block_changes.slice().reverse()){need(current.split(r.after).length===2,"whole inverse job block "+r.ordinal);current=current.replace(r.after,r.before);}
 need(current===before,"entire original Heaviside job restored");
 for(const i of jd.unchanged_complete_blocks)need(vb[i]===ob[i],"entire retained/scope block unchanged "+i);
 const preflight=await read(D.heaviside.preflight),marker="<<'PROFILE_PREFLIGHT'\n",start=vb[4].indexOf(marker),rest=vb[4].slice(start+marker.length),stop=rest.indexOf("\n          PROFILE_PREFLIGHT\n");
 need(start>=0&&stop>=0,"whole embedded preflight boundaries");
 const embedded=rest.slice(0,stop).split("\n").map(l=>{if(!l.startsWith("          "))throw Error("preflight indentation");return l.slice(10);}).join("\n")+"\n";
 need(embedded===preflight,"whole embedded preflight identical to declared source");
 need(vb[4].includes(D.heaviside.input.path)&&[4,5,6].every(i=>vb[i].includes(D.heaviside.input.sha256)),"preflight run and emitter bind one corrected input");
 need(vb[5].includes("14700s")&&vb[5].includes("--mode run")&&vb[6].includes("270s")&&vb[6].includes("--mode emit"),"original outer and emission deadlines");
 const hc=await read(V.programs.workflow),fix=D.corrected_prepublication_context;
 need(same(fix.after_program,V.programs.workflow)&&same(fix.after_input,D.heaviside.input),"actual job selects BASE3 correction");
 need(hc.includes('producer_context="child" if args.mode == "installation-read" else "parent"')&&hc.includes('need(dict(os.environ) == {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}')&&!hc.includes("os.environ.update("),"explicit original BASE3 read child without environment injection");
 need(HD.contexts.read_child_exact_BASE3===true&&HD.contexts.all_original_parent_ten_fields_unchanged===true&&HD.contexts.no_environment_fabrication===true,"complete genuine parent and separate read context");
 need(V.ordered_phases.includes("installation-read")&&!V.ordered_phases.includes("variant-install")&&V.phase_seconds["installation-read"]===600,"pure600-second current installation read replaces duplicate insertion");
 need(V.emission_role_count===272&&E.emission_role_count===340&&V.console_bytes===2097152&&E.console_bytes===2097152,"complete original bounded evidence rosters");
 need(D.no_new_protocol_or_memory_population===true&&Object.values(D.qualification).every(v=>v===false),"source-only composition with original test population");
 return {schema:"heptatorch.integrated-profile-two-job.complete-hosted-workflow-review.v1",status:"PASS_COMPLETE_HOSTED_TWO_JOB_SOURCE_COMPOSITION_ONLY",derivation:DERIVATION,workflow:D.workflow,profile:D.profile,component_findings:{f64:D.f64.review,heaviside:D.heaviside.review},complete_checks:checks,check_count:checks.length,whole_inputs:whole,whole_input_count:whole.length,whole_input_bytes:whole.reduce((s,p)=>s+p.bytes,0),runtime:{files:D.current_file_count,python:D.current_python_count,bytes:D.current_full_file_bytes},jobs:[{job:E.job,checkout:186,minutes:320,step_minutes:303},{job:V.job,checkout:192,minutes:285,step_minutes:283}],common:D.common,qualification:D.qualification};
})
