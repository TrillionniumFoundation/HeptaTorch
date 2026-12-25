return async function review(IO,H){
 const PINS={
  "oldQ": {
    "blob_sha": "e21d3993a09a9bbd9452b3072a9cc262a25960fc",
    "bytes": 36988,
    "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/qualify_two_cold.py",
    "sha256": "aebaa277db4761ccf980f8d586eed2fed1a80e17eba7d8ecc512876509f0ca8c"
  },
  "oldI": {
    "blob_sha": "5a43bc179f649a7ba388cf069fe55134113ec546",
    "bytes": 159339,
    "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/input.json",
    "sha256": "5301cf35e6004b813782dda53e3b8d9140bd35966024aa9833ab741bdbbfba2a"
  },
  "Q": {
    "path": "continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/qualify_two_cold.py",
    "blob_sha": "3023d0a41ccefad0a63e095a4d5ca0b1aa2d11d7",
    "bytes": 32152,
    "sha256": "af7fc3b2a533f6af4878d1ef1c6afef2b9a9bb4b10d5b22e53218ef5143d3571"
  },
  "I": {
    "path": "continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/input.json",
    "blob_sha": "dce6602216b975b0682dc978911f8f1207512ecc",
    "bytes": 162504,
    "sha256": "938fd1337f1505a321f373ba831f8fa63cfe3c415786c3d04757333eda7b634c"
  },
  "D": {
    "path": "continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/complete-q-input-derivation.json",
    "blob_sha": "ef1516fd5c2784a0fac11f38b65524d92ef67248",
    "bytes": 133733,
    "sha256": "1cb5de630b0f31766935a72f7f1eefb27b1cc072da7dc6cfc775354b3bf045be"
  },
  "M": {
    "path": "continuation/main64_object_layout_observation_v1/source-binding-v1/materialize_source.py",
    "blob_sha": "8fd82d370e39fbde8b0c017e5bbfa3466d01c230",
    "bytes": 23114,
    "sha256": "b77e4efae2b04af857da8eb279845039a17cd056e69afeab2d9485e388be525f"
  },
  "MI": {
    "path": "continuation/main64_object_layout_observation_v1/source-binding-v1/input.json",
    "blob_sha": "7e84b59759557285ca8e86f8fef50892e4ca644c",
    "bytes": 187302,
    "sha256": "e859da528d8a88e119b3c2be2e733e5bbbfe7d9b3ce4ba825b5a5d67fa55f2e1"
  },
  "P": {
    "blob_sha": "65b261e0e5d5ca121a974bd6c77d16839705ff46",
    "bytes": 82855,
    "path": "continuation/integrated_root_seed_profile_v1/build.py",
    "sha256": "487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"
  },
  "original_workflow": {
    "blob_sha": "aec896d8d0917d3fd88a973437f8797d50a51863",
    "bytes": 19132,
    "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/workflow.py",
    "sha256": "eec78a3b961c7262fda2ef188e7162728e0a76ba9a582cc469a3a16f65498b83"
  },
  "original_workflow_input": {
    "blob_sha": "0d2676793baf52641b349f267b972f58db6b6d90",
    "bytes": 225332,
    "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/workflow-input.json",
    "sha256": "ccde2af41f62610a855e45c9fc90cf038d2606db97913fc8420c38e3e824f36e"
  },
  "original_preflight": {
    "blob_sha": "e3b45582660a5af72dbbd33238d40c4ebec21f60",
    "bytes": 7565,
    "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/preflight.py",
    "sha256": "41775a4acaaf2f57ecfcae4ce95152db9b199c11464a946efb7cb42e8ed77f0f"
  },
  "original_emitter": {
    "blob_sha": "119b228ddbf084a399a9b94d93a1b8c587cd40d3",
    "bytes": 16160,
    "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/emit_outputs.py",
    "sha256": "5d4e455339fa7c5d52b845dd7baac49e92022920bc93938798eaa0ff95089aa6"
  },
  "gzip_ready": {
    "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/whole-file-gzip-emission-v1/READY.json",
    "blob_sha": "7f0d73e7101afb0eb66d5ec7ac2fe16f9a3b37bb",
    "bytes": 6857,
    "sha256": "3496b121e85c2ccd518d1bdd8560bb9adcc1ed98505cdbab5a8db680dfe900d9"
  },
  "gzip_emitter": {
    "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/whole-file-gzip-emission-v1/emit_outputs.py",
    "blob_sha": "64e56fb15d933d104233e480540e03350797e108",
    "bytes": 17618,
    "sha256": "f298954b43c1dec8d88f64101bfaa876bd1414e794829682803e674707e7fbac"
  }
};
 const bodies={},audit=[],checks=[];
 function need(c,m){if(!c)throw Error(m);checks.push(m);}
 function equal(a,b){if(a===b)return true;if(a===null||b===null||typeof a!==typeof b)return false;if(Array.isArray(a))return Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>equal(v,b[i]));if(typeof a==="object"){const x=Object.keys(a).sort(),y=Object.keys(b).sort();return equal(x,y)&&x.every(k=>equal(a[k],b[k]));}return false;}
 for(const p of Object.values(PINS).sort((a,b)=>a.path<b.path?-1:1)){const raw=await IO.read(p);need(equal(H.identity(raw),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole3ID:"+p.path);bodies[p.path]=raw;audit.push(p);}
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



 const oldQ=raw("oldQ"),newQ=raw("Q"),I=json("I"),OI=json("oldI"),MI=json("MI"),D=json("D");
 const before=completePythonDefinitions(oldQ),after=completePythonDefinitions(newQ),md=completePythonDefinitions(raw("M")),pd=completePythonDefinitions(raw("P"));
 const fn=(ds,n)=>{const d=ds.find(x=>x.name===n);need(!!d,"complete definition:"+n);return d.body;};
 let work=oldQ;
 for(const e of D.exact_whole_program_edits){need(work.split(e.before).length-1===1,"single forward:"+e.role);work=work.replace(e.before,e.after);}
 need(work===newQ,"whole original Q to independent Q forward");
 for(const e of [...D.exact_whole_program_edits].reverse()){need(work.split(e.after).length-1===1,"single inverse:"+e.role);work=work.replace(e.after,e.before);}
 need(work===oldQ,"whole Q inverse to exact frozen original");
 need(D.exact_whole_program_edits.length===10,"exact10 whole edits");
 need(before.length===after.length&&before.length===16,"same16 complete definitions");
 const changed=[],unchanged=[];
 for(const b of before){const a=after.find(x=>x.name===b.name);need(!!a,"same function population:"+b.name);(a.body===b.body?unchanged:changed).push(b.name);}
 need(equal(changed,["bootstrap","commands","source_state","calculate","run"]),"onlyfive functions changed");
 need(equal(unchanged,["require","identity","initial_read","module","commands.next_source","elf_header","verify_cold","compare_builds","output_tree","read_complete","main"]),"all11 original complete functions retained");
 for(const row of D.unchanged_complete_functions)need(unchanged.includes(row.name)&&equal(H.identity(fn(before,row.name)),row.identity),"full protected function identity:"+row.name);
 for(const row of D.changed_complete_functions){need(equal(H.identity(fn(before,row.name)),row.before)&&equal(H.identity(fn(after,row.name)),row.after),"whole changed function endpoints:"+row.name);}
 need(equal(D.program,PINS.Q)&&equal(D.input,PINS.I)&&equal(D.materializer,PINS.M)&&equal(D.materializer_input,PINS.MI),"all four execution identities exact");
 const changedFields=["schema","program","files","file_count","python_count","full_file_bytes"],added=["materializer","materializer_input","build_driver_variant"];
 need(equal(Object.keys(I).sort(),[...Object.keys(OI),...added].sort()),"exact successor input fields");
 for(const key of Object.keys(OI).filter(k=>!changedFields.includes(k)))need(equal(I[key],OI[key]),"whole original input field:"+key);
 need(I.schema==="heptatorch.main4396-observing-two-cold.input.v1"&&I.build_driver_variant==="main64-object-layout-observation-v1","explicit new schema and variant");
 need(equal(I.program,PINS.Q)&&equal(I.materializer,PINS.M)&&equal(I.materializer_input,PINS.MI),"explicit Q and M dependency roles");
 const files=new Map(MI.files.map(p=>[p.path,p]));
 for(const p of [PINS.MI,PINS.Q]){need(!files.has(p.path)||equal(files.get(p.path),p),"no dependency collision");files.set(p.path,p);}
 const expected=[...files.values()].sort((a,b)=>a.path<b.path?-1:1);
 need(equal(expected,I.files),"exact422 union of complete materializer runtime plus input and Q");
 for(let i=0;i<I.files.length;i++){const p=I.files[i];need(equal(p,expected[i]),"exact runtime descriptor:"+p.path);need(/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes),"typed3ID:"+p.path);}
 need(I.file_count===422&&I.files.length===422&&I.python_count===62&&I.files.filter(p=>p.path.endsWith(".py")).length===62,"exact422 and62 runtime declarations");
 need(I.full_file_bytes===74312641&&I.files.reduce((n,p)=>n+p.bytes,0)===74312641,"exact descriptor byte sum");
 need(MI.files.length===420&&OI.files.length===413,"whole420 and413 ancestors retained");
 const restored=JSON.parse(JSON.stringify(I));for(const k of added)delete restored[k];for(const k of changedFields)restored[k]=OI[k];
 need(JSON.stringify(restored,null,2)+"\n"===raw("oldI"),"whole input byte inverse exact");
 const boot=fn(after,"bootstrap"),state=fn(after,"source_state"),run=fn(after,"run"),calc=fn(after,"calculate"),commands=fn(after,"commands");
 need(boot.includes('M.bind(repository, repository / MATERIALIZER_INPUT["path"],')&&boot.includes('MATERIALIZER_INPUT["sha256"], retained_root)'),"actual four-argument M bind");
 need(boot.includes('len(binding) == 5')&&boot.includes('len(binding[2]) == 15')&&boot.includes('old = binding[2]'),"five-slot M with actual old fifteen-slot binding");
 need(boot.includes('chain = (*original_chain, M, binding)')&&boot.includes('len(original_chain) == 6'),"originalsix plus M/binding");
 need(boot.includes("return repository, retained_root, P, S, U, R, I, SI, source_fact, PI, C, custody, bodies, interpreter, chain"),"original15 positions preserved");
 need(fn(md,"bind").includes('Q.bootstrap(repository, repository / FIXED["original_cold_input"]["path"],')&&fn(md,"bind").includes('return repository, Q, old, I, custody.files[str(input_path)]'),"actual frozen M binding supplies full original bootstrap");
 need(boot.includes('set(I) == set(original_input) | added')&&boot.includes('for key in set(original_input) - changed:'),"all original input gates propagated");
 need(boot.includes('compile(raw, str(path), "exec", dont_inherit=True, optimize=0)'),"all actual runtime Python compile gate remains");
 need(state.includes('admission = M.read_source(*binding, output, output / "observing-source")'),"source_state actual seven-argument M read");
 need(fn(md,"read_source").includes("def read_source(repository, Q, old, I, input_fact, parent_output, output):"),"actual M reader seven-argument shape");
 need(state.includes('original = admission["original_source_state"]')&&state.includes("original_SOURCE_state=original, observing_SOURCE_admission=admission"),"complete old state and observing admission separated");
 need(state.includes('after_source82=source82')&&state.includes('P.same(source82, binding[3]["source82_after"])'),"new candidate exact admitted projection");
 need(!newQ.includes("Q.source_state =")&&!newQ.includes("M.read_source ="),"no override of fixed source readers");
 const order=[run.indexOf('phase = "observing-source-admission"'),run.indexOf("admitted = M.run_source("),run.indexOf("independently_read = M.read_source("),run.indexOf("require(P.same(admitted, independently_read)"),run.indexOf('if label in STAGES:'),run.indexOf('(output / label).mkdir()'),run.indexOf('receipt = P.run_process(')];
 need(order.every(n=>n>=0)&&order.every((n,i)=>i===0||n>order[i-1]),"save and complete read precede first original cold mkdir/process");
 need(run.includes("if label == STAGES[0]:"),"admission executes once before first cold");
 need(run.includes("phase = label")&&run.includes('schema="heptatorch.main4396-observing-two-cold.failure.v1"'),"source failure gets honest admission phase and independent failure schema");
 const oldCommands=fn(before,"commands");
 need(commands===oldCommands.replace('output / "conv/source82",','output / "observing-source/source82",'),"only cold physical root changed in complete commands");
 need(commands.includes('(label, P.builder_argv(interpreter, output / "observing-source/source82",')&&commands.includes('compiler, linker, output / label), 330)'),"original builder argv and330 caps with explicit root");
 need(fn(pd,"builder_argv").includes('str(source_root / BUILDER)')&&fn(pd,"builder_argv").includes('str(source_root / SOURCE_ROOT)'),"actual original builder argv root contract");
 need(calc.includes('C, output / "observing-source/source82",')&&calc.includes('source["candidate"], changed_units=changed)'),"unchanged verify_cold receives new physical root and exact candidate");
 need(calc.includes('require(len(changed) == 39')&&calc.includes('tools_per_build=65, products_per_build=68, original_unchanged_objects=25')&&calc.includes('actual_external_relocations_per_build=24247'),"39 domains and65/68/25/24247 original gates");
 for(const n of ["verify_cold","elf_header","compare_builds","output_tree","read_complete","main"])need(fn(before,n)===fn(after,n),"entire unchanged "+n);
 const verify=fn(after,"verify_cold");
 need(!verify.includes("object_layout_observation"),"additive observation is not interpreted as success or failure");
 need(verify.includes('custody.read(directory / "build.json", limit=4 << 20)')&&verify.includes('len(B["processes"]) == 65')&&verify.includes('len(products) == 68'),"whole4MiB report and65/68 preserved");
 for(const s of ['p["exit_code"] == 0','p["stdout_EOF"] is True','p["stderr_EOF"] is True','all unchanged original object bytes','entire exact ordered link packet'])need(verify.includes(s),"unchanged actual evidence predicate:"+s);
 need(fn(after,"output_tree").includes('total <= 1 << 30')&&fn(after,"read_complete").includes('limit=64 << 20'),"original1GiB tree and64MiB report limits");
 const W=json("original_workflow_input"),GR=json("gzip_ready");
 need(W.role_count===508&&W.emission_roles.length===508&&W.priority_roles.length===181&&W.required_success_whole_roles.length===23,"original508/181/23");
 need(equal(D.outer_interfaces.original508_roles,W.emission_roles)&&equal(D.outer_interfaces.original181_priority_roles,W.priority_roles)&&equal(D.outer_interfaces.original23_required_success_whole_roles,W.required_success_whole_roles),"full original role rosters preserved in cascade contract");
 need(equal(GR.execution_candidate,PINS.gzip_emitter)&&GR.activation_contract.active_workflow_not_modified===true,"gzip remains explicitly separate candidate");
 const wf=completePythonDefinitions(raw("original_workflow")),oldResult=fn(wf,"complete_result");
 need(oldResult.includes('PASS_COMPLETE_STOPPED_MAIN4396_TWO_COLD_READBACK')&&oldResult.includes('heptatorch.main4396-two-cold.report.v1'),"oldW correctly remains incompatible until explicit new status/schema binding");
 need(equal(D.frozen_budgets,OI.budget)&&equal(I.budget,OI.budget)&&equal(I.limits,OI.limits)&&Object.keys(I.limits).length===14,"all original time budgets and14 limits unchanged");
 need(D.report_limits.build_json_bytes===4194304&&D.report_limits.console_bytes===2097152&&D.report_limits.actual_new_IO_and_size_fit_not_observed===true,"no implicit report/console/IO qualification");
 for(const [key,val] of Object.entries(D.qualification))need(val===false,"no execution/qualification:"+key);
 return {
  schema:"heptatorch.main64-object-layout.cold-source-adapter.hosted-review.v1",
  status:"PASS_COMPLETE_SMALL_Q_INPUT_SOURCE_REVIEW_NOT_ACTIVATED",
  checks:checks.length,whole_paths:audit.length,whole_bytes:audit.reduce((n,p)=>n+p.bytes,0),
  program:PINS.Q,input:PINS.I,derivation:PINS.D,audit,checks_complete:checks,
  unchanged_complete_functions:unchanged,changed_complete_functions:changed,
  runtime_descriptor_census:D.runtime,complete_runtime_whole_read:false,
  entire_program_and_input_inverse:true,
  source_state_contract:D.source_state_contract,admission_order:D.order,
  additive_metadata_contract:D.metadata_compatibility,
  original_budget:D.frozen_budgets,original14_limits:D.frozen14_limits,
  outer_bindings_pending:D.outer_interfaces.pending,
  qualification:D.qualification,
  scope:"Whole small code, whole input descriptors and static interfaces only; no CPython, no new source materialization, no large aggregate/64-unit replay, no actual process or fixture."
 };
};