function reviewArgSourceTerminal(I, terminalRaw, declarationRaw, H) {
 const checks=[],files=[],events=[],same=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
 const need=(v,label)=>{checks.push({label,pass:!!v});if(!v)throw Error(label);};
 const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
 const equal=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const b64=s=>{need(/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s),"canonical base64 alphabet and padding");const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",a=[];for(let i=0;i<s.length;i+=4){const n=(alphabet.indexOf(s[i])<<18)|(alphabet.indexOf(s[i+1])<<12)|((s[i+2]==="="?0:alphabet.indexOf(s[i+2]))<<6)|(s[i+3]==="="?0:alphabet.indexOf(s[i+3]));a.push(n>>>16&255);if(s[i+2]!=="=")a.push(n>>>8&255);if(s[i+3]!=="=")a.push(n&255);}need(a.every(n=>n<128),"this complete actual payload is byte-exact ASCII");return String.fromCharCode(...a);};
 need(same(H.identity(terminalRaw),I.terminal),"complete original terminal identity");
 need(same(H.identity(declarationRaw),I.declaration),"complete frozen input declaration identity");
 need(terminalRaw.includes("git checkout --progress --force "+I.head),"actual checkout exact head in original terminal");
 const marker="HEPTATORCH_ARG_REDUCE_SOURCE_V1 ";
 for(const[i,line]of terminalRaw.split("\n").entries()){const text=line.replace(/^\uFEFF?\d{4}-\d\d-\d\dT[\d:.]+Z /,"");if(text.startsWith(marker))events.push({line:i+1,value:JSON.parse(text.slice(marker.length))});}
 let current=null;
 for(const e of events){const v=e.value;if(v.kind==="begin"){need(!current&&!files.some(f=>f.name===v.path),"one exact file begin "+v.path);current={name:v.path,begin:v,line_begin:e.line,raw:"",parts:[]};}
 else if(v.kind==="part"){need(current&&current.name===v.path&&v.ordinal===current.parts.length&&v.offset_bytes===current.raw.length,"contiguous ordered part "+v.path+"/"+v.ordinal);const raw=b64(v.base64);need(raw.length<=12288&&same(H.identity(raw),v),"whole physical part identity "+v.path+"/"+v.ordinal);current.raw+=raw;current.parts.push({ordinal:v.ordinal,offset_bytes:v.offset_bytes,identity:H.identity(raw),line:e.line});}
 else if(v.kind==="end"){need(current&&current.name===v.path&&current.parts.length===v.part_count&&current.begin.part_count===v.part_count&&current.raw.length===v.complete_bytes&&same(H.identity(current.raw),v.complete_identity)&&same(current.begin.complete_identity,v.complete_identity),"whole ordered file plus begin/end identity "+v.path);current.identity=H.identity(current.raw);current.line_end=e.line;files.push(current);current=null;}
 else need(false,"known transport event");}
 const expected=["complete-input-readback.json","arg46.stdout","arg46.stderr","arg46.exit","arg46/source-report.json","complete-actual-readback.json"];
 need(!current&&equal(files.map(x=>x.name),expected),"exact five original records and complete final readback");
 const by=Object.fromEntries(files.map(f=>[f.name,f])),read=n=>JSON.parse(by[n].raw),D=JSON.parse(declarationRaw),pre=read("complete-input-readback.json"),end=read("complete-actual-readback.json");
 need(pre.status==="PASS_COMPLETE_SOURCE_INPUTS"&&pre.actual_CPython===true&&pre.actual_native===false&&pre.actual_Torch===false&&pre.actual_HIA_compiler===false,"actual complete SOURCE preflight and precise execution scope");
 need(equal(pre.inputs,[I.declaration,...D.files])&&equal(pre.input_declaration,I.declaration),"all five original fixed input identities");
 need(equal(pre.compiled_python,D.files.filter(p=>p.path.endsWith(".py")))&&pre.compiled_python.length===3,"all three actual complete Python sources compiled");
 for(const [role,count,schema]of [["arg46",46,"heptatorch.public.arg-reduce.source-controls.v1"]]){
  const report=read(role+"/source-report.json"),stdout=read(role+".stdout");
  need(report.schema===schema&&report.status==="PASS_SOURCE_CONTROLS"&&report.checks.length===count&&new Set(report.checks.map(x=>x.name)).size===count&&report.checks.every(x=>x.status==="PASS"),"actual whole "+count+" unique original SOURCE controls");
  need(report.CPython_source_compiled===true&&report.call_recorder_is_explicit_fixture===true&&report.numerical_tensor_math_performed===false&&report.native_executed===false&&report.HIA_compiler_executed===false&&report.Torch_executed===false&&!report.failure,"actual CPython recorder scope "+role);
  need(by[role+".exit"].raw==="0\n"&&by[role+".stderr"].raw==="","original exit0 and complete empty stderr "+role);
  need(stdout.status===report.status&&stdout.checks===count&&same(stdout.report,by[role+"/source-report.json"].identity),"original stdout binds full raw report "+role);
  need(equal(end.complete_original_reports[role],report)&&end.complete_original_exit_codes[role]===0,"final readback retains whole original report and exit "+role);
 }
 need(read("arg46/source-report.json").actual_selected_source_methods_executed===true&&read("arg46/source-report.json").original_runtime_helpers_preserved_verbatim===true,"actual selected Arg methods and original Runtime helpers preserved");
 need(equal(end.files,files.slice(0,5).map(x=>({path:x.name,...x.identity}))),"final readback exact five original file identities");
 need(end.status==="PASS46_ACTUAL_CPYTHON_SOURCE_CONTROLS_ONLY"&&end.complete_primary===null&&end.complete_validation_failures.length===0&&end.missing_or_unreadable_files.length===0,"complete final real SOURCE readback success without suppressed failure");
 need(end.actual_CPython===true&&end.actual_HIA_compiler===false&&end.actual_native===false&&end.actual_Torch===false&&end.numerical_tensor_math_performed===false&&end.full_PyTorch_qualification===false&&end.candidate_installation_admitted===false,"no native/Torch/installation overclaim");
 need(Object.values(end.actual_workflow_step_outcomes).every(x=>x==="success")&&Object.keys(end.actual_workflow_step_outcomes).length===2,"two actual workflow step outcomes");
 return{schema:"heptatorch.public-arg-reduce.independent-actual-SOURCE-terminal-review.v1",status:"PASS_ACTUAL_CPYTHON_ARG46_COMPLETE_TERMINAL",head:I.head,run_id:I.run_id,job_id:I.job_id,terminal:I.terminal,declaration:I.declaration,transport_events:events.length,part_count:files.reduce((n,f)=>n+f.parts.length,0),checked:checks.length,checks,files:files.map(({raw,begin,...rest})=>rest),complete_original_files:files.map(({name,raw,identity})=>({name,raw,identity})),actual_CPython:true,actual_source_controls:{arg46:46},actual_HIA_compiler:false,actual_native:false,actual_Torch:false,numerical_tensor_math_performed:false};
}