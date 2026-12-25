function canon(value){if(Array.isArray(value))return value.map(canon);if(value&&typeof value==="object"){const out={};for(const k of Object.keys(value).sort())out[k]=canon(value[k]);return out;}return value;}
function eq(a,b){return JSON.stringify(canon(a))===JSON.stringify(canon(b));}
function three(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function topBodies(raw){const starts=[...raw.matchAll(/^(def|class) ([A-Za-z_]\w*)[(:]/gm)];return starts.map((m,i)=>({kind:m[1],name:m[2],raw:raw.slice(m.index,i+1<starts.length?starts[i+1].index:raw.length)}));}
function brackets(raw){let stack=[],i=0,line=1;while(i<raw.length){const c=raw[i];if(c==="\n"){line++;i++;continue;}if(c==="#"){while(i<raw.length&&raw[i]!=="\n")i++;continue;}if(c==="'"||c==='"'){const q=raw.slice(i,i+3)===c.repeat(3)?c.repeat(3):c;i+=q.length;let closed=false;while(i<raw.length){if(raw[i]==="\\"){if(raw[i+1]==="\n")line++;i+=2;continue;}if(raw.slice(i,i+q.length)===q){i+=q.length;closed=true;break;}if(raw[i]==="\n")line++;i++;}if(!closed)throw Error("unclosed string at "+line);continue;}if("([{".includes(c)){stack.push([c,line]);}else if(")]}".includes(c)){const prev=stack.pop();if(!prev||"([{".indexOf(prev[0])!==")]}".indexOf(c))throw Error("mismatch "+c+" line "+line+" prev "+JSON.stringify(prev));}i++;}if(stack.length)throw Error("unclosed "+JSON.stringify(stack));return {lines:line,balanced:true};}
async function reviewPortableSourceOracle(IO,H,RI){
  const checks=[], reads=[], logical=[], cache=new Map();
  function check(ok,message){if(!ok)throw Error(message);checks.push(message);}
  const key=p=>p.path+"@"+p.blob_sha;
  async function many(pins){
    const absent=pins.filter(p=>!cache.has(key(p)));
    const unique=[...new Map(absent.map(p=>[key(p),p])).values()];
    const settled=await Promise.allSettled(unique.map(p=>IO.read(p)));
    for(let i=0;i<unique.length;i++){
      const p=unique[i], r=settled[i];
      check(r.status==="fulfilled","whole provider return "+p.path+"@"+p.blob_sha);
      const raw=r.value;
      check(eq(H.identity(raw),three(p)),"whole three identities "+p.path+"@"+p.blob_sha);
      cache.set(key(p),raw);reads.push(p);
    }
    return pins.map(p=>cache.get(key(p)));
  }
  async function one(p){return (await many([p]))[0];}
  const D=JSON.parse(await one(RI.bindings));
  const I=JSON.parse(await one(D.input));
  const docPins=[D.readme,D.origin_schema,D.boundary_review,D.common_forward_inverse.before];
  await many(docPins);
  const wheelIndex=JSON.parse(await one(RI.original_wheel_parts));
  check(wheelIndex.original_path==="compatibility/pytorch-official-wheel-members.json"&&wheelIndex.parts.length===6,"original wheel provenance full six-part carrier");
  const chunks=await many(wheelIndex.parts.map(p=>p.pin));
  let offset=0;
  for(let i=0;i<chunks.length;i++){check(wheelIndex.parts[i].ordinal===i&&wheelIndex.parts[i].byte_offset===offset,"complete original wheel part order "+i);offset+=H.identity(chunks[i]).bytes;}
  const wheelRaw=chunks.join("");
  check(offset===2227036&&eq(H.identity(wheelRaw),wheelIndex.identity),"whole original wheel anchor reconstructed without any prior cache");
  const wheelPin=I.files.find(p=>p.path===wheelIndex.original_path);
  check(wheelPin&&eq(three(wheelPin),wheelIndex.identity),"original whole wheel provenance is one unchanged runtime input");
  cache.set(key(wheelPin),wheelRaw);logical.push(wheelPin);
  await many(I.files);
  const OI=JSON.parse(await one(D.original_input)),wf=JSON.parse(await one(D.original_workflow));
  const rawByRole={};
  for(const [role,p] of Object.entries(D.programs)){rawByRole[role]=await one(p);}
  const get=p=>cache.get(key(p));
  check(I.schema==="heptatorch.portable-frozen-pytorch-source.input.v1","new explicit input schema");
  for(const [role,key] of Object.entries({common:"common",admission:"admission",content:"source_content",consumer:"consumer",preflight:"preflight"}))check(eq(D.programs[role],I.programs[key]),"review body belongs to exact actual input "+role);
  check(I.file_count===29&&I.python_files===11&&I.files.length===29,"complete29 inputs and11 Python files");
  check(I.file_bytes===I.files.reduce((n,p)=>n+p.bytes,0),"complete fixed byte census");
  check(eq(I.files.map(p=>p.path),[...new Set(I.files.map(p=>p.path))].sort()),"complete stable ordered runtime path set");
  check(I.source_commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"&&I.source_tree==="156b7013e253ac50abaa4de8a4d2e6dd7acbbb56"&&I.build_version==="2.15.0+cpu.frozen31a77fc9","frozen exact source and distinct build version");
  check(I.consumer_job==="portable-pytorch-source-oracle"&&I.consumer_scope==="heptatorch-portable-pytorch-source","new real consumer job/scope contract");
  check(eq(I.budgets,{checkout:300,export_read:1200,install:600,identity:300,run:4200,read:2400,report_bytes:512*2**20,source_bytes:32*2**30,source_archive_bytes:16*2**30,file_bytes:2*2**30,wheel_bytes:4*2**30,artifact_bytes:64*2**30,expanded_artifact_bytes:128*2**30}),"all exact explicit consumer bounds");
  check(300+1200+600+300+1200===3600&&I.budgets.run-3600===600,"new five-stage bound and finite retention margin");
  const fileMap=new Map(I.files.map(p=>[p.path,p]));
  for(const [role,p] of Object.entries(I.programs))check(eq(fileMap.get(p.path),p),"entire new program pin "+role);
  for(const [role,p] of Object.entries(I.producer))check(eq(fileMap.get(p.path),p),"entire old producer role "+role);
  check(eq(I.producer.program,D.original_producer)&&eq(I.producer.input,D.original_input)&&eq(I.producer.workflow,D.original_workflow)&&eq(I.producer.probe,D.original_probe),"original complete source, input, workflow and ec9 bindings");
  check(OI.file_count===22&&OI.python_files===6&&OI.file_bytes===2773223,"original22/6/2773223 population retained");
  for(const p of OI.files)check(eq(fileMap.get(p.path),p),"unchanged complete original input "+p.path);
  check(eq(OI.programs.build,I.producer.program)&&eq(OI.programs.probe,I.producer.probe),"original actual library and original probe");
  const originalFixed=[...OI.files,D.original_input,D.original_workflow];
  check(originalFixed.length===24&&new Set(originalFixed.map(p=>p.path)).size===24,"complete original Git checkout proof24 paths");
  const oldCheckout=wf.jobs["frozen-pytorch-cpu-canonical"].steps[0].with["sparse-checkout"].trim().split("\n").sort();
  check(eq(oldCheckout,originalFixed.map(p=>p.path).sort()),"original checkout was exactly the same24 complete files");
  check(wf.jobs["frozen-pytorch-cpu-canonical"]["timeout-minutes"]===360&&wf.jobs["frozen-pytorch-cpu-canonical"].steps.reduce((n,s)=>n+(s["timeout-minutes"]||0),0)===354,"old canonical360/354 workflow unchanged");
  check(OI.budgets.parent_seconds===18000&&OI.budgets.read_seconds===1200&&OI.budgets.build_seconds===10800,"original CPU build deadlines unchanged");
  const before=get(D.common_forward_inverse.before), current=rawByRole.common;
  let forward=before,reverse=current;
  for(const [i,e] of D.common_forward_inverse.literals.entries()){
    check(forward.split(e.before).length===2,"common unique forward literal "+i);
    forward=forward.replace(e.before,e.after);
  }
  for(const [i,e] of [...D.common_forward_inverse.literals].reverse().entries()){
    check(reverse.split(e.after).length===2,"common unique inverse literal "+i);
    reverse=reverse.replace(e.after,e.before);
  }
  check(forward===current&&reverse===before,"complete common before/after positive and inverse equality");
  const python=I.files.filter(p=>p.path.endsWith(".py"));
  const lexical=python.map(p=>({path:p.path,result:brackets(get(p))}));
  for(const row of lexical)check(row.result.balanced===true,"whole Python delimiter inspection "+row.path);
  const funcs={};
  for(const [role,raw] of Object.entries(rawByRole)){
    funcs[role]=topBodies(raw).map(f=>({kind:f.kind,name:f.name,...H.identity(f.raw)}));
    check(new Set(funcs[role].map(f=>f.name)).size===funcs[role].length,"all unique complete top-level definitions "+role);
  }
  function functionRaw(role,name){const f=topBodies(rawByRole[role]).find(f=>f.name===name);check(!!f,"complete function present "+role+"."+name);return f.raw;}
  function includesAll(role,name,texts){const raw=functionRaw(role,name);for(const text of texts)check(raw.includes(text),"exact source interface "+role+"."+name+": "+text);}
  includesAll("common","consumer_context",["sys.version_info[:2] == (3, 12)","sys.flags.isolated == 1","GITHUB_WORKSPACE","RUNNER_TEMP",'spec["consumer_job"]','spec["consumer_scope"]']);
  includesAll("common","collect_checkout",['"/usr/bin/git", "rev-parse", "HEAD"','"/usr/bin/git", "cat-file", "commit", head','"/usr/bin/git", "cat-file", "tree", oid','identity(raw, "commit")','identity(body, "tree")','pin["blob_sha"]']);
  includesAll("common","verify_checkout",['row["stage"] == "producer-checkout"','row["fully_waited"] is True','row["timed_out"] is False','row["process_group_cleanup"] is False','same(proof["paths"], expected_paths)','traversed == set(trees)','fact["stat"]["st_mode"]']);
  includesAll("common","deadline",["primary = None","except BaseException as error:","primary = error","if primary is None:","old_timer[0] - elapsed"]);
  includesAll("common","clean_environment",['PIP_NO_INDEX="1"','GIT_CONFIG_KEY_0="protocol.allow"','GIT_CONFIG_VALUE_0="never"']);
  includesAll("admission","admit_original",['context = producer["context10"]','report["status"] == O.PASS','readback["status"] == "PASS_COMPLETE_EXACT_FROZEN_CPU_SOURCE_BUILD_READBACK"','readback["exact_source_oracle_qualification"] is True','sorted(observed) == retained_names','git_commit_tree_verification_required_from_caller=True','portable_source_oracle_qualification=False']);
  check(!rawByRole.admission.includes("O.context(")&&!rawByRole.admission.includes("O.bind(")&&!rawByRole.admission.includes("O.read_complete("),"admission does not impersonate original context or reenter old reader");
  includesAll("content","verify_artifact_archive",['fact["sha256"] == origin["artifact"]["archive_sha256"]','zipfile.ZipFile(archive_path)','archive.open(item)','A.same(actual, A.simple(pin))','seen == set(expected)']);
  includesAll("content","snapshot_contract",['O.identity(body, "commit")','O.tree_identity(repo["entries"])','I["source"]["direct_gitlinks"]','I["upstream_files"]','not queue and count == snapshot["complete_file_count"]']);
  includesAll("content","source_archive",['tarfile.open(path, "r|gz")','A.same(actual, O.simple(row["fact"]))','seen == set(expected)','A.same(urls, repo["submodule_urls"])']);
  includesAll("content","materializations",['worktree-before','canonical_process_stdout','row["original_git_process_index"]','row["crlf_to_lf_only"]','original_live_source_inodes_recreated=False']);
  includesAll("content","dependencies",["O.wheel_details(path, include_members=True)",'historical["direct_requirements"]','E.read("dependencies.lock") == lock','E.read("runtime-dependencies.lock") == runtime']);
  includesAll("consumer","verify_export",["A.verify_checkout(",".admit_original(A, O, OI, checkout, artifact, origin, custody)",".verify_artifact_archive(A, origin, archive, custody)",".verify_content(A, O, OI, origin, artifact, custody)"]);
  includesAll("consumer","install_commands",['"venv", "--copies"','"--no-index"','"--require-hashes"','"--no-compile"','"--no-deps"','runtime-dependencies.lock']);
  includesAll("consumer","identity_request",['context=consumer_context','historical_producer_context=origin["producer"]["context10"]','source_boundary="complete archived producer evidence; import exclusion root"']);
  includesAll("consumer","validate_installation",['row["pid"]','probe["request"], request_fact','probe["version"], content["historical_identity"]["version"]','A.same(distributions, expected_versions)','O.installed_wheel_files(','A.same(installed, saved_installed)','identity_command(OI, repository, output, request_fact)']);
  includesAll("consumer","run",['supervisor.start_stage("complete-export-before", I["budgets"]["export_read"])','supervisor.start_stage("complete-export-after", I["budgets"]["export_read"])','A.same(before, after)','report["actual_Torch_executed"] = None','report["exact_source_oracle_qualification"] = False','report["portable_installed_oracle_qualification"] = False']);
  includesAll("consumer","read_installation",['PASS_COMPLETE_FAILED_PORTABLE_SOURCE_RETENTION','exact_source_oracle_qualification=False','portable_installed_oracle_qualification=False','A.same(exported, original)','validate_installation(','actual_Torch_reexecuted=False']);
  includesAll("consumer","retained",['directories.remove("work")','custody.fact(output / relative','sorted(names)']);
  includesAll("preflight","main",['compile(body, str(path), "exec")','sys.flags.no_site == 1','sum(row["Python_compiled"] for row in result["files"]) == I["python_files"]']);
  check(!rawByRole.consumer.includes("O.context(")&&!rawByRole.consumer.includes("O.bind(")&&!rawByRole.consumer.includes("O.read_complete("),"consumer never calls original context-bound producer admission");
  const original=get(D.original_producer),originalDefs=topBodies(original);
  const helpers=D.original_functions_retained_by_fixed_library.map(name=>{
    const f=originalDefs.find(f=>f.name===name);check(!!f,"entire unchanged original helper "+name);return {name,...H.identity(f.raw)};
  });
  const originSchema=JSON.parse(get(D.origin_schema));
  check(originSchema.properties.producer.properties.context10.required.length===10&&originSchema.properties.members.items.required.length===4,"parameter schema has both full context and complete member identities");
  check(originSchema.properties.artifact.properties.archive_sha256.pattern==="^[0-9a-f]{64}$","origin externally pins complete archive SHA");
  const readme=get(D.readme);
  for(const text of ["No successful exact31a artifact","4,200-second","2,400-second","No actual Actions workflow","PASS_COMPLETE_FAILED_PORTABLE_SOURCE_RETENTION"])check(readme.includes(text),"precise public limitation and budget: "+text);
  for(const claim of D.portable_semantics)check(funcs[claim.module].some(f=>f.name===claim.function),"complete source body for bounded claim "+claim.function);
  check(Object.values(D.authority).every(v=>v===false),"hosted package records no fabricated execution/fixture/workflow");
  const report={schema:"heptatorch.portable-source.hosted-complete-review.v1",status:"PASS_COMPLETE_STATIC_PORTABLE_SOURCE_CANDIDATE_REVIEW",
    input:D.input,bindings:RI.bindings,checks,check_count:checks.length,
    physical_files:reads,physical_file_count:reads.length,physical_bytes:reads.reduce((n,p)=>n+p.bytes,0),
    logical_whole_files:logical,logical_whole_bytes:logical.reduce((n,p)=>n+p.bytes,0),
    runtime:{file_count:I.file_count,python_files:I.python_files,file_bytes:I.file_bytes,files:I.files},
    complete_top_level_definitions:funcs,unchanged_original_library_functions:helpers,lexical_delimiter_inspection:lexical,
    stage_budget:{new_run_seconds:4200,sequential_stage_sum:3600,retention_margin:600,new_read_seconds:2400,original_job_minutes:360,original_explicit_noncheckout_minutes:354},
    authority:{actual_CPython:false,actual_CPU_compilation:false,actual_Torch:false,actual_HIA:false,successful_original_artifact:false,portable_oracle_qualification:false,native_numeric_qualification:false,full_PyTorch_qualification:false,actual_workflow:false},
    limitations:["This review executes JavaScript content and interface checks only; the actual complete CPython compile gate is provided but not executed.",
      "No successful exact31a artifact, actual wheel filename/size or original run success is fabricated.",
      "Fresh offline installation and complete reader execution remain pending a genuine complete successful canonical artifact.",
      "Original producer jobs and all old qualification boundaries are unchanged." ]};
  return report;
}
