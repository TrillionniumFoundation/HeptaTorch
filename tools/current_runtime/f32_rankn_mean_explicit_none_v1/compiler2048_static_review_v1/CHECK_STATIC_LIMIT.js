function check(C, raw, compiler, unit) {
const x=JSON.parse(raw),need=C.need,pin=s=>C.pin(C.bytes(s)),eq=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256&&a.git_blob_sha===(b.git_blob_sha||b.sha);
need(eq(pin(compiler),x.compiler_authoring)&&eq(pin(unit),x.exact_after_unit),"whole inputs");
for(const [n,s]of Object.entries(x.compiler_functions))need(compiler.split(s).length===2&&s.startsWith("def "+n+"("),"complete original compiler function");
need(x.compiler_functions.parse_function.includes("put(w, 480, 0)")&&x.compiler_functions.parse_function.includes("fill_range(w, 1447440, 49152, 0)"),"per-function reset");
need(x.compiler_functions.read_value_name.includes("if index >= 2048:\n                return fail(w, 37)"),"interned-name original bound");
need(x.compiler_functions.define.includes("if v >= 2048 or t == 0 or t > 16:")&&x.compiler_functions.variable.includes("if v >= 2048:"),"definition/use bound");
function count(s){let a=0,b=0;const v=new Set();for(const m of s.matchAll(/\b([A-Za-z_]\w*):(u64|i64|usize|isize|u32|i32|u16|i16|u8|i8|bool|mutbuf|readbuf|ownedbuf|borrowedbuf)\b/g))v.add(m[1]);for(const l of s.split("\n"))if(l.includes(" = "))a+=[...l.split(" = ")[0].matchAll(/\b[A-Za-z_]\w*:/g)].length;for(const m of s.matchAll(/^block [^\n(]+\(([^)]*)\)/gm))b+=m[1].trim()?m[1].split(",").length:0;need(a+b===v.size,"unique values");return {values:v.size,assignment_results:a,block_parameters:b,overflow:[...v].slice(2048)};}
for(const n of ["before","after"])need(eq(pin(x["query_"+n].text),x["query_"+n].pin),"whole query");
need(unit.split(x.query_after.text).length===2,"query in actual complete unit");
const before=count(x.query_before.text),after=count(x.query_after.text);
need(before.values===2028&&after.values===2051,"independent total");
const triple='gcl_class12:u64,gcl_prov9:u64,r46_class_return_flags:u64 = call(gcl_s,gcl_node,gcl_kind,gcl_dtype,gcl_origin,gcl_rebased,gcl_rank) {"function":"capacity_graph_classification_shared_r46_v1"}';
need(x.query_before.text.includes(triple)&&x.query_after.text.includes(triple),"retained triple external call");
return {status:"PASS_NECESSARY_STATIC_2048_NAME_REJECTION",before,after,limit:2048,compiler:x.compiler_authoring,unit:x.exact_after_unit,earliest_runtime_refusal_observed:false,compiler_native_VM_executed:false,limits_modified:false};
}
