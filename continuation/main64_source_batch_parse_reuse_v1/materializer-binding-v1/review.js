(async function(IO,H){
const inputs=[
  {
    "role": "before_program",
    "pin": {
      "path": "continuation/main64_source_batch_parse_reuse_v1/materializer-binding-v1/before/materialize_source.py",
      "blob_sha": "dd56178caed8d42fdf2858918d969bf0cc885f46",
      "bytes": 37231,
      "sha256": "e90030917aa97cb32028fcc9450e3f81950d59678ab757662ec8aa5e8e9e4cd3"
    }
  },
  {
    "role": "before_input",
    "pin": {
      "path": "continuation/main64_source_batch_parse_reuse_v1/materializer-binding-v1/before/input.json",
      "blob_sha": "ebd25b152d8a84fb83ba6813eb05807292f5093a",
      "bytes": 320122,
      "sha256": "53bba1e704e4dcaff08a839fb963d5c6b0aacec53bd274b5cedcbda434847148"
    }
  },
  {
    "role": "program",
    "pin": {
      "path": "continuation/main64_shared_ua_source_cold_v1/observing-source-v1/materialize_source.py",
      "blob_sha": "74d7ba30fc232d1a12cab215df4044c2db5c6c7f",
      "bytes": 37201,
      "sha256": "6e687299e667c04b5dab6f1cf4aa62db34cf69fc034adae7cdc8624d4d7d0fc3"
    }
  },
  {
    "role": "input",
    "pin": {
      "path": "continuation/main64_shared_ua_source_cold_v1/observing-source-v1/input.json",
      "blob_sha": "cbf2e87283e5a64f73c604253047c41fde93a82b",
      "bytes": 320326,
      "sha256": "3c0e572f2206eb09fa3ff29ecc3f02c02e83682bc70540c7dbafec9322174825"
    }
  },
  {
    "role": "derivation",
    "pin": {
      "path": "continuation/main64_source_batch_parse_reuse_v1/materializer-binding-v1/complete-materializer-derivation.json",
      "blob_sha": "a7e46c346ca38144aaf7ef951d90d03213e745b7",
      "bytes": 607868,
      "sha256": "c83b60728ee60c3ebc13d7d46b9831be1c68a0c9bb671d5f538b8c12a3a6bd9b"
    }
  },
  {
    "role": "base_input",
    "pin": {
      "path": "continuation/main64_object_layout_observation_v1/source-binding-v1/input.json",
      "blob_sha": "7e84b59759557285ca8e86f8fef50892e4ca644c",
      "bytes": 187302,
      "sha256": "e859da528d8a88e119b3c2be2e733e5bbbfe7d9b3ce4ba825b5a5d67fa55f2e1"
    }
  },
  {
    "role": "before_batch_input",
    "pin": {
      "path": "continuation/main64_shared_ua_source_cold_v1/source-cascade-v1/input.json",
      "blob_sha": "6e3b2bc039ce93ee5eb96e2c17c305e561bb6ff0",
      "bytes": 258400,
      "sha256": "68fd75d9129d473d6dd678eec714d406deb9dbf3b83867300508ff59470198b1"
    }
  },
  {
    "role": "batch_program",
    "pin": {
      "path": "continuation/main64_source_batch_parse_reuse_v1/batch_source.py",
      "blob_sha": "cb9ab1adb76a2c315ab4596ff8c679c7254434ee",
      "bytes": 29531,
      "sha256": "6f877dbd3d78930e99f98474ea2a2d74c0a8c8499f27ffc26fec2dc0da00504c"
    }
  },
  {
    "role": "batch_input",
    "pin": {
      "path": "continuation/main64_source_batch_parse_reuse_v1/input.json",
      "blob_sha": "68b5c1fbcc8aca414a596d86804907db53388e1e",
      "bytes": 258634,
      "sha256": "7085d58f4be897a55e292af0d2ad77f9dabb393bbad3bef307c81ae5d835385f"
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
    "role": "object_input",
    "pin": {
      "path": "continuation/main64_shared_ua_source_cold_v1/original-object-domain-v1/input-shared-ua-source82.json",
      "blob_sha": "1da7ac209732c3d77199d0dbe73ee6ce9354fa17",
      "bytes": 21796,
      "sha256": "2e94816743b5d91302e21ac916ec41d3881a79ca7af7d69444ad758a7a70921a"
    }
  }
];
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


const checks=[],raw={},whole=[];
const eq=(a,b)=>{if(typeof a!==typeof b||Array.isArray(a)!==Array.isArray(b))return false;if(a===null||b===null||typeof a!=="object")return Object.is(a,b);if(Array.isArray(a))return a.length===b.length&&a.every((v,i)=>eq(v,b[i]));const x=Object.keys(a).sort(),y=Object.keys(b).sort();return eq(x,y)&&x.every(k=>eq(a[k],b[k]));};
const check=(ok,label)=>{if(!ok)throw Error("M parse binding: "+label);checks.push(label);};
const enc=v=>JSON.stringify(v,null,2)+"\n",id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),pin=r=>inputs.find(p=>p.role===r).pin;
for(const p of inputs){raw[p.role]=await IO.read(p.pin);check(eq(H.identity(raw[p.role]),id(p.pin)),"whole-"+p.role);whole.push(p);}
const old=JSON.parse(raw.before_input),I=JSON.parse(raw.input),D=JSON.parse(raw.derivation),base=JSON.parse(raw.base_input),oldB=JSON.parse(raw.before_batch_input),B=JSON.parse(raw.batch_input),O=JSON.parse(raw.object_input);
check(eq(D.before.preserved_complete_program,pin("before_program"))&&eq(D.before.preserved_complete_input,pin("before_input")),"before-locators");
check(eq(D.after,{program:pin("program"),input:pin("input")}),"after-locators");
check(eq(id(D.before.logical_program),id(pin("before_program")))&&eq(id(D.before.logical_input),id(pin("before_input"))),"before-whole-identity");
check(D.before.logical_program.path===pin("program").path&&D.before.logical_input.path===pin("input").path,"same-actual-M-MI-paths");
check(D.complete_program_literal_edits.length===1,"one-program-literal");
const e=D.complete_program_literal_edits[0],count=(s,a)=>s.split(a).length-1;
check(e.count===1&&count(raw.before_program,e.before)===1&&count(raw.program,e.after)===1,"unique-whole-BATCH-literal");
check(e.before==="BATCH = "+JSON.stringify(old.batch,null,4)+"\n"&&e.after==="BATCH = "+JSON.stringify(I.batch,null,4)+"\n","exact-BATCH-constant");
check(raw.before_program.replace(e.before,e.after)===raw.program,"complete-program-forward");
check(raw.program.replace(e.after,e.before)===raw.before_program,"complete-program-inverse");
const od=completePythonDefinitions(raw.before_program),nd=completePythonDefinitions(raw.program);
check(od.length===15&&nd.length===15&&od.filter(x=>x.indent===0).length===13,"all15-definitions-and13-top-level");
for(let i=0;i<15;i++){const a=od[i],b=nd[i],r=D.complete_functions[i];check(a.name===b.name&&a.kind===b.kind&&a.body===b.body,"whole-function-"+a.name);check(r.name===a.name&&r.whole_equal===true&&eq(r.before,H.identity(a.body))&&eq(r.after,H.identity(b.body)),"function-record-"+a.name);}
const tail=s=>s.slice(s.indexOf("def require("));
check(tail(raw.before_program)===tail(raw.program)&&eq(D.whole_function_tail.before,H.identity(tail(raw.before_program)))&&eq(D.whole_function_tail.after,H.identity(tail(raw.program))),"whole-function-tail");
let next=JSON.parse(raw.before_input);
check(D.complete_input_field_edits.length===6,"five-nonroster-fields-and-complete-roster");
for(const r of D.complete_input_field_edits){check(r.path.length===1&&eq(next[r.path[0]],r.before),"field-forward-"+r.path[0]);next[r.path[0]]=r.after;}
const delta=D.complete_input_roster_edit;
function roster(rows,forward){const m=new Map(rows.map(p=>[p.path,p]));check(m.size===rows.length,"unique-roster");for(const p of (forward?delta.removed:delta.added)){check(eq(m.get(p.path),p),"exact-roster-removal");m.delete(p.path);}for(const p of delta.changed){const a=forward?p.before:p.after,b=forward?p.after:p.before;check(a.path===b.path&&eq(m.get(a.path),a),"exact-same-path-replacement");m.set(b.path,b);}for(const p of(forward?delta.added:delta.removed)){check(!m.has(p.path),"fresh-roster-addition");m.set(p.path,p);}return [...m.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);}
check(eq(roster(old.files,true),next.files),"independent-roster-map-forward");check(enc(next)===raw.input&&eq(next,I),"whole-MI-forward-bytes-and-value");
let inverse=JSON.parse(raw.input);check(eq(roster(inverse.files,false),old.files),"independent-roster-map-inverse");for(const r of [...D.complete_input_field_edits].reverse()){check(eq(inverse[r.path[0]],r.after),"field-inverse-"+r.path[0]);inverse[r.path[0]]=r.before;}
check(enc(inverse)===raw.before_input&&eq(inverse,old),"whole-MI-inverse-bytes-and-value");
check(eq(delta.before_array_identity,H.identity(enc(old.files)))&&eq(delta.after_array_identity,H.identity(enc(I.files))),"complete-roster-identities");
function union(m,b,label){const map=new Map();let n=0;for(const p of [...base.files,...b.files,...Object.values(m.fixed),...Object.values(m.batch),...Object.values(m.final_source),m.original_object_input,m.program]){const q=map.get(p.path);check(!q||eq(q,p),label+"-union#"+n++);map.set(p.path,p);}return [...map.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);}
check(eq(union(old,oldB,"old"),old.files),"original-runtime-union");
check(eq(union(I,B,"new"),I.files),"actual-new-runtime-union");
const om=new Map(old.files.map(p=>[p.path,p])),nm=new Map(I.files.map(p=>[p.path,p])),empty=H.identity("");
let preserved=0;for(const p of old.files)if(nm.has(p.path)&&eq(nm.get(p.path),p))preserved++;
check(preserved===870&&delta.unchanged_count===870,"all-other870-identities");
for(let i=0;i<I.files.length;i++){const p=I.files[i];check(eq(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"])&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256),"typed-pin#"+i);check(!p.path.startsWith("/")&&!p.path.split("/").some(x=>!x||x==="."||x===".."),"relative-pin#"+i);if(p.bytes===0)check(eq(id(p),empty),"exact-empty#"+i);}
const added=I.files.filter(p=>!om.has(p.path)),removed=old.files.filter(p=>!nm.has(p.path)),changed=I.files.filter(p=>om.has(p.path)&&!eq(om.get(p.path),p)).map(p=>({before:om.get(p.path),after:p}));
check(eq(added,delta.added)&&eq(removed,delta.removed)&&eq(changed,delta.changed),"complete-actual-runtime-delta");
const sorted=a=>[...a].sort((x,y)=>x.path<y.path?-1:x.path>y.path?1:0);
check(eq(added,sorted([pin("batch_program"),pin("batch_input"),pin("helper")])),"three-real-new-runtime-inputs");
check(eq(removed,sorted([old.batch.program,old.batch.input]))&&eq(changed,[{before:old.program,after:I.program}]),"two-old-Batch-exits-and-only-M-self-change");
check(I.file_count===I.files.length&&I.python_count===I.files.filter(p=>p.path.endsWith(".py")).length&&I.full_file_bytes===I.files.reduce((s,p)=>s+p.bytes,0),"recomputed-runtime-census");
check(I.file_count===874&&I.python_count===129&&I.full_file_bytes===103205874,"actual874-129-103205874");
check(eq(Object.keys(old),Object.keys(I)),"entire-input-field-set-and-order");
const modified=new Set(["program","batch","files","file_count","python_count","full_file_bytes"]);for(const k of Object.keys(old))if(!modified.has(k))check(eq(old[k],I[k]),"unchanged-whole-field-"+k);
check(D.unchanged_input_fields.length===21,"all21-unchanged-fields");
for(const r of D.unchanged_input_fields)check(eq(r.complete_value_identity,H.identity(enc(I[r.key]))),"whole-field-identity-"+r.key);
check(eq(I.batch,{program:pin("batch_program"),input:pin("batch_input")})&&eq(B.program,pin("batch_program"))&&B.files.some(p=>eq(p,pin("helper"))),"actual-Batch-helper-identity");
check(eq(B.stage_rows,oldB.stage_rows)&&eq(B.base_conv,oldB.base_conv)&&eq(B.original14_limits,oldB.original14_limits)&&B.process_seconds===600,"unchanged-nine-stages-baseConv600");
check(eq(I.final_source,old.final_source)&&eq(I.final_source.program,B.stage_rows[8].program)&&eq(I.final_source.input,B.stage_rows[8].input)&&eq(I.final_source.ready,B.stage_rows[8].ready),"original5012-47bbc-final-SOURCE");
check(Object.keys(I.source82_before).length===82&&Object.keys(I.source82_after).length===82&&Object.keys(I.client14).length===14,"82-82-14-domains");
check(eq(O.source82,I.source82_before)&&eq(O.source_input,I.final_source.input)&&eq(O.source_derivation,I.final_source.derivation)&&eq(O.source_ready,I.final_source.ready)&&eq(O.program,I.fixed.original_object_helper),"original-O-full-authority-domain");
check(eq(O.manifest_runtime,I.manifest_runtime)&&eq(O.original14_limits,I.original14_limits)&&O.qualification_transferred===false,"original-O-limits-manifest-no-transfer");
check(eq(I.original_object_input,pin("object_input"))&&Object.keys(I.original14_limits).length===14&&I.retained_files.length===68&&eq(I.retained_files,old.retained_files),"all-original14-and-retained68");
check(eq(I.final_census,{functions:4397,blocks:44504,instructions:207471,units:64,external_calls:24068}),"unchanged-final4397-census");
const defs=new Map(nd.map(d=>[d.name,d.body])),bd=new Map(completePythonDefinitions(raw.batch_program).map(d=>[d.name,d.body]));
const f=n=>{check(defs.has(n),"definition-"+n);return defs.get(n);},has=(s,t,l)=>check(s.includes(t),l);
const arity=s=>{const m=/^def [A-Za-z_0-9]+\(([\s\S]*?)\):/.exec(s);check(!!m,"complete-signature");return m[1].split(",").map(x=>x.trim()).filter(Boolean).length;};
check(arity(f("bind"))===4&&arity(f("run_source"))===10&&arity(f("read_source"))===10,"4bind-and10run-read-args");
has(f("bind"),"return repository, old_M, old_binding, batch, batch_binding, O, I, custody.files[str(input_path)]","eight-slot-binding");
has(f("bind"),"body = custody.read(path, pin, 64 << 20)","all-runtime-fresh-full-read");
has(f("source_contract"),'fixed("input"), fixed("derivation"), fixed("ready")',"complete-final-authority-read");
has(f("source_contract"),"exactly one complete builder substitution75f-to05c","builder-only-observing-copy");
has(f("parent_source"),"original = Q.source_state(*old[:13], parent_output, *old[13:])","original-full-Q-source-state");
has(f("parent_source"),'batch_read["independent_batch_report_recomputed"] is True',"SAVED-cannot-substitute-independent-STOPPED");
has(f("parent_source"),"final_read = batch.checked_read(batch_binding, parent_output,","complete-final-index8-reader");
has(f("parent_source"),'report_raw == batch_binding[1].encode(result["report"]["value"])',"entire-additive-Batch-policy-byte-comparison");
has(f("parent_source"),'P.same(P.decode(report_raw), result["report"]["value"])',"entire-additive-Batch-policy-value-comparison");
check(count(f("calculate"),"A.check_sources(")===2,"two-complete-physical-SOURCE-checks");
has(f("calculate"),"O.admit_original_object_domain(","full-original-object-admission");
check(count(f("run_source"),"old_M.before_cold(Q, parent_output)")===3,"three-original-before-cold-checks");
check(f("run_source").indexOf("parent_source(")<f("run_source").indexOf("output.mkdir("),"full-parent-before-observing-output");
has(f("run_source"),"P.put(output / REPORT, P.encode(value))","complete-SOURCE-ADMISSION-saved");
has(f("run_source"),"result = read_source(repository, old_M, old_binding, batch, batch_binding,","independent-M-read-before-return");
has(f("read_source"),"P.same(value, complete) and saved == P.encode(complete)","entire-M-independent-byte-and-value-gate");
check(bd.has("parse_reuse_policy")&&bd.get("assemble_value").includes("unit_parse_reuse=parse_reuse_policy()")&&bd.get("deadline").includes("@contextlib.contextmanager"),"actual-Batch-disclosure-and-deadline-context");
return {schema:"heptatorch.main64-parse-reuse.materializer-binding.author-review.v1",status:"PASS_COMPLETE_SMALL_MATERIALIZER_BINDING_SOURCE_REVIEW",authorship:"Author review of the actual M successor, not an independent peer.",execution:{program:pin("program"),input:pin("input"),derivation:pin("derivation"),batch:pin("batch_program"),batch_input:pin("batch_input"),helper:pin("helper")},whole_inputs:whole,census:{whole_paths:whole.length,whole_bytes:whole.reduce((s,r)=>s+r.pin.bytes,0),runtime_files:I.file_count,runtime_python:I.python_count,runtime_declared_bytes:I.full_file_bytes,all_runtime_bodies_read:false},complete_delta:{program_literals:1,input_nonroster_fields:5,added,removed,changed,other_existing_pins_preserved:870,whole_program_and_input_inverse:true},complete_unchanged_functions:D.complete_functions,interfaces:D.interfaces,unchanged_authorities:{final_source:I.final_source,object_input:I.original_object_input,source_census:I.final_census,source82_before_and_after_counts:[82,82],client_count:14,original14_limits:I.original14_limits,retained_count:68,compiler:I.compiler,linker:I.linker},object_domain:{...D.preserved.original_object_domain_counts,new_object_bytes_or_image_size_inferred:false,new_native_object_execution:false},gates:{full_original_Q_and_M_source_state:true,full_parent_reader_and_two_physical_SOURCE_checks:true,all_original_object_gates:true,first_cold_complete_admission_and_independent_read:true,original_SAVED_STOPPED_distinction:true,additive_Batch_policy_whole_value_preserved:true,original600_seconds_and16_outer_phases_and_roles_unchanged_by_this_component:true},pending:{actual_CPython_execution:true,actual_materialization:true,actual600_fit:true,actual_heap_measurement:true,downstream_Q_outer_workflow_binding:true,root_fresh_publication_lease:true},operations:{new_cases:false,new_protocol_or_memory_population:false,large_SOURCE_or_closed_entries_replayed:false,Actions_logs_artifacts_accessed:false,refs_written:false,qualification_transferred:false},check_count:checks.length,checks};

})