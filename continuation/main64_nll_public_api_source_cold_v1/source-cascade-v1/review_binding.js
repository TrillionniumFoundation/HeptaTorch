async function reviewNLLBatchBinding(IO,H,I) {
  let checks=0,wholeBytes=0;
  const whole=[],cache=new Map();
  function need(value,message){checks++;if(!value)throw new Error(message);}
  function normalized(v){if(Array.isArray(v))return v.map(normalized);if(v!==null&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,normalized(v[k])]));return v;}
  function same(a,b){return JSON.stringify(normalized(a))===JSON.stringify(normalized(b));}
  function eq(a,b,message){need(same(a,b),message);}
  function pin3(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  async function read(p){
    need(p&&typeof p.path==="string"&&p.path!==""&&Number.isSafeInteger(p.bytes)&&p.bytes>=0,"complete physical pin");
    const key=p.blob_sha+"/"+p.bytes+"/"+p.sha256;
    if(cache.has(key))return cache.get(key);
    const raw=await IO.read(p);
    need(typeof raw==="string","whole UTF8 small source");
    eq(H.identity(raw),pin3(p),"whole source three identities: "+p.path);
    cache.set(key,raw);whole.push(p);wholeBytes+=p.bytes;return raw;
  }
  function constant(raw,name){
    const line=raw.match(new RegExp("^"+name+" = (.*)$","m"));
    need(!!line,"actual constant "+name);return JSON.parse(line[1]);
  }
  function rows(raw){
    const m=raw.match(/^STAGE_ROWS = \(\n([\s\S]*?)^\)\n/m);
    need(!!m,"actual Python STAGE_ROWS tuple");
    return m[1].trim().split("\n").map(line=>JSON.parse(line.trim().replace(/,$/,"")));
  }
  function defs(raw){
    const hits=[...raw.matchAll(/^def ([A-Za-z_]\w*)\(/gm)];
    const out={};for(let i=0;i<hits.length;i++)out[hits[i][1]]=raw.slice(hits[i].index,hits[i+1]?.index??raw.length);
    return out;
  }
  function args(raw,name){
    const m=raw.match(new RegExp("^def "+name+"\\(([\\s\\S]*?)\\):","m"));
    need(!!m,"actual Python signature "+name);
    return m[1].split(",").map(x=>x.trim()).filter(Boolean);
  }
  function literal(raw,before,after,label){
    const at=raw.indexOf(before);
    need(before.length>0&&at>=0&&raw.indexOf(before,at+before.length)<0,"unique complete literal "+label);
    return raw.slice(0,at)+after+raw.slice(at+before.length);
  }
  function contains(raw,part,label){need(raw.includes(part),label);}
  need(I.schema==="heptatorch.main64-nll-public-api.batch-binding-review-input.v1","fixed limited review schema");
  const beforeRaw=await read(I.before.program),afterRaw=await read(I.after.program);
  const beforeIRaw=await read(I.before.input),afterIRaw=await read(I.after.input);
  const D=JSON.parse(await read(I.derivation)),plan=JSON.parse(await read(I.authoring_plan));
  const beforeI=JSON.parse(beforeIRaw),afterI=JSON.parse(afterIRaw);
  const P=await read(I.final_SOURCE.program),SI=JSON.parse(await read(I.final_SOURCE.input)),SR=JSON.parse(await read(I.final_SOURCE.ready));
  const P70=await read(I.retained_four_component.program),I70=JSON.parse(await read(I.retained_four_component.input));
  const P5012=await read(I.retained_shared_UA.program),I5012=JSON.parse(await read(I.retained_shared_UA.input));
  for(const p of Object.values(I.helpers))await read(p);
  eq(D.before,I.before,"D complete predecessor roles");eq(D.after,I.after,"D complete bound roles");
  eq(D.actual_final_SOURCE,I.final_SOURCE,"D actual final SOURCE roles");
  eq(D.authoring_plan,I.authoring_plan,"D authoring plan whole pin");
  eq(D.retained_four_component,I.retained_four_component,"D retained4400 actual pins");
  eq(D.retained_shared_UA,I.retained_shared_UA,"D retained4397 actual pins");
  eq(D.base_Conv,I.base_Conv,"D original Conv actual pins");
  need(D.complete_program_literal_edits.length===I.expected.program_literal_groups,"eight complete program edits");
  let forward=beforeRaw;
  for(const e of D.complete_program_literal_edits)forward=literal(forward,e.before,e.after,"program "+e.field);
  need(forward===afterRaw,"complete program forward byte equality");
  let reverse=afterRaw;
  for(const e of [...D.complete_program_literal_edits].reverse())reverse=literal(reverse,e.after,e.before,"program inverse "+e.field);
  need(reverse===beforeRaw,"complete program inverse byte equality");
  need(JSON.stringify(beforeI,null,2)+"\n"===beforeIRaw&&JSON.stringify(afterI,null,2)+"\n"===afterIRaw,"both complete input encodings");
  const fieldEdits=D.complete_input_top_level_field_edits;
  need(fieldEdits.length===I.expected.input_top_level_fields,"seven complete input-field changes");
  eq(fieldEdits.map(e=>e.field),["profile","program","files","file_count","python_count","full_file_bytes","stage_rows"],"fixed complete changed-field order");
  const inputForward={...beforeI};
  for(const e of fieldEdits){eq(inputForward[e.field],e.before,"input complete old field "+e.field);inputForward[e.field]=e.after;}
  need(JSON.stringify(inputForward,null,2)+"\n"===afterIRaw,"complete input forward bytes");
  const inputReverse={...afterI};
  for(const e of [...fieldEdits].reverse()){eq(inputReverse[e.field],e.after,"input complete new field "+e.field);inputReverse[e.field]=e.before;}
  need(JSON.stringify(inputReverse,null,2)+"\n"===beforeIRaw,"complete input inverse bytes");
  for(const k of Object.keys(beforeI))if(!fieldEdits.some(e=>e.field===k))eq(beforeI[k],afterI[k],"untouched complete input field "+k);
  const beforeDefs=defs(beforeRaw),afterDefs=defs(afterRaw);
  eq(Object.keys(afterDefs),Object.keys(beforeDefs),"all top-level definition names and order");
  need(Object.keys(afterDefs).length===20,"twenty actual definitions");
  const changed=Object.keys(beforeDefs).filter(n=>beforeDefs[n]!==afterDefs[n]);
  eq(changed,I.expected.changed_functions,"only bind and checked_read bodies change");
  const functionMap=[];
  for(const name of Object.keys(beforeDefs)){
    const record={name,before:H.identity(beforeDefs[name]),after:H.identity(afterDefs[name]),body_changed:changed.includes(name)};
    functionMap.push(record);
    eq(record,D.complete_top_level_function_map.find(x=>x.name===name),"complete function identity mapping "+name);
    if(!changed.includes(name))need(beforeDefs[name]===afterDefs[name],"whole preserved function "+name);
  }
  eq(plan.complete_function_edits.map(e=>e.name),changed,"authoring plan actual changed functions");
  for(const e of plan.complete_function_edits){
    need(beforeDefs[e.name]===e.before&&afterDefs[e.name]===e.after,"complete planned function "+e.name);
    let f=e.before;
    for(const inner of e.inner_edits)f=literal(f,inner.before,inner.after,e.name+" inner");
    need(f===e.after,"complete inner forward "+e.name);
    for(const inner of [...e.inner_edits].reverse())f=literal(f,inner.after,inner.before,e.name+" inner inverse");
    need(f===e.before,"complete inner inverse "+e.name);
  }
  const stageRows=rows(afterRaw),oldRows=rows(beforeRaw);
  eq(stageRows,afterI.stage_rows,"actual nine Python tuple rows equal complete input rows");
  eq(oldRows,beforeI.stage_rows,"actual predecessor tuple rows equal original input rows");
  need(stageRows.length===9,"nine original stage slots");
  eq(stageRows.slice(0,8),oldRows.slice(0,8),"all first eight rows unchanged");
  eq(stageRows[8],{name:"shared-ua-entry",program:I.final_SOURCE.program,input:I.final_SOURCE.input,ready:I.final_SOURCE.ready,profile:I.expected.source_profile,read_status:"PASS_COMPLETE_STOPPED_NLL_PUBLIC_API_SOURCE_READBACK"},"actual new final row");
  eq(constant(afterRaw,"RETAINED_FOUR_COMPONENT"),oldRows[8],"old final4400 row explicitly retained whole");
  eq(constant(afterRaw,"RETAINED_SHARED_UA"),constant(beforeRaw,"RETAINED_SHARED_UA"),"original4397 retention constant unchanged");
  eq(constant(afterRaw,"BASE_CONV"),constant(beforeRaw,"BASE_CONV"),"base Conv unchanged");
  for(const name of ["READ_STATUS","SAVED_STATUS","SCHEMA"])eq(constant(afterRaw,name),constant(beforeRaw,name),"original batch status/schema "+name);
  need(constant(afterRaw,"PROFILE")===afterI.profile&&afterI.profile===I.expected.batch_profile,"actual new Batch profile");
  need(constant(afterRaw,"PREFIX")===I.namespace.replace(/\/$/,""),"actual new Batch path");
  need(constant(afterRaw,"HISTORY_BASENAME")==="shared-ua-entry-4397-history"&&constant(afterRaw,"PARENT4400_HISTORY_BASENAME")==="nll-public-4400-history","actual two history path components");
  eq(SI.program,I.final_SOURCE.program,"final input executing SOURCE");
  eq(SR.program,I.final_SOURCE.program,"final READY SOURCE program");
  eq(SR.input,I.final_SOURCE.input,"final READY SOURCE input");
  eq(SR.derivation,I.final_SOURCE.derivation,"final READY SOURCE derivation");
  need(SI.profile===I.expected.source_profile&&SR.profile===SI.profile,"real final SOURCE profile");
  eq(SI.source_counts,I.expected.SOURCE_counts,"final actual source census");
  eq(SR.after_counts,SI.source_counts,"READY final census");
  eq(SR.source82,SI.source82,"READY all source82 descriptors");
  eq(SR.client14,SI.client14,"READY all current14 descriptors");
  need(Object.keys(SI.source82).length===82&&Object.keys(SI.client14).length===14,"complete final82/14 descriptor domains");
  for(const [p,old,label]of [[P,I.retained_four_component,"PNLL to SOURCE4400"],[P70,I.retained_shared_UA,"SOURCE4400 to sharedUA4397"]]){
    eq(constant(p,"PARENT"),old.program,label+" P");
    eq(constant(p,"PARENT_INPUT"),old.input,label+" I");
    eq(constant(p,"PARENT_READY"),old.ready,label+" READY");
  }
  eq(constant(P5012,"PARENT"),stageRows[7].program,"sharedUA4397 to original closed-round P");
  eq(constant(P5012,"PARENT_INPUT"),stageRows[7].input,"sharedUA4397 to original closed-round I");
  eq(I70.program,I.retained_four_component.program,"real SOURCE4400 input");
  eq(I5012.program,I.retained_shared_UA.program,"real sharedUA4397 input");
  eq(SI.original14_limits,afterI.original14_limits,"complete final SOURCE fourteen limits");
  eq(I70.original14_limits,afterI.original14_limits,"complete retained4400 fourteen limits");
  eq(afterI.original14_limits,beforeI.original14_limits,"all original fourteen limits unchanged");
  need(Object.keys(afterI.original14_limits).length===14&&afterI.process_seconds===600,"unchanged14/600");
  for(const name of ["run_stage","read_stage"])need(args(P,name).length===21,"final "+name+" actual21 position arguments");
  for(const name of ["run_source","read_source"])need(args(P,name).length===22,"final "+name+" actual22 position arguments");
  const PD=defs(P),P70D=defs(P70),P5012D=defs(P5012);
  contains(PD.read_stage,"return read_source(","final read adapter calls its complete reader");
  need(!/\b(?:run_stage|run_source)\s*\(/.test(PD.read_stage),"final read adapter does not run a source");
  contains(PD.run_stage,"P.run_stage(","final run invokes original4400 stage");
  contains(PD.run_stage,"P.read_stage(","final run independently reads original4400 stage");
  contains(PD.services,"P.services(binding4400[1], binding4400[3])","services explicit true retained binding");
  contains(afterDefs.parser_scope,"S.services(stage_binding[1], stage_binding[3])","original Batch exact services API");
  contains(afterDefs.parser_scope,'continuation/main_f32_current86_adamw_v1/apply_source.py',"original actual A loader path");
  contains(PD.stage_history,'HISTORY_BASENAME',"actual PNLL history scope");
  need(constant(P,"STAGE_BASENAME")==="shared-ua-entry","actual history final basename");
  contains(P70D.stage_history,"HISTORY_BASENAME","real SOURCE4400 history contract");
  contains(P5012D.run_source,"parents=True","nested history parent creation remains original");
  const bind=afterDefs.bind,readStage=afterDefs.checked_read;
  for(const part of [
    "four_S, four_binding = current_binding[1], current_binding[3]",
    "retained_S, retained_binding = four_binding[1], four_binding[3]",
    "next_module, next_binding = retained_binding[1], retained_binding[3]",
    "stages.append((row, S, current_binding))",
    "and current_binding[2] is R",
    "and four_binding[2] is R",
    "and retained_binding[2] is R",
    "R.same(four_fact, four_binding[5])",
    "R.same(retained_fact, retained_binding[5])",
    "for row in (*STAGE_ROWS, RETAINED_FOUR_COMPONENT, RETAINED_SHARED_UA, BASE_CONV)"
  ])contains(bind,part,"real three-edge binding: "+part);
  for(const part of [
    'parent4400 = report["value"]["parent_complete4400_source_readback"]',
    "input4400 = stage_binding[3][4]",
    'parent = parent4400["report"]["value"]["parent_complete_shared_UA_source_readback"]',
    "parent_input = stage_binding[3][3][4]",
    'report["value"]["parent4400_output"] == str(history4400)',
    'parent4400["report"]["value"]["parent_shared_UA_output"] == str(history)',
    'parent4400["report"]["value"]["whole_client14"]',
    'parent["report"]["value"]["whole_client14"]',
    'input4400["client14"]','parent_input["client14"]'
  ])contains(readStage,part,"complete true parent report path: "+part);
  need(!readStage.includes('R.same(parent4400["report"]["value"]["whole_client14"],\n                           stage_binding[4]["client14"])'),"no old/final client14 conflation");
  contains(afterDefs._run_source,"require(R.same(produced, readback)","entire run/read result equality preserved");
  contains(afterDefs._read_source,"raw == R.encode(value) and R.same(R.decode(raw), value)","entire independent report read preserved");
  contains(afterDefs.calculate,'R.inventory(output) == ["REPORT.json"]',"exact batch directory gate preserved");
  contains(afterDefs.stage_arguments,"return (*bound[4][index][2], *previous, paths[NAMES[index]])","actual six-plus-prior-directory call");
  eq([13,14,15,16,17,18,19,20,21],I.expected.stage_call_arg_counts,"all original positional call counts");
  const expected=new Map();
  function add(pin,label){
    need(pin&&Object.keys(pin).sort().join(",")==="blob_sha,bytes,path,sha256","four-field actual descriptor "+label);
    need(!expected.has(pin.path)||same(expected.get(pin.path),pin),"strict union duplicate identity "+pin.path);
    if(!expected.has(pin.path))expected.set(pin.path,pin);
  }
  for(const pin of SI.files)add(pin,"final SOURCE");
  for(const row of [...stageRows,I.retained_four_component,I.retained_shared_UA,I.base_Conv])for(const k of ["program","input","ready"])add(row[k],"stage parent "+k);
  add(I.after.program,"executing Batch");
  for(const [key,name]of [["parse","PARSE_REUSE"],["cfg","CFG_REUSE"],["pool","POOL_REUSE"]]){
    eq(constant(afterRaw,name),I.helpers[key],"actual helper pin "+name);
    eq(constant(beforeRaw,name),I.helpers[key],"original helper pin "+name);
    add(I.helpers[key],name);
  }
  const wanted=[...expected.keys()].sort().map(path=>expected.get(path));
  eq(afterI.files,wanted,"complete strict actual new runtime union");
  need(afterI.file_count===wanted.length&&afterI.python_count===wanted.filter(p=>p.path.endsWith(".py")).length&&afterI.full_file_bytes===wanted.reduce((n,p)=>n+p.bytes,0),"actual new full counts");
  eq([afterI.file_count,afterI.python_count,afterI.full_file_bytes],[I.expected.runtime_files,I.expected.runtime_python,I.expected.runtime_bytes],"expected actual1136/141/159411263");
  const beforeMap=new Map(beforeI.files.map(p=>[p.path,p])),newMap=new Map(wanted.map(p=>[p.path,p]));
  const added=wanted.filter(p=>!beforeMap.has(p.path)),removed=beforeI.files.filter(p=>!newMap.has(p.path));
  const replaced=wanted.filter(p=>beforeMap.has(p.path)&&!same(p,beforeMap.get(p.path))).map(p=>({before:beforeMap.get(p.path),after:p}));
  const unchanged=wanted.filter(p=>beforeMap.has(p.path)&&same(p,beforeMap.get(p.path)));
  eq([added.length,removed.length,replaced.length,unchanged.length],[I.expected.runtime_added,I.expected.runtime_removed,I.expected.runtime_replaced,I.expected.runtime_unchanged],"complete union delta118/1/0/1018");
  eq(added,D.runtime_union.added,"D all added descriptors");
  eq(removed,D.runtime_union.removed,"D all removed descriptors");
  eq(replaced,D.runtime_union.replaced,"D all replaced descriptors");
  need(removed.length===1&&same(removed[0],I.before.program),"only predecessor Batch exits");
  need(unchanged.length===D.runtime_union.unchanged_count,"all other original runtime descriptors retained");
  eq(H.identity(JSON.stringify(unchanged)),D.runtime_union.unchanged_complete_roster_identity,"full1018 unchanged roster identity");
  eq(wanted.filter(p=>p.bytes===0),beforeI.files.filter(p=>p.bytes===0),"both original zero-byte files retained");
  eq(D.runtime_union.after,{files:wanted.length,python:afterI.python_count,bytes:afterI.full_file_bytes},"D actual full union census");
  eq(D.preserved.source_counts,SI.source_counts,"D final source counts actual input");
  eq(D.preserved.source_runtime,SI.source_runtime,"D actual source runtime");
  eq(D.preserved.original52_object_domain,SR.original52_object_domain,"D complete original object domain");
  eq(D.preserved.retained68,SR.retained68,"D complete retained68 identities");
  eq(D.preserved.original14_limits,afterI.original14_limits,"D exact original14 limits");
  need(D.validation_scope.CPython_executed===false&&D.validation_scope.source_algorithm_or_ancestor_entry_invoked===false&&D.validation_scope.measured_600_second_fit===false,"author scope does not claim execution");
  return {
    schema:"heptatorch.main64-nll-public-api.batch-binding-static-finding.v1",
    status:"PASS_COMPLETE_NLL_BATCH_BINDING_STATIC_REVIEW_ONLY",
    checks,whole_count:whole.length,whole_bytes:wholeBytes,whole_inputs:whole,
    execution:{program:I.after.program,input:I.after.input,derivation:I.derivation},
    complete_forward_inverse:{program_literal_groups:8,input_fields:7,program_bytes:true,input_bytes:true},
    functions:{total:20,changed,unchanged:18,complete_identity_map:functionMap},
    actual_interface:{bind_slots:5,stage_binding_slots:6,stages:9,argument_counts:I.expected.stage_call_arg_counts,parent_chain:D.interface.parent_chain,parent4400_output:D.interface.parent4400_output,parent4397_output:D.interface.parent4397_output,final_input_position:D.interface.final_input_position,old_final_client_domains_equated:false},
    runtime:{files:afterI.file_count,python:afterI.python_count,bytes:afterI.full_file_bytes,added,removed,replaced,unchanged:unchanged.length,empty_files:wanted.filter(p=>p.bytes===0)},
    profiles:{batch:afterI.profile,final_SOURCE:SI.profile,parent4400:I70.profile,parent4397:I5012.profile},
    source_counts:SI.source_counts,
    preserved:{process_seconds:600,original14_limits:afterI.original14_limits,first_eight_rows:true,all_parser_scope_and_policy_bytes:true,single_loader_and_cleanup:true,whole_independent_reports:true,all_original_qualification_false_gates:true,scope_membership_and_failure_retention:true},
    qualification:{CPython_executed:false,compile_executed:false,native_executed:false,Torch_executed:false,numerical_qualification:false,compatibility_qualification:false,qualification_transferred:false,actual_deadline_fit:false},
    author_relationship:I.author_relationship,
    scope:I.scope,
    old_entries_invoked:0,refs_written:false,Actions_accessed:false,
    pending:["Independent finite peer","Fresh publication lease","Actual CPython and complete physical runtime/SOURCE reads","Actual report capacity and600-second completion","Actual two cold builds/native/numerical admission"]
  };
}
