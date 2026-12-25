async function review(IO,H){
  const INPUT={"path":"continuation/main64_source_batch_cfg_lexical_reuse_v1/review-input.json","blob_sha":"2c507db83d410b463a46030143cdc7d951501c3c","bytes":19428,"sha256":"66d1cc8c5e7d17dd18b55c67b0adfbc732d084ea0b7e98f4106e5bd2153d4463"};
  let checks=0;
  const reads=[],categories=[];
  function need(ok,label){checks++;if(!ok)throw Error("CFG small source review: "+label);}
  function equal(a,b,label){need(JSON.stringify(a)===JSON.stringify(b),label);}
  function pin3(x){return {blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256};}
  function encode(x){return JSON.stringify(x,null,2)+"\n";}
  async function read(p,role){
    need(p&&typeof p.path==="string"&&Number.isSafeInteger(p.bytes)&&p.bytes>=0,"read pin "+role);
    const raw=await IO.read(p),actual=H.identity(raw);
    equal(pin3(actual),pin3(p),"whole3ID "+role);
    reads.push({role,pin:p});
    return raw;
  }
  function defs(raw){
    const m=[...raw.matchAll(/^(?:@[^\n]+\n)*def ([A-Za-z_][A-Za-z0-9_]*)\(/gm)],out={};
    for(let n=0;n<m.length;n++){
      const end=n+1<m.length?m[n+1].index:raw.indexOf("\nif __name__",m[n].index);
      out[m[n][1]]=raw.slice(m[n].index,end>=0?end:raw.length);
    }
    return out;
  }
  function once(raw,a,b,label){need(typeof a==="string"&&a.length>0&&raw.split(a).length===2,label+" unique");return raw.replace(a,b);}
  function apply(raw,patches,inverse,label){
    for(const p of inverse?patches.slice().reverse():patches){const before=Array.isArray(p)?p[0]:p.before,after=Array.isArray(p)?p[1]:p.after;raw=once(raw,inverse?after:before,inverse?before:after,label);}
    return raw;
  }
  function changedAt(object,op,inverse){
    let target=object;for(const key of op.path.slice(0,-1))target=target[key];
    const key=op.path[op.path.length-1];
    equal(target[key],inverse?op.after:op.before,"delta old leaf");
    target[key]=inverse?op.before:op.after;
  }
  const riRaw=await read(INPUT,"review_input"),ri=JSON.parse(riRaw);
  const todo=[
    ["derivation",ri.derivation],["beforeBatch",ri.before.Batch],["beforeInput",ri.before.input],
    ["afterBatch",ri.after.Batch],["afterInput",ri.after.input],["CFG",ri.after.CFG_helper],
    ["Pool",ri.after.Pool_helper],["unchanged7c05",ri.before.unchanged_unit_aggregate_helper],
    ["A",ri.original_authorities.A],["G2802",ri.original_authorities.CFG_modules[0]],
    ["G308469",ri.original_authorities.CFG_modules[1]],
    ["initialCFG",ri.helper_preimages.initial],["contextCFG",ri.helper_preimages.context_fixed],
    ["beforeGuardCFG",ri.helper_preimages.before_fixed_guards["exact_cfg_lexemes.py"]],
    ["beforeGuardBatch",ri.helper_preimages.before_fixed_guards["batch_source.py"]],
    ["beforeGuardInput",ri.helper_preimages.before_fixed_guards["input.json"]]
  ];
  const results=await Promise.allSettled(todo.map(async([role,p])=>[role,await read(p,role)]));
  const r={};for(const result of results){if(result.status!=="fulfilled")throw result.reason;r[result.value[0]]=result.value[1];}
  const d=JSON.parse(r.derivation),oldI=JSON.parse(r.beforeInput),I=JSON.parse(r.afterInput);
  equal(d.after,ri.after,"all final authority pins");
  equal(d.before,ri.before,"all original authority pins");
  equal(encode(oldI),r.beforeInput,"full original input serialization");
  equal(encode(I),r.afterInput,"full final input serialization");
  equal(apply(r.beforeBatch,d.full_program_patches,false,"Batch forward"),r.afterBatch,"whole Batch forward");
  equal(apply(r.afterBatch,d.full_program_patches,true,"Batch inverse"),r.beforeBatch,"whole Batch inverse");
  need(d.full_program_patches.length===7,"seven complete Batch literal edits");
  let forward=JSON.parse(r.beforeInput),reverse=JSON.parse(r.afterInput);
  for(const op of d.full_input_top_level_edits){equal(forward[op.key],op.before,"input original field "+op.key);forward[op.key]=op.after;}
  for(const op of d.full_input_top_level_edits.slice().reverse()){equal(reverse[op.key],op.after,"input final field "+op.key);reverse[op.key]=op.before;}
  equal(encode(forward),r.afterInput,"whole input forward");
  equal(encode(reverse),r.beforeInput,"whole input inverse");
  need(d.full_input_top_level_edits.length===5,"five top-level input fields");
  const oldDefs=defs(r.beforeBatch),newDefs=defs(r.afterBatch);
  equal(Object.keys(oldDefs),Object.keys(newDefs),"same top-level definitions in original order");
  need(Object.keys(oldDefs).length===20,"20 original top-level definitions");
  equal(Object.keys(oldDefs).filter(n=>oldDefs[n]!==newDefs[n]),["bind","parse_reuse_policy","parser_scope"],"only three changed definitions");
  need(d.preserved_definitions.length===17,"17 whole definitions preserved");
  for(const item of d.preserved_definitions){equal(oldDefs[item.name],newDefs[item.name],"whole definition "+item.name);equal(pin3(H.identity(newDefs[item.name])),pin3(item.identity),"definition3ID "+item.name);}
  const oldMap=new Map(oldI.files.map(p=>[p.path,p])),newMap=new Map(I.files.map(p=>[p.path,p]));
  need(oldMap.size===oldI.files.length&&newMap.size===I.files.length,"unique runtime paths");
  equal(I.files.map(p=>p.path),I.files.map(p=>p.path).slice().sort(),"complete runtime path order");
  const empty=pin3(H.identity(""));
  for(const p of I.files){
    need(typeof p.path==="string"&&p.path.length>0&&!p.path.startsWith("/")&&!p.path.split("/").includes(".."),"relative runtime path");
    need(/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0,"runtime3ID");
    if(p.bytes===0)equal(pin3(p),empty,"exact original empty fixture");
  }
  const retained=oldI.files.filter(p=>newMap.has(p.path));
  for(const p of retained)equal(p,newMap.get(p.path),"retained complete pin "+p.path);
  equal(retained.length,1016,"all retained 1016 runtime identities");
  equal(I.files.filter(p=>!oldMap.has(p.path)),d.runtime_delta.added,"only three runtime additions");
  equal(oldI.files.filter(p=>!newMap.has(p.path)),d.runtime_delta.removed,"only old Batch leaves runtime");
  equal(d.runtime_delta.removed,[ri.before.Batch],"single old Batch exit");
  equal(I.program,ri.after.Batch,"actual Batch program identity");
  equal(newMap.get(ri.after.CFG_helper.path),ri.after.CFG_helper,"CFG runtime binding");
  equal(newMap.get(ri.after.Pool_helper.path),ri.after.Pool_helper,"Pool runtime binding");
  equal(newMap.get(ri.before.unchanged_unit_aggregate_helper.path),ri.before.unchanged_unit_aggregate_helper,"7c05 whole retained");
  equal({files:I.files.length,python:I.files.filter(p=>p.path.endsWith(".py")).length,bytes:I.files.reduce((s,p)=>s+p.bytes,0)},d.runtime_delta.after,"recomputed runtime census");
  equal([I.file_count,I.python_count,I.full_file_bytes],[1019,130,131235027],"final input census");
  equal(I.stage_rows,oldI.stage_rows,"all nine original stages and exact authority identities");
  equal(I.base_conv,oldI.base_conv,"original Conv base");
  equal(I.original14_limits,oldI.original14_limits,"all14 original toolchain limits");
  equal(I.process_seconds,600,"original600-second process deadline");
  need(I.stage_rows.length===9&&I.stage_rows[8].program.blob_sha==="70a4de8992437a436473fbb04580b8385ef3e242","actual4400 ninth stage");
  equal(I.stage_rows[8].program,ri.original_authorities.source_authority.program,"true4400 SOURCE unchanged");
  equal(I.stage_rows[8].input,ri.original_authorities.source_authority.input,"true4400 input unchanged");
  equal(I.files.filter(p=>p.bytes===0),d.runtime_delta.empty_descriptors,"two unchanged exact empty fixtures");
  const f=d.CFG_peer_fixes;
  equal(apply(r.initialCFG,f.context_fix_patches,false,"context fix"),r.contextCFG,"whole context helper forward");
  equal(apply(r.contextCFG,f.context_fix_patches,true,"context inverse"),r.initialCFG,"whole context helper inverse");
  equal(apply(r.contextCFG,f.guard_order_fix_patches,false,"order fix"),r.beforeGuardCFG,"whole order helper forward");
  equal(apply(r.beforeGuardCFG,f.guard_order_fix_patches,true,"order inverse"),r.contextCFG,"whole order helper inverse");
  equal(apply(r.beforeGuardCFG,f.fixed_builtins_call_patches,false,"private guard fix"),r.CFG,"whole private guard forward");
  equal(apply(r.CFG,f.fixed_builtins_call_patches,true,"private guard inverse"),r.beforeGuardCFG,"whole private guard inverse");
  need(f.fixed_builtins_call_patches.length===14,"one binding plus13 complete own call lines");
  const g=d.fixed_guard_final_delta,lit=g.Batch_complete_pin_literal;
  need(r.beforeGuardBatch.split(lit.before).length===3&&r.afterBatch.split(lit.after).length===3,"two complete helper pins in Batch");
  equal(r.beforeGuardBatch.split(lit.before).join(lit.after),r.afterBatch,"guard Batch forward");
  equal(r.afterBatch.split(lit.after).join(lit.before),r.beforeGuardBatch,"guard Batch inverse");
  const gf=JSON.parse(r.beforeGuardInput),gr=JSON.parse(r.afterInput);
  for(const op of g.input_value_operations)changedAt(gf,op,false);
  for(const op of g.input_value_operations.slice().reverse())changedAt(gr,op,true);
  equal(encode(gf),r.afterInput,"guard input whole forward");
  equal(encode(gr),r.beforeGuardInput,"guard input whole inverse");
  for(const raw of [r.CFG,r.Pool]){
    need(raw.includes("_GUARD_ALL = all")&&raw.includes("_GUARD_ZIP = zip"),"private original all/zip references");
    need(!/\b(?:all|zip)\(/.test(raw),"no dynamic own all/zip call remains");
  }
  const L=r.CFG,scope=newDefs.parser_scope,ld=defs(L),Adefs=defs(r.A);
  equal(Adefs.module,d.source_only_context.A_module_source,"fixed fresh A.module complete function");
  need(Adefs.module.includes("types.ModuleType(name)")&&Adefs.module.includes('exec(compile(raw, str(path), "exec"), value.__dict__)'),"fresh compiled module precondition");
  for(const literal of [
    'FUNCTIONS = ("parse", "operation", "term", "edge")','BODY_CHARGED_BYTES = 8 << 20','BODY_ENTRIES = 256',
    'TOKEN_CHARGED_BYTES = 8 << 20','TOKEN_ENTRIES = 32768','MAX_BODY_INPUT_BYTES = 1 << 20',
    'MAX_TOKEN_INPUT_BYTES = 1 << 16','MAX_LIVE_MODULES = 128','key = (module_tag, kind, *args)',
    'if kwargs:\n                    return original(*args, **kwargs)',
    'parsed = original(*args)\n        saved = freeze(kind, parsed)',
    'if saved is None:\n            return parsed',
    'charged = self.body_bytes if kind == "parse" else self.token_bytes',
    'return thaw(kind, record[0])','if size > limit or not self.active or not unchanged():',
    'self.handles.append(handle)\n        try:',
    'G.__dict__.get(name) is installed','self.sources = ()',
    'for name in ("all", "tuple", "len")',
    're._compile.__code__, re._compile.__defaults__, re._compile.__kwdefaults__',
    'if regex is not re:\n            return False'
  ])need(L.includes(literal),"fixed lexical source clause "+literal);
  need(L.indexOf('for name, value in self.builtin_dependencies:')<L.indexOf('return (_GUARD_ALL(actual is expected'),"builtin guards before private all");
  need(L.indexOf('if regex is not re:')<L.indexOf('search = getattr(regex'),"unsupported re object rejected before attributes");
  need(L.indexOf("parsed = original(*args)")<L.indexOf("entries[key] = (saved, size)"),"only successful original parse stored");
  for(const literal of [
    'list(saved[1])','"params": list(params), "lines": list(lines)',
    'list(saved[3])','"true": edge_thaw(saved[2])','"false": edge_thaw(saved[3])'
  ])need(L.includes(literal),"fresh mutable result "+literal);
  const g1=defs(r.G2802),g2=defs(r.G308469);
  for(const name of ["parse","operation","term","edge","children","typed","dominators"])equal(g1[name],g2[name],"both fixed modules same complete "+name);
  need(g1.parse.includes("OrderedDict")&&g1.term.includes("edge("),"original lexical shapes and nested term-to-edge");
  need(ld.thaw.includes("collections.OrderedDict"),"original parse return ordering");
  need(!L.includes("A.module ="),"CFG helper installs no A.module");
  need(!r.Pool.includes("A.module ="),"Pool helper installs no A.module");
  need((scope.match(/A\.module = scoped_module/g)||[]).length===1,"only one loader installation");
  need(!scope.includes("reuse_unit_parses("),"old helper context manager not nested");
  need(scope.includes("unit_cache = K.ExactUnitParses()")&&scope.includes("unit_cache.wrap(value)"),"unchanged7c05 implementation used directly");
  need(scope.indexOf("value = original_module(raw, path, name)")<scope.indexOf("lexical_cache.attach(value, raw)"),"fresh original load before any attach");
  need(scope.includes("original_module.__globals__ is A.__dict__")&&scope.includes('co_name == "module"'),"actual original loader context");
  need(scope.includes("if value in seen or len(seen) >= 256:"),"bounded duplicate weak bookkeeping");
  need(scope.includes("weakref.WeakSet()")&&scope.includes("weakref.ref(value)")&&scope.includes("weakref.ref(installed)"),"weak module and function restoration");
  need(scope.includes("if raw == cfg_raws[1] and context is not None:\n                pool_cache.attach(value, raw, lexical_context=context)"),"Pool requires recognized lexical context");
  const install=scope.lastIndexOf("    try:\n        unit_cache"),final=scope.lastIndexOf("\n    finally:");
  need(install>=0&&install<scope.indexOf("A.module = scoped_module")&&final>install,"construction and assignment under actual try/finally");
  const cleanup=scope.slice(final),sequence=["A.module = original_module","pool_cache.clear()","lexical_cache.clear()","unit_cache.clear()","restore_units()"];
  let prior=-1;for(const s of sequence){const at=cleanup.indexOf(s);need(at>prior,"nested cleanup order "+s);prior=at;}
  need((cleanup.match(/finally:/g)||[]).length===5,"all five nested cleanup paths");
  need(scope.includes('B.__dict__.get("parse_source") is installed'),"do not overwrite external parser replacement");
  need(newDefs.run_source.includes("with parser_scope(bound)")&&newDefs.read_source.includes("with parser_scope(bound)"),"separate full run/read cache lifetimes");
  need(newDefs.main.includes("with deadline():")&&newDefs.main.indexOf("sys.stdout.buffer.write")>newDefs.main.indexOf("with deadline():"),"original deadline and success order retained");
  need(newDefs.deadline.startsWith("@contextlib.contextmanager\n"),"actual deadline decorator retained");
  need(newDefs.bind.includes("add(CFG_REUSE)")&&newDefs.bind.includes("add(POOL_REUSE)"),"full runtime union contains both new helpers");
  need(newDefs.bind.includes('raw, _ = R.complete(path, pin)')&&newDefs.bind.includes('compile(raw, str(path), "exec", dont_inherit=True, optimize=0)'),"every runtime file still fresh read and each Python compiled");
  need(newDefs.parse_reuse_policy.includes("cfg_lexical_reuse=")&&newDefs.parse_reuse_policy.includes("pool_dominators_reuse="),"run/read reports disclose both policies");
  need(newDefs.main.includes('unit_parse_reuse=result["report"]["value"]["unit_parse_reuse"]'),"stdout retains actual policy disclosure");
  need(newDefs.bind.includes("RETAINED_SHARED_UA")&&newDefs._run_source.includes("run_stage")&&newDefs.checked_read.includes("read_stage"),"4400 two-hop stage adapters kept");
  need(scope.includes("K.MAX_RAW_BYTES == 33554432 and K.MAX_ENTRIES == 128")&&scope.includes("K.MAX_AGGREGATE_RAW_BYTES == 268435456")&&scope.includes("K.MAX_AGGREGATE_ENTRIES == 16"),"original independent unit/aggregate bounds");
  equal(d.preserved_gates.original600_seconds,600,"D original deadline");
  equal(d.preserved_gates.original14_limits,I.original14_limits,"D all14 original limits");
  need(d.qualification.SOURCE_or_parser_or_Python_executed===false&&d.qualification.actual600fit===false&&d.qualification.RSS_measured===false,"no runtime or performance assertion");
  need(d.behavior.performance_risk.includes("can exceed"),"context-check cost limitation explicit");
  categories.push("complete Batch and input forward/inverse","all1019 descriptors and1016 retained identities","all20 definitions/17 unchanged","all helper intermediate full inverses","single fresh fixed loader and independent cleanup","supported lexical contexts/full positional keys/success only/fresh mutable returns","actual4400 full parent/history and original gates");
  reads.sort((a,b)=>a.role.localeCompare(b.role));
  return {
    schema:"heptatorch.cfg-lexical-reuse.finite-source-review.v1",
    status:"PASS_COMPLETE_SMALL_SOURCE_FORWARD_INVERSE_AND_INTERFACE_REVIEW",
    authored_by:"native_activation; author of this helper and Batch binding",
    review_input:INPUT,final_authorities:ri.after,derivation:ri.derivation,
    checks,whole_reads:reads.length,whole_bytes:reads.reduce((s,x)=>s+x.pin.bytes,0),reads,
    categories,
    runtime:{files:I.file_count,python:I.python_count,bytes:I.full_file_bytes,retained_whole_identities:1016,full_runtime_bodies_read:false},
    preservation:{original_top_level_definitions:20,preserved_definitions:17,changed_definitions:d.changed_definitions,stages:9,process_seconds:600,source_program:ri.original_authorities.source_authority.program,original14_limits:I.original14_limits},
    cache_boundaries:d.behavior,
    qualification:{static_small_source_only:true,Python_or_SOURCE_or_parser_calls:0,actual_or_fixture_calls:0,old_closed_entry_replays:0,full_runtime_body_reads:0,performance_fit_proven:false,RSS_measured:false,native_or_numerical_qualification:false},
    limitation:"Context checks may cost more than the original simple regex; no speedup, hit rate, memory-RSS, or600-second fit is established."
  };
}
