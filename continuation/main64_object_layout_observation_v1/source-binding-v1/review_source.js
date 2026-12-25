return async function review(IO,H) {
  const PINS={
  "program": {
    "path": "continuation/main64_object_layout_observation_v1/source-binding-v1/materialize_source.py",
    "blob_sha": "8fd82d370e39fbde8b0c017e5bbfa3466d01c230",
    "bytes": 23114,
    "sha256": "b77e4efae2b04af857da8eb279845039a17cd056e69afeab2d9485e388be525f"
  },
  "input": {
    "path": "continuation/main64_object_layout_observation_v1/source-binding-v1/input.json",
    "blob_sha": "7e84b59759557285ca8e86f8fef50892e4ca644c",
    "bytes": 187302,
    "sha256": "e859da528d8a88e119b3c2be2e733e5bbbfe7d9b3ce4ba825b5a5d67fa55f2e1"
  },
  "derivation": {
    "path": "continuation/main64_object_layout_observation_v1/source-binding-v1/complete-source-binding-derivation.json",
    "blob_sha": "a7222cdeda729dbc66281077f13084ff646b4c72",
    "bytes": 15921,
    "sha256": "5ad115a0e9dde0d13b427127c99f135ae01c818dfaa6f95c66a13e5b1666f4f2"
  },
  "original_cold": {
    "blob_sha": "e21d3993a09a9bbd9452b3072a9cc262a25960fc",
    "bytes": 36988,
    "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/qualify_two_cold.py",
    "sha256": "aebaa277db4761ccf980f8d586eed2fed1a80e17eba7d8ecc512876509f0ca8c"
  },
  "original_cold_input": {
    "blob_sha": "5a43bc179f649a7ba388cf069fe55134113ec546",
    "bytes": 159339,
    "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/input.json",
    "sha256": "5301cf35e6004b813782dda53e3b8d9140bd35966024aa9833ab741bdbbfba2a"
  },
  "original_conv": {
    "path": "continuation/main_f32_current86_conv_pair_v1/apply_source.py",
    "blob_sha": "9dea68c5feca74221d97c73ff7fb2b1a7965de8f",
    "bytes": 33106,
    "sha256": "5dce70cbdb64ce0af56028d17129611a8c2abda543e902a6201a3ef387a5dd39"
  },
  "original_conv_input": {
    "path": "continuation/main_f32_current86_conv_pair_v1/input.json",
    "blob_sha": "94dcf6ee8bb0e09692a4560fb4c069ad2f94d410",
    "bytes": 140447,
    "sha256": "0739604b411e0e2d2c0e9b93403347794df7c35775feab19843046e785ef527b"
  },
  "utilities": {
    "blob_sha": "65b261e0e5d5ca121a974bd6c77d16839705ff46",
    "bytes": 82855,
    "path": "continuation/integrated_root_seed_profile_v1/build.py",
    "sha256": "487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"
  },
  "adamw_helpers": {
    "blob_sha": "3cc772816e5d6bdc13f97868ebba5372498ad0d0",
    "bytes": 27015,
    "path": "continuation/main_f32_current86_adamw_v1/apply_source.py",
    "sha256": "83ab301ae8ab7ddcc78ad9392a81b915dd99f09f7f8fca9d9d6431a113e3d8c9"
  },
  "projection": {
    "path": "continuation/main64_object_layout_observation_v1/cold-binding-analysis-v1/source82-projection.json",
    "blob_sha": "0c858fff0f9b12751005df46a9dc2297995006ef",
    "bytes": 45083,
    "sha256": "1bce3f5ccc4916ee728ad68634c67de571dc94655479988f85655fdc44498743"
  },
  "analysis": {
    "path": "continuation/main64_object_layout_observation_v1/cold-binding-analysis-v1/analysis.json",
    "blob_sha": "2262bef0e7c2058bf4947875e61ad3305225fc8a",
    "bytes": 59214,
    "sha256": "d5f5e4d536be4828ed8bfaf89bf30e02be9f157059e636605967d382bd786798"
  },
  "builder_before": {
    "path": "continuation/main64_object_layout_observation_v1/before/build.py",
    "blob_sha": "75f3101e540c4ea23386a9810b0a5f86e5a6b61a",
    "bytes": 18797,
    "sha256": "9252b61442fae195ead663dd0ceec2327efbb0eaf919dd48c2adc0a4a83de2be"
  },
  "builder_after": {
    "path": "continuation/main64_object_layout_observation_v1/after/build.py",
    "blob_sha": "05c905dc494c80cd29ef143ac721addff902dcb0",
    "bytes": 26732,
    "sha256": "29fd3a6354f10dcc182a31fa34181e58a5fb09eeb6f864eadfd2cccb9c694406"
  },
  "builder_derivation": {
    "path": "continuation/main64_object_layout_observation_v1/complete-source-derivation.json",
    "blob_sha": "64056eadc63574b17df87650066354bedfd5c7e5",
    "bytes": 17765,
    "sha256": "1e77c977c658a2674e11e2f3909c564a2b197a5545e89c57cea85555e7ac9b93"
  },
  "stack_inspector": {
    "path": "continuation/main_f32_actual_source_recovery_v1/parts/1212da145674c3dd3f2afcd319d02a38b5cf9bc6.txt",
    "blob_sha": "1212da145674c3dd3f2afcd319d02a38b5cf9bc6",
    "bytes": 4962,
    "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
  },
  "original_fourteen": {
    "blob_sha": "29bc75d0b02361b19c1da62e22ecd16caa1441f4",
    "bytes": 25726,
    "path": "continuation/main_f32_current86_fourteen_forward_v1/apply_source.py",
    "sha256": "892d9866529c30c0b5b17e0ab3ca28d0bc595410f6993ed8bf071cbec88ab7f3"
  }
};
  const bodies={}, audit=[], checks=[];
  function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
  function equal(a,b){if(a===b)return true;if(a===null||b===null||typeof a!==typeof b)return false;
    if(Array.isArray(a))return Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>equal(v,b[i]));
    if(typeof a==="object"){const ka=Object.keys(a).sort(),kb=Object.keys(b).sort();return equal(ka,kb)&&ka.every(k=>equal(a[k],b[k]));}
    return false;}
  const unique=new Map(Object.values(PINS).map(p=>[p.path,p]));
  for(const pin of [...unique.values()].sort((a,b)=>a.path<b.path?-1:1)){
    const raw=await IO.read(pin);need(equal(H.identity(raw),{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}),"whole3ID:"+pin.path);
    bodies[pin.path]=raw;audit.push(pin);
  }
  const raw=k=>bodies[PINS[k].path],json=k=>JSON.parse(raw(k));
  function parseCompleteHIA(raw,unit=false,limits=true) {
 const need=(x,m)=>{if(!x)throw Error(m);},NAME="[A-Za-z_][A-Za-z_0-9]*";
 need(typeof raw==="string","complete HIA text");
 const first=/^hia-asm.v1 hepta.hia.program.v8 [A-Za-z_][A-Za-z_0-9]*\n/.exec(raw);need(first,"source header");
 let cursor=first[0].length,exports=[];
 if(raw.startsWith("exports(",cursor)){const end=raw.indexOf(")\n",cursor);need(end>=0,"exports end");exports=raw.slice(cursor+8,end).split(",");need(new Set(exports).size===exports.length&&exports.every(x=>new RegExp("^"+NAME+"$").test(x)),"exports");cursor=end+2;}
 need(Boolean(exports.length)===unit,"exports domain");
 const definitions={},imports={},signatures={},calls={},callSites={},order=[],offsets={};
 const HEADER=new RegExp("fn ("+NAME+")\\(([^\\n]*)\\) -> \\(([^\\n]*)\\) effects\\(([^\\n]*)\\) (external\\(\\)|entry\\("+NAME+"\\))\\n","y");
 while(cursor<raw.length){HEADER.lastIndex=cursor;const m=HEADER.exec(raw);need(m,"top-level at "+cursor);
 const name=m[1];need(!Object.hasOwn(signatures,name),"duplicate "+name);
 const params=m[2]?m[2].split(","):[],results=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(","):[];
 need(params.every(x=>new RegExp("^"+NAME+":"+NAME+"$").test(x)),"params");need(params.length<=16&&results.length<=3&&new Set(effects).size===effects.length,"signature limits");
 signatures[name]=[params.map(x=>x.split(":")[1]),results,effects.slice().sort()];
 if(m[5]==="external()"){imports[name]=signatures[name];cursor=HEADER.lastIndex;continue;}
 const end=raw.indexOf("\nend\n",HEADER.lastIndex);need(end>=0,"function end "+name);
 const body=raw.slice(cursor,end+5),blocks=[...body.matchAll(/^block [A-Za-z_][A-Za-z_0-9]*\(([^\n]*)\)$/gm)];
 need(blocks.length>0&&blocks.length<=256,"block count "+name);need(blocks.every(x=>!x[1]||x[1].split(",").length<=16),"block parameters");
 const sites=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(x=>x[1]);
 need(sites.length===body.split(" = call(").length-1,"call grammar "+name);
 definitions[name]=body;offsets[name]=cursor;calls[name]=Array.from(new Set(sites));callSites[name]=sites;order.push(name);cursor=end+5;
 }
 need(order.length>0,"empty definitions");need(exports.every(n=>Object.hasOwn(definitions,n)),"export not defined");
 need(unit||Object.keys(imports).length===0,"aggregate import");
 const stats={functions:order.length,signatures:Object.keys(signatures).length,imports:Object.keys(imports).length,blocks:(raw.match(/^block /gm)||[]).length,instructions:raw.split(" = ").length-1,source_bytes:raw.length};
 if(unit&&limits)need(stats.source_bytes<=1048576&&stats.signatures<=256&&stats.blocks<=2560&&stats.instructions<=8192,"unit cap");
 if(unit)for(const name of order)need(calls[name].every(t=>Object.hasOwn(signatures,t)),"undeclared call "+name);
 return {header:first[0],exports,definitions,imports,signatures,calls,callSites,order,offsets,stats};
}
function completePythonDefinitions(raw){
 const lines=raw.match(/[^\n]*\n|[^\n]+$/g)||[],st=[];let offset=0,quote=null,triple=false,depth=0,continued=false;
 for(const line of lines){
  const wasOpen=quote!==null||depth!==0||continued;
  if(!wasOpen&&line.trim()&&!line.trimStart().startsWith("#")){
   if(/^\t/.test(line))throw Error("tab-indented Python outside declared source subset");
   st.push({offset,indent:/^ */.exec(line)[0].length,line});
  }
  continued=false;let last="";
  for(let i=0;i<line.length;i++){const c=line[i];
   if(quote){if(c==="\\"){i++;continue;}if(triple){if(line.slice(i,i+3)===quote.repeat(3)){quote=null;triple=false;i+=2;}}else if(c===quote)quote=null;continue;}
   if(c==="#")break;
   if(c==="'"||c==='"'){quote=c;triple=line.slice(i,i+3)===c.repeat(3);if(triple)i+=2;continue;}
   if("([{".includes(c))depth++;else if(")]}".includes(c))depth--;
   if(!/\s/.test(c))last=c;
  }
  if(depth<0)throw Error("unbalanced known Python source");
  continued=!quote&&last==="\\";
  offset+=line.length;
 }
 if(quote||depth||continued)throw Error("incomplete known Python source");
 const parents=[],counts={},result=[];
 for(let i=0;i<st.length;i++){const s=st[i],m=/^ *(?:(async) )?(def|class) ([A-Za-z_][A-Za-z_0-9]*)[(:]/.exec(s.line);
  if(!m)continue;while(parents.length&&parents.at(-1).indent>=s.indent)parents.pop();
  const base=[...parents.map(x=>x.name),m[3]].join("."),occ=(counts[base]=(counts[base]||0)+1),name=base+(occ>1?"#"+occ:"");
  let start=s.offset,k=i-1;while(k>=0&&st[k].indent===s.indent&&/^ *@/.test(st[k].line)){start=st[k].offset;k--;}
  let end=raw.length;for(let j=i+1;j<st.length;j++){if(st[j].indent<=s.indent){end=st[j].offset;break;}}
  while(end>start&&/\s/.test(raw[end-1]))end--;
  if(raw[end]==="\n")end++;
  result.push({name,base,kind:m[2],indent:s.indent,start,end,body:raw.slice(start,end)});
  parents.push({name:m[3],indent:s.indent});
 }
 return result;
}



  const I=json("input"),D=json("derivation"),J=json("projection"),QI=json("original_cold_input"),VI=json("original_conv_input"),BD=json("builder_derivation");
  const PY=completePythonDefinitions(raw("program")),Q=completePythonDefinitions(raw("original_cold")),A=completePythonDefinitions(raw("adamw_helpers")),U=completePythonDefinitions(raw("utilities"));
  const B0=completePythonDefinitions(raw("builder_before")),B1=completePythonDefinitions(raw("builder_after"));
  const fn=(ds,n)=>{const v=ds.find(d=>d.name===n);need(!!v,"complete definition:"+n);return v.body;};
  const pfn=n=>fn(PY,n), qfn=n=>fn(Q,n);
  need(I.schema==="heptatorch.main64-object-layout.source-binding.input.v1","strict new schema");
  need(I.profile===J.source_profile&&I.profile===QI.profile&&I.profile===VI.profile,"separate observing variant, original source profile");
  need(I.build_driver_variant===J.proposed_build_driver_variant&&I.build_driver_variant==="main64-object-layout-observation-v1","fixed driver variant");
  for(const [name,pin] of Object.entries(I.fixed))need(equal(pin,PINS[name]),"fixed role:"+name);
  need(Object.keys(I.fixed).length===12,"exact12 fixed roles");
  need(equal(I.program,PINS.program)&&equal(D.program,PINS.program)&&equal(D.input,PINS.input),"complete current component identities");
  const files=new Map();
  for(const pin of [...QI.files,...Object.values(I.fixed),I.program]){
    if(files.has(pin.path))need(equal(files.get(pin.path),pin),"identical shared dependency:"+pin.path);
    files.set(pin.path,pin);
  }
  const expected=[...files.values()].sort((a,b)=>a.path<b.path?-1:1);
  need(equal(expected,I.files),"entire old413 union exact");
  for(let i=0;i<I.files.length;i++){
    const p=I.files[i];need(p.path===expected[i].path&&equal(p,expected[i]),"runtime descriptor:"+p.path);
    need(/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0,"typed descriptor:"+p.path);
    need(p.path!==""&&!p.path.startsWith("/")&&!p.path.split("/").includes(".."),"relative descriptor:"+p.path);
  }
  need(I.file_count===420&&I.files.length===420,"420 runtime descriptors");
  need(I.python_count===61&&I.files.filter(p=>p.path.endsWith(".py")).length===61,"61 complete Python declarations");
  need(I.full_file_bytes===74093187&&I.files.reduce((n,p)=>n+p.bytes,0)===74093187,"complete runtime descriptor byte sum");
  need(QI.files.length===413,"old413 preserved");
  need(equal(I.retained_files,QI.retained_files)&&I.retained_files.length===68,"retained68 unchanged");
  need(I.retained_commit===QI.retained_commit&&I.retained_tree===QI.retained_tree,"retained commit and tree unchanged");
  need(equal(I.compiler,QI.compiler)&&equal(I.linker,QI.linker),"exact original toolchain");
  need(equal(I.original14_limits,QI.limits)&&equal(I.original14_limits,J.original14_limits)&&Object.keys(I.original14_limits).length===14,"all14 unchanged limits");
  need(equal(I.source82_before,J.source82_before)&&equal(I.source82_before,VI.source82),"whole original82 map");
  need(equal(I.source82_after,J.source82_after),"whole projected82 map");
  need(equal(I.client14,J.whole_client14_unchanged)&&equal(I.client14,VI.client14)&&Object.keys(I.client14).length===14,"all separate14 clients fixed");
  const builder="tools/current_runtime/build.py",runtime="tools/current_runtime/source/runtime.hepta";
  const names=Object.keys(I.source82_before).sort();
  need(names.length===82&&equal(names,Object.keys(I.source82_after).sort()),"exact82 path set");
  const changed=names.filter(n=>!equal(I.source82_before[n],I.source82_after[n]));
  need(equal(changed,[builder]),"only builder changed");
  for(const name of names){
    const x=I.source82_before[name],y=I.source82_after[name];
    need(equal(Object.keys(x).sort(),["blob_sha","bytes","sha256"])&&equal(Object.keys(y).sort(),["blob_sha","bytes","sha256"]),"complete3ID logical:"+name);
    if(name!==builder)need(equal(x,y),"unchanged logical:"+name);
  }
  need(names.reduce((n,k)=>n+I.source82_before[k].bytes,0)===31597394,"before82 exact bytes");
  need(names.reduce((n,k)=>n+I.source82_after[k].bytes,0)===31605329,"after82 exact bytes");
  need(equal(I.source82_before[builder],H.identity(raw("builder_before")))&&equal(I.source82_after[builder],H.identity(raw("builder_after"))),"whole builder descriptors");
  need(equal(I.source82_after[runtime],J.counts.runtime),"original4396 runtime identity retained without hosted aggregate read");
  let f=raw("builder_before");
  for(const e of BD.exact_literal_edits){need(f.split(e.before).length-1===1,"one complete driver forward site");f=f.replace(e.before,e.after);}
  need(f===raw("builder_after"),"whole observing builder forward");
  for(const e of [...BD.exact_literal_edits].reverse()){need(f.split(e.after).length-1===1,"one complete driver inverse site");f=f.replace(e.after,e.before);}
  need(f===raw("builder_before"),"whole observing builder inverse");
  for(const d of B0.filter(d=>d.name!=="main"))need(fn(B1,d.name)===d.body,"original builder complete function:"+d.name);
  need(fn(B0,"check_sources")===fn(B1,"check_sources"),"complete original check_sources preserved");
  for(const n of ["require","identity","initial_read","module"])need(pfn(n)===qfn(n),"complete borrowed Q helper:"+n);
  need(PY.length===14&&equal(PY.map(d=>d.name),["require","identity","initial_read","module","bind","projection_contract","paths","whole_tree","driver_contract","before_cold","original_source","calculate","run_source","read_source"]),"complete14 component definitions");
  for(const d of PY){const p=D.complete_program_definitions.find(p=>p.name===d.name);need(p&&equal(p.identity,H.identity(d.body)),"complete defined function identity:"+d.name);}
  function has(name,fragment,label){need(pfn(name).includes(fragment),label);}
  has("bind",'Q.bootstrap(repository, repository / FIXED["original_cold_input"]["path"],',"complete original bootstrap called");
  has("bind","len(old) == 15","original fifteen-slot shape required");
  has("bind",'return repository, Q, old, I, custody.files[str(input_path)]',"new exact five-slot binding");
  has("bind",'compile(body, str(path), "exec", dont_inherit=True, optimize=0)',"complete actual Python compile planned for every61");
  has("bind",'and len(I["original14_limits"]) == 14',"actual14 gate preserved");
  has("original_source","state = Q.source_state(*old[:13], parent_output, *old[13:])","complete original sixteen-argument SOURCE read");
  const qstate=qfn("source_state");
  need(qstate.includes('V.read_source(*conv_binding, output / "main-recovery", output / "source",')&&qstate.includes('output / "client", output / "adamw", output / "fourteen",')&&qstate.includes('output / "conv")'),"original six-slot Conv plus six output directories intact");
  need(qfn("bootstrap").includes("chain = (F, forward_binding, V, conv_binding, B, BI)")&&qfn("bootstrap").includes("return repository, retained_root, P, S, U, R, I, SI, source_fact, PI, C, custody, bodies, str(interpreter), chain"),"original complete15-slot and chain order");
  has("calculate","A = old[14][3][3][1]","original AdamW helper binding index");
  const cv=completePythonDefinitions(raw("original_conv"));need(fn(cv,"bind").includes("return root, F, R, fourteen_binding, I, input_fact"),"actual Conv six slots");
  const fv=completePythonDefinitions(raw("original_fourteen"));need(fn(fv,"bind").includes("return root, A, R, adamw_binding, I, input_fact"),"actual fourteen six slots with A provider");
  need(fn(A,"check_sources").includes("raw, units, summary = B.check_sources(")&&fn(A,"check_sources").includes("return raw, units, summary, external"),"actual original physical helper four returns");
  has("calculate","raw0, units0, summary0, external0 = A.check_sources(B0, R, original_root, originals)","first complete physical gate");
  has("calculate","raw1, units1, summary1, external1 = A.check_sources(B1, R, source, observing)","second complete physical gate");
  has("calculate",'B0.ROOT == original_root and B1.ROOT == source',"real physical builder ROOTs");
  has("calculate",'originals[INSPECTOR] == observing[INSPECTOR] == inspector',"whole inspector same at correct root");
  has("calculate",'B1.ROOT / INSPECTOR == source / INSPECTOR',"no detached published after/build.py execution");
  has("whole_tree",'P.inventory(root) == sorted(expected)',"exact physical membership");
  has("whole_tree",'custody.read(P.relative(root, name), pin, 64 << 20)',"full physical3ID custody");
  has("paths",'output == parent_output / "observing-source"',"dedicated observing sibling");
  has("before_cold",'not (parent_output / label).exists()',"first cold dirs absent");
  has("before_cold",'not (parent_output / "processes" / label).exists()',"original process dirs absent");
  has("before_cold",'.glob(label + ".*")',"original cold receipt variants absent");
  const run=pfn("run_source"),calc=pfn("calculate"),read=pfn("read_source");
  const positions=[
    run.indexOf("before_cold(Q, parent_output)"),run.indexOf("original_source(repository, Q, old, I, parent_output)"),
    run.indexOf("output.mkdir(mode=0o700)"),run.indexOf('P.put(P.relative(source, name), raw)'),
    run.indexOf("value = calculate("),run.lastIndexOf("before_cold(Q, parent_output)"),
    run.indexOf("P.put(output / REPORT, P.encode(value))"),run.indexOf("return read_source(")];
  need(positions.every(n=>n>=0)&&positions.every((n,i)=>i===0||n>positions[i-1]),"actual code ordering before old read/materialize/complete check/final guard/save/fresh read");
  need(calc.indexOf("original_source(")<calc.indexOf('observing = whole_tree('),"full parent state first in every calculation");
  has("calculate","original_source_state=state,","old SOURCE value preserved separately");
  has("calculate",'source82_after=I["source82_after"]',"observing map separate");
  has("calculate",'custody.stable()', "complete stable facts before admission");
  has("calculate",'later_read_reasserts_cold_absence=False',"historical order distinct from later read");
  has("read_source",'P.same(value, complete) and saved == P.encode(complete)',"exact full-value and full-byte independent read");
  has("read_source",'limit=64 << 20',"fixed complete admission read cap");
  need(!raw("program").includes("subprocess")&&!raw("program").includes(".run_process(")&&!raw("program").includes("Q.source_state ="),"no process, linker execution or old SOURCE override");
  need(!raw("program").includes("observe_object_layout("),"SOURCE binding does not parse or invent object observations");
  has("run_source",'original_link_exit_or_streams_substituted=False',"SOURCE failure separate from link verdict");
  need(run.includes("except BaseException:")&&run.trimEnd().endsWith("raise"),"failed evidence saving cannot replace original exception");
  const oldrun=qfn("run");need(oldrun.indexOf("for label, argv, seconds in commands")<oldrun.indexOf("value = calculate(bound, output)"),"frozen Q only reads source after commands; actual future insertion still required");
  need(oldrun.includes('if label in STAGES:')&&oldrun.includes('(output / label).mkdir()'),"future admission must precede original cold mkdir");
  const put=fn(U,"put");need(put.includes("os.O_EXCL | os.O_NOFOLLOW")&&put.includes("os.fsync")&&put.includes("check.read(path, identity(raw))"),"actual exclusive full original writer retained");
  need(fn(U,"builder_argv").includes('str(source_root / BUILDER)')&&fn(U,"builder_argv").includes('str(source_root / SOURCE_ROOT)'),"future original argv supports explicit observing root");
  for(const k of ["CPython_executed","source_materialized","compiler_or_linker_executed","native_executed","numerical_qualification","compatibility_qualification","original_qualification_transferred"])need(D.qualification[k]===false,"no qualification:"+k);
  need(D.evidence_transport.original_build_json_limit===4194304&&D.evidence_transport.console_limit===2097152,"original report and console limits not raised");
  const total=audit.reduce((n,p)=>n+p.bytes,0);
  return {
    schema:"heptatorch.main64-object-layout.source-binding.hosted-review.v1",
    status:"PASS_COMPLETE_SMALL_SOURCE_INTERFACE_REVIEW_ONLY",
    checks:checks.length,whole_paths:audit.length,whole_bytes:total,
    program:PINS.program,input:PINS.input,derivation:PINS.derivation,
    audit,checks_complete:checks,
    runtime_descriptors:{files:I.file_count,python:I.python_count,bytes:I.full_file_bytes,whole_runtime_replayed:false,retained68_body_replayed:false},
    mapping:{source82:82,only_changed:builder,unchanged81:81,client14:14,runtime_preserved:J.counts.runtime,both_physical_source_gates_are_code_not_executed:true},
    interfaces:D.interfaces,
    original_function_byte_equality:{borrowed_Q4:true,builder_original_except_main:true,old_Q_untouched:true},
    complete_source_admission_contract:D.executable_sequence,
    selected_facts_report_excludes_its_own_receipt:true,
    qualification:D.qualification,
    limitations:[
      "No CPython execution, original parent read or physical82 materialization was run in this hosted review.",
      "No large aggregate or64-unit SOURCE replay; original420 inputs are descriptor-closed only in this review.",
      "No new workflow, cold process, object bytes, linker exit, numerical or memory/protocol test was executed.",
      "Actual420-input bootstrap and complete old SOURCE state must succeed before materialization and cold admission.",
      "Future Q/I/W/PF/emitter must explicitly bind this component and preserve the original saved state and all old controls.",
      "Actual64 layout size,4MiB build.json bound,2MiB console fit and additional IO within original deadlines remain unresolved."
    ],
    future_identity_cascade:D.future_identity_cascade
  };
};