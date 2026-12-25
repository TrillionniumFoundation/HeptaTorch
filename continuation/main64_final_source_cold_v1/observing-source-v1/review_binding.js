return async function reviewFinalMaterializerBinding(IO,H,config){
  const checks=[],whole=[],raws={};
  function need(v,m){if(!v)throw Error("final M binding: "+m);checks.push(m);}
  function canon(v){if(Array.isArray(v))return v.map(canon);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])]));return v;}
  function same(a,b,m){need(JSON.stringify(canon(a))===JSON.stringify(canon(b)),m);}
  function ident(raw,pin,label){const got=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])same(got[k],pin[k],label+" "+k);}
  function defs(raw){const l=raw.split("\n"),out={};for(let i=0;i<l.length;i++){const m=/^def (\w+)\(/.exec(l[i]);if(!m)continue;let j=i+1;while(j<l.length&&(!l[j]||/^\s/.test(l[j])))j++;out[m[1]]=l.slice(i,j).join("\n").replace(/\n+$/,"")+"\n";i=j-1;}return out;}
  function count(s,x){return s.split(x).length-1;}
  const draw=await IO.read(config.derivation);ident(draw,config.derivation,"complete binding derivation");
  const D=JSON.parse(draw);whole.push({role:"binding_derivation",...config.derivation});
  const fixed={
    before_program:D.before_program,before_input:D.before_input,program:D.program,input:D.input,
    old_M:D.known.original_materializer,
    batch_program:D.batch.program,batch_input:D.batch.input,
    final_program:D.final_source.program,final_input:D.final_source.input,final_derivation:D.final_source.derivation,final_ready:D.final_source.ready,
    object_program:D.known.original_object_helper,object_ready:D.known.original_object_helper_ready,
    object_input:D.original_object_input,...D.source_evidence
  };
  const entries=Object.entries(fixed);
  const out=await Promise.allSettled(entries.map(async([role,pin])=>({role,pin,raw:await IO.read(pin)})));
  for(let i=0;i<out.length;i++){need(out[i].status==="fulfilled","complete small original "+entries[i][0]);const r=out[i].value;ident(r.raw,r.pin,r.role);raws[r.role]=r.raw;whole.push({role:r.role,...r.pin});}
  const I=JSON.parse(raws.input),old=JSON.parse(raws.before_input),BI=JSON.parse(raws.batch_input),
    FI=JSON.parse(raws.final_input),FD=JSON.parse(raws.final_derivation),FR=JSON.parse(raws.final_ready),
    OI=JSON.parse(raws.object_input),MF=JSON.parse(raws.final_manifest),QI=JSON.parse(raws.original_Q_input);
  const p=raws.program,before=raws.before_program;
  let forward=before;
  same(D.complete_program_literals.length,4,"three binding literals and whole doc");
  for(const e of D.complete_program_literals){same(count(forward,e.before),1,"unique whole forward "+e.label);forward=forward.replace(e.before,e.after);}
  same(forward,p,"entire bound program raw forward");
  let reverse=p;for(const e of [...D.complete_program_literals].reverse()){same(count(reverse,e.after),1,"unique whole inverse "+e.label);reverse=reverse.replace(e.after,e.before);}
  same(reverse,before,"entire bound program raw inverse");
  const d0=defs(before),d1=defs(p);
  same(Object.keys(d0),Object.keys(d1),"complete top-level definition roster");
  same(Object.keys(d1).length,13,"all13 original M definitions");
  for(const row of D.unchanged_complete_functions){same(d0[row.name],d1[row.name],"complete unchanged M body "+row.name);ident(d1[row.name],row,"body "+row.name);}
  function lit(name,next){const start=p.indexOf("\n"+name+" = ");need(start>=0,"global "+name);const body=p.slice(start+name.length+4,p.indexOf(next,start));return JSON.parse(body.trim());}
  same(lit("KNOWN","\nBATCH = "),I.fixed,"exact KNOWN complete roles");
  same(lit("BATCH","\nFINAL_SOURCE = "),I.batch,"exact real batch roles");
  same(lit("FINAL_SOURCE","\nORIGINAL_OBJECT_INPUT = "),I.final_source,"exact real final four authorities");
  same(lit("ORIGINAL_OBJECT_INPUT","\ndef require("),I.original_object_input,"exact real closed-round O input");
  const requiredKeys=/require\(set\(I\) == \{([\s\S]*?)\},\n\s*"exact complete final M input fields"\)/.exec(p);
  need(!!requiredKeys,"actual complete I exact-key gate");
  same(Object.keys(I).sort(),[...requiredKeys[1].matchAll(/"([^"]+)"/g)].map(m=>m[1]).sort(),"every actual I field matches unchanged Python gate");
  same(I.program,D.program,"actual executing M pin");
  same(I.schema,"heptatorch.main64-final-observing-source.input.v1","exact M schema");
  same(I.profile,"main64-final-observing-source-v1","same M profile");
  same(I.source_profile,FI.profile,"actual final SOURCE profile");
  same(I.build_driver_variant,"main64-object-layout-observation-v1","original observer variant");
  same(I.fixed,D.known,"all original known pins");
  same(I.batch,D.batch,"new batch role equality");
  same(I.final_source,D.final_source,"final role equality");
  same(I.original_object_input,D.original_object_input,"new O input equality");
  const expected={};
  function add(pin){same(Object.keys(pin).sort(),["path","blob_sha","bytes","sha256"].sort(),"exact four-pin runtime item "+pin.path);need(Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&/^[0-9a-f]{64}$/.test(pin.sha256),"typed full runtime identity "+pin.path);need(pin.bytes<=64<<20,"declared file within unchanged M64MiB read cap "+pin.path);if(expected[pin.path])same(pin,expected[pin.path],"one whole identity per union path "+pin.path);expected[pin.path]=pin;}
  for(const pin of [...old.files,...BI.files,...Object.values(I.fixed),...Object.values(I.batch),...Object.values(I.final_source),I.original_object_input,I.program])add(pin);
  const files=Object.keys(expected).sort().map(k=>expected[k]);
  same(I.files,files,"complete845 runtime union descriptor equality");
  same(I.file_count,files.length,"actual union count");
  same(I.python_count,files.filter(x=>x.path.endsWith(".py")).length,"actual Python path census");
  same(I.full_file_bytes,files.reduce((n,x)=>n+x.bytes,0),"actual whole descriptor bytes total");
  same([I.file_count,I.python_count,I.full_file_bytes],[845,118,98179141],"frozen bound union census");
  for(const pin of old.files)same(expected[pin.path],pin,"all original420 file pins retained "+pin.path);
  for(const pin of BI.files)same(expected[pin.path],pin,"all batch818 file pins retained "+pin.path);
  need(!Object.hasOwn(expected,D.input.path),"input does not contain its own hash");
  for(const r of ["program","input","ready"])same(BI.stage_rows[7][r],I.final_source[r],"actual batch final stage role "+r);
  same(BI.stage_rows[7].profile,I.source_profile,"actual batch final stage profile");
  same(BI.stage_rows.map(r=>r.name),["remaining","parameters","pool","dropout","gather","pure-shrink","batchnorm","closed-round"],"exact eight original stage order");
  same(BI.process_seconds,600,"original batch600 cap");
  same(BI.program,I.batch.program,"batch input binds actual program");
  same(FI.program,I.final_source.program,"final I program");
  same(FI.derivation,I.final_source.derivation,"final I derivation");
  same(FD.program,I.final_source.program,"final D program");
  same(FR.program,I.final_source.program,"final READY program");
  same(FR.input,I.final_source.input,"final READY input");
  same(FR.derivation,I.final_source.derivation,"final READY D");
  same(I.source82_before,FI.source82,"entire final82 before map");
  same(I.source82_before,FD.source82_after,"entire final82 D map");
  same(I.source82_before,FR.source_outputs.source82,"entire final82 READY map");
  const builder="tools/current_runtime/build.py";
  const beforeMap=I.source82_before,afterMap=I.source82_after;
  same(Object.keys(beforeMap).sort(),Object.keys(afterMap).sort(),"same complete82 paths");
  same(Object.keys(beforeMap).length,82,"full82 before-map");
  same(Object.keys(beforeMap).filter(k=>JSON.stringify(canon(beforeMap[k]))!==JSON.stringify(canon(afterMap[k]))),[builder],"exact one builder change");
  same(beforeMap[builder],H.identity(raws.builder_before),"actual full builder75f preimage");
  same(afterMap[builder],H.identity(raws.builder_after),"actual full observing05c replacement");
  for(const k of Object.keys(beforeMap))if(k!==builder)same(beforeMap[k],afterMap[k],"complete nonbuilder descriptor preserved "+k);
  same(I.client14,FI.client14,"complete final14 clients");
  same(I.client14,old.client14,"complete original Conv merged14 clients");
  same(I.client14,FR.source_outputs.client14,"complete final READY14 clients");
  same(Object.keys(I.client14).length,14,"all14 original client paths");
  for(const map of [beforeMap,afterMap,I.client14])for(const [name,pin]of Object.entries(map))same(Object.keys(pin).sort(),["blob_sha","bytes","sha256"].sort(),"complete source/client3ID "+name);
  same(I.source_runtime,FI.source_runtime,"final aggregate input");
  same(I.source_runtime,FD.after_runtime,"final aggregate derivation");
  same(I.source_runtime,FR.after_runtime,"final aggregate READY");
  same(I.source_runtime,beforeMap["tools/current_runtime/source/runtime.hepta"],"complete before runtime descriptor");
  same(I.source_runtime,afterMap["tools/current_runtime/source/runtime.hepta"],"complete observing runtime descriptor");
  same(I.manifest_runtime,MF.runtime,"whole actual manifest runtime record");
  same(H.identity(raws.final_manifest),beforeMap["tools/current_runtime/source/manifest.json"],"whole final manifest3ID");
  const census={};
  for(const name of ["functions","blocks","instructions","units","external_calls"]){same(I.final_census_paths[name],["after_counts",name],"actual census path "+name);let value=FD;for(const key of I.final_census_paths[name]){need(value&&typeof value==="object"&&!Array.isArray(value)&&Object.hasOwn(value,key),"actual dictionary path "+name);value=value[key];}need(Number.isSafeInteger(value)&&value>0,"actual positive census "+name);census[name]=value;}
  same(census,I.final_census,"whole five-census exact");
  same(census,FI.source_counts,"final input five counts");
  same(census,FR.after_counts,"final READY five counts");
  same(census,{functions:4396,blocks:44739,instructions:208818,units:64,external_calls:24218},"actual final fixed census");
  same(OI.program,I.fixed.original_object_helper,"unchanged actual O helper");
  same(OI.source_input,I.final_source.input,"O actual closed-round input");
  same(OI.source_derivation,I.final_source.derivation,"O actual closed-round D");
  same(OI.source_ready,I.final_source.ready,"O actual closed-round READY");
  same(OI.source82,beforeMap,"O real closed-round whole82 authority");
  same(OI.manifest_runtime,I.manifest_runtime,"O manifest record");
  same(OI.original14_limits,I.original14_limits,"O original14 limits");
  same(OI.qualification_transferred,false,"O no qualification");
  same(expected[OI.original_contract.path],OI.original_contract,"original C runtime dependency retained");
  for(const [key,qkey]of [["original14_limits","limits"],["compiler","compiler"],["linker","linker"],["retained_files","retained_files"],["retained_commit","retained_commit"],["retained_tree","retained_tree"]]){same(I[key],old[key],"old M whole original field "+key);same(I[key],QI[qkey],"actual original Q whole field "+key);}
  same(I.retained_files.length,68,"original68 retained");
  same(Object.keys(I.original14_limits).length,14,"all14 limits");
  same(I.qualification,{actual_CPython_execution:false,actual_materialization:false,actual_cold_build:false,actual_native_execution:false,numerical_qualification:false,compatibility_qualification:false,qualification_transferred:false},"original unqualified input gate");
  const inputDer=D.input_derivation;
  function apply(value,reverse){const x=JSON.parse(JSON.stringify(value));for(const op of reverse?[...inputDer.complete_field_operations].reverse():inputDer.complete_field_operations){const present=reverse?op.after_present:op.before_present;need(Object.hasOwn(x,op.key)===present,"full input field presence "+op.key);if(present)same(x[op.key],reverse?op.after:op.before,"full input field preimage "+op.key);if(reverse?op.before_present:op.after_present)x[op.key]=reverse?op.before:op.after;else delete x[op.key];}return Object.fromEntries((reverse?inputDer.before_key_order:inputDer.after_key_order).map(k=>[k,x[k]]));}
  same(JSON.stringify(apply(old,false),null,2)+"\n",raws.input,"entire input forward exact raw");
  same(JSON.stringify(apply(I,true),null,2)+"\n",raws.before_input,"entire input inverse exact raw");
  same(inputDer.complete_field_operations.length,18,"exact eighteen input field operations");
  need(raws.batch_program.includes("@contextlib.contextmanager\ndef deadline():"),"actual batch deadline decorated");
  const bd=defs(raws.batch_program);
  need(bd.read_source.includes("independent_batch_report_recomputed=True"),"actual independent batch read true");
  need(bd.run_source.includes("independent_batch_report_recomputed=False"),"batch run alone not independent read");
  need(d1.parent_source.includes("batch.read_source(batch_binding, parent_output,"),"M calls actual independent batch read");
  need(d1.parent_source.includes('batch_read["independent_batch_report_recomputed"] is True'),"M requires true independent batch report");
  need(d1.parent_source.includes('parent_output / "source-cascade", 7)'),"M final original checked_read7");
  need(d1.calculate.includes('O.admit_original_object_domain('),"actual O admission retained");
  need(d1.calculate.includes("original_root"),"actual O original physical root retained");
  same(count(d1.calculate,"A.check_sources("),2,"both physical original SOURCE gates retained");
  need(d1.calculate.includes("O.derive_domain("),"independent observing domain recomputation");
  need(d1.run_source.includes("P.put(output / REPORT, P.encode(value))"),"initial admission still original P.put");
  need(raws.original_utility.includes("def read(self, path, expected=None, limit=32 << 20):"),"original utility default32MiB cap");
  need(raws.original_utility.includes('check.read(path, identity(raw))'),"original P.put implicit32MiB readback");
  need(d1.read_source.includes("limit=64 << 20"),"unchanged subsequent explicit64 read");
  for(const fn of ["calculate","read_source"])need(!d1[fn].includes("before_cold("),"later "+fn+" remains legal aftercold");
  need(d1.run_source.includes("old_M.before_cold(Q, parent_output)"),"original first-cold absence guard retained");
  return {
    schema:"heptatorch.final-observing-source.bound-interface-review.v1",
    status:"PASS_COMPLETE_SMALL_AUTHORITY_BINDING",
    program:D.program,input:D.input,derivation:config.derivation,
    checks:checks.length,whole_count:whole.length,whole_bytes:whole.reduce((n,r)=>n+r.bytes,0),whole,
    complete_program_literals:4,unchanged_M_functions:13,complete_input_field_operations:18,
    declared_runtime:{file_count:I.file_count,python_count:I.python_count,full_file_bytes:I.full_file_bytes,all_old420_preserved:true,all_batch818_preserved:true,all845_bodies_read:false},
    final_census:census,source82_change:[builder],nonbuilder81_equal_descriptors:true,all64_manifest_units_equal_descriptors:true,client14_equal_descriptors:true,
    retained68_equal:true,original14_limits:I.original14_limits,
    initial_admission_writeback_effective_bytes:32<<20,
    source_pipeline_or_materializer_executed:false,actual_admission_size:null,actual_cold_build:false,native_executed:false,qualification_transferred:false,
    author_scope:"Author binding of the original M draft to real small authorities. Whole selected metadata and code only, not the845-file runtime closure or physical SOURCE admission."
  };
};
