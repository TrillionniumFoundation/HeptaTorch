function createMain3908Original48ELFReportReview(U,P,T,K,fixed){
"use strict";
const {need,same,id}=K,G=K.G,plan=fixed.source_plan,facts=fixed.source_facts;
const ROW=["ordinal","file_offset","text_offset","symbol_index","relocation_type","signed_addend","target"];
const SECTION=["name_offset","type","flags","address","offset","bytes","link","info","alignment","entry_bytes"];
const sourceRows=new Map(facts.core.map(r=>[r.name,r])),supports=new Map(facts.support.map(r=>[r.name,r]));
const metrics=new Map(plan.complete_unit_call_metrics.map(r=>[r.name,r]));
need(plan.unit_roster.length===64&&metrics.size===64&&plan.total_call_sites===43583&&plan.predicted_external_call_sites===32732,"complete fixed64 source plan and every original call occurrence");
same(plan.source,G.candidate,"whole source bound to original native contract");same(facts.source,G.candidate,"whole original complete source facts");
function integer(v,label,min=0,max=Number.MAX_SAFE_INTEGER){const n=T.integer(v,label);need(n>=BigInt(min)&&n<=BigInt(max),"bounded exact original integer "+label);return Number(n);}
function entries(v,label){need(v&&typeof v==="object"&&!Array.isArray(v),"complete original map "+label);return Object.entries(v);}
function expectedCalls(unit){
 const support=supports.get(unit.name),rows=support?new Map(support.definitions.map(r=>[r.name,r])):sourceRows;
 const local=new Set(unit.complete_defined_function_order),imports=new Set(Object.keys(unit.imports)),external=Object.create(null),byName=new Map();let all=0;
 for(const name of unit.complete_defined_function_order){
  const fact=rows.get(name);need(fact&&fact.name===name,"every entire frozen definition has a real source fact");let count=0;const calls=[];
  for(const pair of fact.calls){need(Array.isArray(pair)&&pair.length===2&&typeof pair[0]==="string","entire frozen source call multiset row");const n=integer(pair[1],"source call occurrence",1);count+=n;all+=n;const target=pair[0];need(local.has(target)||imports.has(target),"original local/import resolution");if(imports.has(target))external[target]=(external[target]||0)+n;if(target!==name)calls.push(target);}
  need(count===fact.call_sites,"every original call occurrence, not unique edges");byName.set(name,{fact,calls:Array.from(new Set(calls)).sort()});
 }
 const m=metrics.get(unit.name);need(all===m.all_call_sites&&Object.values(external).reduce((a,b)=>a+b,0)===m.predicted_external_call_sites,"full frozen per-unit call prediction");
 return {all,external:Object.fromEntries(Object.keys(external).sort().map(k=>[k,external[k]])),byName};
}
function layout(detail,objectIdentity,unit,expected){
 same(detail.section_columns,SECTION,"all ten original section columns");same(detail.relocation_columns,ROW,"all seven original relocation columns");
 need(detail.whole_ELF_EOF_checked===true&&detail.original_canonical_PLT32_calls_only===true,"original byte-inspector EOF and PLT32 assertions retained");
 const cap=objectIdentity.bytes,table=integer(detail.section_table_offset,"section table",64,cap);need(table%8===0&&table+9*64===cap&&cap<=G.limits.object_bytes,"whole declared original ELF EOF and unchanged object cap");
 need(Array.isArray(detail.complete_sections)&&detail.complete_sections.length===9,"all nine canonical ELF sections");
 const s=detail.complete_sections.map((r,i)=>{need(Array.isArray(r)&&r.length===10,"complete ten-column section row");return r.map((x,j)=>integer(x,"section "+i+"/"+j,0,cap));});same(s[0],Array(10).fill(0),"complete null section");
 const exact=[[1,1,1,6,16,0],[2,7,2,0,8,24],[3,15,3,0,1,0],[4,23,3,0,1,0],[5,33,1,0,1,0],[6,49,4,0,8,24],[7,60,1,0,8,0],[8,75,1,0,8,0]];
 for(const [i,name,type,flags,alignment,entry]of exact){same([s[i][0],s[i][1],s[i][2],s[i][3],s[i][8],s[i][9]],[name,type,flags,0,alignment,entry],"all original canonical section fields");need(s[i][4]+s[i][5]<=table,"every full section precedes the complete table");}
 same(s[2].slice(6,8),[3,2],"original symbol-section links");same(s[6].slice(6,8),[2,1],"original relocation-section links");s.forEach((r,i)=>{if(i!==2&&i!==6)same(r.slice(6,8),[0,0],"all other original section links");});
 const a8=x=>Math.ceil(x/8)*8;
 need(s[1][4]===64&&s[1][5]>0&&s[2][4]===a8(s[1][4]+s[1][5])&&s[2][5]%24===0&&s[3][4]===s[2][4]+s[2][5]&&s[4][4]===s[3][4]+s[3][5]&&s[4][5]===86&&s[5][4]===s[4][4]+86&&s[5][5]===0&&s[6][4]===a8(s[4][4]+86)&&s[6][5]%24===0&&s[7][4]===s[6][4]+s[6][5]&&s[8][4]===s[7][4]+s[7][5]&&table===s[8][4]+s[8][5]&&s[7][5]>=64&&s[8][5]>=64,"all reported original canonical section ranges and no unexplained EOF bytes");
 same(detail.symbol_table_bytes,{offset:s[2][4],bytes:s[2][5]},"complete original symbol table extent");same(detail.relocation_table,{offset:s[6][4],bytes:s[6][5],entry_bytes:24},"complete original relocation extent");
 const exports=unit.exports,imports=Object.keys(unit.imports),symbols=detail.complete_symbol_names;
 need(s[2][5]/24===exports.length+imports.length+2,"complete source-bound original symbol population");
 same(Object.keys(symbols).sort((a,b)=>Number(a)-Number(b)),Array.from({length:exports.length+imports.length},(_,i)=>String(i+2)),"all source interface symbol indices without gaps");
 const exportNames=[],importNames=[];
 for(let i=2;i<s[2][5]/24;i++){const name=symbols[String(i)];need(typeof name==="string"&&/^[A-Za-z_][A-Za-z_0-9]*$/.test(name),"whole original ASCII interface symbol");(i<exports.length+2?exportNames:importNames).push(name);}
 need(new Set(exportNames.concat(importNames)).size===exportNames.length+importNames.length,"unique original global interface names");
 same(exportNames.slice().sort(),exports.slice().sort(),"all fixed exports");same(importNames.slice().sort(),imports.slice().sort(),"all fixed imports");
 need(Array.isArray(detail.complete_relocation_rows)&&detail.complete_relocation_rows.length===s[6][5]/24&&detail.actual_relocation_count===detail.complete_relocation_rows.length,"all complete original relocation rows");
 const observed=Object.create(null);let previous=-1;
 detail.complete_relocation_rows.forEach((r,i)=>{
  need(Array.isArray(r)&&r.length===7,"complete seven-field relocation row");const ordinal=integer(r[0],"relocation ordinal"),at=integer(r[1],"relocation file offset",0,cap),off=integer(r[2],"relocation text offset",1,s[1][5]),sym=integer(r[3],"relocation symbol",exports.length+2,s[2][5]/24-1);
  need(ordinal===i&&at===s[6][4]+i*24&&off>previous&&off+4<=s[1][5]&&T.integer(r[4],"relocation type")===4n&&T.integer(r[5],"signed relocation addend")===-4n,"every exact ordered original PLT32/-4 call operand");previous=off;
  need(r[6]===symbols[String(sym)]&&imports.includes(r[6]),"source-bound original imported target");observed[r[6]]=(observed[r[6]]||0)+1;
 });
 same(detail.actual_imported_calls,Object.fromEntries(Object.keys(observed).sort().map(k=>[k,observed[k]])),"all relocation rows independently counted by target");same(detail.actual_imported_calls,expected.external,"each complete original source call multiset equals reported machine relocations");
 return {sections:s,symbols};
}
function frames(value,unit,objectIdentity,detail,expected){
 same(value.source_sha256,unit.source.sha256,"entire machine-frame source identity");same(value.object_sha256,objectIdentity.sha256,"entire machine-frame object identity");need(typeof value.text_sha256==="string"&&/^[0-9a-f]{64}$/.test(value.text_sha256),"whole original text section identity");
 const s=detail.sections;
 same([value.text_at,value.metadata_at,value.metadata_bytes,value.stack_at,value.stack_bytes],[s[1][4],s[7][4],s[7][5],s[8][4],s[8][5]],"machine-frame inspection uses the exact reported ELF sections");
 const rs=value.records;need(Array.isArray(rs)&&rs.length===unit.signatures&&value.function_count===rs.length,"all original defined and imported function records");
 const names=rs.map(r=>r.name);need(new Set(names).size===names.length&&names.every(n=>typeof n==="string"),"unique complete original function order");
 same(rs.filter(r=>r.imported===false).map(r=>r.name),unit.complete_defined_function_order,"every original local definition in frozen order");
 same(rs.filter(r=>r.imported===true).map(r=>r.name).sort(),Object.keys(unit.imports).sort(),"all exact original imported functions");
 const width=integer(value.row_bytes,"machine-frame call-matrix row bytes",Math.ceil(rs.length/8),s[8][5]);need(64+rs.length*64+rs.length*width<=s[8][5],"complete declared machine-frame and call-matrix bounds");
 const ex=Object.create(null),im=Object.create(null);
 rs.forEach((r,i)=>{
  need(r.ordinal===i&&typeof r.imported==="boolean"&&r.stack_record_offset===s[8][4]+64+i*64,"complete original frame ordinal and file position");
  const off=integer(r.offset,"function text offset",0,s[1][5]),size=integer(r.size,"function text size",0,s[1][5]),frame=integer(r.decoded_frame,"decoded original frame",0,G.limits.stack_bytes),sym=integer(r.symbol,"frame symbol index",0,s[2][5]/24-1);
  need(off+size<=s[1][5],"complete original function code range");
  if(r.imported)need(off===0&&size===0&&frame===0&&sym>=unit.exports.length+2,"unchanged zero imported machine frame");else need(size>0&&frame>=608&&frame%16===0,"actual decoded original function frame");
  if(sym){need(detail.symbols[String(sym)]===r.name,"original frame symbol names same complete function");(r.imported?im:ex)[r.name]=i;}
  need(Array.isArray(r.calls_from_source),"entire original source-call adjacency");const indices=r.calls_from_source.map(x=>integer(x,"source-call matrix target",0,rs.length-1));same(indices,Array.from(new Set(indices)).sort((a,b)=>a-b),"all unique ordered original source-call targets");
  const targets=indices.map(j=>names[j]).sort(),wanted=r.imported?[]:expected.byName.get(r.name)?.calls;need(wanted!==undefined,"every reported local frame is in fixed source facts");same(targets,wanted,"every original complete source call target excluding direct self-edge");
 });
 same(value.exports,ex,"whole original exported-frame table");same(value.imports,im,"whole original imported-frame table");same(Object.keys(ex).sort(),unit.exports.slice().sort(),"all actual exported frames");same(Object.keys(im).sort(),Object.keys(unit.imports).sort(),"all actual imported frames");
 return value;
}
function longest(units){
 const exports=new Map(),edges=new Map(),weights=new Map(),parents=new Map(),records=[];
 for(let o=0;o<units.length;o++)for(const [name,i]of entries(units[o].exports,"exports")){need(!exports.has(name),"unique complete original global provider");exports.set(name,o+":"+integer(i,"export ordinal",0,units[o].records.length-1));}
 for(let o=0;o<units.length;o++)for(let i=0;i<units[o].records.length;i++){
  const r=units[o].records[i],key=o+":"+i;records.push([key,r]);const targets=r.imported?[exports.get(r.name)]:r.calls_from_source.map(j=>o+":"+j);need(targets.every(x=>typeof x==="string"),"every original imported frame resolves to a complete global provider");
  edges.set(key,new Set(targets));weights.set(key,r.imported?0:r.decoded_frame+16);for(const target of new Set(targets)){if(!parents.has(target))parents.set(target,new Set());parents.get(target).add(key);}
 }
 const pending=new Map(Array.from(edges,([k,v])=>[k,v.size])),queue=Array.from(pending).filter(([,n])=>n===0).map(([k])=>k),results=new Map();let head=0;
 while(head<queue.length){const key=queue[head++];let maximum=0;for(const target of edges.get(key)){need(results.has(target),"complete original stack topological order");maximum=Math.max(maximum,results.get(target));}results.set(key,weights.get(key)+maximum);for(const parent of parents.get(key)||[]){pending.set(parent,pending.get(parent)-1);if(pending.get(parent)===0)queue.push(parent);}}
 need(results.size===edges.size,"original complete source-call graph has no unresolved cycle");let maximum=0,total=0;for(const [key,r]of records){maximum=Math.max(maximum,results.get(key));if(!r.imported)total+=r.decoded_frame+16;}
 return {maximum_path_bytes:maximum,reserved_helper_and_startup_bytes:4096,required_stack_bytes:maximum+4096,sum_all_frames_bytes:total,per_function_path_bytes:Object.fromEntries(records.map(([key])=>[key,results.get(key)]))};
}
function review(side,report,build){
 need(side==="a"||side==="b","one original cold image");K.status(report,"heptatorch.main3908.actual-entire-relocation-and-stack-audit.v1","PASS_COMPLETE_ACTUAL_ELF_ROWS_AND_ORIGINAL_MACHINE_STACK");
 same(report.source,G.candidate,"complete original audit source");need(report.original_strict_global_relocation_limit===32768,"original strict global relocation cap");
 K.flags(report,{all_actual_ELF_relocation_rows_received:true,strict_global_relocation_accepted:true,no_original_compiler_linker_or_stack_predicate_changed:true,actual_native_qualification:false,actual_numeric_or_performance_claimed:false});
 const rows=report.complete_objects;need(Array.isArray(rows)&&rows.length===64&&build.units.length===64,"all actual original64 objects");let calls=0,relocations=0;const inspections=[],forwarders=[];
 rows.forEach((r,i)=>{
  const unit=plan.unit_roster[i],old=build.units[i],path="cold/"+side+"/native/";need(r.ordinal===i&&r.name===unit.name&&r.name===old.name,"full actual object order equals frozen unit order");same(r.source,unit.source,"whole fixed unit");same(r.object,{bytes:old.object_bytes,sha256:old.object_sha256},"whole actual object matches full native build");same(r.source,K.original(path+unit.name+".hepta"),"whole archived source");same(r.object,K.original(path+unit.name+".o"),"whole archived ELF");
  const nativeRoot=K.roots().gate+"/"+path;K.inputMap({[nativeRoot+unit.name+".hepta"]:r.source_physical,[nativeRoot+unit.name+".o"]:r.object_physical});
  same({bytes:r.source_physical.bytes,sha256:r.source_physical.sha256},r.source,"complete physical source identity");same({bytes:r.object_physical.bytes,sha256:r.object_physical.sha256},r.object,"complete physical object identity");
  const expected=expectedCalls(unit);need(r.all_source_call_sites===expected.all,"all original source occurrences");same(r.complete_expected_imported_calls,expected.external,"full independently frozen imported-call multiset");
  const declared=layout(r.complete_ELF_relocations,r.object,unit,expected),inspection=frames(r.complete_original_machine_frame_inspection,unit,r.object,declared,expected);inspections.push(inspection);calls+=expected.all;relocations+=r.complete_ELF_relocations.complete_relocation_rows.length;
  for(const frame of inspection.records)if(frame.name.startsWith("main3884calls_getw_")&&!frame.imported){need(G.complete_forwarder_names.includes(frame.name),"only original reviewed added forwarder");forwarders.push({unit:unit.name,source:unit.source,object:r.object,complete_actual_record:frame});}
 });
 need(calls===report.actual_all_source_calls&&calls===43583&&relocations===report.actual_ELF_relocation_rows&&relocations===32732&&relocations<32768,"all64 full original source and relocation rows obey the unchanged strict global gate");
 same(report.complete_forwarder_frame_records,forwarders,"every complete actual added-frame record");need(forwarders.length===24&&new Set(forwarders.map(r=>r.complete_actual_record.name)).size===24,"all24 added frames exactly once");same(forwarders.map(r=>r.complete_actual_record.name).sort(),G.complete_forwarder_names.slice().sort(),"exact reviewed forwarding names");
 const stack=longest(inspections);same(stack,report.complete_original_stack,"entire independently recomputed original machine-stack graph");same(Object.fromEntries(Object.entries(stack).filter(([k])=>k!=="per_function_path_bytes")),build.stack,"full original build stack projection");need(stack.maximum_path_bytes<=G.limits.stack_path_bytes&&stack.required_stack_bytes<=G.limits.stack_bytes&&stack.reserved_helper_and_startup_bytes===G.limits.stack_reserve_bytes,"all unchanged actual native stack budgets");
 const inputs=K.inputMap(report.complete_fixed_inputs),summary={report:K.original("cold/"+side+"/native/relocation-audit.json"),actual_ELF_relocation_rows:relocations,all_source_calls:calls,strict_limit:32768,original_machine_stack:stack,complete_forwarder_frame_records:forwarders,status:report.status};
 return {complete_original_summary:summary,complete_original_report_value_identity:id(report),complete_object_count:64,complete_reported_relocation_rows_independently_recounted:relocations,complete_reported_machine_stack_independently_recomputed:true,complete_source_input_census:inputs,complete_added_frame_count:24,whole_source_bytes_reparsed_here:false,actual_ELF_binary_bytes_read_here:false,actual_ELF_opcode_or_padding_bytes_redecoded_here:false,original_byte_inspector_assertions_retained:true,application_numeric_qualification:false,global_qualification:"HOLD"};
}
return Object.freeze({review,longest,expectedCalls});
}
