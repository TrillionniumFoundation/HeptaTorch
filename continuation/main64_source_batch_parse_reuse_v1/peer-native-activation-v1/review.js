(async function(IO,H){
const fixed={
  "schema": "heptatorch.main64-unit-parse-reuse.peer-input.v1",
  "inputs": [
    {
      "role": "builder",
      "pin": {
        "path": "continuation/main_f32_current86_source_union_v1/after/tools/current_runtime/build.py",
        "blob_sha": "75f3101e540c4ea23386a9810b0a5f86e5a6b61a",
        "bytes": 18797,
        "sha256": "9252b61442fae195ead663dd0ceec2327efbb0eaf919dd48c2adc0a4a83de2be"
      }
    },
    {
      "role": "loader",
      "pin": {
        "path": "continuation/main_f32_current86_adamw_v1/apply_source.py",
        "blob_sha": "3cc772816e5d6bdc13f97868ebba5372498ad0d0",
        "bytes": 27015,
        "sha256": "83ab301ae8ab7ddcc78ad9392a81b915dd99f09f7f8fca9d9d6431a113e3d8c9"
      }
    },
    {
      "role": "recovery",
      "pin": {
        "path": "continuation/main_f32_actual_source_recovery_v1/recover_source.py",
        "blob_sha": "9586e813dbbbb8dab01b81f3dc2d668d5bc58ad5",
        "bytes": 20724,
        "sha256": "a7be091ea7151b5ea99ebecacb4b7ee47bab22aa481862747885a2075a3e4eef"
      }
    },
    {
      "role": "before_batch",
      "pin": {
        "path": "continuation/main64_shared_ua_source_cold_v1/source-cascade-v1/batch_source.py",
        "blob_sha": "e0c0cd9acce87d4dd5070616f6aefafe863fa0c9",
        "bytes": 27193,
        "sha256": "5faa1a3e85f8ca023ed207a2837098a70c84b43c190ce77b65fc17db69efd531"
      }
    },
    {
      "role": "before_input",
      "pin": {
        "path": "continuation/main64_shared_ua_source_cold_v1/source-cascade-v1/input.json",
        "blob_sha": "6e3b2bc039ce93ee5eb96e2c17c305e561bb6ff0",
        "bytes": 258400,
        "sha256": "68fd75d9129d473d6dd678eec714d406deb9dbf3b83867300508ff59470198b1"
      }
    },
    {
      "role": "helper",
      "pin": {
        "path": "continuation/main64_source_batch_parse_reuse_v1/exact_unit_parse.py",
        "blob_sha": "88859558c08ac0d918ccb7a586e58b68735ddd71",
        "bytes": 7001,
        "sha256": "ccc88ea8f4ee4e6eaa354f2b5fa2fc31e11257f6e092fa152614487a2cfc54bd"
      }
    },
    {
      "role": "batch",
      "pin": {
        "path": "continuation/main64_source_batch_parse_reuse_v1/batch_source.py",
        "blob_sha": "cb9ab1adb76a2c315ab4596ff8c679c7254434ee",
        "bytes": 29531,
        "sha256": "6f877dbd3d78930e99f98474ea2a2d74c0a8c8499f27ffc26fec2dc0da00504c"
      }
    },
    {
      "role": "input",
      "pin": {
        "path": "continuation/main64_source_batch_parse_reuse_v1/input.json",
        "blob_sha": "68b5c1fbcc8aca414a596d86804907db53388e1e",
        "bytes": 258634,
        "sha256": "7085d58f4be897a55e292af0d2ad77f9dabb393bbad3bef307c81ae5d835385f"
      }
    },
    {
      "role": "derivation",
      "pin": {
        "path": "continuation/main64_source_batch_parse_reuse_v1/complete-source-derivation.json",
        "blob_sha": "377f75eb2c489bd7ddef15a2abfcf52b6161e7a8",
        "bytes": 580858,
        "sha256": "d92f309af14c5620d749c8dec0ef77f266727bf5e9fcdbe0cfbcc1252b0ddf20"
      }
    },
    {
      "role": "source",
      "pin": {
        "path": "continuation/main64_shared_ua_entry_source_v1/apply_source.py",
        "blob_sha": "5012e8c603ad20c51630bba4ea1c6d50bce9e1b0",
        "bytes": 43636,
        "sha256": "5a4487471673105366cacffc8942aa52cc87952317edadb9d2f88d42b7949dc0"
      }
    },
    {
      "role": "materializer",
      "pin": {
        "path": "continuation/main64_shared_ua_source_cold_v1/observing-source-v1/materialize_source.py",
        "blob_sha": "dd56178caed8d42fdf2858918d969bf0cc885f46",
        "bytes": 37231,
        "sha256": "e90030917aa97cb32028fcc9450e3f81950d59678ab757662ec8aa5e8e9e4cd3"
      }
    },
    {
      "role": "intermediate_helper",
      "pin": {
        "path": "continuation/main64_source_batch_parse_reuse_v1/before-peer-fix/exact_unit_parse.py",
        "blob_sha": "20ebabb89b8a428e7fd9bd2c0429cf47f3465e90",
        "bytes": 6592,
        "sha256": "972bcb0f2871b4ba886ee08ad839c6e415e0f79d3c3f5113decdb2fe2adec60c"
      }
    },
    {
      "role": "intermediate_batch",
      "pin": {
        "path": "continuation/main64_source_batch_parse_reuse_v1/before-peer-fix/batch_source.py",
        "blob_sha": "7a7b309a7ffe58aa6a7c50470dc0ea60072222f5",
        "bytes": 28706,
        "sha256": "f6eab701a1962f569463af0c978ed14240bd7223a10d4680d7484b52d83e86ce"
      }
    },
    {
      "role": "intermediate_input",
      "pin": {
        "path": "continuation/main64_source_batch_parse_reuse_v1/before-peer-fix/input.json",
        "blob_sha": "07a224c45034245b347c4b5623f6223f3b700084",
        "bytes": 258634,
        "sha256": "79d67942252557ac4010edbe065766ec5190ccad7596e4dbe5193929d17c8c04"
      }
    }
  ],
  "function_identities": {
    "builder.require": {
      "blob_sha": "164e65c6067c802ac2965fcf1e80adf8795b57d4",
      "bytes": 75,
      "sha256": "3c0757518ce0496b4a485c0c8a7ed35ae7977af6cb36de2d0ec7da3a0665a82d"
    },
    "builder.signature": {
      "blob_sha": "ffa060a67a60a9858527022e590c7c41bde4d5af",
      "bytes": 637,
      "sha256": "7e7e415ec19d67382fa44fb03d2f20111a2e5a1ee62089bbd61a4157b2c6040b"
    },
    "builder.parse_source": {
      "blob_sha": "84d5cb41db94dea277abbcb8ec72a7c1da669111",
      "bytes": 2945,
      "sha256": "91d1384ac6bfbb7939a9a88a1aa69654f3d709c39a32f8105fa19a535ec8e625"
    },
    "builder.check_sources": {
      "blob_sha": "bb8fecb1299732f4261f33a27108af7eb4d9a51f",
      "bytes": 4073,
      "sha256": "e81d3b6b58e759ee09984a0162d13acdc70e6b6504363142fc4d499d1248c8a6"
    },
    "loader.module": {
      "blob_sha": "a1d94e8ccb1966de61b36aa1b13b6d882356d21a",
      "bytes": 170,
      "sha256": "0c2b2d4f37701651e81d535654b17655e7f29330c23c6c28b051e40cf3191d5e"
    },
    "loader.check_sources": {
      "blob_sha": "1ad8fff164337b755d7cc48cb3676cf905e962bc",
      "bytes": 754,
      "sha256": "dbfcb129e4b376e8137d5f974d305dd1f1d76cb3ae3bce4d09dcb7ddf73a0238"
    },
    "recovery.complete": {
      "blob_sha": "25e2a5fdcc4c718b21915a7ae178893c032446ea",
      "bytes": 1103,
      "sha256": "6efa8577293489119433398b2a7aa3d09a4d25bd1374a5cf59ad9d7ede00884a"
    },
    "recovery.same": {
      "blob_sha": "8d7a9acccd82665bdf65669a4e66b5e762293966",
      "bytes": 384,
      "sha256": "b79f9e2da24ff1668238885bdabb34c0136325d70bfa4cf1ff140995291f7487"
    },
    "recovery.source_checks": {
      "blob_sha": "e56b8d17263dccf6a9a1f1a0bbb8c50e1e7ea58d",
      "bytes": 2494,
      "sha256": "47f7028e10f0f2efc7955e6a0126d491ca0cc05bdefde5f1065a2ff18a6c8c4a"
    }
  }
};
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


async function reviewUnitParseReuse(IO, H, fixed, extract) {
  const checks = [], whole = [];
  const check = (ok, label) => { if (!ok) throw Error("unit-parse peer: " + label); checks.push(label); };
  const same = (a,b) => {
    if (typeof a !== typeof b || Array.isArray(a) !== Array.isArray(b)) return false;
    if (a === null || b === null || typeof a !== "object") return Object.is(a,b);
    if (Array.isArray(a)) return a.length === b.length && a.every((v,i)=>same(v,b[i]));
    const x=Object.keys(a).sort(), y=Object.keys(b).sort();
    return same(x,y) && x.every(k=>same(a[k],b[k]));
  };
  const count=(s,t)=>s.split(t).length-1;
  const raws = {};
  for (const row of fixed.inputs) {
    const raw = await IO.read(row.pin);
    const got=H.identity(raw);
    check(same(got,{blob_sha:row.pin.blob_sha,bytes:row.pin.bytes,sha256:row.pin.sha256}),"whole three identities: "+row.role);
    raws[row.role]=raw;whole.push({role:row.role,...row.pin});
  }
  const D=JSON.parse(raws.derivation), I=JSON.parse(raws.input), oldI=JSON.parse(raws.before_input);
  const defs=role=>new Map(extract(raws[role]).filter(x=>x.kind==="def").map(x=>[x.name,x.body]));
  const bd=defs("builder"), ad=defs("loader"), rd=defs("recovery"), old=defs("before_batch"), now=defs("batch"), helper=defs("helper"), sd=defs("source");
  const body=(map,name)=>{check(map.has(name),"complete Python definition: "+name);return map.get(name);};
  const has=(raw,text,label)=>check(raw.includes(text),label);
  const rolePin=role=>fixed.inputs.find(x=>x.role===role).pin;
  check(same(D.before.batch,rolePin("before_batch"))&&same(D.before.input,rolePin("before_input")),"derivation complete original pair");
  for(const role of ["batch","input","helper"])check(same(D.after[role],rolePin(role)),"derivation current "+role);
  for(const [key,role] of [["builder","builder"],["loader","loader"],["recovery","recovery"]])check(same(D.authorities[key],rolePin(role)),"derivation original authority "+key);
  let changed=raws.before_batch;
  for(const e of D.complete_program_literal_edits) {
    check(typeof e.before==="string"&&typeof e.after==="string"&&Number.isInteger(e.count)&&e.count>0,"well-defined exact literal "+e.label);
    check(count(changed,e.before)===e.count,"complete literal preimage "+e.label);
    changed=changed.split(e.before).join(e.after);
  }
  check(changed===raws.batch,"all program edits compose to the complete final program");
  for(const e of [...D.complete_program_literal_edits].reverse()) {
    check(count(changed,e.after)===e.count,"complete reverse occurrence "+e.label);
    changed=changed.split(e.after).join(e.before);
  }
  check(changed===raws.before_batch,"complete final program inverses to original batch");
  let fields=JSON.parse(JSON.stringify(oldI));
  for(const e of D.complete_input_field_edits) {
    check(Array.isArray(e.path)&&e.path.length===1&&same(fields[e.path[0]],e.before),"complete input field preimage "+e.path.join("."));
    fields[e.path[0]]=e.after;
  }
  check(same(fields,I),"all input edits compose to entire actual input");
  for(const e of [...D.complete_input_field_edits].reverse()) {
    check(same(fields[e.path[0]],e.after),"input reverse field "+e.path.join("."));
    fields[e.path[0]]=e.before;
  }
  check(same(fields,oldI),"complete input inverse");
  const oldFiles=new Map(oldI.files.map(p=>[p.path,p])),newFiles=new Map(I.files.map(p=>[p.path,p]));
  check(oldFiles.size===oldI.files.length&&newFiles.size===I.files.length,"unique complete runtime paths");
  check(same(I.files.map(p=>p.path),[...newFiles.keys()].sort()),"complete sorted runtime roster");
  const empty=H.identity("");
  for(const p of I.files) {
    check(same(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"]),"four-field runtime pin "+p.path);
    check(typeof p.path==="string"&&!p.path.startsWith("/")&&!p.path.split("/").some(s=>!s||s==="."||s===".."),"relative runtime path "+p.path);
    check(Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256),"typed complete runtime identity "+p.path);
    if(p.bytes===0)check(same({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256},empty),"exact existing empty body "+p.path);
  }
  const added=I.files.filter(p=>!oldFiles.has(p.path)),removed=oldI.files.filter(p=>!newFiles.has(p.path));
  check(same(removed,[oldI.program]),"only original batch self descriptor exits runtime");
  check(same(added,[rolePin("batch"),rolePin("helper")].sort((a,b)=>a.path.localeCompare(b.path))),"only final batch and helper enter runtime");
  for(const p of oldI.files)if(p.path!==oldI.program.path)check(same(newFiles.get(p.path),p),"old runtime descriptor preserved "+p.path);
  check(same(I.program,rolePin("batch"))&&same(newFiles.get(I.program.path),I.program),"executing batch self identity");
  check(same(newFiles.get(rolePin("helper").path),rolePin("helper")),"whole helper is a declared runtime input");
  check(I.file_count===I.files.length&&I.python_count===I.files.filter(p=>p.path.endsWith(".py")).length&&I.full_file_bytes===I.files.reduce((s,p)=>s+p.bytes,0),"whole runtime census recalculated");
  for(const key of ["schema","profile","stage_rows","base_conv","original14_limits","process_seconds","qualification"])check(same(I[key],oldI[key]),"original input contract retained "+key);
  check(I.process_seconds===600&&Object.keys(I.original14_limits).length===14&&I.stage_rows.length===9,"original 600 seconds, fourteen limits and nine stages");
  for(const name of ["require","identity","initial_read","module","require_bound","deadline","scope_paths","stage_arguments","checked_read","report_row","calculate"])check(body(old,name)===body(now,name),"original whole batch function unchanged "+name);
  check(body(old,"run_source")===body(now,"_run_source").replace("def _run_source(","def run_source("),"complete producer body unchanged except private name");
  check(body(old,"read_source")===body(now,"_read_source").replace("def _read_source(","def read_source("),"complete independent reader body unchanged except private name");
  has(body(now,"run_source"),"with parser_scope(bound):\n        return _run_source(bound, scope, output)","public producer uses one scoped cache");
  has(body(now,"read_source"),"with parser_scope(bound):\n        return _read_source(bound, scope, output)","independent reader creates its own scoped cache");
  const scope=body(now,"parser_scope");
  for(const s of ['R.complete(path, PARSE_REUSE)','builder_raw, _ = R.complete(R.relative(root, K.BUILDER["path"]), K.BUILDER)','A, C = S.services(stage_binding[1], stage_binding[3])','with K.reuse_unit_parses(A, builder_raw):'])has(scope,s,"complete scoped admission: "+s);
  has(body(sd,"services"),"return P.services(closed_round_binding[1], closed_round_binding[3])","real final SOURCE service traversal");
  has(body(sd,"calculate"),'B = A.module(after[BUILDER]',"actual final SOURCE uses the shared A loader");
  has(body(sd,"calculate"),"prior = A.check_sources(B, R, closed_round_output", "actual prior physical SOURCE check remains");
  has(body(sd,"calculate"),"candidate = A.check_sources(B, R, output", "actual candidate physical SOURCE check remains");
  has(body(now,"bind"),"    add(PARSE_REUSE)\n","full runtime closure admits helper explicitly");
  has(body(now,"bind"),'raw, _ = R.complete(path, pin)',"every runtime file is physically read");
  has(body(now,"bind"),'compile(raw, str(path), "exec", dont_inherit=True, optimize=0)',"every whole declared Python body is still compiled");
  for(const [key,identity] of Object.entries(fixed.function_identities)) {
    const at=key.indexOf("."), role=key.slice(0,at), name=key.slice(at+1);
    const map=role==="builder"?bd:role==="loader"?ad:rd;
    check(same(H.identity(body(map,name)),identity),"entire original function authority "+key);
  }
  const parse=body(bd,"parse_source"),signature=body(bd,"signature"),freeze=body(helper,"freeze"),thaw=body(helper,"thaw");
  has(signature,'return (tuple(p.split(b":")[1] for p in parameters), results, tuple(sorted(effects)))',"signature leaves are nested immutable byte tuples");
  has(signature,'results = tuple(match[3].split(b",")) if match[3] else ()',"result signature immutable bytes");
  has(signature,'effects = tuple(match[4].split(b",")) if match[4] else ()',"effect signature immutable bytes");
  has(parse,'definitions[name] = body',"definition values are complete immutable body bytes");
  has(parse,'imports[name] = signatures[name]',"import and signature alias only immutable tuples");
  has(parse,'calls[name] = {target.decode("ascii") for target in targets}',"original call-set insertion follows full original CALL token sequence");
  has(freeze,'sequence = tuple(target.decode("ascii") for target in CALL.findall(body))',"freeze retains every original ordered call token");
  has(freeze,'{target for target in sequence} == parsed["calls"][name]',"frozen tokens equal the original complete callee set");
  has(freeze,'[name for name, _ in call_rows] == list(parsed["calls"])',"all call row keys preserve function insertion order");
  has(freeze,'tuple(parsed["definitions"].items()), tuple(parsed["imports"].items())',"independent immutable definition and import row containers");
  has(freeze,'tuple(parsed["signatures"].items()), tuple(parsed["exports"])',"signature and export container freeze");
  has(freeze,'tuple(call_rows), parsed["functions"], parsed["blocks"],',"all eight parse fields retained in the frozen result");
  has(thaw,'"definitions": dict(definitions), "imports": dict(imports)',"new definition and import dictionaries per hit");
  has(thaw,'"signatures": dict(signatures), "exports": list(exports)',"new signature dictionary and export list per hit");
  has(thaw,'"calls": {name: {target for target in sequence} for name, sequence in calls}',"new dictionary and independent callee sets per hit");
  const wrap=body(helper,"ExactUnitParses.wrap"), inner=body(helper,"ExactUnitParses.wrap.parse_source"), clear=body(helper,"ExactUnitParses.clear");
  for(const s of ["original.__globals__ is B.__dict__","B.signature.__globals__ is B.__dict__","B.require.__globals__ is B.__dict__","fixed_limits(B.LIMITS)"])has(wrap,s,"fresh original module purity guard "+s);
  has(inner,"not self.active or type(raw) is not bytes or unit is not True","cache domain is exact bytes and explicit true unit mode");
  has(inner,'len(raw) > LIMITS["source_bytes"] or not unchanged()', "oversize or changed-dependency calls use original parser");
  has(inner,"return original(raw, unit=unit)","aggregate, nonbytes, inactive and noncanonical-unit calls retain original behavior");
  has(inner,"saved = self.entries.get(raw)","complete bytes is the cache key, not a digest");
  has(inner,"self.entries.move_to_end(raw)","successful hits update bounded LRU order");
  has(inner,"return thaw(saved)","cache hits return isolated mutable containers");
  check(inner.indexOf("parsed = original(raw, unit=True)")<inner.indexOf("saved = freeze(parsed, call)")&&inner.indexOf("saved = freeze(parsed, call)")<inner.indexOf("self.entries[raw] = saved"),"only completed successful original parses enter the cache");
  has(inner,"return parsed","first miss preserves the original returned result");
  has(inner,"len(self.entries) >= MAX_ENTRIES","entry population is bounded");
  has(inner,"self.raw_bytes + len(raw) > MAX_RAW_BYTES","raw-byte key population is bounded");
  has(inner,"self.entries.popitem(last=False)","oldest cache entries are evicted");
  has(inner,"self.raw_bytes -= len(discarded)","eviction updates raw-byte accounting");
  has(clear,"self.active = False\n        self.entries.clear()\n        self.raw_bytes = 0","escaped wrappers are disabled before entries are discarded");
  has(raws.helper,"MAX_RAW_BYTES = 32 << 20\nMAX_ENTRIES = 128","explicit 32 MiB key and 128-entry admission bounds");
  const reuse=body(helper,"reuse_unit_parses"),wrappedModule=body(helper,"reuse_unit_parses.module");
  has(reuse,'identity(builder_raw) == {key: BUILDER[key]',"full immutable original builder identity before cache scope");
  check(wrappedModule.indexOf("B = original_module(raw, path, name)")<wrappedModule.indexOf("B.parse_source = cache.wrap(B)"),"actual original module compilation occurs before every wrapper");
  has(wrappedModule,"if type(raw) is bytes and raw == builder_raw:","only exact whole-builder bytes are decorated");
  has(wrappedModule,"return B","the original complete fresh module is returned");
  has(body(ad,"module"),'exec(compile(raw, str(path), "exec"), value.__dict__)',"original physical module compile/exec is retained");
  has(body(rd,"complete"),"raw = stream.read()","actual complete file read remains");
  has(body(rd,"complete"),"physical(before) == physical(after) == physical(path.lstat())","physical before/after/path checks retained");
  has(body(rd,"complete"),"got = identity(raw)","all fresh bytes have full original identity computed");
  has(body(ad,"check_sources"),"raw, _ = R.complete(path)","every original builder callback performs a new full read");
  has(body(ad,"check_sources"),'identity(raw)["sha256"] == sha256',"the full fresh file binding remains");
  has(body(bd,"check_sources"),"runtime = parse_source(raw)","aggregate always follows original parser domain");
  has(body(bd,"check_sources"),"unit_raw = bind(relative(source_root, entry[\"path\"]), entry[\"sha256\"])","each unit is freshly read before every parse request");
  has(body(bd,"check_sources"),"unit = parse_source(unit_raw, unit=True)","only pure successful unit parse can hit");
  for(const s of ["core function differs from runtime","external signature/effect mismatch","units do not cover the complete runtime","cyclic module imports"])has(body(bd,"check_sources"),s,"all original physical cross-file gate retained: "+s);
  has(body(now,"deadline"),"@contextlib.contextmanager\n","actual deadline is a context manager");
  has(body(now,"deadline"),"if expired or time.monotonic() - began >= CAP_SECONDS:","original permanent deadline failure retained");
  has(body(now,"deadline"),"signal.setitimer(signal.ITIMER_REAL, 0.0)","original timer cleanup retained");
  const main=body(now,"main");
  check(main.indexOf("with deadline():")<main.indexOf("bound = bind(")&&main.indexOf("result = (run_source")<main.indexOf("sys.stdout.buffer.write"),"600-second scope still includes admission and operation before success output");
  const basis = {
    mutable_rows: {
      definitions:"Fresh dict with immutable bytes bodies.",
      imports:"Fresh dict with tuple-of-byte-tuples signature values.",
      signatures:"Fresh dict; immutable signature values may be shared.",
      exports:"Fresh list of immutable ASCII names.",
      calls:"Fresh dict of fresh sets, reconstructed from complete original ordered CALL tokens.",
      functions:"Original integer.",
      blocks:"Original integer.",
      instructions:"Original integer."
    },
    physical_boundary:"Every original complete read, pre/post physical record, three identities, cross-file source/ABI/import/export/DAG gate and complete independent report reconstruction remains. Cached entries contain only successful pure unit parse values.",
    cache_key:"Exact complete bytes in the same process; ordinary dict hash collisions still require full bytes equality.",
    aggregate_domain:"All unit=False aggregate calls and noncanonical call forms always invoke the original parser.",
    returned_aliases:"No dict/list/set returned from a cache hit aliases another return or stored cache state. Shared tuple/string/bytes/int leaves are immutable under the fixed original parser.",
    memory:"32 MiB raw key admission and 128 entries; this is not a 32 MiB total heap cap. Frozen bodies, row tuples, names and active caller returns add storage. Actual peak and elapsed time remain unmeasured.",
    exceptions:"Original parse failures are propagated and never inserted; scoped teardown restores the original loader and deactivates/clears the cache. No parent report or physical fact is reused.",
    independent_reader:"Each public run or read creates a separate cache; all original per-stage and final readback recomputation remains."
  };
  return {checks,whole,raws,defs:{bd,ad,rd,old,now,helper,sd},D,I,oldI,basis,added,removed};
}


  const x=await reviewUnitParseReuse(IO,H,fixed,completePythonDefinitions);
  const {checks,whole,raws,defs,D,I,oldI,basis,added,removed}=x;
  const check=(ok,label)=>{if(!ok)throw Error("unit-parse peer: "+label);checks.push(label);};
  const same=(a,b)=>{
    if(typeof a!==typeof b||Array.isArray(a)!==Array.isArray(b))return false;
    if(a===null||b===null||typeof a!=="object")return Object.is(a,b);
    if(Array.isArray(a))return a.length===b.length&&a.every((v,i)=>same(v,b[i]));
    const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
    return same(ak,bk)&&ak.every(k=>same(a[k],b[k]));
  };
  const count=(s,a)=>s.split(a).length-1;
  const has=(s,a,label)=>check(s.includes(a),label);
  const pin=role=>fixed.inputs.find(p=>p.role===role).pin;
  const f=(map,name)=>{check(map.has(name),"complete final definition "+name);return map.get(name);};
  const edits=(before,after,rows,label)=>{
    let s=before;
    for(const e of rows){check(count(s,e.before)===e.count,label+" exact preimage "+e.label);s=s.split(e.before).join(e.after);}
    check(s===after,label+" whole forward");
    for(const e of [...rows].reverse()){check(count(s,e.after)===e.count,label+" exact inverse "+e.label);s=s.split(e.after).join(e.before);}
    check(s===before,label+" whole inverse");
  };
  check(D.complete_program_literal_edits.length===9&&D.complete_input_field_edits.length===5,"final complete nine program literals and five input fields");
  check(D.peer_correction.disposition==="UNACTIVATED_INTERMEDIATE_PRESERVED_NOT_FINAL","intermediate bodies are retained and not final authorities");
  for(const role of ["helper","batch","input"])check(same(D.peer_correction.intermediate_complete_before_images[role],pin("intermediate_"+role)),"whole retained intermediate "+role);
  edits(raws.intermediate_helper,raws.helper,D.peer_correction.helper_complete_literal_edits,"helper correction");
  edits(raws.intermediate_batch,raws.batch,D.peer_correction.batch_complete_literal_edits,"batch correction");
  let i=JSON.parse(raws.intermediate_input);
  const get=(obj,path)=>path.reduce((a,k)=>a[k],obj);
  const put=(obj,path,value)=>{let v=obj;for(const key of path.slice(0,-1))v=v[key];v[path.at(-1)]=value;};
  for(const e of D.peer_correction.input_complete_value_edits){check(same(get(i,e.path),e.before),"correction input exact value "+e.path.join("."));put(i,e.path,e.after);}
  check(same(i,I),"correction entire input forward");
  for(const e of [...D.peer_correction.input_complete_value_edits].reverse()){check(same(get(i,e.path),e.after),"correction input reverse value "+e.path.join("."));put(i,e.path,e.before);}
  check(same(i,JSON.parse(raws.intermediate_input)),"correction entire input inverse");
  const h=defs.helper,n=defs.now,o=defs.old;
  const lifetime=f(h,"reuse_unit_parses");
  has(lifetime,"    try:\n        A.module = module\n        yield\n    finally:\n        try:\n            A.module = original_module\n        finally:\n            cache.clear()","assignment, body, restoration and cache deactivation are in explicit nested cleanup");
  check(!lifetime.includes("    A.module = module\n    try:"),"former pre-try assignment gap removed");
  has(f(h,"ExactUnitParses.__init__"),"self.regex_dependencies = (re, re.compile, re.match, re.findall,\n                                   re.fullmatch, re.M)","one full regex dependency baseline for the entire cache instance");
  const unchanged=f(h,"ExactUnitParses.wrap.unchanged");
  has(unchanged,"all(actual is expected for actual, expected in zip(\n                        (regex, regex.compile, regex.match, regex.findall,\n                         regex.fullmatch, regex.M), self.regex_dependencies))","fresh builder modules match the same regex baseline before any reuse");
  has(unchanged,"original.__code__ is code","complete original parser code remains current");
  has(unchanged,"signature.__code__ is signature_code","complete original signature parser remains current");
  has(unchanged,"required.__code__ is required_code","complete original require implementation remains current");
  has(unchanged,"B.HEADER is header and B.CALL is call and B.NAME == name","all local grammar dependencies remain current");
  const policy=f(n,"parse_reuse_policy");
  for(const s of ["helper=dict(PARSE_REUSE)","complete_unit_bytes_key=True","successful_unit_parses_only=True","mutable_returns_isolated=True","aggregate_parse_reused=False","physical_reads_reused=False","parent_or_report_readback_reused=False",'scope="one public batch run_source or read_source"',"raw_key_bytes_limit=33554432","entry_limit=128","raw_key_limit_is_total_heap_bound=False","actual_performance_qualification=False"])has(policy,s,"runtime policy disclosure "+s);
  check(!/time\.|hit|miss|counter|entries|raw_bytes/.test(policy),"policy has no run-dependent cache telemetry");
  has(f(n,"assemble_value"),"unit_parse_reuse=parse_reuse_policy(),","complete saved and independently recomputed report discloses reuse");
  has(f(n,"main"),'unit_parse_reuse=result["report"]["value"]["unit_parse_reuse"],',"successful actual CLI output repeats the complete report policy");
  has(f(n,"parser_scope"),"K.MAX_RAW_BYTES == 33554432 and K.MAX_ENTRIES == 128","actual helper bounds agree with disclosure");
  check(f(o,"assemble_value")===f(n,"assemble_value").replace("                unit_parse_reuse=parse_reuse_policy(),\n",""),"entire report assembler changes only by the disclosure field");
  check(f(o,"main")===f(n,"main").replace('        unit_parse_reuse=result["report"]["value"]["unit_parse_reuse"],\n',""),"entire CLI changes only by the disclosure field");
  check(f(o,"bind")===f(n,"bind").replace("    add(PARSE_REUSE)\n",""),"complete runtime binder changes only by explicit helper admission");
  const mi=new Map(completePythonDefinitions(raws.materializer).filter(x=>x.kind==="def").map(x=>[x.name,x.body]));
  const parent=f(mi,"parent_source");
  has(parent,'batch_read = batch.read_source(batch_binding, parent_output,',"existing materializer calls the independent public batch reader");
  has(parent,'batch_read["independent_batch_report_recomputed"] is True',"existing materializer retains actual independent-read status gate");
  has(parent,'report_raw == batch_binding[1].encode(result["report"]["value"])',"existing materializer compares entire additive report bytes");
  has(parent,'P.same(P.decode(report_raw), result["report"]["value"])',"existing materializer compares entire additive report value");
  check(!parent.includes('set(batch_read["report"]["value"])'),"reviewed materializer does not exclude additive policy by a report-value key roster");
  const constants=s=>{
    const at=s.indexOf("LIMITS = ");if(at<0)throw Error("missing LIMITS");
    const start=s.indexOf("{",at),end=s.indexOf("}",start)+1;
    return JSON.parse(s.slice(start,end));
  };
  check(same(constants(raws.builder),constants(raws.helper))&&same(constants(raws.helper),I.original14_limits),"all fourteen parser/cache/stage limits are complete and unchanged");
  const stageRows=I.stage_rows.map((r,index)=>({name:r.name,program:r.program,input:r.input,ready:r.ready,position:index,full_run_read_positional_arguments:13+index}));
  check(same(stageRows.map(r=>r.full_run_read_positional_arguments),[13,14,15,16,17,18,19,20,21]),"all nine actual stage arities remain 13 through 21");
  const selectedFunctions=[];
  for(const [role,map,names] of [
    ["builder",defs.bd,["require","signature","parse_source","check_sources"]],
    ["loader",defs.ad,["module","check_sources"]],
    ["recovery",defs.rd,["complete","same","source_checks"]],
    ["helper",h,["fixed_limits","freeze","thaw","ExactUnitParses.__init__","ExactUnitParses.clear","ExactUnitParses.wrap","reuse_unit_parses"]],
    ["batch",n,["deadline","bind","stage_arguments","checked_read","report_row","assemble_value","calculate","_run_source","_read_source","parse_reuse_policy","parser_scope","run_source","read_source","main"]]
  ])for(const name of names)selectedFunctions.push({role,name,...H.identity(f(map,name))});
  const report={
    schema:"heptatorch.main64-source-unit-parse-reuse.independent-limited-peer.v1",
    status:"PASS_LIMITED_SOURCE_INTERFACE_REVIEW_NO_DETERMINED_BLOCKER",
    scope:"Static complete-small-source review of exact successful unit parse reuse; no Python, compiler, native, SOURCE fixture, old entry or large SOURCE closure was executed.",
    reviewer_relationship:{
      independent_of_parse_reuse_candidate_author:true,
      authored_prior_nine_stage_batch_and_observing_materializer:true,
      does_not_claim_independent_authorship_of_those_parent_implementations:true
    },
    authorities:{helper:pin("helper"),batch:pin("batch"),input:pin("input"),derivation:pin("derivation")},
    complete_original_authorities:{builder:pin("builder"),loader:pin("loader"),recovery:pin("recovery"),batch:pin("before_batch"),input:pin("before_input"),final_source:pin("source"),existing_materializer:pin("materializer")},
    complete_whole_reads:whole,
    census:{whole_paths:whole.length,whole_bytes:whole.reduce((s,p)=>s+p.bytes,0),runtime_descriptors:I.file_count,runtime_python_descriptors:I.python_count,runtime_declared_bytes:I.full_file_bytes,full_runtime_bodies_independently_reread:false},
    original_runtime_delta:{added,removed,preserved:oldI.files.length-1,zero_byte_fixtures:I.files.filter(p=>p.bytes===0)},
    source_interface:{stage_rows:stageRows,all_stage_rows_unchanged:true,base_conv_unchanged:true,all_original_source82_client14_reports_unchanged:true,original_six_slot_stage_bindings_retained:true,independent_batch_reader_still_required:true,process_seconds:600,all_original14_limits:I.original14_limits},
    cache_analysis:basis,
    corrected_peer_findings:[
      {kind:"cleanup_boundary",prior:pin("intermediate_helper"),final:pin("helper"),finding:"The original temporary loader assignment preceded try. Final assignment is within try and cache.clear is a nested finally after restoring the loader; ordinary body errors and the actual deadline exception follow cleanup."},
      {kind:"runtime_disclosure",prior:pin("intermediate_batch"),final:pin("batch"),finding:"Final complete batch report and successful stdout explicitly disclose the fixed helper and unit-only policy, without unstable hit/miss counts that would differ between run and independent read."},
      {kind:"cross_module_purity_guard",prior:pin("intermediate_helper"),final:pin("helper"),finding:"Final cache binds the context-wide re module, compile/match/findall/fullmatch and M flag in addition to each fresh builder's code, signature, require, grammar objects and fourteen limits."}
    ],
    report_compatibility:{
      original_stage_report_schemas_statuses_and_values_retained:true,
      batch_policy_additive_and_static:true,
      original_SAVED_vs_STOPPED_gate_retained:true,
      existing_materializer_full_byte_value_comparison_retained:true,
      future_M_Q_W_and_workflow_authorities_require_explicit_successor_binding:true,
      current_closed_materializer_not_implicitly_rebound:true
    },
    original_purity_function_identities:fixed.function_identities,
    selected_complete_functions:selectedFunctions,
    limitations:{
      no_actual_performance_measurement:true,
      no_actual_600_second_success:true,
      raw_key_cap_not_total_heap_cap:true,
      no_cross_process_or_distributed_cache_claim:true,
      no_thread_or_reentrant_execution_qualification:true,
      abrupt_process_termination_does_not_promise_in_process_finally_completion:true,
      fixed_ordinary_SOURCE_program_context_only:true,
      no_adversarial_mutation_or_new_protocol_or_memory_population:true,
      no_new_runtime_or_numerical_qualification:true,
      no_full_849_runtime_body_replay:true,
      final_author_READY_not_reviewed:true
    },
    operations:{Python_executed:false,native_executed:false,Torch_executed:false,actual_SOURCE_pipeline_run:false,new_test_cases_created:false,large_source_or_old_closed_entries_replayed:false,Actions_or_logs_or_artifacts_accessed:false,refs_written:false,qualification_transferred:false},
    checks
  };
  report.check_count=checks.length;
  return report;

})