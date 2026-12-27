function verifyLowScatterComposition(spec) {
  const need=(v,m)=>{if(!v)throw Error(m);};
  const f=spec.fragments,b=spec.bodies;
  const once=(text,before,after)=>{
    need(text.split(before).length===2,"unique whole-body fragment");
    return text.replace(before,after);
  };
  need(once(b.common.whole_utf8,f.original,f.published_f64)===b.published_f64.whole_utf8,"published complete forward");
  need(once(b.common.whole_utf8,f.original,f.old_half_draft)===b.preserved_old_half_draft.whole_utf8,"old half complete forward");
  need(once(b.published_f64.whole_utf8,f.published_f64,f.composed)===b.composed.whole_utf8,"F64 then half complete forward");
  need(once(b.preserved_old_half_draft.whole_utf8,f.old_half_draft,f.composed)===b.composed.whole_utf8,"half then F64 complete forward");
  need(once(once(b.composed.whole_utf8,f.composed,f.published_f64),f.published_f64,f.original)===b.common.whole_utf8,"F64 order complete inverse");
  need(once(once(b.composed.whole_utf8,f.composed,f.old_half_draft),f.old_half_draft,f.original)===b.common.whole_utf8,"half order complete inverse");
  const decode=raw=>raw.trimEnd().split("\n").map(line=>{
    let m=line.match(/^  ([A-Za-z_][A-Za-z_0-9]*):u64 = const\(\) \{"value":([0-9]+)\}$/);
    if(m)return{dest:m[1],op:"const",value:BigInt(m[2])};
    m=line.match(/^  ([A-Za-z_][A-Za-z_0-9]*):bool = (compare\.(?:eq|ge|gt|le|lt)|bool\.(?:and|or))\(([A-Za-z_][A-Za-z_0-9]*),([A-Za-z_][A-Za-z_0-9]*)\)$/);
    need(m,"pure predicate syntax");
    return{dest:m[1],op:m[2],a:m[3],b:m[4]};
  });
  const programs=Object.fromEntries(Object.entries(f).map(([k,v])=>[k,decode(v)]));
  const run=(program,env0)=>{
    const env={...env0};
    for(const p of program) {
      need(!(p.dest in env),"unique pure definition");
      if(p.op==="const"){need(0n<=p.value&&p.value<2n**64n,"u64 literal");env[p.dest]=p.value;continue;}
      need(p.a in env&&p.b in env,"defined pure operands");
      const a=env[p.a],b=env[p.b];
      if(p.op.startsWith("compare."))need(typeof a==="bigint"&&typeof b==="bigint","u64 comparison");
      else need(typeof a==="boolean"&&typeof b==="boolean","boolean operands");
      env[p.dest]=p.op==="compare.eq"?a===b:p.op==="compare.ge"?a>=b:p.op==="compare.gt"?a>b:p.op==="compare.le"?a<=b:p.op==="compare.lt"?a<b:p.op==="bool.and"?a&&b:a||b;
    }
    need(typeof env.frootok==="boolean","root predicate output");
    return env.frootok;
  };
  const max=(1n<<64n)-1n,dtypes=[0n,3n,4n,5n,6n,7n,max],ids=[0n,1n,max];
  const observations=[],classes=new Map();
  for(const dtype of dtypes)for(const node of ids)for(const parent of ids)for(const root of ids){
    const env={fdtype:dtype,ffour:4n,fn:node,fparent:parent,froot:root};
    const old=run(programs.original,env),f64=run(programs.published_f64,env),half=run(programs.old_half_draft,env),joined=run(programs.composed,env);
    const detail=" dtype="+dtype+" node="+node+" parent="+parent+" root="+root;
    need(old===(root===parent),"original identity"+detail);
    need(f64===(root===parent||(dtype===4n&&root===node)),"published F64 domain"+detail);
    need(half===(root===parent||((dtype===5n||dtype===6n)&&root===node)),"old half domain"+detail);
    need(joined===(f64||half),"exact union preserves both domains"+detail);
    need(!old||joined,"all original accepted states"+detail);
    need((joined&&!f64)===((dtype===5n||dtype===6n)&&root===node&&root!==parent),"only additional half self-root"+detail);
    const key=JSON.stringify([dtype===4n,dtype===5n||dtype===6n,root===node,root===parent,node===parent]);
    const vals=[old,f64,half,joined];
    need(!classes.has(key)||JSON.stringify(classes.get(key))===JSON.stringify(vals),"class depends only on equality partition");
    classes.set(key,vals);
    observations.push({dtype:String(dtype),node:String(node),parent:String(parent),root:String(root),original:old,published_f64:f64,old_half_draft:half,composed:joined});
  }
  need(classes.size===15,"all three dtype classes and five consistent three-word equality relations");
  const oldBody=b.common.whole_utf8.replace(f.original,"<PURE_ROOT_IDENTITY>\n");
  const newBody=b.composed.whole_utf8.replace(f.composed,"<PURE_ROOT_IDENTITY>\n");
  need(oldBody===newBody,"all non-predicate bytes unchanged");
  return {
    status:"PASS_EXACT_PREDICATE_UNION_AND_BOTH_WHOLE_INVERSES",
    numeric_type:"BigInt only, with exact u64 decimal strings in output",
    comparisons:observations.length,
    dtype_representatives:dtypes.map(String),
    equality_representatives:ids.map(String),
    comparison_partition_explanation:"The only numeric observations added are dtype equality/range at 4,5,6 and equality among root,node,parent. All 15 consistent boolean classes are represented; no buffer, count, geometry or ownership predicate is changed.",
    equality_classes:[...classes].map(([k,v])=>({key:JSON.parse(k),values:v})),
    observations,
    complete_function_nonpredicate_bytes_equal:true,
    ordered_calls_and_memory_operations_equal:true,
    full_two_orders_and_inverses_equal:true,
    HIA_parser_executed:false,compiler_executed:false,native_executed:false
  };
}