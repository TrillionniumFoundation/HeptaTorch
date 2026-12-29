function verifyC8fdQueryGraph(compressed,referenceDelta,originalSpec,options) {
 "use strict";
 const B=eval("("+load("byteTools")+")")(),decode=eval("("+load("decodeUTF8")+")"),
 inflate=eval("("+load("inflateZlibExact")+")"),validate=eval("("+load("r54C8fdQueryByteJSONValidator")+")");
 const E=eval("("+load("pythonStyleJSON")+")"),need=(v,m)=>{if(!v)throw Error(m);};
 const equal=(a,b)=>E(a)===E(b);
 const CP={bytes:1329278,sha256:"27786dd9fa512960aa41cdaf1e27fc3535c1f9a4734fb3dd2badbc9a86913904"};
 const DP={bytes:19798579,sha256:"90e8c40ecff960ac4c4dc7eddc8bacac72f926fceaf786f45c91a10dd6e845bf"};
 const runtime={bytes:15712633,sha256:"8dda68d14ba883b73ff82eb8d046def26385d5cf98b7e0b8fd6cbbbceb949395"};
 need(compressed instanceof Uint8Array&&compressed.length===CP.bytes&&B.sha256(compressed)===CP.sha256,"complete compressed input");
 const a=inflate(compressed,DP.bytes);
 need(a.length===DP.bytes&&B.sha256(a)===DP.sha256,"complete decoded input");
 const grammar=validate(a);
 let largestParsedMember=0,parsedMembers=0;
 const ws=i=>{while(i<a.length&&[32,9,10,13].includes(a[i]))i++;return i;};
 function stringEnd(i){need(a[i]===34,"string opener");for(i++;i<a.length;i++){if(a[i]===92)i++;else if(a[i]===34)return i+1;}throw Error("string end");}
 function valueEnd(i){i=ws(i);if(a[i]===34)return stringEnd(i);if(a[i]===123||a[i]===91){let n=0;for(;i<a.length;i++){if(a[i]===34){i=stringEnd(i)-1;continue;}if(a[i]===123||a[i]===91)n++;else if(a[i]===125||a[i]===93){n--;if(n===0)return i+1;}}throw Error("container end");}let j=i;while(j<a.length&&![32,9,10,13,44,125,93].includes(a[j]))j++;need(j>i,"atom");return j;}
 function ranges(start,end){let i=ws(start);need(a[i++]===123,"object range");const out=Object.create(null);i=ws(i);if(a[i]===125)return out;
  while(i<end){const kEnd=stringEnd(i),key=JSON.parse(decode(a.subarray(i,kEnd)));need(!Object.hasOwn(out,key),"duplicate range");i=ws(kEnd);need(a[i++]===58,"range colon");i=ws(i);const vEnd=valueEnd(i);out[key]=[i,vEnd];i=ws(vEnd);if(a[i]===125){need(i+1===end,"object range extent");return out;}need(a[i++]===44,"range separator");i=ws(i);}throw Error("object range EOF");}
 function parse(range){need(range&&range.length===2,"named member exists");const n=range[1]-range[0];need(n<=1000000,"bounded selected JSON member");largestParsedMember=Math.max(largestParsedMember,n);parsedMembers++;return JSON.parse(decode(a.subarray(range[0],range[1])));}
 const top=ranges(0,ws(a.length-1)===a.length?a.length-1:a.length);
 need(parse(top.schema)==="r54.c8fd.complete4470-and64-lightweight-functions-ABI-call-graph.v1","graph schema");
 const actualRuntime=parse(top.runtime);need(actualRuntime.bytes===runtime.bytes&&actualRuntime.sha256===runtime.sha256,"current runtime");
 const canonical=parse(top.canonical_index);need(canonical.bytes===41463&&canonical.sha256==="e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672","canonical endpoint");
 need(parse(top.semantic_model_executed)===false&&parse(top.full_SOURCE_admission)===null,"no inherited model or SOURCE qualification");
 const fn=ranges(...top.current_functions),edge=ranges(...top.physical_edges),units=ranges(...top.all4498_unit_functions);
 need(Object.keys(fn).length===4470&&Object.keys(units).length===64&&Object.keys(edge).length===4498,"complete logical and scoped populations");
 const scoped=Object.create(null),unitSizes={};
 for(const [unit,span] of Object.entries(units)){const rs=ranges(...span);unitSizes[unit]=Object.keys(rs).length;for(const [name,range] of Object.entries(rs)){const key=unit+"::"+name;need(!Object.hasOwn(scoped,key),"unique scoped name");scoped[key]=range;}}
 need(Object.keys(scoped).length===4498&&equal(Object.keys(scoped).sort(),Object.keys(edge).sort()),"all scoped edge owners");
 function rowCheck(name,r){need(typeof r.owner==="string"&&r.body&&Number.isSafeInteger(r.body.bytes)&&r.body.bytes>0&&/^[0-9a-f]{64}$/.test(r.body.sha256),"full body identity "+name);
 need(Array.isArray(r.calls)&&Array.isArray(r.callees)&&r.calls.every(v=>typeof v==="string"),"calls "+name);need(equal([...new Set(r.calls)].sort(),r.callees),"ordered calls and unique callee set "+name);need(Object.hasOwn(scoped,r.owner+"::"+name),"physical owner "+name);}
 let blocks=0,instructions=0;
 for(const [name,span] of Object.entries(fn)){const r=parse(span);rowCheck(name,r);need(typeof r.whole_header==="string"&&r.whole_header.startsWith("fn "+name+"("),"complete function header "+name);need(Number.isSafeInteger(r.blocks)&&Number.isSafeInteger(r.instructions),"counts");blocks+=r.blocks;instructions+=r.instructions;}
 need(blocks===44361&&instructions===211340,"complete aggregate count sums");
 const recorded=parse(top.closures),delta=parse(top.original_function_delta);
 for(const k of ["changed_functions","added_functions","removed_functions","unchanged_functions"])need(equal(delta[k],referenceDelta[k]),"complete original/current delta "+k);
 need(delta.changed_functions.length===65&&delta.added_functions.length===9&&delta.removed_functions.length===0&&delta.unchanged_functions.length===4396,"exact changed populations");
 const roots=["native_f32_graph_external_owner_r46_v1","native_f32_owned_graph_query_r46_v1"];
 const rows=Object.create(null),results={};
 function aggregate(root){const todo=[root],seen=new Set();while(todo.length){const n=todo.pop();if(seen.has(n))continue;need(Object.hasOwn(fn,n),"no unresolved aggregate callee "+n);seen.add(n);const r=parse(fn[n]);rowCheck(n,r);rows[n]=r;for(const x of r.callees)todo.push(x);}return [...seen].sort();}
 function physical(start){const todo=[start],seen=new Set();while(todo.length){const key=todo.pop();if(seen.has(key))continue;need(Object.hasOwn(scoped,key)&&Object.hasOwn(edge,key),"no unresolved physical call "+key);seen.add(key);const r=parse(scoped[key]),es=parse(edge[key]);need(Array.isArray(es),"physical edge sequence");need(equal(es.map(x=>x[1]),r.calls),"same ordered physical calls "+key);for(const x of es){need(Array.isArray(x)&&x.length===2,"qualified edge");todo.push(x[0]+"::"+x[1]);}}return [...seen].sort();}
 for(const root of roots){const names=aggregate(root),ps=physical(rows[root].owner+"::"+root),expected=recorded[root];need(equal(names,expected.aggregate.functions)&&equal(expected.aggregate.nonaggregate_calls,[]),"fresh aggregate closure "+root);need(equal(ps,expected.physical),"fresh physical closure "+root);
  need(equal(names,ps.map(n=>n.slice(n.indexOf("::")+2)).sort()),"physical/logical closure correspondence "+root);
  for(const key of ps){const name=key.slice(key.indexOf("::")+2),r=parse(scoped[key]),g=rows[name];need(key===g.owner+"::"+name&&equal(r.body,g.body)&&equal(r.signature,g.signature)&&equal(r.callees,g.callees),"complete query logical/scoped source relation "+key);}
  results[root]={functions:names,physical_functions:ps,count:names.length,changed:delta.changed_functions.filter(n=>names.includes(n)),added:delta.added_functions.filter(n=>names.includes(n)),nonaggregate_calls:[],all_source_pins_and_signatures_scoped_equal:true};}
 need(results[roots[0]].count===395&&results[roots[1]].count===666,"actual current closure sizes");
 const originalRows=originalSpec.rows||originalSpec.functions||originalSpec;
 need(originalRows&&typeof originalRows==="object","original component body spec");
 const component={};
 for(const [name,x] of Object.entries(originalRows)){if(!Object.hasOwn(fn,name))continue;const r=parse(fn[name]);component[name]={current:r.body,header_utf8:r.whole_header,callees:r.callees};}
 const overlap=parse(top.support_private_name_overlaps);need(overlap.length===6,"six support private name overlaps preserved");
 const result={schema:"r54.c8fd.current-query-complete-graph-independent-review.v1",status:"PASS_EXACT_GRAPH_BYTES_AND_CURRENT_QUERY_CLOSURES_ONLY",compressed:CP,decoded:DP,complete_byte_JSON_UTF8_check:grammar,canonical_index:canonical,runtime:actualRuntime,aggregate:{functions:4470,blocks,instructions},physical:{units:64,function_instances:4498,unit_sizes:unitSizes,support_private_name_overlaps:overlap},complete_source_delta:{changed:delta.changed_functions,added:delta.added_functions,removed:delta.removed_functions,unchanged_count:delta.unchanged_functions.length},closures:results,component_rows:component,complete_current_query_rows:rows,bounded_parsing:{entire_graph_object_parsed:false,maximum_single_parsed_member_bytes:largestParsedMember,parsed_member_count:parsedMembers},semantic_models_executed:false,native_executed:false,full_SOURCE_admission:null};
 return result;
}
