function reviewWide840SemanticSourceInput(input,U,P,T){
"use strict";
const need=T.need,same=(a,b,m)=>need(P.valueEqual(a,b),m),identity=(raw)=>U.identity(raw),C=P.parse(input.complete_application_contract,"whole original application contract").value,G=P.parse(input.complete_native_contract,"whole original native contract").value;
need(input.schema==="heptatorch.main3870.original840.complete-semantic-source-inputs.v1"&&input.source_commit==="c6da90ef5a264c324a63b80be136e3e5e0e9a58c"&&input.repository==="TrillionniumFoundation/HeptaTorch","fixed complete semantic source lineage");
same(C.source,G.candidate,"entire current source in both original contracts");same(C.Owner_source,G.Owner_source,"same independent original Owner");same(identity(input.complete_native_contract),C.native_producer.contract,"whole original native contract pin");
need(C.execution_enabled===true&&G.native_execution_enabled===true&&G.functions===3870&&G.units===63&&G.Owner_imports===21,"original activated independent3870 source profile");
same(C.comparison,{f32_tolerance:0,f64_tolerance:0,policy:"exact_complete_finite_words_and_all_public_metadata",signed_zero_exact:true},"complete original exact comparison semantics");
same(Object.keys(input.complete_application_sources).sort(),Object.keys(C.local_inputs).sort(),"all35 original source inputs");
const sources={};for(const [name,want]of Object.entries(C.local_inputs)){const r=input.complete_application_sources[name];need(r.path===C.namespace+"/"+name&&typeof r.raw==="string","exact fixed source path");same(identity(r.raw),want,"whole actual original source "+name);same(r.identity,want,"complete source locator pin");sources[name]=r.raw;}
need(Object.keys(sources).length===35,"entire original source population");
for(const[name,r]of Object.entries(input.complete_native_sources)){need(r.path===G.namespace+"/"+name,"whole original native source path");same(identity(r.raw),G.local_inputs[name],"whole original native source body");same(r.identity,G.local_inputs[name],"whole original native source identity");}
for(const[path,r]of Object.entries(input.complete_original_baseline_sources)){need(r.path===path,"full original baseline path");same(identity(r.raw),G.base_inputs[path],"complete original baseline predicate source");same(r.identity,G.base_inputs[path],"complete baseline identity");}
const prov=P.parse(sources["source-provenance.json"],"complete original source provenance").value,gen=prov.profile_generation;
same(gen.source,C.source,"original complete generation source");need(gen.Python_executed===false&&gen.native_executed===false&&gen.Torch_executed===false,"original derivation never substitutes execution evidence");
for(const[name,text]of Object.entries(gen.files))need(sources[name]===text,"every full original generated profile file");
function coordinates(text,offsets,before,after){let at=0,out="";for(const start of offsets){need(Number.isSafeInteger(start)&&start>=at&&text.slice(start,start+before.length)===before,"complete exact original edit coordinate");out+=text.slice(at,start)+after;at=start+before.length;}return out+text.slice(at);}
const inverseRows=[];for(const row of gen.complete_derivations){
 let current=row.complete_original;same(identity(current),row.original,"whole original derivation parent");
 for(const e of row.edits){
  same(identity(current),e.before_source,"whole original edit input");need(e.before.length>0&&current.split(e.before).length-1===e.count&&e.count===e.before_offsets.length,"all original edit occurrences");
  const next=current.split(e.before).join(e.after);need(next===coordinates(current,e.before_offsets,e.before,e.after),"whole original positive and coordinate derivation");same(identity(next),e.after_source,"whole original edit result");
  need(next.split(e.after).join(e.before)===current&&coordinates(next,e.after_offsets,e.after,e.before)===current,"complete original global and coordinate inverses");current=next;
 }
 need(current===row.complete_current,"full original generated body");same(identity(current),row.current,"whole original generation identity");
 const paths=row.path==="shared/native.py"?["public48/native.py","wide8/native.py"]:[row.path];need(paths.every(p=>sources[p]===current),"full actual derived module");
 inverseRows.push({path:row.path,before:row.original,after:row.current,edits:row.edits.length,global_inverse:true,coordinate_inverse:true});
}
same(sources["basis-resource.py"],prov.complete_original_resource,"whole original resource module unchanged");same(sources["basis-supervisor.py"],prov.complete_original_supervisor,"whole original PID/EOF supervisor unchanged");
const w=prov.resource_wrapper_derivation;need(w.after===sources["observe_resource.py"],"entire original wrapper derivation");
for(const e of w.edits)need(w.before.split(e.before).length===2&&w.before.replace(e.before,e.after)===w.after&&w.after.replace(e.after,e.before)===w.before,"complete original wrapper and inverse");
same(C.public_fields,T.FIELDS,"all twelve public fields in original order");same(C.archived_reference_fields.slice().sort(),T.FULL.slice().sort(),"all fourteen archived field names; original archived order retained");
const plans={},census={};
for(const profile of ["public48","wide8"]){
 const p=C.profiles[profile],raw=sources[profile+"/cases.json"],v=P.parse(raw,"full original "+profile+" plan").value;plans[profile]=v;
 need(raw===prov.profile_input.profiles[profile].cases,"whole original case JSON unchanged");same(identity(raw),p.cases,"whole original case identity");
 need(v.expected_case_count===v.cases.length&&v.cases.length===p.case_count&&v.expected_cycle_count===p.cycle_count&&v.expected_snapshot_count===p.snapshot_count,"original complete profile populations");
 same(v.comparison,C.comparison,"complete original no-tolerance policy");same(v.native_tensor_fields,T.FIELDS,"original native field list");same(v.original_tensor_fields,C.archived_reference_fields,"full archived reference field list");
 const rows=v.cases.map((s,i)=>({index:i,name:s.name,...T.planCensus(s)}));
 const total={cases:rows.length,cycles:v.cases.reduce((z,r)=>z+r.cycles.length,0),snapshots:rows.reduce((z,r)=>z+r.snapshots,0),frames:rows.reduce((z,r)=>z+r.frames,0)};
 same(total,{cases:p.case_count,cycles:p.cycle_count,snapshots:p.snapshot_count,frames:p.frame_count},"independent all-case public command census");census[profile]={total,complete_cases:rows};
 const lock=P.parse(sources[profile+"/source-lock.json"],"whole original source lock").value;
 same(lock.source,C.source,"same whole profile source");need(lock.profile===profile&&lock.actual_current_image===null&&lock.reference_fields_archived===14&&lock.public_fields_compared===12,"historical lock cannot pin or qualify a new image");
 same(lock.files.map(r=>r.path).sort(),["cases.json","native.py","public_wire.py","reader.py","compare_component.py"].sort(),"all five original profile inputs");for(const row of lock.files)same(identity(sources[profile+"/"+row.path]),{bytes:row.bytes,sha256:row.sha256},"complete original source lock body");
}
need(sources["public48/reader.py"].split("HTOPT066").join("HTOPT065")===sources["wide8/reader.py"],"complete readers differ only by actual protocol magic");
need(sources["public48/public_wire.py"].split("HTOPT066").join("HTOPT065")===sources["wide8/public_wire.py"],"complete wire sources differ only by actual protocol magic");
need(sources["public48/native.py"]===sources["wide8/native.py"],"whole original observer shared unchanged across profiles");
const option=P.parse(sources["boundaries/option-fixture.json"],"complete original426 option fixtures").value;
need(option.cases.length===426&&option.cases.filter(x=>x.function==="adam_scalar64_option_valid").length===280&&option.cases.filter(x=>x.function==="adam_scalar64_defaults_valid").length===146,"all426 option/default source fixtures retained separately");
const differences=P.parse(sources["boundaries/four-platform-ULP-differences.json"],"all four original power differences").value;
same(differences.map(x=>x.index),[687,1042,1390,2551],"all original four difference indices");for(const d of differences){const x=T.integer(d.result_word)-T.integer(d.platform_pow_word);need(x===1n||x===-1n,"complete actual one-ULP historical difference preserved");}
return {schema:"heptatorch.main3870.original840.complete-semantic-source-review.v1",status:"PASS_COMPLETE_FIXED_SOURCE_BINDINGS_AND_PUBLIC_PLAN_CENSUS_ONLY",repository:input.repository,source_commit:input.source_commit,source:C.source,Owner_source:C.Owner_source,application_contract:identity(input.complete_application_contract),native_contract:identity(input.complete_native_contract),complete_application_sources:Object.fromEntries(Object.entries(sources).map(([p,r])=>[p,identity(r)])),complete_native_source_count:Object.keys(input.complete_native_sources).length,complete_original_baseline_source_count:Object.keys(input.complete_original_baseline_sources).length,expected_profile_inverses:inverseRows,complete_original_profile_census:census,complete426_option_fixture_identity:identity(sources["boundaries/option-fixture.json"]),option_fixture426_executed_on_current_image:false,complete_original_four_platform_differences:differences,four_platform_differences_used_as_tolerance:false,all_original_thresholds_preserved:true,original_public_fields:T.FIELDS,original_archived_fields:C.archived_reference_fields,actual_case_files_decoded:0,native_executed:false,Torch_executed:false,original_qualifier_executed:false,qualification:"HOLD_FOR_EXPLICIT_STORED_ORIGINAL_SEMANTIC_READ"};
}
