function reviewMain3777PortableSource(input,identity){
 const checks=[],need=(v,m,d)=>{if(!v)throw Error(m);checks.push({label:m,pass:true,...(d===undefined?{}:{detail:d})});},
 canon=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canon).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}",
 eq=(a,b)=>canon(a)===canon(b),pin=x=>({bytes:x.bytes,sha256:x.sha256});
 for(const[k,p]of Object.entries(input.pins))need(eq(identity(input.raw[k]),pin(p)),"whole fixed input "+k);
 const raw=input.raw,P=JSON.parse(raw.plan),F=JSON.parse(raw.facts),L=JSON.parse(raw.lock),I=JSON.parse(raw.index),
 R=JSON.parse(raw.roster),N=JSON.parse(raw.original_controller),S=JSON.parse(raw.original_source_packet),
 A=JSON.parse(raw.adapter_derivation),D=JSON.parse(raw.prepare_derivation),DI=JSON.parse(raw.prepare_inputs);
 const a=new Function("return ("+raw.adapter_generator+");")()({complete_files:N.complete_files,complete_plan_raw:raw.plan},identity);
 need(eq(a,A)&&a.complete_files["partition.py"]===raw.partition&&a.complete_files["build_portable.py"]===raw.builder,"entire portable derivation replay with all inverses");
 const d=new Function("return ("+raw.prepare_generator+");")()(DI,identity);
 need(eq(d,D)&&d.complete_candidate===raw.prepare&&d.complete_edits.length===37,"complete preparation derivation and37 coordinate inverses");
 need(eq(L,DI.lock)&&eq(identity(raw.lock),pin(DI.lock_pin)),"whole preparation lock admitted by actual generator");
 need(eq(I,S.complete_source_index)&&eq(P.source,I.source)&&eq(F.source,I.source),"complete published current source identity");
 need(P.units_planned===63&&P.complete_function_count===3777&&P.total_native_defined_functions===3805&&P.global_exports===3788
 &&P.complete_import_declarations_checked===5513,"complete actual source/definition/export/import counts");
 need(eq(P.complete_grouping.complete_config,JSON.parse(raw.config))&&eq(P.unchanged_original_builder_limits,N.complete_draft_contract.source_partition_limits)
 &&eq(L.original_builder_limits,P.unchanged_original_builder_limits)&&eq(L.original_packing_limits,{functions:65,instructions:3600,blocks:1000}),"all original hard and packing limits unchanged");
 need(raw.partition.includes("external_calls < 32768")&&P.source_call_prediction.external_calls===38026
 &&P.source_call_prediction.original_global_prediction_accepted===false,"strict old global prediction remains false");
 need(P.native_linker_requirement.qualification==="HOLD"&&P.native_linker_requirement.actual_binary_identity===null
 &&P.native_linker_requirement.actual_full_native_receipt_required===true,"no unreceived native image/qualification");
 need(eq(L.native_linker_requirement,P.native_linker_requirement),"source-time pending linker record retained in original emission");
 const oldBuilder=N.complete_files.find(x=>x.path.endsWith("/build_portable.py")).content;
 need(raw.builder.replace("09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19","eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e")===oldBuilder,"every other original builder byte unchanged");
 const locals={"partition.py":"partition","build_portable.py":"builder","complete-plan.json":"plan","facts.json":"facts","packing-config.json":"config","source-index.json":"index"};
 for(const[n,k]of Object.entries(locals))need(eq(identity(raw[k]),L.current_files[L.namespace+"/"+n]),"whole current source file "+n);
 for(const row of S.production_roster)need(eq(L.core_component_files[row.path],pin(row)),"complete original component "+row.path);
 for(const[name,path]of Object.entries(L.basis_checker_paths))need(eq(identity(N.complete_original_checkers[name]),L.core_component_files[path]),"whole original checker "+name);
 for(const role of ["main","donor"]){
  const actual=JSON.parse(raw[role+"_index"]),s=L.parents[role],declared=S.external_source_parents[role];
  need(eq(identity(raw[role+"_index"]),pin(s.index))&&actual.schema===s.schema&&eq(actual.source,s.source)
   &&actual.functions===s.functions&&actual.parts.length===4&&eq(s.source,declared.source),"entire exact parent index "+role);
  let offset=0;for(let i=0;i<4;i++){const r=actual.parts[i],v=s.parts[i],o=declared.parts[i];
   need(v.ordinal===i&&r[s.ordinal_key]===i&&v.offset===offset&&r.offset===offset&&v.blob===r[s.blob_key]
    &&v.blob===o.blob&&eq(pin(v),pin(r))&&eq(pin(v),pin(o))&&(!r.path||r.path===v.path),"full source parent interval "+role+"/"+i);
   offset+=v.bytes;
  }need(offset===s.source.bytes,"whole source parent coverage "+role);
 }
 let covered=0;for(let i=0;i<I.parts.length;i++){const a=I.parts[i],b=L.source_parts.parts[i];
 need(a.ordinal===i&&b.ordinal===i&&a.offset===covered&&b.offset===covered&&a.blob===b.blob&&eq(pin(a),pin(b)),"entire candidate part "+i);covered+=b.bytes;}
 need(covered===I.source.bytes&&I.parts.length===5&&eq(L.source_parts.source,I.source),"all five exact candidate parts");
 need(eq(F.aggregate,{functions:3777,blocks:40065,instructions:171456})&&F.core.length===3777,"complete body facts counts");
 const facts=new Map(F.core.map(x=>[x.name,x])),groups=P.complete_grouping.complete_groups,seen=new Set(),provider=new Map(F.core.map(x=>[x.name,x.ABI]));
 for(const s of F.support)for(const n of s.exports){const f=s.definitions.find(x=>x.name===n);if(!f||provider.has(n))throw Error("support provider collision");provider.set(n,f.ABI);}
 const owner=F.support.find(x=>x.name==="owners");
 need(eq(owner.source,L.Owner_source)&&L.Owner_source.bytes===26483&&Object.keys(owner.imports).length===21&&owner.exports.join(",")==="step,close"
 &&owner.imports.retainedfreed57_v1_prepare&&owner.imports.saved6prefix_v1_prepare,"exact26483 Owner and all21 imports");
 for(const s of F.support)for(const[n,abi]of Object.entries(s.imports))need(eq(provider.get(n),abi),"complete support ABI "+s.name+"/"+n);
 need(groups.length===61&&R.units.length===63&&P.unit_roster.length===63,"whole actual63 module population");
 let defs=0,calls=0,cross=0,imports=0;const unit_checks=[];
 for(let i=0;i<P.unit_roster.length;i++){
  const u=P.unit_roster[i],r=R.units[i],s=F.support.find(x=>x.name===u.name),names=s?s.complete_defined_function_order:groups[i-1],fs=s?s.definitions:names.map(n=>facts.get(n));
  if(!s)for(const n of names){if(seen.has(n)||!facts.has(n))throw Error("duplicate/unknown complete body");seen.add(n);}
  const defined=new Set(names),external=new Map();let uc=0,ue=0;
  for(const f of fs)for(const[t,n]of f.calls){uc+=n;if(!defined.has(t)){ue+=n;external.set(t,provider.get(t));}}
  const im=Object.fromEntries([...external].sort(([a],[b])=>a<b?-1:a>b?1:0));
  const b=fs.reduce((n,x)=>n+x.blocks,0),ins=fs.reduce((n,x)=>n+x.instructions,0);
  need(eq(names,u.complete_defined_function_order)&&u.functions===fs.length&&u.blocks===b&&u.instructions===ins
   &&eq(im,u.imports)&&Object.values(im).every(x=>Array.isArray(x)),"complete fact-derived unit order/ABI/cost "+u.name);
  need(u.signatures===fs.length+Object.keys(im).length&&u.signatures<=256&&u.source.bytes<=1048576
   &&(s||(fs.length<=65&&b<=1000&&ins<=3600)),"original per-unit limits "+u.name);
  need(r.ordinal===i&&r.name===u.name&&r.path===u.path&&eq(pin(r),u.source)&&r.whole_readback===true
   &&eq(L.current_files[L.namespace+"/"+u.path],u.source),"whole actual emitted unit pin "+u.name);
  need(eq(P.source_call_prediction.per_unit[i],{name:u.name,source:u.source,call_sites:uc,module_local_call_sites:uc-ue,external_call_sites:ue}),"full original source call multiplicities "+u.name);
  defs+=fs.length;calls+=uc;cross+=ue;imports+=Object.keys(im).length;
  unit_checks.push({name:u.name,source:u.source,definitions:fs.length,blocks:b,instructions:ins,signatures:u.signatures,calls:uc,external_calls:ue});
 }
 need(seen.size===3777&&defs===3805&&calls===42250&&cross===38026&&imports===5513&&provider.size===3788,"complete63 modules reconcile with whole source facts");
 const required=['composer.compose(parent_main.decode("ascii"), parent_donor.decode("ascii"))','source == published','need(ssa.LIMIT == 2047','structure.check_function(name, body)','calls.check_calls(text, text)','rebuilt == facts','inputs.finish()','composer.write_report(output / "composition.json", composition)','composer.write_report(output / "source-admission.json", report)','parser.add_argument("--producer-root"','parser.add_argument("--output"'];
 for(const item of required)need(raw.prepare.includes(item),"complete source admission interface "+item);
 need(raw.partition.includes('build.check_sources(manifest, out, build.read_file)')&&raw.partition.includes('parser.add_argument("--runtime"'),"original partition CLI and independent check_sources kept");
 need(Object.keys(L.current_files).length===69&&Object.keys(L.core_component_files).length===12,"all locked local/original populations");
 return {schema:"heptatorch.main3777.portable-source-package-review.v1",status:"PASS_SOURCE_ADAPTERS_AND_EMITTED_PLAN_BINDING_ONLY",checks:checks.length,complete_checks:checks,
 source:I.source,Owner:L.Owner_source,units:63,complete_unit_fact_checks:unit_checks,actual_emission_receipt:identity(raw.emission_receipt),
 complete_inputs:Object.fromEntries(Object.entries(raw).map(([k,v])=>[k,identity(v)])),
 source_functions:3777,defined_functions:3805,exports:3788,imports:5513,source_calls:42250,external_calls:38026,
 original_global_prediction_accepted:false,all_original_limits_preserved:true,compiler_linker_children_if_double_cold:128,
 Python_executed:false,HIA_VM_executed:false,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD",
 scope:"Complete source generators/inverses and input/interface admission, already-frozen whole source facts and emitted metadata; does not rerun the aggregate parser, module emitter, Python or native tools."};
}