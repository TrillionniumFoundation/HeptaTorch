async function reviewOperatorWheelWorkflow(IO,H,RI) {
  const checks=[],reads=new Map(),bodies=new Map();
  const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?
    Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
  const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  const identity=p=>Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,p[k]]));
  function need(ok,label,ledger=checks){if(!ok)throw Error(label);ledger.push(label);}
  async function read(p,ledger=checks){
    const key=p.path+"|"+p.blob_sha;
    if(bodies.has(key))return bodies.get(key);
    const raw=await IO.read(p);
    need(same(H.identity(raw),identity(p)),"whole three identities: "+p.path,ledger);
    reads.set(key,{path:p.path,...identity(p)});bodies.set(key,raw);return raw;
  }
  async function batch(rows){
    for(let i=0;i<rows.length;i+=5){
      const group=rows.slice(i,i+5),ledgers=group.map(()=>[]);
      const results=await Promise.allSettled(group.map((p,j)=>read(p,ledgers[j])));
      for(const ledger of ledgers)checks.push(...ledger);
      for(const r of results)need(r.status==="fulfilled",r.status==="rejected"?String(r.reason):"whole input available");
    }
  }
  function fn(raw,name){
    const a=raw.indexOf("def "+name+"(");need(a>=0,"complete function present "+name);
    const tail=raw.slice(a);let b=tail.indexOf("\ndef ",4);
    const end=tail.indexOf('\nif __name__ == "__main__":');
    if(end>=0&&(b<0||end<b))b=end;
    return (b<0?tail:tail.slice(0,b)).trimEnd()+"\n";
  }
  function replay(raw,edits,reverse=false){
    const seq=reverse?[...edits].reverse():edits;
    for(const e of seq){
      const before=reverse?e.after:e.before,after=reverse?e.before:e.after;
      need(typeof before==="string"&&typeof after==="string"&&before!==after
           &&Number.isInteger(e.count)&&e.count>0,"typed exact literal declaration");
      if(before===""){
        need(reverse&&after==="      - 'Makefile'\n","only declared deleted Makefile event line");
        const anchor="      - 'tests/current_operator_wheel_v1/**'\n";
        need(raw.split(anchor).length===2,"unique declared event insertion anchor");
        raw=raw.replace(anchor,anchor+after);continue;
      }
      need(raw.split(before).length-1===e.count,"exact literal count "+before.slice(0,70));
      raw=raw.split(before).join(after);
    }
    return raw;
  }
  function delimiters(raw){
    const stack=[];let i=0;
    while(i<raw.length){
      const c=raw[i];
      if(c==="#"){const e=raw.indexOf("\n",i);i=e<0?raw.length:e+1;continue;}
      if(c==="'"||c==='"'){
        const triple=raw.slice(i,i+3)===c.repeat(3),end=triple?c.repeat(3):c;i+=end.length;
        let closed=false;
        while(i<raw.length){if(raw[i]==="\\"){i+=2;continue;}
          if(raw.slice(i,i+end.length)===end){i+=end.length;closed=true;break;}i++;}
        if(!closed)throw Error("incomplete source string literal");continue;
      }
      if("([{".includes(c))stack.push(c);
      if(")]}".includes(c)&&stack.pop()!=={")":"(","]":"[","}":"{"}[c])throw Error("mismatched source delimiter");
      i++;
    }
    need(stack.length===0,"source delimiter balance");
  }
  const D=JSON.parse(await read(RI.derivation));
  const W=JSON.parse(await read(D.execution.input));
  await batch(W.files);
  const byPath=Object.fromEntries(W.files.map(p=>[p.path,p]));
  const body=p=>bodies.get(p.path+"|"+p.blob_sha);
  const wheel=JSON.parse(await read(D.parents.wheel_ready));
  const base=JSON.parse(await read(D.parents.base_workflow_input));
  const I=JSON.parse(body(W.inputs.build));
  const current={files:W.files.length,python:W.files.filter(p=>p.path.endsWith(".py")).length,
                 bytes:W.files.reduce((n,p)=>n+p.bytes,0)};
  need(same(current,{files:84,python:41,bytes:18817939}),"whole84/41/18817939 runtime census");
  need(W.file_count===84&&W.python_count===41&&W.full_file_bytes===18817939,"declared complete runtime census");
  need(same(W.files.map(p=>p.path),[...new Set(W.files.map(p=>p.path))].sort()),"unique Python-ordered runtime paths");
  need(wheel.file_count===81&&wheel.python_count===38&&wheel.full_file_bytes===18763194,"fixed original81 wheel closure");
  for(const p of wheel.runtime_files)need(same(p,byPath[p.path]),"whole unchanged wheel dependency "+p.path);
  for(const p of base.files)need(same(p,byPath[p.path]),"all74 original base dependencies "+p.path);
  for(const p of [...Object.values(W.programs),...Object.values(W.inputs)])
    need(same(p,byPath[p.path]),"exact final role in runtime "+p.path);
  const union=[...wheel.runtime_files,...D.runtime_union.new_files].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  need(same(union,W.files),"exact81 plus three new runtime files and no second dependency tree");
  need(same(W.retained_files,base.retained_files)&&W.retained_files.length===68
       &&W.retained_commit===base.retained_commit&&W.retained_tree===base.retained_tree,
       "unchanged full retained68 declaration, not a hosted physical-read claim");
  need(same(W.source_runtime,I.after_runtime)&&same(W.source_runtime,
       {blob_sha:"775ed658a4e089c07c87319302018fee264f2f42",bytes:14696970,
        sha256:"7b72a21b16ac1bb7b762280b35a8b0605b85f2d124fdaa6beca463596e771e7c"}),
       "same fixed source775 build contract");
  need(I.external_calls===22463&&Object.keys(I.unchanged_objects).length===45
       &&Object.keys(I.limits).length===14,"original45 objects22463 calls and14 limits retained");
  const parts=JSON.parse(body(I.fixed.aggregate_parts));
  need(same(parts,I.aggregate_parts)&&parts.parts_count===21,"full fixed21-part carrier manifest");
  let offset=0;const full=[];
  for(let n=0;n<parts.parts.length;n++){
    const row=parts.parts[n],raw=body(row.pin);
    need(row.ordinal===n&&row.byte_offset===offset&&typeof raw==="string"
         &&same(row.pin,byPath[row.pin.path]),"whole contiguous source part "+n);
    full.push(raw);offset+=row.pin.bytes;
  }
  need(offset===14593108&&same(H.identity(full.join("")),identity(parts.logical_original)),
       "explicit whole14593108 original6fa reassembly from21 inputs");
  const driver=body(D.execution.workflow),inspector=body(D.execution.inspector),
        preflight=body(D.execution.preflight),oldPre=body(D.parents.base_preflight),
        BW=body(D.parents.base_workflow),B=body(W.programs.build);
  need(typeof driver==="string"&&typeof inspector==="string"&&typeof preflight==="string",
       "all three new complete Python bodies in whole runtime");
  const prior=await read(D.parents.prior_stage_driver);
  for(const row of D.base_helpers_called_without_edits){
    need(fn(BW,row.name)===row.body&&same(H.identity(row.body),row.identity),
         "whole unmodified base helper "+row.name);
    need(driver.includes("BW."+row.name+"(")||driver.includes('].'+row.name+"("),
         "actual new caller uses original helper "+row.name);
  }
  for(const row of D.copied_complete_functions)
    need(fn(prior,row.name)===row.body&&fn(driver,row.name)===row.body
         &&same(H.identity(row.body),row.identity),"complete copied parent helper "+row.name);
  need(fn(prior,"emit").replace("_heaviside_original_emitter","_wheel_original_emitter")===fn(driver,"emit"),
       "single emitter module-name edit and unchanged original priority helper call");
  need(replay(oldPre,D.preflight_literal_edits)===preflight,"entire preflight seven-edit forward");
  need(replay(preflight,D.preflight_literal_edits,true)===oldPre,"entire preflight seven-edit inverse");
  const declarationNames=raw=>new Set([...raw.matchAll(/^(?:def |class )([A-Za-z_]\w*)|^([A-Z][A-Z0-9_]*)\s*=/gm)]
                                    .map(m=>m[1]||m[2]));
  for(const [prefix,raw] of [["B",B],["BW",BW]]){
    const names=declarationNames(raw);
    for(const name of new Set([...driver.matchAll(new RegExp("\\b"+prefix+"\\.([A-Za-z_]\\w*)","g"))].map(m=>m[1])))
      need(names.has(name),"real existing provider member "+prefix+"."+name);
  }
  need(!driver.includes("BW.setup(")&&!/\bos\.environ\[[^\]]+\]\s*=/.test(driver),
       "new real job is validated without impersonating the original base job");
  need(driver.includes('JOB = "operator-wheel"')&&driver.includes('"operator-wheel-" + context["GITHUB_RUN_ID"]')
       &&preflight.includes('context["GITHUB_JOB"] == "operator-wheel"'),
       "preflight and driver bind same actual job/run/attempt");
  need(driver.includes('value["source_runtime"] == B.EXPECTED_RUNTIME')
       &&driver.includes('and "execution_error" not in receipt')
       &&driver.includes('stdout = None if label in ("venv", "offline-pip")'),
       "actual provider constant and raw non-JSON child streams match the interface");

  const smokeD=JSON.parse(await read(D.parents.wheel_smoke_derivation));
  const oldSmoke=await read(smokeD.before),smoke=body(smokeD.after);
  need(replay(oldSmoke,smokeD.complete_literal_edits)===smoke,"whole original three-case smoke forward");
  need(replay(smoke,smokeD.complete_literal_edits,true)===oldSmoke,"whole original three-case smoke inverse");
  for(const name of ["need","identity","error_record","write_json","read_transport","run_case"])
    need(fn(oldSmoke,name)===fn(smoke,name),"unchanged complete finite smoke function "+name);
  need(oldSmoke.slice(oldSmoke.indexOf("CASES = ("),oldSmoke.indexOf("def need("))===
       smoke.slice(smoke.indexOf("CASES = ("),smoke.indexOf("def need(")),
       "all three original expected cases and five trace-file contracts unchanged");
  need(smoke.includes('loader.open_bundle(installation, profile=PROFILE)')
       &&smoke.includes('origin.is_relative_to(installation)')
       &&smoke.includes('profile.session(timeout=timeout, trace_directory=trace)')
       &&smoke.includes('report["original_profile_qualification_unchanged"]'),
       "actual installed package factory and independent numerical scope");
  const exporter=body(W.programs.wheel_exporter),runtime=body(W.programs.wheel_runtime);
  for(const needle of ['with base_profile(installation, R) as base:','before export','after export',
      'original_complete_reader_called_before_and_after=True','relocated_native_execution_qualified=False',
      'actual_wheel_installation=False'])
    need(exporter.includes(needle),"original exporter contract "+needle);
  need(same(W.programs.wheel_exporter,wheel.exporter)
       &&same(W.programs.wheel_runtime,wheel.package_programs["_runtime.py"])
       &&same(W.programs.wheel_init,wheel.package_programs["__init__.py"])
       &&same(W.programs.wheel_functional,wheel.functional_smoke),"exact root frozen four wheel programs");
  for(const pin of Object.values(wheel.package_programs))
    need(inspector.includes(pin.blob_sha)&&inspector.includes(pin.sha256),
         "fixed whole installed loader before import "+pin.path);
  for(const needle of [
      'sysconfig.get_path("platlib")','sysconfig.get_path("purelib")',
      'Path(sys.base_prefix).resolve(strict=True) != venv',
      'config.get("include-system-site-packages") == "false"',
      'identity(export_raw)["sha256"] == export_sha256',
      'identity(pip_raw)["sha256"] == pip_sha256',
      'len(installed["install"]) == 1','len(members) == 25',
      'actual_files == set(bodies)','len(installed_rows) == len(bodies)',
      'fixed installed public loader before import','package = importlib.import_module(PACKAGE)',
      'package.inspect_bundle(site, profile=PROFILE)','actual_native_processes_started=0',
      'actual_Torch_execution=False','full_PyTorch_qualification=False'])
    need(inspector.includes(needle),"whole positive installed-reader contract "+needle);
  need(inspector.includes('row["download_info"]["url"] == wheel.as_uri()')
       &&inspector.includes('bodies[info_name + "/INSTALLER"] == b"pip\\n"')
       &&inspector.includes('bodies[info_name + "/REQUESTED"] == b""')
       &&inspector.includes('("INSTALLER", "REQUESTED", "direct_url.json")'),
       "one exact local wheel and complete standard installation markers");
  for(const needle of [
      '"-m", "venv", "--copies"','"--isolated", "--disable-pip-version-check"',
      '"--no-cache-dir", "install", "--no-index", "--no-deps", "--no-compile"',
      '"--installation", site','B.same(value, earlier["value"])',
      'B.same(case["observed"], prior_cases[ordinal]["observed"])',
      'same real preflight job context','"actual_relocated_native_processes"] = None'])
    need(driver.includes(needle),"new real orchestration contract "+needle);
  need(!fn(runtime,"_inspect").includes("repository")&&!fn(runtime,"open_bundle").includes("repository"),
       "installed original reader/factory does not reopen repository");
  for(const [name,raw] of [["driver",driver],["inspector",inspector],["preflight",preflight]]){
    delimiters(raw);need(!raw.includes("\t"),"new "+name+" has no tab indentation");
  }
  const phaseMatch=driver.match(/^PHASES = \(([\s\S]*?)\)\nCAPS = \(([^)]*)\)/m);
  need(phaseMatch!==null,"complete actual phase declarations");
  const phases=JSON.parse("["+phaseMatch[1]+"]"),caps=JSON.parse("["+phaseMatch[2]+"]");
  need(same(phases,["python-source","build","read","install","functional","export","venv",
       "offline-pip","inspect","wheel-functional","wheel-read"])
       &&same(caps,[300,4200,600,600,600,1200,300,600,600,600,600]),"exact original five plus six wheel stages");
  need(same(Object.fromEntries(phases.map((name,i)=>[name,caps[i]])),W.phase_seconds)
       &&W.serial_phase_seconds===10200&&caps.reduce((a,b)=>a+b,0)===10200,
       "entire stage cap table matches executed order");
  need(W.workflow_seconds===10620&&W.workflow_step_minutes===179&&W.job_minutes===220
       &&10620+30<179*60&&10+10+1+5+179+5+5===215&&215<220,
       "all original and new bounded stage/step/job envelopes");
  need(same(I.budgets,{recovery_parent_seconds:2040,recovery_driver_seconds:900,source_seconds:600,
       cold_seconds:330,tool_seconds:120,report_bytes:67108864,
       physical_file_bytes:67108864,output_tree_bytes:1073741824}),"unchanged original producer and child budgets");
  need(W.emission_role_count===136&&W.emission_roles.length===136&&W.priority_roles.length===25
       &&W.console_bytes===2097152,"single bounded136-role25-priority emission");
  need(same(W.emission_roles.slice(0,82),base.emission_roles)
       &&same(W.priority_roles.slice(0,11),base.priority_roles),"all original82 roles and11 priorities keep exact order");
  need(new Set(W.emission_roles.map(x=>x.role)).size===136&&new Set(W.emission_roles.map(x=>x.path)).size===136,
       "unique complete role and path pairs");
  const roles=Object.fromEntries(W.emission_roles.map(x=>[x.role,x.path]));
  for(const name of W.finite_original_case_names){
    need(roles["wheel-"+name+"-case"]==="wheel-functional/"+name+"/case.json"
         &&roles["wheel-"+name+"-transport"]==="wheel-functional/"+name+"/native/transport.json"
         &&W.priority_roles.includes("wheel-"+name+"-case")
         &&W.priority_roles.includes("wheel-"+name+"-transport"),"whole original installed case and transport priority "+name);
    for(const f of ["requests.frames.bin","responses.frames.bin","frames.jsonl","stderr.bin","stdout-after-responses.bin"])
      need(roles["wheel-"+name+"-"+f]==="wheel-functional/"+name+"/native/"+f,"whole stopped trace retained "+name+"/"+f);
  }
  for(const label of phases.slice(5))for(const name of ["runner.json","runner.stdout","runner.stderr","supervisor-mirror.stdout"])
    need(roles["stage-"+label+"-"+name]==="stages/"+label+"/"+name,"original complete child evidence "+label+"/"+name);
  for(const role of ["wheel-functional-report","wheel-export-report","wheel-export-failure","offline-pip-report",
                    "wheel-inspection-report","wheel-inspection-failure","wheel-readback-report","wheel-readback-failure"])
    need(W.priority_roles.includes(role)&&typeof roles[role]==="string","complete new priority "+role);

  const render=(template,pin,pre,current,retained)=>template.replaceAll("@GH@","$"+"{{")
      .replace("__CURRENT_PATHS__",current.map(p=>"            "+p).join("\n"))
      .replace("__RETAINED_PATHS__",retained.map(p=>"            "+p).join("\n"))
      .replaceAll("__W_SHA__",pin.sha256)
      .replace("__PREFLIGHT_BODY__",pre.trimEnd().split("\n").map(x=>"          "+x).join("\n"));
  const oldYaml=await read(D.parents.base_workflow_yaml),yaml=await read(D.execution.workflow_yaml);
  const oldCurrent=[...new Set(base.files.map(p=>p.path).concat(D.parents.base_workflow_input.path,D.parents.base_workflow_yaml.path))].sort();
  const oldRetained=base.retained_files.map(p=>p.path);
  need(render(D.workflow_template.original,D.parents.base_workflow_input,oldPre,oldCurrent,oldRetained)===oldYaml,
       "whole original base workflow template reconstructs unchanged c28");
  need(replay(D.workflow_template.original,D.workflow_template.literal_edits)===D.workflow_template.after,
       "whole workflow template exact15-literal forward");
  need(replay(D.workflow_template.after,D.workflow_template.literal_edits,true)===D.workflow_template.original,
       "whole workflow template inverse including exact deleted Makefile event anchor");
  const currentPaths=[...new Set(W.files.map(p=>p.path).concat(D.execution.input.path,D.execution.workflow_yaml.path))].sort();
  const retainedPaths=W.retained_files.map(p=>p.path).sort();
  need(currentPaths.length===86&&retainedPaths.length===68
       &&same(currentPaths,D.workflow_template.current)&&same(retainedPaths,D.workflow_template.retained),
       "exact86 current and68 original retained checkout paths");
  need(render(D.workflow_template.after,D.execution.input,preflight,currentPaths,retainedPaths)===yaml,
       "entire new workflow rendered from fixed complete bodies and pins");
  need(yaml.split(D.execution.input.sha256).length-1===3&&yaml.includes("  operator-wheel:")
       &&yaml.includes("path: .operator-profile-current")&&yaml.includes("path: .operator-profile-retained")
       &&yaml.includes('OPERATOR_WHEEL_SCOPE="$GITHUB_WORKSPACE/operator-wheel-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"'),
       "three exact W hashes and actual real output/checkouts");
  need(!yaml.includes("      - 'Makefile'")&&!/^\s*(?:cat|tee)\s/m.test(yaml)
       &&yaml.includes("compression-level: 0")&&yaml.includes("include-hidden-files: true")
       &&yaml.includes("if: $"+"{{ always() && env.OPERATOR_WHEEL_SCOPE != '' }}"),
       "independent narrow event plus complete always artifact and no unbudgeted child output");
  await read(D.readme);
  for(const p of RI.peers||[])await read(p);
  const completeFiles=[...reads.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:a.blob_sha<b.blob_sha?-1:a.blob_sha>b.blob_sha?1:0);
  return canonical({
    schema:"heptatorch.operator775.offline-wheel.hosted-workflow-review.v1",
    status:"PASS_COMPLETE_HOSTED_WHEEL_WORKFLOW_SOURCE_AND_INTERFACE_REVIEW_ONLY",
    checks:checks.length,complete_files:completeFiles,whole_file_count:completeFiles.length,
    whole_file_bytes:completeFiles.reduce((n,p)=>n+p.bytes,0),runtime_census:current,
    explicit_original6fa_reassembly:parts.logical_original,
    original_base_helpers:D.base_helpers_called_without_edits.map(x=>({name:x.name,identity:x.identity})),
    copied_parent_functions:D.copied_complete_functions.map(x=>({name:x.name,identity:x.identity})),
    preflight_full_forward_inverse:true,workflow_full_forward_inverse:true,
    original_smoke_full_forward_inverse:true,original_finite_cases:3,
    current_checkout:86,retained_checkout:68,all_136_roles_and25_priorities:true,
    budgets:D.budgets,programs:D.execution,
    qualification:{actual_CPython:false,actual_HIA_compilation:false,actual_wheel_export:false,
      actual_pip_installation:false,actual_relocated_native_execution:false,actual_Torch:false,
      full_PyTorch_qualification:false,historical_numeric_qualification_transferred:false},
    retained_files_scope:"Exact original68 descriptor list preserved; hosted review does not claim physical checkout reads.",
    permissions:{refs_written:false,Actions_logs_read:false,Actions_artifacts_read:false,
      new_protocol_or_memory_test_cases:false},
    observations:checks
  });
}
